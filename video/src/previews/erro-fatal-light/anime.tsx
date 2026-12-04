// Trechos do anime em tela cheia (dono, 2026-11-19): S06–S15, S24–S28 e S53–S55. Regra: cada ação na tela está na fala da
// própria cena (scenes.json); só aparecem os personagens que a fala cita; mortes só simbólicas (silhueta que some, linha de
// batimento que para); o tiro do S55 fica fora de quadro. Pele Death Note do Short; objetos e pessoas comuns do rig.
import React from 'react';
import {C, PEN, pageToLocal, scribblePoint, scribbleTrail} from '../erro-fatal-light-short/timing';
import type {Pt} from '../erro-fatal-light-short/timing';
import {LIGHT_FACE, L_FACE, PRESENTER_FACE, mixFace} from '../erro-fatal-light-short/face';
import {LPuppet, LightPuppet, PresenterPuppet} from '../erro-fatal-light-short/puppets';
import {clamp01, linear, mix, mixPt, place, ramp, toLocal} from '../erro-fatal-light-short/rig/matematica';
import {Pa} from '../erro-fatal-light-short/rig/Pa';
import {BalaoPensamento, Batimento, Capelo, Cartao, Computador, Distintivo, Folha, Onibus, Pasta, Relogio, Silhuetas, TV,
  TV_SCREEN} from '../erro-fatal-light-short/rig/Objetos';
import {Pessoa, ROSTO} from '../erro-fatal-light-short/rig/Pessoa';
import type {PessoaPele} from '../erro-fatal-light-short/rig/Pessoa';
import MAPA from './mapa-kanto.paths.json';
import {DEIXAS, KANTO16, MAP16, TEXT_BOX, cue, mapAt, sec, start, textAt} from './timing';
import {PalavraChave} from '../erro-fatal-light-short/rig/PalavraChave';
import {NumeroDestaque} from '../erro-fatal-light-short/rig/NumeroDestaque';
import {LIGHT_LONGO} from './rostos';
import {Canto} from './scenes';

type SceneKey = keyof typeof DEIXAS.scenes;
const ANIME_SCENES = ['S06', 'S07', 'S08', 'S10', 'S11', 'S12', 'S13', 'S14', 'S15', 'S24', 'S25', 'S26', 'S27', 'S28', 'S53', 'S54',
  'S55'] as const;
type AnimeId = (typeof ANIME_SCENES)[number];
const end = (id: SceneKey) => sec(DEIXAS.scenes[id].end);
export function animeScene(frame: number): {id: AnimeId; from: number; to: number; o: number} | null {
  const id = ANIME_SCENES.find((s) => frame >= start(s) && frame < end(s));
  if (!id) return null;
  const from = start(id);
  const to = end(id);
  return {id, from, to, o: Math.min(ramp(frame, from, from + 8), 1 - linear(frame, to - 5, to - 1))};
}

// Pessoas comuns (sem rosto conhecido), só pelos papéis que a fala cita.
const PELE: Record<'namorada' | 'criminoso' | 'agente' | 'exAgente', PessoaPele> = {
  namorada: {skin: '#f0cfae', hair: 'longo', hairColor: '#6b4a32', top: '#d9a3a8', bottom: '#5b5f7a'},
  criminoso: {skin: '#d9b08c', hair: 'bone', hairColor: '#222', top: '#3a3f4a', bottom: '#2b2f38', cap: '#1f232b'},
  agente: {skin: '#e8c3a0', hair: 'curto', hairColor: '#3b2c23', top: '#4a4f5c', bottom: '#3a3e48', tie: '#2d4a80', collar: true},
  exAgente: {skin: '#efcdb0', hair: 'longo', hairColor: '#2e2420', top: '#2f3542', bottom: '#2a2e38', collar: true},
};

// Mão do Light riscando o caderno entre `from` e `to` (o mesmo rabisco do Short).
function escrita(frame: number, from: number, to: number) {
  const reach = ramp(frame, from, from + 5);
  const write = linear(frame, from + 5, to);
  const lift = ramp(frame, to, to + 8);
  const pen = mixPt(mixPt(PEN.raised, PEN.writing, reach), PEN.raised, lift);
  const tip = pageToLocal(scribblePoint(write));
  const hand = mixPt(mixPt([-104, 62], [tip[0] - pen[0], tip[1] - pen[1]], reach), [-112, 74], lift);
  return {hand, pen, trail: scribbleTrail(write), speed: frame > from + 5 && frame < to ? 1 : 0};
}
const LightEscrevendo = ({id, frame, from, to, face, x, y, s}: {id: string; frame: number; from: number; to: number; face: typeof LIGHT_FACE.raiva;
  x: number; y: number; s: number}) => {
  const w = escrita(frame, from, to);
  return <g filter="url(#rim)"><g transform={place(x, y, s)}>
    <LightPuppet id={id} face={{...face, look: w.speed ? [0.35, 0.95] : face.look}} rightHand={w.hand} leftHand={[24, 196]} pen={w.pen}
      notebook={{trail: w.trail}} speed={w.speed}/>
  </g></g>;
};
const pop = (frame: number, at: number) => ramp(frame, at, at + 8);
const Rim = ({children}: {children: React.ReactNode}) => <g filter="url(#rim)">{children}</g>;

// Mapa aprovado (mapa-kanto.paths.json) em cores claras; `kanto` (0 a 1) acende Kanto; zoom em Kanto.
function Mapa({z, kanto, ring}: {z: number; kanto: number; ring: number}) {
  const fill = kanto >= 1 ? MAP16.kanto : kanto <= 0 ? MAP16.land : mixColor(MAP16.land, MAP16.kanto, kanto);
  return <>
    <g transform={`translate(${KANTO16.x} ${KANTO16.y}) scale(${z}) translate(${-KANTO16.x} ${-KANTO16.y})`}>
      <path d={MAPA.japao} fill={MAP16.land} stroke={MAP16.border} strokeWidth={2.2 / z} strokeLinejoin="round" fillRule="evenodd"/>
      <path d={MAPA.kanto} fill={fill} stroke={kanto > 0.5 ? MAP16.kantoBorder : MAP16.border} strokeWidth={2.2 / z} strokeLinejoin="round"
        fillRule="evenodd"/>
    </g>
    {ring > 0 && <circle cx={KANTO16.x} cy={KANTO16.y} r={40 + (ring % 1) * 80} fill="none" stroke={C.amber} strokeWidth={7} opacity={1 - (ring % 1)}/>}
  </>;
}
const mixColor = (a: string, b: string, p: number) => {
  const n = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const [x, y] = [n(a), n(b)];
  return `rgb(${x.map((v, i) => Math.round(mix(v, y[i], p))).join(',')})`;
};

// ---------- S06: a isca ----------
function S06({frame}: {frame: number}) {
  const bar = ramp(frame, cue('nome6'), cue('nome6') + 8);
  const look = ramp(frame, cue('transmissao6'), cue('transmissao6') + 8);
  return <>
    <Rim><g transform="translate(560 330) scale(0.82)"><TV>
      <g transform={place(244, 312, 0.98)}><PresenterPuppet id="a6" face={{...PRESENTER_FACE, mouth: {...PRESENTER_FACE.mouth, open: 4 + 10 * Math.abs(Math.sin(frame * 0.9))}}}/></g>
      {bar > 0 && <g transform={`translate(${-506 + 506 * bar} 0)`}>
        <rect x={20} y={348} width={466} height={60} rx={6} fill="#c8301f" stroke={C.ink} strokeWidth={4}/>
        <path d="M44 378 q10 -12 20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0" fill="none" stroke="#f6f3ec" strokeWidth={5} strokeLinecap="round"/>
      </g>}
    </TV></g></Rim>
    <Rim><g transform={place(310, 650, 0.95)}>
      <LightPuppet id="l6" face={{...LIGHT_FACE.confiante, look: [0.9 * look, 0]}} rightHand={[-104, 62]} leftHand={[24, 196]} pen={PEN.raised}
        notebook={{trail: []}}/>
    </g></Rim>
  </>;
}

// ---------- S07: parecia que era L; era um condenado; a TV traz a mensagem de L ----------
function S07({frame}: {frame: number}) {
  const dead = ramp(frame, cue('morrido'), cue('morrido') + 12);
  const bars = ramp(frame, cue('condenado'), cue('condenado') + 10);
  const msg = ramp(frame, cue('mensagem') - 4, cue('mensagem') + 4);
  const talk = 4 + (dead > 0 ? 0 : 10 * Math.abs(Math.sin(frame * 0.9)));
  return <Rim><g transform="translate(578 330) scale(1.1)"><TV>
    {msg < 1 && <g opacity={1 - msg}>
      <g transform={place(244, 312, 0.98)}><PresenterPuppet id="a7" face={{...PRESENTER_FACE, mouth: {...PRESENTER_FACE.mouth, open: talk}}}/></g>
      <rect width={TV_SCREEN.w} height={TV_SCREEN.h} fill="#5b6270" opacity={0.85 * dead}/>
      {bars > 0 && <g transform={`translate(0 ${-TV_SCREEN.h * (1 - bars)})`}>
        {Array.from({length: 7}, (_, i) => <rect key={i} x={40 + i * 70} y={0} width={14} height={TV_SCREEN.h} fill="#2b2f38" stroke={C.ink} strokeWidth={3}/>)}
        <rect x={0} y={150} width={TV_SCREEN.w} height={14} fill="#2b2f38"/>
      </g>}
    </g>}
    {msg > 0 && <g opacity={msg}>
      <rect width={TV_SCREEN.w} height={TV_SCREEN.h} fill="#e9e6de"/>
      {Array.from({length: 15}, (_, i) => {
        const h = 30 + 110 * Math.abs(Math.sin(frame * 0.5 + i * 0.8)) * Math.abs(Math.sin(i * 1.7 + 0.4));
        return <rect key={i} x={68 + i * 26} y={214 - h / 2} width={14} height={h} rx={7} fill="#1c1f26"/>;
      })}
    </g>}
  </TV></g></Rim>;
}

// ---------- S08: L viu a morte; poder inacreditável; já apontava o Japão; agora, Kanto ----------
function S08({frame}: {frame: number}) {
  const maps = mapAt('S08');
  const mapIn = maps.length ? sec(maps[0].at) : end('S08');
  const m = ramp(frame, mapIn - 6, mapIn + 6);
  const flat = ramp(frame, cue('morte8'), cue('morte8') + 14);
  const k = ramp(frame, cue('kanto8') - 4, cue('kanto8') + 8);
  const z = 1 + 0.35 * ramp(frame, cue('kanto8') - 4, cue('kanto8') + 24);
  const enter = ramp(frame, mapIn, mapIn + 14);
  const lx = 1440 + (1 - enter) * 600;
  const target = mixPt([900, 640], [KANTO16.x + 85, KANTO16.y + 6], k);
  const hand = mixPt([-112, 150], toLocal(target, lx, 720, 0.95, -13), ramp(frame, mapIn + 10, mapIn + 20));
  return <>
    {m < 1 && <g opacity={1 - m}>
      <Rim><g transform="translate(540 330)"><Batimento w={500} h={290} t={frame / 30} flat={flat}/></g></Rim>
      <Rim><g transform={place(300, 660, 0.98, 6)}>
        <LPuppet id="l8" face={{...L_FACE.analitico, look: [0.95, -0.3]}} rightHand={[-112, 150]} leftHand={[22, 24]} leftBend={-1} crouch/>
      </g></Rim>
    </g>}
    {m > 0 && <g opacity={m}>
      <Mapa z={z} kanto={k} ring={k >= 1 ? (frame - cue('kanto8')) / 30 : 0}/>
      <Rim><g transform={place(lx, 720, 0.95, -13)}>
        <LPuppet id="l8m" face={{...L_FACE.analitico, look: [-0.95, 0.1]}} crouch rightHand={hand} rightBend={1} leftHand={[22, 24]}
          leftBend={-1} pointing={enter > 0.9 ? 'right' : null}/>
      </g></Rim>
    </g>}
  </>;
}

// ---------- S10: jura eliminar L, humilhado; e se o erro que mais custou for o que ele faz depois? ----------
function S10({frame}: {frame: number}) {
  const fist = ramp(frame, cue('jura'), cue('jura') + 6) * (1 - ramp(frame, cue('humilhado'), cue('humilhado') + 10));
  const hum = ramp(frame, cue('humilhado'), cue('humilhado') + 10);
  const drop = ramp(frame, cue('erro10'), cue('erro10') + 12);
  const grab = ramp(frame, cue('depois10'), cue('depois10') + 8);
  const face = mixFace(LIGHT_FACE.raiva, LIGHT_LONGO.humilhado, hum);
  const shovel = {top: [250, -60 - 500 * (1 - drop)] as Pt, blade: [250, 330 - 500 * (1 - drop)] as Pt};
  return <>
    <Rim><ellipse cx={900} cy={1000} rx={420} ry={50} fill={C.dirt} stroke={C.ink} strokeWidth={6}/></Rim>
    <Rim><g transform={place(820, 640, 1.0, hum * 3)}>
      {drop > 0 && <Pa top={shovel.top} blade={shovel.blade}/>}
      <LightPuppet id="l10" face={face} rightHand={mixPt([-176, 232], [-150, -170], fist)} leftHand={mixPt([176, 232], [236, 40], grab)} legs/>
    </g></Rim>
  </>;
}

// ---------- S11: L, hipótese de estudante; Light entrou no computador do pai e fica sabendo ----------
function S11({frame}: {frame: number}) {
  const idea = pop(frame, cue('hipotese'));
  const cap = pop(frame, cue('estudante'));
  const light = ramp(frame, cue('light11') - 4, cue('light11') + 8);
  const on = ramp(frame, cue('computador'), cue('computador') + 6);
  const knows = ramp(frame, cue('sabendo'), cue('sabendo') + 8);
  return <>
    <Rim><g transform={place(300, 660, 0.82)}>
      <LPuppet id="l11" face={{...L_FACE.analitico, look: [0.4, -0.6]}} rightHand={[-112, 150]} leftHand={[22, 24]} leftBend={-1} crouch/>
    </g></Rim>
    {idea > 0 && <Rim><g transform={`translate(560 300) scale(${0.6 + 0.4 * idea})`} opacity={idea}>
      <BalaoPensamento rx={130} ry={90} tail={[-170, 160]}>{cap > 0 && <g transform={`scale(${cap})`}><Capelo/></g>}</BalaoPensamento>
    </g></Rim>}
    {light > 0 && <g opacity={light} transform={`translate(${(1 - light) * 80} 0)`}>
      <Rim><g transform={place(800, 640, 0.74)}>
        <LightPuppet id="l11b" face={mixFace({...LIGHT_FACE.confiante, look: [0.8, 0.7], lid: 0.2}, LIGHT_FACE.confiante, knows)}
          rightHand={[150, 200]} leftHand={[216, 203]}/>
      </g></Rim>
      <Rim><g transform="translate(880 600)"><Computador on={on}/></g></Rim>
    </g>}
  </>;
}

// ---------- S12: mata mais de quarenta presos, um por hora ----------
function S12({frame}: {frame: number}) {
  const p = linear(frame, cue('quarenta') - 20, cue('ocupados') + 12);
  return <>
    <LightEscrevendo id="l12" frame={frame} from={cue('quarenta') - 20} to={cue('ocupados') + 12} face={LIGHT_FACE.raiva} x={260} y={640} s={0.9}/>
    <Rim><g transform="translate(790 290)"><Relogio r={78} hours={p * 40}/></g></Rim>
    <Rim><g transform="translate(560 480)"><Silhuetas cols={8} rows={5} gap={64} size={48} gone={p * 40}/></g></Rim>
  </>;
}

// ---------- S13: no relatório, L percebe a hora das mortes ----------
function S13({frame}: {frame: number}) {
  const rep = ramp(frame, cue('relatorio') - 4, cue('relatorio') + 8);
  const hot = Math.floor(clamp01(linear(frame, cue('escolhe'), cue('escolhe') + 30)) * 10);
  return <>
    <Rim><g transform={place(280, 670, 0.98)}>
      <LPuppet id="l13" face={{...L_FACE.analitico, look: [0.9, -0.2]}} rightHand={[-112, 150]} leftHand={[200, 60]} leftBend={-1}/>
    </g></Rim>
    {rep > 0 && <Rim><g transform={`translate(${520 + (1 - rep) * 60} 280)`} opacity={rep}>
      <Folha w={420} h={500} lines={7} filled={1} dots={{n: 10, hot}}/>
    </g></Rim>}
  </>;
}

// ---------- S14: o criminoso sequestra o ônibus; o perseguidor se identifica como agente do FBI ----------
function S14({frame}: {frame: number}) {
  const crim = ramp(frame, cue('sequestrar'), cue('sequestrar') + 10);
  const stand = ramp(frame, cue('perseguidor'), cue('perseguidor') + 10);
  const badge = pop(frame, cue('agente14'));
  const w = (k: number) => Math.sin(frame * 0.7) * k;
  return <Rim><g transform="translate(180 330) scale(1.1)">
    <Onibus inside={<>
      <g transform={place(260, 260, 0.62)}><Pessoa id="nam" pele={PELE.namorada} face={stand > 0 ? ROSTO.medo : ROSTO.neutro} legs={false}/></g>
      <g transform={place(520, 260, 0.62)}><LightPuppet id="l14" face={{...LIGHT_FACE.confiante, look: [0.8, 0.2]}} rightHand={[-60, 130]}
        leftHand={[40, 150]} legs={false} notebook={{trail: []}}/></g>
      <g transform={place(880, 260 - 80 * stand, 0.62)}><Pessoa id="ag14" pele={PELE.agente} face={stand > 0 ? ROSTO.serio : ROSTO.neutro}
        legs={false} rightHand={mixPt([-150, 200], [-180, -20], badge)} badge={badge > 0 ? mixPt([-150, 200], [-180, -20], badge) : null}/></g>
      {crim > 0 && <g transform={place(1220 + (1 - crim) * 260, 230, 0.62)}><Pessoa id="crim" pele={PELE.criminoso} face={ROSTO.serio}
        legs={false} rightHand={[-210, -10 + w(4)]} leftHand={[210, -10]}/></g>}
    </>}/>
  </g></Rim>;
}

// ---------- S15: o agente escreve os nomes dos doze agentes; todos morrem, ele incluído ----------
function S15({frame}: {frame: number}) {
  const write = linear(frame, cue('escrever15'), cue('mata15') - 6);
  const gone = 12 * linear(frame, cue('mata15'), cue('incluido'));
  const him = ramp(frame, cue('incluido'), cue('incluido') + 12);
  return <>
    <Rim><g transform={place(160, 650, 0.7)}>
      <LightPuppet id="l15" face={{...LIGHT_FACE.confiante, look: [0.9, 0]}} rightHand={[-104, 62]} leftHand={[24, 196]} pen={PEN.raised}
        notebook={{trail: []}}/>
    </g></Rim>
    <g opacity={1 - him * 0.85}><Rim><g transform={place(450, 630, 0.9)}>
      <Pessoa id="ag15" pele={PELE.agente} face={ROSTO.medo} rightHand={mixPt([150, 60], [200, 40 + Math.sin(frame * 1.3) * 10], write > 0 && write < 1 ? 1 : 0)}
        legs/>
    </g></Rim></g>
    <Rim><g transform="translate(650 270)"><Folha w={330} h={460} lines={12} filled={write}/></g></Rim>
    <Rim><g transform="translate(120 920)"><Silhuetas cols={12} rows={1} gap={74} size={52} gone={gone} color="#4a4f5c" suit/></g></Rim>
  </>;
}

// ---------- S24: as doze mortes; o FBI sai do caso; a polícia descobre ----------
function S24({frame}: {frame: number}) {
  const row = pop(frame, cue('mortes24'));
  const out = ramp(frame, cue('saiu'), cue('saiu') + 14);
  return <>
    <Rim><g transform={place(320, 610, 1.0)}>
      <LightPuppet id="l24" face={{...LIGHT_FACE.confiante, look: [0.5, 0.4]}} rightHand={[-176, 232]} leftHand={[176, 232]}/>
    </g></Rim>
    {row > 0 && <g opacity={0.45 * row}><Rim><g transform="translate(560 900)"><Silhuetas cols={6} rows={1} gap={74} size={52} gone={0}
      color="#4a4f5c" suit/></g></Rim></g>}
    {out < 1 && <Rim><g transform={`translate(${640 - out * 700} 330) rotate(${-out * 12})`} opacity={1 - out}><Pasta/></g></Rim>}
  </>;
}

// ---------- S25: L conclui que Kira está entre os investigados; um deles seguia Light ----------
function S25({frame}: {frame: number}) {
  const hot = Math.floor(8 * linear(frame, cue('entre25'), cue('entre25') + 40));
  const line = ramp(frame, cue('seguia25'), cue('seguia25') + 12);
  const cards = Array.from({length: 8}, (_, i) => [500 + (i % 4) * 130, 290 + Math.floor(i / 4) * 160] as Pt);
  const lightCard: Pt = [690, 640];
  return <>
    <Rim><rect x={470} y={250} width={560} height={540} rx={14} fill="#8a6a45" stroke={C.ink} strokeWidth={6}/></Rim>
    {cards.map(([x, y], i) => <Rim key={i}><g transform={`translate(${x} ${y})`}><Cartao hot={i < hot ? 1 : 0}/></g></Rim>)}
    {line > 0 && <path d={`M${cards[5][0] + 55} ${cards[5][1] + 130} L${lightCard[0] + 55} ${lightCard[1]}`} stroke={C.amber} strokeWidth={6}
      strokeDasharray="14 10" pathLength={1} opacity={line}/>}
    {line > 0 && <Rim><g transform={`translate(${lightCard[0]} ${lightCard[1]})`} opacity={line}><Cartao hot={1} face={
      <g transform="translate(55 92) scale(0.24)"><LightPuppet id="l25c" face={LIGHT_FACE.confiante} arms={false} legs={false}/></g>}/></g></Rim>}
    <Rim><g transform={place(260, 680, 0.82)}>
      <LPuppet id="l25" face={{...L_FACE.analitico, look: [0.9, -0.2]}} rightHand={[-112, 150]} leftHand={[22, 24]} leftBend={-1} crouch/>
    </g></Rim>
  </>;
}

// ---------- S26: a ex-agente, noiva de um dos mortos, afirma que quem viu o distintivo no ônibus é Kira ----------
function S26({frame}: {frame: number}) {
  const ring = pop(frame, cue('noiva'));
  const bubble = pop(frame, cue('distintivo') - 30);
  const badge = pop(frame, cue('distintivo'));
  const sure = ramp(frame, cue('kira26'), cue('kira26') + 6);
  const talk = Math.abs(Math.sin(frame * 0.85));
  return <>
    <Rim><g transform={place(480, 620, 0.95)}>
      <Pessoa id="ex26" pele={PELE.exAgente} face={mixFace({...ROSTO.fala, mouth: {...ROSTO.fala.mouth, open: 2 + 10 * talk}}, ROSTO.serio, sure)}
        leftHand={[200, 40]} rightHand={[-170, 220]}/>
      {ring > 0 && <g transform={`translate(214 30) scale(${ring})`}><circle r={16} fill="none" stroke="#e0b84a" strokeWidth={7}/></g>}
    </g></Rim>
    {bubble > 0 && <Rim><g transform={`translate(1180 330) scale(${0.6 + 0.4 * bubble})`} opacity={bubble}>
      <path d="M-330 -200 H330 Q360 -200 360 -170 V170 Q360 200 330 200 H-200 L-300 270 L-260 200 H-330 Q-360 200 -360 170 V-170 Q-360 -200 -330 -200 Z"
        fill="#f3f1ea" stroke={C.ink} strokeWidth={6} strokeLinejoin="round"/>
      <g transform="translate(-300 -100) scale(0.42)"><Onibus/></g>
      {badge > 0 && <g transform={`translate(230 -40) scale(${badge * 1.2})`}><Distintivo/></g>}
    </g></Rim>}
  </>;
}

// ---------- S27: Light finge ser da equipe, descobre o nome dela no documento e o escreve no caderno ----------
function S27({frame}: {frame: number}) {
  const fake = pop(frame, cue('finge'));
  const doc = pop(frame, cue('documento') - 20);
  const read = ramp(frame, cue('descobre'), cue('descobre') + 8);
  const w = escrita(frame, cue('escreve27'), end('S27') - 6);
  const writing = frame >= cue('escreve27');
  return <>
    <Rim><g transform={place(420, 620, 0.9)}>
      <LightPuppet id="l27" face={{...LIGHT_FACE.confiante, look: writing ? [0.35, 0.95] : [read, 0.1]}}
        rightHand={writing ? w.hand : mixPt([-176, 232], [-150, -20], fake)} leftHand={writing ? [24, 196] : [176, 232]}
        pen={writing ? w.pen : null} notebook={writing ? {trail: w.trail} : null} speed={w.speed}/>
      {!writing && fake > 0 && <g transform={`translate(-150 ${-60}) scale(${fake * 0.9})`}><Distintivo/></g>}
    </g></Rim>
    <Rim><g transform={place(1260, 620, 0.9)}>
      <Pessoa id="ex27" pele={PELE.exAgente} face={ROSTO.neutro} rightHand={mixPt([-170, 220], [-230, 40], doc)}/>
    </g></Rim>
    {doc > 0 && <Rim><g transform={`translate(${880} ${560})`} opacity={doc}><Folha w={220} h={150} lines={3} filled={1} photo/></g></Rim>}
  </>;
}

// ---------- S28: se Light conhecesse esse padrão, teria parado? ----------
function S28({frame}: {frame: number}) {
  const think = pop(frame, cue('conhecesse'));
  return <>
    <Rim><g transform={place(760, 620, 1.0)}>
      <LightPuppet id="l28" face={LIGHT_LONGO.pensando} rightHand={[-40, 40]} leftHand={[150, 230]}/>
    </g></Rim>
    {think > 0 && <Rim><g transform={`translate(1240 300) scale(${0.6 + 0.4 * think})`} opacity={think}>
      <BalaoPensamento rx={170} ry={110} tail={[-230, 190]}>
        <ellipse cx={0} cy={36} rx={110} ry={30} fill={C.hole} stroke={C.ink} strokeWidth={5}/>
        <g transform="translate(-30 -40) scale(0.5)"><Pa top={[0, -120]} blade={[60, 120]}/></g>
      </BalaoPensamento>
    </g></Rim>}
  </>;
}

// ---------- S53: escreveu um nome com raiva; a transmissão entregou Kanto ----------
function S53({frame}: {frame: number}) {
  const maps = mapAt('S53');
  const mapIn = maps.length ? sec(maps[0].at) : end('S53');
  const m = ramp(frame, mapIn - 6, mapIn + 6);
  return <>
    {m < 1 && <g opacity={1 - m}><LightEscrevendo id="l53" frame={frame} from={cue('escreveu53')} to={cue('raiva53') + 10}
      face={LIGHT_FACE.raiva} x={820} y={600} s={1.0}/></g>}
    {m > 0 && <g opacity={m}><Mapa z={1.3} kanto={1} ring={Math.max(0, (frame - mapIn) / 30)}/></g>}
  </>;
}

// ---------- S54: com o tempo, matou agentes da lei para escapar da captura ----------
function S54({frame}: {frame: number}) {
  const gone = 12 * linear(frame, cue('matando'), end('S54') - 4);
  return <>
    <LightEscrevendo id="l54" frame={frame} from={cue('matando') - 6} to={end('S54') - 8} face={LIGHT_FACE.raiva} x={270} y={630} s={0.95}/>
    <Rim><g transform="translate(600 480)"><Silhuetas cols={6} rows={2} gap={76} size={54} gone={gone} color="#4a4f5c" suit/></g></Rim>
  </>;
}

// ---------- S55: confessa; tenta escrever mais um nome; é baleado (fora de quadro); o nome dele no caderno; ataque cardíaco ----------
function S55({frame}: {frame: number}) {
  const conf = ramp(frame, cue('confessa'), cue('confessa') + 8);
  const shot = cue('baleado');
  const flash = frame >= shot && frame < shot + 6 ? 1 - (frame - shot) / 6 : 0;
  const page = ramp(frame, cue('escrito') - 40, cue('escrito') - 30);
  const ecg = ramp(frame, cue('cardiaco') - 20, cue('cardiaco') - 10);
  const tries = frame >= cue('tenta');
  const w = escrita(frame, cue('tenta') + 10, shot);
  return <>
    {frame < shot && <Rim><g transform={place(840, 600, 1.0)}>
      <LightPuppet id="l55" face={tries ? LIGHT_FACE.raiva : LIGHT_LONGO.grita}
        rightHand={tries ? w.hand : mixPt([-176, 232], [-240, -40], conf)} leftHand={tries ? [24, 196] : mixPt([176, 232], [240, -40], conf)}
        pen={tries ? w.pen : null} notebook={tries ? {trail: w.trail} : null} speed={w.speed}/>
    </g></Rim>}
    {frame >= shot && page < 1 && <Rim><g transform={`translate(${880} ${640 + 300 * clamp01((frame - shot) / 12)}) rotate(${clamp01((frame - shot) / 12) * -24})`}>
      <rect x={-70} y={-90} width={140} height={180} rx={8} fill="#17181c" stroke={C.ink} strokeWidth={6}/>
      <rect x={-58} y={-78} width={116} height={156} rx={2} fill="#fbfaf5" opacity={0.9}/>
    </g></Rim>}
    {frame >= shot && page < 1 && <Rim><g transform={`translate(${760} ${600 + 330 * clamp01((frame - shot) / 14)}) rotate(${(frame - shot) * 9})`}>
      <path d="M-6 -40 L6 40" stroke={C.ink} strokeWidth={12} strokeLinecap="round"/>
      <path d="M-6 -40 L6 40" stroke="#5d6370" strokeWidth={5} strokeLinecap="round"/>
    </g></Rim>}
    {page > 0 && ecg < 1 && <Rim><g transform="translate(660 290)" opacity={page * (1 - ecg)}>
      <rect x={-24} y={-24} width={648} height={448} rx={10} fill="#17181c" stroke={C.ink} strokeWidth={6}/>
      <Folha w={600} h={400} lines={6} filled={linear(frame, cue('escrito') - 30, cue('escrito') + 20) / 6}/>
    </g></Rim>}
    {ecg > 0 && <Rim><g transform="translate(560 360)" opacity={ecg}>
      <Batimento w={800} h={300} t={frame / 30} flat={ramp(frame, cue('cardiaco'), cue('cardiaco') + 18)}/></g></Rim>}
    {flash > 0 && <rect width={1920} height={1080} fill="#ffffff" opacity={flash * 0.8}/>}
  </>;
}

const VIEWS: Record<AnimeId, (p: {frame: number}) => React.ReactElement> = {S06, S07, S08, S10, S11, S12, S13, S14, S15, S24, S25, S26,
  S27, S28, S53, S54, S55};

export function Anime({frame}: {frame: number}) {
  const sc = animeScene(frame);
  if (!sc) return null;
  const View = VIEWS[sc.id];
  const corner = frame >= start('S11') && frame < start('S16');
  return <>
    <g opacity={sc.o}><View frame={frame}/></g>
    {corner && <Canto frame={frame}/>}
  </>;
}

// Texto da própria cena (palavra-chave ou número do roteiro), à direita, pelo tempo do plano no longo.
export function TextoAnime({frame}: {frame: number}) {
  const sc = animeScene(frame);
  const hit = sc ? textAt(sc.id, frame) : null;
  if (!sc || !hit) return null;
  const {t, p} = hit;
  const width = TEXT_BOX.x1 - TEXT_BOX.x0;
  return <div style={{position: 'absolute', inset: 0, opacity: sc.o}}>
    {t.kind === 'keyword' && <PalavraChave x={TEXT_BOX.x0} y={560} width={width} text={t.text!} highlight={t.highlight} progress={p}/>}
    {t.kind === 'number' && <NumeroDestaque x={TEXT_BOX.x0 + 40} y={590} width={width - 80} value={t.value!} label={t.label} source={t.source}
      progress={p}/>}
  </div>;
}
