// rig (genérico): escada de mão que desce do alto. `bottom` é onde o pé da escada para; `progress` 0 = fora do quadro,
// 1 = apoiada. `rungs` devolve a posição de cada degrau (para a mão do boneco agarrar).
import React from 'react';
import type {Pt} from './matematica';

export const ESCADA_COLORS = {ink: '#0c0d10', wood: '#b07a45', woodDark: '#7f5531'} as const;
export type LadderGeom = {x: number; bottom: number; length: number; width: number; gap: number; tilt: number};

// Deslocamento vertical da escada no progresso dado (desce com freada no fim).
export const ladderOffset = (g: LadderGeom, progress: number) => -(1 - (1 - (1 - progress) ** 3)) * (g.length + g.bottom + 80);
export function rungs(g: LadderGeom, progress: number): Pt[] {
  const dy = ladderOffset(g, progress);
  const t = Math.tan((g.tilt * Math.PI) / 180);
  const out: Pt[] = [];
  for (let d = g.gap * 0.6; d < g.length; d += g.gap) out.push([g.x - d * t, g.bottom - d + dy]);
  return out;
}

export function Escada({g, progress, colors = ESCADA_COLORS}: {g: LadderGeom; progress: number; colors?: typeof ESCADA_COLORS}) {
  if (progress <= 0) return null;
  const dy = ladderOffset(g, progress);
  const t = Math.tan((g.tilt * Math.PI) / 180);
  const top = (dx: number): Pt => [g.x + dx - g.length * t, g.bottom - g.length + dy];
  const foot = (dx: number): Pt => [g.x + dx, g.bottom + dy];
  const rail = (dx: number) => `M${foot(dx)[0]} ${foot(dx)[1]} L${top(dx)[0]} ${top(dx)[1]}`;
  const half = g.width / 2;
  return <g>
    {rungs(g, progress).map(([x, y], i) => <g key={i}>
      <path d={`M${x - half} ${y} H${x + half}`} stroke={colors.ink} strokeWidth={16} strokeLinecap="round"/>
      <path d={`M${x - half} ${y} H${x + half}`} stroke={colors.woodDark} strokeWidth={8} strokeLinecap="round"/>
    </g>)}
    {[-half, half].map((dx) => <g key={dx}>
      <path d={rail(dx)} stroke={colors.ink} strokeWidth={22} strokeLinecap="round"/>
      <path d={rail(dx)} stroke={colors.wood} strokeWidth={12} strokeLinecap="round"/>
    </g>)}
  </g>;
}
