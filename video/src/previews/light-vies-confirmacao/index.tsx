import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame} from 'remotion';
import {Hud} from '@viniciuskoitin/motion-kit';
import {StyleProvider, pencilSketchStyle} from '@viniciuskoitin/motion-kit/styles';
import {geoFit, projectLonLat} from '@viniciuskoitin/motion-kit/geo';
import type {LonLat} from '@viniciuskoitin/motion-kit/geo';
import {motionTheme} from '../../theme';
import world from '../../geo/world-110m.json';
import {Actor, Notebook, Television} from './stage';
import {BEATS, C, FPS, FRAMES, directionAt, ramp} from './timing';

const base = pencilSketchStyle();
const style = {...base, slug: 'light-piloto', fonts: [],
  theme: {...motionTheme, bg: C.paper, surface: C.paper, text: C.ink, muted: C.muted, accent: C.red},
  line: {...base.line, wobble: 0.25, boilEvery: 18, passes: 1},
};
const japan = world.find((region) => region.id === 'JPN')!;
const viewport = {width: 640, height: 400};
const view = geoFit({west: 127, south: 29, east: 147, north: 46}, viewport, 0.05);
const point = (p: number[]) => projectLonLat(p as LonLat, view, viewport);
const tokyo = point([139.7, 35.7]);

function MapBeat() {
  const frame = useCurrentFrame();
  const state = directionAt(frame);
  const radius = 155 - 109 * state.search;
  return <>
    <div style={{position: 'absolute', left: 80, top: 258, width: 430}}>
      <div style={{fontSize: 12, color: C.blue, letterSpacing: 3}}>O EFEITO DA DECISÃO</div>
      <div style={{fontSize: 47, lineHeight: 1.08, fontWeight: 750, letterSpacing: -2, marginTop: 19}}>A busca<br/>fica menor.</div>
      <div style={{fontSize: 16, color: C.muted, marginTop: 26}}>Antes: localização desconhecida</div>
      <div style={{fontSize: 19, fontWeight: 650, color: C.red, marginTop: 11, opacity: state.search}}>Depois: área da transmissão</div>
      <div style={{fontSize: 11, color: C.muted, marginTop: 48}}>Destaque esquemático · sem contagem de suspeitos</div>
    </div>
    <div style={{position: 'absolute', left: 555, top: 222, width: 640, height: 400}}>
      <svg width={640} height={400}>
        <defs><pattern id="map-dots" width={18} height={18} patternUnits="userSpaceOnUse">
          <circle cx={1} cy={1} r={0.8} fill="#AFB6B3"/>
        </pattern></defs>
        <rect width={640} height={400} rx={12} fill="url(#map-dots)" opacity={0.5}/>
        {japan.rings.map((ring, i) => <polygon key={i} points={ring.map((p) => {
          const q = point(p); return `${q.x},${q.y}`;
        }).join(' ')} fill="#D4DAD2" stroke="#748B81" strokeWidth={2} strokeLinejoin="round"/>)}
        <circle cx={tokyo.x} cy={tokyo.y} r={radius} fill="#B84D3D0A" stroke={C.red}
          strokeWidth={1.5} strokeDasharray="5 7"/>
        <circle cx={tokyo.x} cy={tokyo.y} r={radius * 0.77} fill="none" stroke={C.red} strokeWidth={0.6} opacity={0.35}/>
        <path d={`M${tokyo.x - 19} ${tokyo.y} h38 M${tokyo.x} ${tokyo.y - 19} v38`} stroke={C.red} strokeWidth={1}/>
        <circle cx={tokyo.x} cy={tokyo.y} r={5} fill={C.red}/>
        <path d={`M${tokyo.x + 12} ${tokyo.y + 12} l45 45 h95`} stroke={C.red} fill="none" strokeWidth={1.4} opacity={state.search}/>
        <text x={tokyo.x + 62} y={tokyo.y + 49} fill={C.red} fontFamily="Inter" fontSize={13} fontWeight={650} opacity={state.search}>KANTO</text>
        <text x={150} y={54} fill={C.blue} fontFamily="Inter" fontSize={13} letterSpacing={3}>JAPÃO</text>
      </svg>
    </div>
  </>;
}

function Closing() {
  const frame = useCurrentFrame();
  const question = ramp(frame, 800, 830);
  return <>
    <Actor x={460} y={240} size={0.75} expression="surprised"/>
    <div style={{position: 'absolute', left: 95, top: 325, borderTop: `2px solid ${C.red}`, paddingTop: 16, width: 275}}>
      <div style={{fontSize: 13, letterSpacing: 3, color: C.red}}>ERRO 01</div>
      <div style={{fontSize: 38, fontWeight: 750, marginTop: 9}}>HÚBRIS</div>
      <div style={{fontSize: 15, color: C.muted, marginTop: 9}}>A provocação vira decisão.</div>
    </div>
    <div style={{position: 'absolute', left: 850, top: 325, borderTop: `2px solid ${C.gold}`, paddingTop: 16,
      width: 250, opacity: question, transform: `translateY(${(1 - question) * 16}px)`}}>
      <div style={{fontSize: 13, letterSpacing: 3, color: '#896022'}}>ERRO 02</div>
      <div style={{fontSize: 68, lineHeight: 1, fontWeight: 700, marginTop: 9}}>?</div>
      <div style={{fontSize: 15, color: C.muted, marginTop: 9}}>E o próximo mecanismo?</div>
    </div>
  </>;
}

export function Pilot() {
  const frame = useCurrentFrame();
  const state = directionAt(frame);
  const titles = ['Ele não precisava responder.', 'O ego assume o controle.', 'Uma decisão. Uma pista.', 'Esse foi só o primeiro erro.'];
  const chapter = ['A ISCA', 'A REAÇÃO', 'A CONSEQUÊNCIA', 'A PRÓXIMA PERGUNTA'][state.beat];
  const beatStart = BEATS[state.beat];
  const enter = state.beat === 0 ? 1 : ramp(frame, beatStart, beatStart + 12);
  const camera = 1 + ramp(frame, 240, 335) * 0.15;
  return <StyleProvider style={style}>
    <AbsoluteFill style={{background: C.paper, color: C.ink, fontFamily: motionTheme.font}}>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 65% 40%, #FFFFFF70, transparent 65%)'}}/>
      <div style={{position: 'absolute', left: 66, top: 30, fontSize: 11, fontWeight: 700, letterSpacing: 2.8}}>CENA E CONCEITO <span style={{color: C.muted}}> / DEATH NOTE</span></div>
      <div style={{position: 'absolute', right: 67, top: 30, fontSize: 10, letterSpacing: 2.1, color: C.muted}}>PILOTO VISUAL · 16:9</div>
      <div style={{position: 'absolute', left: 66, top: 79, display: 'flex', alignItems: 'center', gap: 13}}>
        <span style={{color: C.red, fontSize: 12, fontWeight: 750}}>0{state.beat + 1}</span>
        <span style={{height: 1, width: 38, background: C.red}}/>
        <span style={{fontSize: 11, color: C.muted, letterSpacing: 3}}>{chapter}</span>
      </div>
      <div style={{position: 'absolute', left: 66, top: 113, fontSize: 43, fontWeight: 760,
        letterSpacing: -1.7, opacity: enter}}>{titles[state.beat]}</div>
      <div style={{position: 'absolute', right: 69, top: 79, width: 200}}>
        <Hud label="EGO" value={state.anger > 0.5 ? 'ALTO' : 'BAIXO'} size={25} labelSize={13} labelColor={C.muted} color={state.anger > 0.5 ? C.red : C.blue} neon={false}/>
        <div style={{height: 4, background: '#DDD6CA', marginTop: 8}}>
          <div style={{height: 4, width: `${18 + 64 * state.anger}%`, background: state.anger > 0.5 ? C.red : C.blue}}/>
        </div>
        <div style={{fontSize: 9, letterSpacing: 1.4, color: C.muted, marginTop: 8}}>METÁFORA VISUAL</div>
      </div>
      <div style={{position: 'absolute', inset: 0, opacity: enter}}>
        {state.beat < 2 ? <div style={{position: 'absolute', inset: 0, transform: `scale(${camera})`, transformOrigin: '430px 430px'}}>
          <svg width={1280} height={720} style={{position: 'absolute', inset: 0}}>
            <path d="M82 613 H1195" stroke={C.line} strokeWidth={1}/>
            <ellipse cx={310} cy={607} rx={175} ry={14} fill="#B7AA971A"/>
          </svg>
          <Television/><Notebook/><Actor/>
          <div style={{position: 'absolute', left: 585, top: 315, color: C.red, fontSize: 15,
            letterSpacing: 3, opacity: ramp(frame, 215, 240) * (1 - ramp(frame, 285, 305))}}>!</div>
        </div> : state.beat === 2 ? <MapBeat/> : <Closing/>}
      </div>
      <div style={{position: 'absolute', left: 66, right: 66, bottom: 53, display: 'flex', alignItems: 'center', gap: 18}}>
        <div style={{width: 24, height: 2, background: C.red}}/>
        <div style={{fontSize: 19, color: '#555954', fontWeight: 450}}>{state.caption}</div>
      </div>
      <div style={{position: 'absolute', left: 66, bottom: 24, color: C.muted, fontSize: 9, letterSpacing: 0.7}}>REPRESENTAÇÃO SIMBÓLICA · TEMPOS DE ESTUDO · SEM NARRAÇÃO FINAL</div>
      <div style={{position: 'absolute', right: 67, bottom: 24, color: C.muted, fontSize: 10, fontVariantNumeric: 'tabular-nums'}}>{(frame / FPS).toFixed(1).padStart(4, '0')} / 30s</div>
      <div style={{position: 'absolute', bottom: 0, height: 3, width: `${(frame + 1) / FRAMES * 100}%`, background: C.red}}/>
    </AbsoluteFill>
  </StyleProvider>;
}

registerRoot(() => <Composition id="LightPiloto" component={Pilot} durationInFrames={FRAMES} fps={FPS} width={1280} height={720}/>);
