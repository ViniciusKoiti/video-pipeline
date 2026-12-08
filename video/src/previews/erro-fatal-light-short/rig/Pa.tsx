// rig (genérico): a pá (cabo de `top` a `blade`, lâmina na ponta) e a pá caindo.
import React from 'react';
import type {Pt} from './matematica';

export const PA_COLORS = {ink: '#0c0d10', wood: '#a06d3c', metal: '#aeb5bf', dirt: '#7a5232'} as const;

export function Lamina({at, from, dirt, colors = PA_COLORS}: {at: Pt; from: Pt; dirt: boolean; colors?: typeof PA_COLORS}) {
  const angle = (Math.atan2(at[1] - from[1], at[0] - from[0]) * 180) / Math.PI - 90;
  return <g transform={`translate(${at[0]} ${at[1]}) rotate(${angle})`}>
    <path d="M-30 -6 L30 -6 L30 34 Q0 70 -30 34 Z" fill={colors.metal} stroke={colors.ink} strokeWidth={6} strokeLinejoin="round"/>
    {dirt && <path d="M-26 0 Q-12 -26 6 -14 Q22 -30 28 2 Z" fill={colors.dirt} stroke={colors.ink} strokeWidth={4}/>}
  </g>;
}

export function Pa({top, blade, dirt = false, colors = PA_COLORS}: {top: Pt; blade: Pt; dirt?: boolean; colors?: typeof PA_COLORS}) {
  return <g>
    <path d={`M${top[0]} ${top[1]} L${blade[0]} ${blade[1]}`} stroke={colors.ink} strokeWidth={17} strokeLinecap="round"/>
    <path d={`M${top[0]} ${top[1]} L${blade[0]} ${blade[1]}`} stroke={colors.wood} strokeWidth={9} strokeLinecap="round"/>
    <Lamina at={blade} from={top} dirt={dirt} colors={colors}/>
  </g>;
}

// Pá solta: parte da pose (top, blade), cai `drop` px com aceleração e gira `spin` graus em torno do meio do cabo.
export function quedaDaPa(top: Pt, blade: Pt, p: number, {drop = 520, spin = 38} = {}) {
  const fall = p * p * drop;
  const mid: Pt = [(top[0] + blade[0]) / 2, (top[1] + blade[1]) / 2];
  const a = (spin * p * Math.PI) / 180;
  const rot = (q: Pt): Pt => {
    const dx = q[0] - mid[0];
    const dy = q[1] - mid[1];
    return [mid[0] + dx * Math.cos(a) - dy * Math.sin(a), mid[1] + fall + dx * Math.sin(a) + dy * Math.cos(a)];
  };
  return {top: rot(top), blade: rot(blade)};
}
