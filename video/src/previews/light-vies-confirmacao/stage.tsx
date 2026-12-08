import React from 'react';
import {InkFigure} from '@viniciuskoitin/motion-kit/styles';
import {useCurrentFrame} from 'remotion';
import {ACTOR, C, NOTEBOOK, WRITING, directionAt, penPoint, ramp} from './timing';

export function Actor({x = ACTOR.x, y = ACTOR.y, size = ACTOR.scale, expression, label = true}: {
  x?: number; y?: number; size?: number; expression?: 'happy' | 'angry' | 'surprised'; label?: boolean;
}) {
  const state = directionAt(useCurrentFrame());
  return <div style={{position: 'absolute', left: x, top: y}}>
    <InkFigure instant size={size} expression={expression ?? state.expression} look={state.look}
      arms={{right: {hand: state.hand, bend: -1}}} color={C.ink} bodyColor="#DEA68A" eyeColor="#FFFDF7"
      fillOffset={[3, 2]} strokeWidth={5.5} limbFps={null} shadow={false} seed={12}/>
    {label && <div style={{position: 'absolute', left: 200 * size - 50, top: 5 * size, width: 100,
      textAlign: 'center', fontSize: 15, letterSpacing: 4, color: C.red, fontWeight: 750}}>LIGHT</div>}
  </div>;
}

export function Notebook() {
  const state = directionAt(useCurrentFrame());
  const {x, y, width, height} = NOTEBOOK;
  const writing = WRITING.map((p) => penPoint(p));
  const pen = penPoint(state.hand);
  return <>
    <svg width={1280} height={720} style={{position: 'absolute', inset: 0}}>
      <path d="M421 549 L646 549 L668 561 L409 561 Z" fill="#D7CCBC"/>
      <path d="M429 562 L429 611 M649 562 L649 611" stroke="#BDB4A6" strokeWidth={5}/>
      <rect x={x - 7} y={y - 4} width={width + 14} height={height + 12} rx={6} fill="#303338"/>
      <rect x={x} y={y} width={width} height={height} rx={2} fill="#FFFCF5"/>
      <path d={`M${x + 15} ${y} V${y + height}`} stroke="#BEB6A7" strokeWidth={2}/>
      {[0, 1, 2, 3].map((i) => <line key={i} x1={x + 29} x2={x + width - 15}
        y1={y + 18 + i * 18} y2={y + 18 + i * 18} stroke="#E4DED1"/>)}
      <polyline points={writing.map((p) => `${p.x},${p.y}`).join(' ')} fill="none" stroke={C.ink}
        strokeWidth={3.3} strokeLinecap="round" strokeLinejoin="round" pathLength={1}
        strokeDasharray="1" strokeDashoffset={1 - state.write}/>
      {state.penVisible && <path d={`M${pen.x - 10} ${pen.y - 28} L${pen.x} ${pen.y}`}
        stroke={C.ink} strokeWidth={5} strokeLinecap="round"/>}
    </svg>
    <div style={{position: 'absolute', left: 480, top: 569, fontSize: 11, letterSpacing: 3, color: C.muted}}>O CADERNO</div>
  </>;
}

export function Television() {
  const frame = useCurrentFrame();
  const state = directionAt(frame);
  const enter = ramp(frame, 108, 143);
  return <div style={{position: 'absolute', left: 752, top: 254, width: 360, height: 290,
    transform: `perspective(1000px) rotateY(${-10 + 5 * enter}deg) translateY(${(1 - enter) * 25}px)`,
    transformOrigin: '50% 75%'}}>
    <div style={{position: 'absolute', left: 17, top: 258, width: 340, height: 28,
      borderRadius: '50%', background: '#332B251C', filter: 'blur(9px)'}}/>
    <div style={{position: 'absolute', left: 160, top: 220, width: 28, height: 58, background: '#4C555B'}}/>
    <div style={{position: 'absolute', left: 104, top: 270, width: 145, height: 9, borderRadius: 4, background: '#39434B'}}/>
    <div style={{position: 'absolute', inset: '0 0 48px 0', borderRadius: 17, background: '#4A535C',
      boxShadow: '12px 10px 0 #2C353D, 20px 22px 30px #302B2522', border: '3px solid #5E6870'}}/>
    <div style={{position: 'absolute', left: 16, top: 16, width: 326, height: 207, overflow: 'hidden',
      borderRadius: 8, background: state.signalLost > 0 ? '#192227' : '#253B44'}}>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse, #7097A040, transparent 75%)'}}/>
      <div style={{position: 'absolute', left: 17, top: 12, fontSize: 10, fontWeight: 650, letterSpacing: 2, color: '#C9DDDE', opacity: state.tv * (1 - state.signalLost)}}>TRANSMISSÃO LOCAL</div>
      <div style={{position: 'absolute', left: 113, top: 31, opacity: state.tv * (1 - state.signalLost)}}>
        <InkFigure instant size={0.23} expression="neutral" look={[-0.5, 0]} color="#172B34"
          bodyColor="#C6DBD8" strokeWidth={2} fillOffset={[0, 0]} shadow={false}/>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 21, textAlign: 'center', color: '#E0ECE8',
        fontSize: 14, fontWeight: 700, letterSpacing: 1, opacity: state.tv * (1 - state.signalLost)}}>LIND L. TAILOR</div>
      <div style={{position: 'absolute', inset: 0, opacity: state.tv * (1 - state.signalLost) * 0.18,
        background: 'repeating-linear-gradient(0deg, transparent 0 3px, #C7E4EA 3px 4px)'}}/>
      <div style={{position: 'absolute', left: 22, right: 22, top: 100, height: 2, background: '#A5C7D1',
        opacity: state.signalLost}}/>
    </div>
    <div style={{position: 'absolute', right: 8, top: 230, width: 5, height: 5, borderRadius: '50%',
      background: state.signalLost ? C.red : '#A7BD9A'}}/>
    <div style={{position: 'absolute', top: 305, width: 360, textAlign: 'center', fontSize: 12,
      color: C.blue, letterSpacing: 3}}>A ISCA DE L</div>
  </div>;
}
