// rig (genérico): o ciclo de cavar de um boneco de corpo oval. As poses da pá estão nos px locais do boneco (centro do
// corpo em 0,0; ombros em ±144, 52): dig 0 = lâmina fora, à direita, jogando a terra; dig 1 = lâmina no fundo.
import {mixPt} from './matematica.ts';
import type {Pt} from './matematica.ts';

export const DIG_PERIOD = 24;
export const SHOVEL_UP = {top: [-60, 92] as Pt, blade: [232, -60] as Pt};
export const SHOVEL_DOWN = {top: [-112, -10] as Pt, blade: [92, 322] as Pt};

// Pá: desce (fase 0–0,45), sobe e joga a terra (0,45–0,75), volta (0,75–1).
export const digOf = (phase: number) => (phase < 0.45 ? phase / 0.45 : phase < 0.75 ? 1 - (phase - 0.45) / 0.3 : 0);
export const shovelAt = (dig: number) => ({top: mixPt(SHOVEL_UP.top, SHOVEL_DOWN.top, dig),
  blade: mixPt(SHOVEL_UP.blade, SHOVEL_DOWN.blade, dig)});
export const handsOn = (shovel: {top: Pt; blade: Pt}) => ({upper: mixPt(shovel.top, shovel.blade, 0.1),
  lower: mixPt(shovel.top, shovel.blade, 0.38)});

// Ciclo a partir de `start` (quadro): antes dele o boneco fica parado com a pá fincada em `idle`; o ciclo começa no ponto em
// que a lâmina, descendo, passa por `idle`, então não há salto. `strokes` limita o número de pazadas (Infinity = sem fim).
export function digCycle(frame: number, start: number, {idle = 0.55, period = DIG_PERIOD, strokes = Infinity} = {}) {
  const offset = idle * 0.45 * period;
  const digFrame = frame - start + offset;
  const done = digFrame >= offset + strokes * period;
  const digging = frame >= start && !done;
  const phase = digging ? (digFrame % period) / period : idle * 0.45;
  return {digging, digFrame, phase, dig: digging ? digOf(phase) : idle, cycle: frame >= start ? Math.floor(digFrame / period) : -1,
    dirtOnBlade: digging && phase > 0.42 && phase < 0.72};
}

// Torrões de cada pazada: saem quando a lâmina passa da borda (fase 0,7) e voam 13 quadros. Devolve o progresso de cada um.
export function throwsAt(digFrame: number, cycle: number, period = DIG_PERIOD, maxCycle = Infinity) {
  const out: {cycle: number; u: number}[] = [];
  for (let c = Math.max(0, cycle - 1); c <= Math.min(cycle, maxCycle); c++) {
    const u = (digFrame - (c * period + 0.7 * period)) / 13;
    if (u >= 0 && u <= 1) out.push({cycle: c, u});
  }
  return out;
}
