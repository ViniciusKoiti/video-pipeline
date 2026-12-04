// Folha de estilos low-poly (peão e onça) para o dono escolher. Não é a cena do Short.
import * as THREE from "three";
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const sat = (k, l = 1) => (c) => { const h = {}; c.getHSL(h); return c.setHSL(h.h, Math.min(1, h.s * k), Math.min(0.95, h.l * l)); };
const pastel = (k) => (c) => c.lerp(new THREE.Color("#ffffff"), k);
const escuro = (k) => (c) => c.multiplyScalar(k);
const gradN = (n, piso = 0.3) => { const d = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { const v = Math.round(255 * (piso + (1 - piso) * (i / (n - 1)))); d.set([v, v, v, 255], i * 4); } const t = new THREE.DataTexture(d, n, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; };
const TOON = (() => { const d = new Uint8Array([70, 70, 70, 255, 150, 150, 150, 255, 215, 215, 215, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 4, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const BASE = { px: 1, det: 1, seg: 7, jit: 0.03, contorno: 0, fundo: "#0e1a33", chao: "#16301f", capim: "#2f5a3a", nevoa: 0.06, spots: 0.3, mat: "flat", liso: false, caixa: false, tint: null, bake: false,
  luz: { hemi: ["#8fb0ff", "#1a2210", 1.5], key: ["#8fb0ff", 2.4, [-2.5, 4, -2]], fill: ["#ffd9a8", 0.9, [2.5, 1.2, 3.5]], rim: null, ponto: null } };
const ESTILOS = [
  { nome: "1 · Toon liso com contorno fino", mat: "toon", liso: true, seg: 14, det: 2, jit: 0, contorno: 1.045, fundo: "#14264a", tint: sat(1.15) },
  { nome: "2 · Papel dobrado (luz de estúdio)", seg: 6, jit: 0.02, fundo: "#e8e0cd", chao: "#cbbf9d", capim: "#9fb98a", nevoa: 0, tint: pastel(0.22),
    luz: { hemi: ["#ffffff", "#d8cdb0", 2.6], key: ["#ffffff", 1.4, [-2, 4, 2]], fill: ["#ffe9c8", 0.4, [3, 1, 3]], rim: null, ponto: null } },
  { nome: "3 · Crepúsculo (roxo e laranja)", fundo: "#3a1f4d", chao: "#2b1a3a", capim: "#5a3a6a", nevoa: 0.05, tint: sat(1.25),
    luz: { hemi: ["#ffb27a", "#3a1f4d", 1.1], key: ["#ff8a4a", 3.4, [-3, 1.6, -2.5]], fill: ["#7a5cff", 1.0, [3, 1.5, 3]], rim: null, ponto: null } },
  { nome: "4 · Noir com luz de contorno ciano", jit: 0.02, fundo: "#04070e", chao: "#080e16", capim: "#0e1a22", nevoa: 0.08, tint: escuro(0.55),
    luz: { hemi: ["#25344f", "#05080f", 0.7], key: ["#7a8fb8", 0.5, [2, 3, 3]], fill: null, rim: [["#3fe0ff", 7, [-2.5, 2, -3.5]], ["#3fe0ff", 5, [3.5, 1.5, -3]]], ponto: null } },
  { nome: "5 · Blocos (voxel)", caixa: true, jit: 0, fundo: "#1e3b66", chao: "#2c5a34", capim: "#3f7a46", tint: sat(1.2) },
  { nome: "6 · Massinha (stop-motion)", mat: "std", rough: 1, metal: 0, liso: true, seg: 16, det: 3, jit: 0, fundo: "#2b2a3d", chao: "#4a3d34", capim: "#5a7a4a", nevoa: 0.03, tint: sat(0.85, 1.05),
    luz: { hemi: ["#ffe3c0", "#3a3040", 2.0], key: ["#ffd9a0", 2.2, [-2.5, 3.5, 3]], fill: ["#a8b8ff", 0.5, [3, 1.2, 2]], rim: null, ponto: null } },
  { nome: "7 · Neon facetado", fundo: "#0a0220", chao: "#1a0838", capim: "#22e6ff", nevoa: 0.04, tint: sat(1.5),
    luz: { hemi: ["#6a3cff", "#0a0220", 0.7], key: ["#ff2d9b", 3.2, [-3, 2, 2]], fill: ["#22e6ff", 2.4, [3.5, 1, 2]], rim: null, ponto: null } },
  { nome: "8 · Cristal / gema", mat: "std", rough: 0.18, metal: 0.35, det: 0, seg: 5, jit: 0.02, fundo: "#0b1424", chao: "#0c1e2e", capim: "#1f5a6a", tint: sat(1.35),
    luz: { hemi: ["#7a9cff", "#0b1424", 1.0], key: ["#ffffff", 3.4, [-2, 4, 3]], fill: ["#ffb070", 1.6, [3.5, 1, 2.5]], rim: [["#9ad0ff", 3, [0, 2, -4]]], ponto: null } },
  { nome: "9 · Vetor chapado + contorno grosso", mat: "basic", bake: true, contorno: 1.09, jit: 0.02, fundo: "#243b6b", chao: "#2a6a52", capim: "#3a8a62", nevoa: 0, tint: sat(1.2) },
].map((e) => ({ ...BASE, ...e, luz: { ...BASE.luz, ...(e.luz || {}) } }));
const T0 = { mat: "toon", liso: true, seg: 14, det: 2, jit: 0, contorno: 1.05, fundo: "#14264a", tint: sat(1.15), bandas: 3, tinta: "#070b14" };
const TOONS = [
  { nome: "T1 · Cel clássico: 2 faixas, contorno preto grosso", bandas: 2, contorno: 1.08, tinta: "#000000", tint: sat(1.3) },
  { nome: "T2 · Anime: sombra roxa, contorno azul-escuro", bandas: 3, contorno: 1.05, tinta: "#1b1640", tint: sat(1.2), fundo: "#1d2250",
    luz: { hemi: ["#a8b8ff", "#5a2a8a", 1.8], key: ["#c8d8ff", 2.2, [-2.5, 4, 2]], fill: ["#ffb8a0", 0.7, [3, 1, 3]], rim: null, ponto: null } },
  { nome: "T3 · Toon + luz de contorno do luar", bandas: 3, rim: ["#9fc4ff", 1.1], contorno: 1.035, tinta: "#050810", fundo: "#0b1530",
    luz: { hemi: ["#5d78b8", "#0b1228", 1.0], key: ["#9fb8ff", 2.0, [-2.5, 3, -1]], fill: ["#ffd9a8", 0.5, [3, 1.2, 3.5]], rim: null, ponto: null } },
  { nome: "T4 · Sticker: contorno branco grosso", bandas: 3, contorno: 1.075, tinta: "#f2f5ff", tint: sat(1.2), fundo: "#101b38" },
  { nome: "T5 · Ilustração: grão de papel e vinheta", bandas: 4, contorno: 1.03, tinta: "#1a1008", grao: true, tint: sat(0.95), fundo: "#2a3350", chao: "#2a3a2a",
    luz: { hemi: ["#cdd8ff", "#3a3048", 1.7], key: ["#ffe3b8", 2.1, [-2.5, 4, 3]], fill: null, rim: null, ponto: null } },
  { nome: "T6 · Animação de estúdio: 5 faixas, luz quente", bandas: 5, contorno: 0, tint: sat(1.1), fundo: "#2c2a4a", chao: "#3a4a34",
    luz: { hemi: ["#ffe9d0", "#4a3a58", 2.1], key: ["#ffd9a0", 2.3, [-2.5, 3.5, 3]], fill: ["#9fb4ff", 0.6, [3, 1.2, 2]], rim: null, ponto: null } },
  { nome: "T7 · Azul monocromático + acento de lampião", bandas: 3, contorno: 1.04, tinta: "#040812", fundo: "#0d1f44", chao: "#102a4a", capim: "#1d4a78",
    tint: (c) => { const h = {}; c.getHSL(h); const quente = h.h < 0.14 && h.s > 0.5 && h.l > 0.3; return quente ? c : c.setHSL(0.6, 0.45, h.l * 0.85); } },
  { nome: "T8 · Toon facetado (faces planas + contorno)", liso: false, seg: 7, det: 1, jit: 0.03, bandas: 3, contorno: 1.06, tinta: "#050810", tint: sat(1.2) },
  { nome: "T9 · Vinil de brinquedo: brilho especular", bandas: 3, spec: true, contorno: 1.04, tinta: "#101428", tint: sat(1.25), fundo: "#1a2a52",
    luz: { hemi: ["#b8c8ff", "#2a2a50", 1.7], key: ["#ffffff", 2.6, [-2, 4, 3]], fill: ["#ffd0a0", 0.8, [3, 1, 3]], rim: null, ponto: null } },
].map((e) => ({ ...BASE, ...T0, ...e, luz: { ...BASE.luz, ...(e.luz || {}) } }));


// geometria facetada: deforma vértices (por posição), separa faces e pinta cada uma
function facetar(geo, S, { base, alt = null, prob = 0, barriga = null, seed = 1, jit = S.jit }) {
  const p = geo.attributes.position;
  if (jit) for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = Math.round((x * 31.7 + y * 17.3 + z * 11.1) * 100) + seed;
    p.setXYZ(i, x + (hash(k) - 0.5) * jit, y + (hash(k + 1) - 0.5) * jit, z + (hash(k + 2) - 0.5) * jit);
  }
  const g = S.liso ? geo : (geo.index ? geo.toNonIndexed() : geo);
  g.computeVertexNormals();
  const pos = g.attributes.position, nor = g.attributes.normal, n = pos.count, cor = new Float32Array(n * 3);
  const L = new THREE.Vector3(-0.4, 0.8, 0.5).normalize();
  const pinta = (i, ruido, ny, nv) => {
    let c = new THREE.Color(base);
    if (barriga && ny < -0.35) c = new THREE.Color(barriga);
    else if (alt && ruido < prob) c = new THREE.Color(alt);
    c.offsetHSL(0, 0, (hash(i * 3.1 + seed) - 0.5) * (S.liso ? 0.02 : 0.06));
    if (S.tint) S.tint(c);
    if (S.bake) c.multiplyScalar(0.62 + 0.5 * Math.max(0, nv.dot(L)));
    return c;
  };
  const nv = new THREE.Vector3();
  if (S.liso) {
    for (let i = 0; i < n; i++) {
      const cell = Math.floor(pos.getX(i) * (S.celula || 5)) * 7 + Math.floor(pos.getY(i) * (S.celula || 5)) * 13 + Math.floor(pos.getZ(i) * (S.celula || 5)) * 19 + seed;
      nv.fromBufferAttribute(nor, i); const c = pinta(i, hash(cell), nor.getY(i), nv);
      cor.set([c.r, c.g, c.b], i * 3);
    }
  } else {
    for (let f = 0; f < n / 3; f++) {
      nv.fromBufferAttribute(nor, f * 3); const c = pinta(f, hash(f * 1.7 + seed), nor.getY(f * 3), nv);
      for (let k = 0; k < 3; k++) cor.set([c.r, c.g, c.b], (f * 3 + k) * 3);
    }
  }
  g.setAttribute("color", new THREE.BufferAttribute(cor, 3));
  return g;
}

const ANIME = [
  { nome: "A1 · Anime clássico (céu de entardecer)", bandas: 3, contorno: 1.03, tinta: "#2a1233", seg: 22, det: 3, celula: 9, rim: ["#ffd2e6", 0.7], anime: true, tint: sat(1.25), fundo: "#2a2352", nevoa: 0, chao: "#2f3d44", capim: "#4c6a58",
    ceu: "linear-gradient(#1a1850 0%,#4a2a78 40%,#c75a8a 72%,#ffb070 100%)", brilho: "rgba(255,170,200,0.35)",
    luz: { hemi: ["#c8b8ff", "#4a3a60", 1.7], key: ["#ffd0b0", 2.2, [-2.5, 3, -1.5]], fill: ["#8fb0ff", 0.6, [3, 1.2, 3]], rim: null, ponto: null } },
  { nome: "A2 · Anime cinematográfico (noite, lua e brilho)", bandas: 4, contorno: 0, seg: 22, det: 3, celula: 9, rim: ["#8fd8ff", 1.5], anime: true, tint: sat(1.3), fundo: "#071230", nevoa: 0, chao: "#0f2238", capim: "#1d4a6a",
    ceu: "radial-gradient(circle at 78% 14%,#f4f8ff 0 22px,#9fc4ff 24px,rgba(120,170,255,0.25) 70px,rgba(0,0,0,0) 150px),radial-gradient(1.5px 1.5px at 20% 12%,#fff,transparent),radial-gradient(1.5px 1.5px at 55% 8%,#fff,transparent),radial-gradient(1px 1px at 38% 22%,#fff,transparent),radial-gradient(1.5px 1.5px at 8% 30%,#fff,transparent),radial-gradient(1px 1px at 66% 28%,#fff,transparent),linear-gradient(#030a22 0%,#0a2050 55%,#1a4a8a 100%)", brilho: "rgba(110,190,255,0.55)",
    luz: { hemi: ["#5d88d8", "#0b1a38", 1.3], key: ["#a8d0ff", 2.4, [-2.5, 3, -2]], fill: ["#ff9ac8", 0.9, [3, 1.2, 3]], rim: null, ponto: null } },
  { nome: "A3 · Anime pintado (estilo Ghibli)", bandas: 4, contorno: 1.025, tinta: "#4a2e1a", seg: 22, det: 3, celula: 9, anime: true, grao: true, tint: sat(0.95, 1.05), fundo: "#7aa0c8", nevoa: 0, chao: "#6a8a52", capim: "#8aa862",
    ceu: "radial-gradient(ellipse 180px 70px at 25% 22%,rgba(255,255,255,0.95),rgba(255,255,255,0) 70%),radial-gradient(ellipse 220px 80px at 75% 12%,rgba(255,255,255,0.9),rgba(255,255,255,0) 70%),radial-gradient(ellipse 160px 60px at 60% 35%,rgba(255,255,255,0.8),rgba(255,255,255,0) 70%),linear-gradient(#5a8ad0 0%,#9cc4e8 60%,#f4e8c8 100%)", brilho: "rgba(255,240,200,0.0)",
    luz: { hemi: ["#fff4dc", "#6a7a4a", 2.1], key: ["#fff0c8", 2.4, [-2.5, 4, 3]], fill: ["#bcd8ff", 0.6, [3, 1.2, 2]], rim: null, ponto: null } },
].map((e) => ({ ...BASE, ...T0, ...e, luz: { ...BASE.luz, ...(e.luz || {}) } }));

function toonMat(S) {
  const m = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: gradN(S.bandas || 3) });
  if (S.rim || S.spec) m.onBeforeCompile = (sh) => {
    sh.uniforms.rimC = { value: new THREE.Color(S.rim ? S.rim[0] : "#ffffff") }; sh.uniforms.rimK = { value: S.rim ? S.rim[1] : 0 }; sh.uniforms.specK = { value: S.spec ? 1 : 0 };
    sh.fragmentShader = "uniform vec3 rimC; uniform float rimK; uniform float specK;\n" + sh.fragmentShader.replace("#include <opaque_fragment>",
      `vec3 nn = normalize(vNormal), vv = normalize(vViewPosition);
       float rim = pow(1.0 - clamp(dot(nn, vv), 0.0, 1.0), 2.6);
       outgoingLight += rimC * smoothstep(0.35, 0.75, rim) * rimK;
       vec3 hh = normalize(vv + normalize(vec3(-0.4, 0.8, 0.6)));
       outgoingLight += vec3(1.0) * specK * smoothstep(0.93, 0.95, pow(max(dot(nn, hh), 0.0), 1.0));
       #include <opaque_fragment>`);
  };
  return m;
}

function montar(S) {
  const mat = S.mat === "toon" ? toonMat(S)
    : S.mat === "std" ? new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: !S.liso, roughness: S.rough, metalness: S.metal })
    : S.mat === "basic" ? new THREE.MeshBasicMaterial({ vertexColors: true })
    : new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
  const tinta = new THREE.MeshBasicMaterial({ color: S.tinta || "#070b14", side: THREE.BackSide });
  const unlit = (c) => new THREE.MeshBasicMaterial({ color: c });
  const parte = (pai, geo, opc, x, y, z, esc = [1, 1, 1], rot = [0, 0, 0], m = mat) => {
    const o = new THREE.Mesh(opc === null ? geo : facetar(geo, S, opc), m);
    o.position.set(x, y, z); o.scale.set(...esc); o.rotation.set(...rot); pai.add(o);
    if (S.contorno && m === mat) { const l = new THREE.Mesh(o.geometry, tinta); l.scale.setScalar(S.contorno); o.add(l); }
    return o;
  };
  const ico = (r, d = S.det) => (S.caixa ? new THREE.BoxGeometry(r * 1.7, r * 1.7, r * 1.7) : new THREE.IcosahedronGeometry(r, d));
  const esf = (r, a = S.seg, b = Math.max(4, S.seg - 2)) => (S.caixa ? new THREE.BoxGeometry(r * 1.7, r * 1.7, r * 1.7) : new THREE.SphereGeometry(r, a, b));
  const cil = (r1, r2, h, s = S.seg) => (S.caixa ? new THREE.BoxGeometry(Math.max(r1, r2) * 1.7, h, Math.max(r1, r2) * 1.7) : new THREE.CylinderGeometry(r1, r2, h, s));

  // ---------- peão ----------
  const peao = new THREE.Group();
  const pele = { base: "#e3a273", seed: 3 }, camisa = { base: "#cdbf9d", seed: 5 }, calca = { base: "#5a4630", seed: 7 };
  const botas = { base: "#3a2616", seed: 9 }, chapeu = { base: "#dcb85e", seed: 11 }, faixa = { base: "#6b3f1b", seed: 13 }, lenco = { base: "#d23a2e", seed: 15 };
  const cab = new THREE.Group(); cab.position.y = 1.0; peao.add(cab);
  parte(cab, ico(0.42), pele, 0, 0, 0);
  if (S.anime) for (const [x, r] of [[-0.3, 0.5], [-0.15, 0.2], [0, 0], [0.15, -0.2], [0.3, -0.5]]) parte(cab, new THREE.ConeGeometry(0.085, 0.22, 5), { base: "#5a3216", jit: 0, seed: 70 + x * 9 }, x, 0.24, 0.36, [1, 1, 0.8], [0.35, 0, Math.PI + r]);
  for (const l of [-1, 1]) {
    parte(cab, ico(0.09, 0), pele, l * 0.41, -0.02, 0, [0.6, 1, 0.8]);
    if (S.anime) { // íris grande com dois brilhos, pálpebra marcada
      parte(cab, esf(0.12, 10, 8), { base: "#fbf7ee", jit: 0 }, l * 0.16, 0.04, 0.35, [1, 1.2, 0.55]);
      parte(cab, esf(0.095, 10, 8), { base: "#9a4e1a", jit: 0 }, l * 0.16, 0.035, 0.385, [1, 1.25, 0.6]);
      parte(cab, esf(0.058, 8, 6), { base: "#1a0c04", jit: 0 }, l * 0.16, 0.03, 0.41, [1, 1.25, 0.6], [0, 0, 0], unlit("#1a0c04"));
      parte(cab, esf(0.03, 6, 5), { base: "#fff", jit: 0 }, l * 0.16 - 0.03, 0.095, 0.438, [1, 1, 0.5], [0, 0, 0], unlit("#ffffff"));
      parte(cab, esf(0.014, 6, 5), { base: "#fff", jit: 0 }, l * 0.16 + 0.035, -0.02, 0.44, [1, 1, 0.5], [0, 0, 0], unlit("#ffffff"));
      parte(cab, new THREE.BoxGeometry(0.26, 0.022, 0.03), { base: "#2a1208", jit: 0 }, l * 0.16, 0.165, 0.375, [1, 1, 1], [0, 0, l * 0.1], unlit("#2a1208"));
    } else {
    // olhos: esfera branca, pupila grande, brilho
    parte(cab, esf(0.115, 8, 6), { base: "#f6f4ee", jit: 0 }, l * 0.16, 0.04, 0.35, [1, 1.12, 0.6]);
    parte(cab, esf(0.07, 8, 6), { base: "#241608", jit: 0 }, l * 0.16 - l * 0.005, 0.035, 0.405, [1, 1.1, 0.6]);
    parte(cab, esf(0.022, 5, 4), { base: "#ffffff", jit: 0 }, l * 0.16 + 0.02, 0.075, 0.435);
    }
    // sobrancelha levemente erguida (susto, não velhice)
    parte(cab, new THREE.BoxGeometry(0.15, 0.03, 0.04), { base: "#5a3416", jit: 0 }, l * 0.16, 0.2, 0.36, [1, 1, 1], [0, 0, l * 0.18]);
    parte(cab, new THREE.CircleGeometry(0.06, 6), { base: "#f08a78", jit: 0 }, l * 0.27, -0.1, 0.32, [1, 0.7, 1], [0, l * 0.5, 0]);
  }
  parte(cab, ico(0.06, 0), pele, 0, -0.04, 0.42, [1, 0.9, 1]);
  parte(cab, esf(0.05, 6, 4), { base: "#5a1d12", jit: 0 }, 0, -0.2, 0.37, [1.1, 0.8, 0.5]);
  parte(cab, cil(0.3, 0.33, 0.26, 9), chapeu, 0, 0.42, 0);
  parte(cab, cil(0.335, 0.335, 0.07, 9), faixa, 0, 0.35, 0);
  parte(cab, cil(0.6, 0.6, 0.05, 11), chapeu, 0, 0.3, 0);
  parte(peao, cil(0.3, 0.36, 0.6, 7), camisa, 0, 0.42, 0);
  parte(peao, new THREE.TorusGeometry(0.3, 0.075, 4, 9), lenco, 0, 0.72, 0, [1, 1, 1], [Math.PI / 2, 0, 0]);
  parte(peao, new THREE.BoxGeometry(0.1, 0.16, 0.04), lenco, 0.1, 0.62, 0.3);
  for (const l of [-1, 1]) {
    const br = new THREE.Group(); br.position.set(l * 0.38, 0.66, 0); br.rotation.z = l * 0.25; peao.add(br);
    parte(br, cil(0.085, 0.07, 0.5, 5), camisa, 0, -0.25, 0);
    parte(br, ico(0.09, 0), pele, 0, -0.54, 0);
    parte(peao, cil(0.1, 0.09, 0.45, 5), calca, l * 0.14, 0.0, 0);
    parte(peao, new THREE.BoxGeometry(0.2, 0.12, 0.3), botas, l * 0.14, -0.2, 0.04);
  }
  peao.position.y = 0.2;

  // ---------- onça ----------
  const onca = new THREE.Group();
  const o = { base: "#d9962f", alt: "#2b1807", prob: S.spots, barriga: "#f0dba5" };
  const sd = (n) => ({ ...o, seed: n });
  const cabO = new THREE.Group(); cabO.position.set(0, 0.84, 1.05); onca.add(cabO);
  parte(onca, esf(1, S.seg + 1, S.seg - 1), sd(21), 0, 0.78, 0, [0.34, 0.33, 1.0]);
  parte(onca, esf(1, S.seg, S.seg - 2), sd(22), 0, 0.84, 0.55, [0.38, 0.4, 0.5]);
  parte(onca, esf(1, S.seg, S.seg - 2), sd(23), 0, 0.78, -0.6, [0.34, 0.34, 0.45]);
  parte(onca, esf(1, S.seg, S.seg - 2), sd(24), 0, 0.85, 0.95, [0.24, 0.25, 0.36], [-0.3, 0, 0]);
  parte(cabO, esf(1, S.seg + 1, S.seg - 1), sd(25), 0, 0, 0, [0.31, 0.25, 0.3]);
  parte(cabO, esf(1, S.seg, 4), { base: "#efd9a8", alt: "#2b1807", prob: 0.1, seed: 26 }, 0, -0.08, 0.26, [0.15, 0.1, 0.15]);
  parte(cabO, new THREE.ConeGeometry(0.06, 0.05, 4), { base: "#1a0d06", jit: 0 }, 0, -0.03, 0.4, [1, 1, 1], [Math.PI / 2, 0, 0]);
  for (const l of [-1, 1]) {
    parte(cabO, new THREE.ConeGeometry(0.095, 0.13, S.seg > 5 ? 6 : 4), sd(27), l * 0.2, 0.22, -0.06, [1, 1, 0.6], [-0.2, 0, l * -0.2]);
    const ol = parte(cabO, esf(0.05, 6, 5), { base: "#ffe27a", jit: 0 }, l * 0.14, 0.04, 0.24, [1.2, 0.8, 0.6], [0, 0, l * 0.3], unlit("#ffe27a"));
    parte(cabO, esf(0.022, 5, 4), { base: "#111", jit: 0 }, l * 0.14, 0.04, 0.275, [0.5, 1, 0.5], [0, 0, 0], unlit("#120a04"));
    for (const z of [0.58, -0.58]) {
      const leg = new THREE.Group(); leg.position.set(l * 0.2, 0.7, z); leg.rotation.x = z > 0 ? l * 0.35 : -l * 0.35; onca.add(leg);
      parte(leg, cil(0.12, 0.085, 0.7, S.seg > 5 ? 6 : 5), sd(30 + z * 5 + l), 0, -0.35, 0);
      parte(leg, esf(1, 6, 4), sd(40 + l), 0, -0.7, 0.05, [0.11, 0.07, 0.16]);
    }
  }
  let pai = new THREE.Group(); pai.position.set(0, 0.88, -0.98); onca.add(pai);
  for (let i = 0; i < 7; i++) {
    const seg = new THREE.Group(); seg.position.z = i ? -0.2 : 0; seg.rotation.x = i === 0 ? 0.55 : -0.2; pai.add(seg);
    parte(seg, cil(0.085 - i * 0.006, 0.09 - i * 0.006, 0.22, 5), i === 6 ? { base: "#2b1807", jit: 0, seed: 50 } : { ...sd(51 + i), prob: i % 2 ? 0.7 : 0.2 }, 0, 0, -0.1, [1, 1, 1], [Math.PI / 2, 0, 0]);
    pai = seg;
  }
  onca.position.y = 0.0;
  return { peao, onca };
}

function coluna(S) {
  const raiz = document.getElementById("g"), div = document.createElement("div"); div.className = "c";
  raiz.append(div);
  const W = 600, H = 1040, pw = Math.round(W / S.px), ph = Math.round(H / S.px);
  const r = new THREE.WebGLRenderer({ antialias: S.px === 1, preserveDrawingBuffer: true, alpha: !!S.ceu });
  r.setSize(pw, ph, false); r.setScissorTest(true); r.domElement.style.width = W + "px"; r.domElement.style.height = H + "px";
  if (S.px > 1) r.domElement.className = "px";
  const cv = document.createElement("div"); cv.style.cssText = "position:relative;width:600px;height:1040px;" + (S.ceu ? `background:${S.ceu};background-size:100% 50%;background-repeat:repeat-y;` : "");
  if (S.ceu && S.brilho) r.domElement.style.filter = `drop-shadow(0 0 16px ${S.brilho})`;
  cv.append(r.domElement); div.append(cv);
  if (S.grao) { const o = document.createElement("div"); o.style.cssText = "position:absolute;left:0;top:0;width:600px;height:1040px;pointer-events:none;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 45%,rgba(0,0,0,0.55) 100%)"; div.append(o);
    const n = document.createElement("div"); n.style.cssText = "position:absolute;left:0;top:0;width:600px;height:1040px;pointer-events:none;mix-blend-mode:overlay;opacity:0.55;background-image:url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='f'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 1.4 -0.2'/></filter><rect width='300' height='300' filter='url(%23f)'/></svg>\")"; div.append(n); }
  const t = document.createElement("div"); t.className = "t"; t.textContent = S.nome; div.append(t);
  const { peao, onca } = montar(S);
  const celula = (obj, y0, cam, alvo, fov, quente) => {
    const sc = new THREE.Scene(); sc.background = S.ceu ? null : new THREE.Color(S.fundo); sc.fog = new THREE.FogExp2(S.fundo, S.nevoa);
    const Z = S.luz;
    sc.add(new THREE.HemisphereLight(Z.hemi[0], Z.hemi[1], Z.hemi[2]));
    const dir = ([c, i, p]) => { const d = new THREE.DirectionalLight(c, i); d.position.set(...p); sc.add(d); };
    dir(Z.key); if (Z.fill) dir(Z.fill); if (Z.rim) Z.rim.forEach(dir);
    if (quente && S.mat !== "basic") { const p = new THREE.PointLight("#ffb054", 14, 8); p.position.set(-1.1, 1.0, 1.3); sc.add(p); }
    const chao = new THREE.Mesh(new THREE.CircleGeometry(6, 14), new THREE.MeshLambertMaterial({ color: S.chao, flatShading: true })); chao.rotation.x = -Math.PI / 2; sc.add(chao);
    for (let i = 0; i < 26; i++) { // tufos de capim em cone
      const a = hash(i) * 6.28, d = 1.4 + hash(i + 9) * 3;
      const c = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.5 + hash(i + 3) * 0.4, 4), new THREE.MeshLambertMaterial({ color: S.capim, flatShading: true }));
      c.position.set(Math.cos(a) * d, 0.25, Math.sin(a) * d); sc.add(c);
    }
    sc.add(obj);
    const camera = new THREE.PerspectiveCamera(fov, W / (H / 2), 0.1, 50); camera.position.set(...cam); camera.lookAt(...alvo);
    r.setViewport(0, y0, pw, ph / 2); r.setScissor(0, y0, pw, ph / 2); r.render(sc, camera);
  };
  celula(peao, ph / 2, [0, 1.45, 3.7], [0, 0.95, 0], 32, false);
  celula(onca, 0, [3.0, 1.45, 3.4], [0, 0.78, 0.15], 36, true);
}
const g = Number(new URLSearchParams(location.search).get("g") || 0);
const Q = new URLSearchParams(location.search).get("s");
const LISTA = Q === "toon" ? TOONS : Q === "anime" ? ANIME : ESTILOS;
LISTA.slice(g * 3, g * 3 + 3).forEach(coluna);
window.pronto = true;
