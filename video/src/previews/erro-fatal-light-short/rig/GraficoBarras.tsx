// rig (genérico): gráfico de barras horizontais no estilo dos planos `chart` do template: título com traço de acento, unidade,
// rótulos à esquerda, valores com vírgula decimal, uma barra em destaque e a fonte no canto. Só desenha os dados que recebe.
import React from 'react';

export const GRAFICO_STYLE = {font: "Inter, 'DejaVu Sans', sans-serif", mono: "'DejaVu Sans Mono', monospace", text: '#EDEDE8',
  muted: '#9AA4B2', bar: '#9aa3b5', accent: '#F2B134', panel: 'rgba(14,17,22,0.72)'} as const;

export function GraficoBarras({x, y, width, title, unit, points, highlight, source, progress, style = GRAFICO_STYLE}: {
  x: number; y: number; width: number; title: string; unit?: string | null; points: {label: string; value: number}[];
  highlight?: string | null; source?: string | null; progress: number; style?: typeof GRAFICO_STYLE;
}) {
  if (progress <= 0) return null;
  const max = Math.max(...points.map((p) => p.value));
  const labelW = width * 0.4;
  const valueW = 76;
  const barMax = width - labelW - valueW - 24;
  const grow = Math.min(1, progress * 1.4);
  const fmt = (v: number) => v.toFixed(1).replace('.', ',');
  return <div style={{position: 'absolute', left: x, top: y, width, opacity: Math.min(1, progress * 2), fontFamily: style.font,
    color: style.text}}>
    {source && <div style={{textAlign: 'right', fontSize: 20, color: style.muted, marginBottom: 26}}>
      <span style={{background: style.panel, padding: '6px 12px', borderRadius: 6}}>Fonte: <span style={{color: '#d8dde5'}}>{source}</span></span>
    </div>}
    <div style={{fontSize: 44, fontWeight: 750, letterSpacing: -0.5}}>{title}</div>
    <div style={{width: 64, height: 5, background: style.accent, margin: '12px 0 14px'}}/>
    {unit && <div style={{fontSize: 25, color: style.muted, marginBottom: 34}}>em {unit}</div>}
    {points.map((p) => {
      const hot = p.label === highlight;
      return <div key={p.label} style={{display: 'flex', alignItems: 'center', height: 58, marginBottom: 14}}>
        <div style={{width: labelW, textAlign: 'right', paddingRight: 14, fontSize: 25, color: hot ? style.text : '#cfd5de',
          fontWeight: hot ? 700 : 500, lineHeight: 1.1}}>{p.label}</div>
        <div style={{width: (p.value / max) * barMax * grow, height: 46, background: hot ? style.accent : style.bar, borderRadius: 3}}/>
        <div style={{width: valueW, paddingLeft: 12, fontFamily: style.mono, fontSize: 26, color: hot ? style.accent : style.text,
          opacity: grow}}>{fmt(p.value)}</div>
      </div>;
    })}
  </div>;
}
