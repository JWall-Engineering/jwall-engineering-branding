# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "fonttools==4.69.1",
#     "pillow==12.0.0",
#     "resvg-py==0.5.0",
#     "uharfbuzz==0.57.0",
# ]
# ///
"""Render every published asset from the brand in source/ and the font in fonts/.

    uv run scripts/render.py           write every asset
    uv run scripts/render.py --check   fail if a committed asset is out of date

Each image is drawn once, as SVG, and every PNG is rasterized from that SVG,
so the vector and raster files cannot drift apart. Letters are the font's own
outlines, converted to paths, so the SVGs need no font to display.

The output paths in assets/ are a contract: other repositories and the site
link to them from `main`, so a path is never renamed or removed. Change what
is drawn freely.
"""

from __future__ import annotations

import html
import io
import json
import math
import sys
import tomllib
from collections.abc import Callable
from functools import cache, partial
from pathlib import Path
from string import Template
from urllib.parse import urlparse

import resvg_py
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parent.parent
BRAND = tomllib.loads((ROOT / "source" / "brand.toml").read_text(encoding="utf-8"))
SIGNATURE = tomllib.loads((ROOT / "source" / "signature.toml").read_text(encoding="utf-8"))
NAME = BRAND["name"]
TYPE = BRAND["type"]
MARK = BRAND["mark"]
LOCKUP = BRAND["lockup"]
PALETTE = BRAND["palette"]
FONT = ROOT / TYPE["font"]

TTF = TTFont(FONT)
UPM = TTF["head"].unitsPerEm
CAP = TTF["OS/2"].sCapHeight
HB_FACE = hb.Face(hb.Blob.from_file_path(str(FONT)))


def num(value: float) -> str:
    """A coordinate for SVG: two decimals at most, no trailing zeros."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


# ---------------------------------------------------------------- type


@cache
def glyph_set(weight: float):
    return TTF.getGlyphSet(location={"wght": weight})


def shape(text: str, setting: dict) -> list[tuple[str, float]]:
    """The glyphs of `text` and their pen positions, in font units, kerned and tracked."""
    font = hb.Font(HB_FACE)
    font.set_variations({"wght": setting["weight"]})
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"kern": True, "liga": True})
    order = TTF.getGlyphOrder()
    placed, x = [], 0.0
    for info, position in zip(buffer.glyph_infos, buffer.glyph_positions):
        placed.append((order[info.codepoint], x + position.x_offset))
        x += position.x_advance + setting["tracking"] * UPM
    return placed


def ink(text: str, setting: dict) -> tuple[float, float, float, float]:
    """The ink box of `text`, in font units, y up."""
    glyphs = glyph_set(setting["weight"])
    pen = BoundsPen(glyphs)
    for name, x in shape(text, setting):
        glyphs[name].draw(TransformPen(pen, (1, 0, 0, 1, x, 0)))
    return pen.bounds


def size_for_cap(cap_px: float) -> float:
    """The font size whose capitals are `cap_px` tall."""
    return cap_px * UPM / CAP


def text_width(text: str, setting: dict, size: float) -> float:
    left, _, right, _ = ink(text, setting)
    return (right - left) * size / UPM


def text_path(text: str, setting: dict, size: float, left: float, baseline: float, fill: str) -> str:
    """`text` as one SVG path, its ink starting at `left` and sitting on `baseline`."""
    glyphs = glyph_set(setting["weight"])
    pen = SVGPathPen(glyphs, ntos=num)
    scale = size / UPM
    origin = left - ink(text, setting)[0] * scale
    for name, x in shape(text, setting):
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, origin + x * scale, baseline)))
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


# ---------------------------------------------------------------- the mark


def rect(x: float, y: float, w: float, h: float, fill: str, radius: float = 0) -> str:
    rounded = f' rx="{num(radius)}"' if radius else ""
    return f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}"{rounded} fill="{fill}"/>'


Point = tuple[float, float]


def polygon(points: list[Point], fill: str) -> str:
    return f'<polygon points="{" ".join(f"{num(x)},{num(y)}" for x, y in points)}" fill="{fill}"/>'


def beside(shape: list[Point], start: Point, end: Point, toward: Point, slack: float = 0) -> list[Point]:
    """The part of a convex `shape` on the same side of the line `start`-`end` as `toward`.

    With `slack`, the line first moves that far the other way, so more is kept.
    """
    length = math.dist(start, end)

    def distance(point: Point) -> float:
        across = (end[0] - start[0]) * (point[1] - start[1]) - (end[1] - start[1]) * (point[0] - start[0])
        return across / length

    sign = math.copysign(1, distance(toward))
    kept = []
    for here, after in zip(shape, shape[1:] + shape[:1]):
        a, b = sign * distance(here) + slack, sign * distance(after) + slack
        if a >= 0:
            kept.append(here)
        if a * b < 0:
            t = a / (a - b)
            kept.append((here[0] + t * (after[0] - here[0]), here[1] + t * (after[1] - here[1])))
    return kept


def piece_count(side: float) -> int:
    """How many pieces a mark `side` pixels across draws: all of them, unless the last would be a speck.

    Piece n measures side / sqrt(2) ** n from its right angle to its long
    side. The last piece is what the cuts leave, as big as the one before it.
    """
    visible = math.floor(2 * math.log2(side / MARK["smallest"]) + 1e-9) + 1
    return min(MARK["pieces"], visible)


def triangles(x: float, y: float, side: float) -> list[str]:
    """The mark: a square cut into right triangles of 1, 1/2, 1/4, 1/8 ... of half its area.

    The pieces are painted smallest first, and each reaches a little way under
    the larger ones around it. So every edge between two pieces is drawn once,
    by the larger one, and nothing shows through along the diagonals.

    Every corner falls on a sixteenth of the side, so a mark whose side is a
    multiple of 16 sits on the pixel grid.
    """
    square = [(x, y), (x + side, y), (x + side, y + side), (x, y + side)]
    under = max(1, side / 64)
    # What is left to halve: a right triangle, as its right angle and the two
    # ends of its long side. The first piece is the half of the square below
    # the diagonal, and leaves this.
    corner, near, far = (x + side, y), (x, y), (x + side, y + side)
    pieces = [beside(square, near, far, (x, y + side))]
    while len(pieces) < piece_count(side) - 1:
        middle = ((near[0] + far[0]) / 2, (near[1] + far[1]) / 2)
        piece = beside(square, corner, middle, near)
        piece = beside(piece, near, corner, middle, under)
        pieces.append(beside(piece, near, middle, corner, under))
        corner, near, far = middle, far, corner
    rest = beside(square, near, far, corner, under)
    rest = beside(rest, corner, near, far, under)
    pieces.append(beside(rest, corner, far, near, under))
    colors = MARK["colors"]
    filled = [polygon(piece, PALETTE[colors[index % len(colors)]]) for index, piece in enumerate(pieces)]
    return filled[::-1]


def lockup_width(side: float) -> float:
    """How wide the horizontal logo is when its mark is `side` across."""
    return max(
        LOCKUP[line]["left"] * side + text_width(NAME[line], TYPE[line], size_for_cap(LOCKUP[line]["cap"] * side))
        for line in ("first", "second")
    )


def lockup(x: float, y: float, side: float, letters: str) -> list[str]:
    """The horizontal logo: the mark at (x, y), `side` across, and the name in `letters`."""
    parts = triangles(x, y, side)
    for line in ("first", "second"):
        spec = LOCKUP[line]
        size = size_for_cap(spec["cap"] * side)
        parts.append(text_path(NAME[line], TYPE[line], size, x + spec["left"] * side, y + spec["baseline"] * side, letters))
    return parts


def svg(width: float, height: float, parts: list[str], title: str = NAME["legal"]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{num(width)}" height="{num(height)}" '
        f'viewBox="0 0 {num(width)} {num(height)}" role="img" aria-label="{html.escape(title)}">\n'
        f"<title>{html.escape(title)}</title>\n" + "\n".join(parts) + "\n</svg>\n"
    )


# ---------------------------------------------------------------- the drawings
#
# Each returns an SVG document. The PNGs are these at a given pixel size.


def logo() -> str:
    """The mark alone, edge to edge: the standalone icon."""
    return svg(1024, 1024, triangles(0, 0, 1024))


def icon(size: int) -> str:
    """The mark alone at `size` pixels, a multiple of 16 so its corners fall on whole pixels."""
    return svg(size, size, triangles(0, 0, size))


def horizontal(letters: str, side: float = 400) -> str:
    """The horizontal logo on a transparent ground, cropped to its ink."""
    width = math.ceil(lockup_width(side))
    return svg(width, side, lockup(0, 0, side, letters))


def require_inside_circle(size: float, half: float, limit: float = 0.8) -> None:
    """Fail the render if a centered square `2 * half` across reaches past `limit` of the radius.

    GitHub crops avatars to the circle inscribed in the square; this keeps the
    mark's corners well inside it.
    """
    reach = half * math.sqrt(2) / (size / 2)
    if reach > limit:
        raise ValueError(f"the mark reaches {reach:.0%} of the avatar's radius, over {limit:.0%}")


def avatar(size: int = 1024, share: float = 0.5625) -> str:
    """The mark centered on Paper, small enough to survive GitHub's circular crop."""
    side = size * share
    require_inside_circle(size, side / 2)
    at = (size - side) / 2
    return svg(size, size, [rect(0, 0, size, size, PALETTE["paper"]), *triangles(at, at, side)])


def touch_icon(size: int = 180, side: int = 128) -> str:
    """The Apple touch icon: the mark on Paper, with room for iOS's rounded corners."""
    at = (size - side) // 2
    return svg(size, size, [rect(0, 0, size, size, PALETTE["paper"]), *triangles(at, at, side)])


def centered_line(text: str, cap: float, width: float, baseline: float, fill: str) -> str:
    """One line set like the name's second line, `cap` pixels tall, centered across `width`."""
    size = size_for_cap(cap)
    return text_path(text, TYPE["second"], size, (width - text_width(text, TYPE["second"], size)) / 2, baseline, fill)


def banner(width: int = 1280, height: int = 320, side: float = 200) -> str:
    """The README banner: the logo centered on a Paper card with rounded corners,
    and the copyright line under it.

    Paper is the ground the logo was drawn on. On GitHub's light theme the card
    disappears into the page; on the dark theme it reads as a light card. The
    copyright line is Charcoal, not Gray, so it stays legible when a phone
    shows the banner at a quarter of its size.
    """
    parts = [
        rect(0, 0, width, height, PALETTE["paper"], radius=24),
        *lockup(round((width - lockup_width(side)) / 2), 34, side, PALETTE["charcoal"]),
        centered_line(NAME["copyright"], 17, width, height - 30, PALETTE["charcoal"]),
    ]
    return svg(width, height, parts)


def social_preview(width: int = 1280, height: int = 640, side: float = 250) -> str:
    """The repository social preview: the logo on Paper, with the site under it.

    Square-cornered and opaque: link cards crop the image to their own shape.
    """
    parts = [
        rect(0, 0, width, height, PALETTE["paper"]),
        *lockup(round((width - lockup_width(side)) / 2), (height - side) / 2 - 24, side, PALETTE["charcoal"]),
        centered_line(NAME["site"], 22, width, height - 96, PALETTE["gray"]),
    ]
    return svg(width, height, parts)


def rasterize(document: str, opaque: bool = False) -> Image.Image:
    image = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=document)))).convert("RGBA")
    return image.convert("RGB") if opaque else image


def favicon_ico() -> list[Image.Image]:
    """The browser favicon: the mark at 16, 32 and 48 pixels, in one file."""
    return [rasterize(icon(size)) for size in (48, 32, 16)]


# ---------------------------------------------------------------- data and email


def palette_json() -> str:
    return json.dumps({name: value.upper() for name, value in PALETTE.items()}, indent=2) + "\n"


def signature_values(icon_url: str) -> dict[str, str]:
    """The values every email template is filled from, HTML-escaped."""
    labels = {"website": None, "github": "GitHub", "linkedin": "LinkedIn"}
    links = []
    for key, url in SIGNATURE["links"].items():
        if not url:
            continue
        label = labels.get(key) or urlparse(url).netloc
        links.append(f'<a href="{html.escape(url)}" style="color:{PALETTE["blue"]};text-decoration:none;">{html.escape(label)}</a>')
    separator = f'<span style="color:{PALETTE["gray"]};">&nbsp;&middot;&nbsp;</span>'
    values = {key: html.escape(str(value)) for key, value in SIGNATURE.items() if not isinstance(value, dict)}
    values |= {key: value for key, value in PALETTE.items()}
    values |= {
        "legal": html.escape(NAME["legal"]),
        "icon_url": html.escape(icon_url),
        "icon_size": str(SIGNATURE["icon"]["size"]),
        "links": "<br>\n      " + separator.join(links) if links else "",
    }
    return values


def email_template(name: str, icon_url: str = SIGNATURE["icon"]["url"]) -> str:
    template = Template((ROOT / "source" / "email" / name).read_text(encoding="utf-8"))
    return template.substitute(signature_values(icon_url))


def signature_preview() -> str:
    local = "../assets/email/jwall-engineering-signature-icon.png"
    template = Template((ROOT / "source" / "email" / "signature-preview.html").read_text(encoding="utf-8"))
    return template.substitute(
        signature_values(SIGNATURE["icon"]["url"])
        | {
            "signature_local": email_template("signature.html", local),
            "signature_blocked": email_template("signature.html", "blocked.invalid/icon.png"),
            "signature_compact": email_template("signature-compact.html"),
        }
    )


# ---------------------------------------------------------------- the published files
#
# Each path maps to what is written there: an SVG document (str ending in
# </svg>), text (any other str), an image, or a list of images (an .ico).

Output = str | Image.Image | list[Image.Image]

ASSETS: dict[str, Callable[[], Output]] = {
    "assets/logo/jwall-engineering-logo.svg": logo,
    "assets/logo/jwall-engineering-logo.png": lambda: rasterize(logo()),
    "assets/logo/jwall-engineering-logo-horizontal.svg": partial(horizontal, PALETTE["charcoal"]),
    "assets/logo/jwall-engineering-logo-horizontal.png": lambda: rasterize(horizontal(PALETTE["charcoal"])),
    "assets/logo/jwall-engineering-logo-horizontal-dark.svg": partial(horizontal, PALETTE["cream"]),
    "assets/logo/jwall-engineering-logo-horizontal-dark.png": lambda: rasterize(horizontal(PALETTE["cream"])),
    "assets/avatar/jwall-engineering-avatar.png": lambda: rasterize(avatar(), opaque=True),
    "assets/banner/jwall-engineering-readme-banner.svg": banner,
    "assets/banner/jwall-engineering-readme-banner.png": lambda: rasterize(banner()),
    "assets/social/jwall-engineering-social-preview.png": lambda: rasterize(social_preview(), opaque=True),
    "assets/favicon/jwall-engineering-favicon.ico": favicon_ico,
    "assets/favicon/jwall-engineering-favicon-16.png": lambda: rasterize(icon(16)),
    "assets/favicon/jwall-engineering-favicon-32.png": lambda: rasterize(icon(32)),
    "assets/favicon/jwall-engineering-favicon-64.png": lambda: rasterize(icon(64)),
    "assets/favicon/jwall-engineering-favicon-180.png": lambda: rasterize(touch_icon(), opaque=True),
    "assets/email/jwall-engineering-signature-icon.png": lambda: rasterize(icon(2 * SIGNATURE["icon"]["size"]), opaque=True),
    "assets/palette/jwall-engineering-palette.json": palette_json,
    "email/signature.html": partial(email_template, "signature.html"),
    "email/signature-compact.html": partial(email_template, "signature-compact.html"),
    "email/signature-preview.html": signature_preview,
}


# The largest mean difference per channel, out of 255, that still counts as
# the same image. It absorbs anti-aliasing differences between platforms and
# catches any real change to what is drawn.
TOLERANCE = 1.0


def write(path: Path, output: Output) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(output, str):
        path.write_text(output, encoding="utf-8")
    elif isinstance(output, list):
        largest, *rest = output
        largest.save(path, sizes=[image.size for image in output], append_images=rest)
    else:
        output.save(path, optimize=True)


def difference(path: Path, output: Output) -> float | None:
    """0 for identical output, the mean per-channel difference for images, None when unlike."""
    if not path.is_file():
        return None
    if isinstance(output, str):
        return 0.0 if path.read_text(encoding="utf-8") == output else None
    expected = output[0] if isinstance(output, list) else output
    with Image.open(path) as image:
        current = image.convert("RGBA")
    if current.size != expected.size:
        return None
    return max(ImageStat.Stat(ImageChops.difference(current, expected.convert("RGBA"))).mean)


def main(argv: list[str]) -> int:
    check = argv == ["--check"]
    stale = []
    for relative, render in ASSETS.items():
        path = ROOT / relative
        output = render()
        if check:
            diff = difference(path, output)
            if diff is None or diff > TOLERANCE:
                stale.append(relative)
                print(f"  STALE  {relative}  (difference: {diff})")
            else:
                print(f"  ok     {relative}  (difference: {diff:.3f})")
            continue
        write(path, output)
        print(f"{relative}  {path.stat().st_size // 1024} KiB")
    if stale:
        print("Run `uv run scripts/render.py` and commit the files it writes.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
