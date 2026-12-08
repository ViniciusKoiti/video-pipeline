// Filtros e máscaras das cenas do Short (contorno claro, estática da TV, linhas da tela e o degradê do close), em
// coordenadas do quadro vertical. O longo inclui os mesmos para reaproveitar as cenas.
import React from 'react';
import {C, CLOSE, HEIGHT, WIDTH} from './timing';

export function ShortDefs({frame}: {frame: number}) {
  return <>
    <filter id="rim" x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
      <feMorphology in="SourceAlpha" operator="dilate" radius={4} result="grow"/>
      <feFlood floodColor={C.rim} result="color"/>
      <feComposite in="color" in2="grow" operator="in" result="halo"/>
      <feMerge><feMergeNode in="halo"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="static" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.95 0.3" numOctaves={2} seed={frame % 97}/>
      <feColorMatrix type="matrix" values="3.2 0 0 0 -1.1  3.2 0 0 0 -1.1  3.2 0 0 0 -1.1  0 0 0 0 1"/>
    </filter>
    <pattern id="scan" width={6} height={6} patternUnits="userSpaceOnUse">
      <rect width={6} height={2} fill="#000000"/>
    </pattern>
    <linearGradient id="close-grad" x1="0" y1="0" x2="0" y2={HEIGHT} gradientUnits="userSpaceOnUse">
      <stop offset={CLOSE.fadeFrom / HEIGHT} stopColor="#fff" stopOpacity={1}/>
      <stop offset={CLOSE.fadeTo / HEIGHT} stopColor="#fff" stopOpacity={0}/>
    </linearGradient>
    <mask id="close-fade" maskUnits="userSpaceOnUse" x={0} y={0} width={WIDTH} height={HEIGHT}>
      <rect width={WIDTH} height={HEIGHT} fill="url(#close-grad)"/>
    </mask>
  </>;
}
