// Boca cantando, batida e corpo. Os tempos vêm da onda da música (musica.py), em segundos da música; INI é onde o vídeo começa.
import * as THREE from "three";
import { piscar, sacadas, MAOS } from "./ator.js";
import { EXP } from "./expressoes.js";
import { chave, rad, ruido, lim, lerp, suave, entre, mod } from "./util.js";

export const INI = 9.28, FIM = 40.78, DUR = FIM - INI, BPM = 104.3, FASE = 0.503;
export const m = (s) => s - INI; // da música para o vídeo
const P = 60 / BPM;
export const fase = (t) => (t + INI - FASE) / P;
export const batida = (n) => FASE + n * P - INI; // n = 31 é a primeira do teste
export const golpe = (t) => Math.pow(0.5 + 0.5 * Math.cos(2 * Math.PI * fase(t)), 2); // 1 na batida, 0 no meio

// sílabas: [começo, som]; lidas no espectrograma da música (canto no centro do estéreo), conferidas com a grade da batida
const tava = (q) => [[q, "s"], [q + 0.06, "u"], [q + 0.17, "s"], [q + 0.25, "t"], [q + 0.30, "a"], [q + 0.41, "f"], [q + 0.46, "a"], [q + 0.53, "t"], [q + 0.60, "e"], [q + 0.80, "e"], [q + 0.90, "s"], [q + 1.02, "x"]];
const custava = (q) => ({ quem: "atendente", fim: m(q + 1.09), palavras: [["Custava", m(q + 0.03)], ["10!", m(q + 0.55)]], linhas: [2], sons: tava(q) });
export const FRASES = [
  { quem: "cliente", fim: m(11.38), palavras: [["A", m(9.30)], ["barra", m(9.66)], ["de", m(9.95)], ["200 g", m(10.09)]], linhas: [3, 1],
    sons: [[9.30, "a"], [9.56, "p"], [9.67, "a"], [9.81, "t"], [9.84, "a"], [9.93, "t"], [9.96, "i"], [10.05, "t"], [10.10, "u"], [10.21, "s"], [10.29, "en"], [10.48, "t"], [10.53, "u"], [10.60, "s"], [10.68, "g"], [10.73, "a"], [10.95, "p"], [11.01, "a"], [11.17, "s"], [11.28, "x"]] },
  custava(11.43),
  { quem: "cliente", fim: m(15.98), palavras: [["Ficou", m(14.00)], ["com", m(14.47)], ["150", m(14.62)]], linhas: [2, 1],
    sons: [[13.98, "f"], [14.03, "i"], [14.15, "g"], [14.30, "o"], [14.42, "g"], [14.47, "o"], [14.60, "s"], [14.74, "en"], [14.92, "t"], [15.03, "i"], [15.12, "s"], [15.19, "i"], [15.36, "g"], [15.46, "en"], [15.65, "t"], [15.74, "a"], [15.90, "x"]] },
  custava(16.04),
  { quem: "cliente", fim: m(20.58), palavras: [["Depois", m(18.605)], ["ficou", m(19.35)], ["com", m(19.65)], ["100", m(19.80)]], linhas: [2, 2],
    sons: [[18.58, "t"], [18.62, "e"], [18.74, "p"], [18.91, "o"], [19.10, "i"], [19.20, "s"], [19.32, "f"], [19.37, "i"], [19.45, "g"], [19.50, "o"], [19.61, "g"], [19.66, "o"], [19.79, "s"], [19.95, "en"], [20.32, "i"], [20.44, "x"]] },
  custava(20.66),
  { quem: "cliente", fim: m(25.20), palavras: [["Agora", m(23.205)], ["tem", m(24.10)], ["80", m(24.40)]], linhas: [2, 1],
    sons: [[23.20, "a"], [23.42, "g"], [23.52, "oh"], [23.79, "t"], [23.83, "a"], [23.95, "t"], [24.11, "en"], [24.38, "o"], [24.49, "i"], [24.57, "t"], [24.68, "en"], [24.88, "t"], [24.97, "a"], [25.22, "x"]] },
  { quem: "atendente", fim: m(27.10), palavras: [["Continua", m(25.27)], ["10!", m(26.70)]], linhas: [2],
    sons: [[25.24, "g"], [25.29, "o"], [25.48, "t"], [25.57, "i"], [25.80, "t"], [25.88, "u"], [26.36, "u"], [26.43, "a"], [26.66, "t"], [26.74, "e"], [26.98, "s"], [27.08, "x"]] },
  { quem: "todos", fim: m(28.38), palavras: [["A", m(27.185)], ["etiqueta", m(27.30)], ["não", m(27.83)], ["mudou", m(28.00)]], linhas: [2, 2],
    sons: [[27.15, "a"], [27.28, "e"], [27.37, "t"], [27.42, "i"], [27.51, "g"], [27.56, "e"], [27.67, "t"], [27.72, "a"], [27.81, "t"], [27.85, "a"], [27.93, "o"], [27.98, "p"], [28.02, "u"], [28.09, "t"], [28.14, "o"], [28.37, "x"]] },
  { quem: "todos", fim: m(29.68), palavras: [["Foi", m(28.425)], ["a", m(28.57)], ["barra", m(28.70)], ["que", m(29.00)], ["encolheu", m(29.12)]], linhas: [3, 2],
    sons: [[28.40, "f"], [28.45, "o"], [28.52, "i"], [28.58, "a"], [28.68, "p"], [28.74, "a"], [28.85, "t"], [28.88, "a"], [28.95, "g"], [29.01, "e"], [29.12, "en"], [29.25, "g"], [29.31, "oh"], [29.42, "t"], [29.46, "e"], [29.55, "u"], [29.68, "x"]] },
  { quem: "todos", fim: m(31.52), palavras: [["E", m(29.735)], ["quem", m(29.85)], ["pagou", m(30.10)], ["a", m(30.56)], ["diferença?", m(30.70)]], linhas: [3, 2],
    sons: [[29.71, "i"], [29.80, "g"], [29.87, "en"], [30.02, "p"], [30.13, "a"], [30.26, "g"], [30.31, "o"], [30.54, "a"], [30.68, "t"], [30.73, "i"], [30.81, "f"], [30.88, "e"], [31.01, "t"], [31.05, "en"], [31.21, "s"], [31.31, "a"], [31.45, "x"]] },
  { quem: "todos", fim: m(32.40), grande: "EU!", palavras: [["Eu!", m(31.595)]], linhas: [1], sons: [[31.57, "e"], [31.80, "e"], [31.92, "u"], [32.12, "u"], [32.20, "x"]] },
  { quem: "todos", fim: m(34.28), grande: "REDUFLAÇÃO", palavras: [["Isso", m(32.485)], ["é", m(32.75)], ["reduflação", m(33.02)]], linhas: [2, 1],
    sons: [[32.44, "i"], [32.62, "s"], [32.70, "u"], [32.76, "e"], [32.99, "t"], [33.04, "e"], [33.28, "t"], [33.34, "u"], [33.48, "f"], [33.60, "a"], [33.77, "s"], [33.92, "a"], [34.08, "o"], [34.22, "x"]] },
  { quem: "todos", fim: m(35.26), palavras: [["Menos", m(34.325)], ["na", m(34.78)], ["mão", m(35.04)]], linhas: [3],
    sons: [[34.32, "p"], [34.38, "e"], [34.60, "t"], [34.65, "u"], [34.72, "s"], [34.80, "a"], [34.96, "p"], [35.06, "a"], [35.20, "o"], [35.28, "x"]] },
  { quem: "todos", fim: m(37.58), palavras: [["Olha", m(35.305)], ["o", m(35.50)], ["preço", m(35.63)], ["do", m(36.04)], ["quilo", m(36.20)]], linhas: [2, 3],
    sons: [[35.28, "oh"], [35.36, "t"], [35.41, "a"], [35.50, "u"], [35.58, "p"], [35.66, "e"], [35.86, "s"], [35.94, "u"], [36.02, "t"], [36.07, "u"], [36.14, "g"], [36.22, "i"], [36.34, "t"], [36.38, "u"], [36.52, "x"]] },
  { quem: "todos", fim: m(39.00), palavras: [["Antes", m(37.625)], ["do", m(37.96)], ["cartão!", m(38.18)]], linhas: [2, 1],
    sons: [[37.63, "a"], [37.74, "t"], [37.80, "i"], [37.88, "s"], [37.98, "u"], [38.12, "g"], [38.21, "a"], [38.40, "t"], [38.52, "a"], [38.70, "o"], [38.88, "x"]] },
];
const dois = (n, w) => ({ [`${n}Left`]: w, [`${n}Right`]: w });
export const BOCA = {
  x: {},
  a: { jawOpen: 0.48, ...dois("mouthUpperUp", 0.30), ...dois("mouthLowerDown", 0.05), ...dois("mouthStretch", 0.15) },
  en: { jawOpen: 0.34, ...dois("mouthUpperUp", 0.35), ...dois("mouthStretch", 0.35), ...dois("mouthSmile", 0.25) },
  e: { jawOpen: 0.36, ...dois("mouthUpperUp", 0.40), ...dois("mouthStretch", 0.40), ...dois("mouthSmile", 0.35) },
  i: { jawOpen: 0.24, ...dois("mouthUpperUp", 0.35), ...dois("mouthStretch", 0.45), ...dois("mouthSmile", 0.50) },
  oh: { jawOpen: 0.42, mouthFunnel: 0.70, mouthPucker: 0.25 },
  o: { jawOpen: 0.30, mouthFunnel: 0.75, mouthPucker: 0.45, ...dois("mouthLowerDown", -0.25) },
  u: { jawOpen: 0.24, mouthFunnel: 0.60, mouthPucker: 0.75, ...dois("mouthLowerDown", -0.2) },
  p: { mouthClose: 0.02, ...dois("mouthPress", 0.5) },
  f: { jawOpen: 0.07, mouthRollLower: 0.65, ...dois("mouthUpperUp", 0.40) },
  s: { jawOpen: 0.11, ...dois("mouthStretch", 0.35), ...dois("mouthUpperUp", 0.30), ...dois("mouthLowerDown", -0.15) },
  t: { jawOpen: 0.17, ...dois("mouthLowerDown", -0.2), ...dois("mouthUpperUp", 0.30), ...dois("mouthStretch", 0.15) },
  g: { jawOpen: 0.17, ...dois("mouthLowerDown", -0.2), ...dois("mouthUpperUp", 0.20) },
};
const DA_BOCA = /^(mouth|jaw)/;
// devolve {pesos, canta}: a forma chega 30 ms antes do som e passa de uma a outra em 80 ms
export function boca(t, quem) {
  for (const f of FRASES) {
    if (f.quem !== quem && f.quem !== "todos") continue; const s = f.sons, a = m(s[0][0]) - 0.09, b = m(s.at(-1)[0]) + 0.05; if (t < a || t > b) continue;
    const pts = [[a, BOCA.x]]; s.forEach(([q, n], i) => { const t0 = m(q) - 0.03; if (i) pts.push([Math.max(pts.at(-1)[0] + 0.005, t0 - 0.045), BOCA[s[i - 1][1]]]); pts.push([Math.max(pts.at(-1)[0] + 0.01, t0 + 0.035), BOCA[n]]); });
    return { pesos: chave(t, pts), canta: Math.min(entre(t, a, a + 0.09), 1 - entre(t, b - 0.12, b)) };
  }
  return { pesos: {}, canta: 0 };
}

export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const cara = (t, lista) => ({ ...chave(t, lista.map(([q, e]) => [q, typeof e === "string" ? EXP[e] : e])) });
export const soma = (...ps) => { const r = {}; for (const p of ps) for (const [k, w] of Object.entries(p)) r[k] = (r[k] || 0) + w; return r; };
// dedos juntos e quase retos por trás da barra, polegar na borda
MAOS.segura = { Index: [-7, -10, -8], Middle: [-9, -11, -8], Ring: [-8, -11, -8], Pinky: [-6, -10, -8], Thumb: [-14, -4, 6, 8] };
MAOS.palma = { Index: [3, 7, 4], Middle: [2, 7, 4], Ring: [4, 8, 5], Pinky: [6, 10, 6], Thumb: [4, 2, 4, 4] };

// piscadas na troca de plano ou no meio do instrumental, fora do canto em primeiro plano
const PISCA_C = [12.7, 14.52, 17.6, 18.30, 22.4, 22.9, 28.38, 30.6, 36.6, 38.9].map(m), PISCA_A = [10.2, 13.0, 15.6, 17.0, 20.5, 22.0, 24.3, 28.40, 32.42, 37.55, 39.3].map(m);
MAOS.cartao = { Index: [24, 26, 10], Middle: [28, 30, 12], Ring: [34, 36, 16], Pinky: [38, 38, 18], Thumb: [26, 6, 6, 4] };
MAOS.maquina = { Index: [16, 24, 16], Middle: [16, 26, 16], Ring: [18, 26, 16], Pinky: [20, 26, 16], Thumb: [-10, 0, 14, 12] };
MAOS.aberta2 = { Index: [-2, 3, 2], Middle: [-1, 3, 2], Ring: [0, 4, 3], Pinky: [2, 6, 4], Thumb: [-10, -4, 0, 0] };

const ROSTO = /cabeca|eyebrow|eyelash|high-poly|teeth|short0/;
export function criarElenco({ cliente, atendente, bone }) {
  const vivo = new Map([[cliente, { nome: "cliente", pisca: PISCA_C, sac: sacadas(DUR, 5), s: 1 }], [atendente, { nome: "atendente", pisca: PISCA_A, sac: sacadas(DUR, 41), s: 4 }]]);
  for (const a of vivo.keys()) a.partesRosto = a.malhas.filter((x) => ROSTO.test(x.name) || /eyebrow|eyelash|high-poly|short0/.test(x.material.name)).map((x) => [x, x.visible]);
  // o = { x, z, yaw, tr, alvo, opc, expr, maos(L), semRosto, ginga (0 a 1), pe: lado que bate }; maos recebe L = {p, d}: ponto
  // e direção no eixo do ator (esquerda, altura, frente), já com o balanço do corpo
  function por(a, t, o) {
    const me = vivo.get(a), r = ruido(t, me.s), G = o.ginga ?? 1, gp = golpe(t), lado2 = Math.cos(Math.PI * fase(t)) * me.lado, desce = 0.026 * gp * G; a.obj.visible = true;
    a.obj.position.set(o.x, 0, o.z); a.obj.rotation.set(0, rad(o.yaw), 0); a.base({ Idle_Loop: [1, t * 0.9 + me.s] }); // o clipe parado dobra demais o joelho: da cintura para baixo vale a pose em pé do modelo
    for (const [b, bp, bq] of a.repouso) if (/Hips|UpLeg|Leg$|Foot|Toe/.test(b.name)) { b.position.copy(bp); b.quaternion.copy(bq); } a.obj.updateMatrixWorld(true);
    const pes = ["Left", "Right"].map((l) => a.ponto(`${l}Foot`)), { frente, esq } = a.eixos();
    a.obj.position.y = -desce - 0.004; a.obj.position.addScaledVector(esq, 0.012 * lado2 * G); a.obj.updateMatrixWorld(true);
    ["Left", "Right"].forEach((l, i) => { const ergue = l === (o.pe || "Right") ? (1 - gp) * G : 0; a.pisar(l, pes[i].clone().add(V(0, 0.012 * ergue, 0))); if (ergue) a.girar(a.ossos[`${l}Foot`], new THREE.Quaternion().setFromAxisAngle(esq, rad(-15 * ergue))); });
    const tr = o.tr || {}; a.tronco({ inclina: (tr.inclina || 0) + r * 0.6 + 2.2 * gp * G, torce: (tr.torce || 0) + r * 0.5, pende: (tr.pende || 0) + 2.6 * lado2 * G, ombros: (tr.ombros || 0) + 2.2 * (1 - gp) * G });
    const olhos = a.olhar(o.alvo, { parte: 0.75, ...o.opc, aceno: (o.opc?.aceno || 0) + 3.5 * gp * G, tomba: (o.opc?.tomba || 0) + 2.5 * lado2 * G, desvio: me.sac(t) });
    const bal = V(0, -desce, 0).addScaledVector(esq, 0.012 * lado2 * G), L = { p: (e, y, f) => V(o.x, y, o.z).addScaledVector(esq, e).addScaledVector(frente, f).add(bal), d: (e, y, f) => V(0, y, 0).addScaledVector(esq, e).addScaledVector(frente, f) };
    const maos = o.maos ? o.maos(L) : {};
    for (const l of ["Left", "Right"]) { const h = maos[l], s = l === "Left" ? 1 : -1; if (!h) { a.mao(l, "relaxada"); continue; } a.alcancar(l, { ...h, polo: h.polo || L.d(0.6 * s, -0.8, -0.3) }); a.mao(l, h.pose || "relaxada", h.outra, h.k || 0); }
    const { pesos, canta } = boca(t, me.nome), expr = { ...(o.expr || EXP.neutro) }; for (const k in expr) if (DA_BOCA.test(k)) expr[k] *= 1 - (/Smile/.test(k) ? 0.45 : 0.85) * canta;
    const b = piscar(t, me.pisca), rosto = soma(olhos, expr, pesos, { browInnerUp: 0.5 * canta * (pesos.jawOpen || 0) });
    for (const l of ["Left", "Right"]) { rosto[`eyeBlink${l}`] = Math.max(rosto[`eyeBlink${l}`] || 0, b * (1 - 0.24 * Math.min(1, rosto[`cheekSquint${l}`] || 0))); for (const n of ["eyeWide", "eyeSquint", "eyeLookDown"]) rosto[n + l] = (rosto[n + l] || 0) * (1 - b); }
    a.rosto(rosto, canta); a.ultimaBoca = rosto; a.ultimaPisca = o.semRosto ? 0 : b;
    for (const x of a.malhas) if (x.material.userData.pisca) x.material.userData.pisca.value = suave(lim(b * 2.5));
    for (const [x, v] of a.partesRosto) x.visible = v && !o.semRosto; if (a === atendente && bone) bone.visible = !o.semRosto;
  }
  vivo.get(cliente).lado = 1; vivo.get(atendente).lado = -1; // de frente um para o outro, pendem para o mesmo lado da câmera
  return { por, esconder: (a) => { a.obj.visible = false; } };
}
export { suave, lim, lerp, mod };
