# zibrick.com

The project site of [Zibrick](https://github.com/zibrick/zibrick): one static page, English and Russian.
The app itself lives at [zibrick.app](https://zibrick.app).

- `index.html` — the page (English text in the HTML), `i18n.js` — Russian texts and the language switch,
  `style.css`, `img/` — icons and screenshots of the app.
- No build step. Preview: `python3 -m http.server 8000` and open http://localhost:8000.
- Pushing to the default branch publishes it to GitHub Pages (`.github/workflows/pages.yml`); the domain is in `CNAME`.

## One-time setup

1. Repository → Settings → Pages → Source: **GitHub Actions**; Custom domain: `zibrick.com`; Enforce HTTPS.
2. DNS for `zibrick.com`: A → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`;
   AAAA → `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`;
   optionally `www` CNAME → `zibrick.github.io`.
3. Verify the domain for the GitHub organization (Settings → Pages → Add a domain).

## License

[MIT](LICENSE). LEGO®, MINDSTORMS® and SPIKE™ are trademarks of the LEGO Group, which does not sponsor,
authorize or endorse this site. Xiaomi and Mi are trademarks of Xiaomi Inc.
