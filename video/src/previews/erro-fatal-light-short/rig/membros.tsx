// rig (genérico): braço ou perna de dois ossos (solveLimb/limbPath do motion-kit) em traço fino, mão redonda e dedo.
import React from 'react';
import {limbPath, solveLimb} from '@viniciuskoitin/motion-kit/styles';
import type {Pt} from './matematica';
import {INK} from './rosto';

// Braço ou perna: dois ossos do kit (solveLimb/limbPath), em traço preto fino; a mão é uma bolinha.
export function Limb({shoulder, hand, upper, lower, bend = 1, width = 7, color = INK, fist, pants, finger = 0}: {
  shoulder: Pt; hand: Pt; upper: number; lower: number; bend?: 1 | -1; width?: number; color?: string;
  fist?: {r: number; fill: string} | null; pants?: string; finger?: number;
}) {
  const limb = solveLimb({x: shoulder[0], y: shoulder[1]}, {x: hand[0], y: hand[1]}, upper, lower, bend);
  const d = limbPath(limb, 0.4);
  return <g>
    {pants ? <>
      <path d={d} stroke={INK} strokeWidth={width + 9} fill="none" strokeLinecap="round" strokeLinejoin="round"/>
      <path d={d} stroke={pants} strokeWidth={width + 1} fill="none" strokeLinecap="round" strokeLinejoin="round"/>
    </> : <path d={d} stroke={color} strokeWidth={width} fill="none" strokeLinecap="round" strokeLinejoin="round"/>}
    {fist && finger > 0 && <Finger limb={limb} length={finger} fill={fist.fill}/>}
    {fist && <circle cx={limb.hand.x} cy={limb.hand.y} r={fist.r} fill={fist.fill} stroke={INK} strokeWidth={4.5}/>}
  </g>;
}

// Dedo indicador: segue a direção do antebraço (cotovelo → mão).
function Finger({limb, length, fill}: {limb: {elbow: {x: number; y: number}; hand: {x: number; y: number}}; length: number;
  fill: string}) {
  const dx = limb.hand.x - limb.elbow.x;
  const dy = limb.hand.y - limb.elbow.y;
  const k = length / Math.max(1e-6, Math.hypot(dx, dy));
  const d = `M${limb.hand.x} ${limb.hand.y} L${limb.hand.x + dx * k} ${limb.hand.y + dy * k}`;
  return <g>
    <path d={d} stroke={INK} strokeWidth={13} strokeLinecap="round"/>
    <path d={d} stroke={fill} strokeWidth={5} strokeLinecap="round"/>
  </g>;
}

export const handOf = (shoulder: Pt, hand: Pt, upper: number, lower: number, bend: 1 | -1 = 1): Pt => {
  const limb = solveLimb({x: shoulder[0], y: shoulder[1]}, {x: hand[0], y: hand[1]}, upper, lower, bend);
  return [limb.hand.x, limb.hand.y];
};

