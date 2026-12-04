// rig (genérico): buraco visto de cima e de lado (três quartos), com chão oval, parede do fundo, monte de terra e a borda da
// frente que esconde o que está lá dentro. Quem fica no buraco vai dentro de <Ocupante>, recortado pela borda.
// `wall` (0 a 1) é quanto da parede do fundo aparece: 0 = faixa curta (buraco raso), 1 = parede alta (buraco fundo).
import React from 'react';
import {mix} from './matematica';
import type {Pt} from './matematica';

export type HoleGeom = {
  cx: number; cy: number; rx: number; ry: number; // boca do buraco
  ground: {rx: number; ry: number; dy: number}; // chão oval em volta
  pile: {x: number; y: number; k: number} | null; // monte de terra: ponto de apoio à esquerda e escala
  wall: number;
  width: number; // largura do quadro, para o recorte do ocupante
};
export const HOLE_COLORS = {ink: '#0c0d10', dirt: '#7a5232', dirtDark: '#53361f', hole: '#1d140d'} as const;
type Colors = typeof HOLE_COLORS;

// Recorte do ocupante: tudo acima da linha da boca e, abaixo dela, só o que cai dentro da metade da frente da elipse.
export const holeClip = (g: HoleGeom) =>
  `M${-g.width} ${-g.width} H${2 * g.width} V${g.cy} H${g.cx + g.rx} A${g.rx} ${g.ry} 0 0 1 ${g.cx - g.rx} ${g.cy} H${-g.width} Z`;
// Borda de baixo da boca (a frente) no x dado.
export const lipAt = (g: HoleGeom, x: number) => g.cy + g.ry * Math.sqrt(Math.max(0, 1 - ((x - g.cx) / g.rx) ** 2));
// Linha de baixo da parede do fundo, no centro.
const wallInner = (g: HoleGeom) => mix(g.cy - g.ry * 0.55, g.cy + g.ry * 0.6, g.wall);
export const pileTop = (g: HoleGeom): Pt => (g.pile ? [g.pile.x + 56 * g.pile.k, g.pile.y - 84 * g.pile.k] : [g.cx + g.rx, g.cy]);
// Onde os torrões caem: em cima do monte.
export const pileTarget = (g: HoleGeom, i: number): Pt =>
  g.pile ? [g.pile.x + (38 + i * 14) * g.pile.k, g.pile.y - 70 * g.pile.k] : [g.cx + g.rx * 1.2, g.cy];

// Chão, boca escura, parede do fundo (com o que estiver pintado nela) e monte. Vai antes do ocupante.
export function BuracoFundo({g, colors = HOLE_COLORS, onWall = null, id}: {g: HoleGeom; colors?: Colors;
  onWall?: React.ReactNode; id: string}) {
  const {cx, cy, rx, ry} = g;
  const inner = wallInner(g);
  const wallPath = inner <= cy
    ? `M${cx - rx} ${cy} A${rx} ${ry} 0 0 1 ${cx + rx} ${cy} A${rx} ${cy - inner} 0 0 0 ${cx - rx} ${cy} Z`
    : `M${cx - rx} ${cy} A${rx} ${ry} 0 0 1 ${cx + rx} ${cy} A${rx} ${inner - cy} 0 0 1 ${cx - rx} ${cy} Z`;
  const sx = g.ground.rx / 392;
  const sy = g.ground.ry / 124;
  const scuffs: [number, number, string][] = [[-344, 40, 'q30 -8 50 6'], [240, 90, 'q26 -10 48 2'], [-240, 104, 'q24 -6 40 4'],
    [70, 112, 'q20 -6 34 2']];
  const k = g.pile?.k ?? 1;
  return <>
    <ellipse cx={cx} cy={cy + g.ground.dy} rx={g.ground.rx} ry={g.ground.ry} fill={colors.dirt} stroke={colors.ink} strokeWidth={6}/>
    <path d={scuffs.map(([ox, oy, q]) => `M${cx + ox * sx} ${cy + oy * sy} ${q}`).join(' ')} stroke={colors.dirtDark}
      strokeWidth={5} fill="none" strokeLinecap="round"/>
    <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill={colors.hole} stroke={colors.ink} strokeWidth={6}/>
    <path d={wallPath} fill={colors.dirtDark}/>
    {onWall && <>
      <defs><clipPath id={`${id}-parede`}><path d={wallPath}/></clipPath></defs>
      <g clipPath={`url(#${id}-parede)`}>{onWall}</g>
    </>}
    {g.pile && <path d={`M${g.pile.x} ${g.pile.y} q${16 * k} ${-64 * k} ${56 * k} ${-84 * k} q${38 * k} ${14 * k} ${54 * k} ${88 * k}
      q${-58 * k} ${14 * k} ${-110 * k} ${-4 * k} Z`} fill={colors.dirt} stroke={colors.ink} strokeWidth={6} strokeLinejoin="round"/>}
  </>;
}

export function Ocupante({g, id, children}: {g: HoleGeom; id: string; children: React.ReactNode}) {
  return <>
    <defs><clipPath id={`${id}-ocupante`}><path d={holeClip(g)}/></clipPath></defs>
    <g clipPath={`url(#${id}-ocupante)`}>{children}</g>
  </>;
}

// A borda da frente, desenhada por cima do ocupante.
export function BuracoFrente({g, colors = HOLE_COLORS}: {g: HoleGeom; colors?: Colors}) {
  const d = `M${g.cx + g.rx} ${g.cy} A${g.rx} ${g.ry} 0 0 1 ${g.cx - g.rx} ${g.cy}`;
  return <>
    <path d={d} fill="none" stroke={colors.ink} strokeWidth={20}/>
    <path d={d} fill="none" stroke={colors.dirt} strokeWidth={10}/>
  </>;
}

// Torrões em arco, do ponto de saída (preso à boca do buraco) até o monte.
export function Torroes({g, from, throws, colors = HOLE_COLORS}: {g: HoleGeom; from: Pt;
  throws: {cycle: number; u: number}[]; colors?: Colors}) {
  const fy = Math.min(from[1], g.cy - 30);
  return <>{throws.flatMap(({cycle, u}) => [0, 1, 2, 3].map((i) => {
    const [tx, ty] = pileTarget(g, i);
    const x = mix(from[0], tx, u) + i * 6;
    const y = mix(fy, ty, u) - Math.sin(Math.PI * u) * (120 + i * 14);
    return <ellipse key={`${cycle}-${i}`} cx={x} cy={y} rx={11 - i} ry={8 - i * 0.6} fill={colors.dirt} stroke={colors.ink} strokeWidth={3}/>;
  }))}</>;
}
