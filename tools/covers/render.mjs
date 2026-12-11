// SVG covers (tools/covers/covers.py) → PNG in img/blog/.
//   npm i --no-save @resvg/resvg-js     (once, in this folder)
//   node tools/covers/render.mjs DIR
// Fonts: Tektur and JetBrains Mono (SIL Open Font License) as TTF in fonts/, since resvg reads no woff2.
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Resvg } from '@resvg/resvg-js';

const here = dirname(fileURLToPath(import.meta.url));
const dir = resolve(process.argv[2] ?? 'covers');
const out = resolve(here, '../../img/blog');
const fontFiles = readdirSync(join(here, 'fonts')).map((f) => join(here, 'fonts', f));

for (const f of readdirSync(dir).filter((n) => n.endsWith('.svg'))) {
  const r = new Resvg(readFileSync(join(dir, f), 'utf8'), { font: { fontFiles, loadSystemFonts: false, defaultFontFamily: 'Tektur' } });
  writeFileSync(join(out, f.replace(/\.svg$/, '.png')), r.render().asPng());
  console.log(f);
}
