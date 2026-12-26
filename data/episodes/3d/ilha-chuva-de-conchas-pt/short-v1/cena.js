// A ilha: base comum (mundo, elenco, ajudantes, desenho e legenda). Extraída de ../cap2/cena.js; montar.py a junta.
// Elenco Kenney Mini Characters e cenário Kenney Pirate Kit (CC0); olhos, sobrancelhas, boca e objetos feitos aqui.
// window.renderFrame(f) não usa relógio. Desenho 2D em 1280x720, saída em 1920x1080 (PX).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

const L = 720, A = 1280, PX = 1.5;
const T = await (await fetch("./tempo.json")).json();
const F = T.falas, M = T.marcas, FPS = T.fps;
const lim = (x) => Math.min(1, Math.max(0, x));
const suave = (k) => { k = lim(k); return k * k * (3 - 2 * k); };
const mola = (k) => { k = lim(k); return 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2; };
const lerp = (a, b, k) => a + (b - a) * k;
const entre = (t, a, b) => t >= a && t < b;
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const gltf = new GLTFLoader();
const P = "./pacotes/kenney-pirate/Models/GLB%20format/";
const MC = "./pacotes/kenney-mini/Models/GLB%20format/";

const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
gl.setSize(L * PX, A * PX, false); gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.05;
const out = document.createElement("canvas"); out.width = L * PX; out.height = A * PX; document.body.appendChild(out);
const ctx = out.getContext("2d");
const cena = new THREE.Scene();
const ceu = document.createElement("canvas"); ceu.width = 4; ceu.height = 256;
{ const c = ceu.getContext("2d"), g = c.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, "#3d8fdc"); g.addColorStop(0.5, "#9fd2f0"); g.addColorStop(0.72, "#ffe6bd"); c.fillStyle = g; c.fillRect(0, 0, 4, 256); }
cena.background = new THREE.CanvasTexture(ceu); cena.background.colorSpace = THREE.SRGBColorSpace;
cena.fog = new THREE.Fog(0xcfe6ee, 36, 105);
cena.add(new THREE.HemisphereLight(0xdbeeff, 0xb78a55, 1.5));
const sol = new THREE.DirectionalLight(0xffe4b8, 2.4); sol.position.set(-9, 14, 10); sol.castShadow = true;
sol.shadow.mapSize.set(2048, 2048); sol.shadow.radius = 4; Object.assign(sol.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, far: 60 }); sol.shadow.bias = -0.0006; sol.shadow.normalBias = 0.03; cena.add(sol);
const preencher = new THREE.DirectionalLight(0xdfe9ff, 1.1); preencher.position.set(4, 5, 14); cena.add(preencher);
const cam = new THREE.PerspectiveCamera(30, L / A, 0.1, 400);

const mat = (cor, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: 0.92, flatShading: true, ...extra });
const liso = (cor) => new THREE.MeshBasicMaterial({ color: cor, toneMapped: false });
function malha(geo, m, x = 0, y = 0, z = 0, pai = cena) { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; pai.add(o); return o; }
const caixa = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const cil = (r1, r2, h, n = 12) => new THREE.CylinderGeometry(r1, r2, h, n);

// ilha e mar
const ilha = new THREE.Mesh(cil(12.5, 14.5, 1.4, 48), mat(0xf0cd8c)); ilha.position.y = -0.7; ilha.receiveShadow = true; cena.add(ilha);
const raso = new THREE.Mesh(new THREE.CircleGeometry(18, 64), new THREE.MeshBasicMaterial({ color: 0x66d3d0, transparent: true, opacity: 0.85 })); raso.rotation.x = -Math.PI / 2; raso.position.y = -0.62; cena.add(raso);
const espuma = new THREE.Mesh(new THREE.RingGeometry(13.9, 14.5, 80), new THREE.MeshBasicMaterial({ color: 0xffffff })); espuma.rotation.x = -Math.PI / 2; espuma.position.y = -0.58; cena.add(espuma);
const gm = new THREE.PlaneGeometry(260, 260, 90, 90); const marBase = gm.attributes.position.array.slice();
const mar = new THREE.Mesh(gm, mat(0x1aa0b4, { roughness: 0.55 })); mar.rotation.x = -Math.PI / 2; mar.position.y = -0.8; cena.add(mar);
for (const [x, y, z, s] of [[-26, 14, -70, 3.2], [-22, 13, -70, 2.2], [18, 18, -80, 3], [23, 17, -80, 2], [2, 21, -90, 2.4]]) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 2), new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false })); m.scale.y = 0.45; m.position.set(x, y, z); cena.add(m); }

async function peca(nome, alt, x, z, giro = 0, y = 0) {
  const o = (await gltf.loadAsync(P + nome + ".glb")).scene;
  const cx = new THREE.Box3().setFromObject(o), t = cx.getSize(new THREE.Vector3());
  const k = alt / t.y; o.scale.setScalar(k);
  const g = new THREE.Group(); o.position.y = -cx.min.y * k; g.add(o); g.position.set(x, y, z); g.rotation.y = giro;
  o.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); cena.add(g); return g;
}
const palmas = [await peca("palm-detailed-bend", 5.4, -8.2, -4.5, 0.4), await peca("palm-detailed-straight", 4.6, -10, -1.0, 2), await peca("palm-bend", 4.8, 9.2, -5.0, 3.4), await peca("palm-straight", 3.9, 10.6, -1.4, 1)];
await peca("structure-platform-small", 1.25, -4.9, -1.9, 0.2); await peca("barrel", 0.75, -3.4, -1.5); await peca("crate", 0.65, -6.5, -0.9, 0.5);
await peca("structure-roof", 3.1, 2.1, -1.7, -0.25); await peca("barrel", 0.75, 3.5, -1.5); await peca("crate-bottles", 0.6, 0.6, -2.0, 0.4);
await peca("tower-watch", 6.2, 8.6, -10, -0.5); await peca("structure-platform-dock-small", 1.0, -1.0, -8.4, 0.1); await peca("boat-row-large", 1.1, 2.6, -8.8, 1.4);
await peca("boat-row-small", 0.9, -10.5, 5, 0.9, -0.55); await peca("ship-small", 7, -17, -34, 1.2, -1.6);
await peca("rocks-sand-a", 1.4, 11, -7, 0.3); await peca("rocks-sand-b", 1.0, -11.4, -5, 2);
for (let i = 0; i < 18; i++) await peca(i % 2 ? "grass-plant" : "grass-patch", 0.2 + hash(i) * 0.18, (hash(i + 3) - 0.5) * 21, -4.2 - hash(i + 7) * 4, hash(i) * 6);

// objetos da cena
const crateSandalias = await peca("crate", 0.7, 1.75, 0.15, -0.3);
const parSand = new THREE.Group(); parSand.position.set(1.75, 0.74, 0.2); cena.add(parSand);
for (const [dx, g] of [[-0.17, 0.25], [0.19, -0.15]]) {
  const s = new THREE.Group(); s.position.set(dx, 0, 0); s.rotation.y = g; parSand.add(s);
  malha(caixa(0.22, 0.07, 0.4), mat(0x8a4b24), 0, 0, 0, s);
  malha(new THREE.TorusGeometry(0.1, 0.025, 6, 10, Math.PI), mat(0xd9482b), 0, 0.04, 0.03, s);
}
const fogueira = new THREE.Group(); fogueira.position.set(1.55, 0, 2.15); cena.add(fogueira);
for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; malha(new THREE.DodecahedronGeometry(0.11 + hash(i) * 0.04), mat(0x8d8a93), Math.cos(a) * 0.42, 0.07, Math.sin(a) * 0.42, fogueira); }
malha(cil(0.36, 0.38, 0.04, 16), mat(0x56514e), 0, 0.02, 0, fogueira);
for (const [g, z] of [[0.6, 0.06], [-0.7, -0.05], [1.9, 0]]) { const lg = malha(cil(0.055, 0.055, 0.52, 7), mat(0x3a2a20), 0, 0.1, z, fogueira); lg.rotation.set(Math.PI / 2, 0, g); }
const chama = new THREE.Group(); fogueira.add(chama); chama.visible = false;
for (const [r, h, c, dx, dz] of [[0.2, 0.78, 0xff7a1a, 0, 0], [0.15, 0.62, 0xffb62e, 0.1, 0.08], [0.12, 0.5, 0xff5a1a, -0.12, -0.06], [0.09, 0.36, 0xfff0a0, 0.02, 0.03]]) {
  const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7), liso(c)); m.position.set(dx, 0.16 + h / 2, dz); chama.add(m);
}
const panela = new THREE.Group(); panela.position.set(5.95, 0, -0.2); cena.add(panela);
for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; malha(new THREE.DodecahedronGeometry(0.12), mat(0x8d8a93), Math.cos(a) * 0.36, 0.08, Math.sin(a) * 0.36, panela); }
malha(cil(0.42, 0.3, 0.46, 14), mat(0x3d3a44), 0, 0.38, 0, panela); malha(new THREE.TorusGeometry(0.42, 0.04, 6, 18), mat(0x55515c), 0, 0.61, 0, panela).rotation.x = Math.PI / 2;
malha(cil(0.38, 0.38, 0.02, 16), mat(0xe0892e), 0, 0.6, 0, panela);
const colher = malha(cil(0.035, 0.035, 0.75, 6), mat(0x9a6a3a), 0, 0.85, 0, panela);
const vapor = Array.from({ length: 7 }, (_, i) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.11, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false })); panela.add(m); return m; });

function peixe() {
  const g = new THREE.Group();
  const corpo = malha(new THREE.IcosahedronGeometry(0.3, 1), mat(0x6fa9c9, { roughness: 0.45 }), 0, 0, 0, g); corpo.scale.set(1.25, 0.58, 0.4);
  const barriga = malha(new THREE.IcosahedronGeometry(0.27, 1), mat(0xd9ecef), 0.02, -0.045, 0, g); barriga.scale.set(1.18, 0.45, 0.43);
  const cauda = malha(new THREE.ConeGeometry(0.18, 0.26, 3), mat(0x4d86a8), -0.46, 0, 0, g); cauda.rotation.z = -Math.PI / 2; cauda.scale.z = 0.3;
  const barb = malha(new THREE.ConeGeometry(0.09, 0.14, 3), mat(0x4d86a8), -0.02, 0.2, 0, g); barb.scale.z = 0.25;
  for (const z of [-0.105, 0.105]) { malha(new THREE.SphereGeometry(0.045, 8, 6), liso(0xffffff), 0.22, 0.035, z, g); malha(new THREE.SphereGeometry(0.024, 8, 6), liso(0x1b1420), 0.232, 0.035, z * 1.3, g); }
  cena.add(g); return g;
}
const oPeixe = peixe();

// bonecos
function recolorir(raiz, deMin, deMax, para, satur = 1, luz = 1) {
  let base = null; raiz.traverse((o) => { if (o.isMesh && !base) base = o.material; });
  const img = base.map.image, c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
  const x = c.getContext("2d"); x.drawImage(img, 0, 0); const d = x.getImageData(0, 0, c.width, c.height), cor = new THREE.Color(), h = {};
  for (let i = 0; i < d.data.length; i += 4) {
    cor.setRGB(d.data[i] / 255, d.data[i + 1] / 255, d.data[i + 2] / 255); cor.getHSL(h, THREE.LinearSRGBColorSpace);
    if (h.s > 0.25 && h.h * 360 >= deMin && h.h * 360 <= deMax) { cor.setHSL(para / 360, lim(h.s * satur), lim(h.l * luz), THREE.LinearSRGBColorSpace); d.data[i] = cor.r * 255; d.data[i + 1] = cor.g * 255; d.data[i + 2] = cor.b * 255; }
  }
  x.putImageData(d, 0, 0);
  const tex = base.map.clone(); tex.source = new THREE.Source(c); tex.needsUpdate = true;
  const m = base.clone(); m.map = tex; m.roughness = 0.9;
  raiz.traverse((o) => { if (o.isMesh) o.material = m; });
}
function removerDecalques(cabeca, decide) {
  const geo = cabeca.geometry.clone(), p = geo.attributes.position, uv = geo.attributes.uv, idx = geo.index;
  const img = cabeca.material.map.image, c = document.createElement("canvas"); c.width = img.width; c.height = img.height; const x = c.getContext("2d"); x.drawImage(img, 0, 0);
  const novo = [];
  for (let t = 0; t < idx.count; t += 3) {
    const v = [idx.getX(t), idx.getX(t + 1), idx.getX(t + 2)];
    const m = V(0, 0, 0); for (const i of v) m.add(new THREE.Vector3().fromBufferAttribute(p, i)); m.divideScalar(3);
    const d = x.getImageData(Math.floor((((uv.getX(v[0]) % 1) + 1) % 1) * (img.width - 1)), Math.floor((((uv.getY(v[0]) % 1) + 1) % 1) * (img.height - 1)), 1, 1).data;
    if (!decide(m, d[0], d[1], d[2])) novo.push(...v);
  }
  geo.setIndex(novo); cabeca.geometry = geo;
}
function rosto(cabecaGrupo, tipo) {
  const escuro = liso(0x261d2b);
  const olhos = (tipo === "boca" ? [] : [-0.068, 0.068]).map((x) => {
    const g = new THREE.Group(); g.position.set(x, 0.474, 0.163); cabecaGrupo.add(g);
    const o = new THREE.Mesh(new THREE.CircleGeometry(0.0215, 12), escuro); o.scale.y = 1.18; g.add(o);
    const b = new THREE.Mesh(new THREE.CircleGeometry(0.0065, 8), liso(0xffffff)); b.position.set(0.007, 0.009, 0.001); g.add(b);
    return g;
  });
  const sobr = (tipo === "boca" ? [] : [-0.07, 0.07]).map((x) => { const m = new THREE.Mesh(caixa(0.058, 0.0125, 0.004), escuro); m.position.set(x, 0.517, 0.172); cabecaGrupo.add(m); return m; });
  let boca = null, arco = null, lingua = null;
  if (tipo !== "barba") {
    boca = new THREE.Group(); boca.position.set(0, 0.413, 0.162); cabecaGrupo.add(boca);
    boca.add(new THREE.Mesh(new THREE.CircleGeometry(0.03, 18), liso(0x3a1620)));
    lingua = new THREE.Mesh(new THREE.CircleGeometry(0.017, 12), liso(0xd9606a)); lingua.position.set(0, -0.013, 0.001); lingua.scale.y = 0.55; boca.add(lingua);
    arco = new THREE.Mesh(new THREE.TorusGeometry(0.028, 0.0055, 6, 14, Math.PI * 0.72), escuro); cabecaGrupo.add(arco);
  }
  return (e) => { // e: {abre, triste, bravo, surpreso, fecha}
    olhos.forEach((o) => o.scale.set(1 + 0.12 * (e.surpreso ?? 0), Math.max(0.1, (1 - (e.fecha ?? 0)) * (1 + 0.18 * (e.surpreso ?? 0))), 1));
    sobr.forEach((s, i) => { const lado = i ? 1 : -1; s.rotation.z = lado * ((e.bravo ?? 0) * 0.42 - (e.triste ?? 0) * 0.4); s.position.y = 0.517 + 0.018 * (e.surpreso ?? 0) + (i ? 0.012 * (e.duvida ?? 0) : -0.006 * (e.duvida ?? 0)) - 0.006 * (e.bravo ?? 0); });
    if (!boca) return;
    const abre = e.abre ?? 0, aberta = abre > 0.07;
    boca.visible = aberta; arco.visible = !aberta;
    boca.scale.set(1 - 0.22 * abre, 0.22 + 0.82 * abre, 1);
    const baixo = (e.triste ?? 0) > 0.4 || (e.bravo ?? 0) > 0.4;
    arco.rotation.z = baixo ? Math.PI * 0.14 : Math.PI * 1.14; arco.position.set(0, baixo ? 0.395 : 0.435, 0.162);
  };
}
async function boneco(nome, alt, op = {}) {
  const r = await gltf.loadAsync(MC + "character-" + nome + ".glb");
  const raiz = r.scene; raiz.updateMatrixWorld(true);
  const osso = {}; let cabecaMalha = null, corpoMalha = null;
  raiz.traverse((o) => { if (o.isBone) osso[o.name] = o; if (o.isMesh) { o.material.roughness = 0.9; o.castShadow = true; o.frustumCulled = false; if (/head/i.test(o.name)) cabecaMalha = o; else corpoMalha = o; } });
  if (op.cor) recolorir(raiz, ...op.cor);
  // grupo preso a um osso, em coordenadas do modelo (pose de repouso)
  const preso = (nomeOsso) => { const g = new THREE.Group(); g.applyMatrix4(osso[nomeOsso].matrixWorld.clone().invert()); osso[nomeOsso].add(g); return g; };
  const maos = {};
  for (const lado of ["arm-left", "arm-right"]) {
    const sinal = lado.endsWith("left") ? 1 : -1, p = corpoMalha.geometry.attributes.position, pts = [];
    let max = 0; for (let i = 0; i < p.count; i++) { const x = p.getX(i) * sinal; if (x > max) max = x; }
    for (let i = 0; i < p.count; i++) if (p.getX(i) * sinal > max - 0.05) pts.push(new THREE.Vector3().fromBufferAttribute(p, i));
    const m = pts.reduce((a, b) => a.add(b), V(0, 0, 0)).divideScalar(pts.length);
    const ancora = new THREE.Object3D(); ancora.position.copy(m); preso(lado).add(ancora); maos[lado] = ancora;
  }
  const cabeca = preso("head"), tronco = preso("torso");
  if (op.limpar === "boca") removerDecalques(cabecaMalha, (m, R, G, B) => m.z > 0.15 && Math.abs(m.x) < 0.075 && m.y > 0.37 && m.y < 0.442 && G < 130);
  else if (op.limpar) removerDecalques(cabecaMalha, (m, R, G, B) => (m.z > 0.152 && Math.abs(m.x) < 0.13 && m.y > 0.385 && m.y < 0.5 && R < 100 && G < 100) || (op.limpar === "oculos" && m.z > 0.15 && m.y > 0.42 && m.y < 0.53 && B > 150 && R > 120 && B >= R));
  const face = op.rosto ? rosto(cabeca, op.rosto) : () => {};
  const mixer = new THREE.AnimationMixer(raiz);
  const acao = {}; for (const c of r.animations) acao[c.name] = mixer.clipAction(c);
  const k = alt / 0.671; raiz.scale.setScalar(k);
  const g = new THREE.Group(); g.add(raiz); cena.add(g);
  return { g, mixer, acao, osso, cabeca, tronco, maos, face, alt };
}
function chapeu(a) {
  const palha = mat(0xe8c25c), c = a.cabeca;
  malha(cil(0.31, 0.325, 0.018, 18), palha, 0, 0.628, -0.005, c);
  malha(cil(0.185, 0.222, 0.115, 16), palha, 0, 0.69, -0.005, c);
  malha(cil(0.215, 0.226, 0.032, 16), mat(0xc2452d), 0, 0.652, -0.005, c);
}
const pescador = await boneco("male-f", 2.0, { rosto: "normal", limpar: "olhos", cor: [95, 190, 205, 0.9, 1.0] });
chapeu(pescador);
const sapateiro = await boneco("male-b", 2.1, {});
malha(caixa(0.2, 0.2, 0.02), mat(0x6b3d22), 0, 0.19, 0.128, sapateiro.tronco);
malha(caixa(0.09, 0.075, 0.015), mat(0x8a5330), 0, 0.18, 0.143, sapateiro.tronco);
const sobrSap = [-0.06, 0.06].map((x) => malha(caixa(0.07, 0.016, 0.006), mat(0x9a4a26), x, 0.545, 0.17, sapateiro.cabeca));
const lenhador = await boneco("male-a", 2.2, { rosto: "normal", limpar: "oculos", cor: [95, 190, 4, 1.1, 0.95] });
malha(caixa(0.405, 0.045, 0.36), mat(0xd23c2a), 0, 0.577, -0.003, lenhador.cabeca);
const feixe = new THREE.Group(); lenhador.tronco.add(feixe); feixe.position.set(0.02, 0.27, -0.2); feixe.rotation.z = 0.5;
for (const [y, z] of [[0, 0], [0.075, -0.005], [-0.07, 0.01], [0.035, -0.07], [-0.04, -0.068]]) { const t = malha(cil(0.038, 0.038, 0.46, 7), mat(0x8a5a31), 0, y, z, feixe); t.rotation.z = Math.PI / 2; for (const s of [-0.232, 0.232]) { const p = malha(new THREE.CircleGeometry(0.036, 7), liso(0xe2b074), s, y, z, feixe); p.rotation.y = s > 0 ? Math.PI / 2 : -Math.PI / 2; } }
const cozinheira = await boneco("female-b", 1.95, { rosto: "boca", limpar: "boca" });
malha(caixa(0.19, 0.17, 0.018), mat(0xf6f1e6), 0, 0.17, 0.128, cozinheira.tronco);
// calçado rasgado: sola descolada no pé esquerdo do Pescador, com os dedos de fora
pescador.g.updateMatrixWorld(true);
const peE = new THREE.Group(); peE.applyMatrix4(new THREE.Matrix4().makeTranslation(-0.084, -0.176, 0.029)); pescador.osso["leg-left"].add(peE);
for (const x of [0.05, 0.088, 0.126]) malha(new THREE.SphereGeometry(0.022, 8, 6), mat(0xf0a878), x, 0.04, 0.122, peE);
const sola = new THREE.Group(); sola.position.set(0.088, 0.024, 0.0); peE.add(sola);
malha(caixa(0.15, 0.022, 0.185), mat(0x3b2a5c), 0, -0.006, 0.093, sola);
malha(caixa(0.13, 0.008, 0.165), mat(0xc98a52), 0, 0.009, 0.093, sola);
// plano de detalhe: o pé do Pescador em modelo próprio, maior, longe do elenco
const detalhe = new THREE.Group(); detalhe.position.set(-5.4, 0, 6.2); cena.add(detalhe);
const pernaD = new THREE.Group(); detalhe.add(pernaD);
const bloco = (w, h, d, r, cor, x, y, z, pai) => malha(new RoundedBoxGeometry(w, h, d, 3, r), mat(cor, { flatShading: false }), x, y, z, pai);
bloco(0.34, 0.95, 0.34, 0.1, 0xe8956a, -0.24, 0.98, 0, pernaD);
bloco(0.43, 0.42, 0.43, 0.08, 0x2f6f96, -0.24, 1.55, 0, pernaD);
bloco(0.8, 0.26, 0.42, 0.12, 0xe8956a, -0.02, 0.52, 0, pernaD);
[-0.15, -0.05, 0.05, 0.15].forEach((z, i) => bloco(0.17, 0.13 + (i === 3 ? 0.03 : 0), 0.095, 0.045, 0xf0a37a, 0.42, 0.49, z, pernaD));
bloco(0.5, 0.11, 0.48, 0.045, 0x8a4b24, -0.23, 0.34, 0, pernaD);
const abaD = new THREE.Group(); abaD.position.set(0.0, 0.34, 0); pernaD.add(abaD);
bloco(0.56, 0.1, 0.48, 0.045, 0x8a4b24, 0.27, 0, 0, abaD); bloco(0.5, 0.022, 0.42, 0.01, 0xd9a066, 0.27, 0.058, 0, abaD);
bloco(0.09, 0.06, 0.46, 0.025, 0xc2452d, -0.12, 0.665, 0, pernaD);
const pontaD = new THREE.Group(); pontaD.position.set(-0.12, 0.66, 0.23); pernaD.add(pontaD);
bloco(0.085, 0.32, 0.05, 0.022, 0xc2452d, 0, -0.14, 0.015, pontaD);
// Construtor: aparece na repartição das conchas, de capacete amarelo
const construtor = await boneco("male-d", 2.05, { rosto: "boca", limpar: "boca" });
{ const ouro = mat(0xf2b705), c = construtor.cabeca;
  malha(new THREE.SphereGeometry(0.235, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), ouro, 0, 0.55, -0.004, c);
  malha(cil(0.28, 0.28, 0.022, 16), ouro, 0, 0.553, 0.015, c);
  malha(caixa(0.06, 0.05, 0.3), mat(0xd99a00), 0, 0.78, -0.004, c); }
// mesa da repartição
const mesa = new THREE.Group(); cena.add(mesa); mesa.visible = false;
malha(new RoundedBoxGeometry(3.0, 0.14, 1.3, 3, 0.05), mat(0x9a6a3a, { flatShading: false }), 0, 0.85, 0, mesa);
for (const [x, z] of [[-1.35, -0.5], [1.35, -0.5], [-1.35, 0.5], [1.35, 0.5]]) malha(caixa(0.14, 0.82, 0.14), mat(0x6b4426), x, 0.41, z, mesa);
// conchas: uma forma de leque, 100 na pilha da mesa e 40 para as trocas
const geoConcha = (() => {
  const R = 0.11, s = new THREE.Shape(); s.moveTo(0, -R * 0.6);
  for (let i = 0; i <= 40; i++) { const th = Math.PI * (0.14 + 0.72 * i / 40), r = R * 1.5 * (1 + 0.07 * Math.cos(i * Math.PI / 4)); s.lineTo(Math.cos(th) * r, -R * 0.6 + Math.sin(th) * r); }
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.05, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 1 });
  g.rotateX(-Math.PI / 2); g.center(); return g;
})();
const NP = 100, NM = 40;
const matConcha = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, flatShading: true });
const pilha = new THREE.InstancedMesh(geoConcha, matConcha, NP), moedas = new THREE.InstancedMesh(geoConcha, matConcha, NM);
for (const im of [pilha, moedas]) { im.castShadow = true; im.frustumCulled = false; cena.add(im); for (let i = 0; i < im.count; i++) im.setColorAt(i, new THREE.Color([0xf8c9b4, 0xfbe0c8, 0xf3a98e, 0xfdd7a0][i % 4])); }
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _s = new THREE.Vector3();
function colocar(im, i, p, rx = 0, ry = 0, rz = 0, s = 1) { _e.set(rx, ry, rz); _q.setFromEuler(_e); _s.setScalar(Math.max(s, 1e-4)); _m.compose(p, _q, _s); im.setMatrixAt(i, _m); }
const sumir = (im, i) => colocar(im, i, V(0, -50, 0), 0, 0, 0, 1e-4);
const alvoPilha = Array.from({ length: NP }, (_, i) => { const r = 0.088 * Math.sqrt(i + 1), a = i * 2.39996; return { p: V(Math.cos(a) * r * 1.25, 0.93 + 0.34 * Math.max(0, 1 - (r / 0.9) ** 2) + hash(i) * 0.04, Math.sin(a) * r * 0.75), ry: hash(i + 9) * 6.28, rx: (hash(i + 19) - 0.5) * 0.7, rz: (hash(i + 29) - 0.5) * 0.7 }; });
// toras da compra de lenha
const toras = [0, 1, 2].map(() => { const o = malha(cil(0.045, 0.045, 0.5, 7), mat(0x8a5a31), 0, 0, 0, cena); o.visible = false; return o; });
// sandálias novas nos dois pés do Pescador (depois da compra)
function calcadoNovo(osso, lado) {
  const g = new THREE.Group(); g.applyMatrix4(new THREE.Matrix4().makeTranslation(-0.084 * lado, -0.176, 0.029)); osso.add(g);
  malha(caixa(0.15, 0.024, 0.2), mat(0x8a4b24), 0.088 * lado, 0.006, 0.093, g);
  malha(caixa(0.13, 0.008, 0.18), mat(0xd9a066), 0.088 * lado, 0.022, 0.093, g);
  malha(caixa(0.155, 0.03, 0.045), mat(0xd9482b), 0.088 * lado, 0.085, 0.11, g);
  g.visible = false; return g;
}
const novoE = calcadoNovo(pescador.osso["leg-left"], 1), novoD = calcadoNovo(pescador.osso["leg-right"], -1);
const ATORES = [pescador, sapateiro, lenhador, cozinheira, construtor];
const ORDEM = ["P", "S", "L", "C", "K"], ELENCO = { P: pescador, S: sapateiro, L: lenhador, C: cozinheira, K: construtor };
function animar(a, faixas, t, fase = 0) {
  for (const x of Object.values(a.acao)) x.stop();
  let i = 0; while (i < faixas.length - 1 && t >= faixas[i + 1][0]) i++;
  const k = i === 0 ? 1 : suave((t - faixas[i][0]) / 0.25);
  const por = (j, peso) => { const x = a.acao[faixas[j][1]], d = x.getClip().duration; x.reset(); x.play(); x.setEffectiveWeight(peso); const u = Math.max(0, t - faixas[j][0]) + (faixas[j][1] === "idle" ? fase : 0); x.time = d > 0 ? (faixas[j][1] === "pick-up" ? Math.min(u, d - 0.001) : u % d) : 0; };
  if (k < 1 && faixas[i - 1][1] !== faixas[i][1]) { por(i - 1, 1 - k); por(i, k); } else por(i, 1);
  a.mixer.update(0); a.g.updateMatrixWorld(true);
}
/** Aponta o braço para um ponto do mundo, com peso w. */
function apontar(a, lado, alvo, w) {
  if (w <= 0) return;
  const osso = a.osso[lado]; a.g.updateMatrixWorld(true);
  const ombro = osso.getWorldPosition(V(0, 0, 0)), mao = a.maos[lado].getWorldPosition(V(0, 0, 0));
  const q = new THREE.Quaternion().setFromUnitVectors(mao.sub(ombro).normalize(), alvo.clone().sub(ombro).normalize());
  const pai = osso.parent.getWorldQuaternion(new THREE.Quaternion()), mundo = osso.getWorldQuaternion(new THREE.Quaternion());
  const local = pai.invert().multiply(q.multiply(mundo));
  osso.quaternion.slerp(local, w); a.g.updateMatrixWorld(true);
}
const frente = (a, x, y, z) => a.g.localToWorld(V(x, y, z));
const olhar = (de, para) => Math.atan2(para[0] - de[0], para[1] - de[1]);
const janela = (t, a, b, r = 0.25) => suave((t - a) / r) * (1 - suave((t - b) / r));
const piscar = (t, fase) => { const u = (t + fase) % 3.3; return u < 0.14 ? Math.sin(u / 0.14 * Math.PI) : 0; };

const camera = (p, a, fov = 30) => { cam.fov = fov; cam.updateProjectionMatrix(); cam.position.set(...p); cam.lookAt(...a); };
const mist = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
// desenho por cima
function tela(v) { const p = v.clone().project(cam); return [(p.x + 1) / 2 * L, (1 - p.y) / 2 * A]; }
const acima = (a, dy) => tela(V(a.g.position.x, a.alt + dy, a.g.position.z));
function icone(nome, s) {
  ctx.lineJoin = "round"; ctx.lineCap = "round";
  const f = (cor) => { ctx.fillStyle = cor; ctx.fill(); ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3.5; ctx.stroke(); };
  if (nome === "sandalia") {
    ctx.beginPath(); ctx.ellipse(0, 8 * s, 46 * s, 17 * s, -0.12, 0, 7); f("#9a5a2c");
    ctx.beginPath(); ctx.moveTo(-2 * s, 4 * s); ctx.quadraticCurveTo(10 * s, -38 * s, 30 * s, -4 * s); ctx.strokeStyle = "#d9482b"; ctx.lineWidth = 11 * s; ctx.stroke();
  } else if (nome === "lenha") {
    for (const [x, y] of [[-6, 17], [8, -3], [-12, -21]]) { ctx.beginPath(); ctx.roundRect((x - 34) * s, (y - 10) * s, 66 * s, 19 * s, 9 * s); f("#8a5a31"); ctx.beginPath(); ctx.ellipse((x + 28) * s, (y - 0.5) * s, 6 * s, 8.5 * s, 0, 0, 7); f("#e2b074"); }
  } else if (nome === "sopa") {
    ctx.beginPath(); ctx.moveTo(-42 * s, -2 * s); ctx.quadraticCurveTo(-34 * s, 38 * s, 0, 38 * s); ctx.quadraticCurveTo(34 * s, 38 * s, 42 * s, -2 * s); ctx.closePath(); f("#d6603a");
    ctx.beginPath(); ctx.ellipse(0, -2 * s, 42 * s, 10 * s, 0, 0, 7); f("#f0a33a");
    ctx.strokeStyle = "#8a8f9c"; ctx.lineWidth = 5 * s; for (const x of [-16, 4, 22]) { ctx.beginPath(); ctx.moveTo(x * s, -16 * s); ctx.bezierCurveTo((x - 10) * s, -26 * s, (x + 10) * s, -30 * s, x * s, -42 * s); ctx.stroke(); }
  } else if (nome === "concha") { iconeConcha(s);
  } else {
    ctx.beginPath(); ctx.ellipse(8 * s, 0, 34 * s, 19 * s, 0, 0, 7); f("#6fa9c9");
    ctx.beginPath(); ctx.moveTo(-22 * s, 0); ctx.lineTo(-46 * s, -20 * s); ctx.lineTo(-46 * s, 20 * s); ctx.closePath(); f("#4d86a8");
    ctx.beginPath(); ctx.arc(26 * s, -5 * s, 4.5 * s, 0, 7); ctx.fillStyle = "#1b1420"; ctx.fill();
  }
}
function balaoLargo([x, y], nome, k, r = 70, rotulo = "") {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, Math.max(r + 14, y - r)); const e = mola(k); ctx.scale(e, e);
  ctx.shadowColor = "rgba(0,0,0,0.28)"; ctx.shadowBlur = 14; ctx.shadowOffsetY = 6;
  ctx.fillStyle = "#fffdf6"; ctx.beginPath(); ctx.ellipse(0, 0, r * 1.12, r * 0.88, 0, 0, 7); ctx.fill(); ctx.shadowColor = "transparent";
  for (const [dx, dy, rr] of [[-r * 0.28, r * 1.0, r * 0.14], [-r * 0.42, r * 1.24, r * 0.08]]) { ctx.beginPath(); ctx.arc(dx, dy, rr, 0, 7); ctx.fill(); }
  ctx.save(); ctx.translate(0, rotulo ? -8 : 0); icone(nome, r / 66); ctx.restore();
  if (rotulo) { ctx.fillStyle = "#2b1c12"; ctx.font = `bold ${r * 0.24}px sans-serif`; ctx.textAlign = "center"; ctx.fillText(rotulo, 0, r * 0.66); }
  ctx.restore();
}
function xis([x, y], k, r = 40) {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, y); const e = mola(k); ctx.scale(e, e); ctx.lineCap = "round";
  for (const [cor, w] of [["#fff", 24], ["#d9261c", 14]]) { ctx.strokeStyle = cor; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(-r, -r); ctx.lineTo(r, r); ctx.moveTo(r, -r); ctx.lineTo(-r, r); ctx.stroke(); }
  ctx.restore();
}
function seta([x1, y1], [x2, y2], k) {
  if (k <= 0) return;
  const fx = lerp(x1, x2, suave(k)), fy = lerp(y1, y2, suave(k)), a = Math.atan2(y2 - y1, x2 - x1);
  ctx.save(); ctx.lineCap = "round";
  for (const [cor, w] of [["#2b1c12", 13], ["#ffd23f", 7]]) { ctx.strokeStyle = cor; ctx.lineWidth = w; ctx.setLineDash([14, 14]); ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(fx, fy); ctx.stroke(); ctx.setLineDash([]); ctx.beginPath(); ctx.moveTo(fx - 22 * Math.cos(a - 0.55), fy - 22 * Math.sin(a - 0.55)); ctx.lineTo(fx, fy); ctx.lineTo(fx - 22 * Math.cos(a + 0.55), fy - 22 * Math.sin(a + 0.55)); ctx.stroke(); }
  ctx.restore();
}
const k1 = (t, a, d = 0.32) => lim((t - a) / d);
// ---------- legenda: palavras com o tempo medido no áudio ----------
const BLOCOS = Object.entries(F).map(([id, f]) => ({ id, ...f })).sort((a, b) => a.ini - b.ini);
function legendaLarga(t) {
  const i = BLOCOS.findIndex((b, n) => t >= b.ini - 0.08 && t < (BLOCOS[n + 1] ? Math.min(BLOCOS[n + 1].ini - 0.08, b.fim + 0.5) : b.fim + 0.5));
  if (i < 0) return;
  const f = BLOCOS[i]; if (f.id === "n6") return;
  ctx.font = "bold 36px sans-serif"; ctx.textAlign = "left";
  const linhas = [[]]; let larg = 0;
  for (const p of f.palavras) { const w = ctx.measureText(p.p + " ").width; if (larg + w > 940 && linhas.at(-1).length) { linhas.push([]); larg = 0; } linhas.at(-1).push({ ...p, w }); larg += w; }
  const base = 676 - (linhas.length - 1) * 46;
  const todas = linhas.flat(); let atual = -1; todas.forEach((x, n) => { if (t >= x.ini) atual = n; });
  let n = 0;
  linhas.forEach((ln, li) => {
    const w = ln.reduce((s, x) => s + x.w, 0); let x = (L - w) / 2; const y = base + li * 46;
    for (const it of ln) { ctx.lineWidth = 8; ctx.lineJoin = "round"; ctx.strokeStyle = "rgba(20,12,6,0.92)"; ctx.strokeText(it.p, x, y); ctx.fillStyle = n === atual ? "#ffd23f" : "#fff"; ctx.fillText(it.p, x, y); x += it.w; n++; }
  });
  if (f.quem) { ctx.font = "bold 20px sans-serif"; const w = ctx.measureText(f.quem).width + 28; ctx.fillStyle = "#c2452d"; ctx.beginPath(); ctx.roundRect((L - w) / 2, base - 72, w, 30, 8); ctx.fill(); ctx.fillStyle = "#fff"; ctx.textAlign = "center"; ctx.fillText(f.quem, L / 2, base - 50); ctx.textAlign = "left"; }
}

// ---------- peças de desenho das conchas ----------
function iconeConcha(s) {
  ctx.lineJoin = "round"; ctx.lineCap = "round";
  ctx.beginPath(); ctx.moveTo(0, 26 * s);
  for (let i = 0; i <= 30; i++) { const th = Math.PI * (1.12 + 0.76 * i / 30), r = 46 * s * (1 + 0.07 * Math.cos(i * Math.PI / 3)); ctx.lineTo(Math.cos(th) * r, 26 * s + Math.sin(th) * r); }
  ctx.closePath(); ctx.fillStyle = "#f6c6b4"; ctx.fill(); ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = Math.max(2, 3.5 * s); ctx.stroke();
  ctx.strokeStyle = "#c98a73"; ctx.lineWidth = Math.max(1.5, 2.5 * s);
  for (let i = 1; i < 6; i++) { const th = Math.PI * (1.12 + 0.76 * i / 6); ctx.beginPath(); ctx.moveTo(0, 26 * s); ctx.lineTo(Math.cos(th) * 40 * s, 26 * s + Math.sin(th) * 40 * s); ctx.stroke(); }
}
function badgeLargo([x, y], n, k = 1) {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, y); const e = mola(k); ctx.scale(e, e);
  ctx.shadowColor = "rgba(0,0,0,0.3)"; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
  ctx.fillStyle = "#fffdf6"; ctx.beginPath(); ctx.roundRect(-48, -24, 96, 48, 24); ctx.fill(); ctx.shadowColor = "transparent";
  ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke();
  ctx.save(); ctx.translate(-24, -5); iconeConcha(0.34); ctx.restore();
  ctx.fillStyle = "#2b1c12"; ctx.font = "900 30px sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(String(n), 20, 2);
  ctx.restore();
}
function textoGrandeLargo(txt, x, y, px, rot, k) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); const e = mola(k); ctx.scale(e, e);
  ctx.font = `900 ${px}px sans-serif`; ctx.textAlign = "center"; ctx.lineJoin = "round"; ctx.lineWidth = px * 0.2; ctx.strokeStyle = "#2b1c12"; ctx.strokeText(txt, 0, 0); ctx.fillStyle = "#ffd23f"; ctx.fillText(txt, 0, 0);
  ctx.restore();
}

// ---------- peças comuns aos capítulos 3 a 6, abertura e fecho ----------
const I = T.ini, SF = T.durLongo;
const donoCofre = await boneco("male-e", 2.1, { rosto: "boca", limpar: "boca" });
const guardiao = await boneco("male-c", 2.15, {});
ATORES.push(donoCofre, guardiao); Object.assign(ELENCO, { D: donoCofre, G: guardiao });
const mao = (a, lado = "arm-right") => a.maos[lado].getWorldPosition(V(0, 0, 0));
const voo = (a, b, k, h) => a.clone().lerp(b, k).add(V(0, h * Math.sin(Math.PI * lim(k)), 0));
const FASE = { P: 0, S: 1.1, L: 2.0, C: 0.6, K: 1.7, D: 0.9, G: 2.4 };
const bocaEm = (t) => T.boca[Math.min(T.boca.length - 1, Math.round(t * FPS))] ?? 0;
const lugar = (q, x, z, r, y = 0) => { const a = ELENCO[q]; a.g.visible = true; a.g.position.set(x, y, z); a.g.rotation.set(0, r, 0); return a; };
const anima = (q, faixas, t) => { animar(ELENCO[q], faixas, t, FASE[q]); };
const parado = (q, x, z, r, t, y = 0) => { const a = lugar(q, x, z, r, y); anima(q, [[0, "idle"]], t); a.face({ fecha: piscar(t, FASE[q]) }); return a; };
function segurar(a, lado, inicio, n, s = 1) { const m = mao(a, lado); for (let j = 0; j < n; j++) colocar(moedas, inicio + j, m.clone().add(V((hash(inicio + j) - 0.5) * 0.22, 0.08 + (j % 4) * 0.045, (hash(inicio + j + 7) - 0.5) * 0.18)), (hash(j) - 0.5) * 0.9, j * 1.7, (hash(j + 3) - 0.5) * 0.9, s); }
function bracos(a, x, y, z, w = 0.95) { apontar(a, "arm-right", frente(a, -x, y, z), w); apontar(a, "arm-left", frente(a, x, y, z), w); }
const meio = (a) => mao(a, "arm-right").add(mao(a, "arm-left")).multiplyScalar(0.5);
// o Sapateiro tem barba: a boca é desenhada na frente dela
const bocaSap = new THREE.Group(); bocaSap.position.set(0, 0.4, 0.205); sapateiro.cabeca.add(bocaSap);
bocaSap.add(new THREE.Mesh(new THREE.CircleGeometry(0.03, 16), liso(0x2a0f14)));
const falaSap = (b) => { bocaSap.visible = b > 0.07; bocaSap.scale.set(1.15 - 0.3 * b, 0.25 + 0.75 * b, 1); };
const cesto = new THREE.Group(); cena.add(cesto);
malha(new THREE.CylinderGeometry(0.56, 0.42, 0.44, 16, 1, true), mat(0xc08a4a, { side: THREE.DoubleSide }), 0, 0.22, 0, cesto);
malha(cil(0.42, 0.42, 0.05, 16), mat(0x8a5f30), 0, 0.03, 0, cesto);
for (const [r, y] of [[0.565, 0.44], [0.5, 0.24]]) malha(new THREE.TorusGeometry(r, 0.04, 6, 22), mat(0x8a5f30), 0, y, 0, cesto).rotation.x = Math.PI / 2;
const dezPeixes = Array.from({ length: 10 }, () => peixe());
const vaga = (i) => { const j = i % 5, tras = i < 5; return { p: V((j - 2) * 0.19 + (tras ? 0.05 : -0.05), tras ? 0.66 : 0.52, tras ? -0.17 : 0.16), rz: Math.PI / 2 + (j - 2) * -0.13, ry: (j - 2) * 0.12 }; };
function encherCesto(quando, t, origem) { // peixes entram um a um; quando(i) é o instante em que o peixe i parte
  const k = cesto.scale.x; let n = 0;
  dezPeixes.forEach((g, i) => {
    const v = vaga(i), alvo = v.p.clone().multiplyScalar(k).add(cesto.position), u = (t - quando(i)) / 0.3;
    g.visible = u > 0; if (!g.visible) return; if (u >= 1) n++;
    g.position.copy(u < 1 && origem ? voo(origem, alvo, suave(u), 0.5) : alvo); g.rotation.set(0, v.ry, v.rz); g.scale.setScalar(0.62 * k);
  });
  return n;
}
// vara de pesca
const vara = new THREE.Group(); cena.add(vara);
const cabo = malha(cil(0.022, 0.035, 1, 7), mat(0x6b4426), 0, 0, 0, vara), linha = malha(cil(0.006, 0.006, 1, 4), liso(0xf4f4f4), 0, 0, 0, vara);
function esticarEntre(o, a, b) { const d = b.clone().sub(a); o.position.copy(a).addScaledVector(d, 0.5); o.scale.set(1, d.length(), 1); o.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); }
// placa do preço
const placaCv = document.createElement("canvas"); placaCv.width = 512; placaCv.height = 320;
const placaTx = new THREE.CanvasTexture(placaCv); placaTx.colorSpace = THREE.SRGBColorSpace;
const placa = new THREE.Group(); cena.add(placa);
malha(cil(0.07, 0.085, 2.7, 8), mat(0x6b4426), 0, 1.35, -0.09, placa);
const tabua = new THREE.Group(); tabua.position.y = 3.15; placa.add(tabua);
malha(caixa(1.75, 1.14, 0.1), mat(0x8a5a31), 0, 0, 0, tabua);
const frentePlaca = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.0), new THREE.MeshBasicMaterial({ map: placaTx, toneMapped: false })); frentePlaca.position.z = 0.056; tabua.add(frentePlaca);
let valorNaPlaca = null;
function desenharPlaca(v) {
  if (v === valorNaPlaca) return; valorNaPlaca = v;
  const c = placaCv.getContext("2d"); c.fillStyle = "#fff3da"; c.fillRect(0, 0, 512, 320); c.textAlign = "center"; c.fillStyle = "#2b1c12";
  c.font = "900 62px sans-serif"; c.fillText("PEIXE", 256, 72); c.fillStyle = v >= 20 ? "#c2301f" : "#2b1c12"; c.font = "900 170px sans-serif"; c.fillText(String(v), 256, 232);
  c.fillStyle = "#2b1c12"; c.font = "bold 44px sans-serif"; c.fillText("conchas", 256, 292); placaTx.needsUpdate = true;
}
function pilulasLargas(lista) { // contadores do topo: [rótulo, valor, ícone, nota, destaque]
  const W = 300, vao = 22, total = lista.length * W + (lista.length - 1) * vao;
  lista.forEach(([nome, valor, figura, nota, brilho = 0], i) => {
    ctx.save(); ctx.translate((L - total) / 2 + i * (W + vao) + W / 2, 46); const e = 1 + 0.16 * brilho; ctx.scale(e, e);
    ctx.shadowColor = "rgba(0,0,0,0.3)"; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
    ctx.fillStyle = brilho > 0.05 ? "#ffe27a" : "#fffdf6"; ctx.beginPath(); ctx.roundRect(-W / 2, -26, W, 52, 26); ctx.fill(); ctx.shadowColor = "transparent"; ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke();
    ctx.save(); ctx.translate(-W / 2 + 36, figura === "concha" ? -6 : 0); iconePilula(figura); ctx.restore();
    ctx.fillStyle = "#2b1c12"; ctx.textBaseline = "middle"; ctx.textAlign = "left"; ctx.font = "800 22px sans-serif"; ctx.fillText(nome, -W / 2 + 70, 2);
    ctx.textAlign = "right"; ctx.font = "900 36px sans-serif"; ctx.fillText(String(valor), W / 2 - 22, 3);
    if (nota) { ctx.textAlign = "center"; ctx.font = "900 22px sans-serif"; ctx.lineWidth = 6; ctx.lineJoin = "round"; ctx.strokeStyle = "#2b1c12"; ctx.strokeText(nota, 0, 44); ctx.fillStyle = "#ffd23f"; ctx.fillText(nota, 0, 44); }
    ctx.restore();
  });
}
const pulso = (t, a) => (t < a ? 0 : Math.exp(-(t - a) * 4) * Math.min(1, (t - a) / 0.08));

function placaTexto(titulo, grande, pe, cor = "#2b1c12") {
  const chave = [titulo, grande, pe, cor].join("|"); if (chave === valorNaPlaca) return; valorNaPlaca = chave;
  const c = placaCv.getContext("2d"); c.fillStyle = "#fff3da"; c.fillRect(0, 0, 512, 320); c.textAlign = "center"; c.fillStyle = "#2b1c12";
  c.font = "900 62px sans-serif"; c.fillText(titulo, 256, 72); c.fillStyle = cor; c.font = "900 168px sans-serif"; c.fillText(grande, 256, 232);
  c.fillStyle = "#2b1c12"; c.font = "bold 40px sans-serif"; c.fillText(pe, 256, 292); placaTx.needsUpdate = true;
}
// cofre de madeira com porta; as 200 conchas ficam em cinco camadas dentro dele
const CW = 1.8, CH = 1.45, CD = 1.05;
const cofreG = new THREE.Group(); cena.add(cofreG);
const corpoCofre = new THREE.Group(); corpoCofre.position.y = 0.16 + CH / 2; cofreG.add(corpoCofre);
const madCofre = mat(0x9a6233), ferro = mat(0x5b5763, { roughness: 0.6 });
malha(caixa(CW, CH, 0.08), madCofre, 0, 0, -CD / 2, corpoCofre);
for (const x of [-CW / 2, CW / 2]) malha(caixa(0.1, CH, CD), madCofre, x, 0, 0, corpoCofre);
for (const y of [-CH / 2, CH / 2]) malha(caixa(CW + 0.14, 0.12, CD + 0.12), madCofre, 0, y, 0, corpoCofre);
for (const x of [-CW / 2 + 0.1, CW / 2 - 0.1]) for (const z of [-0.35, 0.35]) malha(caixa(0.2, 0.17, 0.2), ferro, x, -CH / 2 - 0.1, z, corpoCofre);
for (const x of [-CW / 2, CW / 2]) for (const y of [-CH / 2, CH / 2]) malha(caixa(0.2, 0.2, CD + 0.16), ferro, x, y, 0, corpoCofre);
const porta = new THREE.Group(); porta.position.set(-CW / 2, 0, CD / 2 + 0.05); corpoCofre.add(porta);
const madPorta = mat(0xb5773f);
malha(caixa(CW - 0.12, CH - 0.14, 0.09), madPorta, CW / 2, 0, 0, porta);
for (const y of [-0.42, 0.42]) malha(caixa(CW - 0.12, 0.11, 0.03), ferro, CW / 2, y, 0.06, porta);
malha(new THREE.CylinderGeometry(0.19, 0.19, 0.05, 20), mat(0xf2b705), CW * 0.72, 0, 0.07, porta).rotation.x = Math.PI / 2;
malha(new THREE.CircleGeometry(0.045, 12), liso(0x2b1c12), CW * 0.72, 0.025, 0.101, porta); malha(caixa(0.035, 0.09, 0.005), liso(0x2b1c12), CW * 0.72, -0.045, 0.1, porta);
const cofreConchas = new THREE.InstancedMesh(geoConcha, matConcha, 200); cofreConchas.castShadow = true; cofreConchas.frustumCulled = false; corpoCofre.add(cofreConchas);
for (let i = 0; i < 200; i++) cofreConchas.setColorAt(i, new THREE.Color([0xf8c9b4, 0xfbe0c8, 0xf3a98e, 0xfdd7a0][i % 4]));
function cofre(x, z, { aberta = 0, n = 200, vidro = 0, r = 0 } = {}) {
  cofreG.visible = true; cofreG.position.set(x, 0, z); cofreG.rotation.y = r; corpoCofre.rotation.set(0, 0, 0); corpoCofre.position.y = 0.16 + CH / 2;
  porta.rotation.y = -2.15 * aberta;
  for (const m of [madCofre, madPorta]) { const t = vidro > 0.01; if (m.transparent !== t) { m.transparent = t; m.needsUpdate = true; } m.opacity = 1 - 0.8 * vidro; m.depthWrite = !t; }
  for (let i = 0; i < 200; i++) {
    if (i >= n) { sumir(cofreConchas, i); continue; }
    const camada = Math.floor(i / 40), j = i % 40, col = j % 8, lin = Math.floor(j / 8);
    colocar(cofreConchas, i, V((col - 3.5) * 0.19 + (hash(i) - 0.5) * 0.05, -CH / 2 + 0.13 + camada * 0.14 + hash(i + 5) * 0.03, (lin - 2) * 0.17), (hash(i + 2) - 0.5) * 0.5, hash(i + 3) * 6.28, (hash(i + 4) - 0.5) * 0.5, 0.95);
  }
  cofreConchas.instanceMatrix.needsUpdate = true;
}
const bocaCofre = () => V(cofreG.position.x, 0.16 + CH * 0.55, cofreG.position.z + CD / 2 + 0.1);
// caderneta aberta, num púlpito ou na mão
const cadCv = document.createElement("canvas"); cadCv.width = 1024; cadCv.height = 680;
const cadTx = new THREE.CanvasTexture(cadCv); cadTx.colorSpace = THREE.SRGBColorSpace; cadTx.anisotropy = 8;
const caderneta = new THREE.Group(); cena.add(caderneta);
malha(caixa(1.74, 1.2, 0.07), mat(0x7a3b22), 0, 0, 0, caderneta);
const paginas = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 1.076), new THREE.MeshBasicMaterial({ map: cadTx, toneMapped: false })); paginas.position.z = 0.04; caderneta.add(paginas);
const pulpito = malha(cil(0.07, 0.11, 1, 8), mat(0x6b4426), 0, 0.5, 0, cena);
const NOMES = ["Pescador", "Sapateiro", "Lenhador", "Cozinheira", "Construtor"], SALDOS = [20, 40, 60, 40, 40];
let chaveCad = null;
/** linhas: quantas das cinco já estão escritas (fracionário revela a linha); extra: 0..1 do "+160"; total: número à direita. */
function desenharCad({ linhas = 5, extra = 0, total = 200, soTotal = false, rotulo = "ANOTADAS", cor = "#2b1c12" } = {}) {
  const chave = [linhas.toFixed(2), extra.toFixed(2), total, soTotal, rotulo, cor].join("|"); if (chave === chaveCad) return; chaveCad = chave;
  const c = cadCv.getContext("2d"); c.fillStyle = "#fff6e0"; c.fillRect(0, 0, 1024, 680);
  if (soTotal) {
    c.textAlign = "center"; c.fillStyle = "#2b1c12"; c.font = "900 84px sans-serif"; c.fillText("CADERNETA", 512, 130);
    c.fillStyle = cor; c.font = "900 340px sans-serif"; c.fillText(String(total), 512, 480);
    c.fillStyle = "#2b1c12"; c.font = "bold 76px sans-serif"; c.fillText(rotulo, 512, 610);
  } else {
    c.strokeStyle = "#c9b08a"; c.lineWidth = 6; c.beginPath(); c.moveTo(600, 30); c.lineTo(600, 650); c.stroke();
    c.textAlign = "left"; c.fillStyle = "#7a3b22"; c.font = "900 60px sans-serif"; c.fillText("CADERNETA", 44, 90);
    NOMES.forEach((nome, i) => {
      const k = lim(linhas - i); if (k <= 0) return; const y = 190 + i * 104;
      c.save(); c.beginPath(); c.rect(0, y - 70, 600 * k, 100); c.clip();
      c.textAlign = "left"; c.fillStyle = "#2b1c12"; c.font = "bold 52px sans-serif"; c.fillText(nome, 44, y);
      c.textAlign = "right"; c.font = "900 56px sans-serif"; c.fillText(String(SALDOS[i]), 440, y); c.restore();
      if (i === 4 && extra > 0) { c.save(); c.beginPath(); c.rect(448, y - 70, 152 * extra, 100); c.clip(); c.textAlign = "left"; c.fillStyle = "#c2301f"; c.font = "900 56px sans-serif"; c.fillText("+160", 452, y); c.restore(); }
    });
    c.textAlign = "center"; c.fillStyle = "#2b1c12"; c.font = "bold 46px sans-serif"; c.fillText("TOTAL", 812, 240);
    c.fillStyle = total > 200 ? "#c2301f" : "#2b1c12"; c.font = "900 170px sans-serif"; c.fillText(String(total), 812, 420);
    c.fillStyle = "#2b1c12"; c.font = "bold 40px sans-serif"; c.fillText(rotulo.toLowerCase(), 812, 500);
  }
  cadTx.needsUpdate = true;
}
function abrirCad(x, y, z, r = 0, s = 1, op = {}) {
  caderneta.visible = true; caderneta.position.set(x, y, z); caderneta.rotation.set(op.deitar ?? -0.18, r, 0, "YXZ"); caderneta.scale.setScalar(s);
  pulpito.visible = op.pe !== false; if (pulpito.visible) { const h = Math.max(0.05, y - 0.55 * s); pulpito.position.set(x, h / 2, z - 0.12); pulpito.scale.set(s, h, s); }
  desenharCad(op);
}
/** ponto do mundo para uma posição da página (u, v em pixels do desenho). */
const naPagina = (u, v) => { caderneta.updateMatrixWorld(true); return paginas.localToWorld(V((u / 1024 - 0.5) * 1.62, (0.5 - v / 680) * 1.076, 0.02)); };
const pena = new THREE.Group(); cena.add(pena);
malha(cil(0.012, 0.012, 0.62, 6), mat(0xf4efe2), 0, 0.31, 0, pena);
const pluma = malha(new THREE.ConeGeometry(0.085, 0.42, 8), mat(0xffffff), 0, 0.46, 0, pena); pluma.scale.z = 0.18;
malha(new THREE.ConeGeometry(0.016, 0.07, 6), liso(0x2b1c12), 0, -0.02, 0, pena).rotation.x = Math.PI;
function escrever(u, v, t) { pena.visible = true; pena.position.copy(naPagina(u, v)).add(V(Math.sin(t * 31) * 0.012, Math.cos(t * 23) * 0.012 + 0.03, 0.05)); pena.rotation.set(0.25, 0, -0.65 + Math.sin(t * 27) * 0.08); }
// a pedra roxa
const pedra = new THREE.Group(); cena.add(pedra);
const matPedra = new THREE.MeshStandardMaterial({ color: 0x9b4dff, emissive: 0x6a1fd0, emissiveIntensity: 0.6, roughness: 0.22, flatShading: true });
const gema = malha(new THREE.IcosahedronGeometry(0.25, 0), matPedra, 0, 0, 0, pedra); gema.scale.set(1, 1.18, 0.9);
const haloCv = document.createElement("canvas"); haloCv.width = haloCv.height = 128;
{ const c = haloCv.getContext("2d"), g = c.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, "rgba(235,200,255,0.95)"); g.addColorStop(0.35, "rgba(170,90,255,0.45)"); g.addColorStop(1, "rgba(140,60,255,0)"); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }
const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(haloCv), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); pedra.add(halo);
function porPedra(p, brilho = 1, t = 0, s = 1) {
  pedra.visible = true; pedra.position.copy(p); pedra.scale.setScalar(s); gema.rotation.set(0.25, t * 1.1, 0.2);
  matPedra.color.setHex(0x9b4dff).lerp(new THREE.Color(0x6d6878), 1 - lim(brilho)); matPedra.emissiveIntensity = 0.65 * brilho;
  halo.visible = brilho > 0.02; halo.scale.setScalar(1.35 * brilho * (1 + 0.12 * Math.sin(t * 5))); halo.material.opacity = lim(brilho);
}
const bolha = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), new THREE.MeshStandardMaterial({ color: 0xcfe9ff, transparent: true, opacity: 0.3, roughness: 0.05, metalness: 0.3, depthWrite: false, emissive: 0x7a5cc0, emissiveIntensity: 0.25 })); cena.add(bolha);
const sino = new THREE.Group(); cena.add(sino);
{ const ouro = mat(0xf2b705, { roughness: 0.35, metalness: 0.35 }); malha(cil(0.07, 0.17, 0.24, 16), ouro, 0, -0.12, 0, sino); malha(new THREE.TorusGeometry(0.05, 0.016, 6, 12), ouro, 0, 0.04, 0, sino); malha(new THREE.SphereGeometry(0.045, 8, 6), mat(0x6b4426), 0, -0.26, 0, sino); }
function porSino(a, balanco) { sino.visible = true; sino.position.copy(mao(a, "arm-right")).add(V(0, 0.12, 0.14)); sino.rotation.set(0, 0, balanco); sino.scale.setScalar(1.15); }
// anotação solta de 160 na mão do Construtor
const notaCv = document.createElement("canvas"); notaCv.width = 256; notaCv.height = 180;
{ const c = notaCv.getContext("2d"); c.fillStyle = "#fff6e0"; c.fillRect(0, 0, 256, 180); c.strokeStyle = "#7a3b22"; c.lineWidth = 10; c.strokeRect(5, 5, 246, 170); c.textAlign = "center"; c.fillStyle = "#c2301f"; c.font = "900 88px sans-serif"; c.fillText("160", 128, 112); c.fillStyle = "#2b1c12"; c.font = "bold 30px sans-serif"; c.fillText("a pagar", 128, 155); }
const nota = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.44), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(notaCv), side: THREE.DoubleSide, toneMapped: false })); nota.material.map.colorSpace = THREE.SRGBColorSpace; cena.add(nota);
const filaDaAbertura = (t, comPedra = true) => { // o cofre aberto e vazio, a fila e o Pescador por último
  cofre(-2.6, 0.2, { aberta: 1, n: 0, r: 0.42 });
  const D = parado("D", -0.65, -1.1, 0.25, t); D.face({ triste: 1, abre: 0, fecha: piscar(t, 1) });
  const S = parado("S", -0.75, 1.15, -1.05, t), L = parado("L", 0.7, 1.45, -1.12, t), C = parado("C", 2.1, 1.75, -1.15, t), P = parado("P", 3.55, 2.05, -0.72, t);
  [S, L, C].forEach((a, i) => { a.osso.head.rotation.y += Math.sin(t * 1.9 + i * 2.2) * 0.22; a.osso.torso.rotation.z += Math.sin(t * 3.1 + i) * 0.025; });
  L.face({ triste: 0.8, fecha: piscar(t, 2) }); P.face({ triste: 1, fecha: piscar(t, 1.4) });
  bracos(P, 0.34, 0.98, 0.78, 0.92);
  const m = meio(P).add(V(-0.1, 0.12, 0.3));
  abrirCad(m.x, m.y, m.z, -0.3, 0.62, { pe: false, soTotal: true, total: 360, rotulo: "anotadas", cor: "#c2301f", deitar: -0.1 });
  if (comPedra) { const K = lugar("K", -4.25, 3.05, 0.75); anima("K", [[0, "sit"]], t); K.g.updateMatrixWorld(true); K.face({ triste: 1, fecha: piscar(t, 0.5) }); K.osso.head.rotation.x += 0.08; porPedra(V(-3.25, 0.2, 3.5), 0.0, 0, 0.85); }
};
// ---------- estado limpo e fecho de cada quadro ----------
function limpar() {
  for (let i = 0; i < NP; i++) sumir(pilha, i);
  for (let i = 0; i < NM; i++) sumir(moedas, i);
  for (const a of ATORES) { a.g.visible = false; a.g.position.set(0, 0, 0); a.g.rotation.set(0, 0, 0); }
  for (const o of [mesa, chama, fogueira, crateSandalias, parSand, oPeixe, cesto, vara, placa, detalhe, cofreG, caderneta, pulpito, pena, pedra, bolha, sino, nota, ...dezPeixes, ...toras]) o.visible = false;
  peE.visible = false; novoE.visible = novoD.visible = true; oPeixe.scale.setScalar(1); tabua.scale.set(1, 1, 1); bocaSap.visible = false;
  panela.visible = true; panela.position.set(7.4, 0, -0.4);
}
function fechar(t) {
  vapor.forEach((m, i) => { const u = (t * 0.45 + i / vapor.length) % 1; m.position.set(Math.sin(u * 7 + i) * 0.14, 0.75 + u * 1.2, Math.cos(i * 3) * 0.14); m.scale.setScalar(0.5 + u * 1.3); m.material.opacity = 0.5 * (1 - u) * suave(u * 6); });
  pilha.instanceMatrix.needsUpdate = true; moedas.instanceMatrix.needsUpdate = true;
}
// ---------- desenho por cima ----------
function iconePilula(figura) {
  if (figura === "concha") return iconeConcha(0.42);
  if (figura === "caderneta") { ctx.fillStyle = "#7a3b22"; ctx.beginPath(); ctx.roundRect(-20, -15, 40, 30, 4); ctx.fill(); ctx.fillStyle = "#fff6e0"; ctx.fillRect(-16, -11, 15, 22); ctx.fillRect(1, -11, 15, 22); ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 2; ctx.beginPath(); for (const y of [-5, 0, 5]) { ctx.moveTo(-13, y); ctx.lineTo(-4, y); ctx.moveTo(4, y); ctx.lineTo(13, y); } ctx.stroke(); return; }
  if (figura === "pedra") { ctx.beginPath(); ctx.moveTo(0, -19); ctx.lineTo(17, -5); ctx.lineTo(10, 17); ctx.lineTo(-10, 17); ctx.lineTo(-17, -5); ctx.closePath(); ctx.fillStyle = "#9b4dff"; ctx.fill(); ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke(); return; }
  if (figura === "juros") { ctx.beginPath(); ctx.moveTo(0, -19); ctx.lineTo(17, 0); ctx.lineTo(7, 0); ctx.lineTo(7, 18); ctx.lineTo(-7, 18); ctx.lineTo(-7, 0); ctx.lineTo(-17, 0); ctx.closePath(); ctx.fillStyle = "#e0542f"; ctx.fill(); ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke(); return; }
  icone(figura, 0.42);
}
function etiquetaLarga([x, y], txt, k = 1, cor = "#fffdf6", letra = "#2b1c12", px = 28) {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, y); const e = mola(k); ctx.scale(e, e); ctx.font = `900 ${px}px sans-serif`;
  const w = ctx.measureText(txt).width + px * 1.3;
  ctx.shadowColor = "rgba(0,0,0,0.3)"; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4; ctx.fillStyle = cor; ctx.beginPath(); ctx.roundRect(-w / 2, -px * 0.85, w, px * 1.7, px * 0.85); ctx.fill(); ctx.shadowColor = "transparent";
  ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke(); ctx.fillStyle = letra; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(txt, 0, 2); ctx.restore();
}
function gota([x, y], t, k) { if (k <= 0) return; const u = (t * 1.3) % 1; ctx.save(); ctx.globalAlpha = k * (1 - u * u); ctx.translate(x, y + u * 46); ctx.beginPath(); ctx.moveTo(0, -17); ctx.quadraticCurveTo(13, 3, 0, 10); ctx.quadraticCurveTo(-13, 3, 0, -17); ctx.fillStyle = "#7fd4ff"; ctx.fill(); ctx.strokeStyle = "#1d5f87"; ctx.lineWidth = 2.5; ctx.stroke(); ctx.restore(); }
function bilhete([x, y], txt, k = 1, giro = 0) { if (k <= 0) return; ctx.save(); ctx.translate(x, y); ctx.rotate(giro); const e = mola(k); ctx.scale(e, e); ctx.shadowColor = "rgba(0,0,0,0.3)"; ctx.shadowBlur = 8; ctx.fillStyle = "#fff6e0"; ctx.fillRect(-38, -25, 76, 50); ctx.shadowColor = "transparent"; ctx.strokeStyle = "#7a3b22"; ctx.lineWidth = 3; ctx.strokeRect(-38, -25, 76, 50); ctx.fillStyle = "#c2301f"; ctx.font = "900 26px sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(txt, 0, 2); ctx.restore(); }
const corte = (t, a, b) => suave((t - a) / (b - a));
const varre = (t, a, k = 0.28) => { const u = 1 - Math.abs(t - a) / k; if (u <= 0) return; ctx.fillStyle = `rgba(255,248,225,${suave(u)})`; ctx.fillRect(0, 0, L, A); };

// ---------- Short "Choveram 10 mil conchas" (9:16) ----------
// Cena própria sobre a ilha da série (base.js + pecas.js). Toda ação presa a uma palavra de tempo.json (M, I).
const mi = (n) => n.toLocaleString("pt-BR");
const S2 = I.f2 - 0.12, S3 = I.f3 - 0.12, S4 = I.f4 - 0.12, S5 = I.f5 - 0.12, S6 = I.f6 - 0.12;
const C1 = M.ate - 0.1, C2 = M.correu - 0.3, C3 = M.jogadas - 0.15, C4b = M.aLenha - 0.1, C4c = M.peixe4 - 0.75, C5 = M.eOs - 0.1;
const CHEGA = M.sapato + 0.2;

// conchas da chuva: metade cai na praça, onde a história acontece
const NCH = 1400, CAI = 0.85;
const chuva = new THREE.InstancedMesh(geoConcha, matConcha, NCH); chuva.castShadow = true; chuva.frustumCulled = false; cena.add(chuva);
for (let i = 0; i < NCH; i++) chuva.setColorAt(i, new THREE.Color([0xf8c9b4, 0xfbe0c8, 0xf3a98e, 0xfdd7a0][i % 4]));
const POUSO = Array.from({ length: NCH }, (_, i) => {
  const praca = i % 2 === 0, r = 10.8 * Math.sqrt(hash(i + 1)), a = hash(i + 2) * 6.283;
  return { x: praca ? -6 + hash(i + 3) * 14 : Math.cos(a) * r, z: praca ? -1.2 + hash(i + 4) * 6.4 : Math.sin(a) * r, dx: (hash(i + 5) - 0.5) * 1.2, h: hash(i + 6) * 4, ry: hash(i + 7) * 6.283, rx: (hash(i + 8) - 0.5) * 0.5, rz: (hash(i + 9) - 0.5) * 0.5, t0: hash(i + 41) };
});
/** t: instante; ate: quando a última concha parte. Depois disso, todas ficam no chão. */
function chover(t, ate) {
  for (let i = 0; i < NCH; i++) {
    const f = POUSO[i], tau = t - (-0.8 + f.t0 * (ate + 0.8));
    if (tau < 0) { sumir(chuva, i); continue; }
    if (tau < CAI) { const k = tau / CAI; colocar(chuva, i, V(f.x + f.dx * (1 - k), lerp(9 + f.h, 0.07, k * k), f.z), tau * 7, f.ry, tau * 5, 1.0); }
    else { const u = tau - CAI; colocar(chuva, i, V(f.x, 0.07 + 0.22 * Math.abs(Math.sin(Math.PI * u / 0.3)) * Math.exp(-u * 6), f.z), f.rx, f.ry, f.rz, 0.92); }
  }
}
const caidas = (t, ate) => POUSO.reduce((n, f) => n + (t - (-0.8 + f.t0 * (ate + 0.8)) >= CAI ? 1 : 0), 0);

// baldes: um por morador, com o monte de conchas por cima
const CORES_CONCHA = [0xf8c9b4, 0xfbe0c8, 0xf3a98e, 0xfdd7a0].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, flatShading: true }));
function fazerBalde() {
  const g = new THREE.Group(), metal = mat(0x8094a6, { roughness: 0.5, metalness: 0.25, side: THREE.DoubleSide });
  malha(new THREE.CylinderGeometry(0.3, 0.22, 0.38, 14, 1, true), metal, 0, 0.19, 0, g);
  malha(cil(0.22, 0.22, 0.03, 14), metal, 0, 0.015, 0, g);
  malha(new THREE.TorusGeometry(0.3, 0.024, 6, 18), mat(0x5d6e7d), 0, 0.38, 0, g).rotation.x = Math.PI / 2;
  malha(new THREE.TorusGeometry(0.29, 0.015, 5, 14, Math.PI), mat(0x4a5560), 0, 0.38, 0, g);
  const monte = new THREE.Group(); g.add(monte);
  for (let i = 0; i < 16; i++) { const a = i * 2.4, r = 0.2 * Math.sqrt((i + 0.5) / 16); const c = malha(geoConcha, CORES_CONCHA[i % 4], Math.cos(a) * r, 0.38 + 0.14 * (1 - r / 0.2) + hash(i) * 0.03, Math.sin(a) * r, monte); c.rotation.set((hash(i + 5) - 0.5) * 1.2, a, (hash(i + 9) - 0.5) * 1.2); c.scale.setScalar(0.72); }
  g.userData.monte = monte; cena.add(g); return g;
}
const BALDES = Object.fromEntries(ORDEM.map((q) => [q, fazerBalde()]));
function levar(q, lado, t, s = 1) { // o balde pendurado na mão
  const b = BALDES[q], m = mao(ELENCO[q], lado); b.visible = true; b.scale.setScalar(s);
  b.position.set(m.x, Math.max(0, m.y - 0.66 * s), m.z + 0.04); b.rotation.set(0, 0, Math.sin(t * 9 + FASE[q]) * 0.07);
}
function noChao(q, x, z, s = 1, cheio = 1) { const b = BALDES[q]; b.visible = true; b.scale.setScalar(s); b.position.set(x, 0, z); b.userData.monte.visible = cheio > 0.03; b.userData.monte.scale.set(1, Math.max(0.05, cheio), 1); b.userData.monte.position.y = -0.3 * (1 - cheio); }

const FORM = { P: [3.7, 4.0], S: [1.8, 2.3], C: [5.6, 2.3], L: [2.75, -0.2], K: [4.65, -0.2] };
const PLACAS = [{ x: 1.1, cx: 1.75, titulo: "SAPATO", para: 500, em: M.quinhentas }, { x: -3.6, cx: -3.4, titulo: "LENHA", para: 800, em: M.oitocentas }, { x: 6.2, cx: 6.2, titulo: "PEIXE", para: 1000, em: M.mil4 }];

function pose(t) {
  peE.visible = true; novoE.visible = novoD.visible = false; crateSandalias.visible = true; parSand.visible = true; panela.visible = false;
  sobrSap.forEach((s) => { s.rotation.z = 0; });
  for (const b of Object.values(BALDES)) { b.visible = false; b.rotation.set(0, 0, 0); b.userData.monte.visible = true; b.userData.monte.scale.set(1, 1, 1); b.userData.monte.position.y = 0; }
  const tarde = t >= S5 ? 1 : 0; sol.color.setHex(tarde ? 0xffb777 : 0xffe4b8); sol.intensity = tarde ? 2.1 : 2.4;
  if (t < C1) cenaChuva(t); else { chover(999, 1); if (t < S2) cenaManha(t); else if (t < C2) cenaEnche(t); else if (t < S3) cenaCorre(t); else if (t < C3) cenaSapateiro(t); else if (t < S4) cenaAreia(t); else if (t < C4b) cenaPlaca(t, 0); else if (t < C4c) cenaPlaca(t, 1); else if (t < S5) cenaPlaca(t, 2); else if (t < C5) cenaFimDoDia(t); else if (t < S6) cenaPeixes(t); else cenaPergunta(t); }
  chuva.instanceMatrix.needsUpdate = true;
}
function cenaChuva(t) { // chovem conchas; os cinco olham para cima e pulam
  chover(t, C1 - 0.95);
  ORDEM.forEach((q, k) => {
    const [x, z] = FORM[q], pulo = M.todo + k * 0.09, festa = suave((t - pulo) / 0.2), a = lugar(q, x, z, 0);
    anima(q, [[-5, "idle"], [pulo, "jump"]], t);
    a.g.position.y = festa * Math.abs(Math.sin((t - pulo) * 6.2)) * 0.4; a.g.updateMatrixWorld(true);
    a.osso.head.rotation.x -= 0.32 * (1 - 0.6 * festa);
    for (const [lado, sx] of [["arm-right", -1], ["arm-left", 1]]) apontar(a, lado, frente(a, sx * 0.9, 2.5, 0.4), 0.5 + 0.45 * festa);
  });
  ELENCO.P.face({ surpreso: 0.8, abre: 0.5 + 0.2 * suave((t - M.todo) / 0.3) });
  ELENCO.L.face({ surpreso: 0.7, abre: 0.5 }); ELENCO.C.face({ abre: 0.6 }); ELENCO.K.face({ abre: 0.6 });
}
function cenaManha(t) { // manhã clara: o Pescador olha uma concha na mão, a ilha coberta delas
  const P = lugar("P", 0.4, 1.6, 0.1); anima("P", [[0, "idle"]], t); P.g.updateMatrixWorld(true);
  const k = suave((t - C1) / 0.5);
  apontar(P, "arm-right", frente(P, -0.3, 1.2, 0.75), 0.9);
  P.osso.head.rotation.x += 0.22; P.osso.head.rotation.y -= 0.18; P.osso.head.rotation.z += 0.1 * k;
  P.face({ duvida: k, triste: 0.35 * k, fecha: piscar(t, 0.4) });
  segurar(P, "arm-right", 0, 1, 1.0);
}
function cenaEnche(t) { // o Pescador enche o balde
  const P = lugar("P", -3.7, 1.3, 0.75); anima("P", Array.from({ length: 6 }, (_, j) => [S2 - 0.2 + j * 0.62, "pick-up"]), t); P.g.updateMatrixWorld(true);
  P.face({ abre: 0.35, surpreso: 0.3 });
  const enche = lim((t - S2) / (C2 - S2 - 0.15)); noChao("P", -2.7, 2.15, 1.1, enche);
  const boca = V(-2.7, 0.62, 2.15);
  for (let j = 0; j < 16; j++) {
    const t0 = S2 + j * (C2 - S2 - 0.35) / 16, u = (t - t0) / 0.3; if (u <= 0 || u >= 1) continue;
    const a = j * 2.1, de = V(-2.7 + Math.cos(a) * 1.15, 0.1, 2.15 + Math.sin(a) * 0.8);
    colocar(moedas, j, voo(de, boca, suave(u), 0.7), u * 6, a, u * 4, 1.0);
  }
}
function cenaCorre(t) { // corre até a banca do Sapateiro
  const u = lim((t - C2) / (CHEGA - C2)), x = lerp(-3.9, 0.45, 1 - (1 - u) ** 2), chegou = u >= 1;
  const P = lugar("P", x, 0.9, chegou ? 1.25 : Math.PI / 2); anima("P", [[C2 - 5, "sprint"], [CHEGA, "idle"]], t); P.g.updateMatrixWorld(true);
  const oferece = suave((t - CHEGA) / 0.3);
  apontar(P, "arm-right", frente(P, -0.3, 1.15, 0.8), 0.85 * oferece);
  P.face({ abre: 0.45, surpreso: 0.2, fecha: piscar(t, 0.4) });
  levar("P", "arm-right", t, 1.1);
  parado("S", 3.0, 0.3, -1.0, t); noChao("S", 3.75, 1.0, 1.1);
}
function cenaSapateiro(t) { // o Sapateiro aponta o próprio balde e nega
  const P = lugar("P", 0.45, 0.9, 1.25); anima("P", [[0, "idle"]], t); P.g.updateMatrixWorld(true); P.face({ surpreso: 0.5, fecha: piscar(t, 0.4) }); levar("P", "arm-right", t, 1.1);
  const Sp = lugar("S", 3.0, 0.3, -0.35); anima("S", [[S3 - 5, "idle"], [M.porque - 0.1, "emote-no"]], t); Sp.g.updateMatrixWorld(true);
  noChao("S", 2.2, 1.0, 1.15);
  const aponta = janela(t, M.tambem - 0.15, M.porque - 0.2, 0.3);
  apontar(Sp, "arm-right", V(2.2, 0.6, 1.0), 0.9 * aponta);
  Sp.osso.head.rotation.y += -0.3 * aponta;
  const bravo = suave((t - M.porque + 0.2) / 0.3); sobrSap.forEach((s, i) => { s.rotation.z = (i ? 1 : -1) * 0.42 * bravo; });
}
function cenaAreia(t) { // dez conchas jogadas na areia
  const P = lugar("P", 0.45, 0.9, 1.25); anima("P", [[0, "idle"]], t); levar("P", "arm-right", t, 1.1);
  parado("S", 3.0, 0.3, -0.35, t); noChao("S", 2.2, 1.0, 1.15);
}
function cenaPlaca(t, n) { // a placa do preço dispara
  const { x, titulo, para, em } = PLACAS[n], k = lim((t - (em - 0.12)) / 0.32);
  placa.visible = true; placa.position.set(x, 0, n === 0 ? 0.3 : -0.9);
  placaTexto(titulo, mi(k <= 0 ? 10 : Math.round(lerp(10, para, k * k))), "conchas", k > 0 ? "#c2301f" : "#2b1c12");
  const d = t - em, e = d > 0 ? 1 + 0.22 * Math.exp(-d * 5) : 1, treme = k > 0 && k < 1 ? Math.sin(t * 70) * 0.04 : 0;
  tabua.scale.set(e, e, 1); tabua.rotation.z = treme;
  if (n === 0) {
    const Sp = parado("S", 2.75, 0.7, -0.25, t); bracos(Sp, 0.28, 1.05, 0.5, 0.75); noChao("S", 1.0, 1.4, 1.1);
  } else if (n === 1) {
    const Le = parado("L", -2.95, 0.55, -0.15, t); bracos(Le, 0.28, 1.05, 0.5, 0.75); Le.face({ bravo: 0.7, fecha: piscar(t, 2) }); noChao("L", -4.3, 1.0, 1.1);
    toras.forEach((o, i) => { o.visible = true; o.position.set(-4.25 + (i === 2 ? 0 : (i - 0.5) * 0.12), 0.05 + (i === 2 ? 0.08 : 0), 0.1); o.rotation.set(0, 0.3, Math.PI / 2); o.scale.setScalar(1.6); });
  } else {
    mesa.visible = true; mesa.position.set(6.2, 0, 1.0); cesto.visible = true; cesto.position.set(6.2, 0.92, 1.0); cesto.scale.setScalar(0.9); encherCesto(() => -9, t, null);
    [4.75, 7.65].forEach((px, j) => { // conchas jogadas para o alto, de fora do quadro
      for (let i = 0; i < 10; i++) { const u = (t * 1.3 + i * 0.37 + j * 0.2) % 1; colocar(moedas, j * 10 + i, V(px + (j ? -1 : 1) * hash(i + j * 20) * 1.3 * u, 0.6 + 6.4 * u - 6.8 * u * u, 2.2 + (hash(i + 50) - 0.5) * 0.8 * u), u * 9, i, u * 7, 1.1); }
    });
  }
}
function cenaFimDoDia(t) { // todos com um balde cheio, cabisbaixos
  ORDEM.forEach((q) => {
    const [x, z] = FORM[q], a = lugar(q, x, z, 0); anima(q, [[0, "idle"]], t); a.g.updateMatrixWorld(true);
    a.osso.head.rotation.x += 0.08; levar(q, q === "S" || q === "L" ? "arm-left" : "arm-right", t, 1.05);
  });
  ELENCO.P.face({ triste: 1, fecha: piscar(t, 0.4) }); ELENCO.L.face({ triste: 0.9, fecha: piscar(t, 2) }); ELENCO.C.face({}); ELENCO.K.face({});
}
function cenaPeixes(t) { // os mesmos dez peixes, cercados de conchas
  mesa.visible = true; mesa.position.set(6.2, 0, 1.0); cesto.visible = true; cesto.position.set(6.2, 0.92, 1.0); cesto.scale.setScalar(0.9); encherCesto(() => -9, t, null);
  for (let i = 0; i < 100; i++) { const v = alvoPilha[i % 50], lado = i < 50 ? -1 : 1; colocar(pilha, i, V(6.2 + lado * 0.8 + v.p.x * 1.15, 0.06 + (v.p.y - 0.93) * 2.2, 2.5 + v.p.z * 1.2), v.rx, v.ry + lado, v.rz, 1.5); }
  noChao("P", 5.0, 1.0, 1.1); noChao("C", 7.4, 1.0, 1.1); BALDES.P.position.y = BALDES.C.position.y = 0.92;
}
function cenaPergunta(t) { // a pergunta: o Pescador entre a concha e o balde
  const P = lugar("P", 0.4, 1.6, 0.1); anima("P", [[0, "idle"]], t); P.g.updateMatrixWorld(true);
  const sobe = suave((t - M.voce + 0.2) / 0.35), ou = suave((t - M.ou + 0.1) / 0.3);
  apontar(P, "arm-left", frente(P, 0.75, 1.25 + 0.1 * ou, 0.6), 0.85 * sobe);
  P.osso.head.rotation.z += 0.12 * ou - 0.06 * sobe; P.osso.torso.rotation.z += Math.sin(t * 2.4) * 0.02;
  P.face({ duvida: Math.max(sobe, ou), abre: 0.15 * ou, fecha: piscar(t, 0.4) });
  segurar(P, "arm-left", 0, 1, 1.0); levar("P", "arm-right", t, 1.15);
}

function enquadrar(t) {
  const q = (a, b) => suave((t - a) / (b - a)), vai = (a, b, k) => mist(a, b, k);
  if (t < C1) camera(vai([3.7, 12.0, 17.6], [3.7, 11.0, 15.8], q(0, C1)), [3.7, 1.6, 2.7], 40);
  else if (t < S2) camera(vai([1.0, 2.2, 10.8], [0.9, 2.05, 9.6], q(C1, S2)), [0.4, 1.2, 1.6]);
  else if (t < C2) camera(vai([-3.2, 2.5, 10.8], [-3.3, 2.2, 9.8], q(S2, C2)), [-3.35, 1.0, 1.7]);
  else if (t < S3) { const k = suave((t - C2) / (CHEGA - C2)), px = lerp(-3.9, 0.45, 1 - (1 - lim((t - C2) / (CHEGA - C2))) ** 2), cx = lerp(px + 0.7, 1.75, k); camera([cx, 2.5, lerp(11.5, 15.4, k)], [cx, 1.3, 0.6]); }
  else if (t < C3) { const k = q(M.tambem - 0.2, M.tambem + 0.25); camera(vai([2.6, 2.3, 10.6], [2.62, 2.05, 8.6], k), [2.62, 1.15, 0.6]); }
  else if (t < S4) camera(vai([-1.5, 3.6, 6.6], [-1.5, 3.0, 6.0], q(C3, S4)), [-1.5, 0, 3.2], 38);
  else if (t < S5) { const n = t < C4b ? 0 : t < C4c ? 1 : 2, x = PLACAS[n].cx, a = [S4, C4b, C4c][n], b = [C4b, C4c, S5][n]; camera(vai([x, 2.6, 11.2], [x, 2.5, 10.2], q(a, b)), [x, 2.0, 0]); }
  else if (t < C5) camera(vai([3.7, 11.4, 16.6], [3.7, 10.8, 15.6], q(S5, C5)), [3.7, 1.2, 2.7], 40);
  else if (t < S6) camera(vai([6.2, 2.9, 10.8], [6.2, 2.3, 9.0], q(C5, S6)), [6.2, 0.95, 1.4]);
  else camera(vai([1.0, 2.2, 10.8], [0.85, 2.1, 9.8], q(S6, T.dur)), [0.4, 1.2, 1.6]);
}

function enfeites(t) {
  if (t < C1) {
    const n = Math.round(caidas(t, C1 - 0.95) / NCH * 100) * 100;
    pilulas([["", "+" + mi(n), "concha", "", pulso(t, M.mil)]]);
    textoGrande("TODO MUNDO RICO?", SX, 350, 54, -0.04, k1(t, M.todo, 0.35));
    return;
  }
  if (t < S2) { etiqueta([SX, 345], "NA MANHÃ SEGUINTE", k1(t, C1 + 0.05), "#ffd23f"); return; }
  if (t < C2) { pilulas([["", "+10.000", "concha"]]); return; }
  if (t < S3) { balao(acima(ELENCO.P, 0.5), "sandalia", k1(t, M.sapato), 105, "10 CONCHAS"); return; }
  if (t < C3) { textoGrande("POR 10 CONCHAS?", SX, 400, 56, -0.04, k1(t, M.dez3 - 0.25, 0.35)); return; }
  if (t < S4) {
    ctx.save(); ctx.translate(SX, 440); ctx.scale(2.3, 2.3); badgeLargo([0, 0], 10, k1(t, C3, 0.25)); ctx.restore();
    { // risco fino sobre o 10, que continua legível
      const k = lim((t - (M.areia - 0.25)) / 0.22);
      if (k > 0) { ctx.save(); ctx.lineCap = "round"; for (const [cor, w] of [["#fff", 15], ["#d9261c", 8]]) { ctx.strokeStyle = cor; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(SX - 128, 478); ctx.lineTo(SX - 128 + 256 * k, 478 - 76 * k); ctx.stroke(); } ctx.restore(); }
      etiqueta([SX, 560], "NÃO VALE MAIS NADA", k1(t, M.areia + 0.05), "#ffd23f");
    }
    return;
  }
  if (t < S5) { const p = PLACAS[t < C4b ? 0 : t < C4c ? 1 : 2]; if (t >= p.em) textoGrande("×" + p.para / 10, 540, 515, 60, 0.06, k1(t, p.em + 0.1, 0.3)); return; }
  if (t < C5) { pilulas([["", "+10.000", "concha", "sobrando"]]); return; }
  if (t < S6) {
    pilulas([["", "+10.000", "concha", "subiu"], ["PEIXES", 10, "peixe", "os mesmos", pulso(t, M.dezp)]]);
    etiqueta([SX, 715], "mais concha, a mesma comida", k1(t, M.imprimir));
    return;
  }
  etiqueta([SX, 335], "SALÁRIO DE TODO MUNDO ×2", k1(t, M.dobrasse - 0.1), "#ffd23f");
  textoGrande("MAIS RICO?", SX, 440, 64, -0.03, k1(t, M.rico6 - 0.3, 0.35));
  textoGrande("OU TUDO MAIS CARO?", SX, 530, 48, 0.02, k1(t, M.ou, 0.35));
}

// eventos de som, nos tempos da imagem: [t, efeito do SFX Kit, ganho em dB, corte opcional]
{
  const ev = [], som = (t, nome, db = -14, fim = null) => ev.push([+Math.max(0, t).toFixed(3), nome, db, fim]);
  for (let i = 0; i < 4; i++) som(0.03 + i * (C1 - 0.6) / 4, "money-coins-pour", -11 - i);
  som(M.todo, "pop-large-in", -15); som(C1 - 0.3, "whoosh-fast-soft", -12); som(C1, "impact-deep-soft", -10);
  for (let j = 0; j < 5; j++) som(S2 + 0.1 + j * (C2 - S2 - 0.4) / 5, "money-coin-drop", -15);
  som(C2 - 0.15, "whoosh-medium-soft", -14); som(M.sapato, "pop-medium-in", -14);
  som(S3 - 0.1, "notification-error-soft", -12); som(M.tambem, "money-coin-stack", -14); som(M.porque, "impact-medium-soft", -14);
  som(C3 - 0.1, "whoosh-fast-soft", -14); som(M.areia - 0.25, "notification-failure-knock", -13);
  PLACAS.forEach((p, n) => { som(p.em - 0.5, "whoosh-fast-soft", -15); som(p.em - 0.12, "data-countup-short", -14); som(p.em + 0.2, "money-register", -13 + n); som(p.em + 0.2, `tone-step-${n + 2}`, -15); });
  som(S5 - 0.2, "reverse-whoosh-medium-soft", -15); som(C5, "impact-deep-soft", -11); som(M.dezp, "pop-medium-in", -15); som(M.comida, "impact-medium-soft", -14);
  som(S6 - 0.1, "whoosh-medium-soft", -15); som(M.rico6 - 0.3, "pop-medium-in", -14); som(M.ou, "pop-medium-in", -14);
  window.eventos = ev;
}

// ---------- versão vertical (Short 9:16), acrescentada por fazer.py ----------
// Quadro de desenho 720x1280 (saída 1080x1920). Área segura da ADR 014: x 40..627, y 192..947.
let TQ = 0;
const SX = 333;
const CORTES = Object.values(F).map((f) => f.ini - 0.15).sort((a, b) => a - b);
/** Câmera 16:9 pedida pela cena, refeita para 9:16: k = fração da largura original; x = alvo horizontal. */
function vcamera(p, a, fov) {
  const o = Object.assign({ k: 0.62, dy: -0.3, d: 1 }, VC(TQ));
  const dx = o.x === undefined ? 0 : o.x - a[0];
  const alvo = V(a[0] + dx, a[1] + o.dy, a[2]);
  const pos = V(p[0] + dx, p[1] + o.dy, p[2]).sub(alvo).multiplyScalar(o.d).add(alvo);
  let c = -9; for (const x of CORTES) if (x <= TQ) c = x;
  const soco = TQ > 0.3 ? 0.07 * Math.exp(-(TQ - c) * 7) : 0; // soco de zoom a cada frase
  const meia = Math.atan(o.k * Math.tan((fov * Math.PI) / 360) * (1280 / 720) * (1280 / 720));
  cam.fov = ((meia * 360) / Math.PI) * (1 - soco); cam.updateProjectionMatrix();
  pos.x += Math.sin(TQ * 1.2) * 0.07; pos.y += Math.sin(TQ * 1.9) * 0.035;
  cam.position.copy(pos); cam.lookAt(alvo);
}
const dentro = (v, a, b) => (a > b ? (a + b) / 2 : Math.max(a, Math.min(b, v)));
function largura(txt, fonte) { ctx.save(); ctx.font = fonte; const w = ctx.measureText(txt).width; ctx.restore(); return w; }
function textoGrande(txt, x, y, px, rot, k) {
  const w = largura(txt, `900 ${px}px sans-serif`), s = Math.min(1, 560 / w), m = (w * s) / 2 + 8;
  textoGrandeLargo(txt, dentro(x, 40 + m, 627 - m), Math.max(320, y), px * s, rot, k);
}
function badge([x, y], n, k = 1) { if (x < 5 || x > 715) return; badgeLargo([dentro(x, 92, 575), dentro(y, 310, 760)], n, k); }
function balao([x, y], nome, k, r = 70, rotulo = "") { const q = r * 0.86; balaoLargo([dentro(x, 40 + q * 1.12, 627 - q * 1.12), dentro(y, 300 + 2 * q, 760)], nome, k, q, rotulo); }
// legenda em blocos de até 3 palavras, com a palavra falada em amarelo
const PEDACOS = (() => {
  const saida = [];
  for (const f of Object.entries(F).map(([id, v]) => ({ id, ...v })).sort((a, b) => a.ini - b.ini)) {
    let g = []; const solta = () => { if (g.length) saida.push({ id: f.id, quem: f.quem, palavras: g }); g = []; };
    for (const p of f.palavras) { if (g.length && (g.length === 3 || g.map((x) => x.p).join(" ").length + p.p.length > 16)) solta(); g.push(p); if (/[.?!:]$/.test(p.p) || (p.p.endsWith(",") && g.map((x) => x.p).join("").length > 3)) solta(); }
    solta();
  }
  return saida;
})();
function rodapeFiccao() {
  ctx.save(); ctx.font = "800 21px sans-serif"; ctx.textAlign = "center"; ctx.lineJoin = "round"; ctx.lineWidth = 5; ctx.strokeStyle = "rgba(20,12,6,0.85)"; ctx.fillStyle = "#fff";
  ctx.strokeText("modelo simplificado · ilha imaginária", SX, 932); ctx.fillText("modelo simplificado · ilha imaginária", SX, 932); ctx.restore();
}
function legenda(t) {
  rodapeFiccao();
  let i = -1; PEDACOS.forEach((c, n) => { if (t >= c.palavras[0].ini - 0.06) i = n; });
  if (i < 0) return; const c = PEDACOS[i]; if (t > c.palavras.at(-1).fim + 0.5 || PULAR.includes(c.id)) return;
  ctx.save(); ctx.font = "900 56px sans-serif"; ctx.textAlign = "left"; ctx.lineJoin = "round";
  const txt = c.palavras.map((p) => p.p.toUpperCase()), esp = ctx.measureText(" ").width, ws = txt.map((x) => ctx.measureText(x).width), w = ws.reduce((a, b) => a + b, 0) + esp * (txt.length - 1);
  const s = Math.min(1, 540 / w), pop = 1 + 0.09 * Math.exp(-Math.max(0, t - c.palavras[0].ini + 0.06) * 16);
  ctx.translate(SX, 868); ctx.scale(s * pop, s * pop);
  let atual = 0; c.palavras.forEach((p, n) => { if (t >= p.ini) atual = n; });
  let x = -w / 2;
  txt.forEach((p, n) => { ctx.lineWidth = 13; ctx.strokeStyle = "#140c06"; ctx.strokeText(p, x, 0); ctx.fillStyle = n === atual ? "#ffd23f" : "#fff"; ctx.fillText(p, x, 0); x += ws[n] + esp; });
  ctx.restore();
  if (c.quem) { ctx.save(); ctx.font = "900 23px sans-serif"; const q = ctx.measureText(c.quem).width + 30; ctx.fillStyle = "#c2452d"; ctx.beginPath(); ctx.roundRect(SX - q / 2, 776, q, 34, 9); ctx.fill(); ctx.fillStyle = "#fff"; ctx.textAlign = "center"; ctx.fillText(c.quem, SX, 801); ctx.restore(); }
}
function pilulas(lista) { for (let i = 0; i < lista.length; i += 2) { const q = 0.92; ctx.save(); ctx.translate(SX - (L / 2) * q, 236 + (i / 2) * 92 - 46 * q); ctx.scale(q, q); pilulasLargas(lista.slice(i, i + 2)); ctx.restore(); } }
function etiqueta([x, y], txt, k = 1, cor = "#fffdf6", letra = "#2b1c12", px = 28) { const w = largura(txt, `900 ${px}px sans-serif`) + px * 1.3, q = Math.min(1, 575 / w), m = (w * q) / 2; etiquetaLarga([dentro(x, 40 + m, 627 - m), dentro(y, 310, 760)], txt, k, cor, letra, px * q); }
const PULAR = [];
// ---------- quadro ----------
function mundo(t) {
  const p = gm.attributes.position.array;
  for (let i = 0; i < p.length; i += 3) p[i + 2] = Math.sin(marBase[i] * 0.55 + t * 1.6) * 0.09 + Math.cos(marBase[i + 1] * 0.7 + t * 1.2) * 0.08;
  gm.attributes.position.needsUpdate = true; gm.computeVertexNormals();
  espuma.scale.setScalar(1 + Math.sin(t * 1.5) * 0.012);
  palmas.forEach((g, i) => { g.rotation.z = Math.sin(t * 1.3 + i * 1.7) * 0.025; });
}
window.total = Math.round(T.dur * FPS);
window.renderFrame = (f) => {
  const t = f / FPS; TQ = t;
  limpar(t); pose(t); fechar(t); mundo(t); enquadrar(t);
  gl.render(cena, cam);
  ctx.drawImage(gl.domElement, 0, 0);
  ctx.save(); ctx.scale(PX, PX); enfeites(t); if (typeof semLegenda === "undefined" || !semLegenda(t)) legenda(t); ctx.restore();
  return out.toDataURL("image/jpeg", 0.92);
};
window.pronto = true;
