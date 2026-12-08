import {existsSync, mkdirSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, renderStill, selectComposition} from '@remotion/renderer';

const out = path.resolve('../renders/light-vies-confirmacao');
mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/previews/light-vies-confirmacao/index.tsx'), publicDir: null,
  webpackOverride: (config) => ({...config, resolve: {...config.resolve,
    alias: {...config.resolve?.alias, '@remotion/paths$': path.resolve('src/previews/light-vies-confirmacao/paths-compat.mjs')},
  }}),
});
// shortcut: reutiliza o Chromium em cache deste workspace; parametrizar ao portar o piloto.
const browserExecutable = path.resolve('../data/episodes/banco-digital-dinheiro-pt/kit/.remotion/chrome-headless-shell/linux64/chrome-headless-shell-linux64/chrome-headless-shell');
if (!existsSync(browserExecutable)) throw new Error('Chromium local não encontrado; não baixar automaticamente.');
const browser = await openBrowser('chrome', {browserExecutable});
let lastProgress = -1;
try {
  const composition = await selectComposition({serveUrl, id: 'LightPiloto', puppeteerInstance: browser});
  const frames = [0, 180, 275, 365, 415, 475, 650, 860, 899];
  for (const frame of frames) {
    await renderStill({serveUrl, composition, frame, imageFormat: 'png', scale: 1,
      output: path.join(out, `quadro-${String(frame).padStart(3, '0')}.png`), puppeteerInstance: browser});
  }
  console.log('Quadros de revisão prontos.');
  if (!process.argv.includes('--stills')) {
    const started = Date.now();
    await renderMedia({serveUrl, composition, outputLocation: path.join(out, 'piloto-light-v1.mp4'),
      codec: 'h264', pixelFormat: 'yuv420p', colorSpace: 'bt709', crf: 19, x264Preset: 'fast', scale: 1.5,
      concurrency: 1, muted: true, puppeteerInstance: browser, logLevel: 'error',
      onProgress: ({progress}) => {
        const percent = Math.floor(progress * 10) * 10;
        if (percent > lastProgress) {lastProgress = percent; console.log(`Render: ${percent}%`);}
      },
    });
    writeFileSync(path.join(out, 'render.json'), JSON.stringify({frames: composition.durationInFrames,
      fps: composition.fps, width: 1920, height: 1080, seconds: 30, muted: true,
      renderSeconds: Math.round((Date.now() - started) / 1000)}, null, 2) + '\n');
    console.log('Vídeo pronto:', path.join(out, 'piloto-light-v1.mp4'));
  }
} finally {
  await browser.close({silent: true});
}
