#!/usr/bin/env python3
"""Check that every published asset exists at its fixed path with its expected shape.

    python3 scripts/check-assets.py

Every JWall Engineering repository and the site link to these paths on
`main`, so moving, renaming or resizing one breaks READMEs, profiles and
pages elsewhere. Standard library only.
"""

from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
ICO_SIGNATURE = b"\x00\x00\x01\x00"

# path: (width, height, maximum size in bytes, why the limit exists).
# Width and height are pixels for PNGs and the declared size for SVGs; an
# .ico lists every size it holds, and JSON has no size.
ASSETS = {
    "assets/logo/jwall-engineering-logo.png": (1024, 1024, None, None),
    "assets/logo/jwall-engineering-logo.svg": (1024, 1024, None, None),
    "assets/logo/jwall-engineering-logo-horizontal.png": (1441, 400, None, None),
    "assets/logo/jwall-engineering-logo-horizontal.svg": (1441, 400, None, None),
    "assets/logo/jwall-engineering-logo-horizontal-dark.png": (1441, 400, None, None),
    "assets/logo/jwall-engineering-logo-horizontal-dark.svg": (1441, 400, None, None),
    "assets/avatar/jwall-engineering-avatar.png": (1024, 1024, 1_000_000, "GitHub App logos must be under 1 MB"),
    "assets/banner/jwall-engineering-readme-banner.png": (1280, 320, 500_000, "the banner loads on every README"),
    "assets/banner/jwall-engineering-readme-banner.svg": (1280, 320, 500_000, "the banner loads on every README"),
    "assets/social/jwall-engineering-social-preview.png": (1280, 640, 1_000_000, "GitHub social previews must be under 1 MB"),
    "assets/favicon/jwall-engineering-favicon.ico": ([(16, 16), (32, 32), (48, 48)], None, None, None),
    "assets/favicon/jwall-engineering-favicon-16.png": (16, 16, None, None),
    "assets/favicon/jwall-engineering-favicon-32.png": (32, 32, None, None),
    "assets/favicon/jwall-engineering-favicon-64.png": (64, 64, None, None),
    "assets/favicon/jwall-engineering-favicon-180.png": (180, 180, None, None),
    # Loaded by every email that carries the full signature.
    "assets/email/jwall-engineering-signature-icon.png": (128, 128, 50_000, "it loads in every signed email"),
    "assets/palette/jwall-engineering-palette.json": (None, None, None, None),
}


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
        raise ValueError("not a PNG file")
    return struct.unpack(">II", header[16:24])


def svg_size(path: Path) -> tuple[int, int]:
    head = path.read_text(encoding="utf-8")[:400]
    match = re.search(r'<svg[^>]*\swidth="([\d.]+)"[^>]*\sheight="([\d.]+)"', head)
    if not match:
        raise ValueError("not an SVG with a width and height")
    return round(float(match[1])), round(float(match[2]))


def ico_sizes(path: Path) -> list[tuple[int, int]]:
    data = path.read_bytes()
    if data[:4] != ICO_SIGNATURE:
        raise ValueError("not an ICO file")
    count = struct.unpack("<H", data[4:6])[0]
    entries = (data[6 + 16 * i : 8 + 16 * i] for i in range(count))
    return sorted((w or 256, h or 256) for w, h in entries)


def shape(path: Path) -> object:
    match path.suffix:
        case ".png":
            return png_size(path)
        case ".svg":
            return svg_size(path)
        case ".ico":
            return ico_sizes(path)
        case ".json":
            json.loads(path.read_text(encoding="utf-8"))
            return None
    raise ValueError(f"no check for {path.suffix} files")


def main() -> int:
    failures = []
    for relative, (width, height, max_bytes, reason) in ASSETS.items():
        path = ROOT / relative
        if not path.is_file():
            failures.append(f"{relative}: missing. Published paths are never moved or removed.")
            continue
        try:
            actual = shape(path)
        except ValueError as error:
            failures.append(f"{relative}: {error}")
            continue
        expected = width if isinstance(width, list) else (None if width is None else (width, height))
        if actual != expected:
            failures.append(f"{relative}: is {actual}, expected {expected}")
        size = path.stat().st_size
        if max_bytes is not None and size > max_bytes:
            failures.append(f"{relative}: is {size} bytes, over {max_bytes} ({reason})")
        if not failures or not failures[-1].startswith(relative):
            print(f"  ok  {relative}  {actual or ''}  {size // 1024} KiB")

    for failure in failures:
        print(f"  FAIL  {failure}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
