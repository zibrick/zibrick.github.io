# Link preview cards (og.png, og.ru.png)

1200×630 cards, drawn as SVG and rendered with resvg (no browser):

    python3 tools/og/og.py DIR && node tools/og/render.mjs DIR

The logo comes from `webnxt/src/lib/logo.js`, the screenshot from `img/car[.ru].png`, the fonts from `fonts/`.
`en.html` and `ru.html` are the older HTML versions of the cards (kept in sync by `webnxt/scripts/sync-logo.mjs`).
