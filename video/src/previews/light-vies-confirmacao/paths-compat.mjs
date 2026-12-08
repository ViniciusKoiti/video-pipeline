import {getLength, getPointAtLength as original} from '../../../node_modules/@remotion/paths/dist/esm/index.mjs';
export * from '../../../node_modules/@remotion/paths/dist/esm/index.mjs';

// shortcut: arredondamento no InkStroke 0.9.0; remover quando o piloto adotar o samplePath corrigido do kit.
export function getPointAtLength(d, distance) {
  if (!Number.isFinite(distance)) throw new RangeError('distância não finita');
  const valid = (p) => p && Number.isFinite(p.x) && Number.isFinite(p.y);
  const point = original(d, distance);
  if (valid(point)) return point;
  const length = getLength(d);
  const at = Math.min(length, Math.max(0, distance));
  const step = Math.max(length, 1) * Number.EPSILON * 16;
  for (const nearby of [Math.max(0, at - step), Math.min(length, at + step)]) {
    const retry = original(d, nearby);
    if (valid(retry)) return retry;
  }
  throw new Error(`não foi possível amostrar o traço na distância ${distance}`);
}
