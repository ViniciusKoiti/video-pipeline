import React from 'react';
import {ARROW, C, CLOSE, DIG, HOLE_GEOM, HOLE_LIGHT, KANTO, LIGHT, L_LUPA, L_MAP, TL, TV, TV_FIT, closeAt, holeAt, lMapAt,
  lightAt, lupaAt, mixPt, scribbleTrail, shovelAt, toScreen, tvAt} from './timing';
import type {Pt, Timeline} from './timing';
import {LIGHT_FACE, L_FACE, PRESENTER_FACE, mixFace} from './face';
import {LPuppet, LightPuppet, PresenterPuppet} from './puppets';
import {place} from './rig/matematica';
import {throwsAt} from './rig/cavar';
import {BuracoFrente, BuracoFundo, Ocupante, Torroes} from './rig/Buraco';
import {Pa} from './rig/Pa';

// Cada cena aceita uma linha do tempo (`tl`): o Short usa a sua; o longo passa a dele.
type SceneProps = {frame: number; tl?: Timeline};

// ---------- Cena 1 ----------
export function TvScene({frame, tl = TL}: SceneProps) {
  const s = tvAt(frame, tl);
  const {screen} = TV;
  const face = {...PRESENTER_FACE, mouth: {...PRESENTER_FACE.mouth, lx: -17, rx: 17, open: 4 + s.mouthOpen * 15, curve: -5 - s.mouthOpen * 4}};
  const balloonScale = s.balloon === 0 ? 0 : 0.55 + 0.45 * s.balloon + Math.sin(Math.PI * s.balloon) * 0.08;
  return <g transform={`translate(${TV_FIT.cx} ${TV_FIT.bottom}) scale(${TV_FIT.scale}) translate(${-TV_FIT.cx} ${-TV_FIT.bottom})`}>
    <g filter="url(#rim)">
      <path d="M430 646 L350 552 M430 646 L492 546" stroke={C.ink} strokeWidth={8} strokeLinecap="round"/>
      <circle cx={350} cy={552} r={10} fill={C.metal} stroke={C.ink} strokeWidth={4}/>
      <circle cx={492} cy={546} r={10} fill={C.metal} stroke={C.ink} strokeWidth={4}/>
      <path d="M392 646 A38 30 0 0 1 468 646 Z" fill={C.tvDark} stroke={C.ink} strokeWidth={5}/>
      <path d="M258 1138 L242 1196 M822 1138 L838 1196" stroke={C.ink} strokeWidth={14} strokeLinecap="round"/>
      <rect x={TV.x} y={TV.y} width={TV.width} height={TV.height} rx={46} fill={C.tvBody} stroke={C.ink} strokeWidth={7}/>
      <rect x={screen.x - 14} y={screen.y - 14} width={screen.width + 28} height={screen.height + 28} rx={34} fill={C.tvDark}/>
      <rect x={760} y={690} width={104} height={400} rx={16} fill="#5a483c" stroke={C.ink} strokeWidth={4}/>
      <circle cx={812} cy={760} r={30} fill="#d8cbb7" stroke={C.ink} strokeWidth={5}/>
      <path d="M812 760 L828 740" stroke={C.ink} strokeWidth={6} strokeLinecap="round"/>
      <circle cx={812} cy={850} r={23} fill="#d8cbb7" stroke={C.ink} strokeWidth={5}/>
      <path d="M812 850 L798 834" stroke={C.ink} strokeWidth={5} strokeLinecap="round"/>
      {[0, 1, 2, 3, 4, 5, 6].map((i) => <path key={i} d={`M784 ${930 + i * 20} H840`} stroke={C.ink} strokeWidth={5} strokeLinecap="round"/>)}
      <svg x={screen.x} y={screen.y} width={screen.width} height={screen.height} overflow="hidden">
        <rect width={screen.width} height={screen.height} rx={26} fill={C.screen}/>
        <rect y={screen.height - 120} width={screen.width} height={120} fill={C.screenLow}/>
        <circle cx={360} cy={120} r={150} fill="#2b4a72" opacity={0.6}/>
        <g transform={place(244, 312, 0.98)}><PresenterPuppet id="apresentador" face={face}/></g>
        {s.wave > 0 || frame - tl.start('tv') >= 18 ? [0, 1, 2].map((i) => {
          const k = (s.wave + i / 3) % 1;
          const r = 30 + k * 70;
          return <path key={i} d={`M${384 + r * 0.25} ${336 - r * 0.7} A${r} ${r} 0 0 1 ${384 + r * 0.25} ${336 + r * 0.7}`}
            fill="none" stroke={C.white} strokeWidth={7} strokeLinecap="round" opacity={(1 - k) * 0.9}/>;
        }) : null}
        <g transform="translate(22 22)">
          <rect width={168} height={48} rx={8} fill={C.live} stroke={C.ink} strokeWidth={4}/>
          {s.liveDot && <circle cx={26} cy={24} r={8} fill={C.white}/>}
          <text x={44} y={34} fill={C.white} fontFamily="Inter" fontWeight={900} fontSize={27} letterSpacing={1}>AO VIVO</text>
        </g>
        <rect width={screen.width} height={screen.height} fill="url(#scan)" opacity={0.2}/>
        <rect width={screen.width} height={screen.height} filter="url(#static)" opacity={Math.max(0.12, s.fullStatic)}/>
        <rect y={((frame * 9) % (screen.height + 80)) - 80} width={screen.width} height={46} fill="#ffffff" opacity={0.06}/>
        <path d={`M30 ${screen.height - 30} L${screen.width * 0.42} 30`} stroke="#ffffff" strokeWidth={40} opacity={0.05}/>
      </svg>
      <rect x={screen.x} y={screen.y} width={screen.width} height={screen.height} rx={26} fill="none" stroke={C.ink} strokeWidth={6}/>
    </g>
    {balloonScale > 0 && <g filter="url(#rim)" transform={`translate(612 742) scale(${balloonScale}) translate(-612 -742)`}>
      <path d="M626 668 L700 672 L612 742 Z" fill={C.white} stroke={C.ink} strokeWidth={6} strokeLinejoin="round"/>
      <rect x={566} y={540} width={368} height={140} rx={40} fill={C.white} stroke={C.ink} strokeWidth={6}/>
      <path d="M630 676 L694 676" stroke={C.white} strokeWidth={9}/>
      <text x={750} y={603} textAnchor="middle" fill={C.ink} fontFamily="Inter" fontWeight={900} fontSize={54}>KIRA SERÁ</text>
      <text x={750} y={660} textAnchor="middle" fill={C.ink} fontFamily="Inter" fontWeight={900} fontSize={54}>PRESO</text>
    </g>}
  </g>;
}

// ---------- Cena 2 ----------
export function LightScene({frame, tl = TL}: SceneProps) {
  const st = lightAt(frame, tl);
  const face = mixFace(LIGHT_FACE.confiante, LIGHT_FACE.raiva, st.anger);
  const lookAtPage = mixPt(face.look, [0.35, 0.95], st.reach * (1 - st.lift));
  const s = LIGHT.s;
  return <g filter="url(#rim)">
    <g transform={`translate(${LIGHT.x} ${LIGHT.y + st.breathe}) scale(${s * (1 + st.squash)} ${s * (1 - st.squash)})`}>
      <LightPuppet id="light2" face={{...face, look: lookAtPage}} rightHand={st.hand} leftHand={st.holdHand} pen={st.pen}
        notebook={{trail: scribbleTrail(st.write)}} speed={st.speed}/>
    </g>
  </g>;
}

// ---------- Cena 3 ----------
export function MapScene({frame, tl = TL}: SceneProps) {
  const st = lMapAt(frame, tl);
  const {s, rot} = L_MAP;
  const face = {...L_FACE.analitico, look: st.look};
  const ringR = 34 + st.ring * 70;
  return <>
    {st.point > 0 && <g>
      <circle cx={KANTO.x} cy={KANTO.y} r={ringR} fill="none" stroke={C.amber} strokeWidth={7} opacity={(1 - st.ring) * st.point}/>
      <circle cx={KANTO.x} cy={KANTO.y} r={30} fill="none" stroke={C.white} strokeWidth={4} opacity={0.8 * st.point}/>
    </g>}
    <g filter="url(#rim)">
      <g transform={place(st.x, st.y, s, rot)}>
        <LPuppet id="lmapa" face={face} crouch rightHand={st.thumb} rightBend={1} leftHand={st.hand} leftBend={-1}
          pointing={st.point > 0.4 ? 'left' : null}/>
      </g>
    </g>
  </>;
}

// ---------- Cena 4 ----------
export function CloseScene({frame, tl = TL}: SceneProps) {
  const st = closeAt(frame, tl);
  const face = mixFace(LIGHT_FACE.raiva, LIGHT_FACE.choque, st.shock);
  const s = CLOSE.s * st.push;
  return <g mask="url(#close-fade)">
    <g filter="url(#rim)">
      <g transform={place(CLOSE.x + st.shake, CLOSE.y, s)}>
        <LightPuppet id="close" face={face} arms={false} legs={false}/>
      </g>
    </g>
    {st.shock > 0 && <g opacity={st.shock} filter="url(#rim)">
      <path d="M876 456 l34 -36 M890 522 l42 -12 M204 456 l-34 -36 M190 522 l-42 -12" stroke={C.white} strokeWidth={9} strokeLinecap="round"/>
      <path d={`M846 ${560 + (1 - st.shock) * 20} q22 34 0 52 q-22 -18 0 -52 Z`} fill="#9fd3ef" stroke={C.ink} strokeWidth={5}/>
    </g>}
  </g>;
}

// ---------- Cena 5 ----------
// O buraco vem do rig genérico (rig/Buraco.tsx, rig/cavar.ts, rig/Pa.tsx); só o Light é pele Death Note.
export function HoleScene({frame, tl = TL}: SceneProps) {
  const st = holeAt(frame, tl);
  const g = HOLE_GEOM;
  const s = HOLE_LIGHT.s;
  const sh = st.shovel;
  const face = {...LIGHT_FACE.raiva, look: [0.4, 0.6] as Pt};
  return <>
    <g filter="url(#rim)"><BuracoFundo g={g} id="buraco"/></g>
    <Ocupante g={g} id="buraco">
      <g filter="url(#rim)">
        <g transform={place(HOLE_LIGHT.x, st.y, s)}>
          <LightPuppet id="buraco" face={face} rightHand={st.upperHand} leftHand={st.lowerHand} legs={false}
            held={<Pa top={sh.top} blade={sh.blade} dirt={st.dirtOnBlade}/>}/>
        </g>
      </g>
    </Ocupante>
    <BuracoFrente g={g}/>
    <g filter="url(#rim)">
      <Torroes g={g} from={toScreen(shovelAt(0.06).blade, HOLE_LIGHT.x, st.y, s, 0)} throws={throwsAt(st.digFrame, st.cycle, DIG.period)}/>
    </g>
  </>;
}

// ---------- Cena 6 ----------
export function LupaScene({frame, tl = TL}: SceneProps) {
  const st = lupaAt(frame, tl);
  const face = mixFace(L_FACE.analitico, L_FACE.vitorioso, st.smirk);
  const {x, y, s, rot} = L_LUPA;
  const pop = st.arrow === 0 ? 0 : 0.6 + 0.4 * st.arrow + Math.sin(Math.PI * st.arrow) * 0.1;
  const ay = ARROW.y + st.bob * 26;
  return <>
    <g filter="url(#rim)">
      <g transform={place(x, y, s, rot)}>
        <LPuppet id="llupa" face={{...face, look: st.look}} rightHand={st.lensHand} leftHand={st.pocketHand} pocket
          lens={{hand: st.lensHand, center: st.lensCenter, r: 56}}/>
      </g>
    </g>
    {pop > 0 && <g filter="url(#rim)" transform={`translate(${ARROW.x} ${ay}) scale(${pop})`}>
      <path d="M-26 0 H26 V96 H66 L0 170 L-66 96 H-26 Z" fill={C.amber} stroke={C.ink} strokeWidth={7} strokeLinejoin="round"/>
    </g>}
  </>;
}

export const SCENE_VIEWS = {tv: TvScene, light: LightScene, mapa: MapScene, close: CloseScene, buraco: HoleScene, lupa: LupaScene};
export {CLOSE};
