"""Build principlesofdataengineering.org.

A small standalone static-site builder, published by GitHub Pages:

    python site/build.py                       # writes ./public
    python site/build.py --out public --check  # also checks every internal link

- ``site/pages/*.html`` are hand-authored Jinja pages (``index.html`` is ``/``,
  the book's landing is part of ``/``). Without ``index.html``, ``content/_index.md`` is ``/``.
- Every chapter under ``content/docs`` (the same Markdown ``book/book.py`` reads
  for the PDF and EPUB) is rendered with ``templates/chapter.html`` at the
  ``url:`` in its front matter, so existing ``/docs/...`` links keep working.
  Heading ids follow Hugo's rules, so existing ``#anchor`` links do too.
- Essays under ``content/essays`` are rendered with ``templates/essay.html``
  at the ``url:`` in their front matter, with redirects from any ``aliases``.
- Part pages and ``/docs/`` are rendered as contents listings.
- ``static/`` at the repository root (favicons, downloads, agent skill, robots)
  is copied to the site root; ``site/static`` adds this site's CSS and scripts.
"""

from __future__ import annotations

import argparse
import hashlib
import html as html_lib
import re
import shutil
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markdown_it import MarkdownIt

SITE_DIR = Path(__file__).resolve().parent
REPO_ROOT = SITE_DIR.parent
CONTENT_DIR = REPO_ROOT / "content" / "docs"
LANDING_SOURCE = REPO_ROOT / "content" / "_index.md"
ESSAYS_DIR = REPO_ROOT / "content" / "essays"
ROOT_STATIC_DIR = REPO_ROOT / "static"
SITE_STATIC_DIR = SITE_DIR / "static"
DEFAULT_BASE_URL = "https://principlesofdataengineering.org"

SVG_BLOCK_RE = re.compile(r"^\s*\{\{<\s*svg\s*>\}\}\s*$(.*?)^\s*\{\{<\s*/\s*svg\s*>\}\}\s*$", re.MULTILINE | re.DOTALL)
SVG_PLACEHOLDER = "<!--pd-svg-{}-->"
ALERT_RE = re.compile(r"^\[!([A-Za-z]+)\]\s*$")
ANY_SHORTCODE_RE = re.compile(r"\{\{[<%].*?[%>]\}\}")
CUSTOM_ID_RE = re.compile(r"\s*\{#([A-Za-z0-9_-]+)\}\s*$")

# The essays, as cards on the home page and under each essay ("Read next").
ESSAY_CARDS = [
    {"url": "/premise/", "label": "01 · Premise", "title": "Premise",
     "summary": "Data engineering lacks a theory and a contract."},
    {"url": "/theory/", "label": "02 · Essay", "title": "Towards a theory of data engineering",
     "summary": "An understanding of the field that outlasts its technology."},
    {"url": "/contract/", "label": "03 · Open specification", "title": "The data engineering contract",
     "summary": "What a framework must satisfy to be a data engineering framework, whatever the language or engine."},
    {"url": "/open-source/", "label": "04 · Open source", "title": "Open-source implementation",
     "summary": "An expectation for data engineering frameworks."},
]

PAGE_META = {
    "index.html": {
        "title": "Principles of Data Engineering",
        "description": "A guide to building data representations that make business reality visible.",
    },
    "search.html": {
        "title": "Search • Principles of Data Engineering",
        "description": "Search Principles of Data Engineering.",
    },
}


# --------------------------------------------------------------------------
# The book's structure
# --------------------------------------------------------------------------


@dataclass
class Chapter:
    title: str
    url: str
    weight: int
    lede: str
    description: str
    source: Path
    body: str
    label: str = ""
    aliases: list[str] = field(default_factory=list)
    part: "Part | None" = None
    html: str = ""
    toc: list[dict[str, str]] = field(default_factory=list)
    prev: "Chapter | None" = None
    next: "Chapter | None" = None


@dataclass
class Part:
    title: str
    url: str
    weight: int
    chapters: list[Chapter] = field(default_factory=list)


def split_front_matter(path: Path) -> tuple[dict[str, Any], str]:
    source = path.read_text(encoding="utf-8")
    if not source.startswith("---"):
        raise ValueError(f"{path} is missing YAML front matter")
    _, front_matter, body = source.split("---", 2)
    metadata = yaml.safe_load(front_matter) or {}
    if not isinstance(metadata, dict):
        raise ValueError(f"{path} front matter must be a mapping")
    return metadata, body


def normalise_url(value: str, path: Path) -> str:
    url = str(value).strip()
    if not url.startswith("/docs/"):
        raise ValueError(f"{path} url must start with /docs/: {url!r}")
    return url if url.endswith("/") else f"{url}/"


def load_book(content_dir: Path = CONTENT_DIR) -> list[Part]:
    """Read parts (folders with ``_index.md``) and their chapters, in book order."""

    parts: list[Part] = []
    for part_dir in sorted(p for p in content_dir.iterdir() if p.is_dir()):
        index = part_dir / "_index.md"
        if not index.exists():
            continue
        meta, _ = split_front_matter(index)
        if meta.get("draft"):
            continue
        part = Part(
            title=str(meta["title"]),
            url=normalise_url(meta["url"], index),
            weight=int(meta.get("weight", 0)),
        )
        for path in sorted(part_dir.glob("*.md")):
            if path.name == "_index.md":
                continue
            meta, body = split_front_matter(path)
            if meta.get("draft"):
                continue
            if "url" not in meta:
                raise ValueError(f"{path} must declare url in front matter")
            chapter = Chapter(
                title=str(meta["title"]),
                url=normalise_url(meta["url"], path),
                weight=int(meta.get("weight", 0)),
                lede=str(meta.get("lede", "")),
                description=str(meta.get("description", meta.get("lede", ""))),
                source=path,
                label=str(meta.get("label", "")),
                aliases=[normalise_url(a, path) for a in (meta.get("aliases") or [])],
                body=body,
                part=part,
            )
            part.chapters.append(chapter)
        part.chapters.sort(key=lambda c: (c.weight, c.source.name))
        parts.append(part)
    parts.sort(key=lambda p: (p.weight, p.url))

    seen: dict[str, Path] = {}
    ordered = [c for p in parts for c in p.chapters]
    for chapter in ordered:
        if chapter.url in seen:
            raise ValueError(f"duplicate url {chapter.url}: {seen[chapter.url]} and {chapter.source}")
        seen[chapter.url] = chapter.source
    for previous, current in zip(ordered, ordered[1:]):
        previous.next = current
        current.prev = previous
    return parts


# --------------------------------------------------------------------------
# Markdown, rendered the way the current Hugo site renders it
# --------------------------------------------------------------------------


def hugo_anchor(text: str) -> str:
    """Heading id as Hugo/goldmark's default ("github") style produces it."""

    out = []
    for char in text.strip().lower():
        if char in "-_":
            out.append(char)
        elif char.isspace():
            out.append("-")
        elif unicodedata.category(char)[0] in ("L", "N"):
            out.append(char)
    return "".join(out)


def heading_ids_rule(state: Any) -> None:
    used: dict[str, int] = {}
    tokens = state.tokens
    for index, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        inline = tokens[index + 1]
        custom = None
        if inline.children:
            last = inline.children[-1]
            if last.type == "text":
                match = CUSTOM_ID_RE.search(last.content)
                if match:
                    custom = match.group(1)
                    last.content = last.content[: match.start()]
                    inline.content = CUSTOM_ID_RE.sub("", inline.content)
        if custom:
            anchor = custom
        else:
            plain = "".join(
                child.content for child in (inline.children or []) if child.type in ("text", "code_inline")
            )
            anchor = hugo_anchor(plain) or "heading"
            if anchor in used:
                used[anchor] += 1
                anchor = f"{anchor}-{used[anchor]}"
        used.setdefault(anchor, 0)
        token.attrSet("id", anchor)


def alerts_rule(state: Any) -> None:
    """``> [!NOTE]`` blockquotes (GitHub/Hugo alert syntax) become ``<blockquote class="pd-note">``."""

    tokens = state.tokens
    for index, token in enumerate(tokens):
        if token.type != "blockquote_open" or index + 2 >= len(tokens):
            continue
        para, inline = tokens[index + 1], tokens[index + 2]
        if para.type != "paragraph_open" or inline.type != "inline" or not inline.children:
            continue
        first = inline.children[0]
        match = ALERT_RE.match(first.content) if first.type == "text" else None
        if not match:
            continue
        kind = match.group(1).lower()
        token.attrSet("class", f"pd-note pd-note-{kind}")
        rest = inline.children[1:]
        if rest and rest[0].type in ("softbreak", "hardbreak"):
            rest = rest[1:]
        inline.children = rest
        inline.content = inline.content.split("\n", 1)[1] if "\n" in inline.content else ""
        if not rest:  # the marker was a paragraph of its own
            para.hidden = tokens[index + 3].hidden = True


def markdown_renderer() -> MarkdownIt:
    markdown = MarkdownIt(
        "commonmark",
        {"html": True, "linkify": False, "typographer": True},
    ).enable(["table", "strikethrough", "replacements", "smartquotes"])
    markdown.core.ruler.push("hugo_heading_ids", heading_ids_rule)
    markdown.core.ruler.push("alerts", alerts_rule)
    markdown.add_render_rule("fence", render_fence)
    return markdown


def render_fence(renderer: Any, tokens: list[Any], idx: int, options: Any, env: Any) -> str:
    """Code blocks as ``<pre><code class="language-x">``; the language is lower-cased
    so ``DAX`` and ``SQL`` match the page script that highlights and wraps them."""

    from markdown_it.common.utils import escapeHtml

    token = tokens[idx]
    language = (token.info.strip().split() or [""])[0].lower()
    attrs = f' class="language-{escapeHtml(language)}" data-lang="{escapeHtml(language)}"' if language else ""
    return f'<pre tabindex="0"><code{attrs}>{escapeHtml(token.content)}</code></pre>\n'


def render_chapter_markdown(body: str, source: Path, markdown: MarkdownIt) -> tuple[str, list[dict[str, str]]]:
    # Inline SVG figures are set aside before parsing: a blank line inside one would
    # otherwise end the HTML block and turn the rest of the figure into Markdown.
    figures: list[str] = []

    def set_aside(match: re.Match[str]) -> str:
        figures.append(match.group(1).strip())
        return f"\n{SVG_PLACEHOLDER.format(len(figures) - 1)}\n"

    body = SVG_BLOCK_RE.sub(set_aside, body)
    leftover = ANY_SHORTCODE_RE.search(body)
    if leftover:
        raise ValueError(f"{source} contains an unsupported Hugo shortcode {leftover.group(0)}")

    tokens = markdown.parse(body)
    toc = []
    for index, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h2":
            title = re.sub(r"<[^>]+>", "", tokens[index + 1].content).strip()  # inline HTML, e.g. the I ♥ Gov heart
            toc.append({"id": token.attrGet("id"), "title": title})
    html = markdown.renderer.render(tokens, markdown.options, {})
    html = html.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    for number, svg in enumerate(figures):
        html = html.replace(SVG_PLACEHOLDER.format(number), f'<div class="pd-figure">{svg}</div>')
    return html, toc



# --------------------------------------------------------------------------
# Site build
# --------------------------------------------------------------------------


def chapter_view(chapter: Chapter) -> dict[str, Any]:
    return {
        "title": chapter.title,
        "url": chapter.url,
        "lede": chapter.lede,
        "description": chapter.description,
        "part": chapter.part.title if chapter.part else "",
    }


def copy_tree(source: Path, destination: Path) -> None:
    if not source.exists():
        return
    for path in source.rglob("*"):
        if path.name == ".DS_Store":
            continue
        target = destination / path.relative_to(source)
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)


REDIRECT_PAGE = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Moved: {title}</title>
    <link rel="canonical" href="{canonical}">
    <meta name="robots" content="noindex">
    <meta http-equiv="refresh" content="0; url={target}">
    <script>location.replace("{target}" + location.hash);</script>
  </head>
  <body>
    <p>This page has moved to <a href="{target}">{title}</a>.</p>
  </body>
</html>
"""


def write_page(out: Path, url: str, html: str) -> None:
    target = out / url.strip("/") / "index.html" if url != "/" else out / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")


def build(out: Path, base_url: str) -> list[str]:
    base_url = base_url.rstrip("/")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    copy_tree(ROOT_STATIC_DIR, out)
    copy_tree(SITE_STATIC_DIR, out)
    cname = REPO_ROOT / "CNAME"
    if cname.exists():
        shutil.copy2(cname, out / "CNAME")
    (out / ".nojekyll").write_text("", encoding="utf-8")

    def asset_url(path: str) -> str:
        file = out / path.lstrip("/")
        digest = hashlib.md5(file.read_bytes()).hexdigest()[:8] if file.exists() else "missing"
        return f"{path}?v={digest}"

    env = Environment(
        loader=FileSystemLoader([SITE_DIR / "pages", SITE_DIR / "templates"]),
        autoescape=select_autoescape(["html", "xml"]),
    )
    env.globals["asset_url"] = asset_url
    env.globals["absolute_url"] = lambda path="/": f"{base_url}{path}"

    parts = load_book()
    markdown = markdown_renderer()
    for part in parts:
        for chapter in part.chapters:
            chapter.html, chapter.toc = render_chapter_markdown(chapter.body, chapter.source, markdown)

    book_parts = [
        {"title": p.title, "url": p.url, "chapters": [chapter_view(c) for c in p.chapters]} for p in parts
    ]
    shared = {
        "essay_cards": ESSAY_CARDS,
        "book_parts": book_parts,
        "book_chapters": [c for p in book_parts for c in p["chapters"]],
    }
    urls: list[str] = []

    def page_context(url: str, title: str, description: str, **extra: Any) -> dict[str, Any]:
        return {**shared, "title": title, "description": description, "canonical_url": f"{base_url}{url}", **extra}

    # Hand-authored pages.
    for source in sorted((SITE_DIR / "pages").glob("*.html")):
        url = "/" if source.name == "index.html" else f"/{source.stem}/"
        meta = PAGE_META.get(source.name, {"title": "Principles of Data Engineering", "description": ""})
        html = env.get_template(source.name).render(**page_context(url, meta["title"], meta["description"], current_url=url))
        write_page(out, url, html)
        urls.append(url)

    # The landing page: content/_index.md, unless site/pages/index.html takes "/".
    if "/" not in urls and LANDING_SOURCE.exists():
        _, body = split_front_matter(LANDING_SOURCE)
        body = body.replace("](../docs/", "](/docs/")  # the Hugo home page linked relatively
        landing_html, _ = render_chapter_markdown(body, LANDING_SOURCE, markdown)
        meta = PAGE_META["index.html"]
        html = env.get_template("landing.html").render(
            **page_context("/", meta["title"], meta["description"], current_url="/", landing_html=landing_html)
        )
        write_page(out, "/", html)
        urls.append("/")

    # Chapters.
    nav = [{"title": p.title, "chapters": [{"title": c.title, "url": c.url} for c in p.chapters]} for p in parts]
    chapter_template = env.get_template("chapter.html")
    for part in parts:
        number = 0
        for chapter in part.chapters:
            # A chapter with a label (the opening essay) shows it in place of a number,
            # so the chapters after it keep the numbers they have in the PDF.
            if not chapter.label:
                number += 1
            context = page_context(
                chapter.url,
                f"{chapter.title} • Principles of Data Engineering",
                chapter.description,
                og_type="article",
                body_class="site-page chapter-page",
                chapter=chapter,
                chapter_number=number,
                part=part,
                nav=nav,
                current_url=chapter.url,
            )
            write_page(out, chapter.url, chapter_template.render(**context))
            urls.append(chapter.url)

    # Essays: content/essays/*.md, each at the url in its front matter. The files in a
    # subdirectory (content/essays/contract/) are one series: ordered by ``weight``, with
    # their own contents and a pager, like a short book.
    essay_template = env.get_template("essay.html")
    groups: dict[Path, list[dict[str, Any]]] = {}
    for path in sorted(ESSAYS_DIR.rglob("*.md")) if ESSAYS_DIR.exists() else []:
        meta, body = split_front_matter(path)
        if meta.get("draft"):
            continue
        url = str(meta["url"]).strip()
        url = url if url.endswith("/") else f"{url}/"
        if url in urls:
            raise ValueError(f"{path} url {url} is already taken")
        urls.append(url)
        essay_html, essay_toc = render_chapter_markdown(body, path, markdown)
        groups.setdefault(path.parent, []).append({
            "title": str(meta["title"]),
            "nav_title": str(meta.get("nav_title", meta["title"])),
            "url": url,
            "weight": int(meta.get("weight", 0)),
            "lede": str(meta.get("lede", "")),
            "label": str(meta.get("label", "Essay")),
            "description": str(meta.get("description", meta.get("lede", ""))),
            "aliases": meta.get("aliases") or [],
            "series_order": int(meta.get("series_order", 0)),
            "series_label": meta.get("series_label"),
            "html": essay_html,
            "toc": essay_toc,
        })
    # A series folder may hold a sub-series (content/essays/contract/survey/). Its pages
    # and the parent's share one sidebar: the parent's contents, then each sub-series as
    # a section below. The pager stays within each series.
    series_by_folder: dict[Path, list[dict[str, Any]]] = {}
    first_page: dict[Path, dict[str, Any]] = {}
    for folder, essays in groups.items():
        if folder != ESSAYS_DIR:
            essays.sort(key=lambda e: (e["weight"], e["url"]))
            first_page[folder] = essays[0]
            series_by_folder[folder] = [
                {"title": e["nav_title"], "url": e["url"], "label": e["label"]} for e in essays
            ]

    def sidebar_for(folder: Path) -> list[dict[str, Any]]:
        root = folder.parent if folder.parent in series_by_folder else folder
        # Sub-series follow the parent in the order their first page's ``series_order``
        # gives, then by folder name. A first page may name its own sidebar label.
        subs = sorted(
            (f for f in series_by_folder if f.parent == root),
            key=lambda f: (first_page[f]["series_order"], f.name),
        )
        sections = [root] + subs
        return [
            {
                "title": series_by_folder[f][0]["title"],
                "first_label": first_page[f]["series_label"]
                or ("Introduction" if f == root else "Summary"),
                "items": series_by_folder[f],
            }
            for f in sections
        ]

    for folder, essays in groups.items():
        series = series_by_folder.get(folder)
        sidebar = sidebar_for(folder) if series else None
        if series:
            for i, essay in enumerate(essays):
                essay["prev"] = series[i - 1] if i > 0 else None
                essay["next"] = series[i + 1] if i + 1 < len(series) else None
        for essay in essays:
            context = page_context(
                essay["url"],
                f"{essay['title']} • Principles of Data Engineering",
                essay["description"],
                og_type="article",
                body_class="site-page essay-page",
                essay=essay,
                series=series,
                sidebar=sidebar,
                current_url=essay["url"],
            )
            write_page(out, essay["url"], essay_template.render(**context))
            for alias in essay["aliases"]:
                alias = alias if alias.endswith("/") else f"{alias}/"
                write_page(
                    out,
                    alias,
                    REDIRECT_PAGE.format(
                        title=html_lib.escape(essay["title"]),
                        target=essay["url"],
                        canonical=f"{base_url}{essay['url']}",
                    ),
                )

    # Part pages and /docs/ (they existed on the Hugo site, so they keep a page).
    contents_template = env.get_template("contents.html")
    listings = [(part.url, part.title, [part]) for part in parts] + [("/docs/", "Contents", parts)]
    for url, title, listed in listings:
        context = page_context(
            url,
            f"{title} • Principles of Data Engineering",
            "Contents of Principles of Data Engineering.",
            body_class="site-page contents-page",
            heading=title,
            listed_parts=listed,
        )
        write_page(out, url, contents_template.render(**context))
        urls.append(url)

    # Redirects from a chapter's old URLs (front matter ``aliases``), keeping any #anchor.
    for part in parts:
        for chapter in part.chapters:
            for alias in chapter.aliases:
                write_page(
                    out,
                    alias,
                    REDIRECT_PAGE.format(
                        title=html_lib.escape(chapter.title),
                        target=chapter.url,
                        canonical=f"{base_url}{chapter.url}",
                    ),
                )

    # 404 page for GitHub Pages.
    not_found = env.get_template("404.html").render(
        **page_context("/404.html", "Page not found • Principles of Data Engineering", "Page not found.")
    )
    (out / "404.html").write_text(not_found, encoding="utf-8")

    entries = "".join(f"  <url><loc>{html_lib.escape(base_url + u)}</loc></url>\n" for u in urls)
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}</urlset>\n",
        encoding="utf-8",
    )
    return urls


# --------------------------------------------------------------------------
# Link check
# --------------------------------------------------------------------------

HREF_RE = re.compile(r'(?:href|src)="([^"]+)"')
ID_RE = re.compile(r'\sid="([^"]+)"')


def check_links(out: Path) -> list[str]:
    """Every root-relative link and #anchor in the built site must resolve."""

    pages: dict[str, set[str]] = {}
    for path in out.rglob("*.html"):
        rel = path.relative_to(out).as_posix()
        url = "/" + rel.removesuffix("index.html") if rel.endswith("index.html") else "/" + rel
        pages[url] = set(ID_RE.findall(path.read_text(encoding="utf-8")))

    errors = []
    for path in out.rglob("*.html"):
        rel = path.relative_to(out).as_posix()
        here = "/" + rel.removesuffix("index.html")
        for raw in set(HREF_RE.findall(path.read_text(encoding="utf-8"))):
            href = html_lib.unescape(raw)
            if href == "#" or href.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            target, _, fragment = href.partition("#")
            target = target.split("?", 1)[0] or here
            if not target.startswith("/"):
                errors.append(f"{here}: relative link {href}")
                continue
            if target.endswith("/"):
                if target not in pages:
                    errors.append(f"{here}: missing page {href}")
                elif fragment and fragment not in pages[target]:
                    errors.append(f"{here}: missing anchor {href}")
            elif not (out / unquote(target.lstrip("/"))).exists():
                errors.append(f"{here}: missing file {href}")
    return sorted(errors)


def build_search_index(out: Path) -> None:
    """Index the chapters with Pagefind (only content marked data-pagefind-body)."""

    subprocess.run([sys.executable, "-m", "pagefind", "--site", str(out)], check=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "public")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--check", action="store_true", help="fail if any internal link or anchor is broken")
    parser.add_argument("--no-search", action="store_true", help="skip building the Pagefind search index")
    args = parser.parse_args(argv)

    urls = build(args.out, args.base_url)
    print(f"Built {len(urls)} pages into {args.out}")
    if not args.no_search:
        build_search_index(args.out)
    if args.check:
        errors = check_links(args.out)
        for error in errors:
            print(error, file=sys.stderr)
        if errors:
            print(f"{len(errors)} broken link(s)", file=sys.stderr)
            return 1
        print("All internal links and anchors resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
