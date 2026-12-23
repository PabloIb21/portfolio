# Pablo Ibarra — Portfolio

One-page portfolio for [pabloibarra.dev](#). Software developer with 5+ years
building quality, maintainable software — front end at the core, now going
deep into AI.

Built as a **zero-dependency static site** (plain HTML/CSS/JS, no build step)
so it deploys anywhere: Vercel, Netlify, GitHub Pages.

## Features

- Bilingual **EN / ES** (Mexican Spanish) with a header toggle; remembers the
  visitor's choice and auto-detects browser language.
- "Color Poster" design: full-bleed cobalt/yellow/red bands, marquee tickers,
  hard shadows.
- Project accordion with persistent open state.
- Accessible: skip link, focus styles, ARIA states, `prefers-reduced-motion`
  respected.
- SEO: meta/OG tags, JSON-LD `Person` schema, `robots.txt`, SVG favicon.

## Structure

```
index.html    content + bilingual markup (data-i18n attributes)
styles.css    poster design system, responsive (900/860/560px breakpoints)
app.js        i18n dictionary, menu, accordion, reveals, dynamic year
favicon.svg   PI monogram
robots.txt
design/       design artboards used to pick the direction (kept for reference)
```

## Run locally

```bash
python -m http.server 8000
# then open http://localhost:8000
```

Any static file server works; no build or install required.

## Deploy to Vercel

1. Push this repository to GitHub.
2. In Vercel: **Add New → Project → Import** the repo.
3. Framework preset: **Other** (static). No build command, no output config.
4. Deploy. Every push to `main` redeploys automatically.

## Editing content

All copy lives in `app.js` inside the `I18N` dictionary (`en` / `es` objects).
Projects, experience bullets, tickers and section titles are plain strings —
edit, save, redeploy.
