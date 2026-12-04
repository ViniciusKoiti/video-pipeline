// Folha de estilos low-poly (peão e onça) para o dono escolher. Não é a cena do Short.
import * as THREE from "three";
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const ESTILOS = [
  { nome: "A · Facetado natural", det: 1, seg: 7, jit: 0.035, contorno: 0, px: 1, fundo: "#0e1a33", lua: "#8fb0ff", quente: 0.0, spots: 0.3 },
  { nome: "B · Facetado + contorno de tinta", det: 1, seg: 7, jit: 0.03, contorno: 1.07, px: 1, fundo: "#1a2f58", lua: "#a8c4ff", quente: 1.2, spots: 0.3 },
  { nome: "C · Ultra low-poly (PS1)", det: 0, seg: 5, jit: 0.0, contorno: 0, px: 4, fundo: "#101c38", lua: "#9fbaff", quente: 0.4, spots: 0.34 },
];

// geometria facetada: deforma vértices (por posição), separa faces e pinta cada uma
function facetar(geo, S, { base, alt = null, prob = 0, barriga = null, seed = 1, jit = S.jit }) {
  const p = geo.attributes.position;
  if (jit) for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = Math.round((x * 31.7 + y * 17.3 + z * 11.1) * 100) + seed;
    p.setXYZ(i, x + (hash(k) - 0.5) * jit, y + (hash(k + 1) - 0.5) * jit, z + (hash(k + 2) - 0.5) * jit);
  }
  const g = geo.index ? geo.toNonIndexed() : geo;
  g.computeVertexNormals();
  const n = g.attributes.position.count, cor = new Float32Array(n * 3), nor = g.attributes.normal;
  for (let f = 0; f < n / 3; f++) {
    let c = new THREE.Color(base);
    if (barriga && nor.getY(f * 3) < -0.35) c = new THREE.Color(barriga);
    else if (alt && hash(f * 1.7 + seed) < prob) c = new THREE.Color(alt);
    c.offsetHSL(0, 0, (hash(f * 3.1 + seed) - 0.5) * 0.06);
    for (let k = 0; k < 3; k++) cor.set([c.r, c.g, c.b], (f * 3 + k) * 3);
  }
  g.setAttribute("color", new THREE.BufferAttribute(cor, 3));
  return g;
}

function montar(S) {
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
  const tinta = new THREE.MeshBasicMaterial({ color: "#070b14", side: THREE.BackSide });
  const unlit = (c) => new THREE.MeshBasicMaterial({ color: c });
  const parte = (pai, geo, opc, x, y, z, esc = [1, 1, 1], rot = [0, 0, 0], m = mat) => {
    const o = new THREE.Mesh(opc === null ? geo : facetar(geo, S, opc), m);
    o.position.set(x, y, z); o.scale.set(...esc); o.rotation.set(...rot); pai.add(o);
    if (S.contorno && m === mat) { const l = new THREE.Mesh(o.geometry, tinta); l.scale.setScalar(S.contorno); o.add(l); }
    return o;
  };
  const ico = (r, d = S.det) => new THREE.IcosahedronGeometry(r, d);
  const esf = (r, a = S.seg, b = Math.max(4, S.seg - 2)) => new THREE.SphereGeometry(r, a, b);
  const cil = (r1, r2, h, s = S.seg) => new THREE.CylinderGeometry(r1, r2, h, s);

  // ---------- peão ----------
  const peao = new THREE.Group();
  const pele = { base: "#e3a273", seed: 3 }, camisa = { base: "#cdbf9d", seed: 5 }, calca = { base: "#5a4630", seed: 7 };
  const botas = { base: "#3a2616", seed: 9 }, chapeu = { base: "#dcb85e", seed: 11 }, faixa = { base: "#6b3f1b", seed: 13 }, lenco = { base: "#d23a2e", seed: 15 };
  const cab = new THREE.Group(); cab.position.y = 1.0; peao.add(cab);
  parte(cab, ico(0.42), pele, 0, 0, 0);
  for (const l of [-1, 1]) {
    parte(cab, ico(0.09, 0), pele, l * 0.41, -0.02, 0, [0.6, 1, 0.8]);
    // olhos: esfera branca, pupila grande, brilho
    parte(cab, esf(0.115, 8, 6), { base: "#f6f4ee", jit: 0 }, l * 0.16, 0.04, 0.35, [1, 1.12, 0.6]);
    parte(cab, esf(0.07, 8, 6), { base: "#241608", jit: 0 }, l * 0.16 - l * 0.005, 0.035, 0.405, [1, 1.1, 0.6]);
    parte(cab, esf(0.022, 5, 4), { base: "#ffffff", jit: 0 }, l * 0.16 + 0.02, 0.075, 0.435);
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
  const r = new THREE.WebGLRenderer({ antialias: S.px === 1, preserveDrawingBuffer: true });
  r.setSize(pw, ph, false); r.setScissorTest(true); r.domElement.style.width = W + "px"; r.domElement.style.height = H + "px";
  if (S.px > 1) r.domElement.className = "px";
  div.append(r.domElement);
  const t = document.createElement("div"); t.className = "t"; t.textContent = S.nome; div.append(t);
  const { peao, onca } = montar(S);
  const celula = (obj, y0, cam, alvo, fov, quente) => {
    const sc = new THREE.Scene(); sc.background = new THREE.Color(S.fundo); sc.fog = new THREE.FogExp2(S.fundo, 0.06);
    sc.add(new THREE.HemisphereLight(S.lua, "#1a2210", 1.5));
    const lua = new THREE.DirectionalLight(S.lua, 2.4); lua.position.set(-2.5, 4, -2); sc.add(lua);
    const frente = new THREE.DirectionalLight("#ffd9a8", 0.6 + S.quente * 0.7); frente.position.set(2.5, 1.2, 3.5); sc.add(frente);
    if (quente) { const p = new THREE.PointLight("#ffb054", 18 * S.quente, 8); p.position.set(-1.1, 1.0, 1.3); sc.add(p); }
    const chao = new THREE.Mesh(new THREE.CircleGeometry(6, 14), new THREE.MeshLambertMaterial({ color: "#16301f", flatShading: true })); chao.rotation.x = -Math.PI / 2; sc.add(chao);
    for (let i = 0; i < 26; i++) { // tufos de capim em cone
      const a = hash(i) * 6.28, d = 1.4 + hash(i + 9) * 3;
      const c = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.5 + hash(i + 3) * 0.4, 4), new THREE.MeshLambertMaterial({ color: "#2f5a3a", flatShading: true }));
      c.position.set(Math.cos(a) * d, 0.25, Math.sin(a) * d - (cam[2] > 0 ? 0 : 0)); sc.add(c);
    }
    sc.add(obj);
    const camera = new THREE.PerspectiveCamera(fov, W / (H / 2), 0.1, 50); camera.position.set(...cam); camera.lookAt(...alvo);
    r.setViewport(0, y0, pw, ph / 2); r.setScissor(0, y0, pw, ph / 2); r.render(sc, camera);
  };
  celula(peao, ph / 2, [0, 1.45, 3.7], [0, 0.95, 0], 32, false);
  celula(onca, 0, [3.0, 1.45, 3.4], [0, 0.78, 0.15], 36, true);
}
ESTILOS.forEach(coluna);
window.pronto = true;
