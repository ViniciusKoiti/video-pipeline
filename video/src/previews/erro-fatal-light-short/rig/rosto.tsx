// rig (genérico, candidato ao motion-kit): rosto paramétrico de boneco. Tudo é número (sobrancelha, pálpebras, olho,
// pupila, olhar, boca), então uma expressão vira outra por interpolação. As expressões de cada personagem ficam na pele.
import React from 'react';
import {mix, mixPt} from './matematica';
import type {Pt} from './matematica';

export const INK = '#0c0d10';
export const WHITE = '#f6f3ec';

// Rosto paramétrico dos bonecos: tudo é número, então uma expressão vira outra por interpolação, sem troca de desenho.
export type Mouth = {lx: number; ly: number; rx: number; ry: number; curve: number; open: number};
export type Face = {
  brow: readonly [number, number]; // graus; + = ponta de dentro desce (raiva)
  browLift: number; // + = sobrancelha mais baixa
  lid: number; // pálpebra de cima, 0 aberta a 1 fechada
  slant: number; // pálpebra inclinada para dentro (olho cerrado de raiva)
  lower: number; // pálpebra de baixo
  wide: number; // escala do olho (choque > 1)
  pupil: number; // escala da pupila
  look: Pt;
  mouth: Mouth;
};

export const mixFace = (a: Face, b: Face, p: number): Face => ({
  brow: [mix(a.brow[0], b.brow[0], p), mix(a.brow[1], b.brow[1], p)],
  browLift: mix(a.browLift, b.browLift, p), lid: mix(a.lid, b.lid, p), slant: mix(a.slant, b.slant, p),
  lower: mix(a.lower, b.lower, p), wide: mix(a.wide, b.wide, p), pupil: mix(a.pupil, b.pupil, p),
  look: mixPt(a.look, b.look, p),
  mouth: {lx: mix(a.mouth.lx, b.mouth.lx, p), ly: mix(a.mouth.ly, b.mouth.ly, p), rx: mix(a.mouth.rx, b.mouth.rx, p),
    ry: mix(a.mouth.ry, b.mouth.ry, p), curve: mix(a.mouth.curve, b.mouth.curve, p), open: mix(a.mouth.open, b.mouth.open, p)},
});

type EyeProps = {cx: number; cy: number; rx: number; ry: number; face: Face; iris: string; skin: string; id: string;
  highlight?: boolean; pupilRatio?: number; sw?: number};

export function Eye({cx, cy, rx, ry, face, iris, skin, id, highlight = true, pupilRatio = 0.62, sw = 5}: EyeProps) {
  const w = rx * face.wide;
  const h = ry * face.wide;
  const pr = Math.min(w, h) * pupilRatio * face.pupil;
  const px = cx + face.look[0] * Math.max(0, w - pr) * 0.7;
  const py = cy + face.look[1] * Math.max(0, h - pr) * 0.6;
  const innerRight = cx < 0;
  const base = cy - h + 2 * h * face.lid;
  const inner = base + face.slant * h;
  const outer = base - face.slant * h * 0.35;
  const yl = innerRight ? outer : inner;
  const yr = innerRight ? inner : outer;
  const bottom = cy + h - 2 * h * face.lower;
  const pad = sw / 2 + 1.5;
  return <g>
    <defs>
      <clipPath id={`${id}-in`}><ellipse cx={cx} cy={cy} rx={w} ry={h}/></clipPath>
      <clipPath id={`${id}-out`}><ellipse cx={cx} cy={cy} rx={w + pad} ry={h + pad}/></clipPath>
    </defs>
    <ellipse cx={cx} cy={cy} rx={w} ry={h} fill={WHITE} stroke={INK} strokeWidth={sw}/>
    <g clipPath={`url(#${id}-in)`}>
      <circle cx={px} cy={py} r={pr} fill={iris}/>
      {iris !== INK && <circle cx={px} cy={py} r={pr * 0.5} fill={INK}/>}
      {highlight && <circle cx={px - pr * 0.35} cy={py - pr * 0.38} r={Math.max(1.5, pr * 0.24)} fill={WHITE}/>}
    </g>
    <g clipPath={`url(#${id}-out)`}>
      {face.lid > 0.01 && <path d={`M${cx - w - 9} ${cy - h - 14} H${cx + w + 9} V${yr} L${cx - w - 9} ${yl} Z`} fill={skin}/>}
      {face.lower > 0.01 && <path d={`M${cx - w - 9} ${cy + h + 14} H${cx + w + 9} V${bottom} H${cx - w - 9} Z`} fill={skin}/>}
      {face.lid > 0.01 && <path d={`M${cx - w - 9} ${yl} L${cx + w + 9} ${yr}`} stroke={INK} strokeWidth={sw} strokeLinecap="round"/>}
      {face.lower > 0.01 && <path d={`M${cx - w - 9} ${bottom} H${cx + w + 9}`} stroke={INK} strokeWidth={sw * 0.8}/>}
    </g>
  </g>;
}

export function Brow({cx, cy, length, angle, color, width = 9}: {cx: number; cy: number; length: number; angle: number;
  color: string; width?: number}) {
  const side = cx < 0 ? 1 : -1;
  return <path d={`M${cx - length / 2} ${cy} L${cx + length / 2} ${cy}`} stroke={color} strokeWidth={width}
    strokeLinecap="round" transform={`rotate(${side * angle} ${cx} ${cy})`}/>;
}

export function MouthShape({m, dx = 0, dy = 0, sw = 6}: {m: Mouth; dx?: number; dy?: number; sw?: number}) {
  const mx = (m.lx + m.rx) / 2 + dx;
  const my = (m.ly + m.ry) / 2 + dy;
  const upper = my + m.curve;
  const lower = upper + m.open * 2;
  const d = `M${m.lx + dx} ${m.ly + dy} Q${mx} ${upper} ${m.rx + dx} ${m.ry + dy} Q${mx} ${lower} ${m.lx + dx} ${m.ly + dy} Z`;
  return <path d={d} fill={m.open > 0.5 ? '#5b1f22' : 'none'} stroke={INK} strokeWidth={sw} strokeLinejoin="round"
    strokeLinecap="round"/>;
}

export const poly = (points: readonly Pt[]) => `M${points.map((p) => `${p[0]} ${p[1]}`).join(' L')} Z`;
