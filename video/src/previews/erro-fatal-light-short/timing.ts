// Tempos e direção da camada de bonecos do Short do Light. Funções puras do frame: o check.mjs confere tudo daqui sem
// renderizar. Cenas e deixas vêm de deixas.json, gerado por deixas.mjs a partir da pasta do episódio (voz trocada =
// rodar deixas.mjs de novo, sem mexer neste arquivo).
import DEIXAS from './deixas.json' with {type: 'json'};
import {clamp01, linear, mix, mixPt, ramp, toLocal} from './rig/matematica.ts';
import type {Pt} from './rig/matematica.ts';
import {DIG_PERIOD, digCycle, handsOn, shovelAt} from './rig/cavar.ts';

export {clamp01, linear, mix, mixPt, ramp, toLocal, toScreen} from './rig/matematica.ts';
export type {Pt} from './rig/matematica.ts';
export {shovelAt} from './rig/cavar.ts';

export {DEIXAS};
export const FPS: number = DEIXAS.fps;
export const FRAMES = Math.round(DEIXAS.durationSec * FPS);
export const WIDTH = 1080;
export const HEIGHT = 1920;
export const sec = (s: number) => Math.round(s * FPS);

export const C = {
  bg: '#10131a', ink: '#0c0d10', rim: '#e4ded1', amber: '#e0a33a', white: '#f6f3ec',
  skinLight: '#efc6a0', suit: '#414b60', shirt: '#f3f1ea', tie: '#cc3229', hairLight: '#8c5631', hairLightHi: '#ad7140',
  browLight: '#4a2a16', irisLight: '#7a3a22',
  skinL: '#f4e6d9', shirtL: '#eef0f4', jeans: '#3f67ad', hairL: '#16171c', hairLHi: '#353f57', bags: '#4e3d62',
  skinP: '#e7bc97', suitP: '#8f95a1', tieP: '#2d4a80', hairP: '#3b2c23',
  tvBody: '#6a5546', tvDark: '#463830', screen: '#20385a', screenLow: '#162842', live: '#c8301f',
  dirt: '#7a5232', dirtDark: '#53361f', hole: '#1d140d', metal: '#aeb5bf', wood: '#a06d3c', page: '#fbfaf5',
} as const;

// Falas que mandam na ação (segundos do Short): balão, raiva, rabisco, dedo em Kanto, choque, pá, sorriso e seta.
type CueName = 'balloon' | 'raiva' | 'escreve' | 'rabiscoFim' | 'regiao' | 'pior' | 'cava' | 'fundo' | 'pistas' | 'embaixo';
export const CUE: Readonly<Record<CueName, number>> = DEIXAS.cues;

export type SceneId = 'tv' | 'light' | 'mapa' | 'close' | 'buraco' | 'lupa';
export const SCENES: readonly {id: SceneId; start: number; end: number}[] = DEIXAS.scenes.map((s, i, all) => ({
  id: s.id as SceneId, start: sec(s.start), end: i === all.length - 1 ? FRAMES : sec(s.end),
}));
function sceneStart(id: SceneId) {
  return SCENES.find((s) => s.id === id)!.start;
}

// Quadros de revisão: cada um preso à deixa que ele mostra, para acompanhar a troca de voz.
export const STILLS: readonly {name: string; frame: number}[] = [
  {name: '01-tv-ao-vivo', frame: sec(CUE.balloon + 1.0)},
  {name: '02-light-confiante', frame: Math.round((sceneStart('light') + sec(CUE.raiva)) / 2) + 15},
  {name: '03-light-raiva-riscando', frame: sec((CUE.escreve + CUE.rabiscoFim) / 2)},
  {name: '04-l-aponta-kanto', frame: sec(CUE.regiao + 1.2)},
  {name: '05-close-raiva', frame: Math.round((sceneStart('close') + sec(CUE.pior)) / 2)},
  {name: '06-close-choque', frame: sec(CUE.pior) + 17},
  {name: '07-buraco', frame: sec(CUE.cava) + 14},
  {name: '08-l-lupa-seta', frame: sec(CUE.embaixo) + 18},
];

// Faixas que o kit ocupa (px do quadro, medidas na v3) e a área segura do Shorts (kit: topo/base 288, direita 140, esq. 60).
export const SAFE = {left: 60, right: 940, top: 288, bottom: 1632} as const;
export const RESERVED = [
  {name: 'título de duas linhas', y0: 0, y1: 590, scenes: ['tv', 'buraco', 'lupa']},
  {name: 'título de uma linha', y0: 0, y1: 520, scenes: ['mapa']},
  {name: 'lista SUSPEITOS', y0: 1250, y1: 1520, scenes: ['tv', 'light', 'mapa']},
] as const;
export const PROPOSED = [
  {name: 'barra RAIVA', y0: 300, y1: 460, scenes: ['light']},
  {name: 'lista de erros', y0: 1300, y1: 1520, scenes: ['close', 'buraco']},
] as const;


// Linha do tempo das cenas: as deixas (segundos) e o quadro em que cada cena começa. O Short usa a sua; o longo passa a
// dele para reaproveitar a mesma encenação.
export type Timeline = {cue: Readonly<Record<CueName, number>>; start: (id: SceneId) => number};
export const TL: Timeline = {cue: CUE, start: sceneStart};

export function sceneAt(frame: number) {
  if (!Number.isInteger(frame) || frame < 0 || frame >= FRAMES) throw new RangeError(`frame fora do piloto: ${frame}`);
  const scene = SCENES.find((s) => frame >= s.start && frame < s.end)!;
  const local = frame - scene.start;
  const enter = scene.start === 0 ? 1 : ramp(local, 0, 8);
  const exit = scene.end === FRAMES ? 1 : 1 - linear(frame, scene.end - 5, scene.end - 1);
  return {id: scene.id as SceneId, start: scene.start, end: scene.end, local, enter, exit};
}

// ---------- Cena 1: TV com o apresentador ----------
export const TV = {x: 190, y: 640, width: 700, height: 500, screen: {x: 226, y: 676, width: 506, height: 428}} as const;
// A TV inteira (com balão) encolhe a 0,86 com a base parada em y 1206 e o centro em x 561: fica abaixo do título do kit.
export const TV_FIT = {scale: 0.86, cx: 561, bottom: 1206} as const;
export function tvAt(frame: number, tl: Timeline = TL) {
  const local = frame - tl.start('tv');
  const fullStatic = 1 - linear(local, 10, 20);
  const talking = local >= 18;
  // Boca: ciclo determinístico de ~5 sílabas por segundo, com variação para não parecer metrônomo.
  const syllable = Math.sin(frame * 1.05) * 0.6 + Math.sin(frame * 0.37 + 1.3) * 0.4;
  const mouthOpen = talking ? clamp01(0.35 + syllable * 0.65) : 0;
  return {fullStatic, mouthOpen, wave: talking ? (local % 18) / 18 : 0,
    balloon: ramp(frame, sec(tl.cue.balloon), sec(tl.cue.balloon) + 7), liveDot: Math.floor(local / 15) % 2 === 0};
}

// ---------- Cena 2: Light com o caderno ----------
export const LIGHT = {x: 540, y: 800, s: 1.1} as const;
export const LIGHT_ARM = {upper: 104, lower: 100} as const;
export const LIGHT_SHOULDER = {right: [-144, 52] as Pt, left: [144, 52] as Pt};
// O caderno, em px locais do boneco: centro, giro e a página branca (meia-largura e meia-altura).
export const NOTEBOOK = {cx: -36, cy: 202, rot: -6, halfW: 50, halfH: 58, cover: 9} as const;
export const PEN = {writing: [12, 32] as Pt, raised: [-8, -36] as Pt};
const SCRIBBLE: Pt[] = (() => {
  const points: Pt[] = [];
  const rows = [-38, -16, 6, 28];
  rows.forEach((y, r) => {
    const dir = r % 2 === 0 ? 1 : -1;
    for (let i = 0; i <= 10; i++) {
      const x = dir * (-34 + i * 6.8);
      points.push([x, y + (i % 2 === 0 ? -6 : 6)]);
    }
  });
  return points;
})();
const scribbleLengths = SCRIBBLE.slice(1).map((p, i) => Math.hypot(p[0] - SCRIBBLE[i][0], p[1] - SCRIBBLE[i][1]));
const scribbleTotal = scribbleLengths.reduce((a, b) => a + b, 0);
export const pageToLocal = ([x, y]: Pt): [number, number] => {
  const a = (NOTEBOOK.rot * Math.PI) / 180;
  return [NOTEBOOK.cx + x * Math.cos(a) - y * Math.sin(a), NOTEBOOK.cy + x * Math.sin(a) + y * Math.cos(a)];
};
export function scribblePoint(progress: number): [number, number] {
  let d = clamp01(progress) * scribbleTotal;
  for (let i = 0; i < scribbleLengths.length; i++) {
    if (d <= scribbleLengths[i] || i === scribbleLengths.length - 1) {
      return mixPt(SCRIBBLE[i], SCRIBBLE[i + 1], Math.min(1, d / scribbleLengths[i]));
    }
    d -= scribbleLengths[i];
  }
  throw new Error('rabisco vazio');
}
export const scribbleTrail = (progress: number): [number, number][] => {
  const out: [number, number][] = [];
  let d = clamp01(progress) * scribbleTotal;
  out.push(pageToLocal(SCRIBBLE[0]));
  for (let i = 0; i < scribbleLengths.length && d > 0; i++) {
    const p = Math.min(1, d / scribbleLengths[i]);
    out.push(pageToLocal(mixPt(SCRIBBLE[i], SCRIBBLE[i + 1], p)));
    d -= scribbleLengths[i];
  }
  return out;
};
export const writeWindow = (tl: Timeline) =>
  ({reachFrom: sec(tl.cue.escreve), reachTo: sec(tl.cue.escreve) + 5, end: sec(tl.cue.rabiscoFim)}) as const;
export const WRITE = writeWindow(TL);
export function lightAt(frame: number, tl: Timeline = TL) {
  const WRITE = writeWindow(tl);
  const anger = ramp(frame, sec(tl.cue.raiva), sec(tl.cue.raiva) + 5);
  const reach = ramp(frame, WRITE.reachFrom, WRITE.reachTo);
  const write = linear(frame, WRITE.reachTo, WRITE.end);
  const lift = ramp(frame, WRITE.end, WRITE.end + 8);
  const pen = mixPt(mixPt(PEN.raised, PEN.writing, reach), PEN.raised, lift);
  const tip = pageToLocal(scribblePoint(write));
  const onPage: Pt = [tip[0] - pen[0], tip[1] - pen[1]];
  const rest: Pt = [-104, 62];
  const after: Pt = [-112, 74];
  const hand = mixPt(mixPt(rest, onPage, reach), after, lift);
  const writing = frame >= WRITE.reachTo && frame <= WRITE.end;
  const speed = writing ? 1 : 0;
  const breathe = Math.sin(frame / 14) * 3;
  return {anger, reach, write, lift, pen, hand, writing, speed, breathe,
    tip: [hand[0] + pen[0], hand[1] + pen[1]] as [number, number],
    holdHand: [24, 196] as Pt,
    // Pulo de raiva: o corpo encolhe e cresce em 6 frames na palavra "raiva".
    squash: Math.sin(Math.PI * linear(frame, sec(tl.cue.raiva), sec(tl.cue.raiva) + 6)) * 0.04};
}

// ---------- Cena 3: L aponta Kanto no mapa ----------
// Kanto no mapa vertical (centroide dos pixels âmbar de mapa-kanto-v.png) e o push_in do kit (1 → 1,25, origem no foco).
export const KANTO = {x: 673, y: 1076, focus: [0.621, 0.566] as Pt} as const;
export const mapScale = (frame: number) => 1 + 0.25 * linear(frame, sceneStart('mapa'), SCENES[2].end - 1);
// O L fica à esquerda, sobre o Mar do Japão: é o único lugar da faixa livre (y 700–1450, x ≤ 930) onde ele cresce sem
// cobrir Kanto. Inclinado para a direita, aponta com o braço quase esticado para dentro de Kanto.
export const L_MAP = {x: 300, y: 964, s: 1.0, rot: 13} as const;
export const L_ARM = {upper: 118, lower: 112} as const;
export const L_SHOULDER = {right: [-130, 46] as Pt, left: [130, 46] as Pt};
export const L_MAP_REST: Pt = [112, 150];
export const L_MAP_THUMB: Pt = [-22, 24];
export function lMapAt(frame: number, tl: Timeline = TL) {
  const start = tl.start('mapa');
  const enter = ramp(frame, start + 4, start + 18);
  const point = ramp(frame, sec(tl.cue.regiao), sec(tl.cue.regiao) + 9);
  const x = L_MAP.x - (1 - enter) * 440;
  // Mão na borda oeste de Kanto; o dedo (30 px) entra na mancha âmbar. O foco do zoom fica a 11 px do centroide.
  const target: Pt = [KANTO.x - 60, KANTO.y + 2];
  const local = toLocal(target, x, L_MAP.y, L_MAP.s, L_MAP.rot);
  const hand = mixPt(L_MAP_REST, local, point);
  return {enter, point, x, y: L_MAP.y, target, hand, thumb: L_MAP_THUMB,
    ring: point > 0 ? ((frame - sec(tl.cue.regiao)) % 30) / 30 : 0, look: mixPt([0.55, 0.1], [0.95, 0.15], point)};
}

// ---------- Cena 4: close do Light ----------
export const CLOSE = {x: 540, y: 930, s: 1.94, fadeFrom: 1150, fadeTo: 1268} as const;
export function closeAt(frame: number, tl: Timeline = TL) {
  const shock = ramp(frame, sec(tl.cue.pior), sec(tl.cue.pior) + 4);
  const k = linear(frame, sec(tl.cue.pior), sec(tl.cue.pior) + 9);
  const shake = k > 0 && k < 1 ? Math.sin(frame * 2.7) * 12 * (1 - k) : 0;
  return {shock, shake, push: 1 + 0.06 * linear(frame, tl.start('close'), sec(tl.cue.pior))};
}

// ---------- Cena 5: o buraco ----------
export const HOLE = {cx: 540, cy: 1090, rx: 276, ry: 84} as const;
export const HOLE_LIGHT = {x: 540, s: 1.34, yFrom: 1040, yTo: 1580} as const;
// A geometria do buraco do Short, no formato genérico do rig (rig/Buraco.tsx).
export const HOLE_GEOM = {...HOLE, ground: {rx: 392, ry: 124, dy: 14}, pile: {x: 824, y: 1080, k: 1}, wall: 0, width: WIDTH};
// Topo do cabelo do Light (px locais) e meia-largura do cabelo, para saber quando ele some no buraco.
export const LIGHT_HAIR_TOP = -270;
export const LIGHT_HAIR_HALF = 192;
export const DIG = {period: DIG_PERIOD, idle: 0.55} as const;
export function holeAt(frame: number, tl: Timeline = TL) {
  // Até "cava": parado no buraco, com a borda na cintura e a pá fincada (dig 0,55). Em "cava" começa a cavar, do mesmo
  // ponto do ciclo (sem salto, rig/cavar.ts), e afunda acelerando até sumir em "fundo".
  const cava = sec(tl.cue.cava);
  const c = digCycle(frame, cava, {idle: DIG.idle, period: DIG.period});
  const p = linear(frame, cava, sec(tl.cue.fundo));
  const sink = p * p;
  const shovel = shovelAt(c.dig);
  const hands = handsOn(shovel);
  return {sink, dig: c.dig, phase: c.phase, digging: c.digging, digFrame: c.digFrame, cycle: c.cycle, dirtOnBlade: c.dirtOnBlade,
    y: mix(HOLE_LIGHT.yFrom, HOLE_LIGHT.yTo, sink) + (c.digging ? 0 : Math.sin(frame / 14) * 2), shovel,
    upperHand: hands.upper, lowerHand: hands.lower};
}

// ---------- Cena 6: L com a lupa e a seta ----------
export const L_LUPA = {x: 410, y: 892, s: 1.08, rot: -7} as const;
export const ARROW = {x: 720, y: 1270, height: 170} as const;
export function lupaAt(frame: number, tl: Timeline = TL) {
  const start = tl.start('lupa');
  const smirk = ramp(frame, sec(tl.cue.pistas), sec(tl.cue.pistas) + 8);
  const raise = ramp(frame, start + 2, start + 14);
  const arrow = ramp(frame, sec(tl.cue.embaixo), sec(tl.cue.embaixo) + 6);
  const bob = arrow > 0 ? (1 - Math.cos(((frame - sec(tl.cue.embaixo)) / 15) * Math.PI)) * 0.5 : 0;
  return {smirk, raise, arrow, bob, lensHand: mixPt([-150, 210], [-76, 130], raise),
    lensCenter: mixPt([-150, 120], [-52, -46], raise), pocketHand: [94, 150] as Pt,
    look: mixPt([0.1, 0], [0.75, 0.6], ramp(frame, sec(tl.cue.embaixo), sec(tl.cue.embaixo) + 5))};
}

// Caixas que cada boneco ocupa na pose assentada (px do quadro, com o contorno claro), conferidas contra as faixas do
// kit pelo check.mjs e contra o alfa real dos quadros pelo render.mjs. A entrada do L (cena 3) desliza da esquerda.
export const BOXES: Record<SceneId, {x0: number; y0: number; x1: number; y1: number}> = {
  tv: {x0: 225, y0: 618, x1: 895, y1: 1212},
  light: {x0: 300, y0: 485, x1: 780, y1: 1200},
  mapa: {x0: 100, y0: 672, x1: 730, y1: 1248},
  close: {x0: 125, y0: 350, x1: 952, y1: 1270},
  buraco: {x0: 135, y0: 640, x1: 952, y1: 1240},
  lupa: {x0: 160, y0: 592, x1: 800, y1: 1480},
};
