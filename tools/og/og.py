"""Link preview cards img/og.png (EN) and img/og.ru.png (RU), 1200×630, as SVG for resvg.

    python3 tools/og/og.py DIR && node tools/og/render.mjs DIR

The logo comes from webnxt/src/lib/logo.js (logoCutout), the screenshot from img/car[.ru].png.
Fonts in fonts/: @fontsource Latin + Cyrillic subsets as TTF (tools/youtube/woff2ttf.mjs); the Cyrillic
faces are renamed TektuC / JetBrains MonC, since resvg keeps one face per family name.
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BG, LIME, INK, MUTED, GRID = '#07070c', '#c6ff3d', '#f2f2f5', '#a3a0b8', '#15151d'
CARDS = {
    'og': {'title': ['DRIVE AND PROGRAM', 'ROBOT KITS IN THE', 'BROWSER'], 'sub': 'No install, free and open source', 'shot': 'car.png'},
    'og.ru': {'title': ['ПУЛЬТ И', 'ПРОГРАММИРОВАНИЕ', 'РОБОТОВ-', 'КОНСТРУКТОРОВ В', 'БРАУЗЕРЕ'], 'sub': 'Без установки, бесплатно, открытый код', 'shot': 'car.ru.png', 'cyr': True},
}


def logo():
    js = "import('" + str(ROOT.parent / 'webnxt/src/lib/logo.js') + "').then(m => process.stdout.write(m.logoCutout({ id: 'og-logo', fill: '" + LIME + "' }) + '\\n' + m.LOGO_VIEWBOX))"
    cut, box = subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout.rsplit('\n', 1)
    return cut, box


def card(c, cut, box):
    grid = ''.join(f'<path d="M{x},0V630"/>' for x in range(0, 1201, 40)) + ''.join(f'<path d="M0,{y}H1200"/>' for y in range(0, 631, 40))
    title = ''.join(f'<text x="64" y="{205 + 52 * i}">{line}</text>' for i, line in enumerate(c['title']))
    sub_y = 205 + 52 * (len(c['title']) - 1) + 62
    shot_h = round(684 * 651 / 1038)
    # resvg takes the first family of the list that exists: Cyrillic texts name the Cyrillic face first
    display, mono = ('TektuC, Tektur', 'JetBrains MonC, JetBrains Mono') if c.get('cyr') else ('Tektur', 'JetBrains Mono')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="630" viewBox="0 0 1200 630">
<defs><radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{LIME}" stop-opacity=".16"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></radialGradient>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter></defs>
<rect width="1200" height="630" fill="{BG}"/>
<g stroke="{GRID}" stroke-width="1">{grid}</g>
<ellipse cx="1000" cy="340" rx="380" ry="280" fill="url(#glow)"/>
<svg x="64" y="62" width="76" height="76" viewBox="{box}"><g filter="url(#blur)" opacity=".8">{cut.replace('og-logo', 'og-logo-glow')}</g>{cut}</svg>
<text x="158" y="115" font-family="Tektur" font-weight="700" font-size="40" letter-spacing="5.6" fill="{INK}">ZIBRICK</text>
<g font-family="{display}" font-weight="700" font-size="46" fill="{INK}">{title}</g>
<text x="64" y="{sub_y}" font-family="{mono}" font-size="20" letter-spacing=".8" fill="{MUTED}">{c['sub']}</text>
<text x="64" y="562" font-family="JetBrains Mono" font-size="24" letter-spacing="1.9" fill="{LIME}">zibrick.app</text>
<rect x="600.5" y="110.5" width="700" height="{shot_h + 16}" fill="#101016" stroke="#33333f"/>
<image x="608" y="118" width="684" height="{shot_h}" xlink:href="{ROOT / 'img' / c['shot']}"/>
<path d="M592,124V101H614" fill="none" stroke="{LIME}" stroke-width="2"/>
</svg>'''


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'og')
    out.mkdir(parents=True, exist_ok=True)
    cut, box = logo()
    for name, c in CARDS.items():
        (out / f'{name}.svg').write_text(card(c, cut, box))
    print(f'{len(CARDS)} cards → {out}/')
