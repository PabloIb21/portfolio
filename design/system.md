# Design system — Pablo's portfolio / personal brand

Sources: `styles.css` (Color Poster direction, chosen artboard 03-poster-color).
These tokens are the personal-brand baseline; product surfaces (like cfdi-copilot)
reuse them for brand coherence.

## Colors

| Token | Value | Usage |
| --- | --- | --- |
| `--ink` | `#101010` | Primary text, dark surfaces |
| `--paper` | `#f2ede3` | Light background |
| `--blue` | `#2b3ff2` | Primary brand accent, links, emphasis |
| `--blue-deep` | `#1f2fc0` | Hover/pressed blue, deep surfaces |
| `--yellow` | `#ffd93b` | Highlight accent, chips, marks |
| `--red` | `#ff4b2e` | Alert accent, state bands |

## Typography

| Token | Value | Usage |
| --- | --- | --- |
| `--sans` | `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif` | Body and UI text |
| `--mono` | `ui-monospace, "Cascadia Code", "SF Mono", Menlo, Consolas, monospace` | Code, identifiers, chunk ids |

Headings are oversized and bold in the poster direction; body is comfortable measure.

## Spacing / radius / shadows

Not declared as tokens in the source. Poster direction uses hard edges (no radius),
flat surfaces (no shadows), thick rules and color bands for separation.

## Motion

No motion tokens declared in the source. Poster direction is static/flat; any motion
added by product surfaces must respect `prefers-reduced-motion` and be short and
clarifying.

## Component rules

- Color bands and thick horizontal rules as structural separators (poster language).
- `--yellow` for highlights and citation chips; never for body text on light bg (contrast).
- `--red` reserved for refusal/error states; not decorative.
- Mono font for identifiers (RFC, chunk ids like `guia-llenado::0069`).
