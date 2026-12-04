// rig (genérico): o corpo oval de um boneco "feijão" (cabeça e tronco numa forma só) e o cabelo como polígono com mechas.
// A roupa vai como filho de <CorpoOval> e fica recortada pela elipse; cores, roupa e cabelo são da pele de cada personagem.
import React from 'react';
import type {Pt} from './matematica';
import {INK, poly} from './rosto';

export function CorpoOval({id, rx, ry, skin, outline = 6, children}: {id: string; rx: number; ry: number; skin: string;
  outline?: number; children?: React.ReactNode}) {
  return <>
    <defs><clipPath id={`${id}-body`}><ellipse cx={0} cy={0} rx={rx} ry={ry}/></clipPath></defs>
    <ellipse cx={0} cy={0} rx={rx} ry={ry} fill={skin}/>
    <g clipPath={`url(#${id}-body)`}>{children}</g>
    <ellipse cx={0} cy={0} rx={rx} ry={ry} fill="none" stroke={INK} strokeWidth={outline}/>
  </>;
}

export function Cabelo({points, fill, strands, outline = 6}: {points: readonly Pt[]; fill: string;
  strands?: {d: string; color: string}[]; outline?: number}) {
  return <g>
    <path d={poly(points)} fill={fill} stroke={INK} strokeWidth={outline} strokeLinejoin="round"/>
    {strands?.map((s, i) => <path key={i} d={s.d} stroke={s.color} strokeWidth={7} strokeLinecap="round" fill="none"/>)}
  </g>;
}
