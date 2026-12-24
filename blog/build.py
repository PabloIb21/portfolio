"""Build the blog section: blog/posts/*.md -> blog/<slug>.html + blog/index.html.

Run from the portfolio repo root:
    uv run --with markdown python blog/build.py

Pages use the Color Poster tokens (design/system.md) via blog/blog.css and
link back to the one-page portfolio. Front matter: title, subtitle, date,
reading_minutes, tags.
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "blog" / "posts"
OUT_DIR = ROOT / "blog"

FRONT_MATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)

POST_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} — Pablo Ibarra</title>
  <meta name="description" content="{subtitle}">
  <meta property="og:title" content="{title} — Pablo Ibarra">
  <meta property="og:description" content="{subtitle}">
  <meta property="og:type" content="article">
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="stylesheet" href="blog.css">
</head>
<body>
  <header class="blog-head">
    <a class="brand" href="../index.html">Pablo Ibarra <span class="sq" aria-hidden="true">■</span></a>
    <nav class="blog-nav" aria-label="Blog">
      <a href="index.html">Blog</a>
      <a href="../index.html">Portfolio</a>
    </nav>
  </header>
  <main class="post">
    <h1>{title}</h1>
    <p class="subtitle">{subtitle}</p>
    <p class="meta">{date_display} · {reading_minutes} min read · {tags}</p>
    <article>
{body}
    </article>
  </main>
  <footer class="blog-foot">
    <a href="index.html">← All posts</a>
  </footer>
</body>
</html>
"""

INDEX_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Blog — Pablo Ibarra</title>
  <meta name="description" content="Engineering posts: one tradeoff per post, evidence included.">
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="stylesheet" href="blog.css">
</head>
<body>
  <header class="blog-head">
    <a class="brand" href="../index.html">Pablo Ibarra <span class="sq" aria-hidden="true">■</span></a>
    <nav class="blog-nav" aria-label="Blog">
      <a href="../index.html">Portfolio</a>
    </nav>
  </header>
  <main class="listing">
    <h1>One tradeoff per post,<br>evidence included.</h1>
    <p class="meta">Technical articles in English · español abajo en el proyecto</p>
    <ul class="posts">
{items}
    </ul>
  </main>
  <footer class="blog-foot">
    <a href="../index.html">← Pablo Ibarra</a>
  </footer>
</body>
</html>
"""

ITEM_TEMPLATE = """      <li>
        <a class="post-link" href="{slug}.html">
          <span class="post-title">{title}</span>
          <span class="post-sub">{subtitle}</span>
          <span class="post-meta">{date_display} · {reading_minutes} min · {tags}</span>
        </a>
      </li>"""


def parse_front_matter(text: str) -> tuple[dict[str, str], str]:
    match = FRONT_MATTER_RE.match(text)
    if not match:
        raise ValueError("post is missing front matter")
    meta: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"')
    return meta, text[match.end() :]


def slug_from_path(path: Path) -> str:
    return path.stem


def display_date(raw: str) -> str:
    parsed = date.fromisoformat(raw)
    return parsed.strftime("%B %d, %Y")


def render_tags(raw: str) -> str:
    tags = [t.strip() for t in raw.strip("[]").split(",") if t.strip()]
    return " · ".join(tags)


def main() -> None:
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])
    sources = sorted(POSTS_DIR.glob("*.md"))
    if not sources:
        raise SystemExit("no posts found in blog/posts/")

    items: list[str] = []
    for source in sources:
        meta, body = parse_front_matter(source.read_text(encoding="utf-8"))
        html = md.convert(body)
        md.reset()
        meta.setdefault("reading_minutes", "5")
        meta.setdefault("tags", "")
        slug = slug_from_path(source)
        fields = {
            "title": meta["title"],
            "subtitle": meta.get("subtitle", ""),
            "date_display": display_date(meta["date"]),
            "reading_minutes": meta["reading_minutes"],
            "tags": render_tags(meta["tags"]),
        }
        page = POST_TEMPLATE.format(body=html, **fields)
        (OUT_DIR / f"{slug}.html").write_text(page, encoding="utf-8")
        items.append(ITEM_TEMPLATE.format(slug=slug, **fields))
        print("built", f"{slug}.html")

    (OUT_DIR / "index.html").write_text(
        INDEX_TEMPLATE.format(items="\n".join(items)), encoding="utf-8"
    )
    print("built index.html with", len(items), "posts")


if __name__ == "__main__":
    main()
