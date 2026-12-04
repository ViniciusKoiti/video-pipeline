// Quadros dos bonecos em 2× (3840×2160) para a miniatura do longo. Na pasta video/, rodar cpu_probe() antes:
//   node src/previews/erro-fatal-light/miniatura.mjs <pasta-de-saida> 855,16547,17166
// Os momentos de tela cheia trazem o fundo escuro chapado; o recorte é feito depois, na pasta da miniatura.
import {mkdirSync} from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';

const [outArg, framesArg] = process.argv.slice(2);
if (!outArg || !framesArg) throw new Error('uso: miniatura.mjs <pasta> <quadro,quadro>');
const out = path.resolve(outArg);
mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/previews/erro-fatal-light/index.tsx'), publicDir: null});
const browserExecutable = path.resolve('../data/episodes/banco-digital-dinheiro-pt/kit/.remotion/chrome-headless-shell/linux64/chrome-headless-shell-linux64/chrome-headless-shell');
const browser = await openBrowser('chrome', {browserExecutable});
try {
  const composition = await selectComposition({serveUrl, id: 'LongoBonecos', puppeteerInstance: browser});
  for (const frame of framesArg.split(',').map(Number)) {
    const file = path.join(out, `bonecos-q${String(frame).padStart(5, '0')}-2x.png`);
    await renderStill({serveUrl, composition, frame, imageFormat: 'png', scale: 2, output: file, puppeteerInstance: browser});
    console.log(file);
  }
} finally {
  await browser.close({silent: true});
}
