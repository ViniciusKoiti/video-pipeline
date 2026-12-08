// rig (genérico): objetos de cena em traço preto e cor chapada, todos em px locais (posicione com transform). Mortes só
// simbólicas: silhueta que some, linha de batimento que para.
import React from 'react';
import {INK} from './rosto';
import {clamp01} from './matematica';

const W = '#f3f1ea';
const S = 6;

// TV de tubo (700×500, antenas acima, pés abaixo). O conteúdo da tela vai em `children`, em px da tela (506×428).
export const TV_SCREEN = {x: 36, y: 36, w: 506, h: 428} as const;
export function TV({children, color = '#6a5546'}: {children?: React.ReactNode; color?: string}) {
  const {x, y, w, h} = TV_SCREEN;
  return <g>
    <path d="M240 6 L160 -88 M240 6 L302 -94" stroke={INK} strokeWidth={8} strokeLinecap="round"/>
    <circle cx={160} cy={-88} r={10} fill="#aeb5bf" stroke={INK} strokeWidth={4}/>
    <circle cx={302} cy={-94} r={10} fill="#aeb5bf" stroke={INK} strokeWidth={4}/>
    <path d="M202 6 A38 30 0 0 1 278 6 Z" fill="#463830" stroke={INK} strokeWidth={5}/>
    <path d="M68 498 L52 556 M632 498 L648 556" stroke={INK} strokeWidth={14} strokeLinecap="round"/>
    <rect width={700} height={500} rx={46} fill={color} stroke={INK} strokeWidth={7}/>
    <rect x={x - 14} y={y - 14} width={w + 28} height={h + 28} rx={34} fill="#463830"/>
    <rect x={570} y={50} width={104} height={400} rx={16} fill="#5a483c" stroke={INK} strokeWidth={4}/>
    <circle cx={622} cy={120} r={30} fill="#d8cbb7" stroke={INK} strokeWidth={5}/>
    <circle cx={622} cy={210} r={23} fill="#d8cbb7" stroke={INK} strokeWidth={5}/>
    {[0, 1, 2, 3, 4, 5].map((i) => <path key={i} d={`M594 ${290 + i * 20} H650`} stroke={INK} strokeWidth={5} strokeLinecap="round"/>)}
    <svg x={x} y={y} width={w} height={h} overflow="hidden">
      <rect width={w} height={h} rx={26} fill="#20385a"/>
      {children}
      <rect width={w} height={h} fill="url(#scan)" opacity={0.18}/>
    </svg>
    <rect x={x} y={y} width={w} height={h} rx={26} fill="none" stroke={INK} strokeWidth={6}/>
  </g>;
}

// Linha de batimento num monitor (w×h). `t` anda o traço; `flat` (0 a 1) achata a linha até parar.
export function Batimento({w, h, t, flat, color = '#7ee08a', bg = '#0e1a14'}: {w: number; h: number; t: number; flat: number;
  color?: string; bg?: string}) {
  const pts: string[] = [];
  const mid = h / 2;
  for (let i = 0; i <= 120; i++) {
    const x = (i / 120) * w;
    const ph = ((i / 120) * 3 + t) % 1;
    const beat = ph > 0.42 && ph < 0.58 ? Math.sin(((ph - 0.42) / 0.16) * Math.PI * 2) * (ph < 0.5 ? -1 : 0.5) : 0;
    const k = clamp01((x / w - (1 - flat * 1.2)) * 6);
    pts.push(`${x.toFixed(1)},${(mid + beat * h * 0.36 * (1 - Math.max(flat >= 1 ? 1 : 0, k))).toFixed(1)}`);
  }
  return <g>
    <rect width={w} height={h} rx={14} fill={bg} stroke={INK} strokeWidth={S}/>
    <polyline points={pts.join(' ')} fill="none" stroke={color} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round"/>
  </g>;
}

// Notebook aberto com a tela acesa (largura 300).
export function Computador({on = 1}: {on?: number}) {
  return <g>
    <path d="M30 0 H270 L262 170 H38 Z" fill="#2b2f38" stroke={INK} strokeWidth={S} strokeLinejoin="round"/>
    <rect x={50} y={16} width={200} height={136} rx={6} fill={on > 0 ? '#9fd0ff' : '#1a1d24'} opacity={0.35 + 0.65 * on}/>
    {on > 0 && [0, 1, 2, 3].map((i) => <rect key={i} x={66} y={34 + i * 26} width={i % 2 ? 120 : 160} height={10} rx={4} fill="#2a4a78" opacity={on}/>)}
    <path d="M0 176 H300 L282 210 H18 Z" fill="#3b404b" stroke={INK} strokeWidth={S} strokeLinejoin="round"/>
  </g>;
}

// Relógio de parede de raio r; `hours` gira o ponteiro das horas (e o dos minutos, 12 voltas por hora).
export function Relogio({r, hours}: {r: number; hours: number}) {
  const a = (hours / 12) * Math.PI * 2;
  const m = hours * Math.PI * 2;
  return <g>
    <circle r={r} fill={W} stroke={INK} strokeWidth={S}/>
    {Array.from({length: 12}, (_, i) => {
      const t = (i / 12) * Math.PI * 2;
      return <path key={i} d={`M${Math.sin(t) * r * 0.78} ${-Math.cos(t) * r * 0.78} L${Math.sin(t) * r * 0.9} ${-Math.cos(t) * r * 0.9}`}
        stroke={INK} strokeWidth={4} strokeLinecap="round"/>;
    })}
    <path d={`M0 0 L${Math.sin(a) * r * 0.5} ${-Math.cos(a) * r * 0.5}`} stroke={INK} strokeWidth={8} strokeLinecap="round"/>
    <path d={`M0 0 L${Math.sin(m) * r * 0.75} ${-Math.cos(m) * r * 0.75}`} stroke="#c8301f" strokeWidth={4} strokeLinecap="round"/>
    <circle r={6} fill={INK}/>
  </g>;
}

// Rabisco no lugar de um nome escrito (sem letra legível).
const scribble = (x0: number, x1: number, y: number) => {
  const pts: string[] = [];
  for (let x = x0, i = 0; x <= x1; x += 9, i++) pts.push(`${x},${y + (i % 2 ? -7 : 5) + (i % 3) * 2}`);
  return pts.join(' ');
};

// Folha de papel (w×h) com linhas; `filled` (0 a 1) rabisca as linhas em ordem (nomes escritos, sem letra legível).
export function Folha({w, h, lines, filled = 0, dots = null, photo = false, rot = 0}: {w: number; h: number; lines: number;
  filled?: number; dots?: {n: number; hot: number} | null; photo?: boolean; rot?: number}) {
  const gap = (h - 60) / lines;
  return <g transform={`rotate(${rot} ${w / 2} ${h / 2})`}>
    <rect width={w} height={h} rx={6} fill={W} stroke={INK} strokeWidth={S}/>
    {photo && <rect x={22} y={24} width={w * 0.32} height={w * 0.38} rx={4} fill="#cdd3dc" stroke={INK} strokeWidth={4}/>}
    {Array.from({length: lines}, (_, i) => {
      const y = 36 + i * gap;
      const x0 = photo ? w * 0.42 : 26;
      const done = clamp01(filled * lines - i);
      return <g key={i}>
        <path d={`M${x0} ${y} H${w - 24}`} stroke="#d4d0c4" strokeWidth={3}/>
        {done > 0 && <polyline points={scribble(x0 + 4, w - 30, y - 6)} fill="none" stroke={INK} strokeWidth={3.5}
          strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - done}/>}
      </g>;
    })}
    {dots && Array.from({length: dots.n}, (_, i) => {
      const x = 30 + (i / (dots.n - 1)) * (w - 60);
      return <circle key={i} cx={x} cy={h - 34} r={9} fill={i < dots.hot ? '#e0a33a' : '#9aa3b5'} stroke={INK} strokeWidth={3}/>;
    })}
  </g>;
}

// Pasta de caso fechada (w 260), sem texto; um distintivo genérico na capa.
export function Pasta() {
  return <g>
    <path d="M0 20 H90 L110 0 H260 V180 H0 Z" fill="#c9a46a" stroke={INK} strokeWidth={S} strokeLinejoin="round"/>
    <rect x={0} y={40} width={260} height={140} rx={6} fill="#d8b77e" stroke={INK} strokeWidth={S}/>
    <g transform="translate(130 110) scale(0.8)"><Distintivo/></g>
  </g>;
}

// Distintivo genérico (escudo com estrela), sem texto, centrado em 0,0.
export function Distintivo() {
  return <g>
    <path d="M0 -46 L36 -32 Q38 14 0 46 Q-38 14 -36 -32 Z" fill="#e0b84a" stroke={INK} strokeWidth={5} strokeLinejoin="round"/>
    <path d="M0 -20 L6 -6 L21 -6 L9 3 L13 18 L0 9 L-13 18 L-9 3 L-21 -6 L-6 -6 Z" fill="#f6e6a6" stroke={INK} strokeWidth={3}
      strokeLinejoin="round"/>
  </g>;
}

// Ônibus de lado (1400×420): o corpo e as colunas das janelas vão por cima de quem está dentro (`inside`).
export function Onibus({inside}: {inside?: React.ReactNode}) {
  const win = Array.from({length: 6}, (_, i) => 150 + i * 190);
  return <g>
    <rect x={0} y={0} width={1400} height={420} rx={40} fill="#2c3542"/>
    <defs><clipPath id="onibus-janelas"><rect x={60} y={40} width={1280} height={210} rx={18}/></clipPath></defs>
    <rect x={60} y={40} width={1280} height={210} rx={18} fill="#9bb7c9" opacity={0.5}/>
    <g clipPath="url(#onibus-janelas)">{inside}</g>
    <path d="M0 250 H1400 V380 Q1400 420 1360 420 H40 Q0 420 0 380 Z" fill="#4f8a7a" stroke={INK} strokeWidth={S}/>
    {win.map((x) => <rect key={x} x={x - 9} y={40} width={18} height={210} fill="#4f8a7a" stroke={INK} strokeWidth={4}/>)}
    <rect x={0} y={0} width={1400} height={420} rx={40} fill="none" stroke={INK} strokeWidth={7}/>
    <path d="M0 40 H1400" stroke={INK} strokeWidth={5}/>
    {[220, 1180].map((x) => <g key={x}><circle cx={x} cy={420} r={58} fill="#1b1d22" stroke={INK} strokeWidth={S}/>
      <circle cx={x} cy={420} r={22} fill="#aeb5bf" stroke={INK} strokeWidth={4}/></g>)}
  </g>;
}

// Balão de pensamento (elipse com bolinhas até `tail`), conteúdo centrado em 0,0.
export function BalaoPensamento({rx, ry, tail, children}: {rx: number; ry: number; tail: [number, number]; children?: React.ReactNode}) {
  return <g>
    {[0.25, 0.5, 0.75].map((k, i) => <circle key={i} cx={tail[0] * (1 - k)} cy={ry * 0.8 + (tail[1] - ry * 0.8) * (1 - k)}
      r={8 + i * 6} fill={W} stroke={INK} strokeWidth={4}/>)}
    <ellipse rx={rx} ry={ry} fill={W} stroke={INK} strokeWidth={S}/>
    {children}
  </g>;
}

// Grade de silhuetas (presos, agentes). As `gone` primeiras somem (com fração), uma a uma, para cima.
export function Silhuetas({cols, rows, gap, size, gone, color = '#59606e', suit = false}: {cols: number; rows: number; gap: number;
  size: number; gone: number; color?: string; suit?: boolean}) {
  return <g>{Array.from({length: cols * rows}, (_, i) => {
    const x = (i % cols) * gap;
    const y = Math.floor(i / cols) * gap * 1.25;
    const fade = clamp01(gone - i);
    return <g key={i} transform={`translate(${x} ${y - fade * 12})`} opacity={1 - fade}>
      <circle cx={0} cy={-size * 0.62} r={size * 0.32} fill={color} stroke={INK} strokeWidth={3}/>
      <path d={`M${-size * 0.42} ${size * 0.5} Q${-size * 0.42} ${-size * 0.24} 0 ${-size * 0.24} Q${size * 0.42} ${-size * 0.24} ${size * 0.42} ${size * 0.5} Z`}
        fill={color} stroke={INK} strokeWidth={3}/>
      {suit && <path d={`M0 ${-size * 0.22} L${-size * 0.08} ${size * 0.1} L0 ${size * 0.3} L${size * 0.08} ${size * 0.1} Z`} fill="#c8c8c8"/>}
    </g>;
  })}</g>;
}

// Capelo de estudante (ícone), centrado em 0,0.
export function Capelo() {
  return <g>
    <path d="M-60 -6 L0 -34 L60 -6 L0 22 Z" fill="#2b2f38" stroke={INK} strokeWidth={5} strokeLinejoin="round"/>
    <path d="M-34 6 V30 Q0 48 34 30 V6" fill="#3b404b" stroke={INK} strokeWidth={5}/>
    <path d="M44 0 V34" stroke="#e0a33a" strokeWidth={5} strokeLinecap="round"/>
    <circle cx={44} cy={38} r={6} fill="#e0a33a" stroke={INK} strokeWidth={3}/>
  </g>;
}

// Cartão de pessoa num quadro de pistas (silhueta ou rosto passado em `face`), 110×130.
export function Cartao({hot = 0, face}: {hot?: number; face?: React.ReactNode}) {
  return <g>
    <rect width={110} height={130} rx={8} fill={W} stroke={hot > 0 ? '#e0a33a' : INK} strokeWidth={hot > 0 ? 8 : 5}/>
    {face ?? <g transform="translate(55 86)"><Silhuetas cols={1} rows={1} gap={0} size={70} gone={0} color="#8a92a0"/></g>}
  </g>;
}
