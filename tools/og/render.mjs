// SVG cards (tools/og/og.py) → img/og.png and img/og.ru.png. Fonts and resvg from tools/covers.
//   node tools/og/render.mjs DIR
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const here = dirname(fileURLToPath(import.meta.url));
const { Resvg } = createRequire(join(here, '../covers/render.mjs'))('@resvg/resvg-js');
const dir = resolve(process.argv[2] ?? 'og');
const fonts = join(here, 'fonts'); // Tektur 700 and JetBrains Mono 400, Latin + Cyrillic (from @fontsource, SIL OFL)
const fontFiles = readdirSync(fonts).map((f) => join(fonts, f));
for (const f of readdirSync(dir).filter((n) => n.endsWith('.svg'))) {
  const r = new Resvg(readFileSync(join(dir, f), 'utf8'), { font: { fontFiles, loadSystemFonts: false, defaultFontFamily: 'Tektur' } });
  writeFileSync(resolve(here, '../../img', f.replace(/\.svg$/, '.png')), r.render().asPng());
  console.log(f);
}
