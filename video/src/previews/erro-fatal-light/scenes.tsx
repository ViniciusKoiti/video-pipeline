// Momentos do longo. Bonecos (pele Death Note) e cenas da abertura vêm do Short; buraco, pá, escada, giz e ciclo de cavar
// vêm do rig genérico (../erro-fatal-light-short/rig/).
import React from 'react';
import {C} from '../erro-fatal-light-short/timing';
import type {Pt} from '../erro-fatal-light-short/timing';
import {CloseScene, LightScene, TvScene} from '../erro-fatal-light-short/scenes';
import {LIGHT_FACE, L_FACE, mixFace} from '../erro-fatal-light-short/face';
import type {Face} from '../erro-fatal-light-short/face';
import {LPuppet, LightPuppet} from '../erro-fatal-light-short/puppets';
import {linear, mixPt, place, ramp, toLocal, toScreen} from '../erro-fatal-light-short/rig/matematica';
import {handsOn, shovelAt, throwsAt} from '../erro-fatal-light-short/rig/cavar';
import {BuracoFrente, BuracoFundo, Ocupante, Torroes, lipAt} from '../erro-fatal-light-short/rig/Buraco';
import type {HoleGeom} from '../erro-fatal-light-short/rig/Buraco';
import {Pa, quedaDaPa} from '../erro-fatal-light-short/rig/Pa';
import {Escada, rungs} from '../erro-fatal-light-short/rig/Escada';
import {RiscoGiz} from '../erro-fatal-light-short/rig/RiscoGiz';
import {PalavraChave} from '../erro-fatal-light-short/rig/PalavraChave';
import {GraficoBarras} from '../erro-fatal-light-short/rig/GraficoBarras';
import MAPA from './mapa-kanto.paths.json';
import {CORNER, DIGGER, KANTO16, L16, L59, MAP16, MOMENTS, OPENING_TL, S48, STAGE, TEXT_BOX, cornerAt, cue, diggerY, gizAt,
  largaAt, lupaAt, questionHole, retomadaAt, sideTransform, start, textIn, textProgress} from './timing';
import type {MomentId} from './timing';

const mom = (id: MomentId) => MOMENTS.find((m) => m.id === id)!;
import {LIGHT_LONGO} from './rostos';

// ---------- Palco do buraco (genérico do rig + Light da pele) ----------
type StageProps = {
  id: string; g?: HoleGeom; sink: number; wall: number; x?: number; s?: number; face: Face;
  shovel?: {dig: number; dirt: boolean; digFrame: number; cycle: number; maxCycle?: number} | null;
  falling?: {from: number; p: number} | null; hands?: {right: Pt; left: Pt} | null; onWall?: React.ReactNode;
  inside?: (lip: (x: number) => number) => React.ReactNode; behind?: React.ReactNode;
};
export function HoleStage({id, g = STAGE, sink, wall, x = DIGGER.x, s = DIGGER.s, face, shovel = null, falling = null, hands = null,
  onWall = null, inside, behind = null}: StageProps) {
  const geom = {...g, wall};
  const y = diggerY(sink, x, s, geom);
  const pose = shovelAt(shovel ? shovel.dig : 0.55);
  const grip = handsOn(pose);
  const fallen = falling ? quedaDaPa(shovelAt(falling.from).top, shovelAt(falling.from).blade, falling.p) : null;
  const right = hands?.right ?? grip.upper;
  const left = hands?.left ?? grip.lower;
  const throws = shovel ? throwsAt(shovel.digFrame, shovel.cycle, 24, shovel.maxCycle) : [];
  return <>
    <g filter="url(#rim)"><BuracoFundo g={geom} id={id} onWall={onWall}/></g>
    {behind}
    <Ocupante g={geom} id={id}>
      {inside?.((px) => lipAt(geom, px))}
      <g filter="url(#rim)">
        <g transform={place(x, y, s)}>
          <LightPuppet id={id} face={face} rightHand={right} leftHand={left} legs={false}
            held={shovel ? <Pa top={pose.top} blade={pose.blade} dirt={shovel.dirt}/> : fallen ? <Pa top={fallen.top} blade={fallen.blade}/> : null}/>
        </g>
      </g>
    </Ocupante>
    <BuracoFrente g={geom}/>
    {throws.length > 0 && <g filter="url(#rim)">
      <Torroes g={geom} from={toScreen(shovelAt(0.06).blade, x, y, s, 0)} throws={throws}/>
    </g>}
  </>;
}

// Mãos apoiadas na borda da frente (sem pá).
const restOnLip = (g: HoleGeom, x: number, y: number, s: number): {right: Pt; left: Pt} => {
  const at = (dx: number): Pt => [dx, (lipAt(g, x + dx * s) - y) / s - 8];
  return {right: at(-128), left: at(128)};
};

// ---------- 1. Abertura (S01–S05), em tela cheia ----------
// Com texto na cena, o boneco vai para a esquerda (centro em x 600) e o texto fica à direita.
const OPEN_FIT = {tv: {cx: 561, cy: 915, k: 1.3}, light: {cx: 540, cy: 837, k: 1.25}, close: {cx: 541, cy: 811, k: 1.1}} as const;
const OPEN_SIDE = {tv: {cx: 561, cy: 915, k: 1.12, at: 600}, close: {cx: 541, cy: 811, k: 1.02, at: 590}} as const;
const fit = (f: {cx: number; cy: number; k: number}, at = 960) => `translate(${at - f.cx * f.k} ${540 - f.cy * f.k}) scale(${f.k})`;
const OPEN_IDS = ['S01', 'S02', 'S03', 'S04', 'S05', 'S06'] as const;
export function openingSub(frame: number) {
  const i = OPEN_IDS.findIndex((id, k) => k < 5 && frame >= start(id) && frame < start(OPEN_IDS[k + 1]));
  const from = start(OPEN_IDS[i]);
  const to = start(OPEN_IDS[i + 1]);
  return {i, id: OPEN_IDS[i], from, to, o: Math.min(i === 0 ? 1 : ramp(frame, from, from + 8), 1 - linear(frame, to - 5, to - 1))};
}
export function Abertura({frame}: {frame: number}) {
  const {i, id, from, to, o} = openingSub(frame);
  const side = textIn(id, from, to) !== null;
  const tl = OPENING_TL;
  return <g opacity={o}>
    {i === 0 && <g transform={side ? fit(OPEN_SIDE.tv, OPEN_SIDE.tv.at) : fit(OPEN_FIT.tv)}><TvScene frame={frame} tl={tl}/></g>}
    {i === 1 && <g transform={fit(OPEN_FIT.light)}><LightScene frame={frame} tl={tl}/></g>}
    {i === 2 && <MapScene16 frame={frame}/>}
    {i === 3 && <g transform={side ? fit(OPEN_SIDE.close, OPEN_SIDE.close.at) : fit(OPEN_FIT.close)}><CloseScene frame={frame} tl={tl}/></g>}
    {i === 4 && <QuestionStage id="s05" frame={frame} cava={cue('cava')} fundo={cue('fundo')}/>}
  </g>;
}

// O mapa aprovado (mesma geometria do SVG do ativo, mapa-kanto.paths.json), em cores claras e mais perto de Kanto.
export const mapZoom = (frame: number) => MAP16.from + (MAP16.to - MAP16.from) * linear(frame, start('S03'), start('S04') - 1);
function MapScene16({frame}: {frame: number}) {
  const z = mapZoom(frame);
  const s3 = start('S03');
  const enter = ramp(frame, s3 + 4, s3 + 18);
  const point = ramp(frame, cue('regiao'), cue('regiao') + 9);
  const x = L16.x + (1 - enter) * 640;
  const target: Pt = [KANTO16.x + 75, KANTO16.y + 4];
  const hand = mixPt([-112, 150], toLocal(target, x, L16.y, L16.s, L16.rot), point);
  const ring = point > 0 ? ((frame - cue('regiao')) % 30) / 30 : 0;
  return <>
    <g transform={`translate(${KANTO16.x} ${KANTO16.y}) scale(${z}) translate(${-KANTO16.x} ${-KANTO16.y})`}>
      <path d={MAPA.japao} fill={MAP16.land} stroke={MAP16.border} strokeWidth={1.6 / z * 1.4} strokeLinejoin="round" fillRule="evenodd"/>
      <path d={MAPA.kanto} fill={MAP16.kanto} stroke={MAP16.kantoBorder} strokeWidth={1.6 / z * 1.4} strokeLinejoin="round" fillRule="evenodd"/>
    </g>
    {point > 0 && <g>
      <circle cx={KANTO16.x} cy={KANTO16.y} r={40 + ring * 80} fill="none" stroke={C.amber} strokeWidth={7} opacity={(1 - ring) * point}/>
      <circle cx={KANTO16.x} cy={KANTO16.y} r={34} fill="none" stroke={C.white} strokeWidth={4} opacity={0.8 * point}/>
    </g>}
    <g filter="url(#rim)"><g transform={place(x, L16.y, L16.s, L16.rot)}>
      <LPuppet id="l16" face={{...L_FACE.analitico, look: mixPt([-0.5, 0.1], [-0.95, 0.1], point)}} crouch rightHand={hand}
        rightBend={1} leftHand={[22, 24]} leftBend={-1} pointing={point > 0.4 ? 'right' : null}/>
    </g></g>
  </>;
}

// S05 e S58: parado com a pá fincada até "cava", depois cava e afunda um pouco.
function QuestionStage({id, frame, cava, fundo}: {id: string; frame: number; cava: number; fundo: number}) {
  const q = questionHole(frame, cava, fundo);
  return <HoleStage id={id} sink={q.sink} wall={q.wall} face={{...LIGHT_FACE.raiva, look: [0.4, 0.6]}}
    shovel={{dig: q.dig, dirt: q.dirtOnBlade, digFrame: q.digFrame, cycle: q.cycle}}/>;
}

// ---------- 2. Motivo no canto (S11–S16), transparente ----------
export function Canto({frame}: {frame: number}) {
  const c = cornerAt(frame);
  const k = 0.85 + 0.15 * c.pop;
  return <g opacity={c.pop} transform={`translate(${CORNER.x} ${CORNER.y}) scale(${CORNER.s * k}) translate(-320 -250)`}>
    <HoleStage id="canto" sink={c.sink} wall={c.wall} face={{...LIGHT_FACE.raiva, look: [0.4, 0.6]}}
      shovel={{dig: c.dig, dirt: c.dirtOnBlade, digFrame: c.digFrame, cycle: c.cycle, maxCycle: 0}}/>
  </g>;
}

// ---------- 3. Retomada (S17), em tela cheia ----------
export function Retomada({frame}: {frame: number}) {
  const r = retomadaAt(frame);
  const face = mixFace({...LIGHT_FACE.raiva, look: [0.4, 0.6]}, LIGHT_LONGO.olhaCima, r.look);
  return <HoleStage id="s17" sink={r.sink} wall={r.wall} face={face}
    shovel={{dig: r.dig, dirt: r.dirtOnBlade, digFrame: r.digging ? r.digFrame : -99, cycle: r.digging ? r.cycle : -1}}/>;
}

// ---------- 4a. Virada S43: larga a pá ----------
export function Larga({frame}: {frame: number}) {
  const st = largaAt(frame);
  const y = diggerY(st.sink, DIGGER.x, DIGGER.s, {...STAGE, wall: st.wall});
  const grip = handsOn(shovelAt(st.held));
  const rest = restOnLip({...STAGE, wall: st.wall}, DIGGER.x, y, DIGGER.s);
  const hands = {right: mixPt(grip.upper, rest.right, st.release), left: mixPt(grip.lower, rest.left, st.release)};
  const face = mixFace({...LIGHT_FACE.raiva, look: [0.3, 0.5]}, {...LIGHT_LONGO.alivio, look: [0, st.fall < 1 ? 0.9 : 0.2]}, st.relief);
  const puff = st.puff > 0 && st.puff < 1;
  const side = textIn('S43', mom('larga').from, mom('larga').to) !== null;
  return <g transform={side ? sideTransform : undefined}>
    <HoleStage id="s43" sink={st.sink} wall={st.wall} face={face} hands={hands}
      shovel={st.release < 0.5 ? {dig: st.held, dirt: false, digFrame: -99, cycle: -1} : null}
      falling={st.release >= 0.5 ? {from: st.held, p: st.fall} : null}/>
    {puff && <g filter="url(#rim)">{[-1, 0, 1].map((i) => {
      const u = st.puff;
      return <ellipse key={i} cx={STAGE.cx + 150 + i * 46 + i * 30 * u} cy={STAGE.cy + 40 - Math.sin(Math.PI * u) * (70 + Math.abs(i) * 20)}
        rx={10} ry={7} fill={C.dirt} stroke={C.ink} strokeWidth={3}/>;
    })}</g>}
  </g>;
}

// ---------- 4b. Virada S48: risco de giz e escada ----------
export function Giz({frame}: {frame: number}) {
  const st = gizAt(frame);
  const {x, s} = S48.digger;
  const geom = {...STAGE, wall: st.wall};
  const y = diggerY(st.sink, x, s, geom);
  const rest = restOnLip(geom, x, y, s);
  const steps = rungs(S48.ladder, 1);
  const lip = lipAt(geom, S48.ladder.x);
  const rung = steps.find((p) => p[1] < lip - 30) ?? steps[0];
  const grab = mixPt(rest.left, toLocal(rung, x, y, s, 0), st.grab);
  const lookAt = mixPt(mixPt([0.2, 0.3], [0.9, -0.3], st.lookChalk), [0.6, -1], st.lookUp);
  const face = mixFace({...LIGHT_LONGO.alivio, mouth: {...LIGHT_LONGO.alivio.mouth, curve: 2}}, LIGHT_LONGO.alivio, st.lookUp);
  const side = textIn('S48', mom('giz').from, mom('giz').to) !== null;
  return <g transform={side ? sideTransform : undefined}><HoleStage id="s48" sink={st.sink} wall={st.wall} x={x} s={s} face={{...face, look: lookAt}}
    hands={{right: rest.right, left: grab}}
    onWall={<RiscoGiz x0={S48.chalk.x0} x1={S48.chalk.x1} y={S48.chalk.y} progress={st.chalk} label="ATÉ AQUI" labelProgress={st.label} size={36}/>}
    inside={() => <g filter="url(#rim)"><Escada g={S48.ladder} progress={st.ladder}/></g>}/></g>;
}

// ---------- 5. Fecho: S58 repete S05; S59 traz o L na beira com a lupa ----------
export function Pergunta({frame}: {frame: number}) {
  return <QuestionStage id="s58" frame={frame} cava={cue('cava58')} fundo={cue('fundo58')}/>;
}

export function Lupa59({frame}: {frame: number}) {
  const st = lupaAt(frame);
  const {x, s} = L59.digger;
  const geom = {...STAGE, wall: st.wall};
  const y = diggerY(st.sink, x, s, geom);
  const lx = L59.x + (1 - st.enter) * 760;
  const lensHand = mixPt([-150, 210], L59.lens.hand, st.raise);
  const lensCenter = mixPt([-150, 120], L59.lens.center, st.raise);
  const side = textIn('S59', mom('lupa').from, mom('lupa').to) !== null;
  return <g transform={side ? sideTransform : undefined}><HoleStage id="s59" sink={st.sink} wall={st.wall} x={x} s={s} face={LIGHT_LONGO.cimaParaL}
    hands={restOnLip(geom, x, y, s)}
    behind={<g filter="url(#rim)"><g transform={place(lx, L59.y, L59.s, L59.rot)}>
      <LPuppet id="l59" face={{...L_FACE.vitorioso, look: [-0.6, 0.9]}} rightHand={lensHand} rightBend={1} leftHand={[94, 150]} pocket
        lens={{hand: lensHand, center: lensCenter, r: L59.lens.r, glass: true}}/>
    </g></g>}/></g>;
}

// ---------- Textos da própria cena (HTML por cima do SVG): palavra-chave ou gráfico, à direita do boneco ----------
const TEXT_SCENE: Partial<Record<MomentId, string>> = {larga: 'S43', giz: 'S48', lupa: 'S59'};
export function TextoDaCena({frame, moment}: {frame: number; moment: {id: MomentId; from: number; to: number}}) {
  let scene = TEXT_SCENE[moment.id];
  let from = moment.from;
  let to = moment.to;
  let o = 1;
  if (moment.id === 'abertura') {
    const sub = openingSub(frame);
    scene = sub.id;
    from = sub.from;
    to = sub.to;
    o = sub.o;
  }
  const t = scene ? textIn(scene, from, to) : null;
  if (!t) return null;
  const p = textProgress(t, frame, from);
  const width = TEXT_BOX.x1 - TEXT_BOX.x0;
  return <div style={{position: 'absolute', inset: 0, opacity: o}}>
    {t.kind === 'keyword'
      ? <PalavraChave x={TEXT_BOX.x0} y={TEXT_BOX.cy} width={width} text={t.text!} highlight={t.highlight} progress={p}/>
      : <GraficoBarras x={TEXT_BOX.x0} y={170} width={width} title={t.title!} unit={t.unit} points={t.points!} highlight={t.highlight}
        source={t.source} progress={p}/>}
  </div>;
}

