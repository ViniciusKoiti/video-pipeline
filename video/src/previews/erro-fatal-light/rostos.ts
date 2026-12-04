// Pele Death Note (local): expressões a mais do Light para os momentos do longo, nos mesmos parâmetros do rosto do Short.
import type {Face} from '../erro-fatal-light-short/face';

export const LIGHT_LONGO: Record<'alivio' | 'olhaCima' | 'cimaParaL' | 'humilhado' | 'pensando' | 'grita', Face> = {
  // Larga a pá e respira: sobrancelha solta, sorriso leve.
  alivio: {brow: [-6, -6], browLift: -6, lid: 0.25, slant: -0.05, lower: 0.1, wide: 1, pupil: 1, look: [0, 0.2],
    mouth: {lx: -20, ly: 6, rx: 20, ry: 6, curve: 7, open: 0}},
  // "Esse padrão tem nome": para e olha para cima, como quem percebe.
  olhaCima: {brow: [-10, -10], browLift: -14, lid: 0, slant: 0, lower: 0, wide: 1.15, pupil: 0.8, look: [0.1, -1],
    mouth: {lx: -10, ly: 8, rx: 10, ry: 8, curve: -6, open: 9}},
  // No fecho, olha para o L na beira do buraco.
  cimaParaL: {brow: [-4, -4], browLift: -6, lid: 0.05, slant: 0, lower: 0, wide: 1.05, pupil: 0.9, look: [0.5, -1],
    mouth: {lx: -14, ly: 8, rx: 14, ry: 8, curve: -2, open: 0}},
  // Trechos do anime: humilhado (S10), pensando (S28) e gritando a confissão (S55).
  humilhado: {brow: [-18, -18], browLift: -4, lid: 0.35, slant: -0.1, lower: 0.1, wide: 0.95, pupil: 1, look: [0, 0.8],
    mouth: {lx: -20, ly: 10, rx: 20, ry: 10, curve: -8, open: 0}},
  pensando: {brow: [8, -6], browLift: 0, lid: 0.2, slant: 0, lower: 0, wide: 1, pupil: 1, look: [0.6, -0.7],
    mouth: {lx: -16, ly: 8, rx: 14, ry: 6, curve: 0, open: 0}},
  grita: {brow: [24, 24], browLift: 6, lid: 0.1, slant: 0.3, lower: 0, wide: 1.15, pupil: 0.6, look: [0, 0],
    mouth: {lx: -24, ly: 6, rx: 24, ry: 6, curve: -12, open: 22}},
};
