// A ilha, capítulo 1 inteiro (falas 1.1 a 1.4) e o fecho do Short (1.F): o sapato, a troca direta, as cem conchas, a ilha gira.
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
  const olhos = [-0.068, 0.068].map((x) => {
    const g = new THREE.Group(); g.position.set(x, 0.474, 0.163); cabecaGrupo.add(g);
    const o = new THREE.Mesh(new THREE.CircleGeometry(0.0215, 12), escuro); o.scale.y = 1.18; g.add(o);
    const b = new THREE.Mesh(new THREE.CircleGeometry(0.0065, 8), liso(0xffffff)); b.position.set(0.007, 0.009, 0.001); g.add(b);
    return g;
  });
  const sobr = [-0.07, 0.07].map((x) => { const m = new THREE.Mesh(caixa(0.058, 0.0125, 0.004), escuro); m.position.set(x, 0.517, 0.172); cabecaGrupo.add(m); return m; });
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
  if (op.limpar) removerDecalques(cabecaMalha, (m, R, G, B) => (m.z > 0.152 && Math.abs(m.x) < 0.13 && m.y > 0.385 && m.y < 0.5 && R < 100 && G < 100) || (op.limpar === "oculos" && m.z > 0.15 && m.y > 0.42 && m.y < 0.53 && B > 150 && R > 120 && B >= R));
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
const cozinheira = await boneco("female-b", 1.95, {});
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
const construtor = await boneco("male-d", 2.05, {});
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

// planos
const S1 = F.n1.ini - 0.2, S3 = F.n2.ini - 0.1, S4 = F.n3.ini - 0.12, S5 = F.n4.ini - 0.18, S6 = F.n5.ini - 0.25, S7 = F.n6.ini - 0.05;
const insere = [M.sapato - 0.05, M.volta + 0.1];

function pose1(t) {
  const bocaP = T.boca[Math.min(T.boca.length - 1, Math.round(t * FPS))] ?? 0;
  const tc = t >= S7 ? S7 + Math.max(0, t - (F.n6.fim + 0.3)) : t; // "tudo trava": o mundo congela
  const trava = t >= S7;
  // posições por plano
  let pp, pg, sp = [0.75, 1.0], sg = -Math.PI / 2 + 0.55, lp = [4.75, 0.75], lg = -0.35, cp = [6.65, -0.75], cg = -0.55;
  if (t < S1) { pp = [-3.2, 1.0]; pg = 0.12; }
  else if (t < S3) { const k = lim((t - S1) / (S3 - S1 - 0.15)); pp = [lerp(-3.9, -0.8, k), lerp(0.5, 1.15, k)]; pg = olhar([-3.9, 0.5], [-0.8, 1.15]); }
  else if (t < S6) { pp = [-0.8, 1.15]; pg = Math.PI / 2 - 0.6; }
  else { pp = [-0.35, 1.45]; pg = 0.22; sp = [2.05, 0.75]; sg = -0.1; lp = [4.5, 1.35]; lg = -0.25; }
  if (entre(t, S5, S6)) lg = -0.12;
  const andando = entre(t, S1, S3 - 0.12);
  animar(pescador, andando ? [[S1, "walk"]] : entre(t, S3, S6) ? [[S3 - 5, "idle"]] : [[0, "idle"]], andando ? t : tc, 0);
  animar(sapateiro, entre(t, S4, S6) ? [[S4 - 5, "idle"], [S4 + 0.35, "emote-no"], [S4 + 1.25, "idle"]] : [[0, "idle"]], tc, 1.1);
  animar(lenhador, [[0, "idle"]], tc, 2.0);
  animar(cozinheira, [[0, "idle"]], tc, 0.6);
  pescador.g.position.set(pp[0], 0, pp[1]); pescador.g.rotation.y = pg;
  sapateiro.g.position.set(sp[0], 0, sp[1]); sapateiro.g.rotation.y = sg;
  lenhador.g.position.set(lp[0], 0, lp[1]); lenhador.g.rotation.y = lg;
  cozinheira.g.position.set(cp[0], 0, cp[1]); cozinheira.g.rotation.y = cg;
  for (const a of ATORES) a.g.updateMatrixWorld(true);

  // plano de detalhe do calçado rasgado
  const noDetalhe = entre(t, ...insere), bat = Math.abs(Math.sin((t - insere[0]) * 11));
  detalhe.visible = noDetalhe; pescador.g.visible = !noDetalhe; oPeixe.visible = !noDetalhe;
  pernaD.position.y = bat * 0.07; pernaD.rotation.z = bat * 0.05; abaD.rotation.z = -(0.12 + bat * 0.38); pontaD.rotation.x = -(0.5 + Math.sin(t * 17) * 0.25);
  // Pescador: peixe na mão direita
  const suspiro = suave((t - (F.n6.fim + 0.3)) / 0.7);
  const oferta = Math.max(janela(t, F.n2.ini + 0.15, S6 - 0.4), 0);
  const gesto = Math.sin(t * 7) * 0.5 * bocaP;
  const alvoD = t < S1 ? frente(pescador, -0.5, 0.95 + gesto * 0.12, 1.15) : frente(pescador, -0.35, lerp(0.8, 1.15, oferta) - 0.3 * suspiro, lerp(0.9, 1.6, oferta));
  apontar(pescador, "arm-right", alvoD, andando ? 0.7 : 0.95);
  apontar(pescador, "arm-left", frente(pescador, 1.2, 1.15 + gesto * 0.3, 0.5), t < S1 ? janela(t, M.volta, F.a.fim + 0.1) * 0.85 : 0);
  // cabeça
  const falando = t < S1 ? bocaP : 0;
  pescador.osso.head.rotation.z += Math.sin(t * 3.1) * 0.05 * (t < S1 ? 1 : 0) + janela(t, M.peixe - 0.25, F.a.fim + 0.3) * 0.12;
  pescador.osso.head.rotation.x += -0.05 * falando + suspiro * 0.42 + janela(t, M.sapato + 0.8, M.volta + 0.7) * 0.0;
  // Sapateiro: nega e aponta a fogueira apagada
  const aponta = janela(t, M.querLenha - 0.25, S5 + 0.1) + (t >= S6 ? 0 : 0);
  apontar(sapateiro, "arm-left", V(1.55, 0.2, 2.15), aponta * 0.95);
  if (entre(t, S4 + 0.35, S4 + 1.25)) sapateiro.osso.head.rotation.y += Math.sin((t - S4 - 0.35) * 13) * 0.22;
  const bravoS = janela(t, S4 + 0.2, S6) * 1 + (t >= S6 ? 0.45 : 0);
  sobrSap.forEach((s, i) => { s.rotation.z = (i ? 1 : -1) * (0.12 + 0.35 * lim(bravoS)); });
  // Lenhador: mão na barriga vazia
  const fome = t >= S5 ? 1 : 0;
  const roda = trava ? 0 : t * 9;
  apontar(lenhador, "arm-right", frente(lenhador, 0.12 + Math.cos(roda) * 0.14, 0.62 + Math.sin(roda) * 0.12, 0.62), fome * (t < S6 ? 0.97 : 0.8));
  if (entre(t, S5, S6)) lenhador.osso.head.rotation.x += 0.12 * janela(t, S5 + 0.1, M.querSopa + 0.1);
  apontar(lenhador, "arm-left", frente(lenhador, 1.5, 0.9, 0.9), janela(t, M.querSopa, S6) * 0.7);
  // Cozinheira mexe a panela
  const mexe = V(5.95 + Math.cos(tc * 3.4) * 0.2, 0.95, -0.2 + Math.sin(tc * 3.4) * 0.2);
  apontar(cozinheira, "arm-right", mexe, 0.9);
  colher.position.set(mexe.x - 5.95, 0.82, mexe.z + 0.2); colher.rotation.set(Math.sin(tc * 3.4) * 0.25, 0, -Math.cos(tc * 3.4) * 0.25);
  vapor.forEach((m, i) => { const u = (tc * 0.45 + i / vapor.length) % 1; m.position.set(Math.sin(u * 7 + i) * 0.14, 0.75 + u * 1.2, Math.cos(i * 3) * 0.14); m.scale.setScalar(0.5 + u * 1.3); m.material.opacity = 0.5 * (1 - u) * suave(u * 6); });

  // rostos
  pescador.face({ abre: falando, duvida: t < S1 ? janela(t, M.volta - 0.1, F.a.fim + 0.6) : 0, surpreso: janela(t, 0.2, M.sapato) * 0.5 + (entre(t, S4 + 0.3, S5) ? 0.8 : 0), triste: t < S1 ? janela(t, M.peixe - 0.3, S1) * 0.7 : t >= S6 ? 0.9 : entre(t, S4 + 0.6, S5) ? 0.8 : 0, fecha: Math.max(piscar(t, 1.2), suspiro * 0.75) });
  lenhador.face({ triste: t >= S5 ? 0.95 : 0.2, abre: entre(t, M.querSopa, S6) ? 0.35 : 0, fecha: trava ? 0 : piscar(t, 0.4) });

  // objetos presos ao Pescador
  const mao = pescador.maos["arm-right"].getWorldPosition(V(0, 0, 0));
  const dir = V(Math.sin(pg), 0, Math.cos(pg));
  oPeixe.position.copy(mao).addScaledVector(dir, 0.16).add(V(0, 0.06, 0));
  const bate = trava ? 0 : Math.sin(t * 11) * (0.5 + 0.5 * Math.sin(t * 1.7)) * 0.2;
  oPeixe.rotation.set(0, t < S1 ? -0.15 : pg - Math.PI / 2, bate + suspiro * -0.7);
  const aba = entre(t, insere[0], insere[1]) ? Math.abs(Math.sin((t - insere[0]) * 10)) : 0.55;
  sola.rotation.x = 0.1 + 0.55 * aba;
  pescador.g.updateMatrixWorld(true);
}

const camera = (p, a, fov = 30) => vcamera(p, a, fov);
const mist = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
function enquadrar1(t) {
  if (t < S1) {
    if (entre(t, ...insere)) { const k = suave((t - insere[0]) / (insere[1] - insere[0])); const p = detalhe.position; camera([p.x + 1.15 - k * 0.15, 1.12, p.z + 3.0 - k * 0.3], [p.x + 0.05, 0.6, p.z], 30); return; }
    const k = suave(t / S1), depois = t >= insere[1];
    if (!depois) camera(mist([-2.2, 2.0, 7.3], [-2.5, 1.9, 6.6], k * 2.4), [-3.28, 1.27, 1.0]);
    else { const u = suave((t - insere[1]) / (S1 - insere[1])); camera(mist([-4.35, 1.85, 5.9], [-4.05, 1.78, 5.3], u), [-3.3, 1.36, 1.0]); }
  } else if (t < S3) { const k = suave((t - S1) / (S3 - S1)); camera(mist([-1.5, 5.2, 17], [-0.6, 3.5, 11.8], k), mist([-0.4, 0.9, -0.5], [-0.8, 1.1, 0.6], k)); }
  else if (t < S4) { const k = suave((t - S3) / (S4 - S3)); camera(mist([-0.5, 2.35, 8.4], [-0.15, 2.2, 7.5], k), [-0.08, 1.35, 1.05]); }
  else if (t < S5) { const k = suave((t - S4) / (S5 - S4)); const abre = suave((t - M.querLenha + 0.3) / 0.45); camera(mist(mist([-0.1, 2.5, 6.6], [0.15, 2.4, 6.0], k), [-0.7, 3.05, 8.1], abre), mist([0.35, 1.4, 1.0], [0.7, 1.05, 1.4], abre)); }
  else if (t < S6) { const k = suave((t - S5) / (S6 - S5)); camera(mist([3.5, 2.35, 8.0], [3.95, 2.15, 7.0], k), [5.15, 1.3, 0.35]); }
  else if (t < S7) { const k = suave((t - S6) / (S7 - S6)); camera(mist([0.1, 3.5, 11.6], [3.0, 3.35, 11.4], k), [2.07, 1.45, 0.8]); }
  else { const k = suave((t - S7) / 0.35), u = suave((t - F.n6.fim - 0.3) / 1.2); camera(mist(mist([3.0, 3.35, 11.4], [2.3, 3.0, 10.3], k), [1.7, 2.8, 10.0], u), mist([2.07, 1.45, 0.8], [1.8, 1.4, 0.9], u)); }
}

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
function enfeites(t) {
  if (entre(t, ...insere)) { ctx.save(); ctx.font = "900 54px sans-serif"; ctx.textAlign = "center"; ctx.lineJoin = "round"; ctx.lineWidth = 12; ctx.strokeStyle = "#2b1c12"; ctx.fillStyle = "#ffd23f"; ctx.translate(SX, 390); ctx.rotate(-0.07); const e = mola(lim((t - insere[0]) / 0.25)); ctx.scale(e, e); ctx.strokeText("RASGOU!", 0, 0); ctx.fillText("RASGOU!", 0, 0); ctx.restore(); }
  if (entre(t, S3, S4)) {
    const quer = t >= M.querSapato;
    const [x, y] = acima(pescador, 0.28);
    balao([x - 95, y], "peixe", k1(t, F.n2.ini + 0.25), 62, "TEM");
    if (quer) balao([x + 105, y], "sandalia", k1(t, M.querSapato + 0.1), 62, "QUER");
  }
  if (entre(t, S4, S5)) {
    const [x, y] = tela(oPeixe.position);
    xis([x, y - 8], k1(t, S4 + 0.47) * (t < M.querLenha ? 1 : 0), 38);
    balao(acima(sapateiro, 0.22), "lenha", k1(t, M.querLenha + 0.15), 74, "QUER");
  }
  if (entre(t, S5, S6)) {
    balao(acima(lenhador, 0.22), "sopa", k1(t, M.querSopa + 0.1), 80, "QUER");
    const [x, y] = acima(cozinheira, 0.1); xis([x, y - 40], k1(t, F.n4.fim + 0.05), 30);
  }
  if (t >= S6) {
    const cabecas = [pescador, sapateiro, lenhador].map((a) => acima(a, 0.22));
    const itens = ["sandalia", "lenha", "sopa"];
    const quando = [S6 + 0.35, S6 + 1.15, S6 + 1.95];
    cabecas.forEach((c, i) => balao(c, itens[i], k1(t, quando[i]), 66, "QUER"));
    const meio = (i) => [cabecas[i][0], Math.max(80, cabecas[i][1] - 66)];
    seta([meio(0)[0] + 88, meio(0)[1]], [meio(1)[0] - 90, meio(1)[1]], k1(t, S6 + 0.75, 0.4));
    seta([meio(1)[0] + 88, meio(1)[1]], [meio(2)[0] - 90, meio(2)[1]], k1(t, S6 + 1.55, 0.4));
    if (t >= S7) [0, 1].forEach((i) => xis([(meio(i)[0] + meio(i + 1)[0]) / 2, (meio(i)[1] + meio(i + 1)[1]) / 2], k1(t, S7 + 0.18 + i * 0.18), 26));
    if (t >= S7) { const e = mola(k1(t, S7 + 0.12, 0.35)); ctx.save(); ctx.translate(SX, 390); ctx.rotate(-0.035); ctx.scale(e, e); ctx.font = "900 78px sans-serif"; ctx.textAlign = "center"; ctx.lineJoin = "round"; ctx.lineWidth = 18; ctx.strokeStyle = "#2b1c12"; ctx.strokeText("TUDO TRAVA", 0, 0); ctx.fillStyle = "#ffd23f"; ctx.fillText("TUDO TRAVA", 0, 0); ctx.restore(); }
  }
}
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
function rotuloCem(t) { // "100 CONCHAS" no meio da tela; some para o contador do topo na hora de repartir
  const k = k1(t, M.cem + 0.15, 0.35), sai = suave((t - M.vinte) / 0.55);
  if (sai >= 1) return;
  ctx.save(); ctx.globalAlpha = 1 - sai; ctx.translate(SX - L / 2, 190 - sai * 160);
  ctx.save(); ctx.translate(L / 2 - 205, 200); iconeConcha(1.5 * mola(k)); ctx.restore();
  textoGrandeLargo("100", L / 2 + 20, 215, 150, -0.04, k); textoGrandeLargo("CONCHAS", L / 2 + 20, 280, 62, -0.04, k1(t, M.cem + 0.3, 0.35));
  ctx.restore();
}
function pilulaLarga() { // contador do topo
  ctx.save(); ctx.translate(L / 2, 44);
  ctx.shadowColor = "rgba(0,0,0,0.3)"; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
  ctx.fillStyle = "#fffdf6"; ctx.beginPath(); ctx.roundRect(-170, -26, 340, 52, 26); ctx.fill(); ctx.shadowColor = "transparent"; ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke();
  ctx.save(); ctx.translate(-132, -6); iconeConcha(0.42); ctx.restore();
  ctx.fillStyle = "#2b1c12"; ctx.textBaseline = "middle"; ctx.textAlign = "left"; ctx.font = "800 24px sans-serif"; ctx.fillText("CONCHAS", -96, 2);
  ctx.textAlign = "right"; ctx.font = "900 36px sans-serif"; ctx.fillText("100", 146, 3);
  ctx.restore();
}

// ---------- conchas de cada um ----------
const tSai = (i) => M.vinte + 0.05 + Math.floor(i / 5) * 0.07 + (i % 5) * 0.07;
function carteira(t) {
  const c = { P: 0, S: 0, L: 0, C: 0, K: 0 };
  for (let i = 0; i < NP; i++) if (t >= tSai(i) + 0.55) c[ORDEM[i % 5]]++;
  for (let j = 0; j < 10; j++) {
    const a = M.dez + 0.05 + j * 0.07, b = M.mesmas + 0.05 + j * 0.07;
    if (t >= a) c.P--; if (t >= a + 0.45) c.S++; if (t >= b) c.S--; if (t >= b + 0.45) c.L++;
  }
  return c;
}

// ---------- cenas 1.3, 1.4 e o fecho ----------
const S8 = F.c1.ini - 0.12, S9 = F.d1.ini - 0.12, S10 = F.d2.ini - 0.1, S11 = F.d3.ini + 0.3, SF = T.durLongo;
const ARCO = { P: [0.6, 1.4, 0.3], S: [2.15, 0.8, 0.12], L: [3.7, 0.55, 0], C: [5.25, 0.8, -0.12], K: [6.8, 1.4, -0.3] };
const ENTRADA = { P: -3.4, S: -1.0, L: 7.8, C: 9.5, K: 10.5 };
const MESA = V(3.7, 0, 2.6);
const mao = (a, lado = "arm-right") => a.maos[lado].getWorldPosition(V(0, 0, 0));
const voo = (a, b, k, h) => a.clone().lerp(b, k).add(V(0, h * Math.sin(Math.PI * lim(k)), 0));
const FASE = { P: 0, S: 1.1, L: 2.0, C: 0.6, K: 1.7 };

function pose(t) {
  for (let i = 0; i < NP; i++) sumir(pilha, i);
  for (let i = 0; i < NM; i++) sumir(moedas, i);
  for (const a of ATORES) a.g.visible = true;
  construtor.g.visible = false; mesa.visible = false; chama.visible = false; toras.forEach((o) => { o.visible = false; });
  fogueira.visible = true; fogueira.position.set(1.55, 0, 2.15); panela.visible = true; panela.position.set(5.95, 0, -0.2);
  crateSandalias.position.set(1.75, 0, 0.15); parSand.visible = t < S10; parSand.position.set(1.75, 0.74, 0.2); parSand.rotation.set(0, 0, 0); parSand.scale.setScalar(1);
  peE.visible = t < S10; novoE.visible = novoD.visible = t >= S10;
  if (t >= SF) poseF(t); else if (t >= S8) pose2(t); else pose1(t);
  pilha.instanceMatrix.needsUpdate = true; moedas.instanceMatrix.needsUpdate = true;
  if (pilha.instanceColor) pilha.instanceColor.needsUpdate = true;
}

function pose2(t) {
  const emMesa = t < S9, emA = t >= S9 && t < S10, emB = t >= S10 && t < S11, emC = t >= S11;
  for (const a of ATORES) a.g.visible = false;
  oPeixe.visible = false; detalhe.visible = false;
  const lugar = (q, x, z, r) => { const a = ELENCO[q]; a.g.visible = true; a.g.position.set(x, 0, z); a.g.rotation.y = r; };
  let andando = {};
  if (emMesa || emC) {
    mesa.visible = true; mesa.position.copy(MESA);
    for (const q of ORDEM) {
      const [x, z, r] = ARCO[q], k = emMesa ? suave((t - S8) / 2.2) : 1, sentido = Math.sign(x - ENTRADA[q]);
      andando[q] = emMesa && k < 0.985;
      lugar(q, lerp(ENTRADA[q], x, k), z, andando[q] ? lerp(sentido * Math.PI / 2, r, suave((k - 0.8) / 0.2)) : r);
    }
  }
  if (emA) { lugar("P", 1.25, 0.9, 0.75); lugar("S", 2.75, 0.9, -0.75); crateSandalias.position.set(2.0, 0, -0.35); }
  if (emB) { lugar("S", 2.35, 0.9, 0.75); lugar("L", 4.05, 0.9, -0.75); }
  fogueira.visible = emB || emC; fogueira.position.set(emB ? 2.9 : 1.2, 0, emB ? 2.5 : 2.6);
  panela.position.set(5.5, 0, -0.1);
  for (const q of ORDEM) { const a = ELENCO[q]; if (a.g.visible) animar(a, andando[q] || (emMesa && t < S8 + 2.3) ? [[S8, "walk"], [S8 + 2.2, "idle"]] : [[0, "idle"]], t, FASE[q]); }
  for (const a of ATORES) if (a.g.visible) a.g.updateMatrixWorld(true);
  const P = pescador, S = sapateiro, L2 = lenhador, Co = cozinheira;
  const piscaP = piscar(t, 1.2);

  if (emMesa) {
    // conversam enquanto combinam; depois estendem a mão para receber a parte de cada um
    const alvo = V(MESA.x, 1.15, MESA.z - 0.3);
    ORDEM.forEach((q, k) => {
      const a = ELENCO[q];
      if (!andando[q]) { a.osso.head.rotation.y += Math.sin(t * 1.3 + k * 1.9) * 0.22 * (1 - janela(t, M.cem, M.vinte + 2, 0.3)); a.osso.head.rotation.x += 0.05 * Math.sin(t * 2.1 + k); }
      apontar(a, "arm-right", alvo, janela(t, M.vinte + k * 0.07, M.vinte + 2.0, 0.3) * 0.8);
    });
    const maos = Object.fromEntries(ORDEM.map((q) => [q, mao(ELENCO[q])]));
    for (let i = 0; i < NP; i++) {
      const a = alvoPilha[i], alvoP = a.p.clone().add(MESA), t0 = M.cem - 0.2 + i * 0.011 + hash(i + 40) * 0.08, sai = tSai(i), q = ORDEM[i % 5];
      if (t < t0) continue;
      if (t < t0 + 0.8) { const u = (t - t0) / 0.8; colocar(pilha, i, V(alvoP.x + (hash(i) - 0.5) * 0.7 * (1 - u), lerp(6.6, alvoP.y, u * u), alvoP.z + (hash(i + 3) - 0.5) * 0.5 * (1 - u)), a.rx + u * 7, a.ry, a.rz, 1.25); }
      else if (t < sai) colocar(pilha, i, alvoP, a.rx, a.ry, a.rz, 1.25);
      else if (t < sai + 0.55) { const e = suave((t - sai) / 0.55); colocar(pilha, i, voo(alvoP, maos[q], e, 0.9), a.rx + e * 4, a.ry + e * 5, a.rz, lerp(1.25, 0.8, e)); }
    }
    P.face({ fecha: piscaP, surpreso: 0.0 });
  }

  if (emA) {
    const mp = V(2.0, 1.25, 1.55), cx = crateSandalias.position;
    const wPaga = janela(t, M.dez - 0.35, M.dez + 1.0, 0.25);
    apontar(P, "arm-right", mp, wPaga * 0.95); apontar(S, "arm-left", mp, wPaga * 0.95);
    apontar(S, "arm-left", V(cx.x, 0.95, cx.z), janela(t, M.sapatoD - 0.45, M.sapatoD + 0.15, 0.15) * 0.95);
    const wEnt = janela(t, M.sapatoD + 0.2, M.sapatoD + 0.75, 0.15);
    apontar(S, "arm-left", mp, wEnt * 0.95); apontar(P, "arm-right", mp, wEnt * 0.95);
    apontar(P, "arm-right", V(1.1, 2.4, 2.0), suave((t - (M.sapatoD + 0.7)) / 0.3) * 0.95);
    const maoP = mao(P, "arm-right"), maoS = mao(S, "arm-left");
    for (let j = 0; j < 10; j++) { const k = (t - (M.dez + 0.05 + j * 0.07)) / 0.45; if (k > 0 && k < 1) colocar(moedas, j, voo(maoP, maoS, suave(k), 0.3), k * 6, k * 4, 0, 1.7); }
    const pe0 = V(cx.x, 0.74, cx.z + 0.05), uA = suave((t - (M.sapatoD - 0.3)) / 0.4), uB = suave((t - (M.sapatoD + 0.3)) / 0.4);
    parSand.position.copy(pe0.clone().lerp(maoS, uA).lerp(maoP, uB).add(V(0, 0.25 * Math.sin(Math.PI * uA) * (1 - uB) + 0.25 * Math.sin(Math.PI * uB) + 0.06 * uB, 0)));
    parSand.rotation.set(0, uB * 1.2, 0); parSand.scale.setScalar(1 + 0.9 * uA);
    P.face({ fecha: piscaP, abre: janela(t, M.sapatoD + 0.6, S10, 0.2) * 0.4, surpreso: janela(t, M.sapatoD + 0.6, S10, 0.2) * 0.4 });
  }

  if (emB) {
    const mp = V(3.2, 1.25, 1.55);
    const w = janela(t, M.mesmas - 0.35, M.mesmas + 1.0, 0.25);
    apontar(S, "arm-right", mp, w * 0.95); apontar(L2, "arm-left", mp, w * 0.95);
    const wEnt = janela(t, M.comprar - 0.1, M.comprar + 0.75, 0.15);
    apontar(L2, "arm-left", mp, wEnt * 0.95); apontar(S, "arm-right", mp, wEnt * 0.95);
    const fogo = fogueira.position.clone().add(V(0, 0.45, 0));
    apontar(S, "arm-right", fogo, janela(t, M.lenha + 0.1, M.lenha + 0.7, 0.15) * 0.9);
    const maoS = mao(S, "arm-right"), maoL = mao(L2, "arm-left");
    for (let j = 0; j < 10; j++) { const k = (t - (M.mesmas + 0.05 + j * 0.07)) / 0.45; if (k > 0 && k < 1) colocar(moedas, 10 + j, voo(maoS, maoL, suave(k), 0.3), k * 6, k * 4, 0, 1.7); }
    toras.forEach((o, j) => {
      const t1 = M.comprar + 0.05 + j * 0.12, t2 = M.lenha + 0.2 + j * 0.1, u1 = suave((t - t1) / 0.4), u2 = suave((t - t2) / 0.4);
      o.visible = t > t1 && u2 < 1;
      if (o.visible) { o.position.copy(voo(maoL, maoS, u1, 0.25)).lerp(fogo.clone().add(V((j - 1) * 0.08, 0, 0)), u2).add(V(0, 0.4 * Math.sin(Math.PI * u2), 0)); o.rotation.set(0, u1 * 1.5 + u2 * 3, Math.PI / 2 + u2 * 2); }
    });
    L2.face({ triste: t < M.mesmas + 0.6 ? 0.4 : 0, fecha: piscar(t, 0.4) });
  }

  if (emC) {
    const mexe = V(panela.position.x + Math.cos(t * 3.4) * 0.2, 0.95, panela.position.z + Math.sin(t * 3.4) * 0.2);
    apontar(Co, "arm-right", mexe, 0.9);
    colher.position.set(mexe.x - panela.position.x, 0.82, mexe.z - panela.position.z); colher.rotation.set(Math.sin(t * 3.4) * 0.25, 0, -Math.cos(t * 3.4) * 0.25);
    const e = mola(lim((t - S11 - 0.05) / 0.45)); chama.visible = t > S11 + 0.05; chama.scale.setScalar(e);
    chama.children.forEach((m, i) => { m.scale.y = 1 + 0.14 * Math.sin(t * 17 + i * 2.3); m.scale.x = m.scale.z = 1 + 0.07 * Math.sin(t * 13 + i); });
    P.face({ fecha: piscaP }); L2.face({ fecha: piscar(t, 0.4) });
  }
  vapor.forEach((m, i) => { const u = (t * 0.45 + i / vapor.length) % 1; m.position.set(Math.sin(u * 7 + i) * 0.14, 0.75 + u * 1.2, Math.cos(i * 3) * 0.14); m.scale.setScalar(0.5 + u * 1.3); m.material.opacity = 0.5 * (1 - u) * suave(u * 6); });
  if (!emC) { colher.position.set(0, 0.85, 0); colher.rotation.set(0, 0, 0); }
}

function poseF(t) {
  const u = t - SF, P = pescador;
  for (const a of ATORES) a.g.visible = false;
  P.g.visible = true; oPeixe.visible = false; detalhe.visible = false;
  P.g.position.set(-3.2, 0, 1.0); P.g.rotation.y = 0.12;
  animar(P, [[0, "idle"]], t, 0.4);
  P.osso["leg-left"].rotation.x -= Math.max(0, Math.sin(u * 9)) * 0.35 * (u < 1.9 ? 1 : 0) * (1 - suave((u - 1.5) / 0.4));
  P.g.updateMatrixWorld(true);
  const bocaP = T.boca[Math.min(T.boca.length - 1, Math.round(t * FPS))] ?? 0, gesto = Math.sin(t * 7) * 0.5 * bocaP;
  apontar(P, "arm-right", frente(P, -0.55, 0.8, 0.6), 0.5);
  apontar(P, "arm-left", frente(P, 1.0, 1.15 + gesto * 0.3, 0.6), 0.6 * bocaP);
  apontar(P, "arm-right", V(-2.4, 1.95, 7.0), janela(t, M.segue - 0.1, T.dur, 0.2) * 0.95);
  P.osso.head.rotation.x += -0.05 * bocaP - 0.25 * janela(t, M.choveram - 0.3, M.conchas + 0.9, 0.3);
  P.osso.head.rotation.z += Math.sin(t * 3.1) * 0.04;
  P.face({ abre: bocaP, surpreso: janela(t, M.choveram - 0.2, M.conchas + 0.9, 0.25) * 0.6, fecha: piscar(t, 1.2) });
  for (let i = 0; i < NP; i++) {
    const t0 = M.choveram - 0.35 + i * 0.045, x0 = -9 + hash(i + 50) * 9.8, perto = Math.abs(x0 + 3.2) < 0.9;
    const z0 = perto ? -1.2 + hash(i + 60) * 0.8 : -1.5 + hash(i + 60) * 3.4, tau = t - t0;
    if (tau < 0) continue;
    const y1 = 0.09, giro = hash(i + 70) * 6.28;
    if (tau < 0.9) colocar(pilha, i, V(x0, lerp(6.8, y1, (tau / 0.9) ** 2), z0), tau * 5 * (1 - tau / 0.9), giro, tau * 4 * (1 - tau / 0.9), 1.3);
    else { const b = tau - 0.9; colocar(pilha, i, V(x0, y1 + 0.18 * Math.abs(Math.sin(Math.PI * b / 0.35)) * Math.exp(-b * 5), z0), 0, giro, 0, 1.3); }
  }
}

function enquadrar(t) {
  if (t < S8) return enquadrar1(t);
  if (t < S9) { const k = suave((t - S8) / (S9 - S8)); camera(mist([3.75, 4.7, 12.6], [3.75, 4.1, 11.2], k), mist([3.75, 0.95, 1.7], [3.75, 1.0, 1.5], k)); }
  else if (t < S10) { const k = suave((t - S9) / (S10 - S9)); camera(mist([2.0, 2.3, 9.4], [2.0, 2.2, 8.7], k), [2.0, 1.2, 0.9]); }
  else if (t < S11) { const k = suave((t - S10) / (S11 - S10)); camera(mist([3.4, 2.3, 9.6], [3.2, 2.2, 8.8], k), [3.2, 1.2, 0.9]); }
  else if (t < SF) { const k = suave((t - S11) / (SF - S11)); camera(mist([3.7, 3.3, 10.2], [3.7, 3.9, 12.6], k), [3.7, 1.3, 1.0]); }
  else {
    const u = t - SF, k = suave((u - 0.15) / 1.3);
    if (u < 1.45) camera(mist([-3.15, 0.55, 4.8], [-2.2, 2.0, 7.3], k), mist([-3.3, 0.3, 1.0], [-3.28, 1.27, 1.0], k));
    else { const q = suave((u - 1.45) / 6); camera(mist([-2.2, 2.0, 7.3], [-2.5, 1.9, 6.6], q), mist([-3.28, 1.27, 1.0], [-3.3, 1.4, 1.0], q)); }
  }
}

function enfeites2(t) {
  if (t >= SF) return;
  const c = carteira(t);
  if (t >= M.cem + 0.15 && t < M.vinte + 0.9) rotuloCem(t);
  if (t >= M.vinte + 0.45) pilula();
  const sobre = (q, dy = 0.34) => acima(ELENCO[q], q === "P" ? dy + 0.1 : dy);
  if (t < S9) ORDEM.forEach((q, k) => badge(sobre(q), c[q], k1(t, M.vinte + 0.6 + k * 0.07, 0.3)));
  else if (t < S10) {
    badge(sobre("P"), c.P, 1); badge(sobre("S"), c.S, 1);
    const [mx, my] = tela(V(2.0, 3.35, 1.0)); balao([mx, my], "sandalia", k1(t, M.dez - 0.15), 62, "10 CONCHAS");
  } else if (t < S11) { badge(sobre("S"), c.S, 1); badge(sobre("L"), c.L, 1); }
  else giro(t, c);
}

function giro(t, c) { // a ilha gira: as mesmas conchas passam de mão em mão e voltam
  const nos = ["P", "S", "L", "C"].map((q) => { const [x, y] = acima(ELENCO[q], 0.5); return [x, Math.max(76, y - 40)]; });
  ORDEM.forEach((q, k) => { if (q === "K") badge(acima(ELENCO.K, 0.34), c.K, k1(t, S11 + 0.1, 0.3)); });
  nos.forEach((n, i) => badge(n, c[ORDEM[i]], k1(t, S11 + 0.1 + i * 0.12, 0.3)));
  const curto = (a, b) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), f = 62 / d; return [[a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f], [b[0] - (b[0] - a[0]) * f, b[1] - (b[1] - a[1]) * f]]; };
  const trechos = [0, 1, 2].map((i) => curto(nos[i], nos[i + 1]));
  trechos.forEach(([a, b], i) => seta(a, b, k1(t, S11 + 0.5 + i * 0.35, 0.4)));
  const ctl = [(nos[0][0] + nos[3][0]) / 2, Math.min(nos[0][1], nos[3][1]) - 170], ini = [nos[3][0] + 20, nos[3][1] - 30], fim = [nos[0][0] - 20, nos[0][1] - 30];
  const bez = (u) => [(1 - u) ** 2 * ini[0] + 2 * (1 - u) * u * ctl[0] + u * u * fim[0], (1 - u) ** 2 * ini[1] + 2 * (1 - u) * u * ctl[1] + u * u * fim[1]];
  const kA = k1(t, S11 + 1.55, 0.5);
  if (kA > 0) {
    ctx.save(); ctx.lineCap = "round"; ctx.lineJoin = "round";
    for (const [cor, w] of [["#2b1c12", 13], ["#ffd23f", 7]]) { ctx.strokeStyle = cor; ctx.lineWidth = w; ctx.setLineDash([14, 14]); ctx.beginPath(); for (let i = 0; i <= 40 * kA; i++) { const [x, y] = bez(i / 40); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); ctx.setLineDash([]); }
    const [x, y] = bez(kA), [x0, y0] = bez(Math.max(0, kA - 0.03)), a = Math.atan2(y - y0, x - x0);
    for (const [cor, w] of [["#2b1c12", 13], ["#ffd23f", 7]]) { ctx.strokeStyle = cor; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x - 22 * Math.cos(a - 0.55), y - 22 * Math.sin(a - 0.55)); ctx.lineTo(x, y); ctx.lineTo(x - 22 * Math.cos(a + 0.55), y - 22 * Math.sin(a + 0.55)); ctx.stroke(); }
    ctx.restore();
  }
  if (t > S11 + 2.0) {
    const pts = [], seg = [...trechos.map(([a, b]) => [a, b]), [ini, fim]], N = 30;
    seg.forEach(([a, b], i) => { for (let j = 0; j < N; j++) { const u = j / N; pts.push(i === 3 ? bez(u) : [lerp(a[0], b[0], u), lerp(a[1], b[1], u)]); } });
    for (let i = 0; i < 8; i++) { const s = (((t - S11) * 0.3 + i / 8) % 1) * pts.length, p = pts[Math.floor(s) % pts.length]; ctx.save(); ctx.translate(p[0], p[1] - 4); iconeConcha(0.4 * mola(k1(t, S11 + 2.0 + i * 0.05, 0.3))); ctx.restore(); }
  }
}
function mundo(t) {
  const u = t >= F.n6.ini - 0.05 ? F.n6.ini - 0.05 + Math.max(0, t - F.n6.fim - 0.3) : t;
  const p = gm.attributes.position.array;
  for (let i = 0; i < p.length; i += 3) p[i + 2] = Math.sin(marBase[i] * 0.55 + u * 1.6) * 0.09 + Math.cos(marBase[i + 1] * 0.7 + u * 1.2) * 0.08;
  gm.attributes.position.needsUpdate = true; gm.computeVertexNormals();
  espuma.scale.setScalar(1 + Math.sin(u * 1.5) * 0.012);
  palmas.forEach((g, i) => { g.rotation.z = Math.sin(u * 1.3 + i * 1.7) * 0.025; });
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
  ctx.strokeText("história de ficção · ilha imaginária", SX, 932); ctx.fillText("história de ficção · ilha imaginária", SX, 932); ctx.restore();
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
function pilula() { ctx.save(); ctx.translate(SX - L / 2, 192); pilulaLarga(); ctx.restore(); }
const PULAR = ["n6"];
function VC(t) {
  if (t >= SF) return { k: 0.6 };
  if (t < S1) return entre(t, ...insere) ? { k: 0.75, dy: 0.0 } : { k: 0.6 };
  if (t < S3) return { k: 0.72 };
  if (t < S4) return { k: 0.76 };
  if (t < S5) return { k: 0.72 };
  if (t < S6) return { k: 0.64 };
  if (t < S8) return { k: 0.92, d: 1.12, dy: -0.1 };
  if (t < S9) return { k: 0.86, d: 1.05 };
  if (t < S10) return { k: 0.76 };
  if (t < S11) return { k: 0.72 };
  return { k: 0.9, d: 1.12 };
}
window.total = Math.round(T.dur * FPS);
window.renderFrame = (f) => {
  const t = f / FPS; TQ = t;
  pose(t); mundo(t); enquadrar(t);
  gl.render(cena, cam);
  const cinza = suave((t - S7) / 0.15) * (1 - 0.65 * suave((t - F.n6.fim - 0.3) / 0.9)) * (1 - suave((t - F.n6.fim - 0.9) / 1.0));
  ctx.filter = cinza > 0.01 ? `saturate(${1 - 0.8 * cinza}) brightness(${1 - 0.12 * cinza})` : "none";
  ctx.drawImage(gl.domElement, 0, 0); ctx.filter = "none";
  ctx.save(); ctx.scale(PX, PX);
  if (t < S8) enfeites(t); else enfeites2(t);
  legenda(t);
  ctx.restore();
  return out.toDataURL("image/jpeg", 0.92);
};
window.pronto = true;
