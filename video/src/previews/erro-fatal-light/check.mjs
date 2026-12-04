// Conferência dos bonecos do longo sem renderizar: node src/previews/erro-fatal-light/check.mjs (na pasta video/).
import assert from 'node:assert/strict';
import {solveLimb} from '@viniciuskoitin/motion-kit/styles';
import {buildCues} from './deixas.mjs';
import {CORNER, DEIXAS, FPS, FRAMES, MOMENTS, PLAYS, SINK_S16, SINK_STEPS, STILLS, STILLS_ANIME, cornerAt, cue, end, gizAt, largaAt, lupaAt,
  momentAt, retomadaAt, sec, start} from './timing.ts';

const fresh = buildCues();
assert.deepEqual(fresh.cues, DEIXAS.cues, 'deixas.json velho: rode deixas.mjs');
assert.equal(FRAMES, Math.round(DEIXAS.durationSec * FPS));
// Cada deixa cai dentro da sua cena.
const SPEC = (await import('./deixas.mjs')).CUES;
for (const [name, spec] of Object.entries(SPEC)) {
  const sc = DEIXAS.scenes[spec.scene];
  assert.ok(DEIXAS.cues[name] >= sc.start && DEIXAS.cues[name] < sc.end, `deixa ${name} fora de ${spec.scene}`);
}
// Momentos em ordem, sem sobreposição, dentro do vídeo; fora deles a camada fica vazia.
MOMENTS.forEach((m, i) => {
  assert.ok(m.from < m.to && m.from >= 0 && m.to <= FRAMES, `momento ${m.id}`);
  if (i) assert.ok(MOMENTS[i - 1].to <= m.from, `momentos sobrepostos: ${MOMENTS[i - 1].id} e ${m.id}`);
});
assert.equal(momentAt(start('S06') + 30).id, 'animeA');
assert.equal(momentAt(start('S06') - 1).exit, 1, 'abertura e animeA colados, sem fade');
assert.equal(momentAt(start('S06')).enter, 1);
assert.equal(momentAt(start('S16') + 5).id, 'canto');
assert.equal(momentAt(start('S58') - 1).exit, 1, 'animeC e pergunta colados');
assert.equal(momentAt(start('S44') + 30), null);
assert.equal(momentAt(0).id, 'abertura');
for (const s of [...STILLS, ...STILLS_ANIME]) assert.ok(momentAt(s.frame), `quadro ${s.name} fora de um momento`);
for (const s of STILLS_ANIME) assert.ok(momentAt(s.frame).anime && s.frame >= start(s.scene) && s.frame < end(s.scene), `quadro do anime fora da cena: ${s.name}`);
// Canto: uma pazada por jogada; o buraco só aprofunda; em S16 já está fundo.
let last = -1;
for (let f = start('S11'); f < start('S17'); f++) {
  const c = cornerAt(f);
  assert.ok(c.sink >= last - 1e-9, `buraco subiu no quadro ${f}`);
  last = c.sink;
}
PLAYS.forEach((p, i) => {
  assert.equal(cornerAt(cue(p) - 1).digging, false, `pazada antes da deixa ${p}`);
  assert.equal(cornerAt(cue(p) + 5).digging, true, `sem pazada em ${p}`);
  assert.equal(cornerAt(cue(p) + 30).digging, false, `mais de uma pazada em ${p}`);
  assert.ok(Math.abs(cornerAt(cue(p) + 40).sink - SINK_STEPS[i]) < 1e-6 || i === PLAYS.length - 1, `degrau ${p}`);
});
assert.ok(Math.abs(cornerAt(start('S17') - 1).sink - SINK_S16) < 1e-6);
// Canto fora das faixas com texto da prévia (palavra-chave ~y 480–600, números e rodapé embaixo, legenda ~y 950–1010).
assert.ok(CORNER.box.y1 < 470 && CORNER.box.x0 > 1400 && CORNER.box.x1 < 1900);
// Retomada: cava até "nome", depois pá no ar (dig 0) e olhar para cima.
assert.equal(retomadaAt(cue('nome') - 1).digging, true);
assert.equal(retomadaAt(cue('nome') + 8).dig, 0);
assert.equal(retomadaAt(cue('nome') + 8).look, 1);
assert.ok(MOMENTS.find((m) => m.id === 'retomada').to === cue('funcionou'));
// Virada: a pá cai em "três"; giz em "combinar"; escada em "tornar".
assert.equal(largaAt(cue('tres')).fall, 0);
assert.equal(largaAt(start('S44') - 1).fall, 1);
assert.equal(gizAt(cue('combinar') - 1).chalk, 0);
assert.equal(gizAt(cue('combinar') + 20).label, 1);
assert.equal(gizAt(cue('tornar') - 1).ladder, 0);
assert.equal(gizAt(cue('tornar') + 28).grab, 1);
// Fecho: o L entra em "comentários".
assert.ok(lupaAt(cue('comentarios') - 9).enter === 0 && lupaAt(cue('comentarios') + 6).enter === 1);
void solveLimb; void sec;
// Textos na tela: exatamente os planos keyword/chart do roteiro (scenes.json), nada inventado.
{
  const {readFileSync} = await import('node:fs');
  const doc = JSON.parse(readFileSync(new URL('../../../../data/episodes/erro-fatal-light/scenes.json', import.meta.url), 'utf8'));
  for (const t of DEIXAS.textos) {
    const shot = (doc.scenes ?? doc).find((x) => x.id === t.scene).shots.find((x) => x.anchor === t.anchor);
    assert.ok(shot, `texto sem plano no roteiro: ${t.scene} ${t.anchor}`);
    if (t.kind === 'keyword') assert.ok(shot.text === t.text && shot.highlight === t.highlight, `palavra-chave diferente: ${t.scene}`);
    else if (t.kind === 'chart') assert.deepEqual([shot.title, shot.unit, shot.points, shot.highlight], [t.title, t.unit, t.points, t.highlight]);
    else if (t.kind === 'number') assert.deepEqual([shot.value, shot.label], [t.value, t.label], `número diferente: ${t.scene}`);
    else assert.ok(t.kind === 'map' && shot.asset_id === t.asset && ['mapa-japao', 'mapa-kanto', 'mapa-kanto-zoom'].includes(t.asset), `mapa: ${t.scene}`);
    assert.ok(t.at >= DEIXAS.scenes[t.scene].start && t.at < DEIXAS.scenes[t.scene].end, `âncora fora da cena: ${t.scene}`);
  }
}
// Continuidade canto → retomada: S17 começa tão fundo quanto S16 termina e sobe até mostrar os olhos em "nome".
assert.ok(Math.abs(retomadaAt(start('S17')).sink - SINK_S16) < 1e-9);
assert.ok(retomadaAt(cue('nome')).sink < 0.37, 'os olhos aparecem em "nome"');
console.log(`OK: ${FRAMES} quadros (${DEIXAS.durationSec} s, ${DEIXAS.voz}, deixas ${DEIXAS.estimated ? 'ESTIMADAS' : 'do Whisper'});`,
  `${MOMENTS.length} momentos; canto aprofunda a cada jogada; deixas nas cenas; ${STILLS.length} quadros de revisão.`);
