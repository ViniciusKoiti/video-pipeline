import assert from 'node:assert/strict';
import {solveLimb, limbPath, contrast} from '@viniciuskoitin/motion-kit/styles';
import {getLength, getPointAtLength} from './paths-compat.mjs';
import {ACTOR, BEATS, C, FPS, FRAMES, NOTEBOOK, WRITING, directionAt, penPoint, writingPoint} from './timing.ts';

assert.equal(FRAMES / FPS, 30);
assert.deepEqual(BEATS.map((frame) => frame === FRAMES ? 'fim' : directionAt(frame).beat), [0, 1, 2, 3, 'fim']);
for (const invalid of [-1, FRAMES, NaN, 1.5]) assert.throws(() => directionAt(invalid), RangeError);
assert.equal(directionAt(189).anger, 0);
assert.equal(directionAt(242).anger, 1);
assert.equal(directionAt(289).reach, 0);
assert.equal(directionAt(335).reach, 1);
assert.equal(directionAt(344).write, 0);
assert.equal(directionAt(415).write, 1);
assert.equal(directionAt(437).signalLost, 0);
assert.equal(directionAt(450).signalLost, 1);
assert.equal(directionAt(549).search, 0);
assert.equal(directionAt(650).search, 1);
assert.deepEqual(writingPoint(0), WRITING[0]);
assert.deepEqual(writingPoint(1), WRITING.at(-1));
assert.deepEqual(writingPoint(-1), WRITING[0]);
assert.deepEqual(writingPoint(2), WRITING.at(-1));
const drawing = WRITING.map((p, i) => {const q = penPoint(p); return `${i ? 'L' : 'M'} ${q.x} ${q.y}`;}).join(' ');
const drawingLength = getLength(drawing);

for (let frame = 0; frame < FRAMES; frame++) {
  const state = directionAt(frame);
  const limb = solveLimb({x: 288, y: 222}, {x: state.hand[0], y: state.hand[1]}, 70, 70, -1);
  assert.equal(limb.clamped, false, `braço fora do alcance: ${frame}`);
  const scaled = (p) => ({x: p.x * ACTOR.scale, y: p.y * ACTOR.scale});
  const path = limbPath(solveLimb(scaled({x: 288, y: 222}), scaled({x: state.hand[0], y: state.hand[1]}),
    70 * ACTOR.scale, 70 * ACTOR.scale, -1), 0.35);
  const length = getLength(path);
  for (let i = 0; i < 40; i++) {
    const point = getPointAtLength(path, length * i / 39);
    assert.ok(Number.isFinite(point.x) && Number.isFinite(point.y), `traço inválido: ${frame}/${i}`);
  }
  if (frame > 0) {
    const before = directionAt(frame - 1);
    assert.ok(Math.hypot(state.hand[0] - before.hand[0], state.hand[1] - before.hand[1]) * ACTOR.scale < 5,
      `salto da mão: ${frame}`);
  }
  if (frame >= 345 && frame <= 415) {
    const tip = penPoint(state.hand);
    assert.ok(tip.x > NOTEBOOK.x + 15 && tip.x < NOTEBOOK.x + NOTEBOOK.width, `caneta fora da página: ${frame}`);
    assert.ok(tip.y > NOTEBOOK.y && tip.y < NOTEBOOK.y + NOTEBOOK.height, `caneta fora da página: ${frame}`);
    assert.deepEqual(state.hand, writingPoint(state.write));
    const drawnTip = getPointAtLength(drawing, drawingLength * state.write);
    assert.ok(Math.hypot(tip.x - drawnTip.x, tip.y - drawnTip.y) < 0.001, `caneta fora da ponta do traço: ${frame}`);
  }
  if (state.penVisible) {
    const tip = penPoint(state.hand);
    const hand = {x: ACTOR.x + state.hand[0] * ACTOR.scale, y: ACTOR.y + state.hand[1] * ACTOR.scale};
    const cross = (hand.x - (tip.x - 10)) * 28 - (hand.y - (tip.y - 28)) * 10;
    assert.ok(Math.abs(cross) < 0.001, `caneta sem contato com o braço: ${frame}`);
  }
}
assert.throws(() => getPointAtLength('M0 0 L10 10', NaN), RangeError);
assert.deepEqual(getPointAtLength('M0 0 L10 10', 0), {x: 0, y: 0});
assert.deepEqual(getPointAtLength('M0 0 L10 10', Math.sqrt(200)), {x: 10, y: 10});
for (const color of [C.ink, C.muted, C.red, C.blue]) {
  assert.ok(contrast(color, C.paper) >= 4.5, `contraste insuficiente: ${color}`);
}
console.log('OK: 900 frames; ordem dos gestos; braço alcançável; caneta na página; continuidade; amostragem dos traços; contraste AA.');
