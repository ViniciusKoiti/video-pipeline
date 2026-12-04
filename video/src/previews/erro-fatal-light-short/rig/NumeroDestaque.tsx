// rig (genérico): número em destaque no estilo dos planos `number` do template: valor grande, traço de acento, rótulo e fonte.
import React from 'react';
import {GRAFICO_STYLE} from './GraficoBarras';

export function NumeroDestaque({x, y, width, value, label, source, progress, style = GRAFICO_STYLE}: {x: number; y: number;
  width: number; value: string; label?: string | null; source?: string | null; progress: number; style?: typeof GRAFICO_STYLE}) {
  if (progress <= 0) return null;
  return <div style={{position: 'absolute', left: x, top: y, width, transform: `translateY(calc(-50% + ${(1 - progress) * 24}px))`,
    opacity: progress, fontFamily: style.font, color: style.text, background: style.panel, borderRadius: 14, padding: '30px 38px'}}>
    <div style={{fontSize: 112, fontWeight: 800, letterSpacing: -2, lineHeight: 1}}>{value}</div>
    <div style={{width: 64, height: 5, background: style.accent, margin: '18px 0 16px'}}/>
    {label && <div style={{fontSize: 28, color: style.muted, lineHeight: 1.25}}>{label}</div>}
    {source && <div style={{fontSize: 17, color: style.muted, marginTop: 18, lineHeight: 1.3}}>Fonte: <span style={{color: '#d8dde5'}}>{source}</span></div>}
  </div>;
}
