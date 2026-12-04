import React from 'react';
import {C, LIGHT_ARM, LIGHT_SHOULDER, L_ARM, L_SHOULDER, NOTEBOOK} from './timing';
import type {Pt} from './timing';
import {Brow, Eye, Limb, MouthShape} from './face';
import {Cabelo, CorpoOval} from './rig/Feijao';
import type {Face} from './face';

// Pele Death Note: Light, L e o apresentador, em px locais com o centro do corpo oval em (0, 0). O esqueleto vem do rig
// genérico (rig/Feijao.tsx, rig/rosto.tsx, rig/membros.tsx); aqui ficam só cabelo, roupa, cores, olheiras, caderno e lupa.
// Decisão de risco do dono (2026-11-18, data/episodes/erro-fatal-light-short-pt/decisoes.md): traços icônicos, formas
// nossas, nada decalcado.

const LIGHT_HAIR: Pt[] = [
  [-150, 4], [-166, -46], [-184, -90], [-166, -118], [-190, -160], [-150, -178], [-160, -222], [-108, -212],
  [-92, -254], [-48, -232], [-12, -270], [22, -234], [64, -260], [92, -216], [142, -230], [152, -182], [190, -170],
  [170, -124], [192, -96], [168, -50], [152, 4],
  [134, -28], [118, -98], [96, -58], [80, -118], [54, -78], [30, -122], [6, -62], [-18, -120], [-44, -80], [-68, -118],
  [-94, -60], [-118, -100], [-136, -28],
];
const L_HAIR: Pt[] = [
  [-142, 18], [-172, -16], [-160, -48], [-198, -78], [-166, -106], [-198, -150], [-150, -168], [-166, -218], [-110, -200],
  [-104, -252], [-60, -222], [-36, -270], [-6, -232], [28, -268], [54, -228], [100, -252], [112, -204], [166, -214],
  [156, -164], [202, -142], [168, -110], [200, -72], [164, -48], [178, -12], [142, 18],
  [128, -6], [118, -74], [100, -78], [88, -114], [70, -80], [52, -116], [34, -80], [16, -110], [-2, -76], [-20, -112],
  [-38, -80], [-58, -114], [-76, -78], [-92, -108], [-108, -76], [-120, -74], [-130, -6],
];
const PRESENTER_HAIR: Pt[] = [
  [-118, -6], [-130, -76], [-116, -136], [-70, -170], [0, -182], [70, -170], [116, -136], [130, -76], [118, -6],
  [108, -44], [100, -92], [40, -104], [-20, -96], [-70, -86], [-104, -88], [-110, -44],
];

const STROKE = 6;

const Hair = Cabelo;

export type LightProps = {
  id: string; face: Face; rightHand?: Pt; leftHand?: Pt; pen?: Pt | null; notebook?: {trail: [number, number][]} | null;
  legs?: boolean; arms?: boolean; speed?: number; held?: React.ReactNode;
};

export function LightPuppet({id, face, rightHand = [-176, 232], leftHand = [176, 232], pen = null, notebook = null,
  legs = true, arms = true, speed = 0, held = null}: LightProps) {
  const rx = 150;
  const ry = 190;
  return <g>
    {legs && <>
      <Limb shoulder={[-48, 176]} hand={[-60, 322]} upper={76} lower={76} bend={1} width={11} pants={C.suit}/>
      <Limb shoulder={[48, 176]} hand={[60, 322]} upper={76} lower={76} bend={-1} width={11} pants={C.suit}/>
      <ellipse cx={-74} cy={330} rx={30} ry={13} fill={C.ink}/>
      <ellipse cx={74} cy={330} rx={30} ry={13} fill={C.ink}/>
    </>}
    <CorpoOval id={id} rx={rx} ry={ry} skin={C.skinLight} outline={STROKE}>
      <path d="M-170 34 Q0 50 170 34 L170 220 L-170 220 Z" fill={C.suit}/>
      <path d="M-46 38 L46 38 L0 122 Z" fill={C.shirt}/>
      <path d="M-46 38 L-62 70 L-6 132 L0 122 Z" fill="#363e50"/>
      <path d="M46 38 L62 70 L6 132 L0 122 Z" fill="#363e50"/>
      <path d="M-14 42 L14 42 L9 58 L-9 58 Z" fill={C.tie} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round"/>
      <path d="M-9 58 L9 58 L19 114 L0 134 L-19 114 Z" fill={C.tie} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round"/>
      <path d="M-170 34 Q0 50 170 34" fill="none" stroke={C.ink} strokeWidth={4}/>
    </CorpoOval>
    <Hair points={LIGHT_HAIR} fill={C.hairLight} strands={[
      {d: 'M-104 -186 Q-84 -160 -78 -132', color: C.hairLightHi}, {d: 'M-30 -214 Q-14 -180 -12 -146', color: C.hairLightHi},
      {d: 'M58 -214 Q66 -178 62 -150', color: C.hairLightHi}, {d: 'M124 -182 Q132 -150 126 -124', color: C.hairLightHi}]}/>
    <Eye id={`${id}-el`} cx={-50} cy={-38} rx={22} ry={15} face={face} iris={C.irisLight} skin={C.skinLight}/>
    <Eye id={`${id}-er`} cx={50} cy={-38} rx={22} ry={15} face={face} iris={C.irisLight} skin={C.skinLight}/>
    <Brow cx={-50} cy={-38 - 15 * face.wide - 18 + face.browLift} length={52} angle={face.brow[0]} color={C.browLight}/>
    <Brow cx={50} cy={-38 - 15 * face.wide - 18 + face.browLift} length={52} angle={face.brow[1]} color={C.browLight}/>
    <path d="M2 -20 Q8 -12 2 -6" fill="none" stroke="#c48d68" strokeWidth={4} strokeLinecap="round"/>
    <MouthShape m={face.mouth}/>
    {notebook && <Notebook trail={notebook.trail}/>}
    {held}
    {arms && <>
      <Limb shoulder={LIGHT_SHOULDER.left} hand={leftHand} upper={LIGHT_ARM.upper} lower={LIGHT_ARM.lower} bend={-1}
        fist={{r: 12, fill: C.skinLight}}/>
      {pen && <Pen hand={rightHand} vec={pen}/>}
      <Limb shoulder={LIGHT_SHOULDER.right} hand={rightHand} upper={LIGHT_ARM.upper} lower={LIGHT_ARM.lower} bend={1}
        fist={{r: 12, fill: C.skinLight}}/>
      {speed > 0 && <SpeedMarks at={rightHand}/>}
    </>}
  </g>;
}

function Pen({hand, vec}: {hand: Pt; vec: Pt}) {
  const tip: Pt = [hand[0] + vec[0], hand[1] + vec[1]];
  const back: Pt = [hand[0] - vec[0] * 0.45, hand[1] - vec[1] * 0.45];
  return <g>
    <path d={`M${back[0]} ${back[1]} L${tip[0]} ${tip[1]}`} stroke={C.ink} strokeWidth={10} strokeLinecap="round"/>
    <path d={`M${back[0]} ${back[1]} L${tip[0]} ${tip[1]}`} stroke="#5d6370" strokeWidth={4} strokeLinecap="round"/>
  </g>;
}

function SpeedMarks({at}: {at: Pt}) {
  const [x, y] = at;
  return <g stroke={C.white} strokeWidth={5} strokeLinecap="round" opacity={0.9}>
    <path d={`M${x - 44} ${y - 30} q-14 10 -18 26`} fill="none"/>
    <path d={`M${x - 52} ${y + 4} q-10 8 -12 22`} fill="none"/>
    <path d={`M${x + 34} ${y - 42} q14 -6 22 -20`} fill="none"/>
  </g>;
}

export function Notebook({trail}: {trail: [number, number][]}) {
  const {cx, cy, rot, halfW, halfH, cover} = NOTEBOOK;
  return <g>
    <g transform={`translate(${cx} ${cy}) rotate(${rot})`}>
      <rect x={-halfW - cover} y={-halfH - cover} width={2 * (halfW + cover)} height={2 * (halfH + cover)} rx={8}
        fill="#17181c" stroke={C.ink} strokeWidth={5}/>
      <rect x={-halfW} y={-halfH} width={2 * halfW} height={2 * halfH} rx={2} fill={C.page}/>
      {[-46, -18, 10, 38, 62].map((y) => <path key={y} d={`M${-halfW + 10} ${y + 8} H${halfW - 8}`} stroke="#d9d6cc" strokeWidth={2}/>)}
    </g>
    {trail.length > 1 && <path d={`M${trail.map((p) => `${p[0]} ${p[1]}`).join(' L')}`} fill="none" stroke={C.ink}
      strokeWidth={3.6} strokeLinecap="round" strokeLinejoin="round"/>}
  </g>;
}

export type LProps = {
  id: string; face: Face; rightHand?: Pt; leftHand?: Pt; crouch?: boolean; pocket?: boolean;
  lens?: {hand: Pt; center: Pt; r: number; glass?: boolean} | null; thumbAtMouth?: boolean; pointing?: 'right' | 'left' | null;
  rightBend?: 1 | -1; leftBend?: 1 | -1;
};

export function LPuppet({id, face, rightHand = [-150, 210], leftHand = [150, 210], crouch = false, pocket = false,
  lens = null, thumbAtMouth = false, pointing = null, rightBend, leftBend}: LProps) {
  const rx = 136;
  const ry = 176;
  const legs = crouch
    ? [{hip: [-46, 160] as Pt, foot: [-92, 236] as Pt, bend: -1 as const}, {hip: [46, 160] as Pt, foot: [92, 236] as Pt, bend: 1 as const}]
    : [{hip: [-46, 160] as Pt, foot: [-60, 304] as Pt, bend: 1 as const}, {hip: [46, 160] as Pt, foot: [60, 304] as Pt, bend: -1 as const}];
  const eyeY = -44;
  return <g>
    {legs.map((leg, i) => <Limb key={i} shoulder={leg.hip} hand={leg.foot} upper={crouch ? 82 : 74} lower={crouch ? 82 : 74}
      bend={leg.bend} width={13} pants={C.jeans}/>)}
    {legs.map((leg, i) => <ellipse key={`p${i}`} cx={leg.foot[0] + (i ? 10 : -10)} cy={leg.foot[1] + 6} rx={24} ry={11}
      fill={C.skinL} stroke={C.ink} strokeWidth={4.5}/>)}
    <CorpoOval id={id} rx={rx} ry={ry} skin={C.skinL} outline={STROKE}>
      <path d="M-170 36 L-54 36 Q0 52 54 36 L170 36 L170 220 L-170 220 Z" fill={C.shirtL}/>
      <path d="M-54 40 Q0 58 54 40" fill="none" stroke="#c4cad6" strokeWidth={9}/>
      <path d="M-170 36 L-54 36 Q0 52 54 36 L170 36" fill="none" stroke={C.ink} strokeWidth={4} strokeLinejoin="round"/>
      <path d="M-60 80 q10 18 6 34 M70 90 q-8 14 -4 28 M-10 96 q6 10 2 20" fill="none" stroke="#b9bfca" strokeWidth={4} strokeLinecap="round"/>
      <path d="M-170 128 Q0 140 170 128 L170 220 L-170 220 Z" fill={C.jeans}/>
      <path d="M-170 128 Q0 140 170 128" fill="none" stroke={C.ink} strokeWidth={4}/>
      {pocket && <path d="M70 136 q14 22 46 20" fill="none" stroke={C.ink} strokeWidth={4} strokeLinecap="round"/>}
    </CorpoOval>
    <Hair points={L_HAIR} fill={C.hairL} strands={[
      {d: 'M-120 -170 Q-96 -140 -90 -112', color: C.hairLHi}, {d: 'M-40 -222 Q-28 -180 -34 -140', color: C.hairLHi},
      {d: 'M40 -226 Q52 -186 44 -150', color: C.hairLHi}, {d: 'M118 -176 Q136 -140 130 -110', color: C.hairLHi},
      {d: 'M150 -96 Q166 -70 160 -40', color: C.hairLHi}]}/>
    {[-48, 48].map((cx) => <Bags key={cx} cx={cx} eyeY={eyeY}/>)}
    <Eye id={`${id}-el`} cx={-48} cy={eyeY} rx={L_EYE.rx} ry={L_EYE.ry} face={face} iris={C.ink} skin={C.skinL} highlight={false} pupilRatio={L_EYE.pupil}/>
    <Eye id={`${id}-er`} cx={48} cy={eyeY} rx={L_EYE.rx} ry={L_EYE.ry} face={face} iris={C.ink} skin={C.skinL} highlight={false} pupilRatio={L_EYE.pupil}/>
    <MouthShape m={face.mouth} sw={5}/>
    {lens && <Lens id={id} lens={lens} face={face} eyeY={eyeY}/>}
    <Limb shoulder={L_SHOULDER.right} hand={rightHand} upper={L_ARM.upper} lower={L_ARM.lower}
      bend={rightBend ?? (lens ? 1 : -1)} fist={{r: 11, fill: C.skinL}} finger={pointing === 'right' ? 30 : 0}/>
    {pocket
      ? <Limb shoulder={L_SHOULDER.left} hand={leftHand} upper={L_ARM.upper} lower={L_ARM.lower} bend={1} fist={null}/>
      : <Limb shoulder={L_SHOULDER.left} hand={leftHand} upper={L_ARM.upper} lower={L_ARM.lower}
        bend={leftBend ?? (thumbAtMouth ? -1 : 1)} fist={{r: 11, fill: C.skinL}} finger={pointing === 'left' ? 30 : 0}/>}
  </g>;
}

const L_EYE = {rx: 28, ry: 28, pupil: 0.5} as const;

// Olheiras: meia-lua escura e dois traços sob cada olho.
function Bags({cx, eyeY}: {cx: number; eyeY: number}) {
  return <g>
    <path d={`M${cx - 27} ${eyeY + 24} Q${cx} ${eyeY + 50} ${cx + 27} ${eyeY + 24} Q${cx} ${eyeY + 38} ${cx - 27} ${eyeY + 24} Z`}
      fill={C.bags} opacity={0.55}/>
    <path d={`M${cx - 26} ${eyeY + 32} Q${cx} ${eyeY + 50} ${cx + 26} ${eyeY + 32}`} fill="none" stroke={C.bags} strokeWidth={7} strokeLinecap="round"/>
    <path d={`M${cx - 18} ${eyeY + 45} Q${cx} ${eyeY + 57} ${cx + 18} ${eyeY + 45}`} fill="none" stroke={C.bags} strokeWidth={4.5} strokeLinecap="round"/>
  </g>;
}

// Lupa no olho (aumenta o olho) ou, com `glass`, longe do rosto: só o vidro, sem olho por trás.
function Lens({id, lens, face, eyeY}: {id: string; lens: {hand: Pt; center: Pt; r: number; glass?: boolean}; face: Face; eyeY: number}) {
  const {center, r, hand} = lens;
  const dx = hand[0] - center[0];
  const dy = hand[1] - center[1];
  const len = Math.hypot(dx, dy);
  const edge: Pt = [center[0] + (dx / len) * r, center[1] + (dy / len) * r];
  const k = 1.45;
  return <g>
    <path d={`M${edge[0]} ${edge[1]} L${hand[0]} ${hand[1]}`} stroke={C.ink} strokeWidth={20} strokeLinecap="round"/>
    <path d={`M${edge[0]} ${edge[1]} L${hand[0]} ${hand[1]}`} stroke={C.wood} strokeWidth={11} strokeLinecap="round"/>
    <defs><clipPath id={`${id}-lens`}><circle cx={center[0]} cy={center[1]} r={r}/></clipPath></defs>
    {!lens.glass && <circle cx={center[0]} cy={center[1]} r={r} fill={C.skinL}/>}
    <g clipPath={`url(#${id}-lens)`}>
      {lens.glass ? <circle cx={center[0]} cy={center[1]} r={r} fill="#bfe3f0" opacity={0.3}/> : <g transform={`translate(${center[0]} ${center[1]}) scale(${k}) translate(${-center[0]} ${-center[1]})`}>
        <Bags cx={-48} eyeY={eyeY}/>
        <Eye id={`${id}-lens-eye`} cx={-48} cy={eyeY} rx={L_EYE.rx} ry={L_EYE.ry} face={face} iris={C.ink} skin={C.skinL} highlight={false} pupilRatio={L_EYE.pupil}/>
      </g>}
      <path d={`M${center[0] - r * 0.6} ${center[1] - r * 0.2} A${r * 0.7} ${r * 0.7} 0 0 1 ${center[0] - r * 0.1} ${center[1] - r * 0.66}`}
        fill="none" stroke="#ffffff" strokeWidth={6} strokeLinecap="round" opacity={0.75}/>
      <circle cx={center[0]} cy={center[1]} r={r} fill="#bfe3f0" opacity={0.16}/>
    </g>
    <circle cx={center[0]} cy={center[1]} r={r} fill="none" stroke={C.ink} strokeWidth={17}/>
    <circle cx={center[0]} cy={center[1]} r={r} fill="none" stroke={C.metal} strokeWidth={8}/>
  </g>;
}

export function PresenterPuppet({id, face}: {id: string; face: Face}) {
  const rx = 120;
  const ry = 150;
  return <g>
    <CorpoOval id={id} rx={rx} ry={ry} skin={C.skinP} outline={5}>
      <path d="M-140 50 Q0 62 140 50 L140 180 L-140 180 Z" fill={C.suitP}/>
      <path d="M-34 52 L34 52 L0 118 Z" fill={C.shirt}/>
      <path d="M-34 52 L-50 80 L-4 124 L0 118 Z" fill="#7b818d"/>
      <path d="M34 52 L50 80 L4 124 L0 118 Z" fill="#7b818d"/>
      <path d="M-11 55 L11 55 L7 68 L-7 68 Z" fill={C.tieP} stroke={C.ink} strokeWidth={3} strokeLinejoin="round"/>
      <path d="M-7 68 L7 68 L15 112 L0 128 L-15 112 Z" fill={C.tieP} stroke={C.ink} strokeWidth={3} strokeLinejoin="round"/>
      <path d="M-140 50 Q0 62 140 50" fill="none" stroke={C.ink} strokeWidth={3.5}/>
      <path d="M-44 86 L-44 104" stroke={C.ink} strokeWidth={3}/>
      <rect x={-52} y={80} width={16} height={9} rx={2} fill="#2a2c31" stroke={C.ink} strokeWidth={2}/>
      <circle cx={-44} cy={77} r={7} fill="#1b1c20" stroke="#6c707a" strokeWidth={2}/>
    </CorpoOval>
    <Hair points={PRESENTER_HAIR} fill={C.hairP} strands={[{d: 'M-60 -150 Q-20 -128 30 -132', color: '#57443a'}]}/>
    <Eye id={`${id}-el`} cx={-40} cy={-28} rx={15} ry={11} face={face} iris="#3a2a22" skin={C.skinP}/>
    <Eye id={`${id}-er`} cx={40} cy={-28} rx={15} ry={11} face={face} iris="#3a2a22" skin={C.skinP}/>
    <Brow cx={-40} cy={-54 + face.browLift} length={36} angle={face.brow[0]} color="#2c211b" width={7}/>
    <Brow cx={40} cy={-54 + face.browLift} length={36} angle={face.brow[1]} color="#2c211b" width={7}/>
    <path d="M2 -12 Q7 -4 2 2" fill="none" stroke="#b98463" strokeWidth={3.5} strokeLinecap="round"/>
    <MouthShape m={face.mouth} sw={5}/>
  </g>;
}
