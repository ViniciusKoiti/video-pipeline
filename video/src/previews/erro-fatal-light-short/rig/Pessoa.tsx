// rig (genérico): pessoa comum em boneco "feijão", com cabelo, roupa e acessório por parâmetro. Serve para papéis sem
// rosto conhecido (a namorada, o criminoso, o agente, a ex-agente). Mesmo esqueleto e rosto dos outros bonecos.
import React from 'react';
import type {Pt} from './matematica';
import {Brow, Eye, INK, MouthShape} from './rosto';
import type {Face} from './rosto';
import {Limb} from './membros';
import {Cabelo, CorpoOval} from './Feijao';
import {Distintivo} from './Objetos';

export type PessoaPele = {
  skin: string; hair: 'curto' | 'longo' | 'bone'; hairColor: string; top: string; bottom: string;
  tie?: string | null; collar?: boolean; cap?: string | null;
};
const RX = 138;
const RY = 178;
const HAIR: Record<'curto' | 'longo', Pt[]> = {
  curto: [[-146, -26], [-152, -108], [-114, -168], [-52, -196], [18, -200], [90, -182], [140, -132], [152, -62], [146, -26],
    [124, -84], [46, -108], [-24, -96], [-104, -94], [-128, -38]],
  longo: [[-150, 70], [-162, -60], [-140, -160], [-70, -206], [20, -210], [100, -188], [150, -130], [164, -40], [154, 70],
    [126, 46], [124, -70], [60, -122], [0, -110], [-62, -120], [-122, -70], [-126, 46]],
};
export const PESSOA_SHOULDER = {right: [-132, 50] as Pt, left: [132, 50] as Pt};
export const PESSOA_ARM = {upper: 100, lower: 96};

export function Pessoa({id, pele, face, rightHand = [-170, 220], leftHand = [170, 220], legs = true, badge = null, sitting = false,
  held = null}: {
  id: string; pele: PessoaPele; face: Face; rightHand?: Pt; leftHand?: Pt; legs?: boolean; badge?: Pt | null; sitting?: boolean;
  held?: React.ReactNode;
}) {
  const feet: [Pt, Pt] = sitting ? [[-90, 250], [90, 250]] : [[-58, 312], [58, 312]];
  return <g>
    {legs && <>
      <Limb shoulder={[-46, 166]} hand={feet[0]} upper={sitting ? 70 : 74} lower={sitting ? 70 : 74} bend={sitting ? -1 : 1} width={11}
        pants={pele.bottom}/>
      <Limb shoulder={[46, 166]} hand={feet[1]} upper={sitting ? 70 : 74} lower={sitting ? 70 : 74} bend={sitting ? 1 : -1} width={11}
        pants={pele.bottom}/>
      <ellipse cx={feet[0][0] - 12} cy={feet[0][1] + 8} rx={28} ry={12} fill={INK}/>
      <ellipse cx={feet[1][0] + 12} cy={feet[1][1] + 8} rx={28} ry={12} fill={INK}/>
    </>}
    <CorpoOval id={id} rx={RX} ry={RY} skin={pele.skin}>
      <path d="M-170 34 Q0 48 170 34 L170 220 L-170 220 Z" fill={pele.top}/>
      {pele.collar && <path d="M-40 36 L40 36 L0 104 Z" fill="#f3f1ea"/>}
      {pele.tie && <path d="M-9 40 L9 40 L16 104 L0 120 L-16 104 Z" fill={pele.tie} stroke={INK} strokeWidth={3.5} strokeLinejoin="round"/>}
      <path d="M-170 34 Q0 48 170 34" fill="none" stroke={INK} strokeWidth={4}/>
    </CorpoOval>
    {pele.hair !== 'bone' && <Cabelo points={HAIR[pele.hair]} fill={pele.hairColor}/>}
    {pele.hair === 'bone' && <g>
      <path d="M-146 -40 Q-150 -190 0 -200 Q150 -190 146 -40 Z" fill={pele.cap ?? '#2b2f38'} stroke={INK} strokeWidth={6} strokeLinejoin="round"/>
      <path d="M-20 -60 Q90 -78 196 -46 Q120 -26 -20 -40 Z" fill={pele.cap ?? '#2b2f38'} stroke={INK} strokeWidth={6} strokeLinejoin="round"/>
    </g>}
    <Eye id={`${id}-el`} cx={-46} cy={-30} rx={20} ry={15} face={face} iris="#3a2a22" skin={pele.skin}/>
    <Eye id={`${id}-er`} cx={46} cy={-30} rx={20} ry={15} face={face} iris="#3a2a22" skin={pele.skin}/>
    <Brow cx={-46} cy={-30 - 15 * face.wide - 16 + face.browLift} length={44} angle={face.brow[0]} color="#2c211b" width={8}/>
    <Brow cx={46} cy={-30 - 15 * face.wide - 16 + face.browLift} length={44} angle={face.brow[1]} color="#2c211b" width={8}/>
    <MouthShape m={face.mouth} sw={5}/>
    {held}
    <Limb shoulder={PESSOA_SHOULDER.left} hand={leftHand} upper={PESSOA_ARM.upper} lower={PESSOA_ARM.lower} bend={-1}
      fist={{r: 11, fill: pele.skin}}/>
    <Limb shoulder={PESSOA_SHOULDER.right} hand={rightHand} upper={PESSOA_ARM.upper} lower={PESSOA_ARM.lower} bend={1}
      fist={{r: 11, fill: pele.skin}}/>
    {badge && <g transform={`translate(${badge[0]} ${badge[1] - 40}) scale(0.9)`}><Distintivo/></g>}
  </g>;
}

// Rostos de uso geral para as pessoas comuns.
export const ROSTO: Record<'neutro' | 'fala' | 'serio' | 'medo', Face> = {
  neutro: {brow: [0, 0], browLift: 0, lid: 0.1, slant: 0, lower: 0, wide: 1, pupil: 1, look: [0, 0.1],
    mouth: {lx: -14, ly: 30, rx: 14, ry: 30, curve: 2, open: 0}},
  fala: {brow: [6, 6], browLift: 0, lid: 0.08, slant: 0, lower: 0, wide: 1, pupil: 1, look: [0, 0],
    mouth: {lx: -14, ly: 28, rx: 14, ry: 28, curve: -4, open: 10}},
  serio: {brow: [16, 16], browLift: 4, lid: 0.25, slant: 0.2, lower: 0.1, wide: 1, pupil: 1, look: [0, 0],
    mouth: {lx: -16, ly: 32, rx: 16, ry: 32, curve: -5, open: 0}},
  medo: {brow: [-14, -14], browLift: -10, lid: 0, slant: 0, lower: 0, wide: 1.2, pupil: 0.6, look: [0, 0],
    mouth: {lx: -10, ly: 30, rx: 10, ry: 30, curve: -6, open: 10}},
};
