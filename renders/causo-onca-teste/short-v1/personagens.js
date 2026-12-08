// Personagens articulados da cena: peão (base P5, vaqueiro de couro) e onça (O1) + filhote (O9).
// Esqueleto de grupos com IK de dois ossos (braços e pernas), passada plantada e movimento secundário.
// Tudo é função pura do estado passado (sem relógio). Alvos de mãos e pés em metros, no quadro do peão (obj).
import * as THREE from "three";
const V3 = THREE.Vector3, Q = THREE.Quaternion;
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const sstep = (k) => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };

const grad = (() => { const d = new Uint8Array([70, 70, 80, 255, 150, 150, 160, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const TINTA = new THREE.MeshBasicMaterial({ color: "#070b14", side: THREE.BackSide });
// luz de contorno do luar (fresnel azul) e sombra levemente roxa: o que separa os bichos do fundo escuro
const RIM = { cor: new THREE.Color("#8fb4ff"), k: 0.7 };
const toon = (c, vc = false) => {
  const m = new THREE.MeshToonMaterial({ color: vc ? "#fff" : c, vertexColors: vc, gradientMap: grad, emissive: new THREE.Color("#14182a") });
  m.onBeforeCompile = (sh) => {
    sh.uniforms.rimC = { value: RIM.cor }; sh.uniforms.rimK = { value: RIM.k };
    sh.fragmentShader = "uniform vec3 rimC; uniform float rimK;\n" + sh.fragmentShader.replace("#include <opaque_fragment>",
      `float rim = pow(1.0 - clamp(dot(normalize(vNormal), normalize(vViewPosition)), 0.0, 1.0), 2.4);
       outgoingLight += rimC * smoothstep(0.4, 0.8, rim) * rimK;
       #include <opaque_fragment>`);
  };
  return m;
};
const sph = (r, s = 9) => new THREE.SphereGeometry(r, Math.max(5, Math.round(s * 0.7)), Math.max(3, Math.round(s * 0.42))); // poucas faces (low-poly)
const cil = (a, b, h, s = 7) => new THREE.CylinderGeometry(a, b, h, Math.max(5, s - 1));
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const cone = (r, h, s = 6) => new THREE.ConeGeometry(r, h, s);
const brilha = (c) => new THREE.MeshBasicMaterial({ color: c });
const G = () => new THREE.Group();
function plano(geo, jit = 0) {
  const p = geo.attributes.position;
  if (jit) for (let i = 0; i < p.count; i++) { const k = Math.round((p.getX(i) * 31.7 + p.getY(i) * 17.3 + p.getZ(i) * 11.1) * 100); p.setXYZ(i, p.getX(i) + (hash(k) - 0.5) * jit, p.getY(i) + (hash(k + 1) - 0.5) * jit, p.getZ(i) + (hash(k + 2) - 0.5) * jit); }
  const g = geo.index ? geo.toNonIndexed() : geo; g.computeVertexNormals(); return g;
}
function pintar(g, o) {
  const n = g.attributes.position.count, nor = g.attributes.normal, cor = new Float32Array(n * 3);
  for (let f = 0; f < n / 3; f++) {
    let c = new THREE.Color(o.base);
    if (o.belly && nor.getY(f * 3) < -0.35) c = new THREE.Color(o.belly);
    else if (o.alt && hash(f * 1.7 + (o.seed || 1)) < o.prob) c = new THREE.Color(o.alt);
    c.offsetHSL(0, 0, (hash(f * 3.1 + (o.seed || 1)) - 0.5) * 0.06);
    for (let k = 0; k < 3; k++) cor.set([c.r, c.g, c.b], (f * 3 + k) * 3);
  }
  g.setAttribute("color", new THREE.BufferAttribute(cor, 3));
}
let SOMBRA = false;
function parte(pai, geo, cor, pos = [0, 0, 0], esc = [1, 1, 1], rot = [0, 0, 0], cont = 1.07, jit = 0.012, matIn = null) {
  const g = plano(geo, jit * 1.8), obj = typeof cor === "object";
  if (obj) pintar(g, cor);
  const m = new THREE.Mesh(g, matIn || toon(cor, obj));
  m.position.set(...pos); m.scale.set(...esc); m.rotation.set(...rot); m.castShadow = SOMBRA; pai.add(m);
  if (cont) { const o = new THREE.Mesh(g, TINTA); o.scale.setScalar(cont); m.add(o); }
  return m;
}

// IK de dois ossos: up e lo são grupos (lo filho de up, a L1 abaixo); alvo no mundo; pole = lado do cotovelo/joelho (espaço do pai de up)
function ik2(up, lo, L1, L2, alvo, pole) {
  up.parent.updateWorldMatrix(true, false);
  const d = up.parent.worldToLocal(alvo.clone()).sub(up.position);
  const D = clamp(d.length(), 0.05, L1 + L2 - 1e-3); d.normalize();
  const A = Math.acos(clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1)), Gm = Math.acos(clamp((L2 * L2 + D * D - L1 * L1) / (2 * L2 * D), -1, 1));
  const eixo = new V3().crossVectors(d, pole); if (eixo.lengthSq() < 1e-6) eixo.set(1, 0, 0); eixo.normalize();
  up.quaternion.copy(new Q().setFromAxisAngle(eixo, A).multiply(new Q().setFromUnitVectors(new V3(0, -1, 0), d)));
  lo.quaternion.setFromAxisAngle(eixo.clone().applyQuaternion(up.quaternion.clone().invert()), -(A + Gm));
}
function pisoPlano(lo, pe, yaw) { lo.updateWorldMatrix(true, false); pe.quaternion.copy(lo.getWorldQuaternion(new Q()).invert()).multiply(new Q().setFromAxisAngle(new V3(0, 1, 0), yaw)); }

// ---------- peão ----------
export function criarPeao({ sombra = true } = {}) {
  SOMBRA = sombra;
  const couro = "#7c4a2a", pele = "#d8996a", S = 0.88;
  const obj = G(), raiz = G(), pelve = G(); obj.add(raiz); raiz.add(pelve); raiz.scale.setScalar(S);
  const pat = { base: couro, alt: "#4a2a18", prob: 0.25, seed: 5 };
  parte(pelve, box(0.36, 0.2, 0.24), "#5a3416", [0, 0, 0]);
  const coluna = G(); coluna.position.y = 0.06; pelve.add(coluna);
  parte(coluna, box(0.5, 0.56, 0.28), pat, [0, 0.29, 0]);
  parte(coluna, box(0.06, 0.6, 0.3), "#3a2010", [0.11, 0.3, 0], [1, 1, 1], [0, 0, 0.5]); parte(coluna, box(0.06, 0.6, 0.3), "#3a2010", [-0.11, 0.3, 0], [1, 1, 1], [0, 0, -0.5]);
  const peito = G(); peito.position.y = 0.56; coluna.add(peito);
  parte(peito, cil(0.07, 0.08, 0.1), pele, [0, 0.04, 0]);
  const cab = G(); cab.position.y = 0.09; peito.add(cab);
  parte(cab, sph(0.22, 10), pele, [0, 0.2, 0]);
  parte(cab, sph(0.2, 7), "#6b4a2e", [0, 0.08, 0.05], [1, 0.5, 0.9], [0, 0, 0], 1, 0.015);
  parte(cab, sph(0.03, 5), pele, [0, 0.18, 0.22], [1, 0.9, 1], [0, 0, 0], 1, 0);
  parte(cab, sph(0.23, 8), "#3a2616", [0, 0.25, -0.11], [1, 0.95, 0.95], [0, 0, 0], 1, 0.012);
  for (const l of [-1, 1]) parte(cab, sph(0.04, 6), pele, [l * 0.22, 0.2, 0], [0.5, 1, 0.9], [0, 0, 0], 1, 0);
  const olhos = [], sobr = [];
  for (const l of [-1, 1]) {
    parte(cab, sph(0.045, 8), "#f6f4ee", [l * 0.085, 0.235, 0.185], [1.25, 1.1, 0.5], [0, 0, 0], 0, 0);
    olhos.push(parte(cab, sph(0.03, 8), "#140a06", [l * 0.085, 0.235, 0.2], [1, 1.1, 0.5], [0, 0, 0], 0, 0, brilha("#140a06")));
    sobr.push(parte(cab, box(0.085, 0.018, 0.02), "#3a2210", [l * 0.085, 0.29, 0.19], [1, 1, 1], [0, 0, 0], 0, 0));
  }
  const boca = parte(cab, sph(0.025, 6), "#5a1d12", [0, 0.1, 0.19], [1.4, 0.8, 0.5], [0, 0, 0], 0, 0, brilha("#5a1d12"));
  const chapeu = G(); chapeu.position.set(0, 0.4, 0); cab.add(chapeu);
  parte(chapeu, new THREE.SphereGeometry(0.3, 10, 6, 0, 6.3, 0, 1.6), "#80502c", [0, 0.0, 0], [1, 0.72, 1.05]);
  parte(chapeu, cil(0.46, 0.46, 0.03, 12), "#5f3a1c", [0, -0.02, 0.03], [1, 1, 0.8], [-0.07, 0, 0]);
  const bra = [];
  for (const l of [-1, 1]) {
    const om = G(); om.position.set(l * 0.3, -0.05, 0); peito.add(om);
    parte(om, cil(0.075, 0.065, 0.3, 6), couro, [0, -0.15, 0]);
    const co = G(); co.position.y = -0.3; om.add(co);
    parte(co, cil(0.065, 0.055, 0.3, 6), couro, [0, -0.15, 0]);
    const mao = G(); mao.position.y = -0.31; co.add(mao); parte(mao, sph(0.075, 7), pele);
    bra.push({ om, co, mao });
  }
  const per = [];
  for (const l of [-1, 1]) {
    const q = G(); q.position.set(l * 0.13, -0.06, 0); pelve.add(q);
    parte(q, cil(0.1, 0.085, 0.4, 7), { base: couro, alt: "#4a2a18", prob: 0.25, seed: 3 }, [0, -0.2, 0]);
    const jo = G(); jo.position.y = -0.4; q.add(jo);
    parte(jo, cil(0.085, 0.07, 0.4, 7), { base: couro, alt: "#4a2a18", prob: 0.25, seed: 4 }, [0, -0.2, 0]);
    const pe = G(); pe.position.y = -0.4; jo.add(pe); parte(pe, box(0.15, 0.09, 0.27), "#4a2a14", [0, -0.03, 0.05]);
    per.push({ q, jo, pe });
  }
  return { obj, raiz, pelve, coluna, peito, cab, olhos, sobr, boca, chapeu, bra, per, S };
}
export const PEAO_QUADRIL = 0.835;
// e: x,z,yaw (posição no chão), t, crouch 0..1, headYaw/headPitch (rad), eyeX/eyeY (-1..1), medo 0..1, trem (m), lag (rad, atraso do chapéu),
// maoR/maoL (alvos em metros no quadro do peão), peR/peL (pés), pelveZ
export function posarPeao(P, e) {
  const { x = 0, y = 0, z = 0, yaw = 0, t = 0, crouch = 0, headYaw = 0, headPitch = 0, eyeX = 0, eyeY = 0, medo = 0.5, trem = 0.004, lag = 0,
    maoR = [-0.27, 0.72, 0.03], maoL = [0.27, 0.72, 0.03], peR = [-0.115, 0, 0], peL = [0.115, 0, 0], pelveZ = 0 } = e;
  const ruido = (k, f) => Math.sin(t * f + k) * 0.5 + Math.sin(t * f * 2.3 + k * 1.7) * 0.5;
  P.obj.position.set(x, y, z); P.obj.rotation.y = yaw;
  P.pelve.position.set(0.008 * Math.sin(t * 0.9), PEAO_QUADRIL - 0.22 * crouch + 0.004 * Math.sin(t * 2.2), pelveZ + 0.08 * crouch);
  P.pelve.rotation.set(0, 0, 0.01 * Math.sin(t * 0.9));
  P.coluna.rotation.set(0.34 * crouch + 0.012 * Math.sin(t * 2.2), 0.05 * headYaw, 0);
  P.peito.rotation.set(0.02 * Math.sin(t * 2.2 + 0.4) - 0.06 * crouch, 0.3 * headYaw, 0);
  P.cab.rotation.set(headPitch - 0.2 * crouch + trem * 3 * ruido(1, 9), 0.7 * headYaw + trem * 3 * ruido(2, 11), 0);
  P.chapeu.rotation.set(0.05 * Math.sin(t * 2.2 + 1), 0, -lag * 1.2 + trem * 4 * ruido(3, 8));
  P.olhos.forEach((o, i) => o.position.set((i ? 1 : -1) * 0.085 + eyeX * 0.022, 0.235 + eyeY * 0.012, 0.2));
  P.sobr.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * (0.08 + 0.24 * medo); b.position.y = 0.295 + 0.012 * medo; });
  P.boca.scale.set(1.4, 0.8 + 1.2 * medo, 0.5);
  P.obj.updateMatrixWorld(true);
  const alvo = (v, k) => P.obj.localToWorld(new V3(v[0] + trem * ruido(k, 13), v[1] + trem * ruido(k + 5, 12), v[2] + trem * ruido(k + 9, 14)));
  ik2(P.bra[0].om, P.bra[0].co, 0.3, 0.3, alvo(maoR, 1), new V3(-0.3, -0.4, -0.9));
  ik2(P.bra[1].om, P.bra[1].co, 0.3, 0.3, alvo(maoL, 7), new V3(0.3, -0.4, -0.9));
  [peR, peL].forEach((p, i) => { ik2(P.per[i].q, P.per[i].jo, 0.4, 0.4, P.obj.localToWorld(new V3(...p)), new V3(0, 0, 1)); pisoPlano(P.per[i].jo, P.per[i].pe, yaw); });
  P.obj.updateMatrixWorld(true);
}

// ---------- felino (adulta e filhote) ----------
const brilhoTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const p = c.getContext("2d"), g = p.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(255,240,170,1)"); g.addColorStop(0.2, "rgba(255,190,70,0.7)"); g.addColorStop(1, "rgba(255,120,20,0)"); p.fillStyle = g; p.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const OUROP = { base: "#d9962f", alt: "#2b1807", prob: 0.3, belly: "#f0dba5" };
export const ADULTA = { L: 2.3, W: 0.34, H: 0.42, L1: 0.4, L2: 0.4, hipY: 0.8, headS: 0.27, S: 1, pat: OUROP, olho: "#ffe27a", cauda: 1.4, ct: 0.075, stepH: 0.12 };
export const FILHOTE = { L: 1.05, W: 0.3, H: 0.3, L1: 0.17, L2: 0.17, hipY: 0.34, headS: 0.38, S: 0.55, pat: { base: "#e0a850", alt: "#3a2410", prob: 0.3, belly: "#f4e4b8" }, olho: "#9ae0ff", cauda: 0.65, ct: 0.065, stepH: 0.06, orelha: 1.4 };
export function criarFelino(c, { sombra = false } = {}) {
  SOMBRA = sombra;
  const { L, W, H, L1, L2, headS, S, pat, olho, cauda, ct, orelha = 1 } = c;
  const raiz = G(), corpo = G(); raiz.add(corpo);
  const P = (extra = {}, s = 1) => ({ ...pat, ...extra, seed: s });
  const el = (pai, pos, esc, s) => parte(pai, sph(1, 9), P({}, s), pos, esc, [0, 0, 0], 1.07, 0.015);
  el(corpo, [0, 0, 0], [W, H, L * 0.5], 1); el(corpo, [0, 0, -L * 0.3], [W * 0.95, H * 0.95, L * 0.24], 3);
  const peito = G(); peito.position.set(0, 0.02, L * 0.28); corpo.add(peito); el(peito, [0, 0, 0], [W * 1.08, H * 1.1, L * 0.27], 2);
  const pescoco = G(); pescoco.position.set(0, 0.03, L * 0.2); peito.add(pescoco); el(pescoco, [0, 0, L * 0.08], [W * 0.62, H * 0.66, L * 0.18], 4);
  const cab = G(); cab.position.set(0, 0, L * 0.2); pescoco.add(cab);
  el(cab, [0, 0, headS * 0.5], [headS * 1.1, headS * 0.88, headS], 5);
  parte(cab, sph(1, 6), { ...pat, base: pat.belly, alt: null, seed: 6 }, [0, -headS * 0.22, headS * 1.35], [headS * 0.5, headS * 0.36, headS * 0.5], [0, 0, 0], 1.07, 0);
  parte(cab, sph(headS * 0.14, 5), "#1a0d0a", [0, -headS * 0.1, headS * 1.8], [1.2, 0.8, 0.8], [0, 0, 0], 1, 0);
  const orelhas = [], olhos = [];
  for (const l of [-1, 1]) {
    const o = G(); o.position.set(l * headS * 0.7, headS * 0.85, headS * 0.35); cab.add(o); orelhas.push(o);
    parte(o, cone(headS * 0.3 * orelha, headS * 0.4 * orelha, 5), P({}, 7), [0, 0, 0], [1, 1, 0.55], [0, 0, 0], 1.07, 0);
    const e = parte(cab, sph(headS * 0.17, 8), olho, [l * headS * 0.45, headS * 0.14, headS * 1.32], [1.2, 0.85, 0.6], [0, 0, l * 0.25], 0, 0, brilha(olho));
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: brilhoTex, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false, opacity: 0 })); sp.scale.setScalar(headS * 1.7); e.add(sp);
    parte(cab, sph(headS * 0.07, 5), "#111", [l * headS * 0.45, headS * 0.14, headS * 1.45], [0.4, 1.2, 0.4], [0, 0, 0], 0, 0, brilha("#111"));
    olhos.push({ o: e, s: sp });
  }
  const pernas = [];
  for (const [sx, frente, off] of [[-1, 0, 0], [-1, 1, 0.25], [1, 0, 0.5], [1, 1, 0.75]]) {
    const pai = frente ? peito : corpo, q = G(); q.position.set(sx * W * 0.7, -H * 0.2, frente ? 0 : -L * 0.3); pai.add(q);
    parte(q, cil(0.11 * S, 0.085 * S, L1, 6), P({}, 10 + sx + frente), [0, -L1 / 2, 0], [1, 1, 1], [0, 0, 0], 1.07, 0.01);
    const jo = G(); jo.position.y = -L1; q.add(jo);
    parte(jo, cil(0.085 * S, 0.07 * S, L2, 6), P({}, 12 + sx + frente), [0, -L2 / 2, 0], [1, 1, 1], [0, 0, 0], 1.07, 0.01);
    const pe = G(); pe.position.y = -L2; jo.add(pe); parte(pe, sph(0.11 * S, 6), P({}, 14), [0, 0.0, 0.05 * S], [1, 0.6, 1.5], [0, 0, 0], 1.07, 0);
    pernas.push({ q, jo, pe, sx, frente, off });
  }
  let pai = G(); pai.position.set(0, H * 0.45, -L * 0.5); corpo.add(pai); const segs = [];
  const n = 7, sl = cauda / n;
  for (let i = 0; i < n; i++) {
    const s = G(); s.position.z = i ? -sl : 0; pai.add(s); segs.push(s);
    parte(s, cil(ct - i * ct * 0.07, ct - i * ct * 0.07 + 0.005, sl * 1.1, 6), i === n - 1 ? "#2b1807" : P({ prob: i % 2 ? 0.7 : 0.15 }, 20 + i), [0, 0, -sl * 0.5], [1, 1, 1], [Math.PI / 2, 0, 0], 1.07, 0);
    pai = s;
  }
  return { raiz, corpo, peito, pescoco, cab, orelhas, olhos, pernas, segs, c, g: raiz };
}
// o: x,z,yaw, fase 0..1 (passada), vel (m/s, só para a amplitude), passo (m, comprimento da passada), t, agacha 0..1, cabYaw/cabPitch, alerta, rabo
export function posarFelino(F, { x, z, yaw, fase = 0, vel = 0, passo = 0.5, t = 0, agacha = 0, cabYaw = 0, cabPitch = 0.25, alerta = 0, rabo = 1, corpoYaw = 0 }) {
  const c = F.c, duty = 0.62, Sx = passo * (c.L / 2.3), andando = clamp(vel / 0.25, 0, 1);
  F.raiz.position.set(x, 0, z); F.raiz.rotation.y = yaw;
  F.corpo.position.set(0, c.hipY - 0.06 - agacha * 0.2 * c.S + andando * 0.014 * Math.cos(fase * 4 * Math.PI) + c.H * 0.2, 0);
  F.corpo.rotation.set(0.03 * agacha, 0, andando * 0.025 * Math.sin(fase * 2 * Math.PI));
  F.peito.rotation.set(-0.05 * agacha, andando * 0.07 * Math.sin(fase * 2 * Math.PI) + corpoYaw * 0.3, 0);
  F.pescoco.rotation.set(cabPitch * 0.5 - 0.12 * alerta, cabYaw * 0.45, 0);
  F.cab.rotation.set(cabPitch * 0.5 - 0.12 * alerta + 0.03 * Math.sin(t * 2), cabYaw * 0.55, 0);
  F.orelhas.forEach((o, i) => o.rotation.set(-0.5 * alerta, 0, (i ? -1 : 1) * (0.1 - 0.15 * alerta) + (hash(Math.floor(t * 3) + i) < 0.15 ? 0.3 : 0) * (1 - alerta)));
  F.segs.forEach((s, i) => { s.rotation.x = i === 0 ? 0.35 : -0.2 + 0.2 * Math.sin(t * 1.4 * rabo - i * 0.7); s.rotation.y = 0.3 * Math.sin(t * 1.1 * rabo - i * 0.9) * (0.4 + 0.1 * i); });
  F.raiz.updateMatrixWorld(true);
  F.pernas.forEach((p) => {
    const u = (fase + p.off) % 1, zc = p.frente ? (0.62 * c.L) / 2.3 : (-0.58 * c.L) / 2.3;
    let zz, yy = 0;
    if (u < duty) zz = zc + Sx / 2 - Sx * (u / duty);
    else { const w = (u - duty) / (1 - duty); zz = zc - Sx / 2 + Sx * sstep(w); yy = c.stepH * Math.sin(Math.PI * w) * andando * Math.min(1.6, passo / 0.5); }
    ik2(p.q, p.jo, c.L1, c.L2, F.raiz.localToWorld(new V3(p.sx * c.W * 0.78, yy, zz)), new V3(0, 0, p.frente ? -1 : 1));
    pisoPlano(p.jo, p.pe, yaw);
  });
  F.raiz.updateMatrixWorld(true);
}
