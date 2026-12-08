// Gera deixas.json da camada de bonecos do longo `erro-fatal-light`:
//   node src/previews/erro-fatal-light/deixas.mjs
// Cenas: data/episodes/erro-fatal-light/cenas.words.json (início e fim pelo ffprobe dos WAVs) ou, sem ele,
// cenas-caio-1.0.json desta pasta. Palavras: palavras.words.json (Whisper) ou, sem ele, estimativa pelo texto de scenes.json
// ("estimated": true). Textos na tela: só as palavras-chave e o gráfico que o roteiro já põe nessas cenas (shots de
// scenes.json; a fonte do gráfico vem do episode.json), presos à âncora de cada plano.
import {existsSync, readFileSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {anchorFromWords, cueFromText, cueFromWords} from '../erro-fatal-light-short/rig/deixas.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const EPISODE = path.resolve(here, '../../../../data/episodes/erro-fatal-light');
export const CUES = {
  balloon: {scene: 'S01', word: 'alguém'}, raiva: {scene: 'S02', word: 'raiva'}, escreve: {scene: 'S02', word: 'escreve'},
  rabiscoFim: {scene: 'S02', word: 'mata'}, regiao: {scene: 'S03', word: 'região'}, pior: {scene: 'S04', word: 'pior'},
  cava: {scene: 'S05', word: 'cava'}, fundo: {scene: 'S05', word: 'fundo'},
  computador: {scene: 'S11', word: 'computador'}, quarenta: {scene: 'S12', word: ['quarenta', '40']},
  sequestrar: {scene: 'S14', word: 'sequestrar'}, doze: {scene: 'S15', word: ['doze', '12']},
  nome: {scene: 'S17', word: 'nome'}, funcionou: {scene: 'S17', word: 'funcionou'},
  tres: {scene: 'S43', word: ['três', '3']}, combinar: {scene: 'S48', word: 'combinar'}, tornar: {scene: 'S48', word: 'tornar'},
  cava58: {scene: 'S58', word: 'cava'}, fundo58: {scene: 'S58', word: 'fundo'}, na58: {scene: 'S58', word: 'na', after: 'fundo58'},
  comentarios: {scene: 'S59', word: 'comentários'}, quiser: {scene: 'S59', word: 'quiser'},
  // Trechos do anime (pedido do dono, 2026-11-19): cada ação está na fala da própria cena.
  isca: {scene: 'S06', word: 'isca'}, caderno6: {scene: 'S06', word: 'caderno'}, transmissao6: {scene: 'S06', word: 'transmissão'},
  nome6: {scene: 'S06', word: 'nome', after: 'transmissao6'},
  morrido: {scene: 'S07', word: 'morrido'}, condenado: {scene: 'S07', word: 'condenado'}, mensagem: {scene: 'S07', word: 'mensagem'},
  visto: {scene: 'S08', word: 'visto'}, morte8: {scene: 'S08', word: 'morte'}, japao8: {scene: 'S08', word: 'japão'},
  regiao8: {scene: 'S08', word: 'região'}, kanto8: {scene: 'S08', word: ['kanto', 'canto'], after: 'regiao8'},
  jura: {scene: 'S10', word: 'jura'}, humilhado: {scene: 'S10', word: 'humilhado'}, erro10: {scene: 'S10', word: 'erro'},
  depois10: {scene: 'S10', word: 'depois', after: 'humilhado'},
  hipotese: {scene: 'S11', word: 'hipótese'}, estudante: {scene: 'S11', word: 'estudante'}, light11: {scene: 'S11', word: 'light'},
  rastro: {scene: 'S11', word: 'rastro'}, sabendo: {scene: 'S11', word: 'sabendo'},
  disfarcar: {scene: 'S12', word: 'disfarçar'}, ocupados: {scene: 'S12', word: 'ocupados'},
  pista13: {scene: 'S13', word: 'pista'}, relatorio: {scene: 'S13', word: 'relatório'}, escolhe: {scene: 'S13', word: 'escolhe'},
  policia13: {scene: 'S13', word: 'polícia'},
  faz14: {scene: 'S14', word: 'faz'}, namorada: {scene: 'S14', word: 'namorada'}, perseguidor: {scene: 'S14', word: 'perseguidor'},
  agente14: {scene: 'S14', word: 'agente'},
  escrever15: {scene: 'S15', word: 'escrever'}, mata15: {scene: 'S15', word: 'mata'}, incluido: {scene: 'S15', word: 'incluído'},
  mortes24: {scene: 'S24', word: 'mortes'}, saiu: {scene: 'S24', word: 'saiu'}, policia24: {scene: 'S24', word: 'polícia'},
  conclui: {scene: 'S25', word: 'conclui'}, entre25: {scene: 'S25', word: 'entre'}, seguia25: {scene: 'S25', word: 'seguia'},
  noiva: {scene: 'S26', word: 'noiva'}, distintivo: {scene: 'S26', word: 'distintivo'}, kira26: {scene: 'S26', word: ['kira', 'quira']},
  finge: {scene: 'S27', word: 'finge'}, descobre: {scene: 'S27', word: 'descobre'}, documento: {scene: 'S27', word: 'documento'},
  escreve27: {scene: 'S27', word: 'escreve'},
  conhecesse: {scene: 'S28', word: 'conhecesse'}, parado: {scene: 'S28', word: 'parado'},
  escreveu53: {scene: 'S53', word: 'escreveu'}, raiva53: {scene: 'S53', word: 'raiva'}, kanto53: {scene: 'S53', word: ['kanto', 'canto']},
  matando: {scene: 'S54', word: 'matando'}, escapar: {scene: 'S54', word: 'escapar'},
  confessa: {scene: 'S55', word: 'confessa'}, tenta: {scene: 'S55', word: 'tenta'}, baleado: {scene: 'S55', word: 'baleado'},
  escrito: {scene: 'S55', word: 'escrito'}, cardiaco: {scene: 'S55', word: 'cardíaco'},
};
// Cenas em tela cheia: os textos que o próprio longo mostra nelas entram ao lado do boneco.
export const TEXT_SCENES = ['S01', 'S02', 'S03', 'S04', 'S05', 'S17', 'S43', 'S48', 'S58', 'S59',
  'S06', 'S07', 'S08', 'S10', 'S11', 'S12', 'S13', 'S14', 'S15', 'S24', 'S25', 'S26', 'S27', 'S28', 'S53', 'S54', 'S55'];
const MAP_ASSETS = ['mapa-japao', 'mapa-kanto', 'mapa-kanto-zoom'];

const read = (f) => JSON.parse(readFileSync(f, 'utf8'));
export function buildCues() {
  const ffprobe = path.join(EPISODE, 'cenas.words.json');
  let scenes;
  let durationSec;
  let voz;
  if (existsSync(ffprobe)) {
    const list = read(ffprobe);
    scenes = Object.fromEntries(list.map((s) => [s.id, {start: s.start, end: s.end}]));
    durationSec = list.at(-1).end;
    voz = 'caio-1.0 (ffprobe + Whisper)';
  } else {
    const cenas = read(path.join(here, 'cenas-caio-1.0.json'));
    const order = Object.entries(cenas.inicio).sort((a, b) => a[1] - b[1]);
    scenes = Object.fromEntries(order.map(([id, start], i) => [id, {start, end: i + 1 < order.length ? order[i + 1][1] : cenas.fim}]));
    durationSec = cenas.fim;
    voz = cenas.voz;
  }
  const doc = read(path.join(EPISODE, 'scenes.json'));
  const list = doc.scenes ?? doc;
  const text = Object.fromEntries(list.map((s) => [s.id, s.narration]));
  const wordsFile = path.join(EPISODE, 'palavras.words.json');
  const words = existsSync(wordsFile) ? read(wordsFile) : null;
  const cues = {};
  for (const [name, spec] of Object.entries(CUES)) {
    const range = {from: scenes[spec.scene].start, to: scenes[spec.scene].end, after: spec.after ? cues[spec.after] : -Infinity};
    cues[name] = words ? cueFromWords(words, spec, range) : cueFromText(text[spec.scene], spec, range);
  }
  const episodeScenes = Object.fromEntries(read(path.join(EPISODE, 'episode.json')).scenes.map((s) => [s.id, s]));
  const episodeShots = Object.fromEntries(Object.values(episodeScenes).map((s) => [s.id, s.shots]));
  const textos = [];
  for (const id of TEXT_SCENES) {
    const scene = list.find((s) => s.id === id);
    for (const shot of scene.shots ?? []) {
      const isMap = shot.kind === 'photo' && MAP_ASSETS.includes(shot.asset_id);
      if (!['keyword', 'chart', 'number'].includes(shot.kind) && !isMap) continue;
      const range = {from: scenes[id].start, to: scenes[id].end};
      const at = words ? anchorFromWords(words.filter((w) => !w.scene || w.scene === id), shot.anchor, range) : scenes[id].start;
      const old = episodeShots[id]?.find((s) => s.spec?.anchor === shot.anchor);
      const source = old?.source ?? null;
      // Quanto o plano dura no longo, na mesma proporção da cena com a voz nova.
      const ratio = (scenes[id].end - scenes[id].start) / (episodeScenes[id].duration_ms / 1000);
      const until = old ? +(at + (old.duration_ms / 1000) * ratio).toFixed(3) : scenes[id].end;
      const base = {scene: id, at, until, anchor: shot.anchor};
      if (shot.kind === 'keyword') textos.push({...base, kind: 'keyword', text: shot.text, highlight: shot.highlight});
      else if (shot.kind === 'chart') textos.push({...base, kind: 'chart', title: shot.title, unit: shot.unit, points: shot.points,
        highlight: shot.highlight, source});
      else if (shot.kind === 'number') textos.push({...base, kind: 'number', value: shot.value, label: shot.label, source});
      else textos.push({...base, kind: 'map', asset: shot.asset_id});
    }
  }
  // Na camada, cada texto fica até o próximo texto da mesma cena (ou até o fim da cena), para dar tempo de ler.
  for (const t of textos) {
    const next = textos.filter((o) => o.scene === t.scene && o.at > t.at).sort((a, b) => a.at - b.at)[0];
    t.until = +(next ? next.at : scenes[t.scene].end - 0.15).toFixed(3);
  }
  return {fps: 30, durationSec, voz, estimated: !words, scenes, cues, textos};
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const data = buildCues();
  writeFileSync(path.join(here, 'deixas.json'), JSON.stringify(data, null, 2) + '\n');
  console.log(`deixas.json: ${data.durationSec} s, voz ${data.voz}, ${data.estimated ? 'ESTIMADAS pelo texto' : 'pelo Whisper'}`, data.cues,
    data.textos.map((t) => `${t.scene} ${t.at} ${t.text ?? t.title}`));
}
