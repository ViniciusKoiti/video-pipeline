// rig (genérico, candidato ao motion-kit): rampas e misturas usadas pelos bonecos e pelos objetos de cena.
export type Pt = readonly [number, number];
export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const linear = (frame: number, from: number, to: number) => clamp01((frame - from) / (to - from));
export const ramp = (frame: number, from: number, to: number) => {
  const p = linear(frame, from, to);
  return p * p * (3 - 2 * p);
};
export const mix = (a: number, b: number, p: number) => a + (b - a) * p;
export const mixPt = (a: Pt, b: Pt, p: number): [number, number] => [mix(a[0], b[0], p), mix(a[1], b[1], p)];
// Ponto da tela ↔ px locais de algo desenhado com translate(x y) rotate(rot) scale(s).
export const toLocal = (p: Pt, x: number, y: number, s: number, rot: number): [number, number] => {
  const a = (-rot * Math.PI) / 180;
  const dx = (p[0] - x) / s;
  const dy = (p[1] - y) / s;
  return [dx * Math.cos(a) - dy * Math.sin(a), dx * Math.sin(a) + dy * Math.cos(a)];
};
export const toScreen = (p: Pt, x: number, y: number, s: number, rot: number): [number, number] => {
  const a = (rot * Math.PI) / 180;
  return [x + s * (p[0] * Math.cos(a) - p[1] * Math.sin(a)), y + s * (p[0] * Math.sin(a) + p[1] * Math.cos(a))];
};
export const place = (x: number, y: number, s: number, rot = 0) => `translate(${x} ${y}) rotate(${rot}) scale(${s})`;
