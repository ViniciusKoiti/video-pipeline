// Teste de corpo completo: peão (base P5) e onça (O1) + filhote (O9) com esqueleto, IK, passada plantada e movimento secundário.
// window.renderFrame(f) sem relógio. ?m=peao (540x960) | ?m=onca (960x540). Não é a cena do Short.
import * as THREE from "three";
const V3 = THREE.Vector3, Q = THREE.Quaternion;
const MODO = new URLSearchParams(location.search).get("m") || "peao";
const FPS = 24, DUR = 10;
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const sstep = (k) => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
const kf = (arr, t) => { if (t <= arr[0][0]) return arr[0][1]; for (let i = 0; i < arr.length - 1; i++) { const [t0, v0] = arr[i], [t1, v1] = arr[i + 1]; if (t < t1) return v0 + (v1 - v0) * sstep((t - t0) / (t1 - t0)); } return arr[arr.length - 1][1]; };
const kfv = (arr, t) => new V3(kf(arr.map(([a, v]) => [a, v[0]]), t), kf(arr.map(([a, v]) => [a, v[1]]), t), kf(arr.map(([a, v]) => [a, v[2]]), t));

// ---------- material e primitivas (toon facetado + contorno) ----------
const grad = (() => { const d = new Uint8Array([70, 70, 70, 255, 150, 150, 150, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const TINTA = new THREE.MeshBasicMaterial({ color: "#070b14", side: THREE.BackSide });
const toon = (c, vc = false) => new THREE.MeshToonMaterial({ color: vc ? "#fff" : c, vertexColors: vc, gradientMap: grad });
const sph = (r, s = 9) => new THREE.SphereGeometry(r, s, Math.max(4, Math.round(s * 0.6)));
const cil = (a, b, h, s = 7) => new THREE.CylinderGeometry(a, b, h, s);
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
function parte(pai, geo, cor, pos = [0, 0, 0], esc = [1, 1, 1], rot = [0, 0, 0], cont = 1.07, jit = 0.012, matIn = null) {
  const g = plano(geo, jit), obj = typeof cor === "object";
  if (obj) pintar(g, cor);
  const m = new THREE.Mesh(g, matIn || toon(cor, obj));
  m.position.set(...pos); m.scale.set(...esc); m.rotation.set(...rot); pai.add(m);
  if (cont) { const o = new THREE.Mesh(g, TINTA); o.scale.setScalar(cont); m.add(o); }
  return m;
}

// ---------- IK de dois ossos (alvo em coordenadas do mundo) ----------
function ik2(up, lo, L1, L2, alvo, pole) {
  up.parent.updateWorldMatrix(true, false);
  const d = up.parent.worldToLocal(alvo.clone()).sub(up.position);
  const max = L1 + L2 - 1e-3; let D = clamp(d.length(), 0.05, max); d.normalize();
  const A = Math.acos(clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1)), Gm = Math.acos(clamp((L2 * L2 + D * D - L1 * L1) / (2 * L2 * D), -1, 1));
  const eixo = new V3().crossVectors(d, pole); if (eixo.lengthSq() < 1e-6) eixo.set(1, 0, 0); eixo.normalize();
  const base = new Q().setFromUnitVectors(new V3(0, -1, 0), d);
  up.quaternion.copy(new Q().setFromAxisAngle(eixo, A).multiply(base));
  const eixoLocal = eixo.clone().applyQuaternion(up.quaternion.clone().invert());
  lo.quaternion.setFromAxisAngle(eixoLocal, -(A + Gm));
}
function pisoPlano(lo, pe, yaw) { lo.updateWorldMatrix(true, false); pe.quaternion.copy(lo.getWorldQuaternion(new Q()).invert()).multiply(new Q().setFromAxisAngle(new V3(0, 1, 0), yaw)); }

// ---------- peão (base P5: vaqueiro de couro) ----------
function criarPeao() {
  const couro = "#9a5a26", pele = "#c88a60", S = 0.88;
  const raiz = G(), pelve = G(); raiz.add(pelve); raiz.scale.setScalar(S);
  const pat = { base: couro, alt: "#6a3a14", prob: 0.25, seed: 5 };
  parte(pelve, box(0.36, 0.2, 0.24), "#5a3416", [0, 0, 0]);
  const coluna = G(); coluna.position.y = 0.06; pelve.add(coluna);
  parte(coluna, box(0.5, 0.56, 0.28), pat, [0, 0.29, 0]);
  parte(coluna, box(0.06, 0.6, 0.3), "#3a2010", [0.11, 0.3, 0], [1, 1, 1], [0, 0, 0.5]); parte(coluna, box(0.06, 0.6, 0.3), "#3a2010", [-0.11, 0.3, 0], [1, 1, 1], [0, 0, -0.5]);
  const peito = G(); peito.position.y = 0.56; coluna.add(peito);
  parte(peito, cil(0.07, 0.08, 0.1), pele, [0, 0.04, 0]);
  const cab = G(); cab.position.y = 0.09; peito.add(cab);
  parte(cab, sph(0.22, 10), pele, [0, 0.2, 0]);
  parte(cab, sph(0.2, 7), "#2a1a10", [0, 0.08, 0.05], [1, 0.55, 0.9], [0, 0, 0], 1, 0.015);
  parte(cab, sph(0.03, 5), pele, [0, 0.18, 0.22], [1, 0.9, 1], [0, 0, 0], 1, 0);
  const olhos = [], sobr = [];
  for (const l of [-1, 1]) {
    parte(cab, sph(0.045, 8), "#f6f4ee", [l * 0.085, 0.235, 0.185], [1.25, 1.1, 0.5], [0, 0, 0], 0, 0);
    const pu = parte(cab, sph(0.03, 8), "#140a06", [l * 0.085, 0.235, 0.2], [1, 1.1, 0.5], [0, 0, 0], 0, 0, brilha("#140a06")); olhos.push(pu);
    sobr.push(parte(cab, box(0.085, 0.018, 0.02), "#3a2210", [l * 0.085, 0.29, 0.19], [1, 1, 1], [0, 0, 0], 0, 0));
  }
  const boca = parte(cab, sph(0.025, 6), "#5a1d12", [0, 0.1, 0.19], [1.4, 0.8, 0.5], [0, 0, 0], 0, 0, brilha("#5a1d12"));
  const chapeu = G(); chapeu.position.set(0, 0.34, 0); cab.add(chapeu);
  parte(chapeu, new THREE.SphereGeometry(0.3, 10, 6, 0, 6.3, 0, 1.6), "#9a5a26", [0, 0.05, 0], [1, 0.72, 1.05]);
  parte(chapeu, cil(0.46, 0.46, 0.03, 12), "#7a4418", [0, 0.02, 0.03], [1, 1, 0.8], [0.12, 0, 0]); parte(chapeu, sph(0.04, 5), "#d8a040", [0, 0.34, 0.05]);
  const bra = [];
  for (const l of [-1, 1]) {
    const om = G(); om.position.set(l * 0.3, 0.5, 0); peito.add(om); om.position.y = -0.05;
    parte(om, cil(0.075, 0.065, 0.3, 6), couro, [0, -0.15, 0]);
    const co = G(); co.position.y = -0.3; om.add(co);
    parte(co, cil(0.065, 0.055, 0.3, 6), couro, [0, -0.15, 0]);
    const mao = G(); mao.position.y = -0.31; co.add(mao); parte(mao, sph(0.075, 7), pele);
    bra.push({ om, co, mao });
  }
  const per = [];
  for (const l of [-1, 1]) {
    const q = G(); q.position.set(l * 0.13, -0.06, 0); pelve.add(q);
    parte(q, cil(0.1, 0.085, 0.4, 7), { base: couro, alt: "#6a3a14", prob: 0.25, seed: 3 }, [0, -0.2, 0]);
    const jo = G(); jo.position.y = -0.4; q.add(jo);
    parte(jo, cil(0.085, 0.07, 0.4, 7), { base: couro, alt: "#6a3a14", prob: 0.25, seed: 4 }, [0, -0.2, 0]);
    const pe = G(); pe.position.y = -0.4; jo.add(pe); parte(pe, box(0.15, 0.09, 0.27), "#4a2a14", [0, -0.03, 0.05]);
    per.push({ q, jo, pe });
  }
  // lampião solto no mundo, preso à mão por código
  const lamp = G(), lamLuz = new THREE.PointLight("#ffb050", 0, 7, 1.6);
  parte(lamp, cil(0.06, 0.06, 0.14, 8), "#222", [0, 0, 0], [1, 1, 1], [0, 0, 0], 1.1, 0);
  const chama = parte(lamp, sph(0.045, 8), "#ffb050", [0, 0, 0], [1, 1, 1], [0, 0, 0], 0, 0, brilha("#3a2a14"));
  lamp.add(lamLuz);
  return { raiz, pelve, coluna, peito, cab, olhos, sobr, boca, chapeu, bra, per, lamp, lamLuz, chama, S };
}
const PEAO_ALTURA = 0.835;
function animarPeao(P, t) {
  const medo = kf([[0, 0.3], [2, 0.7], [6, 1]], t), crouch = kf([[0, 0], [2.6, 0], [3.7, 1], [7.2, 1], [8.0, 0.55], [10, 0.55]], t);
  const trem = kf([[0, 0.002], [5, 0.004], [6, 0.01], [8, 0.016], [10, 0.016]], t);
  const ruido = (k, f) => Math.sin(t * f + k) * 0.5 + Math.sin(t * f * 2.3 + k * 1.7) * 0.5;
  const yawCab = kf([[0, 0], [1.7, 0], [2.2, 0.6], [4.6, 0.6], [5.0, 0.05], [6.2, 0.05], [6.6, -0.12], [10, -0.12]], t);
  const pitchCab = kf([[0, 0], [3, 0], [3.7, 0.14], [10, 0.08]], t);
  const olhoX = kf([[0, 0], [1.0, 0], [1.25, -0.9], [2.4, -0.9], [2.7, 0.7], [3.6, 0.7], [3.9, -0.2], [6.0, -0.2], [7.0, 0.5], [8.2, 0.95], [10, 0.95]], t);
  const olhoY = kf([[0, 0], [3.5, 0], [4, -0.3], [10, -0.3]], t);
  // pés: alvos no mundo (raiz em y=0) e passos para trás
  const pas = (ini, fim, z0, z1) => { const k = sstep((t - ini) / (fim - ini)); return { z: z0 + (z1 - z0) * k, y: 0.13 * Math.sin(Math.PI * clamp((t - ini) / (fim - ini), 0, 1)) }; };
  const pD = pas(7.7, 8.3, 0, -0.38), pE = pas(8.5, 9.1, 0, -0.38);
  const alvoPe = [new V3(-0.13 * P.S, pE.y, pE.z), new V3(0.13 * P.S, pD.y, pD.z)];
  const zPelve = (pD.z + pE.z) / 2;
  P.pelve.position.set(0.01 * Math.sin(t * 0.9), PEAO_ALTURA * P.S - 0.22 * crouch * P.S + 0.004 * Math.sin(t * 2.2), zPelve + 0.08 * crouch);
  P.pelve.rotation.set(0, 0, 0.01 * Math.sin(t * 0.9));
  P.coluna.rotation.set(0.34 * crouch + 0.012 * Math.sin(t * 2.2), 0.05 * yawCab, 0);
  P.peito.rotation.set(0.02 * Math.sin(t * 2.2 + 0.4) - 0.06 * crouch, 0.3 * yawCab, 0);
  P.cab.rotation.set(pitchCab - 0.2 * crouch + trem * 3 * ruido(1, 9), 0.7 * yawCab + trem * 3 * ruido(2, 11), 0);
  // chapéu: atraso do movimento da cabeça
  const dYaw = yawCab - kf([[0, 0], [1.7, 0], [2.2, 0.6], [4.6, 0.6], [5.0, 0.05], [6.2, 0.05], [6.6, -0.12], [10, -0.12]], t - 0.12);
  P.chapeu.rotation.set(0.05 * Math.sin(t * 2.2 + 1) + 0.15 * crouch * 0, 0, -dYaw * 1.2 + trem * 4 * ruido(3, 8));
  P.olhos.forEach((o, i) => o.position.set((i ? 1 : -1) * 0.085 + olhoX * 0.022, 0.235 + olhoY * 0.012, 0.2));
  P.sobr.forEach((b, i) => { const l = i ? 1 : -1; b.rotation.z = l * (0.1 + 0.3 * medo); b.position.y = 0.29 + 0.012 * medo; });
  P.boca.scale.set(1.4, 0.8 + 1.2 * medo * (t > 2 ? 1 : 0.3), 0.5);
  raizUpdate(P);
  // mãos: alvo no espaço da raiz (já escalado)
  const dir = kfv([[0, [0.34, 0.72, 0.05]], [3.1, [0.34, 0.72, 0.05]], [4.0, [0.2, 1.15, 0.32]], [4.5, [0.2, 1.15, 0.32]], [5.3, [0.22, 1.2, 0.72]], [10, [0.22, 1.2, 0.72]]], t);
  const esq = kfv([[0, [-0.34, 0.74, 0.03]], [3.1, [-0.34, 0.74, 0.03]], [4.0, [-0.2, 1.0, 0.3]], [10, [-0.2, 1.0, 0.3]]], t);
  const tr = (v, k) => v.add(new V3(trem * ruido(k, 13), trem * ruido(k + 5, 12), trem * ruido(k + 9, 14)));
  const mundoRaiz = (v) => P.raiz.localToWorld(v.clone().multiplyScalar(P.S).setY(v.y * P.S));
  ik2(P.bra[0].om, P.bra[0].co, 0.3, 0.3, mundoRaiz(tr(esq, 1)), new V3(-0.3, -0.4, -0.9));
  ik2(P.bra[1].om, P.bra[1].co, 0.3, 0.3, mundoRaiz(tr(dir, 7)), new V3(0.3, -0.4, -0.9));
  // pernas
  P.per.forEach((p, i) => { const alvo = P.raiz.localToWorld(alvoPe[i].clone().setY(alvoPe[i].y)); ik2(p.q, p.jo, 0.4, 0.4, alvo, new V3(0, 0, 1)); pisoPlano(p.jo, p.pe, 0); });
  // lampião na mão direita, pendurado e aceso a partir de 5,2 s
  P.raiz.updateMatrixWorld(true);
  const mp = P.bra[1].mao.getWorldPosition(new V3());
  P.lamp.position.copy(mp).add(new V3(0, -0.11, 0.0)); P.lamp.rotation.z = 0.06 * Math.sin(t * 2.5) * (t < 5 ? 1 : 0.3);
  const acende = sstep((t - 5.2) / 0.15) * (1 - 0.15 * (hash(Math.floor(t * 18)) < 0.12 ? 1 : 0));
  P.lamLuz.intensity = 1.3 * acende; P.chama.material.color.set(acende > 0.1 ? "#ffd080" : "#3a2a14");
}
const raizUpdate = (P) => P.raiz.updateMatrixWorld(true);

// ---------- felino (adulta e filhote) ----------
const brilhoTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const p = c.getContext("2d"), g = p.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(255,240,170,1)"); g.addColorStop(0.2, "rgba(255,190,70,0.7)"); g.addColorStop(1, "rgba(255,120,20,0)"); p.fillStyle = g; p.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
function criarFelino(c) {
  const { L, W, H, L1, L2, hipY, headS, S, pat, olho, cauda, ct, stepH, orelha = 1 } = c;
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
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: brilhoTex, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, opacity: 0 })); sp.scale.setScalar(headS * 2.2); e.add(sp);
    parte(cab, sph(headS * 0.07, 5), "#111", [l * headS * 0.45, headS * 0.14, headS * 1.45], [0.4, 1.2, 0.4], [0, 0, 0], 0, 0, brilha("#111"));
    olhos.push({ e, sp });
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
  return { raiz, corpo, peito, pescoco, cab, orelhas, olhos, pernas, segs, c, L };
}
const OUROP = { base: "#d9962f", alt: "#2b1807", prob: 0.3, belly: "#f0dba5" };
const ADULTA = { L: 2.3, W: 0.34, H: 0.42, L1: 0.4, L2: 0.4, hipY: 0.8, headS: 0.27, S: 1, pat: OUROP, olho: "#ffe27a", cauda: 1.4, ct: 0.075, stepH: 0.12 };
const FILHOTE = { L: 1.05, W: 0.3, H: 0.3, L1: 0.17, L2: 0.17, hipY: 0.34, headS: 0.38, S: 0.55, pat: { base: "#e0a850", alt: "#3a2410", prob: 0.3, belly: "#f4e4b8" }, olho: "#9ae0ff", cauda: 0.65, ct: 0.065, stepH: 0.06, orelha: 1.4 };

// caminhada de quatro tempos com pé plantado; devolve fase acumulada pela velocidade
function animarFelino(F, { x, z, yaw, fase, vel, t, agacha = 0, cabYaw = 0, cabPitch = 0.25, alerta = 0, brilho = 0, rabo = 1, corpoYaw = 0 }) {
  const c = F.c, duty = 0.62, Sx = 0.5 * (c.L / 2.3), andando = clamp(vel / 0.25, 0, 1);
  F.raiz.position.set(x, 0, z); F.raiz.rotation.y = yaw;
  const bob = andando * 0.014 * Math.cos(fase * 4 * Math.PI);
  F.corpo.position.set(0, c.hipY - 0.06 - agacha * 0.2 * c.S + bob + c.H * 0.2, 0);
  F.corpo.rotation.set(0.03 * agacha, 0, andando * 0.025 * Math.sin(fase * 2 * Math.PI));
  F.peito.rotation.set(-0.05 * agacha, andando * 0.07 * Math.sin(fase * 2 * Math.PI) + corpoYaw * 0.3, 0);
  F.pescoco.rotation.set(cabPitch * 0.5 - 0.12 * alerta, cabYaw * 0.45, 0);
  F.cab.rotation.set(cabPitch * 0.5 - 0.12 * alerta + 0.03 * Math.sin(t * 2), cabYaw * 0.55, 0);
  F.orelhas.forEach((o, i) => { o.rotation.set(-0.5 * alerta, 0, (i ? -1 : 1) * (0.1 - 0.15 * alerta) + (hash(Math.floor(t * 3) + i) < 0.15 ? 0.3 : 0) * (1 - alerta)); });
  F.olhos.forEach(({ e, sp }) => { sp.material.opacity = brilho; e.material.color.set(brilho > 0.05 ? "#fff0a0" : c.olho); });
  F.segs.forEach((s, i) => { s.rotation.x = -0.2 + 0.2 * Math.sin(t * 1.4 * rabo - i * 0.7); s.rotation.y = 0.3 * Math.sin(t * 1.1 * rabo - i * 0.9) * (0.4 + 0.1 * i); if (i === 0) s.rotation.x = 0.35; });
  F.raiz.updateMatrixWorld(true);
  F.pernas.forEach((p) => {
    const u = (fase + p.off) % 1, zc = p.frente ? 0.62 * c.L / 2.3 : -0.58 * c.L / 2.3;
    let zz, yy = 0;
    if (u < duty) zz = zc + Sx / 2 - Sx * (u / duty);
    else { const w = (u - duty) / (1 - duty); zz = zc - Sx / 2 + Sx * sstep(w); yy = c.stepH * Math.sin(Math.PI * w) * andando; }
    const xx = p.sx * c.W * 0.78;
    const alvo = F.raiz.localToWorld(new V3(xx, yy, zz));
    ik2(p.q, p.jo, c.L1, c.L2, alvo, new V3(0, 0, p.frente ? -1 : 1));
    pisoPlano(p.jo, p.pe, yaw);
  });
}

// ---------- palco ----------
const W = MODO === "peao" ? 540 : 960, H = MODO === "peao" ? 960 : 540;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
r.setSize(W, H); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.15; document.body.append(r.domElement);
const sc = new THREE.Scene(); sc.background = new THREE.Color("#0d1830"); sc.fog = new THREE.FogExp2("#0d1830", MODO === "peao" ? 0.07 : 0.055);
sc.add(new THREE.HemisphereLight("#8fb0ff", "#1a2210", 1.4));
const lua = new THREE.DirectionalLight("#a0bcff", 2.4); lua.position.set(-2.5, 4, -3); sc.add(lua);
const enche = new THREE.DirectionalLight("#ffd9a8", 0.7); enche.position.set(2.5, 1.5, 4); sc.add(enche);
const chao = new THREE.Mesh(new THREE.CircleGeometry(30, 20), new THREE.MeshLambertMaterial({ color: "#16301f", flatShading: true })); chao.rotation.x = -Math.PI / 2; sc.add(chao);
for (let k = 0; k < 90; k++) { const a = hash(k) * 6.28, d = 2 + hash(k + 9) * 11; const g = new THREE.Mesh(cone(0.06, 0.5 + hash(k + 3) * 0.5, 4), new THREE.MeshLambertMaterial({ color: "#2f5a3a", flatShading: true })); g.position.set(Math.cos(a) * d * 1.3, 0.25, -Math.abs(Math.sin(a)) * d + (MODO === "peao" ? -1 : 0.5)); sc.add(g); }
let peao, mae, cria;
if (MODO === "peao") {
  const brecha = new THREE.Mesh(new THREE.PlaneGeometry(14, 5), new THREE.MeshBasicMaterial({ color: "#7fa4e8" })); brecha.position.set(0, 2.2, -2.05); sc.add(brecha);
  for (let i = 0; i < 34; i++) { const a = (i / 33 - 0.5) * 2.2, x = Math.sin(a) * 3.1, z = -Math.cos(a) * 3.1 + 1.0; const p = parte(sc, box(0.2, 3.4, 0.07), i % 5 === 2 ? "#2a2018" : "#3a2c1e", [x, 1.7, z], [1, 1, 1], [0, -a, 0], 0, 0.01); p.scale.y = 0.96 + hash(i) * 0.08; }
  peao = criarPeao(); sc.add(peao.raiz, peao.lamp);
} else {
  mae = criarFelino(ADULTA); cria = criarFelino(FILHOTE); sc.add(mae.raiz, cria.raiz);
}
const cam = new THREE.PerspectiveCamera(MODO === "peao" ? 32 : 36, W / H, 0.1, 80);

// trajetória da onça: velocidade e fase acumuladas (função pura de t)
const PASSO = 1 / 240;
const trilha = (() => {
  const xs = [], fs = [], vs = []; let x = -2.8, f = 0;
  for (let i = 0; i <= DUR / PASSO + 1; i++) {
    const t = i * PASSO, v = 0.9 * (1 - sstep((t - 3.4) / 1.0)); xs.push(x); fs.push(f); vs.push(v);
    x += v * PASSO; f += (v * 0.62) / 0.5 * PASSO;
  }
  return { xs, fs, vs };
})();
const trilhaCria = (() => {
  const xs = [], fs = [], vs = []; let x = 0, f = 0; const xm = trilha.xs[Math.round(4.4 / PASSO)];
  const x0 = xm - 3.4;
  x = x0;
  for (let i = 0; i <= DUR / PASSO + 1; i++) {
    const t = i * PASSO, v = t < 6.6 ? 0 : 0.85 * (1 - sstep((t - 8.4) / 1.1)); xs.push(x); fs.push(f); vs.push(v);
    x += v * PASSO; f += (v * 0.62) / (0.5 * 1.05 / 2.3) * PASSO;
  }
  return { xs, fs, vs };
})();
const at = (arr, t) => arr[Math.min(arr.length - 1, Math.round(t / PASSO))];

window.renderFrame = (f) => {
  const t = f / FPS;
  if (MODO === "peao") {
    animarPeao(peao, t);
    const d = kf([[0, 4.6], [3, 4.3], [5.5, 3.5], [10, 3.9]], t), yy = kf([[0, 1.25], [4, 1.2], [10, 1.1]], t), az = kf([[0, 0.28], [5, 0.0], [10, -0.18]], t);
    cam.position.set(Math.sin(az) * d, yy, Math.cos(az) * d - 0.2); cam.lookAt(0, kf([[0, 0.95], [5.5, 1.05], [10, 0.95]], t), -0.2);
  } else {
    const x = at(trilha.xs, t), ph = at(trilha.fs, t) % 1, v = at(trilha.vs, t);
    const cabYaw = -1.35 * sstep((t - 4.3) / 0.7) * (1 - sstep((t - 8.6) / 0.8)), alerta = sstep((t - 4.5) / 0.5) * (1 - sstep((t - 8.8) / 0.8));
    animarFelino(mae, { x, z: 0, yaw: Math.PI / 2, fase: ph, vel: v, t, agacha: sstep((t - 5.0) / 0.9) * (1 - sstep((t - 8.8) / 0.8)) * 0.8, cabYaw, cabPitch: 0.3 - 0.25 * alerta, alerta, brilho: sstep((t - 4.7) / 0.35) * (1 - sstep((t - 8.9) / 0.5)), rabo: 1 });
    const xc = at(trilhaCria.xs, t);
    cria.raiz.visible = t > 6.4;
    animarFelino(cria, { x: xc, z: 0.5, yaw: Math.PI / 2, fase: at(trilhaCria.fs, t) % 1, vel: at(trilhaCria.vs, t), t, cabYaw: -1.2 * sstep((t - 9.3) / 0.5), cabPitch: 0.15, brilho: sstep((t - 9.5) / 0.4), rabo: 1.6 });
    const d = kf([[0, 5.6], [3.8, 5.6], [5.2, 3.9], [7.6, 3.9], [9, 5.4], [10, 5.4]], t), alvoX = kf([[0, 0.0], [4.2, 0.0], [10, 0.0]], t) + x * 0.88 + 0.3;
    cam.position.set(alvoX + 0.6, kf([[0, 0.8], [5, 0.6], [9, 0.9]], t), d); cam.lookAt(alvoX + 0.3 + (t > 7 ? 0.9 * sstep((t - 7.2) / 1.5) * -1 : 0), 0.4, 0.2);
  }
  r.render(sc, cam);
};
window.dep = { fps: FPS, dur: DUR, w: W, h: H };
window.pronto = true;
