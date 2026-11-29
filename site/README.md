# Site source for dwg-site-kit

This folder lets [dwg-site-kit](https://github.com/matthias-wong-dev/dwg-site-kit)
build principlesofdataengineering.org, as the `pode` site. The Hugo build at the
repository root still publishes the live site until this replaces it.

- `pages/` — hand-authored pages: `/` (the hub) and `/book/`.
- `templates/` — `base.html` (extends the kit's `_layout.html`), nav, footer,
  `chapter.html` and `contents.html`.
- `static/assets/` — this site's CSS and the code-block script.
- `adapter.py` — the book's sub-compiler. It reads `../content/docs` (the same
  Markdown `book/book.py` uses), renders each chapter at the `url:` in its front
  matter, renders the part pages and `/docs/`, and copies `../static/` to the
  site root so `/downloads/...`, favicons and the agent skill keep their URLs.

Chapter heading ids follow Hugo's rules, so existing `#anchor` links still work.

From the platform root:

```bash
.venv/bin/dwg-build pode
.venv/bin/dwg-validate schema --site pode
.venv/bin/dwg-build dev --site pode   # then serve .published/dev/pode on :8083
```
