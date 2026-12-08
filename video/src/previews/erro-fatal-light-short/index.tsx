import React from 'react';
import {AbsoluteFill, Composition, Img, registerRoot, staticFile, useCurrentFrame} from 'remotion';
import '../../theme'; // carrega a Inter local (sem rede), como o resto do template
import {C, FPS, FRAMES, HEIGHT, KANTO, PROPOSED, RESERVED, WIDTH, mapScale, sceneAt} from './timing';
import {SCENE_VIEWS} from './scenes';
import {ShortDefs} from './defs';

type Props = {preview: boolean};

// Fundo só da prévia: escuro como o Short atual e, na cena 3, o mapa do kit com o mesmo push_in (1 → 1,25 no foco).
function PreviewBackdrop({frame}: {frame: number}) {
  const scene = sceneAt(frame);
  return <AbsoluteFill style={{background: C.bg}}>
    {scene.id === 'mapa' && <Img src={staticFile('mapa-kanto-v.png')} style={{width: WIDTH, height: HEIGHT,
      transform: `scale(${mapScale(frame)})`, transformOrigin: `${KANTO.focus[0] * 100}% ${KANTO.focus[1] * 100}%`}}/>}
  </AbsoluteFill>;
}

function Guides({frame}: {frame: number}) {
  const id = sceneAt(frame).id;
  const bands = [...RESERVED.map((b) => ({...b, color: '#8a93a3', label: `kit: ${b.name}`})),
    ...PROPOSED.map((b) => ({...b, color: C.amber, label: `kit: ${b.name}`}))]
    .filter((b) => (b.scenes as readonly string[]).includes(id));
  return <svg width={WIDTH} height={HEIGHT} style={{position: 'absolute', inset: 0}}>
    {bands.map((b) => <g key={b.label} opacity={0.55}>
      <rect x={60} y={Math.max(b.y0, 288)} width={880} height={b.y1 - Math.max(b.y0, 288)} fill="none" stroke={b.color}
        strokeWidth={3} strokeDasharray="14 12" rx={10}/>
      <text x={78} y={Math.max(b.y0, 288) + 34} fill={b.color} fontFamily="Inter" fontWeight={700} fontSize={24}>{b.label}</text>
    </g>)}
  </svg>;
}

export function LightShortLayer({preview}: Props) {
  const frame = useCurrentFrame();
  const scene = sceneAt(frame);
  const View = SCENE_VIEWS[scene.id];
  const opacity = Math.min(scene.enter, scene.exit);
  const lift = (1 - scene.enter) * 40;
  return <AbsoluteFill>
    {preview && <PreviewBackdrop frame={frame}/>}
    {preview && <Guides frame={frame}/>}
    <svg width={WIDTH} height={HEIGHT} style={{position: 'absolute', inset: 0}}>
      <defs><ShortDefs frame={frame}/></defs>
      <g opacity={opacity} transform={`translate(0 ${lift})`}>
        <View frame={frame}/>
      </g>
    </svg>
  </AbsoluteFill>;
}

registerRoot(() => <Composition id="LightShortCamada" component={LightShortLayer} durationInFrames={FRAMES} fps={FPS}
  width={WIDTH} height={HEIGHT} defaultProps={{preview: false}}/>);
