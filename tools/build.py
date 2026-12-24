#!/usr/bin/env python3
"""Builds zibrick.com into _site/: the home page and the blog, in English and Russian.

Python 3 standard library only, so it runs the same locally and in GitHub Actions.

  _templates/page.html   the shell of every page (head, header, footer)
  _pages/home.html       the home page content (English, with data-i18n keys)
  i18n/ru.json           Russian texts for those keys
  _posts/*.md            blog posts: YYYY-MM-DD-slug.en.md and YYYY-MM-DD-slug.ru.md
  _kits/*.md             a page per kit: slug.en.md and slug.ru.md (what works, how to connect, FAQ)
  _info/*.md             plain pages such as the privacy policy: slug.en.md and slug.ru.md → /slug/

Writes:
  index.html, ru/index.html                       home page
  blog/index.html, ru/blog/index.html             list of posts
  blog/<slug>/index.html, ru/blog/<slug>/...      posts
  blog/feed.xml, ru/blog/feed.xml                 RSS 2.0
  kits/index.html, kits/<slug>/index.html, ru/…   kit pages
  <slug>/index.html, ru/<slug>/index.html         plain pages from _info/
  sitemap.xml (with hreflang alternates), robots.txt, 404.html
and copies the static files.

  python3 tools/build.py            build
  python3 tools/build.py --drafts   also posts with "draft: true"
Preview: cd _site && python3 -m http.server 8000
"""
import hashlib
import html
import json
import kitart  # tools/kitart.py: the kit drawings on the home page
import re
import shutil
import sys
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / '_site'
SITE = 'https://zibrick.com'
# IndexNow (Bing, Yandex and others): the key is public, the file {key}.txt proves the site is ours
INDEXNOW_KEY = '333b460f668dd4f3d6422613c3a2c9e5'
APP = 'https://zibrick.app'
REPO = 'https://github.com/zibrick/zibrick'
YOUTUBE = 'https://www.youtube.com/@zibrickapp'
VIDEO = 'ISkRExWzsrw'  # the home page video (YouTube id), also in _pages/home.html
STATIC = ['style.css', 'consent.js', 'lang.js', 'carousel.js', 'video.js', 'intro.js', 'bots.js', 'CNAME', 'img', 'fonts']
LANGS = ['en', 'ru']
DEFAULT_IMAGE = SITE + '/img/og.png'  # link previews, 1200×630; og.ru.png for /ru/. Source: tools/og/*.html

# texts of the pages the build makes itself (the home page texts are in _pages and i18n/)
T = {
    'en': {
        'title': 'ZiBrick — LEGO MINDSTORMS, SPIKE and Technic app in the browser',
        'description': 'Free, open-source web app to drive and program LEGO MINDSTORMS NXT and EV3, SPIKE, Technic, BOOST, DUPLO trains, WeDo, '
                       'Sphero, ROBOTIS, BuWizz, Clementoni and Xiaomi Mi Robot Builder from Chrome. Blocks for kids, a simulator. No install, no account.',
        'og_description': 'LEGO MINDSTORMS, SPIKE, Technic, BOOST, DUPLO, WeDo, Sphero, ROBOTIS, BuWizz, Clementoni and Xiaomi Mi Robot Builder in Chrome: remote control, '
                          'blocks for kids, a simulator. Free and open source.',
        'blog': 'Blog',
        'blog_title': 'ZiBrick blog: what’s new',
        'blog_lead': 'What’s new in each version of the app, and plans.',
        'blog_description': 'Release notes and news of ZiBrick, the free browser app for LEGO robot kits (MINDSTORMS, SPIKE, '
                            'Technic, BOOST, DUPLO, WeDo), Sphero, ROBOTIS, BuWizz, Clementoni and Xiaomi Mi Robot Builder.',
        'feed_title': 'ZiBrick blog',
        'rss': 'RSS feed',
        'all_posts': '← All posts',
        'older': 'Previous post',
        'newer': 'Next post',
        'release': 'Version {v} on GitHub',
        'open_app': 'Open the app',
        'other_lang': 'Читать по-русски',
        'home': 'Home',
        'kits': 'Kits',
        'kits_title': 'Supported robot kits — ZiBrick',
        'kits_h1': 'Supported kits',
        'kits_lead': 'What works with each kit and how to connect it.',
        'kits_description': 'LEGO MINDSTORMS NXT and EV3, SPIKE, BOOST, Technic, WeDo, DUPLO trains, LEGO Education Science, Xiaomi Mi Robot Builder, Sphero, ROBOTIS, BuWizz, SBrick, Circuit Cubes, Clementoni and micro:bit cars '
                            'in the free ZiBrick browser app: what works and how to connect each kit.',
        'try_sim': 'Try in the simulator',
        'ok': 'Supported',
        'beta': 'Beta',
        'beta_note': 'Beta: built from published protocols. If something doesn\u2019t work, post the packet log from the Brick tab in the discussions.',
        'more': 'More',
        'other_kits': 'Other kits',
        'tested': 'Tried on real hardware',
        'date': lambda d: f'{d:%B} {d.day}, {d.year}',
        'locale': 'en_US',
    },
    'ru': {
        'blog': 'Блог',
        'blog_title': 'Блог ZiBrick: что нового',
        'blog_lead': 'Что нового в каждой версии приложения и что в планах.',
        'blog_description': 'Список изменений и новости ZiBrick — бесплатного приложения в браузере для конструкторов LEGO (MINDSTORMS, SPIKE, '
                            'Technic, BOOST, DUPLO, WeDo), Sphero, ROBOTIS, BuWizz, Clementoni и Xiaomi Mi Robot Builder.',
        'feed_title': 'Блог ZiBrick',
        'rss': 'RSS-лента',
        'all_posts': '← Все записи',
        'older': 'Предыдущая запись',
        'newer': 'Следующая запись',
        'release': 'Версия {v} на GitHub',
        'open_app': 'Открыть приложение',
        'other_lang': 'Read in English',
        'home': 'Главная',
        'kits': 'Наборы',
        'kits_title': 'Поддерживаемые наборы роботов — ZiBrick',
        'kits_h1': 'Поддерживаемые наборы',
        'kits_lead': 'Что работает с каждым набором и как его подключить.',
        'kits_description': 'LEGO MINDSTORMS NXT и EV3, SPIKE, BOOST, Technic, WeDo, поезда DUPLO, LEGO Education Science, Xiaomi Mi Robot Builder, Sphero, ROBOTIS, BuWizz, SBrick, Circuit Cubes, Clementoni и машинки на micro:bit '
                            'в бесплатном приложении ZiBrick в браузере: что работает и как подключить каждый набор.',
        'try_sim': 'Попробовать в симуляторе',
        'ok': 'Поддерживается',
        'beta': 'Бета',
        'beta_note': 'Бета: сделано по опубликованным протоколам. Если что-то не работает, выложи журнал пакетов с вкладки «Брик» в обсуждениях.',
        'more': 'Подробнее',
        'other_kits': 'Другие наборы',
        'tested': 'Проверено на железе',
        'date': lambda d: f'{d.day} {RU_MONTHS[d.month - 1]} {d.year}',
        'locale': 'ru_RU',
    },
}
RU_MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября',
             'ноября', 'декабря']

esc = html.escape
# changes when any of the static scripts or the stylesheet changes: browsers don't keep a stale copy
ASSET_V = hashlib.sha1(b''.join((ROOT / n).read_bytes() for n in ('style.css', 'consent.js', 'lang.js', 'carousel.js', 'video.js', 'intro.js', 'bots.js'))).hexdigest()[:8]


def root(lang):
    return '/' if lang == 'en' else f'/{lang}/'


def url(lang, path=''):
    return SITE + root(lang) + path


# ---- markdown (the small subset the posts use) ----

def inline(text):
    text = esc(text, quote=False)
    codes = []
    text = re.sub(r'`([^`]+)`', lambda m: codes.append(m.group(1)) or f'\0{len(codes) - 1}\0', text)
    text = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', r'<img src="\2" alt="\1" loading="lazy" />', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', text)
    return re.sub(r'\0(\d+)\0', lambda m: f'<code>{codes[int(m.group(1))]}</code>', text)


def image_size(src):
    """Width and height of a site image (PNG or WebP; for .webp the PNG next to it is read), or None."""
    path = ROOT / src.lstrip('/')
    png = path.with_suffix('.png')
    if png.exists():
        head = png.read_bytes()[:24]
        return int.from_bytes(head[16:20], 'big'), int.from_bytes(head[20:24], 'big')
    return None


def figure(line):
    """A paragraph that is only an image: a figure, its alt text shown as the caption below."""
    m = re.fullmatch(r'!\[([^\]]+)\]\(([^)\s]+)\)', line.strip())
    if not m:
        return None
    alt, src = m.group(1), m.group(2)
    size = image_size(src)
    dims = f' width="{size[0]}" height="{size[1]}"' if size else ''
    tall = ' class="tall"' if size and size[1] > size[0] else ''
    return (f'<figure{tall}><img src="{esc(src)}" alt="{esc(alt)}"{dims} loading="lazy" />'
            f'<figcaption>{inline(alt)}</figcaption></figure>')


def markdown(src):
    out, para, items, kind = [], [], [], None
    lines = src.strip('\n').split('\n')

    def flush():
        nonlocal para, items, kind
        if len(para) == 1 and (fig := figure(para[0])):
            out.append(fig)
        elif para:
            out.append(f'<p>{inline(" ".join(para))}</p>')
        if items:
            out.append(f'<{kind}>' + ''.join(f'<li>{inline(i)}</li>' for i in items) + f'</{kind}>')
        para, items, kind = [], [], None

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('```'):
            flush()
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code.append(lines[i])
                i += 1
            out.append(f'<pre><code>{esc(chr(10).join(code), quote=False)}</code></pre>')
        elif m := re.match(r'(#{2,4})\s+(.*)', line):
            flush()
            n = len(m.group(1))
            out.append(f'<h{n}>{inline(m.group(2))}</h{n}>')
        elif m := re.match(r'\s*([-*]|\d+\.)\s+(.*)', line):
            k = 'ol' if m.group(1)[0].isdigit() else 'ul'
            if para or (kind and kind != k):
                flush()
            kind = k
            items.append(m.group(2))
        elif line.startswith('> '):
            flush()
            out.append(f'<blockquote><p>{inline(line[2:])}</p></blockquote>')
        elif not line.strip():
            flush()
        elif items and line.startswith('  '):
            items[-1] += ' ' + line.strip()  # list item continued
        else:
            if items:
                flush()
            para.append(line.strip())
        i += 1
    flush()
    return '\n'.join(out)


# ---- posts ----

def read_post(path):
    m = re.match(r'(\d{4}-\d{2}-\d{2})-(.+)\.(\w\w)\.md$', path.name)
    if not m:
        sys.exit(f'{path.name}: name it YYYY-MM-DD-slug.en.md or .ru.md')
    meta, body = front_matter(path)
    for need in ('title', 'description'):
        if need not in meta:
            sys.exit(f'{path.name}: front matter needs "{need}"')
    image = meta.get('image')
    if not image and meta.get('version'):
        # the release's cover (tools/covers): 1.9.0 → cover-1.9.png, 1.7.1 → cover-1.7.1.png
        v = re.sub(r'\.0$', '', meta['version'])
        if (ROOT / 'img' / 'blog' / f'cover-{v}.png').exists():
            image = f'/img/blog/cover-{v}.png'
    return {
        'date': date.fromisoformat(m.group(1)),
        'slug': m.group(2),
        'lang': m.group(3),
        'title': meta['title'],
        'description': meta['description'],
        'version': meta.get('version'),
        'image': image,
        'cover': image if image and '/cover-' in image else None,
        'draft': meta.get('draft', '').lower() in ('true', 'yes'),
        'html': markdown(body),
    }


def load_posts(drafts):
    posts = [read_post(p) for p in sorted((ROOT / '_posts').glob('*.md'))]
    posts = [p for p in posts if drafts or not p['draft']]
    for p in posts:
        if p['lang'] not in LANGS:
            sys.exit(f'{p["slug"]}: unknown language {p["lang"]}')
    posts.sort(key=lambda p: (p['date'], p['slug']), reverse=True)
    return posts


# ---- pages ----

TEMPLATE = (ROOT / '_templates' / 'page.html').read_text(encoding='utf-8')
RU = json.loads((ROOT / 'i18n' / 'ru.json').read_text(encoding='utf-8'))


def translate(page, lang):
    """English → Russian for every element with data-i18n / data-i18n-alt / data-i18n-aria (the shell and the home page)."""
    if lang == 'en':
        return page
    page = re.sub(
        r'(<(\w+)\b[^>]*\sdata-i18n="([^"]+)"[^>]*>)(.*?)(</\2>)',
        lambda m: m.group(1) + (esc(RU[m.group(3)], quote=False) if m.group(3) in RU else m.group(4)) + m.group(5),
        page, flags=re.S)
    page = re.sub(
        r'<[^>]*\sdata-i18n-aria="([^"]+)"[^>]*>',
        lambda m: re.sub(r'\saria-label="[^"]*"', f' aria-label="{esc(RU[m.group(1)])}"', m.group(0)) if m.group(1) in RU else m.group(0),
        page)
    # screenshots of the Russian UI: <img src="/img/x.png" data-src-ru="/img/x.ru.png">
    page = re.sub(r'(<img\b[^>]*?)\ssrc="[^"]*"([^>]*?)\sdata-src-ru="([^"]+)"', r'\1 src="\3"\2', page)
    return re.sub(
        r'<img\b[^>]*>',
        lambda m: re.sub(r'\salt="[^"]*"', lambda a: f' alt="{esc(RU[k])}"', m.group(0))
        if (k := (re.search(r'data-i18n-alt="([^"]+)"', m.group(0)) or [None, None])[1]) in RU else m.group(0),
        page)


def jsonld(*items):
    return ''.join(f'  <script type="application/ld+json">{json.dumps(i, ensure_ascii=False)}</script>\n' for i in items)


def render(lang, path, main, *, title, description, og_description=None, alternates=None, og_type='website',
           image=None, jsonld_items=(), noindex=False):
    """alternates: {lang: path} of the same page in other languages (path relative to that language's root)."""
    alternates = alternates if alternates is not None else {lang: path}
    alt_lang = 'ru' if lang == 'en' else 'en'
    alt_url = root(alt_lang) + alternates.get(alt_lang, '')  # no translation: the other language's home page
    links = ''
    if len(alternates) > 1:
        links = ''.join(f'  <link rel="alternate" hreflang="{l}" href="{url(l, p)}" />\n' for l, p in alternates.items())
        if 'en' in alternates:
            links += f'  <link rel="alternate" hreflang="x-default" href="{url("en", alternates["en"])}" />\n'
    values = {
        'lang': lang,
        'root': root(lang),
        'title': esc(title),
        'description': esc(description),
        'og_description': esc(og_description or description),
        'url': url(lang, path),
        'alternates': links,
        'feed_title': esc(T[lang]['feed_title']),
        'og_type': og_type,
        'og_locale': T[lang]['locale'],
        'image': image or (SITE + '/img/og.ru.png' if lang == 'ru' else DEFAULT_IMAGE),
        # the default cards are 1200×630; a post's own picture may be any size
        'image_size': '' if image else '  <meta property="og:image:width" content="1200" />\n  <meta property="og:image:height" content="630" />\n',
        'og_locale_alt': T['ru' if lang == 'en' else 'en']['locale'],
        'font_subset': 'cyrillic' if lang == 'ru' else 'latin',
        'robots': '  <meta name="robots" content="noindex" />\n' if noindex else '',
        'jsonld': jsonld(*jsonld_items),
        'alt_url': alt_url,
        'alt_lang': alt_lang,
        'alt_label': alt_lang.upper(),
        'main': main,
    }
    page = re.sub(r'\{\{(\w+)\}\}', lambda m: values[m.group(1)], TEMPLATE)
    page = re.sub(r'(/(?:style\.css|consent\.js|lang\.js|carousel\.js|video\.js|intro\.js|bots\.js))"', lambda m: f'{m.group(1)}?v={ASSET_V}"', page)
    return translate(page, lang)


def write(rel, text):
    target = OUT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding='utf-8')


def home(lang):
    main = (ROOT / '_pages' / 'home.html').read_text(encoding='utf-8').replace('{{root}}', root(lang))
    main = re.sub(r'<!--kitart:(\w+)-->', lambda m: kitart.svg(m.group(1)), main)  # line drawings of the kits
    main = translate(main, lang)
    title = T['en']['title'] if lang == 'en' else RU['_title']
    description = T['en']['description'] if lang == 'en' else RU['_desc']
    og_description = T['en']['og_description'] if lang == 'en' else RU['_ogdesc']
    faq = [{'@type': 'Question', 'name': html.unescape(q), 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(a)}}
           for q, a in re.findall(r'<summary[^>]*>(.*?)</summary>\s*<p[^>]*>(.*?)</p>', main, re.S)]
    app = {
        '@context': 'https://schema.org',
        '@type': 'WebApplication',
        'name': 'ZiBrick',
        'url': APP,
        'description': description,
        'applicationCategory': 'EducationalApplication',
        'operatingSystem': 'Chrome, Edge (Android, Windows, macOS, Linux, ChromeOS)',
        'browserRequirements': 'Web Bluetooth, Web Serial or WebUSB',
        'inLanguage': ['en', 'ru'],
        'isAccessibleForFree': True,
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
        'license': 'https://opensource.org/licenses/MIT',
        'codeRepository': REPO,
        'image': DEFAULT_IMAGE,
        'screenshot': [f'{SITE}/img/{n}.png' for n in ('drive', 'car', 'blocks', 'tiles', 'sensors')],
        'publisher': {'@id': SITE + '/#org'},
    }
    org = {'@context': 'https://schema.org', '@type': 'Organization', '@id': SITE + '/#org', 'name': 'ZiBrick', 'url': SITE,
           'logo': SITE + '/img/apple-icon-180x180.png', 'sameAs': ['https://github.com/zibrick', YOUTUBE]}
    site = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'ZiBrick', 'url': url(lang), 'inLanguage': lang,
            'publisher': {'@id': SITE + '/#org'}}
    video = {
        '@context': 'https://schema.org',
        '@type': 'VideoObject',
        'name': 'LEGO Mindstorms NXT, Technic, DUPLO & Xiaomi Mi Robot — Free App to Control & Code from Your Phone',
        'description': 'ZiBrick on real robots: a LEGO Technic Audi RS Q e-tron with a joystick and by voice, a DUPLO train, '
                       'two robots from a phone and a tablet at once, a block program on a MINDSTORMS NXT and the Xiaomi Mi Robot Builder.',
        'thumbnailUrl': [f'https://i.ytimg.com/vi/{VIDEO}/maxresdefault.jpg', f'{SITE}/img/video-poster.png'],
        'uploadDate': '2026-12-06',
        'contentUrl': f'https://www.youtube.com/watch?v={VIDEO}',
        'embedUrl': f'https://www.youtube.com/embed/{VIDEO}',
    }
    return render(lang, '', main, title=title, description=description, og_description=og_description,
                  alternates={l: '' for l in LANGS},
                  jsonld_items=[org, site, app, video, {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': faq}])


def post_path(p):
    return f'blog/{p["slug"]}/'


def blog_index(lang, posts):
    t = T[lang]
    items = []
    for p in posts:
        items.append(
            # no visible dates (decision 2026-12-07): the version says more; dates stay in JSON-LD, RSS and the sitemap
            f'<li class="post-item{" has-cover" if p.get("cover") else ""}">'
            + (f'<a class="post-thumb" href="{root(lang)}{post_path(p)}" tabindex="-1" aria-hidden="true">'
               f'<img src="{esc(p["cover"][:-4])}.webp" width="1200" height="630" alt="" loading="lazy"></a>' if p.get('cover') else '')
            + f'<div><h2><a href="{root(lang)}{post_path(p)}">{esc(p["title"])}</a></h2>'
            f'<p>{esc(p["description"])}</p></div></li>')
    main = f'''  <main class="blog">
    <section>
      <div class="wrap narrow">
        <h1>{esc(t["blog"])}</h1>
        <p class="lead">{esc(t["blog_lead"])} <a href="{root(lang)}blog/feed.xml">{esc(t["rss"])}</a></p>
        <ol class="post-list">
          {"".join(items)}
        </ol>
      </div>
    </section>
  </main>
'''
    blog = {
        '@context': 'https://schema.org', '@type': 'Blog', 'name': t['feed_title'], 'url': url(lang, 'blog/'),
        'inLanguage': lang,
        'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'url': url(lang, post_path(p)),
                      'datePublished': p['date'].isoformat()} for p in posts],
    }
    return render(lang, 'blog/', main, title=t['blog_title'], description=t['blog_description'],
                  alternates={l: 'blog/' for l in LANGS}, jsonld_items=[blog])


def post_images(p):
    """Absolute URLs of a post's pictures for search engines: the cover, then the screenshots (PNG beside the WebP)."""
    out = [SITE + p['cover']] if p.get('cover') else []
    for src in re.findall(r'<img src="(/img/[^"]+)"', p['html']):
        png = re.sub(r'\.webp$', '.png', src)
        out.append(SITE + (png if (ROOT / png.lstrip('/')).exists() else src))
    return list(dict.fromkeys(out))


def post_nav(lang, older, newer):
    """Links to the neighbouring posts, so each post leads to the next one."""
    t = T[lang]
    cell = lambda q, key, cls: (f'<a class="{cls}" href="{root(lang)}{post_path(q)}"><span class="small">{esc(t[key])}</span>'
                                f'{esc(q["title"])}</a>') if q else '<span></span>'
    if not (older or newer):
        return ''
    return f'<nav class="post-nav">{cell(older, "older", "older")}{cell(newer, "newer", "newer")}</nav>'


def post_page(p, alternates, older=None, newer=None):
    lang, t = p['lang'], T[p['lang']]
    extra = []
    if p['version']:
        extra.append(f'<a class="btn" href="{REPO}/releases/tag/v{esc(p["version"])}">{esc(t["release"].format(v=p["version"]))}</a>')
    extra.append(f'<a class="btn primary" href="{APP}">{esc(t["open_app"])}</a>')
    other = [l for l in alternates if l != lang]
    other_link = (f'<p class="small"><a href="{root(other[0])}{alternates[other[0]]}" hreflang="{other[0]}" '
                  f'lang="{other[0]}" data-lang="{other[0]}">{esc(T[lang]["other_lang"])}</a></p>') if other else ''
    main = f'''  <main class="blog">
    <article class="post">
      <div class="wrap narrow">
        <p class="small"><a href="{root(lang)}blog/">{esc(t["all_posts"])}</a></p>
        <h1>{esc(p["title"])}</h1>
        {f'<p class="post-meta">v{esc(p["version"])}</p>' if p.get("version") else ''}
        {other_link}
        {f'<img class="post-cover" src="{esc(p["cover"][:-4])}.webp" width="1200" height="630" alt="">' if p.get("cover") else ''}
        <div class="prose">
{p["html"]}
        </div>
        <div class="cta post-cta">{"".join(extra)}</div>
        {post_nav(lang, older, newer)}
      </div>
    </article>
  </main>
'''
    image = (SITE + p['image']) if p['image'] and p['image'].startswith('/') else p['image']  # none: the language's default card (render)
    posting = {
        '@context': 'https://schema.org', '@type': 'BlogPosting',
        'headline': p['title'], 'description': p['description'],
        'datePublished': p['date'].isoformat(), 'dateModified': p['date'].isoformat(),
        'url': url(lang, post_path(p)), 'mainEntityOfPage': url(lang, post_path(p)),
        'inLanguage': lang, 'image': post_images(p) or image,
        'author': {'@type': 'Organization', 'name': 'ZiBrick contributors', 'url': SITE},
        'publisher': {'@type': 'Organization', 'name': 'ZiBrick', 'url': SITE,
                      'logo': {'@type': 'ImageObject', 'url': SITE + '/img/apple-icon-180x180.png'}},
    }
    crumbs = {
        '@context': 'https://schema.org', '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': t['home'], 'item': url(lang)},
            {'@type': 'ListItem', 'position': 2, 'name': t['blog'], 'item': url(lang, 'blog/')},
            {'@type': 'ListItem', 'position': 3, 'name': p['title'], 'item': url(lang, post_path(p))},
        ],
    }
    return render(lang, post_path(p), main, title=f'{p["title"]} — ZiBrick', description=p['description'],
                  alternates=alternates, og_type='article', image=image, jsonld_items=[posting, crumbs])


# ---- kit pages ----

KIT_ORDER = ['lego-mindstorms-nxt', 'lego-mindstorms-ev3', 'lego-spike', 'lego-boost-technic-hub', 'lego-technic-move-hub',
             'lego-wedo', 'lego-duplo-train', 'xiaomi-mi-robot-builder', 'sphero', 'robotis-dream', 'buwizz', 'clementoni',
             'lego-education-science', 'microbit-cars', 'sbrick-circuit-cubes']


def front_matter(path):
    text = path.read_text(encoding='utf-8')
    meta, body = {}, text
    if text.startswith('---\n'):
        head, body = text[4:].split('\n---\n', 1)
        for line in head.splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                v = v.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
                    v = v[1:-1]  # YAML-style quotes, needed when the value has a colon
                meta[k.strip()] = v
    return meta, body


def load_kits():
    kits = {}
    for path in sorted((ROOT / '_kits').glob('*.md')):
        m = re.match(r'(.+)\.(\w\w)\.md$', path.name)
        meta, body = front_matter(path)
        for need in ('name', 'title', 'description', 'h1', 'sim', 'art', 'status'):
            if need not in meta:
                sys.exit(f'{path.name}: front matter needs "{need}"')
        kits.setdefault(m.group(1), {})[m.group(2)] = {**meta, 'slug': m.group(1), 'lang': m.group(2), 'html': markdown(body)}
    unknown = set(kits) - set(KIT_ORDER)
    if unknown:
        sys.exit(f'_kits: add {", ".join(sorted(unknown))} to KIT_ORDER')
    return [kits[s] for s in KIT_ORDER if s in kits]


def kit_path(slug):
    return f'kits/{slug}/'


def kit_faq(page_html):
    """Questions are the h3 after the last h2 (FAQ / Вопросы), answers the paragraphs after each."""
    tail = page_html.rsplit('<h2>', 1)[-1]
    return [{'@type': 'Question', 'name': html.unescape(re.sub('<[^>]+>', '', q)),
             'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(re.sub('<[^>]+>', '', a))}}
            for q, a in re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>', tail, re.S)]


def badge(lang, status):
    return f'<span class="badge {"ok" if status == "ok" else "beta"}">{esc(T[lang]["ok" if status == "ok" else "beta"])}</span>'


def crumbs_ld(lang, items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}


KIT_CARD = {'lego-mindstorms-nxt': 'kits.nxt', 'lego-mindstorms-ev3': 'kits.ev3', 'xiaomi-mi-robot-builder': 'kits.mi', 'lego-spike': 'kits.spike', 'lego-boost-technic-hub': 'kits.pup', 'lego-technic-move-hub': 'kits.move', 'lego-wedo': 'kits.wedo', 'lego-duplo-train': 'kits.duplo', 'sphero': 'kits.sphero', 'robotis-dream': 'kits.robotis', 'buwizz': 'kits.buwizz', 'clementoni': 'kits.clementoni', 'lego-education-science': 'kits.coral', 'microbit-cars': 'kits.microbitcar', 'sbrick-circuit-cubes': 'kits.sbrick'}  # the kit's card text on the home page (data-i18n key)


def card_text(lang, slug):
    key = KIT_CARD[slug]
    if lang != 'en' and key in RU:
        return RU[key]
    m = re.search(r'data-i18n="' + re.escape(key) + r'">(.*?)</p>', (ROOT / '_pages' / 'home.html').read_text(encoding='utf-8'), re.S)
    return html.unescape(m.group(1).strip())


def kits_index(lang, kits):
    t = T[lang]
    cards = []
    for k in kits:
        k = k.get(lang) or k['en']
        cards.append(f'''<article class="kit">
            <a class="kit-link" href="{root(lang)}{kit_path(k["slug"])}">{kitart.svg(k["art"])}</a>
            {badge(lang, k["status"])}
            <h2 class="h3"><a href="{root(lang)}{kit_path(k["slug"])}">{esc(k["name"])}</a></h2>
            <p>{esc(card_text(lang, k["slug"]))}</p>
          </article>''')
    main = f'''  <main class="kits-page">
    <section>
      <div class="wrap">
        <h1>{esc(t["kits_h1"])}</h1>
        <p class="lead">{esc(t["kits_lead"])}</p>
        <div class="kits">
          {"".join(cards)}
        </div>
        <p class="small">{esc(t["beta_note"])}</p>
      </div>
    </section>
  </main>
'''
    items = {'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': url(lang, kit_path(k[lang]['slug'] if lang in k else k['en']['slug'])),
         'name': (k.get(lang) or k['en'])['name']} for i, k in enumerate(kits)]}
    crumbs = crumbs_ld(lang, [(t['home'], url(lang)), (t['kits'], url(lang, 'kits/'))])
    return render(lang, 'kits/', main, title=t['kits_title'], description=t['kits_description'],
                  alternates={l: 'kits/' for l in LANGS}, jsonld_items=[items, crumbs])


def tested_html(k):
    """'tested' in the front matter: what was tried on a real kit, items split by '|'. The list goes
    after the first section (what works), before "how to connect"."""
    items = [i.strip() for i in k.get('tested', '').split('|') if i.strip()]
    if not items:
        return k['html']
    box = (f'<section class="tested"><h2>{esc(T[k["lang"]]["tested"])}</h2><ul>'
           + ''.join(f'<li>{esc(i)}</li>' for i in items) + '</ul></section>\n')
    first = k['html'].find('<h2', 1)
    return k['html'] + box if first < 0 else k['html'][:first] + box + k['html'][first:]


def kit_page(k, kits):
    lang, t = k['lang'], T[k['lang']]
    others = ''.join(f'<li><a href="{root(lang)}{kit_path(o[lang]["slug"])}">{esc(o[lang]["name"])}</a></li>'
                     for o in kits if lang in o and o[lang]['slug'] != k['slug'])
    main = f'''  <main class="kit-page">
    <article>
      <div class="wrap narrow">
        <nav class="crumbs small" aria-label="Breadcrumb"><a href="{root(lang)}">{esc(t["home"])}</a> › <a href="{root(lang)}kits/">{esc(t["kits"])}</a></nav>
        <div class="kit-head">
          <div class="kit-head-art">{kitart.svg(k["art"])}</div>
          <div>
            {badge(lang, k["status"])}
            <h1>{esc(k["h1"])}</h1>
            <div class="cta">
              <a class="btn primary" href="{APP}">{esc(t["open_app"])}</a>
              <a class="btn" href="{APP}/#/drive?sim={esc(k["sim"])}">{esc(t["try_sim"])}</a>
            </div>
          </div>
        </div>
        <div class="prose">
{tested_html(k)}
        </div>
        {f'<p class="small">{esc(t["beta_note"])}</p>' if k["status"] != "ok" else ""}
        <div class="cta post-cta">
          <a class="btn primary" href="{APP}">{esc(t["open_app"])}</a>
          <a class="btn" href="{APP}/#/drive?sim={esc(k["sim"])}">{esc(t["try_sim"])}</a>
        </div>
        <h2>{esc(t["other_kits"])}</h2>
        <ul class="kit-links">{others}</ul>
      </div>
    </article>
  </main>
'''
    alternates = {l: kit_path(k['slug']) for l in LANGS if l in next(x for x in kits if (x.get(lang) or {}).get('slug') == k['slug'])}
    crumbs = crumbs_ld(lang, [(t['home'], url(lang)), (t['kits'], url(lang, 'kits/')), (k['name'], url(lang, kit_path(k['slug'])))])
    faq = kit_faq(k['html'])
    ld = [crumbs] + ([{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': faq}] if faq else [])
    return render(lang, kit_path(k['slug']), main, title=k['title'], description=k['description'],
                  alternates=alternates, jsonld_items=ld)


def load_info():
    """Plain pages ({slug: {lang: page}}): title, description and h1 in the front matter, Markdown below."""
    pages = {}
    for path in sorted((ROOT / '_info').glob('*.md')):
        m = re.match(r'(.+)\.(\w\w)\.md$', path.name)
        meta, body = front_matter(path)
        for need in ('title', 'description', 'h1'):
            if need not in meta:
                sys.exit(f'{path.name}: front matter needs "{need}"')
        pages.setdefault(m.group(1), {})[m.group(2)] = {**meta, 'slug': m.group(1), 'lang': m.group(2), 'html': markdown(body)}
    return pages


def info_page(page, langs):
    lang = page['lang']
    main = f'''  <main class="kit-page">
    <article>
      <div class="wrap narrow">
        <h1>{esc(page["h1"])}</h1>
        <div class="prose">
{page["html"]}
        </div>
      </div>
    </article>
  </main>
'''
    return render(lang, f'{page["slug"]}/', main, title=page['title'], description=page['description'],
                  alternates={l: f'{page["slug"]}/' for l in langs})


def feed(lang, posts):
    t = T[lang]
    items = []
    for p in posts[:30]:
        link = url(lang, post_path(p))
        when = format_datetime(datetime(p['date'].year, p['date'].month, p['date'].day, 12, tzinfo=timezone.utc))
        items.append(f'''    <item>
      <title>{esc(p["title"])}</title>
      <link>{link}</link>
      <guid isPermaLink="true">{link}</guid>
      <pubDate>{when}</pubDate>
      <description>{esc(p["html"])}</description>
    </item>''')
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{esc(t["feed_title"])}</title>
    <link>{url(lang, "blog/")}</link>
    <description>{esc(t["blog_description"])}</description>
    <language>{lang}</language>
    <atom:link href="{url(lang, "blog/feed.xml")}" rel="self" type="application/rss+xml" />
{chr(10).join(items)}
  </channel>
</rss>
'''


# old addresses → where that content lives now (path relative to each language's root)
REDIRECTS = {
    'blog/zibrick-1-0-1/': 'blog/zibrick-1-0/',  # the 1.0.1 post was merged into 1.0 (2026-12-11)
}


def redirect_page(lang, target):
    to = url(lang, target)
    return (f'<!DOCTYPE html>\n<html lang="{lang}"><head><meta charset="utf-8"><title>ZiBrick</title>'
            f'<link rel="canonical" href="{to}"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0; url={to}"></head>'
            f'<body><a href="{to}">{to}</a></body></html>\n')


def not_found():
    main = '''  <main>
    <section class="not-found">
      <div class="wrap narrow">
        <p class="tag">404 · NO SIGNAL</p>
        <h1>Page not found</h1>
        <p class="lead" lang="ru">Страница не найдена</p>
        <div class="cta">
          <a class="btn primary" href="/">Home</a>
          <a class="btn" href="/ru/" lang="ru">На главную</a>
          <a class="btn" href="https://zibrick.app">zibrick.app</a>
        </div>
      </div>
    </section>
  </main>
'''
    return render('en', '404.html', main, title='Page not found — ZiBrick', description='Page not found',
                  alternates={}, noindex=True)


def sitemap(pages, images=None):
    """pages: list of ({lang: path}, lastmod or None); images: (lang, path) → picture URLs (Google image sitemap)"""
    images = images or {}
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml"'
           ' xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for alternates, lastmod in pages:
        for lang, path in alternates.items():
            out.append('  <url>')
            out.append(f'    <loc>{url(lang, path)}</loc>')
            if lastmod:
                out.append(f'    <lastmod>{lastmod}</lastmod>')
            if len(alternates) > 1:
                for l, p in alternates.items():
                    out.append(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{url(l, p)}" />')
            for img in images.get((lang, path), []):
                out.append(f'    <image:image><image:loc>{esc(img)}</image:loc></image:image>')
            out.append('  </url>')
    out.append('</urlset>')
    return '\n'.join(out) + '\n'


def main():
    drafts = '--drafts' in sys.argv
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for name in STATIC:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, OUT / name)
        else:
            shutil.copy2(src, OUT / name)

    posts = load_posts(drafts)
    by_slug = {}
    for p in posts:
        by_slug.setdefault(p['slug'], {})[p['lang']] = post_path(p)
    latest = posts[0]['date'] if posts else None
    kits = load_kits()
    pages = [({l: '' for l in LANGS}, latest), ({l: 'blog/' for l in LANGS}, latest), ({l: 'kits/' for l in LANGS}, latest)]
    pages += [({l: kit_path(k[l]['slug']) for l in LANGS if l in k}, latest) for k in kits]
    info = load_info()
    pages += [({l: f'{slug}/' for l in by_lang}, None) for slug, by_lang in info.items()]
    images = {}  # (lang, path) → picture URLs, for the sitemap
    for lang in LANGS:
        mine = [p for p in posts if p['lang'] == lang]
        write(f'{root(lang)[1:]}index.html', home(lang))
        write(f'{root(lang)[1:]}blog/index.html', blog_index(lang, mine))
        write(f'{root(lang)[1:]}blog/feed.xml', feed(lang, mine))
        write(f'{root(lang)[1:]}kits/index.html', kits_index(lang, kits))
        for k in kits:
            if lang in k:
                write(f'{root(lang)[1:]}{kit_path(k[lang]["slug"])}index.html', kit_page(k[lang], kits))
        for slug, by_lang in info.items():
            if lang in by_lang:
                write(f'{root(lang)[1:]}{slug}/index.html', info_page(by_lang[lang], list(by_lang)))
        for i, p in enumerate(mine):  # newest first
            older = mine[i + 1] if i + 1 < len(mine) else None
            newer = mine[i - 1] if i else None
            write(f'{root(lang)[1:]}{post_path(p)}index.html', post_page(p, by_slug[p['slug']], older, newer))
            images[(lang, post_path(p))] = post_images(p)
    seen = set()
    for p in posts:
        if p['slug'] not in seen:
            seen.add(p['slug'])
            pages.append((by_slug[p['slug']], p['date']))
    for old_path, target in REDIRECTS.items():
        for lang in LANGS:
            write(f'{root(lang)[1:]}{old_path}index.html', redirect_page(lang, target))
    write('404.html', not_found())
    write('sitemap.xml', sitemap(pages, images))
    write(f'{INDEXNOW_KEY}.txt', INDEXNOW_KEY + '\n')
    write('robots.txt', f'# ZiBrick: all crawlers welcome.\nUser-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    print(f'built {len(kits)} kits, {len(posts)} posts into {OUT.relative_to(ROOT)}/' + (' (with drafts)' if drafts else ''))


if __name__ == '__main__':
    main()
