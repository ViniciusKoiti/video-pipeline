// Bases de personagem diferentes (peão e onça), no mesmo acabamento (toon facetado + contorno), só o desenho muda.
import * as THREE from "three";
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const grad = (() => { const d = new Uint8Array([70, 70, 70, 255, 150, 150, 150, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
let TINTA = new THREE.MeshBasicMaterial({ color: "#070b14", side: THREE.BackSide });
const toon = (c, vc = false) => new THREE.MeshToonMaterial({ color: vc ? "#fff" : c, vertexColors: vc, gradientMap: grad });
const sph = (r, s = 9) => new THREE.SphereGeometry(r, s, Math.max(4, Math.round(s * 0.6)));
const cil = (a, b, h, s = 7) => new THREE.CylinderGeometry(a, b, h, s);
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const cone = (r, h, s = 6) => new THREE.ConeGeometry(r, h, s);
const tor = (R, r, s = 8) => new THREE.TorusGeometry(R, r, 5, s);

function plano(geo, jit = 0) {
  const p = geo.attributes.position;
  if (jit) for (let i = 0; i < p.count; i++) { const k = Math.round((p.getX(i) * 31.7 + p.getY(i) * 17.3 + p.getZ(i) * 11.1) * 100); p.setXYZ(i, p.getX(i) + (hash(k) - 0.5) * jit, p.getY(i) + (hash(k + 1) - 0.5) * jit, p.getZ(i) + (hash(k + 2) - 0.5) * jit); }
  const g = geo.index ? geo.toNonIndexed() : geo; g.computeVertexNormals(); return g;
}
function pintar(g, o) { // cor por face: base, manchas (alt, prob) e barriga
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
// parte(pai, geometria, cor | {base,alt,prob,belly}, pos, escala, rotação, contorno, jitter)
function parte(pai, geo, cor, pos = [0, 0, 0], esc = [1, 1, 1], rot = [0, 0, 0], cont = 1.07, jit = 0.015, matIn = null) {
  const g = plano(geo, jit), obj = typeof cor === "object";
  if (obj) pintar(g, cor);
  const m = new THREE.Mesh(g, matIn || toon(cor, obj));
  m.position.set(...pos); m.scale.set(...esc); m.rotation.set(...rot); pai.add(m);
  if (cont) { const o = new THREE.Mesh(g, TINTA); o.scale.setScalar(cont); m.add(o); }
  return m;
}
const brilha = (c) => new THREE.MeshBasicMaterial({ color: c });
const G = () => new THREE.Group();

// ---------- rosto genérico do peão ----------
function rosto(cab, r, o = {}) {
  const { olho = "grande", ex = 0.38, ey = 0.1, ez = 0.8, bochecha = true, nariz = 0.12, boca = "o", sobr = 0.0, pele = "#e3a273" } = o;
  for (const l of [-1, 1]) {
    if (olho === "grande") {
      parte(cab, sph(r * 0.2, 8), "#f6f4ee", [l * r * ex, r * ey, r * ez], [1, 1.15, 0.6], [0, 0, 0], 0, 0);
      parte(cab, sph(r * 0.12, 8), "#241608", [l * r * ex, r * ey, r * (ez + 0.08)], [1, 1.1, 0.6], [0, 0, 0], 0, 0, brilha("#241608"));
      parte(cab, sph(r * 0.04, 5), "#fff", [l * r * ex + r * 0.04, r * ey + r * 0.08, r * (ez + 0.13)], [1, 1, 0.6], [0, 0, 0], 0, 0, brilha("#fff"));
    } else if (olho === "ponto") {
      parte(cab, sph(r * 0.1, 8), "#10080a", [l * r * ex, r * ey, r * (ez + 0.05)], [1, 1.3, 0.5], [0, 0, 0], 0, 0, brilha("#10080a"));
      parte(cab, sph(r * 0.035, 5), "#fff", [l * r * ex + r * 0.03, r * ey + r * 0.06, r * (ez + 0.1)], [1, 1, 0.5], [0, 0, 0], 0, 0, brilha("#fff"));
    } else if (olho === "peq") {
      parte(cab, sph(r * 0.08, 6), "#f4f0e6", [l * r * ex, r * ey, r * ez], [1.3, 0.8, 0.5], [0, 0, 0], 0, 0);
      parte(cab, sph(r * 0.05, 6), "#140a06", [l * r * ex, r * ey, r * (ez + 0.04)], [1, 1, 0.5], [0, 0, 0], 0, 0, brilha("#140a06"));
    }
    if (sobr) parte(cab, box(r * 0.34, r * 0.07, r * 0.07), "#4a2a14", [l * r * ex, r * (ey + 0.25), r * (ez - 0.02)], [1, 1, 1], [0, 0, l * sobr], 0, 0);
    if (bochecha) parte(cab, sph(r * 0.13, 5), "#ee8a78", [l * r * 0.62, r * -0.18, r * 0.68], [1, 0.7, 0.4], [0, l * 0.5, 0], 0, 0);
  }
  if (nariz) parte(cab, sph(r * nariz, 5), pele, [0, -r * 0.05, r * (ez + 0.1)], [1, 0.9, 1], [0, 0, 0], 1.0, 0);
  if (boca === "o") parte(cab, sph(r * 0.09, 6), "#5a1d12", [0, -r * 0.38, r * (ez - 0.05)], [1.1, 0.8, 0.5], [0, 0, 0], 0, 0, brilha("#5a1d12"));
  if (boca === "linha") parte(cab, box(r * 0.3, r * 0.04, r * 0.05), "#4a1a10", [0, -r * 0.4, r * (ez - 0.02)], [1, 1, 1], [0, 0, 0], 0, 0, brilha("#4a1a10"));
}
function lampiao(g, x, y, z) {
  parte(g, cil(0.06, 0.06, 0.14, 8), "#222", [x, y, z], [1, 1, 1], [0, 0, 0], 1.1, 0);
  parte(g, sph(0.045, 8), "#ffb050", [x, y, z], [1, 1, 1], [0, 0, 0], 0, 0, brilha("#ffd080"));
}
const braco = (g, x, y, l, cor, mao, esp = 0.06, rz = 0.12) => {
  const b = G(); b.position.set(x, y, 0); b.rotation.z = Math.sign(x) * -rz; g.add(b);
  parte(b, cil(esp, esp * 0.85, l, 6), cor, [0, -l / 2, 0]); parte(b, sph(esp * 1.2, 6), mao, [0, -l, 0]); return b;
};

// ---------- 9 peões ----------
const PEOES = [
  ["P1 · Vaqueiro esguio (proporção real)", () => {
    const g = G(), pele = "#d9996a";
    for (const l of [-1, 1]) { parte(g, cil(0.09, 0.08, 0.9), "#3a5a8a", [l * 0.12, 0.55, 0]); parte(g, box(0.17, 0.38, 0.3), "#4a2a14", [l * 0.12, 0.19, 0.04]); }
    parte(g, cil(0.2, 0.25, 0.64, 6), { base: "#a8362a", alt: "#5a1a14", prob: 0.4, seed: 4 }, [0, 1.3, 0]);
    parte(g, cil(0.26, 0.26, 0.06, 8), "#2a1a0a", [0, 1.0, 0]); parte(g, box(0.07, 0.05, 0.03), "#e8c050", [0, 1.0, 0.26]);
    braco(g, -0.3, 1.58, 0.62, "#a8362a", pele, 0.06); braco(g, 0.3, 1.58, 0.62, "#a8362a", pele, 0.06);
    const cab = G(); cab.position.y = 1.9; g.add(cab);
    parte(cab, cil(0.17, 0.12, 0.34, 6), pele); parte(cab, cone(0.09, 0.14, 4), pele, [0, -0.17, 0.02], [1, 1, 1], [Math.PI, 0.78, 0]);
    rosto(cab, 0.17, { olho: "peq", ex: 0.4, ey: 0.15, ez: 0.78, bochecha: false, nariz: 0.16, boca: "linha", sobr: 0.2 });
    for (const l of [-1, 1]) parte(cab, cone(0.04, 0.16, 4), "#3a2210", [l * 0.07, -0.07, 0.17], [1, 1, 1], [0, 0, l * 1.35], 1.0, 0);
    parte(cab, cil(0.43, 0.43, 0.035, 12), "#6a4420", [0, 0.2, 0], [1, 1, 1], [0.04, 0, 0.05]); parte(cab, cil(0.17, 0.2, 0.2, 8), "#6a4420", [0, 0.32, 0]);
    parte(g, tor(0.17, 0.05), "#c4281c", [0, 1.66, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
    lampiao(g, -0.4, 0.92, 0.1); return g;
  }],
  ["P2 · Chibi cabeçudo", () => {
    const g = G(), pele = "#f0b080";
    for (const l of [-1, 1]) { parte(g, cil(0.07, 0.07, 0.2), "#5a4630", [l * 0.1, 0.22, 0]); parte(g, box(0.15, 0.1, 0.22), "#3a2616", [l * 0.1, 0.07, 0.04]); }
    parte(g, cil(0.2, 0.24, 0.4, 7), "#d8c8a0", [0, 0.55, 0]); parte(g, tor(0.19, 0.05), "#d23a2e", [0, 0.76, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
    braco(g, -0.27, 0.7, 0.26, "#d8c8a0", pele, 0.05, 0.3); braco(g, 0.27, 0.7, 0.26, "#d8c8a0", pele, 0.05, 0.3);
    const cab = G(); cab.position.y = 1.2; g.add(cab);
    parte(cab, sph(0.55, 11), pele); rosto(cab, 0.55, { olho: "ponto", ex: 0.36, ey: 0.02, ez: 0.78, nariz: 0.05, boca: "o" });
    parte(cab, cil(0.85, 0.85, 0.04, 12), "#dcb85e", [0, 0.4, 0], [1, 1, 1], [0.05, 0, 0]); parte(cab, cil(0.36, 0.4, 0.24, 9), "#dcb85e", [0, 0.54, 0]); parte(cab, cil(0.405, 0.405, 0.06, 9), "#6b3f1b", [0, 0.46, 0]);
    lampiao(g, -0.4, 0.5, 0.1); return g;
  }, 0.12, 0.05],
  ["P3 · Velho de barba e poncho", () => {
    const g = G(), pele = "#d29a74";
    g.rotation.x = 0.06;
    for (const l of [-1, 1]) { parte(g, cil(0.07, 0.06, 0.6), "#4a3a2a", [l * 0.1, 0.35, 0]); parte(g, box(0.15, 0.1, 0.25), "#2a1a10", [l * 0.1, 0.06, 0.04]); }
    parte(g, cone(0.55, 0.95, 9), { base: "#8a5a3a", alt: "#d8b050", prob: 0.3, seed: 8 }, [0, 0.95, 0]);
    braco(g, -0.34, 1.2, 0.5, "#8a5a3a", pele, 0.055, 0.2);
    const b = braco(g, 0.34, 1.2, 0.5, "#8a5a3a", pele, 0.055, 0.2); parte(g, cil(0.02, 0.02, 1.5, 5), "#4a2a14", [0.43, 0.7, 0.06], [1, 1, 1], [0, 0, 0.05]);
    const cab = G(); cab.position.set(0, 1.55, 0.02); g.add(cab);
    parte(cab, sph(0.24, 9), pele); rosto(cab, 0.24, { olho: "peq", ex: 0.4, ey: 0.15, ez: 0.8, bochecha: false, nariz: 0.2, boca: null, sobr: -0.15 });
    for (const l of [-1, 1]) parte(cab, box(0.1, 0.045, 0.05), "#e8e8ec", [l * 0.1, 0.1, 0.19], [1, 1, 1], [0, 0, l * -0.2], 0, 0);
    parte(cab, cone(0.2, 0.46, 7), "#e4e4ea", [0, -0.3, 0.08], [1, 1, 0.8], [Math.PI, 0, 0]);
    parte(cab, cil(0.38, 0.38, 0.035, 10), "#5a4430", [0, 0.2, 0]); parte(cab, cil(0.22, 0.25, 0.2, 8), "#5a4430", [0, 0.31, 0]);
    lampiao(g, -0.48, 0.78, 0.12); return g;
  }],
  ["P4 · Gaúcho de bombacha e boina", () => {
    const g = G(), pele = "#d9a074";
    for (const l of [-1, 1]) { parte(g, cil(0.2, 0.12, 0.6, 7), "#8a8466", [l * 0.13, 0.7, 0]); parte(g, cil(0.1, 0.09, 0.3), "#1a1a1a", [l * 0.13, 0.25, 0]); parte(g, box(0.17, 0.08, 0.28), "#1a1a1a", [l * 0.13, 0.05, 0.05]); }
    parte(g, cil(0.22, 0.26, 0.5, 7), "#f0ece0", [0, 1.18, 0]); parte(g, cil(0.23, 0.23, 0.16, 8), "#c4281c", [0, 0.98, 0]);
    parte(g, box(0.34, 0.34, 0.2), "#1a1a22", [0, 1.22, 0.1], [1, 1, 0.4]);
    braco(g, -0.3, 1.4, 0.5, "#f0ece0", pele, 0.06); const bd = braco(g, 0.3, 1.4, 0.5, "#f0ece0", pele, 0.06);
    parte(g, sph(0.07, 7), "#c89a50", [0.34, 0.86, 0.1], [1, 1.1, 1]); parte(g, cil(0.008, 0.008, 0.18, 4), "#ccc", [0.34, 0.99, 0.1]);
    const cab = G(); cab.position.y = 1.7; g.add(cab);
    parte(cab, sph(0.22, 9), pele); rosto(cab, 0.22, { olho: "grande", ex: 0.38, ey: 0.08, ez: 0.8, nariz: 0.12, boca: "linha", sobr: 0.1 });
    for (const l of [-1, 1]) parte(cab, cone(0.035, 0.14, 4), "#2a1a0a", [l * 0.08, -0.09, 0.19], [1, 1, 1], [0, 0, l * 1.3], 1, 0);
    parte(cab, cil(0.33, 0.3, 0.07, 10), "#15151c", [0.02, 0.2, 0], [1, 1, 1], [0, 0, -0.12]); parte(cab, sph(0.03, 4), "#15151c", [0.02, 0.27, 0]);
    parte(g, cone(0.12, 0.24, 3), "#c4281c", [0, 1.4, 0.2], [1, 1, 0.3], [Math.PI, 0, 0]);
    lampiao(g, -0.4, 0.9, 0.12); return g;
  }],
  ["P5 · Vaqueiro de couro (gibão e chapéu de meia-lua)", () => {
    const g = G(), pele = "#c88a60", couro = "#9a5a26";
    for (const l of [-1, 1]) { parte(g, cil(0.1, 0.09, 0.78), { base: couro, alt: "#6a3a14", prob: 0.25, seed: 3 }, [l * 0.13, 0.45, 0]); parte(g, box(0.17, 0.12, 0.28), "#4a2a14", [l * 0.13, 0.06, 0.04]); }
    parte(g, box(0.52, 0.62, 0.3), { base: couro, alt: "#6a3a14", prob: 0.25, seed: 5 }, [0, 1.12, 0]);
    parte(g, box(0.06, 0.64, 0.32), "#3a2010", [0.12, 1.12, 0], [1, 1, 1], [0, 0, 0.5]); parte(g, box(0.06, 0.64, 0.32), "#3a2010", [-0.12, 1.12, 0], [1, 1, 1], [0, 0, -0.5]);
    braco(g, -0.36, 1.35, 0.55, couro, pele, 0.075, 0.15); braco(g, 0.36, 1.35, 0.55, couro, pele, 0.075, 0.15);
    const cab = G(); cab.position.y = 1.7; g.add(cab);
    parte(cab, sph(0.23, 9), pele); rosto(cab, 0.23, { olho: "ponto", ex: 0.38, ey: 0.08, ez: 0.8, nariz: 0.13, boca: "linha", sobr: 0.1 });
    parte(cab, sph(0.2, 7), "#2a1a10", [0, -0.12, 0.05], [1, 0.55, 0.9], [0, 0, 0], 1, 0.02);
    parte(cab, new THREE.SphereGeometry(0.3, 10, 6, 0, 6.3, 0, 1.6), couro, [0, 0.07, 0], [1, 0.95, 1.05]);
    parte(cab, cil(0.4, 0.4, 0.035, 12), "#7a4418", [0, 0.1, 0.04], [1, 1, 0.8], [0.14, 0, 0]);
    parte(cab, sph(0.04, 5), "#d8a040", [0, 0.35, 0.05]);
    lampiao(g, -0.46, 0.8, 0.12); return g;
  }],
  ["P6 · Adolescente de boné", () => {
    const g = G(), pele = "#e8aa80";
    for (const l of [-1, 1]) { parte(g, cil(0.07, 0.06, 0.8), "#4a6a9a", [l * 0.1, 0.52, 0]); parte(g, box(0.13, 0.1, 0.26), "#f4f4f4", [l * 0.1, 0.06, 0.05]); }
    parte(g, cil(0.18, 0.2, 0.5, 6), "#3a8ac8", [0, 1.17, 0]);
    braco(g, -0.24, 1.38, 0.52, "#3a8ac8", pele, 0.045, 0.1); braco(g, 0.24, 1.38, 0.52, "#3a8ac8", pele, 0.045, 0.1);
    const cab = G(); cab.position.y = 1.62; g.add(cab);
    parte(cab, sph(0.24, 9), pele); rosto(cab, 0.24, { olho: "grande", ex: 0.38, ey: 0.05, ez: 0.8, nariz: 0.1, boca: "o" });
    parte(cab, new THREE.SphereGeometry(0.265, 9, 6, 0, 6.3, 0, 1.45), "#d23a2e", [0, 0.04, -0.01]); parte(cab, box(0.3, 0.03, 0.25), "#b22a20", [0, 0.1, 0.3], [1, 1, 1], [0.1, 0, 0]);
    parte(cab, cone(0.05, 0.12, 4), "#4a2a10", [0.18, 0.02, -0.15], [1, 1, 1], [0, 0, -1.2]);
    lampiao(g, -0.36, 0.88, 0.1); return g;
  }],
  ["P7 · Peão forte de macacão", () => {
    const g = G(), pele = "#cf8f64";
    for (const l of [-1, 1]) { parte(g, cil(0.14, 0.12, 0.7), "#3a5a8a", [l * 0.17, 0.5, 0]); parte(g, box(0.24, 0.16, 0.36), "#3a2210", [l * 0.17, 0.08, 0.05]); }
    parte(g, sph(0.42, 8), "#c9bfa0", [0, 1.05, 0], [1, 1.05, 0.8]); parte(g, cil(0.36, 0.34, 0.5, 8), "#3a5a8a", [0, 0.95, 0.02], [1, 1, 0.85]);
    for (const l of [-1, 1]) { parte(g, box(0.08, 0.5, 0.05), "#3a5a8a", [l * 0.15, 1.3, 0.15], [1, 1, 1], [0.2, 0, 0]); braco(g, l * 0.5, 1.28, 0.6, "#a8362a", pele, 0.12, 0.1); }
    const cab = G(); cab.position.y = 1.72; g.add(cab);
    parte(cab, sph(0.2, 9), pele); rosto(cab, 0.2, { olho: "peq", ex: 0.4, ey: 0.1, ez: 0.8, bochecha: false, nariz: 0.14, boca: "linha", sobr: 0.12 });
    parte(cab, sph(0.19, 7), "#2a1a10", [0, -0.1, 0.06], [1, 0.6, 0.9], [0, 0, 0], 1, 0.02);
    parte(cab, cil(0.36, 0.36, 0.035, 10), "#dcb85e", [0, 0.17, 0], [1, 1, 1], [0.03, 0, 0]); parte(cab, cil(0.19, 0.22, 0.17, 8), "#dcb85e", [0, 0.27, 0]);
    lampiao(g, -0.66, 0.65, 0.1); return g;
  }],
  ["P8 · Peã de trança e lenço", () => {
    const g = G(), pele = "#d79a6e";
    for (const l of [-1, 1]) { parte(g, cil(0.08, 0.07, 0.8), "#5a4630", [l * 0.1, 0.5, 0]); parte(g, box(0.14, 0.14, 0.27), "#4a2a14", [l * 0.1, 0.07, 0.04]); }
    parte(g, cil(0.17, 0.2, 0.52, 7), "#e8d8b0", [0, 1.18, 0]); parte(g, cil(0.2, 0.2, 0.05, 8), "#6b3f1b", [0, 0.95, 0]);
    braco(g, -0.24, 1.4, 0.5, "#e8d8b0", pele, 0.05); braco(g, 0.24, 1.4, 0.5, "#e8d8b0", pele, 0.05);
    parte(g, tor(0.15, 0.04), "#d23a2e", [0, 1.44, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
    const cab = G(); cab.position.y = 1.7; g.add(cab);
    parte(cab, sph(0.22, 9), pele); rosto(cab, 0.22, { olho: "grande", ex: 0.38, ey: 0.08, ez: 0.8, nariz: 0.08, boca: "linha", sobr: 0.15 });
    for (const l of [-1, 1]) parte(cab, box(0.1, 0.02, 0.03), "#140a06", [l * 0.085, 0.07, 0.18], [1, 1, 1], [0, 0, l * 0.4], 0, 0, brilha("#140a06"));
    parte(cab, sph(0.03, 5), "#c43a38", [0, -0.09, 0.18], [2, 0.8, 0.6], [0, 0, 0], 0, 0, brilha("#c43a38"));
    for (let i = 0; i < 5; i++) parte(cab, sph(0.06 - i * 0.005, 6), "#4a2810", [0, -0.05 - i * 0.12, -0.24 - i * 0.02]);
    parte(cab, sph(0.235, 8), "#4a2810", [0, 0.04, -0.03], [1, 1, 0.9], [0, 0, 0], 1.0, 0.01);
    parte(cab, cil(0.4, 0.4, 0.03, 12), "#dcb85e", [0, 0.17, 0], [1, 1, 1], [0.05, 0, 0]); parte(cab, cil(0.2, 0.23, 0.17, 8), "#dcb85e", [0, 0.27, 0]); parte(cab, cil(0.235, 0.235, 0.05, 8), "#c43a38", [0, 0.2, 0]);
    lampiao(g, -0.36, 0.9, 0.1); return g;
  }],
  ["P9 · Silhueta de recorte (contorno de luar)", () => {
    TINTA = new THREE.MeshBasicMaterial({ color: "#7fa8ff", side: THREE.BackSide });
    const g = G(), k = "#080b14", mm = brilha(k);
    const P = (geo, pos, esc, rot) => parte(g, geo, k, pos, esc, rot, 1.1, 0, mm);
    for (const l of [-1, 1]) { P(cil(0.07, 0.06, 0.9, 5), [l * 0.1, 0.45, 0]); P(box(0.14, 0.08, 0.26), [l * 0.1, 0.04, 0.05]); }
    P(cone(0.38, 1.0, 6), [0, 1.1, 0]); P(sph(0.2, 7), [0, 1.78, 0]); P(cil(0.5, 0.5, 0.03, 10), [0, 1.9, 0], [1, 1, 1], [0, 0, 0.06]); P(cil(0.2, 0.22, 0.2, 7), [0, 2.0, 0]);
    braco(g, -0.28, 1.5, 0.55, k, k, 0.05).traverse((o) => { if (o.isMesh && o.material.isMeshToonMaterial) o.material = mm; });
    braco(g, 0.28, 1.5, 0.55, k, k, 0.05).traverse((o) => { if (o.isMesh && o.material.isMeshToonMaterial) o.material = mm; });
    for (const l of [-1, 1]) parte(g, sph(0.035, 6), "#fff", [l * 0.08, 1.8, 0.19], [1, 1.6, 0.5], [0, 0, 0], 0, 0, brilha("#ffffff"));
    parte(g, sph(0.05, 8), "#ffb050", [-0.4, 0.8, 0.1], [1, 1, 1], [0, 0, 0], 0, 0, brilha("#ffd080"));
    return g;
  }],
];

// ---------- quadrúpede (onça) parametrizado + 9 variações ----------
function felino(o) {
  const { L = 2.0, W = 0.34, H = 0.36, legL = 0.62, legR = 0.1, headS = 0.28, neck = 0.1, cauda = 1.0, ct = 0.07, pat = { base: "#d9962f", alt: "#2b1807", prob: 0.3, belly: "#f0dba5" }, seg = 8,
    frente = 0.35, tras = -0.35, agacha = 0, cabecaZ = 0, olho = "#ffe27a", orelha = 1, focinho = 1, caudaUp = 0.6, jit = 0.02, sombra = 0, cont = 1.07 } = o;
  const g = G(), P = (c, s) => ({ ...pat, ...(typeof c === "object" ? c : {}), seed: s });
  const y0 = legL * (1 - agacha * 0.45);
  const corpo = (r, pos, esc, s) => parte(g, sph(r, seg), P({}, s), pos, esc, [0, 0, 0], cont, jit);
  corpo(1, [0, y0 + H * 0.3, 0], [W, H, L * 0.5], 1);
  corpo(1, [0, y0 + H * 0.4 + agacha * -0.0, L * 0.28], [W * 1.08, H * 1.1, L * 0.27], 2);
  corpo(1, [0, y0 + H * 0.3, -L * 0.3], [W * 0.95, H * 0.95, L * 0.24], 3);
  const yn = y0 + H * 0.4 + neck - agacha * 0.12, zn = L * 0.52;
  corpo(1, [0, yn - 0.02, zn - 0.1], [W * 0.62, H * 0.66, L * 0.18], 4);
  const zh = zn + headS * 0.7 + cabecaZ;
  corpo(1, [0, yn, zh], [headS * 1.1, headS * 0.88, headS], 5);
  parte(g, sph(1, 6), { ...pat, base: pat.belly || "#efd9a8", alt: null, seed: 6 }, [0, yn - headS * 0.22, zh + headS * 0.85], [headS * 0.5 * focinho, headS * 0.36, headS * 0.5 * focinho], [0, 0, 0], cont, 0);
  parte(g, sph(0.04 * focinho * headS * 4, 5), "#1a0d0a", [0, yn - headS * 0.1, zh + headS * 1.3], [1.2, 0.8, 0.8], [0, 0, 0], 1, 0);
  for (const l of [-1, 1]) {
    parte(g, cone(headS * 0.3 * orelha, headS * 0.4 * orelha, 5), P({}, 7), [l * headS * 0.7, yn + headS * 0.85, zh - headS * 0.15], [1, 1, 0.55], [-0.1, 0, l * -0.2], cont, 0);
    parte(g, sph(headS * 0.17, 8), olho, [l * headS * 0.45, yn + headS * 0.14, zh + headS * 0.82], [1.2, 0.85, 0.6], [0, 0, l * 0.25], 0, 0, brilha(olho));
    parte(g, sph(headS * 0.07, 5), "#111", [l * headS * 0.45, yn + headS * 0.14, zh + headS * 0.95], [0.4, 1.2, 0.4], [0, 0, 0], 0, 0, brilha("#111"));
  }
  for (const [sx, sz, ang] of [[-1, 1, frente], [1, 1, -frente], [-1, -1, tras], [1, -1, -tras]]) {
    const pv = G(); pv.position.set(sx * W * 0.7, y0 + H * 0.2, sz * L * 0.3); pv.rotation.x = ang * (1 + agacha * 0.5); g.add(pv);
    const ll = legL * (1 - agacha * 0.4);
    parte(pv, cil(legR * 1.15, legR * 0.8, ll, 6), P({}, 10 + sx + sz), [0, -ll / 2, 0], [1, 1, 1], [0, 0, 0], cont, jit);
    parte(pv, sph(legR * 1.3, 6), P({}, 14), [0, -ll, legR * 0.5], [1, 0.65, 1.5], [0, 0, 0], cont, 0);
  }
  let pai = G(); pai.position.set(0, y0 + H * 0.45, -L * 0.5); g.add(pai);
  const n = 7, sl = cauda / n;
  for (let i = 0; i < n; i++) {
    const s = G(); s.position.z = i ? -sl : 0; s.rotation.x = i === 0 ? 0.4 : -0.17 * caudaUp - 0.05; pai.add(s);
    parte(s, cil(ct - i * ct * 0.07, ct - i * ct * 0.07 + 0.005, sl * 1.1, 6), i === n - 1 ? "#2b1807" : P({ prob: i % 2 ? 0.7 : 0.15 }, 20 + i), [0, 0, -sl * 0.5], [1, 1, 1], [Math.PI / 2, 0, 0], cont, 0);
    pai = s;
  }
  return g;
}
const OUROP = { base: "#d9962f", alt: "#2b1807", prob: 0.3, belly: "#f0dba5" };
const ONCAS = [
  ["O1 · Musculosa à espreita (proporção real)", () => felino({ L: 2.3, W: 0.34, H: 0.42, legL: 0.75, legR: 0.11, headS: 0.27, neck: -0.12, cauda: 1.4, frente: 0.5, tras: -0.5, agacha: 0.35, pat: OUROP, seg: 8 }), 0.8, 0.12],
  ["O2 · Chibi gordinha de cabeção", () => felino({ L: 1.2, W: 0.4, H: 0.4, legL: 0.28, legR: 0.12, headS: 0.52, neck: 0.12, cauda: 0.7, ct: 0.09, frente: 0.1, tras: -0.1, pat: { ...OUROP, prob: 0.22 }, seg: 11, jit: 0.01, orelha: 1.5, focinho: 0.7 }), 0.8, 0.1],
  ["O3 · Pantera de silhueta (olhos no escuro)", () => { TINTA = new THREE.MeshBasicMaterial({ color: "#7fa8ff", side: THREE.BackSide }); const f = felino({ L: 2.1, W: 0.32, H: 0.38, legL: 0.7, headS: 0.26, neck: -0.05, cauda: 1.4, pat: { base: "#06080f", alt: "#06080f", prob: 0, belly: "#06080f" }, seg: 8, olho: "#ffe040", cont: 1.09 });
    f.traverse((m) => { if (m.isMesh && m.material.isMeshToonMaterial) m.material = brilha("#06080f"); }); return f; }, 0.8, 0.12],
  ["O4 · Geométrica de poucas faces (origami)", () => felino({ L: 2.1, W: 0.36, H: 0.4, legL: 0.7, headS: 0.3, cauda: 1.2, pat: { base: "#e8a030", alt: "#a85a14", prob: 0.5, belly: "#fbe8b0" }, seg: 4, jit: 0, orelha: 1.6 }), 0.8, 0.12],
  ["O5 · Agachada de frente (pronta para o bote)", () => felino({ L: 2.0, W: 0.4, H: 0.42, legL: 0.7, legR: 0.13, headS: 0.34, neck: -0.18, cauda: 1.2, frente: 0.15, tras: -0.5, agacha: 0.75, pat: OUROP, seg: 9, cabecaZ: 0.05 }), 0.15, 0.1],
  ["O6 · Alebrije (colorida, artesanato)", () => felino({ L: 2.0, W: 0.36, H: 0.4, legL: 0.65, headS: 0.3, cauda: 1.2, pat: { base: "#ff7a3a", alt: "#2fb8c8", prob: 0.38, belly: "#ffd84a" }, seg: 7, orelha: 1.3, olho: "#ff3a8a" }), 0.8, 0.12],
  ["O7 · Esguia de pernas longas, andando", () => felino({ L: 2.2, W: 0.26, H: 0.32, legL: 0.95, legR: 0.075, headS: 0.22, neck: 0.12, cauda: 1.6, ct: 0.055, frente: 0.55, tras: -0.5, pat: OUROP, seg: 8 }), 0.8, 0.12],
  ["O8 · Em corrida / bote (pernas abertas)", () => felino({ L: 2.2, W: 0.32, H: 0.38, legL: 0.7, headS: 0.27, neck: 0.05, cauda: 1.5, frente: 1.0, tras: -0.95, caudaUp: 1.3, pat: OUROP, seg: 8 }), 1.35, 0.2],
  ["O9 · Filhote (cabeça grande, patas grandes)", () => felino({ L: 1.0, W: 0.3, H: 0.3, legL: 0.3, legR: 0.1, headS: 0.4, neck: 0.1, cauda: 0.65, ct: 0.07, frente: 0.15, tras: -0.15, pat: { base: "#e0a850", alt: "#3a2410", prob: 0.3, belly: "#f4e4b8" }, seg: 10, jit: 0.01, orelha: 1.4, focinho: 0.8, olho: "#9ae0ff" }), 0.6, 0.1],
];

// ---------- folha 3x3 ----------
const set = new URLSearchParams(location.search).get("s") || "peoes";
const LISTA = set === "oncas" ? ONCAS : PEOES;
const CW = 600, CH = 520, W = 1800, H = 1560;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
r.setSize(W, H); r.setScissorTest(true); document.getElementById("w").append(r.domElement);
LISTA.forEach((item, i) => {
  const [nome, fazer, yaw = 0.45, alt = 0.1] = item, col = i % 3, lin = Math.floor(i / 3);
  TINTA = new THREE.MeshBasicMaterial({ color: "#070b14", side: THREE.BackSide });
  const obj = fazer(); obj.rotation.y += yaw;
  const sc = new THREE.Scene(); sc.background = new THREE.Color("#101d3c");
  sc.add(new THREE.HemisphereLight("#8fb0ff", "#1a2210", 1.5));
  const key = new THREE.DirectionalLight("#9fb8ff", 2.2); key.position.set(-2.5, 4, -2); sc.add(key);
  const fill = new THREE.DirectionalLight("#ffd9a8", 1.0); fill.position.set(2.5, 1.2, 3.5); sc.add(fill);
  const chao = new THREE.Mesh(new THREE.CircleGeometry(8, 14), new THREE.MeshLambertMaterial({ color: "#16301f", flatShading: true })); chao.rotation.x = -Math.PI / 2; sc.add(chao);
  for (let k = 0; k < 16; k++) { const a = hash(k + i * 7) * 6.28, d = 1.6 + hash(k + 9) * 2.5; const c = new THREE.Mesh(cone(0.05, 0.45, 4), new THREE.MeshLambertMaterial({ color: "#2f5a3a", flatShading: true })); c.position.set(Math.cos(a) * d, 0.22, Math.sin(a) * d); sc.add(c); }
  sc.add(obj); obj.updateMatrixWorld(true);
  const bb = new THREE.Box3().setFromObject(obj), c = bb.getCenter(new THREE.Vector3()), sz = bb.getSize(new THREE.Vector3());
  const fov = 30, t = Math.tan((fov * Math.PI) / 360), asp = CW / CH;
  const dist = Math.max(sz.y / (2 * t), sz.x / (2 * t * asp)) * 1.28 + sz.z * 0.5;
  const cam = new THREE.PerspectiveCamera(fov, asp, 0.1, 60);
  cam.position.set(c.x, c.y + sz.y * alt, c.z + dist); cam.lookAt(c);
  const x = col * CW, y = (2 - lin) * CH + 0;
  r.setViewport(x, y, CW, CH); r.setScissor(x, y, CW, CH); r.render(sc, cam);
  const lb = document.createElement("div"); lb.className = "l"; lb.style.left = x + "px"; lb.style.top = lin * CH + CH - 34 + "px"; lb.textContent = nome; document.getElementById("w").append(lb);
});
window.pronto = true;
