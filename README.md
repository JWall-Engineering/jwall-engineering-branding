[![JWall Engineering](https://raw.githubusercontent.com/JWall-Engineering/jwall-engineering-branding/main/assets/banner/jwall-engineering-readme-banner.png)](https://github.com/JWall-Engineering)

# jwall-engineering-branding

[![GitHub release](https://img.shields.io/github/v/release/JWall-Engineering/jwall-engineering-branding?label=release)](https://github.com/JWall-Engineering/jwall-engineering-branding/releases/latest)
[![CI](https://github.com/JWall-Engineering/jwall-engineering-branding/actions/workflows/ci.yml/badge.svg?event=pull_request)](https://github.com/JWall-Engineering/jwall-engineering-branding/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/JWall-Engineering/jwall-engineering-branding/blob/main/LICENSE)

The JWall Engineering LLC brand in one place: the triangles mark and the
horizontal logo, the avatar for the organization and its GitHub Apps, the
banner every JWall Engineering README opens with, the social preview, the
favicons for [jwall.engineering](https://jwall.engineering), the email
signatures, and the standard for README headers. It is part of
[JWall Engineering](https://jwall.engineering). Other repositories and the
site link to the files here instead of copying them, so a change to the brand
reaches every one of them without a pull request.

## Brand V1

Everything in `assets/` is drawn from data: the mark's geometry, the colors,
the type and the layout are all in [`source/brand.toml`](source/brand.toml).
The type and the layout carry over from Brand V0, whose approved logo is kept
unchanged at
[`source/jwall-engineering-logo-original.png`](source/jwall-engineering-logo-original.png);
the mark and the colors are new.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo/jwall-engineering-logo-horizontal-dark.svg">
  <img src="assets/logo/jwall-engineering-logo-horizontal.svg" alt="JWall Engineering LLC horizontal logo" width="480">
</picture>

**The mark** is the sum 1 + 1/2 + 1/4 + 1/8 + … = 2, drawn as a square with an
area of 2. A cut along its diagonal leaves 1 in Blue. The other half is halved
again and again: 1/2 in Brick, 1/4 in Ochre, 1/8 in Sage, 1/16 in Cream, 1/32
in Maroon, then the colors start over. Every piece is the same right triangle,
turning in on itself. The colors run to the edge, with no frame or gutters. It
stands for the company wherever a square is wanted: avatars, favicons, app
icons and the email signature.

<img src="assets/logo/jwall-engineering-logo.svg" alt="The JWall Engineering mark" width="96"> <img src="assets/favicon/jwall-engineering-favicon-32.png" alt="The mark at 32 pixels" width="32"> <img src="assets/favicon/jwall-engineering-favicon-16.png" alt="The mark at 16 pixels" width="16">

## Assets

Every path below is **published**: other repositories and the site link to
it on `main`, so it is never moved, renamed or removed. What is drawn at a
path can change freely. The raw URL of any asset is
`https://raw.githubusercontent.com/JWall-Engineering/jwall-engineering-branding/main/<path>`.

Use the SVG where the place supports it and the PNG where it does not. The
SVGs are true vectors: the letters are the font's outlines, so they need no
font installed.

| Asset | Path | Size | Used for |
|---|---|---|---|
| Mark | [`assets/logo/jwall-engineering-logo.svg`](assets/logo/jwall-engineering-logo.svg), [`.png`](assets/logo/jwall-engineering-logo.png) | 1024 × 1024, edge to edge | The standalone icon: app icons, documentation sites, social profiles, internal tools |
| Horizontal logo | [`assets/logo/jwall-engineering-logo-horizontal.svg`](assets/logo/jwall-engineering-logo-horizontal.svg), [`.png`](assets/logo/jwall-engineering-logo-horizontal.png) | 1441 × 400, transparent | The full logo on light backgrounds: Charcoal letters |
| Horizontal logo, dark | [`assets/logo/jwall-engineering-logo-horizontal-dark.svg`](assets/logo/jwall-engineering-logo-horizontal-dark.svg), [`.png`](assets/logo/jwall-engineering-logo-horizontal-dark.png) | 1441 × 400, transparent | The full logo on dark backgrounds: Cream letters |
| Avatar | [`assets/avatar/jwall-engineering-avatar.png`](assets/avatar/jwall-engineering-avatar.png) | 1024 × 1024, Paper background | The `JWall-Engineering` organization picture, and the logo of each of its GitHub Apps: JWall Engineering Releases, Comments, Upgrades and Deployments |
| README banner | [`assets/banner/jwall-engineering-readme-banner.png`](assets/banner/jwall-engineering-readme-banner.png), [`.svg`](assets/banner/jwall-engineering-readme-banner.svg) | 1280 × 320 | The first line of every JWall Engineering README, and the organization profile. Carries the line "© 2026 JWall Engineering LLC" |
| Social preview | [`assets/social/jwall-engineering-social-preview.png`](assets/social/jwall-engineering-social-preview.png) | 1280 × 640, opaque | Each repository's social preview image (Settings → General → Social preview) |
| Favicon | [`assets/favicon/jwall-engineering-favicon.ico`](assets/favicon/jwall-engineering-favicon.ico) | 16, 32 and 48 | The site's browser tab icon, for browsers and tools that ask for `favicon.ico` |
| Favicon | [`assets/favicon/jwall-engineering-favicon-16.png`](assets/favicon/jwall-engineering-favicon-16.png), [`-32`](assets/favicon/jwall-engineering-favicon-32.png), [`-64`](assets/favicon/jwall-engineering-favicon-64.png) | 16, 32 and 64 square | The same icon as PNGs, for standard and high-density screens |
| Apple touch icon | [`assets/favicon/jwall-engineering-favicon-180.png`](assets/favicon/jwall-engineering-favicon-180.png) | 180 × 180, Paper background | Home screens and bookmarks |
| Signature icon | [`assets/email/jwall-engineering-signature-icon.png`](assets/email/jwall-engineering-signature-icon.png) | 128 × 128, shown at 64 | The mark in the email signature; see [email/](email/README.md) |
| Palette | [`assets/palette/jwall-engineering-palette.json`](assets/palette/jwall-engineering-palette.json) | | The colors below as JSON, for the site and any tool that needs them |

The favicons are drawn on the pixel grid: every corner of every triangle falls
on a whole pixel, so the mark stays crisp at 16 and 32. The smallest ones draw
fewer pieces, five at 16 pixels and seven at 32, because the rest would be
specks. The Apple touch icon leaves a margin for the corners iOS rounds off.

The avatar keeps the mark well inside the circle GitHub crops avatars to:
`scripts/render.py` refuses to draw it if the mark's corners reach past 80%
of the circle's radius. When a GitHub App asks for a badge background color,
use Paper, `#FFFFFF`. GitHub keeps its own copy of an avatar, an App logo
and a social preview, so after a redraw upload each again; everything else
here is linked and updates by itself.

To use the favicons on the site, link them from its `<head>`:

```html
<link rel="icon" href="https://raw.githubusercontent.com/JWall-Engineering/jwall-engineering-branding/main/assets/favicon/jwall-engineering-favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" type="image/png" sizes="32x32" href="https://raw.githubusercontent.com/JWall-Engineering/jwall-engineering-branding/main/assets/favicon/jwall-engineering-favicon-32.png">
<link rel="icon" type="image/png" sizes="64x64" href="https://raw.githubusercontent.com/JWall-Engineering/jwall-engineering-branding/main/assets/favicon/jwall-engineering-favicon-64.png">
<link rel="apple-touch-icon" sizes="180x180" href="https://raw.githubusercontent.com/JWall-Engineering/jwall-engineering-branding/main/assets/favicon/jwall-engineering-favicon-180.png">
```

The site should serve its own copy of `favicon.ico` at its root too, where
browsers look without being told.

## README headers

Every JWall Engineering repository's README opens with the same three
parts, in this order:

1. **The shared banner**, linked to the organization. Link to it; never copy
   it into the repository, or a change to the brand will not reach it.
2. **The repository's name** as the only level-one heading.
3. **The repository's own badges**, one per line in a single paragraph. Which
   badges a repository shows is its own choice. Use
   [shields.io](https://shields.io) badges in the default flat style, or the
   GitHub Actions badge for CI, and put them in this order where they apply:
   package or registry version, release, CI, license, then anything else the
   repository adds.

Then one paragraph that says what the repository is, linking to
[JWall Engineering](https://jwall.engineering).

Copy this block and replace `<repo>` and the badges:

```markdown
[![JWall Engineering](https://raw.githubusercontent.com/JWall-Engineering/jwall-engineering-branding/main/assets/banner/jwall-engineering-readme-banner.png)](https://github.com/JWall-Engineering)

# <repo>

[![GitHub release](https://img.shields.io/github/v/release/JWall-Engineering/<repo>?label=release)](https://github.com/JWall-Engineering/<repo>/releases/latest)
[![CI](https://github.com/JWall-Engineering/<repo>/actions/workflows/ci.yml/badge.svg?event=pull_request)](https://github.com/JWall-Engineering/<repo>/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/JWall-Engineering/<repo>/blob/main/LICENSE)

What this repository is, in one paragraph. It is part of [JWall Engineering](https://jwall.engineering).
```

The banner and badges use Markdown image syntax with absolute URLs, not HTML
or relative paths, so every place that renders a README (GitHub, package
registries, mirrors) shows the header the same way.

## Palette and type

| Name | Hex | Use |
|---|---|---|
| Charcoal | `#131615` | The letters on light backgrounds |
| Blue | `#2E6F8E` | The mark's largest piece; links and the company name in the email signature |
| Brick | `#D9553B` | The mark's second piece |
| Ochre | `#EFAE4A` | The mark's third piece |
| Sage | `#8FBFB8` | The mark's fourth piece |
| Cream | `#F8EBD7` | The mark's fifth piece, and the letters on dark backgrounds |
| Maroon | `#8C2F2A` | The mark's sixth piece |
| Gray | `#8B8E8F` | Secondary text such as the site under the social preview; not in the mark |
| Paper | `#FFFFFF` | The ground of the banner, the social preview, the avatar and the Apple touch icon |

The brand is flat color: no gradients, shadows or effects. Charcoal on Paper
is 18:1 and Blue on Paper 5.5:1, both fine for any text. Gray on Paper is only
3.3:1, so it is for large or secondary text, never for anything that must be
read small.

**Light and dark backgrounds.** On light backgrounds use the horizontal logo
as is. On dark ones use the dark variant, whose letters are Cream (16:1 on
GitHub's dark theme). The mark is the same in both: none of the colors on its
edge is close to white or black, so its square holds on either. The README
banner is one opaque Paper card, so it reads on both of GitHub's themes
without needing a variant: on the light theme it is the page, on the dark
theme a white card.

**Type** is [Montserrat](https://fonts.google.com/specimen/Montserrat), the
typeface of the first approved logo, in two settings measured from it:

- **JWall**: weight 750, tracking −0.025 em.
- **Engineering LLC**: weight 540, tracking −0.012 em, about Medium. The site
  and copyright lines are set the same way.

Elsewhere, such as the site or documents, use Montserrat at Regular for text
and Bold for headings. Where Montserrat cannot be loaded, as in email, use
Arial or Helvetica.

The variable font is `fonts/Montserrat-Variable.ttf`, from Google Fonts, under
the SIL Open Font License in `fonts/Montserrat-OFL.txt`.

## Email signatures

A full signature for new messages and a compact, text-only one for replies,
both in HTML for Zoho Mail, are in [`email/`](email/README.md) with a local
preview and setup steps.

## Changing the brand

Every file in `assets/` and `email/` is drawn by
[`scripts/render.py`](scripts/render.py) from three sources:
[`source/brand.toml`](source/brand.toml), which holds the name, the type
settings, the mark's geometry, the logo's layout and the palette;
[`source/signature.toml`](source/signature.toml), which holds the signature's
details; and the font in `fonts/`. Each image is drawn once as SVG, and its
PNG is rasterized from that SVG, so the two never drift. Never edit an output
by hand; change a source and render again:

```sh
uv run scripts/render.py           # writes every asset and signature
scripts/check.sh                   # the same checks as CI
```

CI fails when a published path is missing or has the wrong size, and when a
committed file no longer matches what the script draws. A redrawn asset is a
`feat`; moving or removing a published path is a breaking change (`feat!`)
and needs every repository that links to it updated first. Look at a redrawn
asset on GitHub's light and dark themes before opening the pull request.

**Replacing the brand.** When a designer delivers the next identity, keep
every published path and redraw what is at it:

1. Put any new approved artwork in `source/`.
2. Change the palette, font and type settings in `source/brand.toml`, and the
   font in `fonts/`.
3. If the new mark is not the halved triangles, replace `triangles()` in
   `scripts/render.py`; if the logo's layout changes, replace `lockup()` and
   the `[lockup]` values. Every asset is drawn through those two functions.
   Should the designer hand over finished files instead, have `render.py`
   copy them to the published paths.
4. Render, check, and upload the avatar, the App logos and the social
   previews to GitHub again, and paste the signatures into Zoho again.

The banner, logos, favicons and signature icon update everywhere they are
linked as soon as the change is on `main`.

## License

Everything here, the artwork included, is MIT licensed; see
[LICENSE](LICENSE). The font keeps its own SIL Open Font License. The MIT
license covers the copyright, not the name: the JWall Engineering name, the
logo and the triangles mark identify JWall Engineering LLC.

Contribution rules are in [CONTRIBUTING.md](CONTRIBUTING.md); the rules for
coding agents are in [AGENTS.md](AGENTS.md).
