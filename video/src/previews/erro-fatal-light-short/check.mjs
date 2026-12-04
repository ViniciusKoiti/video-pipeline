// Conferência do piloto sem renderizar: node src/previews/erro-fatal-light-short/check.mjs (na pasta video/).
import assert from 'node:assert/strict';
import path from 'node:path';
import {contrast, solveLimb} from '@viniciuskoitin/motion-kit/styles';
import {buildCues} from './deixas.mjs';
import {
  BOXES, C, CUE, DEIXAS, FPS, FRAMES, HOLE, HOLE_LIGHT, KANTO, LIGHT_ARM, LIGHT_HAIR_HALF, LIGHT_HAIR_TOP, LIGHT_SHOULDER, L_ARM,
  L_LUPA, L_MAP, L_SHOULDER, NOTEBOOK, PROPOSED, RESERVED, SAFE, SCENES, STILLS, closeAt, holeAt, lMapAt, lightAt,
  lupaAt, pageToLocal, sceneAt, scribbleTrail, sec, toScreen, tvAt,
} from './timing.ts';

const near = (a, b, tol = 1e-6) => Math.abs(a - b) <= tol;
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const reach = (shoulder, hand, upper, lower, bend, what) => {
  const limb = solveLimb({x: shoulder[0], y: shoulder[1]}, {x: hand[0], y: hand[1]}, upper, lower, bend);
  assert.equal(limb.clamped, false, `${what}: mão fora do alcance dos ossos`);
  return limb;
};

// deixas.json em dia com a pasta do episódio (content.voz.json + palavras.words.json); duração e cenas.
const fresh = buildCues(path.resolve('..', DEIXAS.source.episode));
assert.deepEqual(fresh.cues, DEIXAS.cues, 'deixas.json velho: rode deixas.mjs na pasta do episódio');
assert.deepEqual(fresh.scenes, DEIXAS.scenes, 'cenas de deixas.json diferentes do content.voz.json');
assert.equal(FRAMES, Math.round(fresh.durationSec * FPS));
assert.ok(near(FRAMES / FPS, DEIXAS.durationSec, 0.5 / FPS));
assert.deepEqual(SCENES.map((s) => s.start), DEIXAS.scenes.map((s) => sec(s.start)));
const order = ['balloon', 'raiva', 'escreve', 'rabiscoFim', 'regiao', 'pior', 'cava', 'fundo', 'pistas', 'embaixo'];
order.slice(1).forEach((k, i) => assert.ok(CUE[k] > CUE[order[i]], `deixa fora de ordem: ${k}`));
const inScene = {balloon: 'tv', raiva: 'light', escreve: 'light', rabiscoFim: 'light', regiao: 'mapa', pior: 'close',
  cava: 'buraco', fundo: 'buraco', pistas: 'lupa', embaixo: 'lupa'};
for (const [k, id] of Object.entries(inScene)) assert.equal(sceneAt(sec(CUE[k])).id, id, `deixa ${k} fora da cena ${id}`);
SCENES.forEach((s, i) => assert.equal(s.end, i + 1 < SCENES.length ? SCENES[i + 1].start : FRAMES));
for (const bad of [-1, FRAMES, 1.5, NaN]) assert.throws(() => sceneAt(bad), RangeError);
assert.deepEqual(STILLS.map((s) => sceneAt(s.frame).id), ['tv', 'light', 'light', 'mapa', 'close', 'close', 'buraco', 'lupa']);
assert.equal(sceneAt(0).enter, 1, 'a TV aparece no primeiro quadro');

// Cena 1: estática, depois o apresentador; balão em "Alguém" (2,2 s).
assert.equal(tvAt(0).fullStatic, 1);
assert.equal(tvAt(30).fullStatic, 0);
assert.equal(tvAt(sec(CUE.balloon) - 1).balloon, 0);
assert.equal(tvAt(sec(CUE.balloon) + 7).balloon, 1);
assert.ok(new Set(Array.from({length: 120}, (_, f) => tvAt(f + 20).mouthOpen > 0.5)).size === 2, 'a boca abre e fecha');

// Cena 2: confiante → raiva em "raiva"; risca entre "escreve" e 8,3 s; caneta sempre na ponta do traço.
const [s2, e2] = [SCENES[1].start, SCENES[1].end];
assert.equal(lightAt(sec(CUE.raiva) - 1).anger, 0);
assert.equal(lightAt(sec(CUE.raiva) + 5).anger, 1);
assert.equal(lightAt(sec(CUE.escreve) - 1).reach, 0);
const half = (p) => [NOTEBOOK.halfW, NOTEBOOK.halfH].map((h, i) => Math.abs(p[i]) <= h - 4).every(Boolean);
const toPage = ([x, y]) => {
  const a = (-NOTEBOOK.rot * Math.PI) / 180;
  const dx = x - NOTEBOOK.cx;
  const dy = y - NOTEBOOK.cy;
  return [dx * Math.cos(a) - dy * Math.sin(a), dx * Math.sin(a) + dy * Math.cos(a)];
};
let writingFrames = 0;
for (let f = s2; f < e2; f++) {
  const st = lightAt(f);
  reach(LIGHT_SHOULDER.right, st.hand, LIGHT_ARM.upper, LIGHT_ARM.lower, 1, `caneta ${f}`);
  reach(LIGHT_SHOULDER.left, st.holdHand, LIGHT_ARM.upper, LIGHT_ARM.lower, -1, `caderno ${f}`);
  if (f > s2) {
    const step = dist(st.hand, lightAt(f - 1).hand);
    const fast = st.writing || (st.reach > 0 && st.reach < 1); // o golpe até o caderno é rápido de propósito
    assert.ok(step < (fast ? 48 : 30), `salto da mão no quadro ${f}: ${step.toFixed(1)}`);
  }
  if (st.writing) {
    writingFrames++;
    assert.ok(half(toPage(st.tip)), `caneta fora da página no quadro ${f}`);
    assert.ok(dist(st.tip, scribbleTrail(st.write).at(-1)) < 1e-6, `caneta longe da ponta do rabisco no quadro ${f}`);
  }
}
assert.ok(writingFrames >= 40, 'o rabisco dura até 8,3 s');
assert.ok(dist(pageToLocal([0, 0]), [NOTEBOOK.cx, NOTEBOOK.cy]) < 1e-9);
assert.ok(NOTEBOOK.cy - NOTEBOOK.halfH - NOTEBOOK.cover > 134, 'o caderno não cobre a gravata (ponta em y=134)');

// Cena 3: entra pela esquerda, aponta Kanto em "região"; a ponta do dedo termina dentro de Kanto.
const [s3, e3] = [SCENES[2].start, SCENES[2].end];
assert.equal(lMapAt(sec(CUE.regiao) - 1).point, 0);
assert.equal(lMapAt(sec(CUE.regiao) + 9).point, 1);
assert.ok(lMapAt(s3).x + 200 * L_MAP.s < 120, 'o L começa fora da tela, à esquerda');
for (let f = s3; f < e3; f++) {
  const st = lMapAt(f);
  reach(L_SHOULDER.left, st.hand, L_ARM.upper, L_ARM.lower, -1, `L aponta ${f}`);
  reach(L_SHOULDER.right, st.thumb, L_ARM.upper, L_ARM.lower, 1, `L polegar ${f}`);
  if (f > s3 && lMapAt(f - 1).enter === 1) assert.ok(dist(st.hand, lMapAt(f - 1).hand) < 50, `salto do braço do L ${f}`);
}
for (const f of [sec(CUE.regiao) + 9, e3 - 1]) {
  const st = lMapAt(f);
  const limb = reach(L_SHOULDER.left, st.hand, L_ARM.upper, L_ARM.lower, -1, `L aponta ${f}`);
  const fore = [limb.hand.x - limb.elbow.x, limb.hand.y - limb.elbow.y];
  const k = 30 / Math.hypot(...fore);
  const tip = toScreen([limb.hand.x + fore[0] * k, limb.hand.y + fore[1] * k], st.x, st.y, L_MAP.s, L_MAP.rot);
  // Borda oeste de Kanto: x 604 no mapa parado, 587 no fim do zoom; a ponta tem de estar dentro, perto do centro.
  assert.ok(tip[0] > 615 && dist(tip, [KANTO.x, KANTO.y]) < 50, `ponta do dedo fora de Kanto no quadro ${f}: ${tip.map(Math.round)}`);
  assert.ok(limb.reach / (L_ARM.upper + L_ARM.lower) > 0.8, 'braço quase esticado ao apontar');
}

// Cena 4: raiva → choque em "pior", com tremor curto que zera.
assert.equal(closeAt(sec(CUE.pior) - 1).shock, 0);
assert.equal(closeAt(sec(CUE.pior) + 4).shock, 1);
assert.equal(closeAt(sec(CUE.pior) + 12).shake, 0);
assert.ok(Math.abs(closeAt(sec(CUE.pior) + 2).shake) <= 12);

// Cena 5: cava com a borda na cintura, some por completo em "fundo".
const [s5, e5] = [SCENES[4].start, SCENES[4].end];
const lipAt = (dx) => HOLE.cy + HOLE.ry * Math.sqrt(Math.max(0, 1 - (dx / HOLE.rx) ** 2));
assert.equal(holeAt(s5).sink, 0);
assert.equal(holeAt(sec(CUE.fundo)).sink, 1);
assert.ok(LIGHT_HAIR_HALF * HOLE_LIGHT.s < HOLE.rx, 'o Light cabe no buraco');
const deep = holeAt(sec(CUE.fundo));
assert.ok(deep.y + LIGHT_HAIR_TOP * HOLE_LIGHT.s > lipAt(0), 'em "fundo" o topo do cabelo já passou da borda');
assert.ok(deep.y - 170 * HOLE_LIGHT.s > lipAt(LIGHT_HAIR_HALF * HOLE_LIGHT.s), 'as pontas laterais também somem');
assert.equal(holeAt(sec(CUE.cava) - 1).digging, false, 'a pá só começa em "cava"');
assert.ok(Math.abs(holeAt(sec(CUE.cava)).dig - holeAt(sec(CUE.cava) - 1).dig) < 0.1, 'a pá começa sem salto');
const waist = (lipAt(0) - holeAt(s5).y) / HOLE_LIGHT.s;
assert.ok(waist > 80 && waist < 130, `no início a borda fica na cintura (y local ${waist.toFixed(0)})`);
for (let f = s5; f < e5; f++) {
  const st = holeAt(f);
  reach(LIGHT_SHOULDER.right, st.upperHand, LIGHT_ARM.upper, LIGHT_ARM.lower, 1, `pá mão de cima ${f}`);
  reach(LIGHT_SHOULDER.left, st.lowerHand, LIGHT_ARM.upper, LIGHT_ARM.lower, 1, `pá mão de baixo ${f}`);
}

// Cena 6: lupa no olho, sorriso discreto em "pistas", seta em "embaixo".
const [s6] = [SCENES[5].start];
assert.equal(lupaAt(sec(CUE.pistas) - 1).smirk, 0);
assert.equal(lupaAt(sec(CUE.pistas) + 8).smirk, 1);
assert.equal(lupaAt(sec(CUE.embaixo) - 1).arrow, 0);
assert.equal(lupaAt(sec(CUE.embaixo) + 6).arrow, 1);
for (let f = s6; f < FRAMES; f++) {
  const st = lupaAt(f);
  reach(L_SHOULDER.right, st.lensHand, L_ARM.upper, L_ARM.lower, 1, `lupa ${f}`);
  reach(L_SHOULDER.left, st.pocketHand, L_ARM.upper, L_ARM.lower, 1, `bolso ${f}`);
}
assert.ok(dist(lupaAt(FRAMES - 1).lensCenter, [-48, -44]) < 8, 'a lupa termina sobre o olho');
assert.ok(L_LUPA.s > 1, 'L em destaque no fecho');

// Faixas do kit e área segura do Shorts.
for (const [id, box] of Object.entries(BOXES)) {
  assert.ok(box.x0 >= SAFE.left && box.x1 <= SAFE.right + 12 && box.y0 >= SAFE.top && box.y1 <= SAFE.bottom,
    `${id} fora da área segura`);
  for (const band of [...RESERVED, ...PROPOSED].filter((b) => b.scenes.includes(id))) {
    assert.ok(box.y1 <= band.y0 || box.y0 >= band.y1, `${id} invade ${band.name}`);
  }
}

// Contraste: contorno claro no fundo escuro, texto do balão e do selo.
assert.ok(contrast(C.rim, C.bg) >= 7, 'contorno claro × fundo');
assert.ok(contrast(C.ink, C.white) >= 7, 'texto do balão');
assert.ok(contrast(C.white, C.live) >= 4.5, 'texto AO VIVO');
assert.ok(contrast(C.amber, C.bg) >= 4.5, 'seta âmbar × fundo');
console.log(`OK: ${FRAMES} quadros (${DEIXAS.durationSec} s, deixas de ${DEIXAS.source.episode}); 6 cenas nas falas; expressões nas deixas; braços no alcance; caneta na página;`,
  'Kanto apontado; Light some em "fundo"; faixas do kit livres; contraste.');
