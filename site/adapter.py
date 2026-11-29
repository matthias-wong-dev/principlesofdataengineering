"""Principles of Data Engineering site adapter for dwg-site-kit.

The kit builds this site's hand-authored pages (``site/pages``). This adapter
is the sub-compiler for the book: it reads the book's Markdown under
``content/docs`` (the same files ``book/book.py`` reads for the PDF and EPUB)
and renders every chapter at the URL its front matter already declares, so
every existing link to ``/docs/...`` keeps working.

It also copies the repository's root ``static/`` files (favicons, downloads,
agent skill) to the site root, so those URLs keep working too.
"""

from __future__ import annotations

import re
import shutil
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import yaml
from markdown_it import MarkdownIt

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = REPO_ROOT / "content" / "docs"
ROOT_STATIC_DIR = REPO_ROOT / "static"

# Files under the repository's static/ that the kit already writes itself.
ROOT_STATIC_SKIP = {"robots.txt", ".DS_Store"}

SHORTCODE_LINE_RE = re.compile(r"^\s*\{\{<\s*/?\s*svg\s*>\}\}\s*$", re.MULTILINE)
ANY_SHORTCODE_RE = re.compile(r"\{\{[<%].*?[%>]\}\}")
CUSTOM_ID_RE = re.compile(r"\s*\{#([A-Za-z0-9_-]+)\}\s*$")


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


def markdown_renderer() -> MarkdownIt:
    markdown = MarkdownIt(
        "commonmark",
        {"html": True, "linkify": False, "typographer": True},
    ).enable(["table", "strikethrough", "replacements", "smartquotes"])
    markdown.core.ruler.push("hugo_heading_ids", heading_ids_rule)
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
    body = SHORTCODE_LINE_RE.sub("", body)
    leftover = ANY_SHORTCODE_RE.search(body)
    if leftover:
        raise ValueError(f"{source} contains an unsupported Hugo shortcode {leftover.group(0)}")

    tokens = markdown.parse(body)
    toc = []
    for index, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h2":
            toc.append({"id": token.attrGet("id"), "title": tokens[index + 1].content.strip()})
    html = markdown.renderer.render(tokens, markdown.options, {})
    html = html.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    return html, toc


# --------------------------------------------------------------------------
# Kit hooks
# --------------------------------------------------------------------------


def chapter_view(chapter: Chapter) -> dict[str, Any]:
    return {
        "title": chapter.title,
        "url": chapter.url,
        "lede": chapter.lede,
        "description": chapter.description,
        "part": chapter.part.title if chapter.part else "",
    }


def build_context(data: dict[str, Any], **_: Any) -> dict[str, Any]:
    """Book structure for hand-authored pages (contents, chapter carousel)."""

    parts = load_book()
    return {
        "book_parts": [
            {"title": p.title, "url": p.url, "chapters": [chapter_view(c) for c in p.chapters]}
            for p in parts
        ],
        "book_chapters": [chapter_view(c) for p in parts for c in p.chapters],
    }


def copy_root_static(output_dir: Path) -> None:
    if not ROOT_STATIC_DIR.exists():
        return
    for path in ROOT_STATIC_DIR.rglob("*"):
        rel = path.relative_to(ROOT_STATIC_DIR)
        if path.name in ROOT_STATIC_SKIP:
            continue
        target = output_dir / rel
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)


def render_generated_pages(
    *,
    env: Any,
    output_dir: Path,
    context: dict[str, Any],
    site_origin: str,
    origins: dict[str, str],
    write_html: Callable[[Path, str], None],
) -> None:
    # Imported here so the adapter module stays importable on its own (tests).
    from dwg_site_kit.build import page_context

    copy_root_static(output_dir)

    parts = load_book()
    markdown = markdown_renderer()
    template = env.get_template("templates/chapter.html")

    for part in parts:
        for chapter in part.chapters:
            chapter.html, chapter.toc = render_chapter_markdown(chapter.body, chapter.source, markdown)

    nav = [
        {
            "title": p.title,
            "chapters": [{"title": c.title, "url": c.url} for c in p.chapters],
        }
        for p in parts
    ]

    for part in parts:
        for number, chapter in enumerate(part.chapters, start=1):
            page = page_context(
                "pode",
                chapter.url,
                {
                    "title": f"{chapter.title} • Principles of Data Engineering",
                    "description": chapter.description,
                    "og_type": "article",
                    "og_image": f"{site_origin}/og.png",
                },
                {},
            )
            page.update(context)
            page.update(
                {
                    "body_class": "site-page chapter-page",
                    "chapter": chapter,
                    "chapter_number": number,
                    "part": part,
                    "nav": nav,
                    "current_url": chapter.url,
                }
            )
            html = template.render(**page)
            write_html(output_dir / chapter.url.strip("/") / "index.html", html)

    # Part pages and /docs/ existed on the Hugo site, so they keep a page:
    # a contents listing for that part, or for the whole book.
    contents_template = env.get_template("templates/contents.html")
    listings = [(part.url, part.title, [part]) for part in parts]
    listings.append(("/docs/", "Contents", parts))
    for url, title, listed in listings:
        page = page_context(
            "pode",
            url,
            {
                "title": f"{title} • Principles of Data Engineering",
                "description": "Contents of Principles of Data Engineering.",
                "og_image": f"{site_origin}/og.png",
            },
            {},
        )
        page.update(context)
        page.update({"body_class": "site-page contents-page", "heading": title, "listed_parts": listed})
        write_html(output_dir / url.strip("/") / "index.html", contents_template.render(**page))


def default_meta(*, rel_name: str, site_name: str, origins: dict[str, str]) -> dict[str, str] | None:
    origin = origins["pode"]
    meta = {
        "index.html": {
            "title": "Principles of Data Engineering",
            "description": "Data engineering needs a theory and a contract.",
        },
        "book.html": {
            "title": "The book • Principles of Data Engineering",
            "description": "A guide to building data representations that make business reality visible.",
        },
    }.get(rel_name)
    if meta is None:
        return None
    return {**meta, "og_image": f"{origin}/og.png"}
