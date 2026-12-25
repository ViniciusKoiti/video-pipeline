// Objetos do balcão, todos por código: baldes, pipoca, ingresso, dinheiro, maquininha, anzol, gaveta, boné e gravata.
import * as THREE from "three";
import { mergeGeometries, mergeVertices } from "three/addons/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { hash } from "./util.js";

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, metalness: 0, ...o });
export const caixa = (w, h, d, m, r = 0.01) => { const x = new THREE.Mesh(r > 0 ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d), m); x.castShadow = x.receiveShadow = true; return x; };
export const VERMELHO = "#c3161c", CREME = "#fff4df", OURO = "#e2ab45";

export function pintura(w, h, desenhar) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; desenhar(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// ------------------------------------------------------------------ pipoca: miolo e lóbulos irregulares, creme e manteiga
function grao(semente) {
  const partes = [], n = 5 + Math.floor(hash(semente) * 3), creme = new THREE.Color("#fff3cf"), manteiga = new THREE.Color("#ffc94a"), casca = new THREE.Color("#b4702a");
  for (let i = 0; i < n; i++) {
    let g = new THREE.IcosahedronGeometry(i ? 0.42 + 0.22 * hash(semente + i * 7) : 0.46, 2); g.deleteAttribute("uv"); g.deleteAttribute("normal"); g = mergeVertices(g, 1e-4); const s = semente * 13 + i * 5;
    const a = i * 2.4 + hash(s), e = (hash(s + 1) - 0.35) * 2.0, d = i ? 0.50 : 0, c = V(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)).multiplyScalar(d);
    const p = g.attributes.position, cor = new Float32Array(p.count * 3), v = V(), k = new THREE.Color();
    for (let j = 0; j < p.count; j++) {
      v.fromBufferAttribute(p, j); const q = 1 + 0.24 * Math.sin(v.x * 9 + s) * Math.sin(v.y * 8 + s * 2) + 0.14 * Math.sin(v.z * 13 + s * 3); v.multiplyScalar(q).add(c); p.setXYZ(j, v.x, v.y, v.z);
      const r = v.length(); k.copy(manteiga).lerp(creme, Math.min(1, Math.max(0, (r - 0.36) / 0.42))); if (v.y < -0.36 && r < 0.8) k.lerp(casca, 0.55); k.toArray(cor, j * 3);
    }
    g.setAttribute("color", new THREE.BufferAttribute(cor, 3)); g.computeVertexNormals(); partes.push(g);
  }
  return mergeGeometries(partes);
}
let GRAOS; const graos = () => (GRAOS ||= [1, 2, 3, 4].map(grao));
const matPipoca = mat("#ffffff", { vertexColors: true, roughness: 0.9, envMapIntensity: 1.5, emissive: "#ffcf86", emissiveIntensity: 0.16 });

// lista = [{p:[x,y,z], s, r:[a,b,c]}]; devolve um grupo com uma malha instanciada por tipo de grão
export function pipocas(lista) {
  const g = new THREE.Group(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  graos().forEach((geo, i) => {
    const meus = lista.filter((_, j) => j % 4 === i), m = new THREE.InstancedMesh(geo, matPipoca, Math.max(1, meus.length)); m.count = meus.length; m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
    meus.forEach((x, j) => { m.setMatrixAt(j, m4.compose(V(...x.p), q.setFromEuler(e.set(...x.r)), V(x.s, x.s, x.s))); const t = 0.90 + 0.16 * hash(j * 3 + i); m.setColorAt(j, new THREE.Color(t, t * (0.97 + 0.03 * hash(j)), t * (0.86 + 0.14 * hash(j + 9)))); });
    g.add(m);
  });
  g.userData.por = (nova) => { g.children.slice(0, 4).forEach((m, i) => { const meus = nova.filter((_, j) => j % 4 === i); meus.forEach((x, j) => m.setMatrixAt(j, m4.compose(V(...x.p), q.setFromEuler(e.set(...x.r)), V(x.s, x.s, x.s)))); m.instanceMatrix.needsUpdate = true; }); };
  return g;
}
const giro = (n) => [hash(n) * 6.3, hash(n + 1) * 6.3, hash(n + 2) * 6.3];

export const TAM = { P: { h: 0.165, rt: 0.082, rb: 0.060, letra: "P" }, M: { h: 0.235, rt: 0.106, rb: 0.078, letra: "M" }, G: { h: 0.420, rt: 0.190, rb: 0.138, letra: "G" } };
export function balde(nome) {
  const { h, rt, rb, letra } = TAM[nome], g = new THREE.Group(), volta = Math.PI * (rt + rb), W = 2048, H = Math.round((W * h) / volta), faixas = nome === "G" ? 20 : 16;
  const tex = pintura(W, H, (c) => {
    for (let i = 0; i < faixas; i++) { c.fillStyle = i % 2 ? CREME : VERMELHO; c.fillRect((i * W) / faixas, 0, W / faixas + 1, H); }
    c.fillStyle = "#8f0d12"; c.fillRect(0, H * 0.94, W, H * 0.06);
    const r = Math.min(H * 0.27, W * 0.085), yl = H * (nome === "P" ? 0.40 : 0.52); // na pequena o selo fica alto, livre da legenda
    for (let i = 0; i < 4; i++) { // o tamanho aparece dos quatro lados
      const x = (W * i) / 4; for (const dx of i ? [0] : [0, W]) {
        c.beginPath(); c.arc(x + dx, yl, r * 1.13, 0, 7); c.fillStyle = OURO; c.fill(); c.beginPath(); c.arc(x + dx, yl, r, 0, 7); c.fillStyle = CREME; c.fill();
        c.fillStyle = "#a80f15"; c.font = `900 ${r * 1.5}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(letra, x + dx, yl + r * 0.06);
      }
    }
  }); tex.wrapS = THREE.RepeatWrapping;
  const fora = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, 72, 1, true), mat("#ffffff", { map: tex, roughness: 0.5 }));
  const dentro = new THREE.Mesh(new THREE.CylinderGeometry(rt - 0.002, rb - 0.002, h, 72, 1, true), mat("#fff1dc", { side: THREE.BackSide, roughness: 0.8 }));
  const base = new THREE.Mesh(new THREE.CircleGeometry(rb, 48), mat("#f3e3cc", { side: THREE.DoubleSide })); base.rotation.x = -Math.PI / 2; base.position.y = 0.004;
  const borda = new THREE.Mesh(new THREE.TorusGeometry(rt, 0.0042, 12, 72), mat("#fff8ea", { roughness: 0.45 })); borda.rotation.x = Math.PI / 2; borda.position.y = h;
  fora.position.y = dentro.position.y = h / 2; g.add(fora, dentro, base, borda);
  const n = { P: 105, M: 150, G: 380 }[nome], s = 0.0158, alto = rt * (nome === "G" ? 0.62 : 0.55), lista = [];
  for (let i = 0; i < n; i++) { const r = Math.sqrt((i + 0.5) / n) * (rt - 0.010), a = i * 2.39996 + hash(i) * 0.4; lista.push({ p: [Math.cos(a) * r, h - 0.012 + alto * (1 - (r / rt) ** 2) + (hash(i + 50) - 0.5) * 0.016, Math.sin(a) * r], s: s * (0.85 + 0.4 * hash(i + 20)), r: giro(i) }); }
  const monte = pipocas(lista); g.add(monte);
  const miolo = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 12, 0, Math.PI * 2, 0, Math.PI / 2), mat("#e8bd62", { roughness: 1 })); miolo.scale.set(rt - 0.006, alto * 0.72, rt - 0.006); miolo.position.y = h - 0.026; monte.add(miolo); // forro: não deixa ver o vazio entre os grãos
  for (const m of [fora, dentro, borda]) { m.castShadow = true; m.receiveShadow = true; }
  return Object.assign(g, { monte, h, rt, rb, fora });
}

// pipocas soltas pelo ar: cada uma com origem, velocidade e instante; por(t) recalcula tudo
export function chuva(n, nascer) {
  const base = Array.from({ length: n }, (_, i) => nascer(i)), g = pipocas(base.map((b) => ({ p: b.p, s: b.s, r: [0, 0, 0] })));
  g.userData.em = (t) => g.userData.por(base.map((b, i) => { const k = t - b.t; return k < 0 || k > (b.vida ?? 9) ? { p: [0, -9, 0], s: 0.0001, r: [0, 0, 0] } : { p: [b.p[0] + b.v[0] * k, b.p[1] + b.v[1] * k - 0.5 * (b.g ?? 9.8) * k * k, b.p[2] + b.v[2] * k], s: b.s, r: [k * 7 * (hash(i) - 0.5) + i, k * 9 * (hash(i + 3) - 0.5), k * 6 * (hash(i + 5) - 0.5)] }; }));
  return g;
}

// ------------------------------------------------------------------ ingresso em duas metades com a borda rasgada
export function ingresso() {
  const W = 0.30, H = 0.125, tex = pintura(1440, 600, (c, w, h) => {
    c.fillStyle = "#f7d98a"; c.fillRect(0, 0, w, h); c.strokeStyle = "#a3131a"; c.lineWidth = 16; c.strokeRect(34, 34, w - 68, h - 68); c.lineWidth = 5; c.strokeRect(58, 58, w - 116, h - 116);
    c.fillStyle = "#a3131a"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "900 176px Cena"; c.fillText("INGRESSO", w / 2 - 60, h * 0.42);
    c.font = "800 66px Cena"; c.fillText("SESSÃO DE CINEMA", w / 2 - 60, h * 0.69);
    for (let i = 0; i < 26; i++) c.fillRect(w - 200, 96 + i * 16, 92, 4 + 9 * hash(i));
  });
  const m = mat("#ffffff", { map: tex, side: THREE.DoubleSide, roughness: 0.75, emissive: "#ffffff", emissiveMap: tex, emissiveIntensity: 0.12 }), n = 14;
  const corte = Array.from({ length: n + 1 }, (_, i) => [(hash(i * 3 + 2) - 0.5) * 0.011 + (i % 2 ? 0.004 : -0.004), -H / 2 + (H * i) / n]);
  const metade = (s) => {
    const f = new THREE.Shape(); f.moveTo((s * W) / 2, -H / 2); for (const [x, y] of corte) f.lineTo(x, y); f.lineTo((s * W) / 2, H / 2); f.closePath();
    const g = new THREE.ExtrudeGeometry(f, { depth: 0.0012, bevelEnabled: false }), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / W + 0.5, p.getY(i) / H + 0.5);
    const x = new THREE.Mesh(g, m); x.castShadow = true; return x;
  };
  const g = new THREE.Group(), e = metade(-1), d = metade(1); g.add(e, d); return Object.assign(g, { e, d });
}

// ------------------------------------------------------------------ dinheiro sem imitar cédula de verdade
export function moedas(n) {
  const geo = new THREE.CylinderGeometry(0.0135, 0.0135, 0.0026, 28), m = new THREE.InstancedMesh(geo, mat("#e9b13c", { metalness: 0.85, roughness: 0.28 }), n); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; return m;
}
export function nota() {
  const t = pintura(640, 280, (c, w, h) => { c.fillStyle = "#7fb98a"; c.fillRect(0, 0, w, h); c.strokeStyle = "#2f6e42"; c.lineWidth = 14; c.strokeRect(20, 20, w - 40, h - 40); c.beginPath(); c.arc(w / 2, h / 2, 86, 0, 7); c.fillStyle = "#d9ecd0"; c.fill(); c.lineWidth = 8; c.stroke(); c.fillStyle = "#2f6e42"; c.font = "900 96px Cena"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("R$", w / 2, h / 2 + 4); });
  const g = new THREE.PlaneGeometry(0.14, 0.061, 12, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, 0.008 * Math.sin(p.getX(i) * 42)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat("#ffffff", { map: t, side: THREE.DoubleSide, roughness: 0.8 })); m.castShadow = true; return m;
}

// ------------------------------------------------------------------ maquininha: visor virado para +Z
export function maquininha() {
  const g = new THREE.Group(), corpo = caixa(0.088, 0.175, 0.030, mat("#26282e", { roughness: 0.42 }), 0.012); g.add(corpo);
  const tela = (valor) => pintura(640, 420, (c, w, h) => { const f = c.createLinearGradient(0, 0, 0, h); f.addColorStop(0, "#eafff1"); f.addColorStop(1, "#bdf2cf"); c.fillStyle = f; c.fillRect(0, 0, w, h); c.fillStyle = "#0d3b22"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "800 58px Cena"; c.fillText("TOTAL", w / 2, 92); c.font = "900 142px Cena"; c.fillText(valor, w / 2, 238); });
  const mt = mat("#ffffff", { map: tela("R$ 38,00"), roughness: 0.25, emissive: "#ffffff", emissiveIntensity: 0.5 }); mt.emissiveMap = mt.map;
  const v = new THREE.Mesh(new THREE.PlaneGeometry(0.076, 0.050), mt); v.position.set(0, 0.050, 0.0155); g.add(v);
  for (let i = 0; i < 12; i++) { const b = caixa(0.019, 0.0115, 0.006, mat(i === 9 ? "#d8332b" : i === 11 ? "#2fa557" : "#e8e6e0", { roughness: 0.5 }), 0.002); b.position.set(((i % 3) - 1) * 0.0245, 0.006 - Math.floor(i / 3) * 0.0185, 0.0155); g.add(b); }
  return g;
}

// ------------------------------------------------------------------ anzol com linha e alça de arame no balde médio
export function anzol() {
  const g = new THREE.Group(), aco = mat("#d9dde2", { metalness: 0.95, roughness: 0.2 }), tubo = (pts, r) => { const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, r, 12), aco); m.castShadow = true; return m; };
  g.add(tubo([V(0, 0.17, 0), V(0, 0.09, 0), V(0.002, 0.03, 0), V(0.024, -0.004, 0), V(0.054, 0.006, 0), V(0.064, 0.044, 0)], 0.0052));
  const farpa = new THREE.Mesh(new THREE.ConeGeometry(0.010, 0.032, 16), aco); farpa.position.set(0.0655, 0.057, 0); farpa.rotation.z = -0.12; g.add(farpa);
  const olho = new THREE.Mesh(new THREE.TorusGeometry(0.011, 0.0036, 10, 24), aco); olho.position.y = 0.181; g.add(olho);
  const linha = new THREE.Mesh(new THREE.CylinderGeometry(0.0011, 0.0011, 1.4, 6), mat("#f5f2ea", { roughness: 0.4, emissive: "#ffffff", emissiveIntensity: 0.25 })); linha.position.y = 0.19 + 0.7; g.add(linha);
  const al = new THREE.Mesh(new THREE.TorusGeometry(TAM.M.rt, 0.0026, 8, 40, Math.PI), aco); al.position.set(0.022, -0.004 - TAM.M.rt, 0); g.add(al);
  g.userData.balde = V(0.022, -0.004 - TAM.M.rt - TAM.M.h, 0); return g;
}

// ------------------------------------------------------------------ gaveta do caixa, vista do fundo dela para fora: a câmera fica
// no lugar da parede de trás. Quatro colunas; perto da câmera as notas em pé, longe as moedas. Frente da gaveta em -Z.
export const GAV = { w: 0.40, d: 0.50, h: 0.105, col: 4, monte: 0.066 };
export function gaveta() {
  const { w, d, h, col } = GAV, g = new THREE.Group(), aco = mat("#a9adb6", { metalness: 0.35, roughness: 0.42 }), fundo = mat("#5d616b", { metalness: 0.2, roughness: 0.6 }), e = 0.010;
  const p = (sx, sy, sz, x, y, z, m = aco) => { const c = caixa(sx, sy, sz, m, 0.003); c.position.set(x, y, z); g.add(c); return c; };
  p(w, e, d, 0, -e / 2, 0, fundo); p(e, h * 1.25, d, -w / 2, h * 0.62, 0); p(e, h * 1.25, d, w / 2, h * 0.62, 0); // piso e laterais
  p(w + 0.05, h * 1.45, 0.018, 0, h * 0.62, -d / 2, mat("#7d1013", { roughness: 0.5 })); p(w + 0.052, 0.010, 0.022, 0, h * 1.35, -d / 2, mat(OURO, { metalness: 0.8, roughness: 0.3 })); // frente vermelha com friso
  for (let i = 1; i < col; i++) p(0.006, h * 0.82, d, -w / 2 + (w * i) / col, h * 0.41, 0); // divisórias
  p(w, h * 0.5, 0.006, 0, h * 0.25, -0.055); // separa notas de moedas
  const ouro = mat("#a8741c", { metalness: 0.7, roughness: 0.45 }); // monte por baixo das moedas soltas
  for (let i = 0; i < col; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), ouro); m.scale.set(w / col / 2 - 0.006, GAV.monte, 0.088); m.position.set(-w / 2 + (w * (i + 0.5)) / col, 0, -0.152); m.receiveShadow = true; g.add(m); }
  for (let i = 0; i < col; i++) { // maço de notas deitado em rampa, com o prendedor
    const x = -w / 2 + (w * (i + 0.5)) / col;
    for (let j = 0; j < 7; j++) { const n = nota(); n.scale.setScalar(1.18); n.rotation.set(-Math.PI / 2 - 0.10, 0, Math.PI / 2 + (hash(i * 9 + j) - 0.5) * 0.10, "XYZ"); n.position.set(x + (hash(i + j * 3) - 0.5) * 0.006, 0.016 + j * 0.0045, 0.055 + (hash(i * 5 + j) - 0.5) * 0.016); g.add(n); }
    const cl = p(0.012, 0.004, 0.10, x, 0.050, 0.065, mat("#22242a", { metalness: 0.6, roughness: 0.35 })); cl.rotation.x = -0.10;
  }
  return g;
}

// ------------------------------------------------------------------ boné e gravata do atendente, presos aos ossos na pose de repouso
export function vestirAtendente(a) {
  const pano = mat("#b5141a", { roughness: 0.85, side: THREE.DoubleSide }), preto = mat("#17161a", { roughness: 0.7, side: THREE.DoubleSide });
  const bone = new THREE.Group(), copa = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.5), pano); copa.scale.set(0.0915, 0.084, 0.1165); bone.add(copa);
  const faixa = new THREE.Mesh(new THREE.CylinderGeometry(1, 1.012, 0.024, 48, 1, true), preto); faixa.scale.set(0.0925, 1, 0.1175); faixa.position.y = 0.006; bone.add(faixa);
  const g = new THREE.CircleGeometry(1, 40, Math.PI, Math.PI), p = g.attributes.position; // aba: meia-lua curvada para baixo nas pontas
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = -p.getY(i); p.setXYZ(i, x * 0.084, -0.022 * x * x - 0.012 * y, y * 0.070); } g.computeVertexNormals();
  const aba = new THREE.Mesh(g, preto); aba.position.set(0, -0.004, 0.088); bone.add(aba);
  const botao = new THREE.Mesh(new THREE.SphereGeometry(0.008, 12, 8), preto); botao.position.y = 0.084; bone.add(botao);
  bone.traverse((x) => { x.castShadow = true; }); bone.position.set(0, 1.669, 0.052); bone.rotation.x = -0.05; a.obj.add(bone); a.obj.updateMatrixWorld(true); a.ossos.Head.attach(bone);
  // tira do cabelo o que fica por dentro do boné, senão os fios furam o pano
  for (const m of a.malhas) if (/short0/.test(m.name) || /short0/.test(m.material.name)) { const p = m.geometry.attributes.position, ix = m.geometry.index; if (!ix || ix.userData?.aparado) continue; const fica = []; for (let i = 0; i < ix.count; i += 3) { const v = [0, 1, 2].map((j) => ix.getX(i + j)); if (v.some((j) => p.getY(j) < 1.674)) fica.push(...v); } m.geometry.setIndex(fica); m.geometry.index.userData = { aparado: true }; }
  const grav = new THREE.Group(); for (const s of [1, -1]) { const l = new THREE.Mesh(new THREE.ConeGeometry(0.024, 0.050, 4), preto); l.scale.z = 0.4; l.rotation.z = (s * Math.PI) / 2; l.position.x = s * 0.026; grav.add(l); } grav.add(new THREE.Mesh(new THREE.SphereGeometry(0.0105, 12, 10), preto));
  grav.position.set(0, 1.448, 0.112); a.obj.add(grav); a.obj.updateMatrixWorld(true); a.ossos.Neck.attach(grav);
  return { bone, grav };
}
