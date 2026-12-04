// "O banco criou dinheiro. E o pão?": Short low-poly com contador (storyboard.md).
// Toda ação fica presa a uma palavra de tempos-final.json. window.renderFrame(f) não usa relógio:
// o mundo é função de um tempo tau, e o rebobinar é só rodar tau ao contrário.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const L = 1080, A = 1920, FPS = 30;
const rad = (g) => (g * Math.PI) / 180;
const lim = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, k) => a + (b - a) * k;
const suave = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const voltar = (k) => 1 + 2.70158 * Math.pow(k - 1, 3) + 1.70158 * Math.pow(k - 1, 2);
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g, "");
const pulso = (t, t0, d) => (t >= t0 && t < t0 + d ? Math.sin(Math.PI * (t - t0) / d) : 0);

const mat = (cor, extra = {}) => new THREE.MeshLambertMaterial({ color: cor, ...extra });
function malha(geo, cor, x = 0, y = 0, z = 0, pai = null, extra = {}) {
  const m = new THREE.Mesh(geo, mat(cor, extra));
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true;
  if (pai) pai.add(m);
  return m;
}
const caixa = (w, h, d, cor, x = 0, y = 0, z = 0, pai = null) => malha(new THREE.BoxGeometry(w, h, d), cor, x, y, z, pai);
const cil = (r1, r2, h, cor, x, y, z, pai, lados = 10) => malha(new THREE.CylinderGeometry(r1, r2, h, lados), cor, x, y, z, pai);

// junta as peças paradas de um grupo em uma malha por cor: menos chamadas de desenho no render por CPU
function achatar(raiz) {
  raiz.updateMatrixWorld(true);
  const volta = raiz.matrixWorld.clone().invert(), porCor = new Map();
  raiz.traverse((n) => {
    if (!n.isMesh) return;
    const geo = n.geometry.index ? n.geometry.toNonIndexed() : n.geometry.clone();
    geo.applyMatrix4(volta.clone().multiply(n.matrixWorld)); geo.clearGroups();
    const chave = `${n.material.color.getHexString()}|${n.material.flatShading}`;
    if (!porCor.has(chave)) porCor.set(chave, { material: n.material, geos: [] });
    porCor.get(chave).geos.push(geo);
  });
  raiz.clear();
  for (const { material, geos } of porCor.values()) {
    const m = new THREE.Mesh(mergeGeometries(geos), material); m.castShadow = m.receiveShadow = true; raiz.add(m);
  }
  return raiz;
}

// lugares fixos da vila
const BANCA = [-9.2, 0.75];
const BAUS = [[-12.1, 3.5], [-10.7, 4.1], [-9.3, 4.6]];
const FORNO = [5.6, 0.5];
const PIVO = [-3, -1.7, -1.5];
const paoX = (i) => -1.9 + (i % 5) * 0.95;
const paoZ = (i, mesa) => (mesa === 0 ? 1.65 : 3.95) + (i < 5 ? 0 : 0.8);
const PAO_Y = [1.1, 0.86];

async function iniciar() {
  const fonte = new FontFace("Cena", "url(./fonte.woff2)", { weight: "100 900" });
  document.fonts.add(await fonte.load());
  const tempos = await (await fetch("./tempos-final.json")).json();
  const DUR = tempos.total_ms / 1000;
  const IN = (n) => tempos.cenas[n - 1].inicio / 1000;
  const FIM = (n) => tempos.cenas[n - 1].fim / 1000;
  const T = (n, palavra, k = 0) => {
    const achadas = tempos.cenas[n - 1].palavras.filter((p) => norm(p.text) === norm(palavra));
    if (!achadas[k]) throw new Error(`palavra ${palavra} (${k}) não existe na cena ${n}`);
    return achadas[k].start_ms / 1000;
  };

  // marcos do roteiro
  const tTampa = 0.3, tAbre = 0.4; // carimbo cobre a lente e abre em moedas
  const tVinte = T(3, "vinte"), tAnota = T(3, "anota"), tNinguem = T(3, "ninguém");
  const tFesta = T(4, "festa"), tDuas = T(4, "duas");
  const tGelo = FIM(4), tRebo = IN(5), tFim = T(5, "Se") - 0.07; // fim do rebobinar
  const tVolta = tVinte + 0.3; // até onde o tempo volta
  const tTij0 = tFim + 0.2, tFogo = T(5, "forno") + 0.35, tPaoNovo = T(5, "assa"), tSegura = T(5, "segura");
  const tDolly0 = T(4, "pão") - 0.05, tDolly1 = tDuas + 0.2;
  const tempoMundo = (t) => (t < tGelo ? t : t < tRebo ? tGelo : t < tFim ? lerp(tGelo, tVolta, suave(lim((t - tRebo) / (tFim - tRebo)))) : t);

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(L, A);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const ceu = document.createElement("canvas"); ceu.width = 4; ceu.height = 512;
  const g = ceu.getContext("2d"); const grad = g.createLinearGradient(0, 0, 0, 512);
  grad.addColorStop(0, "#3f8fe8"); grad.addColorStop(0.4, "#bfe3ff"); grad.addColorStop(1, "#d9f0ff");
  g.fillStyle = grad; g.fillRect(0, 0, 4, 512);
  const texCeu = new THREE.CanvasTexture(ceu); texCeu.colorSpace = THREE.SRGBColorSpace;
  const noite = new THREE.Color("#0b0e1c");
  scene.fog = new THREE.Fog("#cfe9f7", 34, 85);

  const camera = new THREE.PerspectiveCamera(40, L / A, 0.1, 400);
  const sol = new THREE.DirectionalLight("#fff6e6", 2.25);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
  sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  const hemi = new THREE.HemisphereLight("#ffffff", "#d3d8c6", 1.85);
  scene.add(sol, sol.target, hemi);

  // a vila é uma ilha que depois balança; o resto do chão (fora) cai na cena 6
  const ilha = new THREE.Group(); ilha.position.set(...PIVO); scene.add(ilha);
  const vila = new THREE.Group(); vila.position.set(-PIVO[0], -PIVO[1], -PIVO[2]); ilha.add(vila);
  const fora = new THREE.Group(); scene.add(fora);
  caixa(27, 0.2, 23, "#6fc23f", -3, -0.16, -1.5, vila); caixa(27, 1.45, 23, "#8a5a30", -3, -0.98, -1.5, vila);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), mat("#6fc23f"));
  chao.rotation.x = -Math.PI / 2; chao.position.y = -0.012; chao.receiveShadow = true; fora.add(chao);
  const pivo = malha(new THREE.ConeGeometry(5.2, 11, 4), "#8a7762", PIVO[0], PIVO[1] - 5.55, 6.5, scene, { flatShading: true });
  const trilha = (x, z, w, d, k = 0) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat("#b9834c"));
    m.rotation.x = -Math.PI / 2; m.position.set(x, 0.004 + k * 0.002, z); m.receiveShadow = true; vila.add(m);
  };
  trilha(-4.4, 7.4, 19, 1.5); trilha(-9.2, 5.4, 1.4, 4, 1); trilha(0, 6.2, 1.4, 2.4, 2); trilha(5.6, 4.8, 1.3, 5, 3);

  const arvore = (x, z, s, pai) => {
    const a = new THREE.Group();
    cil(0.16, 0.2, 0.8, "#5a3417", 0, 0.4, 0, a, 6);
    [[1.0, 1.4, 1.35], [0.8, 1.2, 2.05], [0.55, 1.0, 2.7]].forEach(([r, h, y]) => malha(new THREE.ConeGeometry(r, h, 7), "#23700f", 0, y, 0, a, { flatShading: true }));
    achatar(a); a.position.set(x, 0, z); a.scale.setScalar(s); pai.add(a);
  };
  [[-15.2, -11], [-11, -11.6], [-8.2, -10], [-1, -11.3], [1.6, -9.4], [8.6, -10.6], [9, -1.2], [-15.2, -2.6], [-15.3, 5], [9.2, 2.8], [-15, -8.4], [8, -7.6]]
    .forEach(([x, z], i) => arvore(x, z, 0.85 + hash(i) * 0.45, vila));
  [[-21, -6], [-23, 6], [16, -8], [15, 5], [-12, -20], [-4, -23], [5, -19], [13, -22], [-22, -18], [19, 16], [-20, 17], [-8, -30], [8, -32], [24, -2]]
    .forEach(([x, z], i) => arvore(x, z, 1 + hash(i + 40) * 0.6, fora));
  [[-42, -74, 14], [6, -86, 18], [48, -70, 13], [-70, -34, 12], [72, -30, 15]].forEach(([x, z, r]) => {
    const m = malha(new THREE.IcosahedronGeometry(r, 0), "#4fa534", x, -r * 0.35, z, fora, { flatShading: true }); m.scale.y = 0.62;
  });

  const telhado = (larg, fundo, y, altura, cor, pai) => {
    const perfil = new THREE.Shape([new THREE.Vector2(-fundo / 2, 0), new THREE.Vector2(fundo / 2, 0), new THREE.Vector2(0, altura)]);
    const geo = new THREE.ExtrudeGeometry(perfil, { depth: larg, bevelEnabled: false });
    geo.rotateY(Math.PI / 2); geo.translate(-larg / 2, y, 0);
    return malha(geo, cor, 0, 0, 0, pai, { flatShading: true });
  };
  const placa = (texto, w, h, fundo, cor) => {
    const t = document.createElement("canvas"); t.width = 768; t.height = Math.round(768 * h / w);
    const p = t.getContext("2d"); p.fillStyle = fundo; p.fillRect(0, 0, t.width, t.height);
    p.fillStyle = cor; p.font = `900 ${t.height * 0.68}px Cena`; p.textAlign = "center"; p.textBaseline = "middle"; p.fillText(texto, t.width / 2, t.height * 0.54);
    const tex = new THREE.CanvasTexture(t); tex.colorSpace = THREE.SRGBColorSpace;
    return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: tex }));
  };

  const casas = [];
  const casa = (x, z, parede, telha, giro = 0) => {
    const raiz = new THREE.Group(), fixo = new THREE.Group();
    caixa(3.6, 2.4, 2.8, parede, 0, 1.2, 0, fixo); telhado(4, 3.4, 2.4, 1.4, telha, fixo);
    caixa(0.75, 1.35, 0.08, "#6b3d18", 0, 0.68, 1.43, fixo); caixa(0.45, 1.1, 0.45, "#a9452f", 1.1, 3.35, -0.2, fixo);
    for (const wx of [-1.1, 1.1]) caixa(0.85, 0.85, 0.06, "#fffaf0", wx, 1.35, 1.42, fixo);
    raiz.add(achatar(fixo));
    const vidro = mat("#6cc4ee");
    for (const wx of [-1.1, 1.1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.66, 0.05), vidro); m.position.set(wx, 1.35, 1.47); raiz.add(m); }
    raiz.position.set(x, 0, z); raiz.rotation.y = rad(giro); vila.add(raiz); casas.push({ vidro, dist: Math.hypot(x - FORNO[0], z - FORNO[1]) });
  };
  casa(-13.4, -6.4, "#e6c9a8", "#8a3b2e", 20); casa(-5.2, -7.8, "#d9e0c4", "#4a5568"); casa(4.6, -7.4, "#efd3c0", "#356b57", -8);
  casa(8.0, -4.4, "#d6dce8", "#8a3b2e", -35); casa(-14.3, 0.9, "#ecdcb8", "#2c5078", 50);

  // banco
  const banco = new THREE.Group();
  caixa(6.8, 0.3, 4, "#c9c4b8", 0, 0.15, 0, banco); caixa(6.4, 0.2, 0.5, "#b5afa2", 0, 0.1, 2.2, banco);
  caixa(6, 3.4, 3, "#e9e1cd", 0, 2.0, -0.4, banco); caixa(1.3, 2.2, 0.08, "#3b2a1c", 0, 1.4, 1.13, banco);
  for (const x of [-2.6, -1.35, 1.35, 2.6]) { cil(0.24, 0.28, 3.1, "#fffaf0", x, 1.85, 1.45, banco); caixa(0.7, 0.16, 0.7, "#fffaf0", x, 3.42, 1.45, banco); }
  caixa(6.8, 0.75, 3.8, "#d8cfb8", 0, 3.88, 0, banco); telhado(6.8, 3.8, 4.25, 1.25, "#2f4f6f", banco);
  achatar(banco); const placaBanco = placa("BANCO", 3.4, 0.62, "#123a5c", "#ffd60a"); placaBanco.position.set(0, 3.88, 1.93); banco.add(placaBanco);
  banco.position.set(-10.2, 0, -3.4); vila.add(banco);

  // padaria
  const padaria = new THREE.Group();
  caixa(6, 3.2, 3, "#f2d3a0", 0, 1.6, 0, padaria); telhado(6.4, 3.6, 3.2, 1.5, "#a9452f", padaria);
  caixa(1.1, 1.9, 0.08, "#6b3d18", -1.9, 0.95, 1.53, padaria); caixa(2.8, 1.3, 0.08, "#fffaf0", 0.8, 1.45, 1.52, padaria); caixa(2.55, 1.1, 0.06, "#7ec8e8", 0.8, 1.45, 1.56, padaria);
  for (let i = 0; i < 12; i++) { const f = caixa(0.5, 0.1, 1.0, i % 2 ? "#fffaf0" : "#d4452f", -2.75 + i * 0.5, 2.38, 1.9, padaria); f.rotation.x = rad(24); }
  achatar(padaria); const placaPao = placa("PADARIA", 3.6, 0.6, "#7a3b14", "#fff3d6"); placaPao.position.set(0, 2.9, 1.53); padaria.add(placaPao);
  padaria.position.set(-0.2, 0, -3.8); vila.add(padaria);

  // mesas e pães
  const mesa = (z, y) => {
    const m = new THREE.Group(); caixa(5.2, 0.12, 1.75, "#a8692f", 0, y - 0.06, 0, m); caixa(5.05, 0.05, 1.6, "#f4efe2", 0, y + 0.01, 0, m);
    for (const x of [-2.4, 2.4]) for (const dz of [-0.7, 0.7]) caixa(0.16, y - 0.1, 0.16, "#6b3d18", x, (y - 0.1) / 2, dz, m);
    achatar(m); m.position.set(0, 0, z); vila.add(m); return m;
  };
  mesa(2.05, 0.9); const mesa2 = mesa(4.35, 0.66);
  const molde = new THREE.Group();
  { const c = malha(new THREE.SphereGeometry(0.34, 12, 8), "#cf8836", 0, 0, 0, molde, { flatShading: true }); c.scale.set(1.15, 0.62, 0.82);
    for (const x of [-0.18, 0, 0.18]) { const s = caixa(0.06, 0.04, 0.34, "#f6d795", x, 0.2 - Math.abs(x) * 0.18, 0, molde); s.rotation.y = 0.5; } }
  achatar(molde);
  const paes = [0, 1].flatMap((m) => Array.from({ length: 10 }, (_, i) => { const p = molde.clone(); vila.add(p); return { p, m, i }; }));

  // balcão do banco: mesa, caderneta, carimbo
  const balcao = new THREE.Group();
  caixa(4.4, 0.14, 1.5, "#7a4a24", 0, 0.97, 0, balcao); caixa(4.2, 0.85, 0.1, "#5f3719", 0, 0.46, 0.6, balcao);
  for (const x of [-2.05, 2.05]) caixa(0.14, 0.9, 1.3, "#5f3719", x, 0.45, 0, balcao);
  achatar(balcao); balcao.position.set(-9.2, 0, 2.0); vila.add(balcao);
  const caderneta = new THREE.Group();
  caixa(1.0, 0.03, 0.78, "#7a1f1f", 0, 0, 0, caderneta);
  for (const x of [-0.24, 0.24]) { caixa(0.45, 0.03, 0.7, "#fdf6df", x, 0.03, 0, caderneta); for (let i = 0; i < 4; i++) caixa(0.32, 0.006, 0.025, "#8a7f6a", x, 0.05, -0.22 + i * 0.14, caderneta); }
  achatar(caderneta); caderneta.position.set(-8.45, 1.06, 1.72); caderneta.rotation.y = -0.15; vila.add(caderneta);
  const carimbo = new THREE.Group();
  caixa(0.72, 0.09, 0.52, "#c0392b", 0, 0.045, 0, carimbo); caixa(0.8, 0.26, 0.6, "#5a3418", 0, 0.22, 0, carimbo);
  cil(0.1, 0.13, 0.42, "#3b2210", 0, 0.56, 0, carimbo); malha(new THREE.SphereGeometry(0.22, 12, 10), "#d9a521", 0, 0.86, 0, carimbo);
  achatar(carimbo); vila.add(carimbo);

  caixa(1.5, 0.55, 1.0, "#5f3719", BANCA[0], 0.27, BANCA[1], vila); // degrau do banqueiro

  // baús: as contas dos vizinhos
  BAUS.forEach(([x, z]) => {
    const b = new THREE.Group(); caixa(0.95, 0.08, 0.7, "#6b3d18", 0, 0.04, 0, b);
    for (const dz of [-0.32, 0.32]) caixa(0.95, 0.36, 0.07, "#8a5322", 0, 0.24, dz, b);
    for (const dx of [-0.45, 0.45]) caixa(0.07, 0.36, 0.7, "#8a5322", dx, 0.24, 0, b);
    for (const dx of [-0.28, 0.28]) caixa(0.09, 0.4, 0.74, "#d9a521", dx, 0.22, 0, b);
    const tampa = caixa(0.95, 0.12, 0.7, "#8a5322", 0, 0.72, -0.5, b); tampa.rotation.x = rad(-68);
    achatar(b); b.position.set(x, 0, z); vila.add(b);
  });

  // moedas
  const geoMoeda = new THREE.CylinderGeometry(0.2, 0.2, 0.07, 20), geoMiolo = new THREE.CylinderGeometry(0.125, 0.125, 0.082, 20);
  const matOuro = mat("#ffc524", { emissive: "#5a3a00" }), matMiolo = mat("#e39a0c", { emissive: "#3a2400" });
  const novaMoeda = () => {
    const m = new THREE.Group(); const a = new THREE.Mesh(geoMoeda, matOuro); a.castShadow = true; m.add(a, new THREE.Mesh(geoMiolo, matMiolo)); vila.add(m); return m;
  };
  // cada moeda: pouso inicial e uma lista de voos {de, ate, para, rx, arco}
  const pilha = (x0, i) => [x0 + Math.floor(i / 5) * 0.44, 1.075 + (i % 5) * 0.076, 2.52];
  const noPao = (i, m, dx = 0, y = 0.46) => [paoX(i) + dx, PAO_Y[m] + y, paoZ(i, m)];
  const noBau = (i) => [BAUS[i % 3][0] + (i % 2 ? 0.14 : -0.14), 0.3 + Math.floor(i / 3) * 0.085, BAUS[i % 3][1]];
  const sob = [-9.2, 1.1, 2.15]; // debaixo do carimbo
  const peloForno = (j) => [FORNO[0] - 2.2 + (j % 5) * 0.34, 0.06 + Math.floor(j / 5) * 0.08, FORNO[1] + 2.0];
  const moedas = [];
  for (let i = 0; i < 10; i++) { // as dez que a vila já tinha
    const passoCada = (T(2, "moeda") - T(2, "Cada")) / 10;
    moedas.push({
      de: pilha(-10.3, i), nasce: () => true,
      voos: [
        { de: T(2, "A") - 0.35 + i * 0.045, ate: T(2, "moedas") + i * 0.035, para: [paoX(i), 2.3 + (i < 5 ? 0.55 : 0), 2.05], rx: 90, arco: 2.2 },
        { de: T(2, "Cada") + i * passoCada, ate: T(2, "Cada") + i * passoCada + 0.24, para: noPao(i, 0), rx: 65, arco: 0.3 },
        { de: T(3, "Você") + 0.9 + i * 0.05, ate: T(3, "dez") + 0.7 + i * 0.05, para: noBau(i), rx: 0, arco: 3.2 },
        { de: T(4, "vinte") + i * 0.05, ate: T(4, "atrás") + i * 0.07, para: noPao(i, 0, -0.17, 0.52), rx: 75, arco: 2.6 },
      ],
      forno: [{ de: T(5, "Mais") + i * 0.06, ate: T(5, "Mais") + 0.7 + i * 0.09, para: noPao(i, 0), rx: 65, arco: 2.6 }],
    });
  }
  for (let j = 0; j < 10; j++) { // as dez do empréstimo
    const some = IN(2) + 0.45, volta2 = T(3, "tem") + j * 0.03;
    moedas.push({
      de: sob, nasce: (tau) => (tau >= tAbre + j * 0.03 && tau < some) || tau >= volta2,
      voos: [
        { de: tAbre + j * 0.03, ate: 0.85 + j * 0.1, para: pilha(-8.55, j), rx: 0, arco: 1.3 },
        { de: IN(2) + j * 0.012, ate: IN(2) + 0.32 + j * 0.012, para: sob, rx: 0, arco: 1.0 },
        { de: some + 0.1, ate: some + 0.11, para: [-8.45, 1.15, 1.72], rx: 0, arco: 0 },
        { de: volta2, ate: volta2 + 0.22, para: pilha(-8.55, j), rx: 0, arco: 1.2 },
        { de: T(4, "vinte") + 0.1 + j * 0.05, ate: T(4, "atrás") + 0.2 + j * 0.07, para: noPao(j, 0, 0.17, 0.62), rx: 75, arco: 3.0 },
      ],
      forno: [
        { de: tFim + 0.15 + j * 0.04, ate: tFim + 0.95 + j * 0.05, para: peloForno(j), rx: 0, arco: 3.5 },
        { de: T(5, "Mais") + 0.5 + j * 0.06, ate: T(5, "Mais") + 1.2 + j * 0.09, para: noPao(j, 1), rx: 65, arco: 2.0 },
      ],
    });
  }
  moedas.forEach((m) => { m.obj = novaMoeda(); });
  const estado = (m, tau, voos, de, rx0) => {
    let p = de, rx = rx0;
    for (const v of voos) {
      if (tau < v.de) break;
      const k = lim((tau - v.de) / (v.ate - v.de)), s = suave(k);
      const q = [lerp(p[0], v.para[0], s), lerp(p[1], v.para[1], s) + v.arco * Math.sin(Math.PI * k), lerp(p[2], v.para[2], s)];
      const r = lerp(rx, v.rx, s) + (k < 1 ? 360 * s * (v.arco > 0.5 ? 1 : 0) : 0);
      if (k < 1) return { p: q, rx: r };
      p = v.para; rx = v.rx;
    }
    return { p, rx };
  };
  const moverMoedas = (tau) => moedas.forEach((m) => {
    let s;
    if (tau >= tFim) { const base = estado(m, tVolta, m.voos, m.de, 0); s = estado(m, tau, m.forno, base.p, base.rx); }
    else s = estado(m, tau, m.voos, m.de, 0);
    m.obj.visible = tau >= tFim || m.nasce(tau);
    m.obj.position.set(...s.p); m.obj.rotation.x = rad(s.rx);
  });
  const estouro = Array.from({ length: 16 }, () => novaMoeda()); // as que voam para a lente na abertura

  // festa: confete e bandeirolas
  const CORES = ["#ff4d6d", "#ffd60a", "#3ddc97", "#4cc9f0", "#b517ff", "#ff8c1a"];
  const geoConf = new THREE.PlaneGeometry(0.13, 0.19);
  const confete = Array.from({ length: 150 }, (_, i) => {
    const m = new THREE.Mesh(geoConf, new THREE.MeshBasicMaterial({ color: CORES[i % CORES.length], side: THREE.DoubleSide })); vila.add(m); return m;
  });
  const bandeiras = new THREE.Group(); vila.add(bandeiras);
  for (const [z, alto] of [[-0.4, 3.9], [-1.9, 5.1]]) {
    for (const x of [-4.4, 4.4]) cil(0.07, 0.09, alto, "#6b3d18", x, alto / 2, z, bandeiras, 6);
    for (let i = 0; i < 17; i++) {
      const x = -4.2 + i * 0.525, y = alto - 0.05 - 0.5 * Math.sin(Math.PI * i / 16);
      const b = malha(new THREE.ConeGeometry(0.2, 0.45, 3), CORES[i % CORES.length], x, y - 0.22, z, bandeiras); b.rotation.x = Math.PI; b.scale.z = 0.2;
    }
  }

  // forno
  const forno = new THREE.Group(); forno.position.set(FORNO[0], 0, FORNO[1]); vila.add(forno);
  const baseForno = cil(1.55, 1.65, 0.75, "#8f9499", 0, 0.375, 0, forno, 14);
  const tijolos = [];
  for (let k = 0; k < 5; k++) {
    const r = 1.38 * Math.cos(rad(k * 17)), y = 0.93 + 1.45 * Math.sin(rad(k * 17)), n = Math.max(6, Math.round((2 * Math.PI * r) / 0.55));
    for (let i = 0; i < n; i++) {
      const a = ((i + (k % 2) * 0.5) / n) * Math.PI * 2, frente = Math.atan2(Math.sin(a), Math.cos(a));
      if (k < 3 && Math.abs(frente) < 0.52) continue; // a boca
      const b = caixa(0.5, 0.37, 0.3, ["#c4562c", "#b14826", "#d46634"][Math.floor(hash(k * 31 + i) * 3)], Math.sin(a) * r, y, Math.cos(a) * r, forno);
      b.rotation.y = a; b.rotation.x = rad(-k * 15); tijolos.push({ b, y });
    }
  }
  const topo = new THREE.Group(); forno.add(topo);
  { const c = malha(new THREE.SphereGeometry(0.72, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), "#b14826", 0, 2.2, 0, topo, { flatShading: true }); c.scale.y = 0.62;
    cil(0.22, 0.26, 1.3, "#7a3220", 0, 3.0, -0.55, topo); cil(0.32, 0.32, 0.14, "#5a2418", 0, 3.7, -0.55, topo); }
  const boca = new THREE.Group(); forno.add(boca);
  { const fundo = new THREE.Mesh(new THREE.CircleGeometry(0.68, 20, 0, Math.PI), new THREE.MeshBasicMaterial({ color: "#2a0f06" })); fundo.position.set(0, 0.75, 1.2); boca.add(fundo); }
  const chamas = Array.from({ length: 5 }, (_, i) => {
    const m = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.55, 6), new THREE.MeshBasicMaterial({ color: i % 2 ? "#ffd60a" : "#ff7a1a" }));
    m.position.set(-0.4 + i * 0.2, 0.97, 1.25); boca.add(m); return m;
  });
  const fumaca = Array.from({ length: 9 }, () => {
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({ color: "#f4f1ea", transparent: true, depthWrite: false })); forno.add(m); return m;
  });

  // cena 6: a vila vira os dois pratos
  const gigantes = new THREE.Group(); vila.add(gigantes);
  const torre = new THREE.Group(); torre.position.set(-13.4, 0, 7.0); gigantes.add(torre);
  for (let i = 0; i < 9; i++) { const m = new THREE.Group(); cil(1.8, 1.8, 0.44, i % 2 ? "#ffc524" : "#f0a812", 0, 0, 0, m, 24); cil(1.2, 1.2, 0.5, "#d98f08", 0, 0, 0, m, 24); m.position.set((hash(i) - 0.5) * 0.9, 0.27 + i * 0.56, (hash(i + 7) - 0.5) * 0.35); torre.add(m); }
  const monte = new THREE.Group(); monte.position.set(7.4, 0, 6.8); gigantes.add(monte);
  [[-1.5, 0.7, -0.7], [1.1, 0.7, -0.8], [-1.0, 0.7, 1.0], [1.4, 0.7, 0.8], [-0.2, 1.9, -0.2], [0.5, 1.9, 0.5], [0, 3.1, 0]].forEach(([x, y, z], i) => {
    const p = molde.clone(); p.position.set(x, y, z); p.scale.setScalar(3.1); p.rotation.y = hash(i) * 2; monte.add(p);
  });

  // personagens: o mesmo modelo CC0 com outras cores
  const loader = new GLTFLoader();
  const personagem = async (nome, roupa) => {
    const gltf = await loader.loadAsync("./chars/character-male-d.glb");
    const obj = gltf.scene;
    obj.traverse((n) => {
      if (!n.isMesh) return;
      n.castShadow = n.receiveShadow = true; n.frustumCulled = false;
      const cabeca = /head/.test(n.name);
      const m = n.material = new THREE.MeshLambertMaterial({ map: n.material.map });
      m.onBeforeCompile = (sh) => {
        const cor = (h) => ({ value: new THREE.Color(h) });
        Object.assign(sh.uniforms, { cTunica: cor(roupa.tunica), cCalca: cor(roupa.calca), cSapato: cor(roupa.sapato), cGola: cor(roupa.gola),
          cCabelo: cor(roupa.cabelo), cCinto: cor(roupa.cinto), yCalca: { value: 0.09 }, ySapato: { value: 0.04 }, yCinto: { value: 0.195 }, ehCabeca: { value: cabeca ? 1 : 0 } });
        sh.vertexShader = "varying float vY;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvY = position.y;");
        sh.fragmentShader = "varying float vY; uniform vec3 cTunica, cCalca, cSapato, cGola, cCabelo, cCinto; uniform float yCalca, ySapato, ehCabeca, yCinto;\n" +
          sh.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
            { float lum = dot(diffuseColor.rgb, vec3(0.333)); float px = vMapUv.x * 512.0, py = vMapUv.y * 512.0;
              if (ehCabeca > 0.5) { if (px < 64.0 && py >= 256.0 && py < 384.0) diffuseColor.rgb = cCabelo * (lum / 0.42); }
              else if (px >= 224.0 && px < 256.0 && py >= 384.0) {
                vec3 alvo = vY < ySapato ? cSapato : (vY < yCalca ? cCalca : (abs(vY - yCinto) < 0.009 ? cCinto : cTunica));
                diffuseColor.rgb = alvo * (lum / 0.045); }
              else if (px >= 448.0 && py >= 384.0) diffuseColor.rgb = cGola * (lum / 0.85);
              else if (px >= 448.0 && py >= 256.0) diffuseColor.rgb = cGola * 0.9; }`);
      };
      m.customProgramCacheKey = () => nome;
    });
    vila.add(obj);
    const mixer = new THREE.AnimationMixer(obj);
    const clipes = Object.fromEntries(gltf.animations.map((c) => [c.name, c]));
    const ossos = Object.fromEntries(["leg-left", "leg-right", "torso", "arm-left", "arm-right", "head"].map((n) => [n, obj.getObjectByName(n)]));
    const escalas = Object.fromEntries(Object.entries(ossos).map(([n, o]) => [n, o.scale.clone()]));
    const ESCALA = 1.75;
    const animar = (tau, atos, fase = 0) => {
      let a = atos[0]; for (const x of atos) if (tau >= x.de) a = x;
      if (a.rota) {
        const k = lim((tau - a.de) / (a.ate - a.de)), n = a.rota.length - 1, s = Math.min(n - 1, Math.floor(k * n)), r = k * n - s;
        const [p, q] = [a.rota[s], a.rota[s + 1]];
        obj.position.set(lerp(p[0], q[0], r), 0, lerp(p[1], q[1], r)); obj.rotation.y = Math.atan2(q[0] - p[0], q[1] - p[1]);
      } else { obj.position.set(a.pos[0], 0, a.pos[1]); obj.rotation.y = rad(a.olhar); }
      mixer.stopAllAction();
      for (const [n, o] of Object.entries(ossos)) o.scale.copy(escalas[n]);
      const clipe = clipes[a.anim]; const acao = mixer.clipAction(clipe); acao.play();
      acao.time = (Math.max(0, tau - a.de) + fase) % clipe.duration; mixer.update(0);
      for (const n of ["leg-left", "leg-right"]) ossos[n].scale.y *= 1.7;
      ossos.torso.scale.y *= 1.3;
      for (const n of ["arm-left", "arm-right"]) ossos[n].scale.y /= 1.3;
      ossos.head.scale.y /= 1.3; ossos.head.scale.multiplyScalar(0.85);
      const pulo = a.pulo ? Math.abs(Math.sin((tau + fase) * 7)) * 0.38 : 0;
      obj.scale.setScalar(ESCALA); obj.position.y = 0.176 * 0.7 * ESCALA + pulo + (a.alto || 0);
      obj.updateMatrixWorld(true);
    };
    return { obj, ossos, animar };
  };
  const banqueiro = await personagem("banqueiro", { tunica: "#1f2b45", calca: "#232733", sapato: "#111111", gola: "#ffffff", cabelo: "#9a9a9a", cinto: "#d9a521" });
  const padeiro = await personagem("padeiro", { tunica: "#f2ede0", calca: "#6b5a4a", sapato: "#2f2219", gola: "#d4452f", cabelo: "#7a4a22", cinto: "#c2a26a" });
  const ROUPAS = ["#d64545", "#2f8f5a", "#7c52b8", "#e08a2e"];
  const vizinhos = [];
  for (let i = 0; i < 4; i++) vizinhos.push(await personagem(`vizinho${i}`, { tunica: ROUPAS[i], calca: "#3d4452", sapato: "#2f2219", gola: "#f4efe2", cabelo: ["#2b1d12", "#c8693a", "#e8c25a", "#4a3220"][i], cinto: "#c2a26a" }));
  const chapeuBanco = new THREE.Group();
  cil(0.43, 0.43, 0.07, "#17171c", 0, 0, 0, chapeuBanco); cil(0.25, 0.27, 0.38, "#17171c", 0, 0.21, 0, chapeuBanco); cil(0.275, 0.275, 0.08, "#d9a521", 0, 0.08, 0, chapeuBanco);
  const chapeuPao = new THREE.Group();
  cil(0.27, 0.27, 0.24, "#ffffff", 0, 0.08, 0, chapeuPao); { const s = malha(new THREE.SphereGeometry(0.36, 12, 8), "#ffffff", 0, 0.32, 0, chapeuPao); s.scale.y = 0.68; }
  scene.add(chapeuBanco, chapeuPao);

  const ATOS_BANCO = [
    { de: 0, anim: "interact-right", pos: BANCA, olhar: 0 }, { de: 1.4, anim: "idle", pos: BANCA, olhar: 0 },
    { de: tNinguem - 0.2, anim: "emote-no", pos: BANCA, olhar: -18 }, { de: T(3, "ele"), anim: "interact-right", pos: BANCA, olhar: 15 },
    { de: T(3, "Agora"), anim: "idle", pos: BANCA, olhar: 20 }, { de: tFim, anim: "idle", pos: BANCA, olhar: 30 },
  ];
  for (const a of ATOS_BANCO) a.alto = 0.55;
  const BALC = [-7.5, 3.6];
  const ATOS_PADEIRO = [
    { de: 0, anim: "idle", pos: [0, 0.35], olhar: 0 }, { de: T(3, "Você"), anim: "emote-yes", pos: [0, 0.35], olhar: 8 },
    { de: T(3, "pede") - 0.1, anim: "sprint", rota: [[0, 0.35], [-3.8, 0.8], BALC], ate: T(3, "emprestadas") + 0.15 },
    { de: T(3, "emprestadas") + 0.15, anim: "idle", pos: BALC, olhar: -55 }, { de: tVinte - 0.1, anim: "emote-yes", pos: BALC, olhar: 5 },
    { de: IN(4), anim: "sprint", rota: [BALC, [-3.4, 3.7]], ate: tFesta + 0.1 },
    { de: tFesta + 0.1, anim: "emote-yes", pos: [-3.4, 3.7], olhar: 40, pulo: true },
    { de: tFim, anim: "sprint", rota: [BALC, [-3.6, 0.4], [3.4, 0.3], [4.5, 3.0], [7.7, 3.2]], ate: tFogo + 0.2 },
    { de: tFogo + 0.2, anim: "emote-yes", pos: [7.7, 3.2], olhar: -25 }, { de: T(5, "Mais"), anim: "idle", pos: [3.15, 3.0], olhar: -20 },
    { de: tSegura, anim: "emote-yes", pos: [3.15, 3.0], olhar: -5 },
  ];
  const ANTES = [[-5.4, 1.2], [-4.2, -1.2], [4.0, -1.4], [3.9, 6.6]];
  const FESTA = [[-2.9, 4.1], [-1.9, 5.5], [1.9, 5.6], [3.2, 3.6]];
  const DEPOIS = [[-4.0, 5.9], [-3.8, 2.4], [3.9, 5.6], [8.6, 4.6]];
  const ATOS_VIZINHOS = ANTES.map((p, i) => [
    { de: 0, anim: "idle", pos: p, olhar: [60, 20, -30, -60][i] },
    { de: IN(4) - 0.1 + i * 0.08, anim: "sprint", rota: [p, FESTA[i]], ate: tFesta + 0.15 + i * 0.05 },
    { de: tFesta + 0.15 + i * 0.05, anim: "emote-yes", pos: FESTA[i], olhar: [55, 25, -25, -55][i], pulo: true },
    { de: T(4, "atrás"), anim: "interact-right", pos: FESTA[i], olhar: [100, 150, -150, -100][i], pulo: i % 2 === 0 },
    { de: tFim, anim: "idle", pos: DEPOIS[i], olhar: [40, 70, -40, -50][i] },
    { de: tSegura + i * 0.08, anim: "emote-yes", pos: DEPOIS[i], olhar: [25, 45, -25, -35][i] },
  ]);

  const ajustarSol = (alvo, d) => {
    const meia = Math.min(26, Math.max(10, d * 0.9));
    sol.target.position.set(alvo.x, 0, alvo.z); sol.position.set(alvo.x + 9, 15, alvo.z + 10);
    Object.assign(sol.shadow.camera, { left: -meia, right: meia, top: meia, bottom: -meia, near: 1, far: 80 }); sol.shadow.camera.updateProjectionMatrix();
  };

  const CORES_FESTA = ["#ffc4e4", "#c9d8ff", "#fff0a8", "#c8ffd4"].map((c) => new THREE.Color(c));
  const corDia = new THREE.Color("#fff6e6"), corForno = new THREE.Color("#ffd29a"), corNoir = new THREE.Color("#ffd9a0");

  const mundo = (tau, relogio) => {
    const noir = 1 - lim((tau - IN(2) - 0.15) / 0.5);
    const festa = tau >= tFesta - 0.3 && tau < tFim ? lim((tau - tFesta + 0.3) / 0.6) : 0;
    const quente = tau >= tFim ? lim((tau - tFogo) / 1.6) : 0;
    const balanca = tau >= IN(6) && tau < IN(7);
    // luz
    const i = Math.floor((tau - tFesta + 1) / 0.8), k = suave(lim(((tau - tFesta + 1) / 0.8 - i) * 1.4));
    sol.color.copy(corDia).lerp(corForno, quente);
    if (festa > 0) sol.color.lerp(CORES_FESTA[((i % 4) + 4) % 4].clone().lerp(CORES_FESTA[(((i + 1) % 4) + 4) % 4], k), festa);
    sol.color.lerp(corNoir, noir); sol.intensity = lerp(2.25, 0.75, noir);
    hemi.intensity = lerp(1.85, 0.4, noir) - 0.25 * quente; hemi.color.set("#ffffff").lerp(corForno, quente * 0.6);
    scene.background = noir > 0.5 ? noite : texCeu; scene.fog.color.set(noir > 0.5 ? "#0b0e1c" : "#cfe9f7");
    matOuro.emissive.set("#5a3a00").multiplyScalar(1 + 0.7 * noir);

    // carimbo
    const alto = new THREE.Vector3(-9.2, 2.0, 2.15), baixo = new THREE.Vector3(-9.2, 1.05, 2.15);
    carimbo.rotation.set(0, 0.12, 0); carimbo.scale.setScalar(1);
    if (tau < tTampa) {
      const k1 = lim((tau - 0.08) / (tTampa - 0.08)); carimbo.position.copy(alto).lerp(new THREE.Vector3(-8.7, 1.35, 5.6), k1 * k1);
      carimbo.rotation.x = -1.35 * k1;
    } else if (tau < 1.15) carimbo.position.copy(baixo);
    else if (tau < IN(2) + 0.45) carimbo.position.copy(baixo).lerp(alto, suave(lim((tau - 1.15) / 0.5)));
    else carimbo.position.set(-10.55, 1.05, 1.7);
    estouro.forEach((m, n) => {
      const k2 = (tau - tAbre) / (0.45 + hash(n) * 0.3); m.visible = k2 >= 0 && k2 < 1; if (!m.visible) return;
      const a = (n / 16) * Math.PI * 2;
      m.position.set(-9.2 + Math.cos(a) * 1.9 * k2, 1.35 + (Math.sin(a) * 1.5 + 1.0) * k2 - 1.2 * k2 * k2, 2.2 + (0.8 + hash(n + 3) * 2.2) * k2);
      m.rotation.set(rad(90) + k2 * 7 * (hash(n + 5) - 0.5), k2 * 6, a); m.scale.setScalar(0.8 + hash(n + 9) * 0.5);
    });

    moverMoedas(tau);

    // pães
    paes.forEach(({ p, m, i: n }) => {
      p.position.set(paoX(n), PAO_Y[m], paoZ(n, m));
      if (m === 0) { const k3 = lim((tau - T(2, "assa") - n * 0.055) / 0.25); p.visible = tau >= tFim || k3 > 0; p.scale.setScalar(tau >= tFim ? 1 : Math.max(0.001, voltar(k3))); return; }
      const de = tPaoNovo + n * 0.095, k4 = lim((tau - de) / 0.45); p.visible = tau >= tFim && tau >= de; p.scale.setScalar(1);
      if (k4 < 1) p.position.set(lerp(FORNO[0], paoX(n), suave(k4)), lerp(1.0, PAO_Y[1], k4) + 2.0 * Math.sin(Math.PI * k4), lerp(FORNO[1] + 1.4, paoZ(n, 1), suave(k4)));
    });
    const km = lim((tau - tFogo) / 0.35); mesa2.visible = tau >= tFim && km > 0; mesa2.scale.setScalar(Math.max(0.001, voltar(km)));

    // forno
    const temForno = tau >= tFim;
    forno.visible = temForno;
    baseForno.position.y = 0.375 + 3 * Math.pow(1 - lim((tau - tFim) / 0.25), 2);
    const passo = (tFogo - 0.25 - tTij0) / tijolos.length;
    tijolos.forEach(({ b, y }, n) => { const de = tTij0 + n * passo, k5 = lim((tau - de) / 0.24); b.visible = tau >= de; b.position.y = y + 3.2 * (1 - k5 * k5); });
    const kt = lim((tau - tFogo + 0.3) / 0.28); topo.visible = tau >= tFogo - 0.3; topo.position.y = 3 * (1 - kt * kt);
    boca.visible = tau >= tFogo - 0.15;
    chamas.forEach((c, n) => { const acesa = lim((tau - tFogo) / 0.25); c.visible = acesa > 0; c.scale.y = acesa * (0.75 + 0.35 * Math.abs(Math.sin(relogio * 9 + n * 1.7))); });
    fumaca.forEach((m, n) => {
      const k6 = ((relogio * 0.5 + n / 9) % 1); m.visible = temForno && tau >= tFogo + 0.2;
      m.position.set(Math.sin(n * 3 + k6 * 4) * 0.25, 3.9 + k6 * 2.6, -0.55 + k6 * 0.4); m.scale.setScalar(0.14 + k6 * 0.34); m.material.opacity = 0.75 * (1 - k6);
    });
    casas.forEach((c) => { const k7 = tau >= tFim ? lim((tau - tFogo - 0.3 - c.dist * 0.14) / 0.35) : 0; c.vidro.emissive.set("#ffae34").multiplyScalar(k7); });

    // festa
    const emFesta = tau >= T(4, "gasta") - 0.15 && tau < tFim;
    bandeiras.visible = emFesta; bandeiras.scale.y = Math.max(0.01, voltar(lim((tau - T(4, "gasta") + 0.15) / 0.4)));
    confete.forEach((m, n) => {
      const desde = tau - (tFesta - 0.25) - hash(n) * 0.9; m.visible = tau < tFim && desde > 0; if (!m.visible) return;
      const queda = (desde * (0.9 + hash(n + 1) * 0.9)) % 6.4;
      m.position.set(-4.6 + hash(n + 2) * 9.2 + Math.sin(desde * 3 + n) * 0.25, 6.4 - queda, -0.4 + hash(n + 3) * 7.2);
      m.rotation.set(desde * (2 + hash(n + 4) * 4), desde * 3 + n, n);
    });

    // gente
    banqueiro.animar(tau, ATOS_BANCO); padeiro.animar(tau, ATOS_PADEIRO);
    vizinhos.forEach((v, n) => v.animar(tau, ATOS_VIZINHOS[n], n * 0.17));

    // balança
    const cai = balanca ? lim((tau - IN(6) - 0.15) / 0.9) : 0;
    fora.position.y = -45 * cai * cai; fora.visible = cai < 1; pivo.visible = balanca && cai > 0;
    const kg = balanca ? lim((tau - IN(6) - 0.5) / 0.5) : 0;
    gigantes.visible = kg > 0; torre.scale.setScalar(Math.max(0.001, voltar(kg))); monte.scale.setScalar(Math.max(0.001, voltar(kg)));
    const forca = balanca ? lim((tau - IN(6) - 0.8) / 0.7) : 0;
    ilha.rotation.z = forca * 0.125 * Math.sin((tau - IN(6) - 0.8) * 3.6);
    ilha.updateMatrixWorld(true);

    for (const [quem, chapeu] of [[banqueiro, chapeuBanco], [padeiro, chapeuPao]]) {
      quem.obj.updateMatrixWorld(true);
      const h = quem.ossos.head.getWorldPosition(new THREE.Vector3());
      chapeu.position.set(h.x, h.y + 0.6, h.z); chapeu.rotation.set(0, quem.obj.rotation.y, ilha.rotation.z);
    }
  };

  // câmera: [tempo, azimute, elevação, distância, alvo]; entre um ponto e outro, aceleração suave
  const CAMERA = [
    [0, 13, -1, 6.9, [-9.2, 1.55, 2.15]],
    [IN(2), 6, 3, 6.4, [-9.2, 1.5, 2.15]],
    [IN(2) + 0.5, 16, 16, 9.0, [-8.9, 1.4, 2.1]],
    [T(2, "tem") + 0.1, 6, 24, 13.2, [-0.1, 1.5, 1.8]],
    [T(2, "pães") + 0.3, 3, 28, 12.8, [0, 1.5, 1.9]],
    [T(2, "moeda") + 0.2, -3, 36, 12.2, [0, 1.15, 2.1]],
    [T(3, "padeiro") + 0.1, 10, 19, 12.0, [0, 1.5, 1.0]],
    [T(3, "pede"), 10, 19, 12.2, [-0.3, 1.5, 1.0]],
    [T(3, "emprestadas") + 0.4, -6, 22, 12.2, [-9.0, 1.2, 2.7]],
    [T(3, "banco"), -6, 22, 12.0, [-9.0, 1.2, 2.7]],
    [tNinguem, -2, 29, 10.4, [-10.4, 0.8, 3.5]],
    [T(3, "ele"), -2, 29, 10.3, [-10.4, 0.8, 3.5]],
    [tAnota + 0.45, 10, 34, 9.6, [-8.2, 1.2, 2.5]],
    [T(3, "Agora"), 10, 34, 9.6, [-8.2, 1.2, 2.5]],
    [tVinte + 0.1, 7, 24, 11.6, [-8.9, 1.4, 2.9]],
    [IN(4) + 0.1, 7, 24, 11.6, [-8.9, 1.4, 2.9]],
    [tFesta + 0.55, -14, 24, 15.0, [0, 1.5, 2.7]],
    [T(4, "mesmos"), 7, 31, 11.4, [0, 1.4, 2.2]],
    [tDolly0, 0, 14, 8.0, [0, 1.55, 2.45]],
  ];
  const poseChaves = (tau, lista) => {
    let i = lista.findIndex((q) => q[0] > tau); if (i < 0) i = lista.length - 1;
    const a = lista[Math.max(0, i - 1)], b = lista[i];
    const k = a === b ? 1 : suave(lim((tau - a[0]) / (b[0] - a[0])));
    return { az: lerp(a[1], b[1], k), el: lerp(a[2], b[2], k), d: lerp(a[3], b[3], k), alvo: a[4].map((v, n) => lerp(v, b[4][n], k)), fov: 40 };
  };
  const volta = poseChaves(tVolta, CAMERA);
  const CAMERA2 = [
    [tFim, volta.az, volta.el, volta.d, volta.alvo],
    [tFim + 0.5, 8, 21, 12.4, [5.2, 1.7, 1.0]],
    [tFogo + 0.2, 2, 19, 11.0, [5.4, 1.6, 1.2]],
    [tPaoNovo + 0.9, -24, 28, 16.2, [1.8, 1.2, 2.5]],
    [T(5, "preço"), -2, 35, 13.4, [0.5, 1.1, 3.0]],
    [IN(6) - 0.05, 4, 31, 15.5, [0.8, 1.3, 2.4]],
    [T(6, "bagunçado") + 0.5, 0, 27, 72, [-3, -3.4, 0]],
    [IN(7), 0, 24, 69, [-3, -3.4, 0]],
  ];
  const pose = (tau) => {
    if (tau >= tFim) return poseChaves(tau, CAMERA2);
    if (tau >= tDolly0) { // dolly zoom: o pão fica do mesmo tamanho e a vila se afasta
      const k = suave(lim((tau - tDolly0) / (tDolly1 - tDolly0))), fov = lerp(40, 70, k);
      return { az: 0, el: 14, d: (8 * Math.tan(rad(20))) / Math.tan(rad(fov / 2)), alvo: [0, 1.55, 2.45], fov };
    }
    return poseChaves(tau, CAMERA);
  };
  const enquadrar = (p, tremor = 0) => {
    const az = rad(p.az), el = rad(p.el), alvo = new THREE.Vector3(...p.alvo);
    camera.fov = p.fov; camera.updateProjectionMatrix();
    camera.position.set(alvo.x + p.d * Math.cos(el) * Math.sin(az), alvo.y + p.d * Math.sin(el) + tremor, alvo.z + p.d * Math.cos(el) * Math.cos(az));
    camera.lookAt(alvo.x, alvo.y + tremor, alvo.z); camera.updateMatrixWorld();
    scene.fog.near = Math.max(34, p.d + 16); scene.fog.far = scene.fog.near + 80;
    ajustarSol(alvo, p.d);
  };

  // HUD
  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");
  const retangulo = (x, y, w, h, r, cor, borda, lw = 8) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, r); c.fillStyle = cor; c.fill(); if (lw > 0) { c.lineWidth = lw; c.strokeStyle = borda; c.stroke(); } };
  const escrever = (txt, x, y, px, cor, contorno = "#10151f", grossura = 12) => {
    c.font = `900 ${px}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = grossura; c.strokeStyle = contorno; if (grossura > 0) c.strokeText(txt, x, y); c.fillStyle = cor; c.fillText(txt, x, y);
  };
  const em = (x, y, k, giro, desenhar) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(Math.max(0.001, k), Math.max(0.001, k)); desenhar(); c.restore(); };
  const surge = (t, t0, d = 0.26) => voltar(lim((t - t0) / d));
  const projetar = (x, y, z) => { const p = vila.localToWorld(new THREE.Vector3(x, y, z)).project(camera); return [(p.x * 0.5 + 0.5) * L, (-p.y * 0.5 + 0.5) * A]; };
  const palavras = tempos.cenas.flatMap((s) => s.palavras.map((p) => ({ ...p, fimCena: s.fim })));

  const contas = (tau) => {
    let m = 10, p = 10, preco = "?";
    if (tau < IN(2)) m = 10 + Array.from({ length: 10 }, (_, j) => 0.85 + j * 0.1).filter((q) => tau >= q).length;
    else if (tau < IN(2) + 0.45) m = Math.round(20 - 10 * lim((tau - IN(2)) / 0.4));
    else if (tau >= tVinte) m = 20;
    if (tau >= tFim) { p = 10 + Array.from({ length: 10 }, (_, n) => tPaoNovo + n * 0.095 + 0.45).filter((q) => tau >= q).length; preco = tau >= tSegura ? "1" : "?"; }
    else if (tau >= tDuas) preco = "2";
    else if (tau >= T(2, "moeda") && tau < tVinte) preco = "1";
    return { m, p, preco };
  };
  const contador = (t, tau, gelo) => {
    const v = contas(tau);
    const saltos = [pulso(t, 0.85, 1.0) * 0.4, pulso(t, T(2, "moeda"), 0.35), pulso(t, tVinte, 0.4), pulso(t, tDuas, 0.45), pulso(t, tPaoNovo + 1.3, 0.35), pulso(t, tSegura, 0.4)];
    const s = 1 + 0.1 * Math.max(...saltos);
    const fundo = gelo > 0.5 ? "#5d6169" : "#10243f";
    em(L / 2, 245, s, 0, () => {
      retangulo(0, 0, 960, 200, 52, fundo, "#ffffff", 8);
      [["MOEDAS", v.m, -315], ["PÃES", v.p, 0], ["PREÇO", v.preco, 315]].forEach(([nome, valor, x]) => {
        const ehPreco = nome === "PREÇO";
        if (ehPreco && valor !== "?") retangulo(x, 0, 290, 172, 36, valor === "2" ? "#e5382f" : "#2fb84a", "#10151f", 0);
        escrever(nome, x, -52, 40, gelo > 0.5 && !ehPreco ? "#e4e6ea" : "#ffe27a", "#000", 0);
        escrever(String(valor), x, 30, 100, "#ffffff", "#10151f", 10);
      });
      for (const x of [-158, 158]) retangulo(x, 0, 6, 140, 3, "#ffffff55", "#fff", 0);
    });
  };
  const etiqueta = (x, y, texto, cor, t, t0, px = 56) => {
    c.font = `900 ${px}px Cena`; const w = c.measureText(texto).width + 70;
    em(x, y, surge(t, t0), 0, () => {
      c.beginPath(); c.moveTo(-26, px * 0.65); c.lineTo(26, px * 0.65); c.lineTo(0, px * 0.65 + 40); c.closePath(); c.fillStyle = cor; c.fill();
      retangulo(0, 0, w, px * 1.55, px * 0.5, cor, "#10151f", 7); escrever(texto, 0, 4, px, "#10151f", "#fff", 0);
    });
  };
  const preco = (x, y, valor, k) => em(x, y, k, -5, () => {
    c.beginPath(); c.arc(0, 0, 105, 0, Math.PI * 2); c.fillStyle = valor === "2" ? "#e5382f" : "#ffc524"; c.fill(); c.lineWidth = 12; c.strokeStyle = "#ffffff"; c.stroke();
    escrever(valor, 0, 8, 135, "#ffffff", "#3a1200", 16);
  });
  const fita = (t, forca) => { // linhas de fita cassete
    const q = Math.floor(t * FPS);
    for (let i = 0; i < 18; i++) {
      const y = hash(q + i * 13) * A, h = 6 + hash(q + i * 7) * 46, dx = (hash(q + i * 3) - 0.5) * 150 * forca;
      c.drawImage(tela, 0, y, L, h, dx, y, L, h);
      c.fillStyle = `rgba(255,255,255,${0.22 * forca * hash(q + i)})`; c.fillRect(0, y, L, 4);
    }
    c.fillStyle = `rgba(0,0,0,${0.16 * forca})`; for (let y = 0; y < A; y += 8) c.fillRect(0, y, L, 3);
  };
  const setas = (y, alfa) => { c.globalAlpha = alfa; for (const dx of [-90, 70]) { c.beginPath(); c.moveTo(L / 2 + dx - 80, y); c.lineTo(L / 2 + dx + 70, y - 90); c.lineTo(L / 2 + dx + 70, y + 90); c.closePath(); c.fillStyle = "#ffffff"; c.fill(); c.lineWidth = 10; c.strokeStyle = "#10151f"; c.stroke(); } c.globalAlpha = 1; };
  const legenda = (t, y) => {
    let atual = null; for (const p of palavras) if (t * 1000 >= p.start_ms) atual = p;
    if (atual && t * 1000 < atual.fimCena + 120) em(L / 2, y, 0.86 + 0.14 * surge(t, atual.start_ms / 1000, 0.14), 0, () => escrever(atual.text.replace(/[.,:]+$/g, ""), 0, 0, 108, "#ffffff", "#10151f", 22));
  };

  const hud = (t, tau, gelo) => {
    if (t >= T(3, "Você") && t < T(3, "pede") + 0.5) { const h = padeiro.ossos.head.getWorldPosition(new THREE.Vector3()); const local = vila.worldToLocal(h); const [x, y] = projetar(local.x, local.y + 1.35, local.z); etiqueta(x, y - 40, "VOCÊ", "#ffd60a", t, T(3, "Você"), 78); }
    if (t >= T(3, "emprestadas") && t < T(3, "banco") + 0.2) em(L / 2, 560, surge(t, T(3, "emprestadas")), -3, () => { retangulo(0, 0, 620, 130, 40, "#ffd60a", "#10151f", 9); escrever("EMPRÉSTIMO: 10", 0, 5, 66, "#10151f", "#fff", 0); });
    if (t >= T(3, "conta") && t < T(3, "ele") + 0.1) {
      const [x, y] = projetar(-10.7, 2.3, 4.1); etiqueta(x, y - 70, "CONTAS DOS VIZINHOS", "#ffffff", t, T(3, "conta"), 50);
      if (t >= tNinguem) BAUS.forEach(([bx, bz], i) => { const [px, py] = projetar(bx, 1.15, bz); em(px, py, surge(t, tNinguem + i * 0.08, 0.2), 0, () => {
        c.beginPath(); c.arc(0, 0, 48, 0, Math.PI * 2); c.fillStyle = "#2fb84a"; c.fill(); c.lineWidth = 7; c.strokeStyle = "#fff"; c.stroke();
        c.beginPath(); c.moveTo(-22, 2); c.lineTo(-6, 19); c.lineTo(24, -17); c.lineWidth = 12; c.lineCap = "round"; c.stroke(); }); });
    }
    if (t >= tAnota && t < T(3, "Agora") + 0.1) em(L / 2, 590, surge(t, tAnota), 3, () => {
      retangulo(0, 0, 560, 300, 24, "#fdf6df", "#7a1f1f", 14); escrever("SUA CONTA", 0, -82, 62, "#4a4036", "#000", 0);
      for (let i = 0; i < 2; i++) retangulo(0, 20 + i * 90, 440, 5, 2, "#b9ad93", "#000", 0);
      c.save(); c.beginPath(); c.rect(-200, -20, 400 * lim((t - tAnota - 0.15) / 0.8), 140); c.clip(); escrever("+10", 0, 54, 132, "#1f7a35", "#fff", 0); c.restore();
    });
    if (t >= tDolly0 + 0.1 && t < tGelo) { const [x, y] = projetar(0, 2.55, 2.45); preco(x, Math.max(560, y), t >= tDuas ? "2" : "1", surge(t, tDolly0 + 0.1) * (1 + 0.45 * pulso(t, tDuas, 0.35))); }
    if (gelo > 0) { const [x, y] = projetar(0, 2.55, 2.45); if (t < tRebo) preco(x, Math.max(560, y), "2", 1.1); }
    // confete que sobe e desce como tijolo
    const kA = (t - (tFim - 0.45)) / 0.55, kB = (t - (tFim + 0.1)) / 0.55;
    if (kA >= 0 && kB < 1) {
      const [px0, fy] = projetar(FORNO[0], 1.9, FORNO[1]); const fx = Math.min(880, Math.max(200, px0));
      for (let i = 0; i < 34; i++) {
        const x0 = 80 + hash(i) * 920, yTopo = 380 + hash(i + 1) * 260, a = lim(kA - hash(i + 2) * 0.15), b = lim(kB * 1.2 - hash(i + 3) * 0.2);
        const x = b > 0 ? lerp(x0, fx + (hash(i + 4) - 0.5) * 340, suave(b)) : x0;
        const y = b > 0 ? lerp(yTopo, fy + (hash(i + 5) - 0.5) * 200, b * b) : lerp(1500 + hash(i + 6) * 400, yTopo, 1 - Math.pow(1 - a, 3));
        const tij = lim((kA - 0.55) / 0.4);
        if (a <= 0 || b >= 1) continue;
        em(x, y, 1, (1 - tij) * (hash(i + 7) * 360 + t * 400), () => retangulo(0, 0, lerp(26, 78, tij), lerp(38, 44, tij), 6, tij > 0.5 ? "#c4562c" : CORES[i % CORES.length], "#5a1c0e", tij > 0.5 ? 5 : 0));
      }
    }
    if (t >= tSegura && t < IN(6)) { const [x, y] = projetar(0, 3.0, 3.0); preco(x, Math.max(620, y), "1", surge(t, tSegura)); }
    if (t >= IN(6) + 1.1) for (const [nome, x, y, z, de] of [["MOEDAS", -13.4, 7.6, 7.0, IN(6) + 1.1], ["PÃES", 7.4, 6.6, 6.8, IN(6) + 1.25]]) { const [px, py] = projetar(x, y, z); etiqueta(Math.min(920, Math.max(160, px)), py - 70, nome, "#ffd60a", t, de, 62); }
    contador(t, tau, gelo);
    legenda(t, 1450);
  };

  const POSE_FESTA = { az: 9, el: 25, d: 11.6, alvo: [0, 1.7, 2.7], fov: 40 };
  const POSE_FORNO = { az: -7, el: 27, d: 14.2, alvo: [1.7, 1.6, 2.3], fov: 40 };

  window.renderFrame = (f) => {
    const t = f / FPS;
    if (t >= IN(7)) { // tela dividida: festa em cima, forno embaixo
      renderer.setScissorTest(true); camera.aspect = L / (A / 2);
      const entra = 1 - Math.pow(1 - lim((t - IN(7)) / 0.5), 3);
      for (const [y, tau, p] of [[A / 2, T(4, "mesmos") + 0.4 + (t - IN(7)) * 0.3, POSE_FESTA], [0, IN(6) - 0.3, POSE_FORNO]]) {
        mundo(tau, t); enquadrar({ ...p, d: p.d * (1.15 - 0.15 * entra) });
        renderer.setViewport(0, y, L, A / 2); renderer.setScissor(0, y, L, A / 2); renderer.render(scene, camera);
      }
      renderer.setScissorTest(false); renderer.setViewport(0, 0, L, A); camera.aspect = L / A;
      c.drawImage(renderer.domElement, 0, 0);
      for (const [nome, valor, y, cor] of [["FESTA", "2", 130, "#e5382f"], ["FORNO", "1", 1115, "#f08a1d"]]) {
        const destaque = 1 + 0.2 * pulso(t, T(7, nome.toLowerCase()), 0.4);
        em(290, y, surge(t, IN(7) + 0.15) * destaque, -3, () => { retangulo(0, 0, 440, 150, 46, cor, "#ffffff", 9); escrever(nome, 0, 5, 96, "#ffffff", "#10151f", 14); });
        preco(900, y + 40, valor, surge(t, T(7, nome.toLowerCase()), 0.3) * destaque);
      }
      retangulo(L / 2, A / 2, L + 40, 150, 0, "#10151f", "#ffffff", 8);
      if (t * 1000 < tempos.cenas[6].fim + 120) legenda(t, A / 2 + 4);
      else em(L / 2, A / 2 + 4, surge(t, FIM(7) + 0.12), 0, () => escrever("FESTA OU FORNO?", 0, 0, 92, "#ffd60a", "#2a1c00", 16));
      return tela.toDataURL("image/jpeg", 0.92);
    }
    const tau = tempoMundo(t);
    mundo(tau, t < tGelo || t >= tFim ? t : tau);
    const tremor = [tTampa, tFogo, IN(6) + 0.2].reduce((s, q) => s + (t >= q && t < q + 0.3 ? 0.07 * (1 - (t - q) / 0.3) : 0), 0) * Math.sin(t * 95);
    enquadrar(pose(tau), tremor);
    renderer.render(scene, camera);
    const gelo = t >= tGelo && t < tFim ? lim((t - tGelo) / 0.08) * (1 - lim((t - tRebo - 0.25) / 0.5)) : 0;
    c.filter = gelo > 0 ? `grayscale(${gelo}) brightness(${1 - 0.14 * gelo})` : "none";
    c.drawImage(renderer.domElement, 0, 0); c.filter = "none";
    // abertura: um feixe de luz no balcão e o carimbo que tapa a lente
    const noir = 1 - lim((t - IN(2) - 0.1) / 0.5);
    if (noir > 0) {
      const [x, y] = projetar(-9.2, 1.55, 2.15), v = c.createRadialGradient(x, y, 230, x, y, 1150);
      v.addColorStop(0, "rgba(255,214,130,0)"); v.addColorStop(0.5, `rgba(6,8,18,${0.55 * noir})`); v.addColorStop(1, `rgba(4,5,12,${0.9 * noir})`);
      c.fillStyle = v; c.fillRect(0, 0, L, A);
    }
    if (t >= tTampa - 0.02 && t < tAbre) {
      c.fillStyle = "#3a1f0d"; c.fillRect(0, 0, L, A);
      retangulo(L / 2, A / 2, 940, 1560, 90, "#b3261c", "#6d120c", 30); retangulo(L / 2, A / 2, 700, 1240, 60, "#c93327", "#7e170f", 18);
    }
    if (t >= IN(2) && t < IN(2) + 0.45) { const k = Math.sin(Math.PI * (t - IN(2)) / 0.45); fita(t, k); setas(640, k); }
    if (t >= tRebo && t < tFim) { const k = Math.min(1, Math.sin(Math.PI * lim((t - tRebo) / (tFim - tRebo))) * 1.6); fita(t, k); setas(700, k); }
    if (t >= tFim && tau >= tFogo) { // o calor do forno se espalhando
      const k = lim((t - tFogo) / 1.8) * (1 - lim((t - IN(6) - 0.2) / 0.6)), [x, y] = projetar(FORNO[0], 1.2, FORNO[1] + 1.2);
      const v = c.createRadialGradient(x, y, 40, x, y, 300 + 1100 * k);
      v.addColorStop(0, `rgba(255,150,40,${0.34 * k})`); v.addColorStop(1, "rgba(255,150,40,0)");
      c.globalCompositeOperation = "screen"; c.fillStyle = v; c.fillRect(0, 0, L, A); c.globalCompositeOperation = "source-over";
    }
    hud(t, tau, gelo);
    return tela.toDataURL("image/jpeg", 0.92);
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB, corte opcional]
  const ev = []; const som = (t, nome, db = -12, fim = null) => ev.push([+t.toFixed(3), nome, db, fim === null ? null : +fim.toFixed(3)]);
  som(tTampa - 0.03, "cinematic-hits/cinematic-slam-big", -9, 2.4); som(tAbre, "money/money-coins-pour", -9); som(1.75, "money/money-coin-drop", -12);
  som(IN(2), "reverse-whooshes/reverse-whoosh-short-strong", -11); som(IN(2) + 0.55, "whooshes/whoosh-medium-soft", -15);
  som(T(2, "moedas"), "pops/pop-medium-in", -12);
  for (let i = 0; i < 10; i += 2) som(T(2, "assa") + i * 0.055, "pops/pop-small-bubble", -17);
  for (let i = 0; i < 10; i++) som(T(2, "Cada") + i * (T(2, "moeda") - T(2, "Cada")) / 10 + 0.22, "data/data-tick", -14);
  som(T(2, "moeda") + 0.2, "tones/tone-ding-mid", -15);
  som(T(3, "Você"), "pops/pop-medium-in", -12); som(T(3, "pede"), "whooshes/whoosh-slow-soft", -17);
  som(T(3, "emprestadas"), "notifications/notification-attention-soft", -19);
  som(tNinguem, "mechanical/mechanical-lock-light", -11); som(tAnota + 0.1, "writing-and-drawing/writing-pen-write", -8);
  som(T(3, "tem"), "money/money-coins-pour", -11); som(tVinte + 0.15, "tones/tone-ding-high", -15);
  som(T(4, "gasta") - 0.1, "celebration/celebration-popper", -12, tGelo); som(tFesta - 0.2, "celebration/celebration-confetti", -11, tGelo);
  som(tFesta + 0.2, "celebration/celebration-applause-small", -17, tGelo);
  for (let q = T(4, "vinte"), passo = 0.62; q < tGelo - 0.1; q += passo, passo = Math.max(0.17, passo * 0.82)) som(q, "money/money-coin-stack", -16, tGelo);
  som(tFesta + 1.6, "celebration/celebration-popper", -14, tGelo); som(tGelo - 2.0, "risers-and-fallers/riser-2s-soft", -14, tGelo);
  som(tDuas, "cinematic-hits/cinematic-drum-big", -11, tGelo);
  som(tRebo, "@rebobinar", -7, tFim); som(tRebo + 0.05, "reverse-whooshes/reverse-whoosh-long-strong", -16, tFim);
  for (let q = tTij0 + 0.2, n = 0; q < tFogo - 0.05; q += 0.19, n++) som(q, n % 2 ? "foley/foley-wood-touch" : "impacts/impact-medium-firm", n % 2 ? -9 : -12);
  som(tFogo, "cinematic-hits/cinematic-drum-big", -13, tFogo + 1.2); som(tFogo + 0.05, "shimmers/shimmer-medium-soft", -17);
  for (let i = 0; i < 10; i += 2) som(tPaoNovo + i * 0.095 + 0.42, "pops/pop-small-out", -13);
  for (let i = 0; i < 6; i++) som(T(5, "Mais") + 0.7 + i * 0.23, "money/money-coin-drop", -20);
  som(tSegura + 0.05, "notifications/notification-success-warm", -14);
  som(IN(6) + 0.05, "whooshes/whoosh-slow-medium", -12); som(IN(6) + 0.25, "booms-and-bass/boom-drop-soft", -13);
  for (let q = IN(6) + 1.25; q < IN(7) - 0.3; q += 0.87) som(q, "mechanical/mechanical-ratchet-heavy", -19);
  som(IN(7) - 0.05, "swipes/swipe-fast-firm", -12);
  som(T(7, "festa"), "celebration/celebration-popper", -14, T(7, "ou") + 0.2); som(T(7, "forno"), "pops/pop-medium-in", -10);
  som(FIM(7) + 0.1, "celebration/celebration-confetti", -17, FIM(7) + 0.6); som(FIM(7) + 0.65, "shimmers/shimmer-medium-soft", -11);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.marcos = { festa: [T(4, "gasta") - 0.1, tGelo], rebobinar: tFim - tRebo };
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
