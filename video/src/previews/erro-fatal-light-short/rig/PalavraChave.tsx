// rig (genérico): palavra-chave na tela, no estilo dos planos `keyword` do template (Inter forte, uma palavra em destaque
// sublinhada na cor de acento). Quebra em linhas pela largura da caixa; entra subindo e aparecendo (`progress`).
import React from 'react';

export const PALAVRA_STYLE = {font: "Inter, 'DejaVu Sans', sans-serif", text: '#EDEDE8', accent: '#F2B134'} as const;

export function PalavraChave({x, y, width, text, highlight, size = 92, progress, style = PALAVRA_STYLE}: {
  x: number; y: number; width: number; text: string; highlight?: string | null; size?: number; progress: number;
  style?: typeof PALAVRA_STYLE;
}) {
  if (progress <= 0) return null;
  const parts = highlight && text.includes(highlight) ? text.split(highlight) : [text];
  return <div style={{position: 'absolute', left: x, top: y, width, transform: `translateY(calc(-50% + ${(1 - progress) * 24}px))`,
    opacity: progress, textAlign: 'center', fontFamily: style.font, fontWeight: 800, fontSize: size, lineHeight: 1.12,
    letterSpacing: -size * 0.02, color: style.text, textShadow: '0 4px 18px rgba(0,0,0,0.45)'}}>
    {parts.length === 1 ? text : <>
      {parts[0]}
      <span style={{color: style.accent, textDecoration: 'underline', textDecorationThickness: size * 0.06,
        textUnderlineOffset: size * 0.12}}>{highlight}</span>
      {parts.slice(1).join(highlight ?? '')}
    </>}
  </div>;
}
