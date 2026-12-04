// Pele Death Note: as expressões de Light, L e do apresentador, nos parâmetros do rosto genérico (rig/rosto.tsx).
// O resto deste arquivo só reexporta o rig, para os imports antigos continuarem valendo.
import type {Face} from './rig/rosto';

export {Brow, Eye, MouthShape, mixFace, poly} from './rig/rosto';
export type {Face, Mouth} from './rig/rosto';
export {Limb, handOf} from './rig/membros';

export const LIGHT_FACE: Record<'confiante' | 'raiva' | 'choque', Face> = {
  confiante: {brow: [6, -10], browLift: 0, lid: 0.4, slant: 0.08, lower: 0.14, wide: 1, pupil: 1, look: [0.3, 0.05],
    mouth: {lx: -26, ly: 6, rx: 28, ry: -6, curve: 5, open: 0}},
  raiva: {brow: [26, 26], browLift: 8, lid: 0.42, slant: 0.55, lower: 0.28, wide: 0.95, pupil: 0.9, look: [0, 0.15],
    mouth: {lx: -22, ly: 10, rx: 22, ry: 10, curve: -9, open: 0}},
  choque: {brow: [-16, -16], browLift: -20, lid: 0, slant: 0, lower: 0, wide: 1.38, pupil: 0.45, look: [0, 0],
    mouth: {lx: -12, ly: 8, rx: 12, ry: 8, curve: -9, open: 24}},
};
export const L_FACE: Record<'analitico' | 'vitorioso', Face> = {
  analitico: {brow: [0, 0], browLift: 0, lid: 0, slant: 0, lower: 0, wide: 1, pupil: 1, look: [0, 0],
    mouth: {lx: -15, ly: 14, rx: 15, ry: 14, curve: 0, open: 0}},
  vitorioso: {brow: [0, 0], browLift: 0, lid: 0.14, slant: -0.06, lower: 0.06, wide: 1, pupil: 1, look: [0, 0],
    mouth: {lx: -15, ly: 15, rx: 17, ry: 7, curve: 2, open: 0}},
};
export const PRESENTER_FACE: Face = {brow: [12, 12], browLift: 2, lid: 0.18, slant: 0.15, lower: 0, wide: 1, pupil: 1,
  look: [0, 0], mouth: {lx: -14, ly: 24, rx: 14, ry: 24, curve: -6, open: 0}};
