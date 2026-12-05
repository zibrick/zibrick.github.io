# zibrick.com

The project site of [Zibrick](https://github.com/zibrick/zibrick), the browser app for driving and programming
LEGO® MINDSTORMS® and Xiaomi Mi Robot Builder kits. The app itself is at [zibrick.app](https://zibrick.app).

One static page in English and Russian, no build step:

- `index.html`: the page, English text
- `i18n.js`: Russian text and the language switch
- `consent.js`: the cookie banner
- `style.css`, `fonts/`, `img/`

Preview locally with `python3 -m http.server 8000`, then open http://localhost:8000.
Pushing to the default branch publishes the site.

Found a typo or want to add a language? Pull requests are welcome.

## License

[MIT](LICENSE). Fonts: Tektur and JetBrains Mono, SIL Open Font License (`fonts/`).

LEGO®, MINDSTORMS® and SPIKE™ are trademarks of the LEGO Group, which does not sponsor, authorize or endorse
this site. Xiaomi and Mi are trademarks of Xiaomi Inc.
