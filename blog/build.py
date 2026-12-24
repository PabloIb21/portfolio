"""Build the blog section: bilingual md -> HTML.

Sources: blog/posts/<slug>.md (English) and blog/posts/<slug>.es.md (Spanish).
Output:  blog/<slug>.html + blog/<slug>.es.html + blog/index.html + index.es.html

Run from the portfolio repo root:
    uv run --with markdown python blog/build.py

Pages follow the portfolio's design language: the topbar (mono, brand with the
yellow square, yellow lang button) and the ink footer with big paper links.
The lang button switches between the en/es variants of the same page.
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

CHROME = {
    "en": {
        "html_lang": "en",
        "index_title": "Blog — Pablo Ibarra",
        "index_desc": "One tradeoff per post, evidence included.",
        "index_h1": "One tradeoff per post,<br>evidence included.",
        "blog_link": "Blog",
        "other_lang": "es",
        "other_lang_label": "ES",
        "minutes": "min read",
        "all_posts": "← All posts",
        "portfolio": "Portfolio",
        "foot_portfolio": "← Portfolio",
    },
    "es": {
        "html_lang": "es",
        "index_title": "Blog — Pablo Ibarra",
        "index_desc": "Un tradeoff por post, evidencia incluida.",
        "index_h1": "Un tradeoff por post,<br>evidencia incluida.",
        "blog_link": "Blog",
        "other_lang": "en",
        "other_lang_label": "EN",
        "minutes": "min de lectura",
        "all_posts": "← Todos los posts",
        "portfolio": "Portafolio",
        "foot_portfolio": "← Portafolio",
    },
}


def month_names() -> dict[str, dict[int, str]]:
    return {
        "en": {
            1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
            7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December",
        },
        "es": {
            1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio",
            7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre",
        },
    }


MONTHS = month_names()


POST_TEMPLATE = """<!doctype html>
<html lang="{html_lang}">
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
    <a class="lang-btn" href="{other_lang_file}">{other_lang_label}</a>
  </header>
  <main class="post">
    <h1>{title}</h1>
    <p class="subtitle">{subtitle}</p>
    <p class="meta">{date_display} · {reading_minutes} {minutes} · {tags}</p>
    <article>
{body}
    </article>
  </main>
  <footer class="blog-foot">
    <div class="foot-links">
      <a href="index{other_lang_suffix}.html">{all_posts}</a>
      <a href="../index.html">{foot_portfolio}</a>
    </div>
  </footer>
</body>
</html>
"""

INDEX_TEMPLATE = """<!doctype html>
<html lang="{html_lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{index_title}</title>
  <meta name="description" content="{index_desc}">
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="stylesheet" href="blog.css">
</head>
<body>
  <header class="blog-head">
    <a class="brand" href="../index.html">Pablo Ibarra <span class="sq" aria-hidden="true">■</span></a>
    <a class="lang-btn" href="index{other_lang_suffix}.html">{other_lang_label}</a>
  </header>
  <main class="listing">
    <h1>{index_h1}</h1>
    <ul class="posts">
{items}
    </ul>
  </main>
  <footer class="blog-foot">
    <div class="foot-links">
      <a href="../index.html">{foot_portfolio}</a>
    </div>
  </footer>
</body>
</html>
"""

ITEM_TEMPLATE = """      <li>
        <a class="post-link" href="{slug}{lang_suffix}.html">
          <span class="post-title">{title}</span>
          <span class="post-sub">{subtitle}</span>
          <span class="post-meta">{date_display} · {reading_minutes} {minutes} · {tags}</span>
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


def display_date(raw: str, lang: str) -> str:
    parsed = date.fromisoformat(raw)
    if lang == "es":
        return f"{parsed.day} de {MONTHS['es'][parsed.month]} de {parsed.year}"
    return f"{MONTHS['en'][parsed.month]} {parsed.day:02d}, {parsed.year}"


def render_tags(raw: str) -> str:
    tags = [t.strip() for t in raw.strip("[]").split(",") if t.strip()]
    return " · ".join(tags)


def collect_posts(lang: str) -> list[tuple[str, dict[str, str], str]]:
    suffix = "" if lang == "en" else ".es"
    posts: list[tuple[str, dict[str, str], str]] = []
    for source in sorted(POSTS_DIR.glob("*.md")):
        stem = source.stem
        if lang == "en":
            if stem.endswith(".es"):
                continue
            slug = stem
        else:
            if not stem.endswith(".es"):
                continue
            slug = stem[:-3]
        meta, body = parse_front_matter(source.read_text(encoding="utf-8"))
        posts.append((slug, meta, body))
    return posts


def build_lang(lang: str) -> int:
    chrome = CHROME[lang]
    lang_suffix = "" if lang == "en" else ".es"
    other_suffix = ".es" if lang == "en" else ""
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])

    items: list[str] = []
    for slug, meta, body in collect_posts(lang):
        html = md.convert(body)
        md.reset()
        meta.setdefault("reading_minutes", "5")
        meta.setdefault("tags", "")
        fields = {
            "title": meta["title"],
            "subtitle": meta.get("subtitle", ""),
            "date_display": display_date(meta["date"], lang),
            "reading_minutes": meta["reading_minutes"],
            "tags": render_tags(meta["tags"]),
        }
        page = POST_TEMPLATE.format(
            body=html,
            html_lang=chrome["html_lang"],
            other_lang_file=f"{slug}{other_suffix}.html",
            other_lang_label=chrome["other_lang_label"],
            minutes=chrome["minutes"],
            all_posts=chrome["all_posts"],
            foot_portfolio=chrome["foot_portfolio"],
            other_lang_suffix=other_suffix,
            **fields,
        )
        (OUT_DIR / f"{slug}{lang_suffix}.html").write_text(page, encoding="utf-8")
        items.append(
            ITEM_TEMPLATE.format(slug=slug, lang_suffix=lang_suffix, minutes=chrome["minutes"], **fields)
        )
        print("built", f"{slug}{lang_suffix}.html")

    index = INDEX_TEMPLATE.format(
        html_lang=chrome["html_lang"],
        index_title=chrome["index_title"],
        index_desc=chrome["index_desc"],
        index_h1=chrome["index_h1"],
        other_lang_suffix=other_suffix,
        other_lang_label=chrome["other_lang_label"],
        foot_portfolio=chrome["foot_portfolio"],
        items="\n".join(items),
    )
    (OUT_DIR / f"index{lang_suffix}.html").write_text(index, encoding="utf-8")
    print("built", f"index{lang_suffix}.html with", len(items), "posts")
    return len(items)


def main() -> None:
    en = build_lang("en")
    es = build_lang("es")
    if en == 0:
        raise SystemExit("no posts found in blog/posts/")
    if es < en:
        print(f"WARNING: {en - es} posts have no .es.md translation")


if __name__ == "__main__":
    main()
