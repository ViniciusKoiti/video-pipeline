// rig (genérico): risco de giz numa parede, com rótulo. O traço se desenha da esquerda para a direita (`progress`) e o
// rótulo aparece depois (`label`), como se alguém marcasse um limite.
import React from 'react';

export const GIZ_COLOR = '#f1efe6';

export function RiscoGiz({x0, x1, y, progress, label, labelProgress, size = 40, color = GIZ_COLOR}: {
  x0: number; x1: number; y: number; progress: number; label: string; labelProgress: number; size?: number; color?: string;
}) {
  if (progress <= 0) return null;
  // Traço levemente torto e com as pontas em gancho, como giz na mão.
  const w = x1 - x0;
  const d = `M${x0} ${y - 14} L${x0 + 6} ${y} Q${x0 + w * 0.3} ${y + 5} ${x0 + w * 0.55} ${y - 2} T${x1 - 6} ${y + 1} L${x1} ${y - 15}`;
  return <g>
    <path d={d} fill="none" stroke={color} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1}
      strokeDasharray="1" strokeDashoffset={1 - progress} opacity={0.95}/>
    <path d={d} fill="none" stroke="#ffffff" strokeWidth={3} strokeLinecap="round" strokeDasharray="0.02 0.03" pathLength={1}
      opacity={0.35 * progress}/>
    {labelProgress > 0 && <text x={(x0 + x1) / 2} y={y - 24} textAnchor="middle" fill={color} fontFamily="Inter" fontWeight={800}
      fontSize={size} letterSpacing={2} opacity={labelProgress} transform={`rotate(-2 ${(x0 + x1) / 2} ${y - 24})`}>{label}</text>}
  </g>;
}
