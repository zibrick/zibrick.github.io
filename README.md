# zibrick.com

The project site of [Zibrick](https://github.com/zibrick/zibrick), the browser app for driving and programming
LEGO® robot kits (MINDSTORMS®, SPIKE™, BOOST, WeDo) and Xiaomi Mi Robot Builder. The app itself is at [zibrick.app](https://zibrick.app).

A static site in English and Russian, built by one Python script (standard library only):

- `_templates/page.html`: the shell of every page (head, header, footer)
- `_pages/home.html`: the home page, English text with `data-i18n` keys
- `i18n/ru.json`: Russian texts for those keys
- `_posts/`: the blog (release notes), `YYYY-MM-DD-slug.en.md` and `YYYY-MM-DD-slug.ru.md`
- `lang.js` (language choice), `consent.js` (cookie banner), `style.css`, `fonts/`, `img/`

```bash
python3 tools/build.py            # writes _site/; --drafts also builds posts with "draft: true"
cd _site && python3 -m http.server 8000
```

English pages are at `/`, Russian at `/ru/`. The build also writes the RSS feeds (`/blog/feed.xml`, `/ru/blog/feed.xml`),
`sitemap.xml` with hreflang alternates, `robots.txt` and `404.html`. Pushing to the default branch publishes the site.

### A post

```markdown
---
title: Zibrick 1.2: …
description: One or two sentences for search results and the feed.
version: 1.2.0        # optional: links the release on GitHub
draft: true           # optional: not published until removed
---
Text in Markdown: ## headings, lists, **bold**, *italic*, `code`, [links](https://…), ![pictures](/img/…).
```

Found a typo or want to add a language? Pull requests are welcome.

## License

[MIT](LICENSE). Fonts: Tektur and JetBrains Mono, SIL Open Font License (`fonts/`).

LEGO®, MINDSTORMS®, SPIKE™, BOOST, Powered Up and WeDo are trademarks of the LEGO Group, which does not sponsor, authorize or endorse
this site. Xiaomi and Mi are trademarks of Xiaomi Inc.
