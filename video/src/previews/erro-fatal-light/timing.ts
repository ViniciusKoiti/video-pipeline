// Tempos e direção dos bonecos no longo `erro-fatal-light` (16:9). Funções puras do frame; deixas e cenas vêm de
// deixas.json (gerado por deixas.mjs). Os bonecos e a encenação da abertura vêm do Short (../erro-fatal-light-short/).
import DEIXAS from './deixas.json' with {type: 'json'};
import {clamp01, linear, mix, ramp} from '../erro-fatal-light-short/rig/matematica.ts';
import {digCycle} from '../erro-fatal-light-short/rig/cavar.ts';
import type {HoleGeom} from '../erro-fatal-light-short/rig/Buraco';
import type {Timeline} from '../erro-fatal-light-short/timing';

export {DEIXAS};
export const FPS: number = DEIXAS.fps;
export const FRAMES = Math.round(DEIXAS.durationSec * FPS);
export const WIDTH = 1920;
export const HEIGHT = 1080;
export const sec = (s: number) => Math.round(s * FPS);
type SceneKey = keyof typeof DEIXAS.scenes;
export const start = (id: SceneKey) => sec(DEIXAS.scenes[id].start);
export const end = (id: SceneKey) => sec(DEIXAS.scenes[id].end);
export const cue = (name: keyof typeof DEIXAS.cues) => sec(DEIXAS.cues[name]);

// A abertura usa as cenas do Short com as deixas do longo.
export const OPENING_TL: Timeline = {
  cue: {balloon: DEIXAS.cues.balloon, raiva: DEIXAS.cues.raiva, escreve: DEIXAS.cues.escreve, rabiscoFim: DEIXAS.cues.rabiscoFim,
    regiao: DEIXAS.cues.regiao, pior: DEIXAS.cues.pior, cava: DEIXAS.cues.cava, fundo: DEIXAS.cues.fundo,
    pistas: DEIXAS.durationSec, embaixo: DEIXAS.durationSec},
  start: (id) => ({tv: start('S01'), light: start('S02'), mapa: start('S03'), close: start('S04'), buraco: start('S05'),
    lupa: FRAMES})[id],
};

// Momentos: janela em quadros, se cobre a tela (traz fundo) e entrada/saída.
// Os trechos que narram o anime viram animação em tela cheia (dono, 2026-11-19): animeA (S06–S15, com o motivo do canto
// por cima em S11–S15), animeB (S24–S28) e animeC (S53–S55). O canto transparente fica só em S16.
export type MomentId = 'abertura' | 'animeA' | 'canto' | 'retomada' | 'animeB' | 'larga' | 'giz' | 'animeC' | 'pergunta' | 'lupa';
export const MOMENTS: readonly {id: MomentId; from: number; to: number; full: boolean; anime?: boolean}[] = [
  {id: 'abertura', from: start('S01'), to: start('S06'), full: true},
  {id: 'animeA', from: start('S06'), to: start('S16'), full: true, anime: true},
  {id: 'canto', from: start('S16'), to: start('S17'), full: false},
  {id: 'retomada', from: start('S17'), to: cue('funcionou'), full: true},
  {id: 'animeB', from: start('S24'), to: start('S29'), full: true, anime: true},
  {id: 'larga', from: cue('tres') - 8, to: start('S44'), full: true},
  {id: 'giz', from: cue('combinar') - 8, to: start('S49'), full: true},
  {id: 'animeC', from: start('S53'), to: start('S58'), full: true, anime: true},
  {id: 'pergunta', from: start('S58'), to: cue('na58'), full: true},
  {id: 'lupa', from: cue('comentarios') - 8, to: cue('quiser') - 9, full: true},
];
// Entre dois momentos de tela cheia colados não há fade: o fundo escuro continua.
export function momentAt(frame: number) {
  if (!Number.isInteger(frame) || frame < 0 || frame >= FRAMES) throw new RangeError(`frame fora do longo: ${frame}`);
  const i = MOMENTS.findIndex((x) => frame >= x.from && frame < x.to);
  if (i < 0) return null;
  const m = MOMENTS[i];
  const glued = (o: (typeof MOMENTS)[number] | undefined, at: number) => !!o && o.full && m.full && (o.to === at || o.from === at);
  const enter = m.from === 0 || glued(MOMENTS[i - 1], m.from) ? 1 : ramp(frame, m.from, m.from + 8);
  const exit = glued(MOMENTS[i + 1], m.to) ? 1 : 1 - linear(frame, m.to - 6, m.to - 1);
  return {...m, enter, exit, opacity: Math.min(enter, exit)};
}

// Textos que o próprio longo mostra nas cenas em tela cheia (palavras-chave e gráfico de scenes.json), presos à âncora.
// Só entram se aparecem com folga dentro da janela do momento; aí o boneco vai para a esquerda e o texto fica à direita.
export type Texto = (typeof DEIXAS.textos)[number];
export const TEXT_BOX = {x0: 1090, x1: 1850, cy: 520} as const;
export const SIDE_FIT = {k: 0.8, cx: 600, cy: 575} as const;
export const sideTransform = `translate(${SIDE_FIT.cx - 960 * SIDE_FIT.k} ${SIDE_FIT.cy - 540 * SIDE_FIT.k}) scale(${SIDE_FIT.k})`;
// Palavra-chave, gráfico ou número (os mapas ficam com as cenas de mapa).
export function textIn(scene: string, from: number, to: number): Texto | null {
  return DEIXAS.textos.find((t) => t.scene === scene && t.kind !== 'map' && sec(t.at) < to - 15 && sec(t.at) < FRAMES) ?? null;
}
// Nos trechos do anime, cada texto fica o tempo do seu plano no longo (`until`, proporcional à voz nova).
export function textAt(scene: string, frame: number): {t: Texto; p: number} | null {
  const t = DEIXAS.textos.find((x) => x.scene === scene && x.kind !== 'map' && frame >= sec(x.at) - 2 && frame < sec(x.until));
  return t ? {t, p: Math.min(ramp(frame, sec(t.at), sec(t.at) + 9), 1 - linear(frame, sec(t.until) - 6, sec(t.until)))} : null;
}
export const hasText = (scene: string) => DEIXAS.textos.some((t) => t.scene === scene && t.kind !== 'map');
export const mapAt = (scene: string) => DEIXAS.textos.filter((t) => t.scene === scene && t.kind === 'map');
export const textProgress = (t: Texto, frame: number, windowFrom: number) => {
  const at = Math.max(sec(t.at), windowFrom + 6);
  return ramp(frame, at, at + 9);
};

// Cena 3 da abertura no quadro deitado: o mapa de Kanto aprovado (mesma geometria, cores claras, mais perto) e o L à direita.
export const KANTO16 = {x: 1075, y: 641} as const;
export const MAP16 = {from: 1.25, to: 1.42, land: '#aeb6c4', border: '#d6dbe3', kanto: '#e0a33a', kantoBorder: '#f6cf7e'} as const;
export const L16 = {x: 1400, y: 700, s: 1.0, rot: -13} as const;

// O buraco do longo (tela cheia, 16:9). O mesmo palco, encolhido, vira o motivo do canto.
export const STAGE: HoleGeom = {cx: 960, cy: 760, rx: 430, ry: 120, ground: {rx: 640, ry: 180, dy: 20},
  pile: {x: 1395, y: 800, k: 1.6}, wall: 0.15, width: WIDTH};
export const DIGGER = {x: 960, s: 1.6} as const;
// sink 0 = borda na cintura; 1 = topo do cabelo abaixo da borda.
export const diggerY = (sink: number, x = DIGGER.x, s = DIGGER.s, g = STAGE) => {
  const lip = g.cy + g.ry * Math.sqrt(Math.max(0, 1 - ((x - g.cx) / g.rx) ** 2));
  return mix(lip - 100 * s, g.cy + g.ry + 270 * s, sink);
};
// Canto superior direito (livre de legendas, números, palavras-chave e rodapé na prévia de S11–S16).
export const CORNER = {x: 1462, y: 34, s: 0.33, box: {x0: 1455, y0: 30, x1: 1890, y1: 285}} as const;

// ---------- Abertura S05 e fecho S58: parado até "cava", depois cava e afunda um pouco ----------
export function questionHole(frame: number, cavaCue: number, fundoCue: number) {
  const c = digCycle(frame, cavaCue);
  const p = linear(frame, cavaCue, fundoCue + 10);
  return {...c, sink: 0.12 * p * p, wall: 0.15};
}

// ---------- Canto (S11–S16): uma pazada por jogada, e o buraco aprofunda ----------
export const PLAYS = ['computador', 'quarenta', 'sequestrar', 'doze'] as const;
export const SINK_STEPS = [0.08, 0.16, 0.24, 0.32] as const;
export const SINK_S16 = 0.5;
export function cornerAt(frame: number) {
  let sink = 0;
  let stroke = {digging: false, digFrame: -1, phase: 0.2475, dig: 0.55, cycle: -1, dirtOnBlade: false};
  PLAYS.forEach((name, i) => {
    const at = cue(name);
    const c = digCycle(frame, at, {strokes: 1});
    if (frame >= at) stroke = c;
    // Afunda um degrau logo depois da terra sair (fase 0,7 da pazada).
    sink += (SINK_STEPS[i] - (i ? SINK_STEPS[i - 1] : 0)) * ramp(frame, at + 9, at + 21);
  });
  sink += (SINK_S16 - SINK_STEPS[3]) * ramp(frame, start('S16'), start('S16') + 30);
  return {...stroke, sink, wall: 0.15 + 0.7 * sink, pop: ramp(frame, start('S11'), start('S11') + 10)};
}

// ---------- Retomada (S17): cava; em "nome" para com a pá no ar e olha para cima ----------
export function retomadaAt(frame: number) {
  const c = digCycle(frame, start('S17') + 4);
  const stop = cue('nome');
  const hold = ramp(frame, stop, stop + 7);
  const frozen = digCycle(stop, start('S17') + 4).dig;
  const dig = frame < stop ? c.dig : mix(frozen, 0, hold);
  // Começa tão fundo quanto o canto termina em S16 e sobe um pouco enquanto cava, até mostrar os olhos em "nome".
  const sink = mix(SINK_S16, SINK_S17_NOME, ramp(frame, start('S17'), stop));
  return {...c, dig, digging: frame < stop, dirtOnBlade: frame < stop && c.dirtOnBlade, look: hold, sink, wall: 0.15 + 0.7 * sink};
}
export const SINK_S17_NOME = 0.28;

// ---------- Virada S43: larga a pá, que cai no fundo ----------
export function largaAt(frame: number) {
  const drop = cue('tres') + 6;
  return {release: ramp(frame, drop, drop + 4), fall: clamp01((frame - drop) / 22), relief: ramp(frame, drop + 10, drop + 24),
    puff: linear(frame, drop + 20, drop + 34), sink: 0.1, wall: 0.4, held: 0};
}

// ---------- Virada S48: risco de giz "até aqui" em "combinar"; escada em "tornar a saída mais" ----------
export const S48 = {digger: {x: 760, s: 1.4}, chalk: {x0: 1172, x1: 1368, y: 766}, ladder: {x: 1080, bottom: 930, length: 1150,
  width: 78, gap: 92, tilt: 4}} as const;
export function gizAt(frame: number) {
  const c = cue('combinar');
  const t = cue('tornar');
  return {chalk: linear(frame, c, c + 14), label: ramp(frame, c + 12, c + 20), ladder: ramp(frame, t, t + 22),
    grab: ramp(frame, t + 18, t + 28), lookChalk: ramp(frame, c, c + 8), lookUp: ramp(frame, t, t + 8), sink: 0.25, wall: 0.9};
}

// ---------- Fecho S59: o L na beira do buraco, com a lupa, olhando para baixo ----------
export const L59 = {x: 1230, y: 340, s: 1.0, rot: -22, digger: {x: 700, s: 1.5}, lens: {hand: [-175, 120] as const,
  center: [-230, 70] as const, r: 46}} as const;
export function lupaAt(frame: number) {
  const c = cue('comentarios');
  return {enter: ramp(frame, c - 8, c + 6), raise: ramp(frame, c, c + 12), sink: 0.15, wall: 0.6};
}

// Quadros de revisão: 2 a 5 por momento, presos às deixas. `fundo: 'previa'` = compor sobre a prévia do longo na mesma cena.
export const STILLS: readonly {name: string; frame: number; scene: SceneKey; fundo?: 'previa'}[] = [
  {name: '01-abertura-tv-balao', frame: cue('balloon') + 30, scene: 'S01'},
  {name: '02-abertura-light-raiva-rabisco', frame: Math.round((cue('escreve') + cue('rabiscoFim')) / 2), scene: 'S02'},
  {name: '03-abertura-l-aponta-kanto', frame: cue('regiao') + 30, scene: 'S03'},
  {name: '04-abertura-choque-pior', frame: cue('pior') + 17, scene: 'S04'},
  {name: '05-abertura-s05-comeca-a-cavar', frame: cue('cava') + 14, scene: 'S05'},
  {name: '06-canto-s11-computador', frame: cue('computador') + 17, scene: 'S11', fundo: 'previa'},
  {name: '07-canto-s14-onibus', frame: cue('sequestrar') + 30, scene: 'S14', fundo: 'previa'},
  {name: '08-canto-s16-ja-fundo', frame: start('S16') + 90, scene: 'S16', fundo: 'previa'},
  {name: '09-retomada-cavando', frame: start('S17') + 14, scene: 'S17'},
  {name: '10-retomada-pa-no-ar-olha-para-cima', frame: cue('nome') + 15, scene: 'S17'},
  {name: '11-virada-s43-pa-caindo', frame: cue('tres') + 11, scene: 'S43'},
  {name: '12-virada-s43-pa-no-fundo', frame: start('S44') - 12, scene: 'S43'},
  {name: '13-virada-s48-giz-ate-aqui', frame: cue('combinar') + 30, scene: 'S48'},
  {name: '14-virada-s48-escada', frame: cue('tornar') + 36, scene: 'S48'},
  {name: '15-fecho-s58-pergunta', frame: cue('cava58') + 12, scene: 'S58'},
  {name: '16-fecho-s59-l-na-beira', frame: cue('quiser') - 22, scene: 'S59'},
];

// Quadros dos trechos do anime (folha-anime.jpg): cena e palavra de deixa no rótulo.
export const STILLS_ANIME: readonly {name: string; frame: number; scene: SceneKey; label: string}[] = [
  {name: 'a01-s06-nome', frame: cue('nome6') + 10, scene: 'S06', label: 'S06 · nome'},
  {name: 'a02-s07-condenado', frame: cue('condenado') + 12, scene: 'S07', label: 'S07 · condenado'},
  {name: 'a03-s07-mensagem', frame: cue('mensagem') + 15, scene: 'S07', label: 'S07 · mensagem'},
  {name: 'a04-s08-inacreditavel', frame: sec(DEIXAS.textos.find((t) => t.scene === 'S08' && t.kind === 'keyword')!.at) + 18, scene: 'S08',
    label: 'S08 · inacreditável'},
  {name: 'a05-s08-kanto', frame: cue('kanto8') + 24, scene: 'S08', label: 'S08 · Kanto'},
  {name: 'a06-s10-jura', frame: cue('jura') + 12, scene: 'S10', label: 'S10 · jura'},
  {name: 'a07-s10-depois', frame: cue('depois10') + 10, scene: 'S10', label: 'S10 · depois'},
  {name: 'a08-s11-computador', frame: cue('computador') + 15, scene: 'S11', label: 'S11 · computador'},
  {name: 'a09-s12-quarenta', frame: cue('quarenta') + 45, scene: 'S12', label: 'S12 · quarenta (40)'},
  {name: 'a10-s13-policia', frame: cue('policia13') + 15, scene: 'S13', label: 'S13 · polícia'},
  {name: 'a11-s14-sequestrar', frame: cue('sequestrar') + 18, scene: 'S14', label: 'S14 · sequestrar'},
  {name: 'a12-s14-agente', frame: cue('agente14') + 15, scene: 'S14', label: 'S14 · agente'},
  {name: 'a13-s15-mata', frame: cue('mata15') + 15, scene: 'S15', label: 'S15 · mata todos'},
  {name: 'a14-s24-policia', frame: cue('policia24') + 30, scene: 'S24', label: 'S24 · polícia'},
  {name: 'a15-s25-seguia', frame: cue('seguia25') + 15, scene: 'S25', label: 'S25 · seguia'},
  {name: 'a16-s26-distintivo', frame: cue('distintivo') + 18, scene: 'S26', label: 'S26 · distintivo'},
  {name: 'a17-s27-escreve', frame: cue('escreve27') + 10, scene: 'S27', label: 'S27 · escreve'},
  {name: 'a18-s28-parado', frame: cue('parado') + 8, scene: 'S28', label: 'S28 · parado'},
  {name: 'a19-s53-kanto', frame: cue('kanto53') + 10, scene: 'S53', label: 'S53 · Kanto'},
  {name: 'a20-s54-escapar', frame: cue('escapar') + 12, scene: 'S54', label: 'S54 · escapar'},
  {name: 'a21-s55-baleado', frame: cue('baleado') + 8, scene: 'S55', label: 'S55 · baleado (fora de quadro)'},
  {name: 'a22-s55-cardiaco', frame: cue('cardiaco') + 15, scene: 'S55', label: 'S55 · cardíaco'},
];

