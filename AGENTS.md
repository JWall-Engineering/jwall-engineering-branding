# Rules for coding agents

This file restates the repository conventions for coding agents. The
human-facing version, with setup details, is [CONTRIBUTING.md](CONTRIBUTING.md);
the full standard is the
[repository conventions](https://github.com/JWall-Engineering/repository-template/blob/main/repository-conventions.md).

## Non-negotiable

- **Never push to `main`.** Every change reaches `main` through a pull request.
  Direct pushes are blocked by a branch ruleset; do not try to work around it.
- **Commits are a single line**: `type(scope): subject`, at most 100 characters, with a lowercase imperative subject and no trailing period. After that line, only a blank line and `Co-authored-by: Name <email>` trailers are allowed (your attribution trailer is fine). No body text; details go in the pull request description.
  - Types: `feat`, `fix`, `perf`, `revert`, `docs`, `refactor`, `test`, `build`, `ci`, `style`, `chore`. Never invent another.
  - Scope: exactly one of this repository's scopes, listed in `SCOPES` in `commitlint.config.mjs` and in the Scopes table in CONTRIBUTING.md (`assets`, `checks`, `repo`, `deps`, `release`). Never invent one; if none fits, ask.
  - Breaking changes use `!`: `feat(assets)!: move the banner's published path`.
- **Pull request titles are valid commit headers**, scope included. The title becomes the squash-merge commit message.
- **Pull request bodies use the template's sections, in order, every one filled in** (Summary, Why, Changes, Verification, Checklist). Write "n/a" rather than deleting one.

  ```sh
  gh pr create --title "type(scope): subject" --body-file <file>
  ```

- **Merges are squash or rebase only.** History stays linear.
- **Releases are made by merging the Release Please pull request**, which is
  authored by `jwall-engineering-releases[bot]`, the organization's own app.
  Do not create tags or releases by hand, and do not edit `CHANGELOG.md`,
  `version.txt` or `.release-please-manifest.json`.
- **Never move, rename or remove a file in `assets/`.** Every JWall
  Engineering README, the organization profile and the site link to these
  paths on `main`. Redraw an asset at its path instead.
- **Never edit an asset or a signature by hand.** Everything in `assets/`
  and `email/` (except `email/README.md`) is generated. Change
  `source/brand.toml`, `source/signature.toml`, `source/email/` or
  `scripts/render.py`, run `uv run scripts/render.py`, and commit what it
  writes. Never modify `source/jwall-engineering-logo-original.png`, the
  approved logo.
- **Run the checks before opening a pull request:**

  ```sh
  scripts/check.sh
  ```
