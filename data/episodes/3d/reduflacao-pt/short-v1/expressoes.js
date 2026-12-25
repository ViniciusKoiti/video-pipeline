// Expressões prontas, em pesos das formas ARKit do MPFB. Exageradas de propósito: têm de ler numa tela de celular.
// As formas de sobrancelha do MPFB são tímidas, então os pesos delas passam de 1; peso negativo em mouthLowerDown sobe o
// lábio de baixo e esconde a arcada inferior.
const dois = (n, w) => ({ [`${n}Left`]: w, [`${n}Right`]: w });
export const EXP = {
  neutro: { ...dois("mouthSmile", 0.08) },
  esperto: { mouthSmileLeft: 0.95, mouthSmileRight: 0.30, cheekSquintLeft: 0.6, cheekSquintRight: 0.15, eyeSquintLeft: 0.5, eyeSquintRight: 0.2, browOuterUpRight: 1.7, browInnerUp: 0.2, browDownLeft: 0.5, mouthDimpleLeft: 0.5 },
  encantado: { ...dois("mouthSmile", 0.95), ...dois("mouthDimple", 0.3), ...dois("cheekSquint", 0.4), browInnerUp: 2.1, ...dois("browOuterUp", 1.5), ...dois("eyeWide", 0.8), jawOpen: 0.28, ...dois("mouthUpperUp", 0.30), ...dois("mouthLowerDown", -0.2) },
  // sorriso de quem gostou do que viu: bochecha sobe e fecha um pouco o olho, dente quase não aparece
  contente: { ...dois("mouthSmile", 0.82), ...dois("mouthDimple", 0.25), ...dois("cheekSquint", 0.9), ...dois("eyeSquint", 0.10), browInnerUp: 0.7, ...dois("browOuterUp", 0.6), jawOpen: 0.03 },
  alegre: { ...dois("mouthSmile", 0.85), ...dois("cheekSquint", 0.6), ...dois("eyeSquint", 0.25), browInnerUp: 0.6, ...dois("browOuterUp", 0.6), jawOpen: 0.08 },
  murcho: { browInnerUp: 2.1, ...dois("mouthFrown", 0.95), mouthShrugLower: 0.45, ...dois("eyeBlink", 0.14) },
  preocupado: { browInnerUp: 2.2, ...dois("browDown", 0.1), ...dois("mouthStretch", 0.6), ...dois("mouthFrown", 0.6), ...dois("eyeWide", 0.6), jawOpen: 0.06, ...dois("mouthLowerDown", 0.15), ...dois("mouthUpperUp", 0.15) },
  desejo: { browInnerUp: 1.8, ...dois("browOuterUp", 0.8), ...dois("eyeWide", 0.6), ...dois("mouthSmile", 0.35), jawOpen: 0.12 },
  cheio: { cheekPuff: 1.6, browInnerUp: 2.1, ...dois("eyeWide", 0.3), mouthPucker: 0.25, ...dois("mouthPress", 0.4), ...dois("mouthFrown", 0.6) },
  sofrido: { cheekPuff: 1.45, browInnerUp: 2.0, ...dois("browDown", 0.3), ...dois("eyeSquint", 0.7), ...dois("eyeBlink", 0.30), ...dois("mouthPress", 0.5), ...dois("mouthFrown", 0.6) },
  suspiro: { browInnerUp: 1.9, ...dois("eyeBlink", 0.75), mouthFunnel: 0.45, mouthPucker: 0.5, jawOpen: 0.10, cheekPuff: 0.25, ...dois("mouthLowerDown", -0.35) },
  surpresa: { browInnerUp: 2.8, ...dois("browOuterUp", 1.0), ...dois("eyeWide", 1.0), jawOpen: 0.46, mouthFunnel: 0.25, ...dois("mouthUpperUp", 0.12), ...dois("mouthLowerDown", -0.55) },
  // boca aberta de quem leva susto: arcada de cima à mostra, menos aberta que a "surpresa"
  susto: { browInnerUp: 2.8, ...dois("browOuterUp", 1.0), ...dois("eyeWide", 1.0), jawOpen: 0.40, mouthFunnel: 0.08, ...dois("mouthUpperUp", 0.55), ...dois("mouthLowerDown", -0.30), ...dois("mouthStretch", 0.12) },
  resignado: { browInnerUp: 1.6, ...dois("mouthSmile", 0.2), ...dois("mouthPress", 0.5), ...dois("eyeBlink", 0.2), mouthShrugLower: 0.35 },
};
