# Website

`site/build.py` builds principlesofdataengineering.org. GitHub Pages publishes
it through `.github/workflows/gh-pages.yml`. On pull requests the workflow only
builds and checks links; it doesn't deploy.

```bash
python -m pip install -r site/requirements.txt
python site/build.py --check        # writes ./public and checks every internal link
python -m http.server -d public     # preview at http://localhost:8000
```

- `pages/` holds hand-authored Jinja pages: `index.html` is `/`, and includes the book's landing (`/book/` redirects to `/#book`).
  Without `pages/index.html`, `content/_index.md` is the home page at `/`.
- `../content/essays` holds the essays, in Markdown, each published at the `url:` in its front matter. A subdirectory, such as `contract/`, is a series: its pages are ordered by `weight` and share a contents list and pager.
- `templates/` holds `base.html`, the nav and footer, `chapter.html`, `contents.html` and `404.html`.
- `static/` holds this site's CSS and scripts. The repository's root `static/`
  (favicons, downloads, the agent skill, `robots.txt`) is copied to the site root.
- The book is `../content/docs`, the same Markdown that `book/book.py` uses.
  Each chapter is published at the `url:` in its front matter. Heading ids
  follow Hugo's rules, so existing `#anchor` links keep working.
