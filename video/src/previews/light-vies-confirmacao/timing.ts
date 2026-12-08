export const FPS = 30;
export const C = {paper: '#F2EEE6', ink: '#25292D', muted: '#6C6A64', red: '#A94335', gold: '#C08A37', blue: '#3D6979', line: '#D4CDBF'} as const;
export const FRAMES = 900;
export const BEATS = [0, 240, 510, 735, FRAMES] as const;
export const ACTOR = {x: 140, y: 244, scale: 0.84} as const;
export const NOTEBOOK = {x: 452, y: 450, width: 166, height: 90} as const;
export const WRITING = [[396, 260], [401, 264], [408, 263], [401, 271], [409, 275], [399, 281]] as const;
const writingLengths = WRITING.slice(1).map((point, i) => Math.hypot(point[0] - WRITING[i][0], point[1] - WRITING[i][1]));

export const ramp = (frame: number, from: number, to: number) => {
  const t = Math.max(0, Math.min(1, (frame - from) / (to - from)));
  return t * t * (3 - 2 * t);
};

export function writingPoint(progress: number): [number, number] {
  let distance = Math.max(0, Math.min(1, progress)) * writingLengths.reduce((sum, length) => sum + length, 0);
  for (let index = 0; index < writingLengths.length; index++) {
    const length = writingLengths[index];
    if (distance <= length || index === writingLengths.length - 1) {
      const t = Math.min(1, distance / length);
      const start = WRITING[index];
      const end = WRITING[index + 1];
      return [start[0] + (end[0] - start[0]) * t, start[1] + (end[1] - start[1]) * t];
    }
    distance -= length;
  }
  throw new Error('trajeto de escrita vazio');
}

export function directionAt(frame: number) {
  if (!Number.isInteger(frame) || frame < 0 || frame >= FRAMES) throw new RangeError('frame fora do piloto');
  const beat = frame < BEATS[1] ? 0 : frame < BEATS[2] ? 1 : frame < BEATS[3] ? 2 : 3;
  const reach = ramp(frame, 290, 335);
  const write = ramp(frame, 345, 415);
  const withdraw = ramp(frame, 433, 467);
  const point = writingPoint(write);
  const rest = [342, 340];
  const hand = point.map((value, i) => rest[i] + (value - rest[i]) * reach * (1 - withdraw)) as [number, number];
  return {
    beat, reach, write, withdraw, hand,
    anger: ramp(frame, 190, 242),
    tv: ramp(frame, 125, 160),
    signalLost: ramp(frame, 438, 450),
    search: ramp(frame, 550, 650),
    expression: frame < 205 ? 'happy' : frame < 430 ? 'angry' : frame < 510 ? 'happy' : 'surprised',
    look: [frame < 290 ? 0.9 : frame < 433 ? 0.55 : -0.1, frame >= 290 && frame < 433 ? 1 : 0.1] as [number, number],
    penVisible: frame >= 310 && frame < 467,
    caption: frame < 125 ? 'Ele não precisava responder.' : frame < 240 ? 'Um desafio público chama sua atenção.'
      : frame < 345 ? 'A irritação vem antes do gesto.' : frame < 510 ? 'A decisão deixa uma pista.'
        : frame < 735 ? 'A transmissão ajuda a restringir a busca.' : 'Esse foi só o primeiro erro.',
  } as const;
}

export const penPoint = (hand: readonly number[]) => ({
  x: ACTOR.x + hand[0] * ACTOR.scale + 5,
  y: ACTOR.y + hand[1] * ACTOR.scale + 14,
});
