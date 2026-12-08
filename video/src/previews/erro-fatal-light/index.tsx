import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame} from 'remotion';
import '../../theme'; // Inter local, sem rede
import {ShortDefs} from '../erro-fatal-light-short/defs';
import {C} from '../erro-fatal-light-short/timing';
import {FPS, FRAMES, HEIGHT, WIDTH, momentAt} from './timing';
import {Abertura, Canto, Giz, Larga, Lupa59, Pergunta, Retomada, TextoDaCena} from './scenes';
import {Anime, TextoAnime} from './anime';

// Camada dos bonecos do longo (16:9). Fora dos momentos, quadro vazio (alfa 0). Nos momentos de tela cheia, a camada traz o
// próprio fundo; o motivo do canto é transparente. `preview` só põe um fundo atrás de quadros soltos (o render.mjs usa a
// prévia do longo atrás do canto).
const VIEWS = {abertura: Abertura, animeA: Anime, canto: Canto, retomada: Retomada, animeB: Anime, larga: Larga, giz: Giz, animeC: Anime,
  pergunta: Pergunta, lupa: Lupa59};

export function LongoCamada() {
  const frame = useCurrentFrame();
  const m = momentAt(frame);
  if (!m) return <AbsoluteFill/>;
  const View = VIEWS[m.id];
  return <AbsoluteFill>
    {m.full && <AbsoluteFill style={{background: C.bg, opacity: m.opacity}}/>}
    <svg width={WIDTH} height={HEIGHT} style={{position: 'absolute', inset: 0}}>
      <defs><ShortDefs frame={frame}/></defs>
      <g opacity={m.opacity}><View frame={frame}/></g>
    </svg>
    {m.full && <AbsoluteFill style={{opacity: m.opacity}}>{m.anime ? <TextoAnime frame={frame}/> : <TextoDaCena frame={frame} moment={m}/>}</AbsoluteFill>}
  </AbsoluteFill>;
}

registerRoot(() => <Composition id="LongoBonecos" component={LongoCamada} durationInFrames={FRAMES} fps={FPS} width={WIDTH}
  height={HEIGHT}/>);
