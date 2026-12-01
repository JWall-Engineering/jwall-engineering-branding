# Email signatures

Two HTML signatures for Zoho Mail, in the JWall Engineering colors:

| File | Use |
|---|---|
| [`signature.html`](signature.html) | New messages: the mark, a gray divider, then name, title, company, email, location and links |
| [`signature-compact.html`](signature-compact.html) | Replies and forwards: name, title, company and email, as text only |
| [`signature-preview.html`](signature-preview.html) | Both, in a browser: on light, under a simulated dark mode, and with images blocked |

All three are written by `scripts/render.py`; do not edit them here. The
details (name, title, email, location, links) are in
[`source/signature.toml`](../source/signature.toml), the markup in
[`source/email/`](../source/email) and the colors in
[`source/brand.toml`](../source/brand.toml). Change those, then run
`uv run scripts/render.py`.

The signatures are built for email clients, which render far less than a
browser: one table with inline styles, Arial, no scripts, no stylesheets, no
SVG and no embedded images. The text carries every detail, so a reader who
blocks images loses only the mark. The colors are the brand's Charcoal and
Blue on whatever the client's background is; clients that switch to dark mode
recolor them, and the mark is drawn on its own Charcoal frame, so it holds up
on either.

## The hosted icon

Email clients cannot see files on your computer, so the full signature loads
its icon from a public HTTPS URL, `[icon] url` in `source/signature.toml`:

```
https://raw.githubusercontent.com/JWall-Engineering/jwall-engineering-branding/main/assets/email/jwall-engineering-signature-icon.png
```

That URL serves the icon once this repository's `main` has it, and it is a
published path, so it will not move. It is 128 × 128 and shown at 64 × 64,
sharp on high-density screens.

GitHub's raw file host is not built to serve images to email: it is
rate-limited and some mail filters treat it with suspicion. When the site
can host the file, copy the icon there (for example to
`https://jwall.engineering/email/signature-icon.png`), set `[icon] url` to
it, render again, and paste the signature into Zoho again.

## Preview

Open the preview in a browser:

```sh
open email/signature-preview.html
```

The preview loads the icon from this repository, so it works before the
hosted URL is live. The signature files themselves always use the hosted URL.

## Set up in Zoho Mail

Zoho's labels move between releases; these are the steps as of late 2026.

1. **Create the full signature.** In Zoho Mail, open **Settings** (the gear),
   then **Signatures**, and add a signature named *JWall Engineering, full*.
   In the editor, choose **Insert HTML** (under the editor's **…** or `</>`
   menu), paste the whole contents of `signature.html`, and insert it. If the
   editor offers no HTML option, open `signature-preview.html` in a browser,
   select the signature under *Full signature, for new messages*, copy it and
   paste it into the editor; the formatting comes with it.
2. **Check the icon.** The mark should show in the editor. If it shows a
   broken image, the hosted URL is not live yet; see "The hosted icon". Do
   not upload the icon into Zoho's editor instead: Zoho would attach or embed
   it, which is what this signature avoids.
3. **Create the compact signature** the same way from
   `signature-compact.html`, named *JWall Engineering, compact*.
4. **Use the full one for new messages.** In the signature settings,
   associate *JWall Engineering, full* with `jimmy@jwall.engineering` for
   **New mail**.
5. **Use the compact one for replies.** Associate *JWall Engineering,
   compact* with the same address for **Reply / Forward**, and place it above
   the quoted text so it is not buried in long threads.
6. **Test.** Send a new message and a reply from Zoho to at least one Gmail
   address and one Outlook or Apple Mail address, then check each on desktop
   and phone, in light and dark mode, and once with images turned off. The
   divider, the colors and the links should all survive; with images off,
   every detail should still read.

## When something changes

- New details, such as a LinkedIn URL: set them in
  `source/signature.toml` (`[links] linkedin`), render, and paste both
  signatures into Zoho again. Zoho keeps a copy; it does not follow this
  file.
- A new brand: the colors and the mark follow `source/brand.toml` on the
  next render. The icon at the hosted URL changes as soon as `main` does,
  even in signatures already in Zoho.
