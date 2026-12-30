#!/usr/bin/env python3
"""Cover pictures of the release posts: 1200×630, no words, so one picture serves both languages
and also works as the link preview (og:image).

Each cover: the big version number on the left, on the right the kits of that release
(line drawings from tools/kitart.py) and simple line icons of its main features.

  python3 tools/covers/covers.py OUT_DIR      → OUT_DIR/cover-<version>.svg
  node tools/covers/render.mjs OUT_DIR        → img/blog/cover-<version>.png (link previews)
  then WebP next to each PNG (the pages use it), e.g. with sharp: sharp(png).webp({ quality: 86 })

The posts use them with "image: /img/blog/cover-<version>.png" in the front matter.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import kitart  # noqa: E402

W, H = 1200, 630
BG = '#07070c'
LIME = '#c6ff3d'
MUTED = '#8a93a0'
FILL = kitart.FILL
LEGO = {'red': '#ff3b5c', 'green': '#3ddc84', 'yellow': '#ffd23d', 'blue': '#3d8bff', 'white': '#e6e9ee'}
ROBOTS = [LIME, '#29b6f6', '#ff4fd8', '#ffb300']  # the robot colors of the app (stores/fleet.js)

# the app's logo with see-through holes (webnxt/src/lib/logo.js, logoCutout({id: 'logo-cut', fill: '#c6ff3d'})):
# a Technic brick, a shock absorber, a beam and the point of a lightning bolt (viewBox 0..100)
LOGO = '<mask id="logo-cut" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100"><g fill="#fff" color="#fff"><g class="zl-all"><g transform="translate(7,3.67)"><g class="zl-brick"><rect x="20" y="19" width="46" height="13" rx="2"/><circle cx="26.5" cy="25.5" r="3.6" style="fill:#000"/><circle cx="43" cy="25.5" r="3.6" style="fill:#000"/><circle cx="59.5" cy="25.5" r="3.6" style="fill:#000"/><rect class="zl-s1" x="26" y="13" width="10" height="6" rx="1.5"/><rect class="zl-s2" x="44" y="13" width="10" height="6" rx="1.5"/></g><g class="zl-beam"><rect x="23.83" y="48.17" width="29.5" height="13" rx="6.5"/><circle cx="30.33" cy="54.67" r="3.6" style="fill:#000"/><circle cx="46.83" cy="54.67" r="3.6" style="fill:#000"/></g><g transform="translate(30.33,54.67) rotate(-45)"><g class="zl-shock"><g style="fill:#000;stroke:#000" stroke-width="5.2" stroke-linejoin="round"><circle cx="0" cy="0" r="6.2"/><rect x="4" y="-1.5" width="15.8" height="3"/></g><g class="zl-up"><g style="fill:#000;stroke:#000" stroke-width="5.2" stroke-linejoin="round"><circle cx="41.25" cy="0" r="6.2"/><rect x="19.8" y="-4.8" width="17.45" height="9.6"/><rect x="18.6" y="-5.6" width="2.2" height="11.2"/></g></g><circle cx="0" cy="0" r="6.2"/><rect x="4" y="-1.5" width="15.8" height="3"/><g class="zl-up"><circle cx="41.25" cy="0" r="6.2"/><rect x="19.8" y="-4.8" width="17.45" height="9.6"/><rect x="18.6" y="-5.6" width="2.2" height="11.2"/><circle cx="41.25" cy="0" r="3.1" style="fill:#000"/></g><circle cx="0" cy="0" r="3.1" style="fill:#000"/></g></g><polygon class="zl-tip" points="29.33,63.67 51.83,63.67 31.33,83.67"/></g></g></g></mask><rect width="100" height="100" fill="#c6ff3d" mask="url(#logo-cut)"/>'

# ---- feature icons: line drawings in a 100×100 box, stroke = the accent

S = f'fill="none" stroke="{LIME}" stroke-linejoin="round" stroke-linecap="round"'


def tile(x, y, glyph):
    """A puzzle tile of the picture-tile editor: a notch on the left, a tab on the right."""
    return (f'<path d="M{x},{y} h26 v8 a5,5 0 0 1 0,10 v8 h-26 v-8 a5,5 0 0 0 0,-10 z" fill="{FILL}"/>'
            f'<g transform="translate({x + 13},{y + 13})">{glyph}</g>')


HEART = ['01010', '11111', '11111', '01110', '00100']

ICONS = {
    'screen': f'<rect x="6" y="18" width="88" height="64" rx="4" fill="{FILL}"/><rect x="14" y="26" width="72" height="48"/>'
              '<circle cx="38" cy="44" r="5"/><circle cx="62" cy="44" r="5"/><path d="M36,60 q14,10 28,0"/>',
    'matrix': ''.join(f'<circle cx="{18 + 16 * c}" cy="{18 + 16 * r}" r="5"' + (f' fill="{LIME}"' if HEART[r][c] == '1' else '') + '/>'
                      for r in range(5) for c in range(5)),
    'lock': f'<rect x="18" y="44" width="64" height="48" rx="6" fill="{FILL}"/><path d="M32,44 v-12 a18,18 0 0 1 36,0 v12"/>'
            '<circle cx="50" cy="64" r="6"/><path d="M50,70 v10"/>',
    'horizon': f'<circle cx="50" cy="50" r="40" fill="{FILL}"/><path d="M12,60 L88,40"/><path d="M36,50 h-12 M64,50 h12 M50,50 v8"/>'
               '<circle cx="50" cy="50" r="3"/>',
    'tiles': tile(4, 37, '<path d="M0,6 v-12 M-5,-1 l5,-5 l5,5"/>') + tile(36, 37, '<path d="M-6,0 h12 M1,-5 l5,5 l-5,5"/>')
             + tile(68, 37, '<path d="M6,0 A6,6 0 1 1 0,-6"/><path d="M-2,-9 l3,3 l-3,3"/>'),
    'wheel': '<circle cx="50" cy="50" r="38" fill="#0d0d13"/><circle cx="50" cy="50" r="10"/>'
             '<path d="M14,44 h26 M60,44 h26 M50,60 v28"/>',
    'sticks': '<circle cx="26" cy="50" r="22" fill="#0d0d13"/><circle cx="26" cy="38" r="9"/>'
              '<circle cx="74" cy="50" r="22" fill="#0d0d13"/><circle cx="86" cy="50" r="9"/>',
    'star': '<polygon points="50,8 61,38 93,38 67,57 77,89 50,70 23,89 33,57 7,38 39,38" fill="#0d0d13"/>',
    'replay': '<path d="M80,50 a30,30 0 1 1 -9,-21"/><path d="M73,12 v18 h-18"/><circle cx="50" cy="50" r="8" fill="#ff3b5c" stroke="none"/>',
    'mic': '<rect x="38" y="10" width="24" height="46" rx="12" fill="#0d0d13"/><path d="M26,46 a24,24 0 0 0 48,0 M50,70 v18 M36,90 h28"/>',
    # a DUPLO track seen from above: two rails, the coloured action bricks between them
    'track': f'<rect x="4" y="26" width="92" height="7" rx="2" fill="{FILL}"/><rect x="4" y="67" width="92" height="7" rx="2" fill="{FILL}"/>'
             + ''.join(f'<rect x="{x}" y="40" width="16" height="20" rx="3" fill="{c}" stroke="none"/>'
                       f'<circle cx="{x + 8}" cy="50" r="4" fill="none" stroke="{BG}" stroke-width="2"/>'
                       for x, c in ((8, LEGO['red']), (31, LEGO['green']), (54, LEGO['yellow']), (77, LEGO['blue']))),
    'sliders': f'<path d="M22,10 v80 M50,10 v80 M78,10 v80"/><rect x="12" y="56" width="20" height="12" fill="{FILL}"/>'
               f'<rect x="40" y="22" width="20" height="12" fill="{FILL}"/><rect x="68" y="42" width="20" height="12" fill="{FILL}"/>',
    'chart': '<path d="M10,8 v82 h84"/><path d="M14,70 L32,50 L48,60 L66,28 L90,38"/>'
             '<path d="M14,80 L34,74 L52,80 L70,64 L90,70" stroke="#29b6f6"/>',
    'timer': '<circle cx="50" cy="56" r="36" fill="#0d0d13"/><path d="M42,10 h16 M50,10 v10 M50,56 L66,40 M80,24 l6,-6"/>',
    'qr': f'<rect x="8" y="8" width="84" height="84" fill="{FILL}"/>'
          + ''.join(f'<rect x="{x}" y="{y}" width="22" height="22"/><rect x="{x + 7}" y="{y + 7}" width="8" height="8" fill="{LIME}"/>'
                    for x, y in ((16, 16), (62, 16), (16, 62)))
          + ''.join(f'<rect x="{x}" y="{y}" width="7" height="7" fill="{LIME}" stroke="none"/>'
                    for x, y in ((48, 20), (48, 34), (64, 50), (78, 50), (50, 64), (64, 72), (78, 80), (50, 82))),
    'keycap': f'<rect x="10" y="18" width="80" height="64" rx="8" fill="{FILL}"/><path d="M10,70 h80"/>'
              f'<text x="50" y="52" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="16" fill="{LIME}" stroke="none">Ctrl K</text>',
    'beacon': f'<rect x="28" y="30" width="44" height="62" rx="4" fill="{FILL}"/><rect x="38" y="36" width="24" height="8" rx="2"/>'
              f'<rect x="34" y="52" width="9" height="12" rx="3"/><rect x="57" y="52" width="9" height="12" rx="3"/>'
              f'<rect x="34" y="70" width="9" height="12" rx="3"/><rect x="57" y="70" width="9" height="12" rx="3"/>'
              f'<path d="M42,62 h0" /><rect x="46" y="68" width="8" height="14" fill="{LEGO["red"]}" stroke="none"/>'
              '<path d="M36,22 a18,18 0 0 1 28,0 M28,14 a30,30 0 0 1 44,0" />',
    'battery': f'<rect x="8" y="26" width="76" height="48" rx="4" fill="{FILL}"/><rect x="84" y="40" width="8" height="20"/>'
               '<path d="M16,44 L30,46 L42,52 L56,54 L68,62 L76,64"/>',
    'profiles': f'<rect x="28" y="8" width="56" height="70" rx="4" fill="{FILL}"/><rect x="14" y="22" width="56" height="70" rx="4" fill="{FILL}"/>'
                '<circle cx="42" cy="46" r="11"/><path d="M24,82 a18,16 0 0 1 36,0"/>',
    # a gamepad seen from above: d-pad on the left, four face buttons on the right
    'gamepad': f'<path d="M26,30 H74 C88,30 96,42 98,60 C100,78 92,88 82,84 C76,82 72,74 66,70 H34 C28,74 24,82 18,84 C8,88 0,78 2,60 C4,42 12,30 26,30 Z" fill="{FILL}"/>'
               '<path d="M18,52 h16 M26,44 v16"/><circle cx="74" cy="44" r="4"/><circle cx="74" cy="60" r="4"/>'
               '<circle cx="66" cy="52" r="4"/><circle cx="82" cy="52" r="4" fill="#ff3b5c" stroke="none"/>',
    # a motor's turning reversed: two arrows going round the opposite ways
    'flip': '<path d="M20,40 a32,24 0 0 1 60,0"/><path d="M80,26 v14 h-14"/>'
            '<path d="M80,62 a32,24 0 0 1 -60,0"/><path d="M20,76 v-14 h14"/>',
    # languages: a globe with meridians and parallels
    'chip': f'<rect x="24" y="24" width="52" height="52" rx="4" fill="{FILL}"/>'
            '<path d="M36,24 v-14 M50,24 v-14 M64,24 v-14 M36,76 v14 M50,76 v14 M64,76 v14'
            ' M24,36 h-14 M24,50 h-14 M24,64 h-14 M76,36 h14 M76,50 h14 M76,64 h14"/>'
            '<path d="M50,36 v24 M40,52 l10,10 l10,-10"/>',
    'archive': f'<rect x="12" y="30" width="76" height="58" rx="4" fill="{FILL}"/><rect x="6" y="14" width="88" height="16" rx="3" fill="{FILL}"/>'
               '<path d="M40,46 h20"/>',
    'globe': f'<circle cx="50" cy="50" r="40" fill="{FILL}"/><ellipse cx="50" cy="50" rx="17" ry="40"/>'
             '<path d="M10,50 h80 M16,30 h68 M16,70 h68"/>',
    # a tile that speaks: a speaker with sound waves
    'speaker': f'<path d="M14,38 h16 l22,-18 v60 l-22,-18 h-16 z" fill="{FILL}"/>'
               '<path d="M64,38 a14,14 0 0 1 0,24 M72,28 a28,28 0 0 1 0,44 M80,18 a42,42 0 0 1 0,64"/>',
    # micro:bit: the board with a 5×5 LED grid and buttons A and B
    'microbit': f'<rect x="4" y="18" width="92" height="64" rx="8" fill="{FILL}"/><circle cx="16" cy="50" r="6"/><circle cx="84" cy="50" r="6"/>'
                + ''.join(f'<rect x="{31 + 9 * i}" y="{29 + 9 * j}" width="4" height="4" fill="{LIME}"/>' for i in range(5) for j in range(5)),
    # a motor box (SBrick, Circuit Cubes): a flat brick with studs and four ports
    'motorbox': f'<rect x="8" y="30" width="84" height="56" rx="4" fill="{FILL}"/>'
                + ''.join(f'<rect x="{14 + 20 * i}" y="20" width="12" height="10" rx="2" fill="{FILL}"/>' for i in range(4))
                + ''.join(f'<rect x="{16 + 20 * i}" y="72" width="8" height="8"/>' for i in range(4)),
    # a mecanum robot from above: four wheels with slanted rollers (an X), an arrow sideways
    'mecanum': f'<rect x="30" y="18" width="40" height="64" rx="4" fill="{FILL}"/>'
               + ''.join(f'<rect x="{x}" y="{y}" width="16" height="28" rx="3" fill="{FILL}"/>'
                         + ''.join(f'<path d="M{x + 2},{y + 6 + 7 * i + (8 if d > 0 else 0)} l12,{-8 * d}"/>' for i in range(3))
                         for x, y, d in ((10, 10, 1), (74, 10, -1), (10, 62, -1), (74, 62, 1)))
               + f'<path d="M36,50 h28 M56,42 l8,8 l-8,8" stroke="{LEGO["blue"]}"/>',
    # another voice: a wave that grows higher, with an arrow up
    'voice': f'<rect x="4" y="14" width="92" height="72" rx="6" fill="{FILL}"/>'
             '<path d="M12,50 q5,-10 10,0 t10,0 q5,-16 10,0 t10,0 q5,-24 10,0 t10,0 q5,-30 10,0 t10,0"/>'
             f'<path d="M78,32 v-12 M72,26 l6,-6 l6,6" stroke="{LEGO["blue"]}"/>',
    # the simulator field: a drawn line, a wall, a crate and a colored spot
    'code': f'<rect x="4" y="14" width="92" height="72" rx="6" fill="{FILL}"/>'
            '<path d="M38,30 c-9,0 -9,5 -9,11 v3 c0,5 -3,6 -7,6 c4,0 7,1 7,6 v3 c0,6 0,11 9,11"/>'
            '<path d="M62,30 c9,0 9,5 9,11 v3 c0,5 3,6 7,6 c-4,0 -7,1 -7,6 v3 c0,6 0,11 -9,11"/>'
            '<path d="M44,62 h12"/>',
    'field': f'<rect x="4" y="14" width="92" height="72" fill="{FILL}"/>'
             '<path d="M14,72 C24,40 44,70 56,46 S78,28 86,40" stroke-width="6" stroke="#5a5a6a"/>'
             f'<rect x="60" y="56" width="5" height="24" fill="{LIME}"/><circle cx="26" cy="32" r="8" fill="{LEGO["green"]}" stroke="none"/>'
             f'<rect x="72" y="62" width="14" height="14" stroke="{LEGO["yellow"]}"/><path d="M72,62 l14,14 M86,62 l-14,14" stroke="{LEGO["yellow"]}"/>',
    'fleet': ''.join(f'<rect x="{x}" y="{y}" width="40" height="40" rx="6" fill="{FILL}" stroke="{c}"/>'
                     f'<text x="{x + 20}" y="{y + 29}" text-anchor="middle" font-family="JetBrains Mono" font-weight="600" font-size="26" fill="{c}" stroke="none">{n}</text>'
                     for n, (x, y, c) in enumerate(((6, 6, ROBOTS[0]), (54, 6, ROBOTS[1]), (6, 54, ROBOTS[2]), (54, 54, ROBOTS[3])), 1)),
}

# ---- what each release shows: the first item is the big one

RELEASES = {
    '1.0':   ['nxt', 'ev3', 'mirobot'],
    '1.1':   ['spike', 'technichub', 'wedo2', 'tiles'],
    '1.2':   ['technichub', 'wheel', 'sticks'],
    '1.3':   ['duplo', 'star', 'replay'],
    '1.4':   ['tiles', 'mic', 'track'],
    '1.5':   ['technicmove', 'sphero', 'robotis'],
    '1.6':   ['buwizz', 'sliders', 'chart'],
    '1.7':   ['nxt', 'timer', 'qr'],
    '1.7.1': ['ev3', 'keycap'],
    '1.8':   ['ev3', 'beacon', 'battery'],
    '2.0':   ['fleet', 'clementoni', 'profiles'],
    '2.1':   ['sphero', 'gamepad', 'flip'],
    '2.2':   ['tiles', 'globe', 'speaker'],
    '2.4':   ['coral', 'sbrick', 'cubes', 'microbit', 'sphero'],
    '2.5':   ['spike', 'lock', 'horizon'],
    '2.6':   ['ev3', 'screen', 'matrix'],
    '2.7':   ['nxt', 'mecanum', 'gamepad', 'field'],
    '2.8':   ['ev3', 'code', 'field'],
}


def item(name, x, y, w, h):
    """Draw one item fitted into the box (x, y, w, h), centred."""
    if name in kitart.KITS:
        s = kitart.svg(name)
        vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
        k = min(w / vb[2], h / vb[3])
        dw, dh = vb[2] * k, vb[3] * k
        s = s.replace('class="kit-art" ', '').replace('stroke="currentColor"', f'stroke="{LIME}"')
        s = s.replace('vector-effect="non-scaling-stroke"', '').replace('stroke-width="1.4"', f'stroke-width="{2.6 / k:.2f}"')
        return s.replace('<svg ', f'<svg color="{LIME}" x="{x + (w - dw) / 2:.1f}" y="{y + (h - dh) / 2:.1f}" width="{dw:.1f}" height="{dh:.1f}" ', 1)
    k = min(w, h) / 100
    return (f'<g transform="translate({x + (w - 100 * k) / 2:.1f},{y + (h - 100 * k) / 2:.1f}) scale({k:.3f})" {S}'
            f' stroke-width="{3 / k * 1.6:.2f}">{ICONS[name]}</g>')


def names(rows, y=None):
    """The right side as a list: a lime square, the name, the details under it."""
    X, out = 560, []
    steps = [112 if sub else 76 for _, sub in rows]
    if y is None:
        y = 315 - (sum(steps) - 40) / 2  # the list centred on the version number
    for (name, sub), step in zip(rows, steps):
        out.append(f'<rect x="{X}" y="{y - 22}" width="16" height="16" fill="{LIME}"/>'
                   f'<text x="{X + 34}" y="{y - 6}" font-family="Tektur" font-weight="700" font-size="36" fill="#ffffff">{name}</text>')
        if sub:
            out.append(f'<text x="{X + 34}" y="{y + 34}" font-family="JetBrains Mono" font-weight="600" font-size="23" fill="{MUTED}">{sub}</text>')
        y += step
    return ''.join(out)


def art(items):
    if isinstance(items, dict):
        if 'art' not in items:
            return names(items['list'])
        kit, name, subs = items['art']
        cap = (f'<text x="860" y="140" font-family="Tektur" font-weight="700" font-size="36" fill="#ffffff">{name}</text>'
               + ''.join(f'<text x="860" y="{184 + 32 * i}" font-family="JetBrains Mono" font-weight="600" font-size="23" fill="{MUTED}">{t}</text>'
                         for i, t in enumerate(subs)))
        return item(kit, 560, 60, 270, 200) + cap + names(items['list'], 330)
    """The right side: the first item big, the rest in a column (or a 2-row grid for three)."""
    X, Y, AW, AH = 560, 70, 590, 490
    out = []
    big, rest = items[0], items[1:]
    if not rest:
        return item(big, X, Y, AW, AH)
    out.append(item(big, X, Y + 20, 300, AH - 40))
    cx, cw = X + 340, AW - 340
    n = len(rest)
    gap = 26
    ch = (AH - gap * (n - 1)) / n
    for i, name in enumerate(rest):
        out.append(item(name, cx, Y + i * (ch + gap), cw, ch))
    return ''.join(out)


def cover(version):
    size = min(230, 470 / (0.62 * len(version)))
    grid = ''.join(f'<path d="M{x},0V{H}"/>' for x in range(0, W, 40)) + ''.join(f'<path d="M0,{y}H{W}"/>' for y in range(0, H, 40))
    c = 22  # chamfer of the frame
    frame = f'M{24 + c},24 H{W - 24} V{H - 24 - c} L{W - 24 - c},{H - 24} H24 V{24 + c} Z'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter>
  <radialGradient id="spot" cx="0.72" cy="0.5" r="0.6"><stop offset="0" stop-color="{LIME}" stop-opacity=".09"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></radialGradient>
</defs>
<rect width="{W}" height="{H}" fill="{BG}"/>
<g stroke="#ffffff" stroke-opacity=".045" stroke-width="1">{grid}</g>
<rect width="{W}" height="{H}" fill="url(#spot)"/>
<path d="{frame}" fill="none" stroke="{LIME}" stroke-opacity=".35" stroke-width="2"/>
<g transform="translate(60,58) scale(.62)">{LOGO}</g>
<text x="128" y="103" font-family="Tektur" font-weight="800" font-size="34" letter-spacing="3" fill="#ffffff">ZIBRICK</text>
<text x="60" y="{372 + size * 0.1:.0f}" font-family="Tektur" font-weight="800" font-size="{size:.0f}" fill="{LIME}" filter="url(#glow)" opacity=".55">{version}</text>
<text x="60" y="{372 + size * 0.1:.0f}" font-family="Tektur" font-weight="800" font-size="{size:.0f}" fill="{LIME}">{version}</text>
<text x="64" y="560" font-family="JetBrains Mono" font-weight="600" font-size="26" fill="{MUTED}">zibrick.app</text>
{art(RELEASES[version])}
</svg>
'''


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'covers')
    out.mkdir(parents=True, exist_ok=True)
    for v in RELEASES:
        (out / f'cover-{v}.svg').write_text(cover(v), encoding='utf-8')
    print(f'{len(RELEASES)} covers → {out}/')
