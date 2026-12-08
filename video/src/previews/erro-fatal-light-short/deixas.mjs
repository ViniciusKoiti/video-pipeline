// Gera deixas.json (cenas e deixas da camada de bonecos) a partir da pasta de um episódio do Short:
//   node src/previews/erro-fatal-light-short/deixas.mjs ../data/episodes/erro-fatal-light-short-caio-pt
// Lê content.voz.json (duração de cada cena, na ordem) e palavras.words.json (segundos de cada palavra). Trocar a voz =
// rodar de novo; o código não muda. O apelido (slug) sai do nome da pasta e separa as saídas em renders/.
import {readFileSync, writeFileSync} from 'node:fs';
import path from 'node:path';

const OUR_SCENES = ['tv', 'light', 'mapa', 'close', 'buraco', 'lupa'];
// Deixa → palavra falada (primeira ocorrência depois de `after`, se houver). A comparação ignora acento e pontuação.
const CUE_WORDS = {
  balloon: {word: 'alguém'}, raiva: {word: 'raiva'}, escreve: {word: 'escreve'}, rabiscoFim: {word: 'mata'},
  regiao: {word: 'região'}, pior: {word: 'pior'}, cava: {word: 'cava'}, fundo: {word: 'fundo', after: 'cava'},
  pistas: {word: 'pistas'}, embaixo: {word: 'embaixo'},
};
const norm = (w) => w.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().replace(/[^a-z0-9]/g, '');

export function buildCues(episodeDir) {
  const contentFile = path.join(episodeDir, 'content.voz.json');
  const wordsFile = path.join(episodeDir, 'palavras.words.json');
  const content = JSON.parse(readFileSync(contentFile, 'utf8'));
  const words = JSON.parse(readFileSync(wordsFile, 'utf8'));
  if (content.scenes.length !== OUR_SCENES.length) throw new Error(`esperava 6 cenas, achei ${content.scenes.length}`);
  let t = 0;
  const scenes = content.scenes.map((s, i) => {
    const start = +t.toFixed(3);
    t += s.durationSec;
    return {id: OUR_SCENES[i], kit: s.id, start, end: +t.toFixed(3)};
  });
  const cues = {};
  for (const [cue, {word, after}] of Object.entries(CUE_WORDS)) {
    const from = after ? cues[after] : -1;
    const hit = words.find((w) => norm(w.text) === norm(word) && w.from > from);
    if (!hit) throw new Error(`palavra da deixa "${cue}" não encontrada: ${word}`);
    cues[cue] = hit.from;
  }
  const slug = path.basename(path.resolve(episodeDir)).replace(/^erro-fatal-light-short-?/, '').replace(/-?pt$/, '');
  return {
    fps: content.fps ?? 30, durationSec: +t.toFixed(3), slug,
    source: {episode: path.relative(path.resolve('..'), path.resolve(episodeDir)), content: 'content.voz.json',
      words: 'palavras.words.json'},
    scenes, cues, cueWords: Object.fromEntries(Object.entries(CUE_WORDS).map(([k, v]) => [k, v.word])),
  };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const dir = process.argv[2];
  if (!dir) throw new Error('uso: node deixas.mjs <pasta do episódio>');
  const data = buildCues(dir);
  const file = new URL('./deixas.json', import.meta.url);
  writeFileSync(file, JSON.stringify(data, null, 2) + '\n');
  console.log(`deixas.json: ${data.durationSec} s, ${data.scenes.length} cenas, deixas`, data.cues);
}
