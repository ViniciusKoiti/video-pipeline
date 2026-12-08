// Quadros parados dos bonecos do longo (sem vídeo). Na pasta video/, sem instalar nada; rodar cpu_probe() antes:
//   node src/previews/erro-fatal-light/render.mjs --stills          16 quadros + folha numerada + verificacao.json
//   node src/previews/erro-fatal-light/render.mjs --frames 100,200 --out /pasta   quadros soltos (só a camada)
//   node src/previews/erro-fatal-light/render.mjs --anime           22 quadros dos trechos do anime + folha-anime.jpg
//   node src/previews/erro-fatal-light/render.mjs --janelas         uma camada por momento (ProRes 4444 com alfa) + janelas.json
//   node src/previews/erro-fatal-light/render.mjs --prores          (não usar sem pedido) camada inteira, ProRes 4444 com alfa
// Os momentos em tela cheia trazem o próprio fundo. O motivo do canto é transparente: o quadro sai composto sobre a prévia
// do longo (data/episodes/erro-fatal-light/renders/preview.mp4), na mesma cena e na mesma fração dela (a prévia tem a voz
// antiga, com outros tempos; as cenas e os planos são os mesmos).
import {execFileSync, spawnSync} from 'node:child_process';
import {existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import {CORNER, DEIXAS, FPS, MOMENTS, STILLS, STILLS_ANIME, momentAt} from './timing.ts';

const out = path.resolve('../renders/erro-fatal-light/bonecos-longo');
const tmp = path.join(out, 'camada');
mkdirSync(tmp, {recursive: true});
const episode = path.resolve('../data/episodes/erro-fatal-light');
const preview = path.join(episode, 'renders/preview.mp4');
const old = Object.fromEntries(JSON.parse(readFileSync(path.join(episode, 'episode.json'), 'utf8')).scenes
  .map((s) => [s.id, {start: s.start_ms / 1000, dur: s.duration_ms / 1000}]));
const serveUrl = await bundle({entryPoint: path.resolve('src/previews/erro-fatal-light/index.tsx'), publicDir: null});
const browserExecutable = path.resolve('../data/episodes/banco-digital-dinheiro-pt/kit/.remotion/chrome-headless-shell/linux64/chrome-headless-shell-linux64/chrome-headless-shell');
if (!existsSync(browserExecutable)) throw new Error('Chromium local não encontrado; não baixar automaticamente.');
const browser = await openBrowser('chrome', {browserExecutable});

function alphaBox(file) {
  const run = spawnSync('ffmpeg', ['-hide_banner', '-i', file, '-vf', 'alphaextract,bbox=min_val=16', '-f', 'null', '-'], {encoding: 'utf8'});
  const m = [...run.stderr.matchAll(/x1:(\d+) x2:(\d+) y1:(\d+) y2:(\d+)/g)].at(-1);
  return m ? {x0: +m[1], x1: +m[2], y0: +m[3], y1: +m[4]} : null;
}

try {
  const composition = await selectComposition({serveUrl, id: 'LongoBonecos', puppeteerInstance: browser});
  const framesArg = process.argv.indexOf('--frames');
  if (framesArg > 0) {
    // Quadros soltos de conferência, só a camada (com alfa): --frames 100,200 --out /pasta
    const dir = path.resolve(process.argv[process.argv.indexOf('--out') + 1] ?? tmp);
    mkdirSync(dir, {recursive: true});
    for (const frame of process.argv[framesArg + 1].split(',').map(Number)) {
      await renderStill({serveUrl, composition, frame, imageFormat: 'png', puppeteerInstance: browser,
        output: path.join(dir, `conferencia-${String(frame).padStart(5, '0')}.png`)});
    }
    console.log('Quadros de conferência em', dir);
  } else if (process.argv.includes('--anime')) {
    // Quadros dos trechos do anime (tela cheia, fundo próprio) e folha numerada com cena e palavra de deixa.
    const report = [];
    for (const still of STILLS_ANIME) {
      const file = path.join(out, `${still.name}.png`);
      await renderStill({serveUrl, composition, frame: still.frame, imageFormat: 'png', output: file, puppeteerInstance: browser});
      report.push({still: still.name, frame: still.frame, seconds: +(still.frame / FPS).toFixed(2), scene: still.scene, label: still.label,
        moment: momentAt(still.frame)?.id});
      console.log(`${still.name}: ${(still.frame / FPS).toFixed(2)} s`);
    }
    const labels = STILLS_ANIME.map((s, i) => {
      const f = path.join(tmp, `rotulo-${i}.txt`);
      writeFileSync(f, `${i + 1} · ${s.label}`);
      return f;
    });
    const font = '/usr/share/fonts/opentype/inter/Inter-Bold.otf';
    const n = STILLS_ANIME.length;
    const graph = [...STILLS_ANIME.map((_, i) => `[${i}:v]scale=480:270,drawtext=fontfile=${font}:textfile=${labels[i]}:x=8:y=8:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=6[v${i}]`),
      `${STILLS_ANIME.map((_, i) => `[v${i}]`).join('')}xstack=inputs=${n}:layout=${STILLS_ANIME.map((_, i) => `${(i % 4) * 480}_${Math.floor(i / 4) * 270}`).join('|')}:fill=black[o]`].join(';');
    execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', ...STILLS_ANIME.flatMap((s) => ['-i', path.join(out, `${s.name}.png`)]),
      '-filter_complex', graph, '-map', '[o]', '-frames:v', '1', '-q:v', '3', path.join(out, 'folha-anime.jpg')]);
    writeFileSync(path.join(out, 'verificacao-anime.json'), JSON.stringify({stills: report}, null, 2) + '\n');
    console.log('Folha do anime em', path.join(out, 'folha-anime.jpg'));
  } else if (process.argv.includes('--janelas')) {
    // Uma camada por momento (ProRes 4444 com alfa), só com os quadros da janela; entrada de cada uma em janelas.json.
    // --so abertura,animeA: renderiza só esses momentos; os outros reaproveitam a janela já pronta do mesmo momento.
    const soArg = process.argv.indexOf('--so');
    const only = soArg > 0 ? new Set(process.argv[soArg + 1].split(',')) : null;
    const list = [];
    for (const [n, m] of MOMENTS.entries()) {
      const file = `janela-${n + 1}-${m.id}-4444.mov`;
      if (only && !only.has(m.id)) {
        const ready = readdirSync(out).filter((f) => f.endsWith(`-${m.id}-4444.mov`)).sort().at(-1);
        if (!ready) throw new Error(`janela ${m.id} sem arquivo pronto; inclua o momento em --so`);
        list.push({file: ready, momento: m.id, telaCheia: m.full, entradaSegundos: +(m.from / FPS).toFixed(3),
          saidaSegundos: +(m.to / FPS).toFixed(3), quadroInicial: m.from, quadros: m.to - m.from, reaproveitada: true});
        console.log(`${ready}: reaproveitada (${m.id})`);
        continue;
      }
      const started = Date.now();
      await renderMedia({serveUrl, composition, codec: 'prores', proResProfile: '4444', pixelFormat: 'yuva444p10le', imageFormat: 'png',
        frameRange: [m.from, m.to - 1], concurrency: 1, muted: true, puppeteerInstance: browser, logLevel: 'error',
        outputLocation: path.join(out, file)});
      list.push({file, momento: m.id, telaCheia: m.full, entradaSegundos: +(m.from / FPS).toFixed(3), saidaSegundos: +(m.to / FPS).toFixed(3),
        quadroInicial: m.from, quadros: m.to - m.from, renderSegundos: Math.round((Date.now() - started) / 1000)});
      console.log(`${file}: entra em ${(m.from / FPS).toFixed(2)} s, ${m.to - m.from} quadros`);
      writeFileSync(path.join(out, 'janelas.json'), JSON.stringify({fps: FPS, deixas: DEIXAS.voz, janelas: list}, null, 2) + '\n');
    }
    writeFileSync(path.join(out, 'janelas.json'), JSON.stringify({fps: FPS, deixas: DEIXAS.voz, janelas: list}, null, 2) + '\n');
  } else if (process.argv.includes('--prores')) {
    await renderMedia({serveUrl, composition, codec: 'prores', proResProfile: '4444', pixelFormat: 'yuva444p10le', imageFormat: 'png',
      concurrency: 1, muted: true, puppeteerInstance: browser, outputLocation: path.join(out, 'camada-bonecos-longo-4444.mov')});
  } else {
    const report = [];
    for (const still of STILLS) {
      const layer = path.join(tmp, `${still.name}.png`);
      await renderStill({serveUrl, composition, frame: still.frame, imageFormat: 'png', output: layer, puppeteerInstance: browser});
      const file = path.join(out, `${still.name}.png`);
      const scene = DEIXAS.scenes[still.scene];
      const frac = (still.frame / FPS - scene.start) / (scene.end - scene.start);
      const t = old[still.scene].start + frac * old[still.scene].dur;
      // Fundo real: a prévia na mesma cena; a camada (com alfa) por cima.
      execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-ss', t.toFixed(3), '-i', preview, '-i', layer,
        '-filter_complex', '[0:v]scale=1920:1080[b];[b][1:v]overlay=0:0:format=auto', '-frames:v', '1', file]);
      const m = momentAt(still.frame);
      const box = alphaBox(layer);
      const inCorner = m.full || (box && box.x0 >= CORNER.box.x0 && box.x1 <= CORNER.box.x1 && box.y0 >= CORNER.box.y0 && box.y1 <= CORNER.box.y1);
      report.push({still: still.name, frame: still.frame, seconds: +(still.frame / FPS).toFixed(2), scene: still.scene, moment: m.id,
        previewSeconds: +t.toFixed(2), alphaBox: box, insideCornerBox: inCorner});
      console.log(`${still.name}: ${m.id} ${box ? `${box.x0}-${box.x1} × ${box.y0}-${box.y1}` : 'vazio'}${inCorner ? '' : ' FORA DO CANTO'}`);
    }
    const inputs = STILLS.flatMap((s) => ['-i', path.join(out, `${s.name}.png`)]);
    const font = '/usr/share/fonts/opentype/inter/Inter-Bold.otf';
    const graph = [...STILLS.map((_, i) => `[${i}:v]scale=480:270,drawtext=fontfile=${font}:text='${i + 1}':x=10:y=8:fontsize=30:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=6[v${i}]`),
      `${STILLS.map((_, i) => `[v${i}]`).join('')}xstack=inputs=${STILLS.length}:layout=${STILLS.map((_, i) => `${(i % 4) * 480}_${Math.floor(i / 4) * 270}`).join('|')}[o]`].join(';');
    execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', ...inputs, '-filter_complex', graph, '-map', '[o]', '-frames:v', '1',
      '-q:v', '3', path.join(out, 'folha.jpg')]);
    writeFileSync(path.join(out, 'verificacao.json'), JSON.stringify({deixas: {voz: DEIXAS.voz, estimadas: DEIXAS.estimated}, stills: report}, null, 2) + '\n');
    console.log('Quadros e folha em', out);
  }
} finally {
  await browser.close({silent: true});
}
