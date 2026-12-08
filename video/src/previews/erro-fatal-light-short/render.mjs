// Uso (na pasta video/, sem instalar nada):
//   node src/previews/erro-fatal-light-short/render.mjs --stills    8 quadros de prévia + folha + medida do alfa
//   node src/previews/erro-fatal-light-short/render.mjs --prores    camada inteira em ProRes 4444 com alfa (.mov)
//   node src/previews/erro-fatal-light-short/render.mjs --webm      camada inteira em VP9 com alfa (.webm)
// Um processo de render só (concurrency 1) e o Chromium já em cache; rodar cpu_probe() antes.
import {execFileSync, spawnSync} from 'node:child_process';
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import {BOXES, DEIXAS, FPS, PROPOSED, RESERVED, SAFE, STILLS, sceneAt} from './timing.ts';

//   node src/previews/erro-fatal-light-short/render.mjs --frames 300,420 --out /pasta   quadros soltos de conferência
//   node src/previews/erro-fatal-light-short/render.mjs --stills --only 02,04           refaz só esses quadros de revisão
const arg = (name) => {
  const i = process.argv.indexOf(name);
  return i > 0 ? process.argv[i + 1] : undefined;
};
const mode = process.argv.includes('--prores') ? 'prores' : process.argv.includes('--webm') ? 'webm'
  : arg('--frames') ? 'frames' : 'stills';
// Cada voz (slug de deixas.json) tem os quadros na sua subpasta, para não sobrescrever os de outra versão; o vídeo fica
// na raiz como camada-bonecos[-slug]-4444.mov.
const root = path.resolve('../renders/erro-fatal-light-short');
const out = DEIXAS.slug ? path.join(root, DEIXAS.slug) : root;
const tag = DEIXAS.slug ? `-${DEIXAS.slug}` : '';
const alphaDir = path.join(out, 'alfa');
mkdirSync(alphaDir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/previews/erro-fatal-light-short/index.tsx'),
  publicDir: path.resolve('..', DEIXAS.source.episode, 'public')});
// shortcut: Chromium em cache de outro episódio deste workspace, como no piloto light-vies-confirmacao.
const browserExecutable = path.resolve('../data/episodes/banco-digital-dinheiro-pt/kit/.remotion/chrome-headless-shell/linux64/chrome-headless-shell-linux64/chrome-headless-shell');
if (!existsSync(browserExecutable)) throw new Error('Chromium local não encontrado; não baixar automaticamente.');
const browser = await openBrowser('chrome', {browserExecutable});

// Caixa do que foi desenhado (alfa > 16) num PNG transparente, pelo filtro bbox do ffmpeg (o log sai no stderr).
function alphaBoxOf(file) {
  const run = spawnSync('ffmpeg', ['-hide_banner', '-i', file, '-vf', 'alphaextract,bbox=min_val=16', '-f', 'null', '-'],
    {encoding: 'utf8'});
  if (run.status !== 0) throw new Error(`ffmpeg falhou em ${file}: ${run.stderr}`);
  const m = [...run.stderr.matchAll(/x1:(\d+) x2:(\d+) y1:(\d+) y2:(\d+)/g)].at(-1);
  if (!m) throw new Error(`sem caixa de alfa em ${file}`);
  return {x0: +m[1], x1: +m[2], y0: +m[3], y1: +m[4]};
}

try {
  if (mode === 'frames') {
    const dir = path.resolve(arg('--out') ?? alphaDir);
    mkdirSync(dir, {recursive: true});
    const composition = await selectComposition({serveUrl, id: 'LightShortCamada', inputProps: {preview: true}, puppeteerInstance: browser});
    for (const frame of arg('--frames').split(',').map(Number)) {
      await renderStill({serveUrl, composition, frame, imageFormat: 'png', inputProps: {preview: true}, puppeteerInstance: browser,
        output: path.join(dir, `conferencia-${String(frame).padStart(3, '0')}.png`)});
    }
    console.log('Quadros de conferência em', dir);
  } else if (mode === 'stills') {
    const preview = await selectComposition({serveUrl, id: 'LightShortCamada', inputProps: {preview: true}, puppeteerInstance: browser});
    const layer = await selectComposition({serveUrl, id: 'LightShortCamada', inputProps: {preview: false}, puppeteerInstance: browser});
    const only = arg('--only')?.split(',');
    const reportFile = path.join(out, 'verificacao.json');
    const previous = only && existsSync(reportFile) ? JSON.parse(readFileSync(reportFile, 'utf8')).stills : [];
    const report = [];
    for (const still of STILLS.filter((s) => !only || only.some((n) => s.name.startsWith(n)))) {
      const file = path.join(out, `quadro-${still.name}.png`);
      await renderStill({serveUrl, composition: preview, frame: still.frame, imageFormat: 'png', inputProps: {preview: true},
        output: file, puppeteerInstance: browser});
      const alphaFile = path.join(alphaDir, `alfa-${still.name}.png`);
      await renderStill({serveUrl, composition: layer, frame: still.frame, imageFormat: 'png', inputProps: {preview: false},
        output: alphaFile, puppeteerInstance: browser});
      const box = alphaBoxOf(alphaFile);
      const id = sceneAt(still.frame).id;
      const clashes = [...RESERVED, ...PROPOSED].filter((b) => b.scenes.includes(id) && box.y0 < b.y1 && box.y1 > b.y0)
        .map((b) => b.name);
      const unsafe = box.x0 < SAFE.left || box.x1 > SAFE.right + 12 || box.y0 < SAFE.top || box.y1 > SAFE.bottom;
      const declared = BOXES[id];
      const outside = box.x0 < declared.x0 || box.x1 > declared.x1 || box.y0 < declared.y0 || box.y1 > declared.y1;
      report.push({still: still.name, frame: still.frame, seconds: +(still.frame / FPS).toFixed(2), scene: id, alphaBox: box,
        clashes, unsafe, outsideDeclared: outside});
      console.log(`${still.name}: alfa ${box.x0}-${box.x1} × ${box.y0}-${box.y1}${clashes.length ? ` CHOCA: ${clashes}` : ''}${unsafe ? ' FORA DA ÁREA SEGURA' : ''}`);
    }
    const inputs = STILLS.flatMap((s) => ['-i', path.join(out, `quadro-${s.name}.png`)]);
    const font = '/usr/share/fonts/opentype/inter/Inter-Bold.otf';
    const label = (i) => `[${i}:v]scale=360:640,drawtext=fontfile=${font}:text='${i + 1}':x=14:y=12:fontsize=34:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=8[v${i}]`;
    const graph = [...STILLS.map((_, i) => label(i)),
      `${STILLS.map((_, i) => `[v${i}]`).join('')}xstack=inputs=8:layout=0_0|360_0|720_0|1080_0|0_640|360_640|720_640|1080_640[out]`].join(';');
    execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', ...inputs, '-filter_complex', graph, '-map', '[out]',
      '-frames:v', '1', '-q:v', '3', path.join(out, 'folha-8-quadros.jpg')]);
    const merged = STILLS.map((s) => report.find((r) => r.still === s.name) ?? previous.find((r) => r.still === s.name))
      .filter(Boolean);
    writeFileSync(reportFile, JSON.stringify({stills: merged}, null, 2) + '\n');
    console.log('Quadros, folha e verificacao.json prontos em', out);
  } else {
    const composition = await selectComposition({serveUrl, id: 'LightShortCamada', inputProps: {preview: false}, puppeteerInstance: browser});
    const prores = mode === 'prores';
    const file = path.join(root, prores ? `camada-bonecos${tag}-4444.mov` : `camada-bonecos${tag}-alfa.webm`);
    let last = -1;
    await renderMedia({serveUrl, composition, inputProps: {preview: false}, outputLocation: file, puppeteerInstance: browser,
      codec: prores ? 'prores' : 'vp9', ...(prores ? {proResProfile: '4444'} : {}),
      pixelFormat: prores ? 'yuva444p10le' : 'yuva420p', imageFormat: 'png', concurrency: 1, muted: true, logLevel: 'error',
      onProgress: ({progress}) => {
        const p = Math.floor(progress * 10) * 10;
        if (p > last) {last = p; console.log(`Render: ${p}%`);}
      },
    });
    console.log('Camada pronta:', file);
  }
} finally {
  await browser.close({silent: true});
}
