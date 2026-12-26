// "E se você abrisse um hotel onde ninguém pudesse ir embora?" (série "Você acabou de inventar", storyboard do dono
// colado em 2026-12-16). Short 3D low-poly: o salão de um hotel vira cassino em quatro voltas de problema e solução.
// Toda ação fica presa a uma palavra de tempos-final.json; window.renderFrame(f) não usa relógio.
// Base: ../../academia-loop-pt/short-v1/cena.js. Bonecos: Kenney Mini Characters 2.0 (CC0). Salão, relógio, máquinas,
// mesas, carteira, nota, fichas, bandeja e fachada: feitos aqui (Original).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";

const L = 1080, A = 1920, FPS = 30;
const rad = (g) => (g * Math.PI) / 180;
const lim = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, k) => a + (b - a) * k;
const suave = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const saida = (k) => 1 - Math.pow(1 - k, 3);
const voltar = (k) => 1 + 2.70158 * Math.pow(k - 1, 3) + 1.70158 * Math.pow(k - 1, 2);
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g, "");
const pulso = (t, t0, d) => (t >= t0 && t < t0 + d ? Math.sin(Math.PI * (t - t0) / d) : 0);
const entre = (t, t0, t1) => lim((t - t0) / (t1 - t0));
const MC = "./kenney-mini/Models/GLB%20format/";

const mat = (cor, extra = {}) => new THREE.MeshLambertMaterial({ color: cor, ...extra });
const basico = (cor, extra = {}) => new THREE.MeshBasicMaterial({ color: cor, ...extra });
function malha(geo, cor, x = 0, y = 0, z = 0, pai = null, extra = {}) {
  const m = new THREE.Mesh(geo, typeof cor === "string" ? mat(cor, extra) : cor);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true;
  if (pai) pai.add(m);
  return m;
}
const caixa = (w, h, d, cor, x = 0, y = 0, z = 0, pai = null) => malha(new THREE.BoxGeometry(w, h, d), cor, x, y, z, pai);
const cil = (r1, r2, h, cor, x, y, z, pai, lados = 12) => malha(new THREE.CylinderGeometry(r1, r2, h, lados), cor, x, y, z, pai);

// junta as peças paradas de um grupo em uma malha por material: menos chamadas de desenho no render por CPU
function achatar(raiz) {
  raiz.updateMatrixWorld(true);
  const volta = raiz.matrixWorld.clone().invert(), porCor = new Map();
  raiz.traverse((n) => {
    if (!n.isMesh) return;
    const geo = n.geometry.index ? n.geometry.toNonIndexed() : n.geometry.clone();
    const manter = n.material.map ? ["position", "normal", "uv"] : ["position", "normal"];
    for (const k of Object.keys(geo.attributes)) if (!manter.includes(k)) geo.deleteAttribute(k);
    geo.applyMatrix4(volta.clone().multiply(n.matrixWorld)); geo.clearGroups();
    const chave = n.material.map ? n.material.uuid : `${n.material.type}|${n.material.color.getHexString()}`;
    if (!porCor.has(chave)) porCor.set(chave, { material: n.material, geos: [] });
    porCor.get(chave).geos.push(geo);
  });
  raiz.clear();
  for (const { material, geos } of porCor.values()) {
    const m = new THREE.Mesh(mergeGeometries(geos), material); m.castShadow = m.receiveShadow = !material.isMeshBasicMaterial; raiz.add(m);
  }
  return raiz;
}

// salão: x e z de -6 a 6; parede do fundo em z = -6 (janelas e relógio), parede esquerda em x = -6 (a SAÍDA)
const PISO = 0.08;
const PORTA = [-6.0, 1.5]; // centro da porta de saída, na parede esquerda
const RELOGIO = [0.8, 2.2, -5.95];
const JAN = [-2.6, 2.9]; // centro x das duas janelas do fundo
const RX = 80; // o quadro do raio-x fica longe do salão
const MAQ_P1 = [-0.6, 3.9]; // a máquina de quem cansa de jogar (fim da fileira A)

async function iniciar() {
  const fonte = new FontFace("Cena", "url(./fonte.woff2)", { weight: "100 900" });
  document.fonts.add(await fonte.load());
  const arquivo = new URLSearchParams(location.search).get("tempos") || "tempos-final.json";
  const tempos = await (await fetch(`./${arquivo}`)).json();
  const DUR = tempos.total_ms / 1000;
  const IN = (n) => tempos.cenas[n - 1].inicio / 1000;
  const T = (n, palavra, k = 0) => {
    const achadas = tempos.cenas[n - 1].palavras.filter((p) => norm(p.text) === norm(palavra));
    if (!achadas[k]) throw new Error(`palavra ${palavra} (${k}) não existe na cena ${n}`);
    return achadas[k].start_ms / 1000;
  };

  // marcos do roteiro
  const tHotel = T(1, "hotel"), tNinguem = T(1, "ninguém");
  const tOlham = T(2, "olham"), tHora = T(2, "hora"), tLembram = T(2, "lembram"), tVida = T(2, "vida"), tFora = T(2, "fora");
  const tRelogios = T(3, "relógios"), tJanelas = T(3, "janelas"), tTambem = T(3, "também");
  const tSaida = T(4, "saída"), tFacil = T(4, "fácil");
  const tTransforma = T(5, "transforma"), tLabirinto = T(5, "labirinto");
  const tNota = T(6, "nota"), tDoi = T(6, "dói"), tEntao = T(6, "então"), tFichas = T(6, "fichas"), tParecem = T(6, "parecem"), tBrinquedo = T(6, "brinquedo");
  const tCansam = T(7, "cansam"), tJogar = T(7, "jogar"), tBebida = T(7, "bebida"), tGraca = T(7, "graça");
  const tVoce8 = T(8, "você"), tInventar = T(8, "inventar"), tCassino = T(8, "cassino"), tLas = T(8, "las");
  const tExplode = tEntao + 0.18;

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  renderer.setPixelRatio(1); renderer.setSize(L, A);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const textura = (w, h, desenhar, rep = null) => {
    const t = document.createElement("canvas"); t.width = w; t.height = h; const p = t.getContext("2d"); desenhar(p, w, h);
    const tex = new THREE.CanvasTexture(t); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    if (rep) { tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(...rep); }
    return tex;
  };
  const texto = (p, txt, x, y, px, cor, alinha = "center") => { p.fillStyle = cor; p.font = `900 ${px}px Cena`; p.textAlign = alinha; p.textBaseline = "middle"; p.fillText(txt, x, y); };
  const placa = (w, h, tex, x, y, z, pai, ry = 0, basica = false) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), basica ? new THREE.MeshBasicMaterial({ map: tex, transparent: true }) : new THREE.MeshLambertMaterial({ map: tex, transparent: true }));
    m.position.set(x, y, z); m.rotation.y = ry; pai.add(m); return m;
  };

  const scene = new THREE.Scene();
  const DIA = new THREE.Color("#dfe8ee"), NOITE = new THREE.Color("#140d26"), AZUL_RX = new THREE.Color("#0d1b3d");
  scene.background = DIA.clone();
  const camera = new THREE.PerspectiveCamera(34, L / A, 0.1, 400);
  const sol = new THREE.DirectionalLight("#fff6e8", 2.1);
  sol.castShadow = true; sol.shadow.mapSize.set(1536, 1536); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  const ceu = new THREE.HemisphereLight("#ffffff", "#9aa3ad", 1.85);
  scene.add(sol, sol.target, ceu);
  const mundo = new THREE.Group(); scene.add(mundo);

  // ---------- chão de fora, rua e calçada ----------
  const chaoFora = caixa(200, 0.02, 200, "#cdd4da", 0, -0.02, 0, mundo);
  const rua = new THREE.Group();
  caixa(70, 0.05, 4.0, "#bfc3c9", 0, 0.025, 8.3, rua); caixa(70, 0.03, 9, "#3b4048", 0, 0.015, 14.8, rua);
  for (let x = -32; x <= 32; x += 3.4) caixa(1.4, 0.035, 0.16, "#f2f2f2", x, 0.03, 14.8, rua);
  mundo.add(achatar(rua));

  // ---------- o salão ----------
  const piso = new THREE.Mesh(new THREE.BoxGeometry(12, 0.08, 12), new THREE.MeshLambertMaterial({
    map: textura(512, 512, (p, W, H) => {
      p.fillStyle = "#efe6d4"; p.fillRect(0, 0, W, H);
      for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { p.fillStyle = (i + j) % 2 ? "#e6dbc5" : "#f3ecdd"; p.fillRect(i * W / 4, j * H / 4, W / 4, H / 4); }
      p.strokeStyle = "#d2c3a6"; p.lineWidth = 4; for (let i = 0; i <= 4; i++) { p.beginPath(); p.moveTo(i * W / 4, 0); p.lineTo(i * W / 4, H); p.stroke(); p.beginPath(); p.moveTo(0, i * H / 4); p.lineTo(W, i * H / 4); p.stroke(); }
    }, [3, 3]),
  }));
  piso.position.set(0, 0.04, 0); piso.receiveShadow = true; mundo.add(piso);

  const PAREDE = "#f1e7d6", OURO = "#c9a227", ESCURO = "#2b2f36", VINHO = "#7a1f2b", VERDE = "#2f9e44";
  const predio = new THREE.Group();
  // parede do fundo (z = -6.12) com os dois vãos das janelas: x ∈ [-3.55, -1.65] e [1.95, 3.85], y ∈ [1.2, 2.9]
  const ZF = -6.12;
  caixa(12.5, 1.2, 0.25, PAREDE, 0, 0.6, ZF, predio); caixa(12.5, 0.5, 0.25, PAREDE, 0, 3.15, ZF, predio);
  for (const [x0, x1] of [[-6.25, -3.55], [-1.65, 1.95], [3.85, 6.25]]) caixa(x1 - x0, 1.7, 0.25, PAREDE, (x0 + x1) / 2, 2.05, ZF, predio);
  // parede esquerda (x = -6.12) com o vão da porta: z ∈ [0.7, 2.3], y até 2.3
  const XE = -6.12;
  caixa(0.25, 3.4, 6.95, PAREDE, XE, 1.7, -2.775, predio); caixa(0.25, 3.4, 3.95, PAREDE, XE, 1.7, 4.275, predio);
  caixa(0.25, 1.1, 1.6, PAREDE, XE, 2.85, 1.5, predio);
  // faixa de vinho e ouro (rodapé alto) nas duas paredes
  caixa(12.2, 0.9, 0.04, VINHO, 0.05, 0.53, ZF + 0.14, predio); caixa(12.2, 0.07, 0.05, OURO, 0.05, 1.0, ZF + 0.15, predio);
  for (const [z0, z1] of [[-6.0, 0.7], [2.3, 6.0]]) { caixa(0.04, 0.9, z1 - z0, VINHO, XE + 0.14, 0.53, (z0 + z1) / 2, predio); caixa(0.05, 0.07, z1 - z0, OURO, XE + 0.15, 1.0, (z0 + z1) / 2, predio); }
  // paredes baixas da frente e da direita (corte de maquete)
  caixa(12.5, 0.9, 0.25, PAREDE, 0, 0.45, 6.12, predio); caixa(0.25, 0.9, 12.25, PAREDE, 6.12, 0.45, 0, predio);
  // batentes das janelas
  for (const x of JAN) {
    caixa(2.06, 0.1, 0.32, "#ffffff", x, 1.17, ZF, predio); caixa(2.06, 0.1, 0.32, "#ffffff", x, 2.93, ZF, predio);
    for (const s of [-1, 1]) caixa(0.1, 1.86, 0.32, "#ffffff", x + s * 0.98, 2.05, ZF, predio);
    caixa(0.06, 1.7, 0.1, "#ffffff", x, 2.05, ZF - 0.05, predio); caixa(1.9, 0.06, 0.1, "#ffffff", x, 2.05, ZF - 0.05, predio);
  }
  // batente da porta
  caixa(0.32, 0.12, 1.84, "#1f6f30", XE, 2.36, 1.5, predio); for (const s of [-1, 1]) caixa(0.32, 2.36, 0.12, "#1f6f30", XE, 1.18, 1.5 + s * 0.86, predio);
  // recepção do hotel (canto do fundo à direita), plantas e lustres de parede
  caixa(2.6, 1.05, 0.7, "#8a5a31", 4.3, PISO + 0.52, -4.6, predio); caixa(2.8, 0.08, 0.86, "#3b2414", 4.3, PISO + 1.08, -4.6, predio);
  caixa(0.5, 0.06, 0.36, OURO, 3.6, PISO + 1.14, -4.6, predio); cil(0.06, 0.06, 0.12, OURO, 5.0, PISO + 1.18, -4.6, predio, 10);
  for (const [x, z] of [[-5.4, -5.4], [5.4, 5.4], [-5.4, 5.4]]) { cil(0.3, 0.24, 0.55, "#b5673a", x, PISO + 0.27, z, predio); malha(new THREE.IcosahedronGeometry(0.55, 0), "#3f9e4d", x, PISO + 0.98, z, predio); }
  mundo.add(achatar(predio));

  const texHotel = textura(1024, 260, (p, W, H) => { p.fillStyle = VINHO; p.beginPath(); p.roundRect(0, 0, W, H, 40); p.fill(); p.strokeStyle = OURO; p.lineWidth = 14; p.stroke(); texto(p, "HOTEL", W / 2, H * 0.54, 170, "#ffd98a"); });
  placa(2.2, 0.56, texHotel, 4.3, 2.55, ZF + 0.14, mundo);
  const texSaida = textura(512, 200, (p, W, H) => { p.fillStyle = VERDE; p.beginPath(); p.roundRect(0, 0, W, H, 28); p.fill(); p.strokeStyle = "#ffffff"; p.lineWidth = 10; p.stroke(); texto(p, "SAÍDA", W / 2, H * 0.54, 120, "#ffffff"); });
  placa(1.2, 0.47, texSaida, XE + 0.15, 2.85, 1.5, mundo, Math.PI / 2, true);

  // céu das janelas: um de dia, outro de noite por cima, que aparece em f2
  const texDia = textura(256, 256, (p, W, H) => { const g = p.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#5fb8ff"); g.addColorStop(1, "#c9ecff"); p.fillStyle = g; p.fillRect(0, 0, W, H); p.fillStyle = "#fff3a6"; p.beginPath(); p.arc(W * 0.68, H * 0.3, 34, 0, Math.PI * 2); p.fill(); p.fillStyle = "#ffffffcc"; p.beginPath(); p.ellipse(W * 0.3, H * 0.62, 58, 18, 0, 0, Math.PI * 2); p.fill(); });
  const texNoite = textura(256, 256, (p, W, H) => { const g = p.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#0b1030"); g.addColorStop(1, "#2a2060"); p.fillStyle = g; p.fillRect(0, 0, W, H); p.fillStyle = "#f4f1d0"; p.beginPath(); p.arc(W * 0.3, H * 0.28, 24, 0, Math.PI * 2); p.fill(); for (let i = 0; i < 26; i++) { p.fillStyle = "#ffffff"; p.fillRect(hash(i) * W, hash(i + 40) * H * 0.8, 3, 3); } });
  const ceusNoite = [];
  for (const x of JAN) {
    const d = new THREE.Mesh(new THREE.PlaneGeometry(1.95, 1.75), new THREE.MeshBasicMaterial({ map: texDia })); d.position.set(x, 2.05, ZF - 0.14); mundo.add(d);
    const n = new THREE.Mesh(new THREE.PlaneGeometry(1.95, 1.75), new THREE.MeshBasicMaterial({ map: texNoite, transparent: true, opacity: 0 })); n.position.set(x, 2.05, ZF - 0.13); mundo.add(n); ceusNoite.push(n);
  }
  // painéis que descem e tampam as janelas (f3)
  const paineis = JAN.map((x) => { const g = new THREE.Group(); mundo.add(g); caixa(2.1, 1.9, 0.12, "#4a2a5e", 0, 0, 0, g); caixa(2.1, 0.08, 0.14, OURO, 0, 0.6, 0.01, g); caixa(2.1, 0.08, 0.14, OURO, 0, -0.6, 0.01, g); g.position.set(x, 4.6, ZF + 0.22); g.visible = false; return g; });

  // relógio de parede: mostrador, ponteiros que giram em f2, some em f3
  const relogio = new THREE.Group(); relogio.position.set(...RELOGIO); mundo.add(relogio);
  const texMostrador = textura(512, 512, (p, W, H) => {
    p.fillStyle = "#fffdf5"; p.beginPath(); p.arc(W / 2, H / 2, W / 2 - 4, 0, Math.PI * 2); p.fill();
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; p.save(); p.translate(W / 2, H / 2); p.rotate(a); p.fillStyle = "#2b2f36"; p.fillRect(-7, -W / 2 + 26, 14, i % 3 ? 30 : 54); p.restore(); }
  });
  const aro = new THREE.Mesh(new THREE.CylinderGeometry(0.72, 0.72, 0.1, 32).rotateX(Math.PI / 2), mat(OURO)); aro.castShadow = true; relogio.add(aro);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.64, 32), new THREE.MeshBasicMaterial({ map: texMostrador })); face.position.z = 0.056; relogio.add(face);
  const ponteiro = (comp, larg, cor, z) => { const g = new THREE.Group(); g.position.z = z; relogio.add(g); const m = new THREE.Mesh(new THREE.BoxGeometry(larg, comp, 0.02), basico(cor)); m.position.y = comp / 2 - 0.06; g.add(m); return g; };
  const hora = ponteiro(0.36, 0.06, "#2b2f36", 0.07), minuto = ponteiro(0.52, 0.04, "#2b2f36", 0.08);
  const pino = new THREE.Mesh(new THREE.CircleGeometry(0.05, 12), basico("#c0392b")); pino.position.z = 0.09; relogio.add(pino);

  // porta de saída: duas folhas verdes com dobradiças em z = 0.7 e z = 2.3
  const folhas = [[0.7, 1], [2.3, -1]].map(([z, s]) => {
    const g = new THREE.Group(); g.position.set(XE + 0.02, 0, z); mundo.add(g);
    const corpo = new THREE.Group(); g.add(corpo);
    caixa(0.08, 2.2, 0.78, VERDE, 0, 1.1 + PISO, s * 0.39, corpo); caixa(0.1, 0.7, 0.44, "#bfe6ff", 0, 1.6 + PISO, s * 0.39, corpo); caixa(0.12, 0.06, 0.3, "#d9d9d9", 0, 1.05 + PISO, s * 0.62, corpo);
    return { g, s };
  });
  const capacho = caixa(1.0, 0.02, 1.7, "#2f9e44", XE + 0.75, PISO + 0.01, 1.5, mundo);

  // neon: faixas no alto das paredes (apagadas de dia)
  const NEON_AM = "#ffd84d", NEON_RX = "#c77dff", NEON_AP = "#4a4452";
  const neons = [];
  const neon = (geo, x, y, z, cor) => { const m = new THREE.Mesh(geo, basico(NEON_AP)); m.position.set(x, y, z); mundo.add(m); neons.push([m, cor]); return m; };
  neon(new THREE.BoxGeometry(12, 0.09, 0.09), 0, 3.32, ZF + 0.2, NEON_AM); neon(new THREE.BoxGeometry(12, 0.07, 0.07), 0, 3.1, ZF + 0.2, NEON_RX);
  neon(new THREE.BoxGeometry(0.09, 0.09, 12), XE + 0.2, 3.32, 0, NEON_RX); neon(new THREE.BoxGeometry(0.07, 0.07, 12), XE + 0.2, 3.1, 0, NEON_AM);
  for (const x of [-4.5, -0.6, 3.2]) neon(new THREE.OctahedronGeometry(0.22, 0), x, 3.6, ZF + 0.3, x > 0 ? NEON_AM : NEON_RX);

  // ---------- o labirinto (f5): máquinas, mesas e tapetes que brotam do chão ----------
  const texTela = textura(256, 160, (p, W, H) => {
    p.fillStyle = "#101828"; p.fillRect(0, 0, W, H);
    const cores = ["#ff3b30", "#ffd60a", "#3ddc6a"];
    for (let i = 0; i < 3; i++) { p.fillStyle = "#ffffff"; p.fillRect(14 + i * 80, 24, 68, 112); texto(p, ["7", "$", "7"][i], 48 + i * 80, 84, 74, cores[i]); }
  });
  const texFicha = (cor) => textura(128, 128, (p, W, H) => { p.fillStyle = cor; p.beginPath(); p.arc(64, 64, 62, 0, Math.PI * 2); p.fill(); p.fillStyle = "#ffffff"; for (let i = 0; i < 8; i++) { p.save(); p.translate(64, 64); p.rotate((i / 8) * Math.PI * 2); p.fillRect(-7, -62, 14, 20); p.restore(); } p.beginPath(); p.arc(64, 64, 30, 0, Math.PI * 2); p.strokeStyle = "#ffffff"; p.lineWidth = 5; p.stroke(); });
  const CORES_MAQ = ["#d6283a", "#7048e8", "#e8590c", "#1c7ed6"];
  const maquina = (x, z, ry, n, comAlavanca = true) => {
    const g = new THREE.Group(); g.position.set(x, PISO, z); g.rotation.y = ry; mundo.add(g);
    const corpo = new THREE.Group(); g.add(corpo); const cor = CORES_MAQ[n % CORES_MAQ.length];
    caixa(0.66, 0.55, 0.56, ESCURO, 0, 0.27, 0, corpo); caixa(0.62, 0.8, 0.5, cor, 0, 0.95, -0.02, corpo);
    caixa(0.66, 0.2, 0.56, OURO, 0, 1.45, -0.02, corpo); caixa(0.5, 0.05, 0.22, "#1d1f23", 0, 0.58, 0.2, corpo);
    placa(0.5, 0.32, texTela, 0, 1.05, 0.235, corpo, 0, true);
    achatar(corpo);
    const luz = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), basico(n % 2 ? NEON_AM : NEON_RX)); luz.position.set(0, 1.62, -0.02); g.add(luz);
    let alavanca = null;
    if (comAlavanca) { alavanca = new THREE.Group(); alavanca.position.set(0.36, 0.95, 0); g.add(alavanca); malha(new THREE.CylinderGeometry(0.025, 0.025, 0.42, 8), "#c9ccd2", 0, 0.21, 0, alavanca); malha(new THREE.SphereGeometry(0.07, 10, 8), "#d6283a", 0, 0.44, 0, alavanca); }
    return { g, alavanca, tipo: "maq" };
  };
  const mesa = (x, z, r, cor) => {
    const g = new THREE.Group(); g.position.set(x, PISO, z); mundo.add(g);
    cil(r, r, 0.1, cor, 0, 0.78, 0, g, 28); cil(r + 0.06, r + 0.06, 0.08, "#5a3418", 0, 0.72, 0, g, 28); cil(0.12, 0.2, 0.72, "#3b2414", 0, 0.36, 0, g, 10);
    cil(r * 0.36, r * 0.36, 0.06, "#7a4a22", 0, 0.86, 0, g, 20); cil(r * 0.26, r * 0.26, 0.07, "#1d1f23", 0, 0.88, 0, g, 16);
    for (let i = 0; i < 4; i++) { const a = i * 1.7; cil(0.07, 0.07, 0.04, ["#ff3b30", "#1c7ed6", "#ffd60a", "#3ddc6a"][i], Math.cos(a) * r * 0.62, 0.85, Math.sin(a) * r * 0.62, g, 12); }
    achatar(g); return { g, tipo: "mesa" };
  };
  const tapete = (x, z, w, d, cor) => {
    const g = new THREE.Group(); g.position.set(x, PISO + 0.005, z); mundo.add(g);
    const tex = textura(256, 256, (p, W, H) => { p.fillStyle = cor; p.fillRect(0, 0, W, H); p.strokeStyle = "#ffd98a"; p.lineWidth = 6; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { p.beginPath(); p.moveTo(i * 64 + 32, j * 64 + 8); p.lineTo(i * 64 + 56, j * 64 + 32); p.lineTo(i * 64 + 32, j * 64 + 56); p.lineTo(i * 64 + 8, j * 64 + 32); p.closePath(); p.stroke(); } }, [w / 1.6, d / 1.6]);
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.02, d), new THREE.MeshLambertMaterial({ map: tex })); m.receiveShadow = true; g.add(m);
    return { g, tipo: "tapete" };
  };
  const ZS_A = [-0.3, 0.4, 1.1, 1.8, 2.5, 3.2, 3.9], ZS_B = [-2.5, -1.8, -1.1, -0.4, 0.3, 1.0, 1.7], ZS_C = [-4.7, -4.0, -3.3, -2.6, -1.9, -1.2];
  const obstaculos = [
    tapete(-0.6, 1.8, 1.6, 5.6, "#8f1d2c"), tapete(-3.0, -0.4, 1.6, 5.6, "#3b1f6e"), tapete(1.8, -3.0, 1.6, 4.8, "#123c7a"),
    ...ZS_A.map((z, n) => maquina(-0.6, z, Math.PI / 2, n)),
    ...ZS_B.map((z, n) => maquina(-3.0, z, Math.PI / 2, n + 1)),
    ...ZS_C.map((z, n) => maquina(1.8, z, -Math.PI / 2, n + 2)),
    mesa(-4.6, 3.9, 0.8, "#1b7a3c"), mesa(-4.6, -3.9, 0.8, "#1b7a3c"), mesa(-1.8, -5.0, 0.7, "#1b7a3c"), mesa(3.9, 3.0, 0.8, "#1b7a3c"),
  ];
  // ordem de dominó: do mais perto do grupo (x ≈ 1.5, z ≈ 1.5) para o mais longe
  const quandoBrota = new Map();
  [...obstaculos].sort((a, b) => Math.hypot(a.g.position.x - 1.5, a.g.position.z - 1.5) - Math.hypot(b.g.position.x - 1.5, b.g.position.z - 1.5))
    .forEach((o, n, todos) => quandoBrota.set(o, (o.tipo === "tapete" ? tTransforma - 0.1 : tTransforma + 0.05) + (n / todos.length) * (tLabirinto - tTransforma + 0.1)));
  const maqP1 = obstaculos.find((o) => o.tipo === "maq" && Math.abs(o.g.position.x - MAQ_P1[0]) < 0.01 && Math.abs(o.g.position.z - MAQ_P1[1]) < 0.01);

  // ---------- raio-x (f6): carteira, nota de cem e fichas ----------
  const raio = new THREE.Group(); raio.position.set(RX, 0, 0); mundo.add(raio);
  const chaoRx = new THREE.Mesh(new THREE.CircleGeometry(6, 48).rotateX(-Math.PI / 2), mat("#16295a")); chaoRx.receiveShadow = true; raio.add(chaoRx);
  const feltro = cil(1.9, 1.9, 0.06, "#1b7a3c", 0, 0.03, 0, raio, 40); feltro.material = mat("#1b7a3c");
  const carteira = new THREE.Group(); carteira.position.set(0, 0.95, 0); raio.add(carteira);
  malha(new RoundedBoxGeometry(1.7, 1.05, 0.09, 2, 0.04), "#7a4a22", 0, 0, -0.1, carteira); malha(new RoundedBoxGeometry(1.7, 1.05, 0.09, 2, 0.04), "#8f5a2b", 0, 0, 0.12, carteira);
  caixa(1.72, 0.08, 0.32, "#5a3418", 0, -0.5, 0.01, carteira);
  for (const s of [-1, 1]) caixa(0.08, 1.0, 0.3, "#5a3418", s * 0.82, 0, 0.01, carteira);
  caixa(1.5, 0.03, 0.02, "#e0b070", 0, 0.42, 0.17, carteira); // costura
  const texNota = textura(512, 240, (p, W, H) => {
    p.fillStyle = "#2f9e44"; p.fillRect(0, 0, W, H); p.strokeStyle = "#b2f2bb"; p.lineWidth = 10; p.strokeRect(14, 14, W - 28, H - 28);
    p.fillStyle = "#237a35"; p.beginPath(); p.arc(W * 0.17, H / 2, 52, 0, Math.PI * 2); p.fill();
    texto(p, "R$ 100", W * 0.63, H / 2 + 6, 96, "#ffffff"); texto(p, "100", W * 0.17, H / 2 + 4, 44, "#b2f2bb");
  });
  const nota = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.66), new THREE.MeshLambertMaterial({ map: texNota, side: THREE.DoubleSide })); nota.castShadow = true; raio.add(nota);
  const CORES_F = ["#e03131", "#1c7ed6", "#f2c94c", "#2f9e44", "#7048e8"];
  const matsF = CORES_F.map((c) => [mat(c), new THREE.MeshLambertMaterial({ map: texFicha(c) }), new THREE.MeshLambertMaterial({ map: texFicha(c) })]);
  const geoF = new THREE.CylinderGeometry(0.2, 0.2, 0.07, 24);
  const PILHAS = [[-0.8, -0.35], [-0.25, 0.45], [0.35, -0.3], [0.85, 0.4], [0.05, -0.9], [-0.95, 0.65]];
  const NF = 42;
  const fichas = Array.from({ length: NF }, (_, i) => {
    const m = new THREE.Mesh(geoF, matsF[i % CORES_F.length]); m.castShadow = true; m.visible = false; raio.add(m);
    const pilha = i % PILHAS.length, nivel = Math.floor(i / PILHAS.length);
    const voo = 0.5 + 0.3 * hash(i + 7), t0 = tExplode + 0.02 * i;
    return { m, alvo: [PILHAS[pilha][0], 0.095 + nivel * 0.072, PILHAS[pilha][1]], dir: [(hash(i) - 0.5) * 3.2, 1.2 + 1.6 * hash(i + 3), (hash(i + 5) - 0.5) * 1.6], t0, voo };
  });

  // ---------- fachada e torre (f8), só quando a câmera sai do salão ----------
  const fachada = new THREE.Group(); mundo.add(fachada); fachada.visible = false;
  const texTorre = textura(512, 512, (p, W, H) => {
    p.fillStyle = "#2a2342"; p.fillRect(0, 0, W, H);
    for (let i = 0; i < 8; i++) for (let j = 0; j < 10; j++) { const k = hash(i * 13 + j * 7); p.fillStyle = k > 0.35 ? (k > 0.8 ? "#ffe8a3" : "#ffc861") : "#3c3460"; p.fillRect(14 + i * 62, 12 + j * 50, 40, 30); }
  }, [1, 1]);
  const matTorre = new THREE.MeshBasicMaterial({ map: texTorre });
  const torre = new THREE.Mesh(new THREE.BoxGeometry(12.3, 12, 12.3), [matTorre, matTorre, mat("#3a3158"), mat("#3a3158"), matTorre, matTorre]);
  torre.position.set(0, 3.4 + 6, 0); fachada.add(torre);
  caixa(12.8, 0.5, 12.8, "#c9a227", 0, 15.65, 0, fachada); // coroa da torre
  // térreo: frente e direita inteiras, com a entrada de vidro e a marquise de lâmpadas
  caixa(12.5, 3.4, 0.25, "#6b2333", 0, 1.7, 6.14, fachada); caixa(0.25, 3.4, 12.5, "#6b2333", 6.14, 1.7, 0, fachada);
  caixa(3.2, 2.4, 0.1, "#9fd3ff", 1.0, 1.2, 6.28, fachada); caixa(4.2, 0.22, 1.6, OURO, 1.0, 2.75, 7.0, fachada);
  const lampadas = Array.from({ length: 14 }, (_, i) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 6), basico("#fff3c4")); m.position.set(-1.1 + i * 0.32, 2.62, 7.82); fachada.add(m); return m; });
  // letreiro CASINO no alto: cada letra acende numa palavra
  const letraTex = (ch, aceso) => textura(256, 320, (p, W, H) => {
    p.clearRect(0, 0, W, H); p.font = "900 290px Cena"; p.textAlign = "center"; p.textBaseline = "middle"; p.lineJoin = "round";
    if (aceso) { p.shadowColor = "#ff4fd8"; p.shadowBlur = 40; p.fillStyle = "#ffe6ff"; p.fillText(ch, W / 2, H / 2 + 10); p.shadowBlur = 0; p.lineWidth = 10; p.strokeStyle = "#ff4fd8"; p.strokeText(ch, W / 2, H / 2 + 10); p.fillStyle = "#fff7ff"; p.fillText(ch, W / 2, H / 2 + 10); }
    else { p.lineWidth = 10; p.strokeStyle = "#5a4a6e"; p.strokeText(ch, W / 2, H / 2 + 10); p.fillStyle = "#2e2440"; p.fillText(ch, W / 2, H / 2 + 10); }
  });
  caixa(12.0, 2.9, 0.3, "#1d1630", 0, 17.4, 6.0, fachada); for (const x of [-4, 4]) caixa(0.25, 1.4, 0.25, ESCURO, x, 16.2, 6.0, fachada);
  const letras = [..."CASINO"].map((ch, i) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.75, 2.2), new THREE.MeshBasicMaterial({ map: letraTex(ch, false), transparent: true }));
    m.position.set(-4.6 + i * 1.84, 17.45, 6.17); fachada.add(m);
    return { m, off: m.material.map, on: letraTex(ch, true) };
  });
  // palmeiras e prédios vizinhos
  const palmeira = (x, z) => { const g = new THREE.Group(); g.position.set(x, 0, z); fachada.add(g); for (let i = 0; i < 6; i++) cil(0.16 - i * 0.012, 0.17 - i * 0.012, 0.7, "#8a5a31", Math.sin(i * 0.3) * 0.25, 0.35 + i * 0.68, 0, g, 7); for (let i = 0; i < 6; i++) { const f = malha(new THREE.ConeGeometry(0.28, 2.0, 5), "#2f9e44", 0, 0, 0, g); f.position.set(Math.cos(i) * 0.7, 4.2, Math.sin(i) * 0.7); f.rotation.set(Math.sin(i) * 1.2, 0, -Math.cos(i) * 1.2); } };
  palmeira(-4.5, 9.0); palmeira(6.8, 9.2); palmeira(9.5, 4.0);
  for (const [x, z, h] of [[-15, -4, 18], [16, -6, 22], [-14, -18, 26]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(8, h, 8), [matTorre, matTorre, mat("#2a2342"), mat("#2a2342"), matTorre, matTorre]); m.position.set(x, h / 2, z); fachada.add(m); }
  const moedasTeto = Array.from({ length: 16 }, () => { const m = cil(0.36, 0.36, 0.08, "#f2c94c", 0, 0, 0, fachada, 18); m.material = basico("#ffd43b"); m.visible = false; return m; });

  // ---------- elenco ----------
  const loader = new GLTFLoader();
  const MOD = ["male-a", "female-a", "male-b", "female-b", "male-c", "female-c", "male-e", "female-d", "male-f", "female-e", "male-g", "female-f"];
  const bases = {};
  for (const n of new Set([...MOD, "male-d"])) bases[n] = await loader.loadAsync(`${MC}character-${n}.glb`);
  const ESCALA = 1.75;
  const criar = (nome) => {
    const gl = bases[nome], raiz = SkeletonUtils.clone(gl.scene);
    raiz.traverse((n) => { if (!n.isMesh) return; n.castShadow = n.receiveShadow = true; n.frustumCulled = false; });
    const g = new THREE.Group(); g.add(raiz); mundo.add(g); g.visible = false;
    const mixer = new THREE.AnimationMixer(raiz), clipes = Object.fromEntries(gl.animations.map((c) => [c.name, c])), cache = {};
    const acao = (n) => cache[n] || (cache[n] = mixer.clipAction(clipes[n]));
    const ossos = Object.fromEntries(["leg-left", "leg-right", "torso", "arm-left", "arm-right", "head"].map((n) => [n, raiz.getObjectByName(n)]));
    const escalas = Object.fromEntries(Object.entries(ossos).map(([n, o]) => [n, o.scale.clone()]));
    return { g, raiz, mixer, acao, ossos, escalas };
  };
  const gente = MOD.map((n) => criar(n));
  const P1 = gente[0], garcom = criar("male-d");
  const todos = [...gente, garcom];
  // o: {x, z, r, anim, de, fase, y, s}
  const posar = (p, o, t) => {
    p.g.visible = true;
    p.g.position.set(o.x, o.y ?? PISO, o.z);
    p.g.rotation.set(0, o.r ?? 0, 0);
    p.g.scale.setScalar(Math.max(0.001, o.s ?? 1));
    p.mixer.stopAllAction();
    for (const [n, os] of Object.entries(p.ossos)) os.scale.copy(p.escalas[n]);
    const a = p.acao(o.anim || "idle"); a.play();
    const d = a.getClip().duration; a.time = d > 0 ? (o.parado ? d * 0.45 : (Math.max(0, t - (o.de ?? 0)) + (o.fase ?? 0)) % d) : 0;
    p.mixer.update(0);
    for (const n of ["leg-left", "leg-right"]) p.ossos[n].scale.y *= 1.7;
    p.ossos.torso.scale.y *= 1.3;
    for (const n of ["arm-left", "arm-right"]) p.ossos[n].scale.y /= 1.3;
    p.ossos.head.scale.y /= 1.3; p.ossos.head.scale.multiplyScalar(0.85);
    p.raiz.scale.setScalar(ESCALA); p.raiz.position.y = 0.176 * 0.7 * ESCALA;
  };
  const trajeto = (pts, t0, v, t) => {
    const seg = []; let tot = 0;
    for (let i = 0; i + 1 < pts.length; i++) { const d = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]); seg.push(d); tot += d; }
    let s = lim((t - t0) * v / tot) * tot; const andando = t >= t0 && s < tot;
    let i = 0; while (i < seg.length - 1 && s > seg[i]) { s -= seg[i]; i++; }
    const k = seg[i] > 0 ? Math.min(1, s / seg[i]) : 1, [a, b] = [pts[i], pts[i + 1]];
    return { x: lerp(a[0], b[0], k), z: lerp(a[1], b[1], k), r: Math.atan2(b[0] - a[0], b[1] - a[1]), andando, chega: t0 + tot / v };
  };
  const andar = (p, pts, t0, v, t, rFim, fase = 0, correndo = false) => {
    const q = trajeto(pts, t0, v, t);
    posar(p, { x: q.x, z: q.z, r: q.andando || rFim === undefined ? q.r : rFim, anim: q.andando ? (correndo ? "sprint" : "walk") : "idle", de: q.andando ? t0 : q.chega, fase }, t);
    return q;
  };

  // onde cada um está
  const CASA = [[-1.6, 0.4], [-0.4, 1.8], [0.8, 0.6], [-2.6, 2.6], [1.6, 2.4], [0.2, 3.4], [-1.2, 3.6], [2.4, 1.0], [-3.4, 0.9], [1.0, -0.8], [-0.6, -0.6], [2.8, 3.2]];
  const ordemPorta = CASA.map((c, i) => [Math.hypot(c[0] - PORTA[0], c[1] - PORTA[1]), i]).sort((a, b) => a[0] - b[0]).map(([, i]) => i);
  // f4: grupo de 8 (duas fileiras de quatro) anda reto para a porta, vista de cima
  const GRUPO = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => [2.5 + Math.floor(i / 4) * 0.75, 0.45 + (i % 4) * 0.7]);
  const xFimF4 = (i) => GRUPO[i][0] - 2.3;
  // f5: o laço amarelo que nunca chega à porta
  const LACO = [[0.6, 1.5], [0.6, 4.9], [-1.8, 4.9], [-1.8, -3.3], [0.6, -3.3], [0.6, 1.5]];
  const lacoDe = (i) => {
    const [x0, z0] = [xFimF4(i), GRUPO[i][1]], volta = z0 >= 1.5 ? LACO : [...LACO].reverse(), lado = (i % 4 - 1.5) * 0.18;
    const pts = [[x0, z0], [0.6 + lado, z0]];
    for (let k = 1; k < volta.length; k++) pts.push([volta[k][0] + lado, volta[k][1] + lado]);
    return pts;
  };
  // f7: quem joga nas outras máquinas
  const JOGAM = [[1, [0.0, 2.5]], [2, [0.0, 1.1]], [3, [-2.4, 1.0]], [4, [1.2, -2.6]], [5, [-2.4, -1.1]]];
  const ESTA_P1 = [MAQ_P1[0] + 0.62, MAQ_P1[1]];

  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");
  const interrogas = []; // [boneco, k]
  const pufs = []; // [x, y, z, k]

  const neonK = (t) => (t >= IN(6) ? 1 : suave(entre(t, tTambem - 0.04, tTambem + 0.22)));
  const mundoEm = (t) => {
    for (const p of todos) p.g.visible = false;
    interrogas.length = 0; pufs.length = 0;
    fichas.forEach((f) => (f.m.visible = false)); moedasTeto.forEach((m) => (m.visible = false));
    for (const o of obstaculos) o.g.visible = false;
    paineis.forEach((p) => (p.visible = false));
    relogio.visible = t < tRelogios + 0.25;
    nota.visible = false;

    // luz: dia até o "também"; depois, neon e noite
    const kn = neonK(t);
    scene.background.copy(DIA).lerp(NOITE, kn);
    chaoFora.material.color.set("#cdd4da").lerp(new THREE.Color("#1c1630"), kn);
    ceu.color.set("#ffffff").lerp(new THREE.Color("#c3a8ff"), kn); ceu.groundColor.set("#9aa3ad").lerp(new THREE.Color("#3a2a55"), kn);
    ceu.intensity = lerp(1.85, 1.25, kn); sol.color.set("#fff6e8").lerp(new THREE.Color("#ffc98a"), kn); sol.intensity = lerp(2.1, 1.35, kn);
    for (const [m, cor] of neons) { m.material.color.set(NEON_AP).lerp(new THREE.Color(cor), kn); if (m.geometry.type === "OctahedronGeometry") m.visible = kn > 0.02; }
    ceusNoite.forEach((m) => (m.material.opacity = suave(entre(t, tOlham, tFora))));

    // relógio: 10h10 parado; em f2 os ponteiros disparam; em f3 encolhe e some
    const giro = t < IN(2) ? 0 : Math.pow(Math.max(0, t - IN(2)), 1.6) * 9;
    minuto.rotation.z = rad(-60) - giro; hora.rotation.z = rad(-305) - giro / 12;
    relogio.scale.setScalar(t < tRelogios ? 1 + 0.05 * pulso(t, IN(2), 0.3) : Math.max(0.001, 1 - suave(entre(t, tRelogios, tRelogios + 0.22))));
    if (t >= tRelogios + 0.12 && t < tRelogios + 0.6) pufs.push([RELOGIO[0], RELOGIO[1], RELOGIO[2] + 0.3, entre(t, tRelogios + 0.12, tRelogios + 0.6)]);
    // painéis tampam as janelas no "janelas"
    if (t >= tJanelas - 0.05 && t < IN(6) || t >= IN(7)) paineis.forEach((p, i) => { p.visible = true; const k = t >= IN(7) ? 1 : suave(entre(t, tJanelas - 0.05 + i * 0.08, tJanelas + 0.3 + i * 0.08)); p.position.y = lerp(4.6, 2.05, k); });

    // porta: aberta no quadro 0 e bate com um tranco; abre de novo no "fora" (gente saindo)
    let ang = 0;
    if (t < IN(2)) { const k = entre(t, 0, 0.2); ang = k < 1 ? lerp(rad(70), 0, k * k) : rad(4) * Math.exp(-(t - 0.2) * 14) * Math.sin((t - 0.2) * 40); }
    else if (t < IN(3)) ang = rad(78) * suave(entre(t, tFora - 0.25, tFora + 0.1));
    folhas.forEach((f) => (f.g.rotation.y = f.s * ang));

    // obstáculos do labirinto, de f5 até o fim (menos no raio-x)
    if (t >= tTransforma - 0.2 && (t < IN(6) || t >= IN(7))) for (const o of obstaculos) {
      const t0 = quandoBrota.get(o); if (t < t0 && t < IN(6)) continue;
      o.g.visible = true; const k = t >= IN(7) ? 1 : Math.max(0.001, voltar(entre(t, t0, t0 + 0.22)));
      if (o.tipo === "tapete") o.g.scale.set(k, 1, k); else o.g.scale.set(1, k, 1);
      if (o.alavanca) o.alavanca.rotation.x = 0;
    }

    if (t < IN(2)) {
      // f1: todos no salão, olhando em volta; a porta bate
      CASA.forEach(([x, z], i) => {
        posar(gente[i], { x, z, r: rad(60 + hash(i) * 240), anim: "idle", fase: hash(i) * 2 }, t);
        gente[i].ossos.head.rotation.y += 0.7 * Math.sin(t * 3.2 + i * 1.3);
        if (i % 4 === 1 && t > 0.35 + (i % 3) * 0.2) interrogas.push([gente[i], surge(t, 0.35 + (i % 3) * 0.2)]);
      });
    } else if (t < IN(3)) {
      // f2: olham o pulso; desde o "vida", fila para a porta
      CASA.forEach(([x, z], i) => {
        const k = ordemPorta.indexOf(i), t0 = tVida + k * 0.1;
        if (t < t0) { posar(gente[i], { x, z, r: rad(60 + hash(i) * 240), anim: t >= tLembram - 0.25 ? "interact-left" : "idle", de: tLembram - 0.25, fase: hash(i) }, t); return; }
        const q = andar(gente[i], [[x, z], [-4.4 + k * 0.05, PORTA[1] + (k % 2 ? 0.25 : -0.25)], [-8.5, PORTA[1]]], t0, 2.6, t, undefined, hash(i), true);
        if (q.x < -6.6) gente[i].g.visible = false;
      });
    } else if (t < IN(4)) {
      // f3: de volta ao salão, olhando para o fundo
      CASA.forEach(([x, z], i) => posar(gente[i], { x, z: z + 0.6, r: Math.PI + (hash(i) - 0.5) * 0.6, anim: "idle", fase: hash(i) * 2 }, t));
    } else if (t < IN(5)) {
      // f4: o grupo anda reto para a porta
      GRUPO.forEach(([x, z], i) => andar(gente[i], [[x, z], [xFimF4(i), z]], IN(4) + 0.05 + i * 0.03, 2.3 / (IN(5) - IN(4) - 0.1), t, -Math.PI / 2, hash(i)));
    } else if (t < IN(6)) {
      // f5: viram para os lados e dão voltas sem chegar à porta
      GRUPO.forEach((_, i) => andar(gente[i], lacoDe(i), tTransforma + 0.12 + i * 0.07, 2.1, t, undefined, hash(i)));
    } else if (t < IN(7)) {
      rua.visible = chaoFora.visible = false;
      // f6: raio-x da nota; a nota sobe devagar, o feixe corta, vira fichas
      const kN = suave(entre(t, IN(6) + 0.1, tDoi + 0.1));
      nota.visible = t < tExplode;
      nota.position.set(0, lerp(0.95, 1.95, kN), 0.01); nota.rotation.set(0, 0.12 * Math.sin(t * 1.3), 0.04 * Math.sin(t * 2.1));
      if (t >= tEntao && t < tExplode) nota.position.x = 0.03 * Math.sin(t * 120);
      carteira.scale.setScalar(Math.max(0.001, 1 - suave(entre(t, tExplode, tExplode + 0.3))));
      feltro.scale.setScalar(Math.max(0.001, voltar(entre(t, tExplode + 0.05, tExplode + 0.35))));
      for (const f of fichas) {
        if (t < f.t0) continue;
        f.m.visible = true;
        const k = entre(t, f.t0, f.t0 + f.voo), [ax, ay, az] = f.alvo;
        const x = lerp(0, ax, k) + f.dir[0] * Math.sin(Math.PI * k) * 0.5, z = lerp(0, az, k) + f.dir[2] * Math.sin(Math.PI * k) * 0.5;
        let y = lerp(1.95, ay, k) + f.dir[1] * Math.sin(Math.PI * k);
        const tb = t - (f.t0 + f.voo); if (tb > 0) y = ay + 0.16 * Math.abs(Math.sin(tb * 18)) * Math.exp(-tb * 9);
        f.m.position.set(x, y, z);
        f.m.rotation.set(k < 1 ? t * 11 + f.t0 * 7 : 0, k < 1 ? t * 5 : hash(f.t0) * 3, k < 1 ? t * 7 : 0);
      }
    } else {
      // f7 e f8: o salão já é cassino
      JOGAM.forEach(([i, [x, z]]) => posar(gente[i], { x, z, r: x < -1 ? -Math.PI / 2 : x > 1 ? Math.PI / 2 : -Math.PI / 2, anim: "interact-right", fase: hash(i) * 2 }, t));
      for (const o of obstaculos) if (o.alavanca && o !== maqP1) o.alavanca.rotation.x = 0.5 * Math.max(0, Math.sin(t * 4 + o.g.position.z * 3));
      const cansado = t >= tCansam - 0.05 && t < tGraca;
      if (t < tCansam - 0.05 || t >= tGraca + 0.6) posar(P1, { x: ESTA_P1[0], z: ESTA_P1[1], r: -Math.PI / 2, anim: "interact-right", fase: 0.3 }, t);
      else if (cansado) {
        posar(P1, { x: ESTA_P1[0], z: ESTA_P1[1], r: -Math.PI / 2 + 0.3, anim: "idle", fase: 0.2 }, t);
        const k = suave(entre(t, tCansam - 0.05, tCansam + 0.3));
        P1.ossos.torso.rotation.x += 0.35 * k; P1.ossos.head.rotation.x += 0.45 * k;
        P1.ossos["arm-left"].rotation.x += 0.2 * k; P1.ossos["arm-right"].rotation.x += 0.2 * k;
      } else posar(P1, { x: ESTA_P1[0], z: ESTA_P1[1], r: -Math.PI / 2 + 0.3, anim: "jump", de: tGraca }, t);
      if (maqP1 && t >= tGraca + 0.6) maqP1.alavanca.rotation.x = 0.7 * Math.max(0, Math.sin((t - tGraca - 0.6) * 5));
      {
        // o garçom chega correndo com a bandeja
        const q = andar(garcom, [[5.2, 4.6], [ESTA_P1[0] + 0.85, ESTA_P1[1] + 0.35]], tJogar - 0.15, 4.4, t, -Math.PI / 2 - 0.6, 0.1, true);
        bandeja.visible = true; void q;
      }
      // a taça vai da bandeja à mão
      const kt = entre(t, tBebida - 0.05, tBebida + 0.3);
      if (t >= tBebida - 0.05) {
        taca.visible = true;
        const mao = [ESTA_P1[0] - 0.1, PISO + 1.0, ESTA_P1[1] + 0.34];
        const deB = taca0.getWorldPosition(new THREE.Vector3());
        taca.position.set(lerp(deB.x, mao[0], kt), lerp(deB.y, mao[1], kt) + 0.35 * Math.sin(Math.PI * kt), lerp(deB.z, mao[2], kt));
        if (t >= tGraca && t < tGraca + 0.6) taca.position.y += 0.9 * Math.sin(Math.PI * entre(t, tGraca, tGraca + 0.6));
        taca0.visible = kt <= 0;
      }
      // f8: moedas saltam da máquina
      if (t >= IN(8)) moedasMaq.forEach((m, n) => { const t0 = IN(8) + n * 0.07, k = entre(t, t0, t0 + 0.55); if (k <= 0 || k >= 1) return; m.visible = true; m.position.set(MAQ_P1[0] + 0.45 + 0.6 * k, PISO + 0.6 + 1.4 * Math.sin(Math.PI * k), MAQ_P1[1] + (hash(n) - 0.5) * 0.8 * k); m.rotation.set(t * 9, 0, t * 6); });
    }

    // a fachada aparece quando a câmera sai do prédio no f8
    const cp = camera.position, fora = cp.z > 6.5 || cp.x > 6.5 || cp.y > 16;
    fachada.visible = t >= tVoce8 && fora;
    if (fachada.visible) {
      letras.forEach((l, i) => { const ti = tInventar + (i / 6) * (tCassino - tInventar - 0.05); l.m.material.map = t >= ti ? l.on : l.off; l.m.scale.setScalar(t >= ti ? 1 + 0.12 * pulso(t, ti, 0.2) + 0.06 * pulso(t, tCassino, 0.3) : 1); });
      lampadas.forEach((m, i) => m.material.color.set((Math.floor(t * 6) + i) % 2 ? "#fff3c4" : "#8a6a2a"));
      moedasTeto.forEach((m, n) => { const t0 = tLas - 0.25 + n * 0.06, k = entre(t, t0, t0 + 1.4); if (k <= 0) return; m.visible = true; m.position.set((hash(n) - 0.5) * 10, 16 + 9 * saida(k), (hash(n + 9) - 0.5) * 8); m.rotation.set(Math.PI / 2, t * 6 + n, 0); });
    }
  };

  // bandeja do garçom, taças e moedas da máquina
  const bandeja = new THREE.Group(); garcom.g.add(bandeja); bandeja.position.set(-0.4, 1.5, 0.14); bandeja.visible = false;
  cil(0.34, 0.34, 0.03, "#d9dde3", 0, 0, 0, bandeja, 20);
  const fazTaca = (pai) => { const g = new THREE.Group(); pai.add(g); cil(0.08, 0.05, 0.16, "#ffffff", 0, 0.12, 0, g, 10).material = basico("#ffd166"); cil(0.012, 0.012, 0.1, "#e6f4ff", 0, 0.02, 0, g, 6); cil(0.05, 0.05, 0.01, "#e6f4ff", 0, -0.03, 0, g, 10); return g; };
  const taca0 = fazTaca(bandeja); taca0.position.set(0.08, 0.04, 0.05);
  for (const [x, z] of [[-0.14, 0.08], [0.0, -0.16]]) fazTaca(bandeja).position.set(x, 0.04, z);
  const taca = fazTaca(mundo); taca.visible = false;
  const moedasMaq = Array.from({ length: 10 }, () => { const m = cil(0.1, 0.1, 0.03, "#f2c94c", 0, 0, 0, mundo, 14); m.material = basico("#ffd43b"); m.visible = false; return m; });
  const esconderExtras = () => { bandeja.visible = false; taca0.visible = true; rua.visible = chaoFora.visible = true; taca.visible = false; moedasMaq.forEach((m) => (m.visible = false)); };

  // ---------- câmera: cada plano começa num corte; dentro dele, interpola entre duas poses ----------
  const P = (az, el, d, alvo, fov = 34) => ({ az, el, d, alvo, fov });
  const mix = (a, b, k) => P(lerp(a.az, b.az, k), lerp(a.el, b.el, k), Math.exp(lerp(Math.log(a.d), Math.log(b.d), k)), a.alvo.map((v, n) => lerp(v, b.alvo[n], k)), lerp(a.fov, b.fov, k));
  const TOPO = (x, d, el = 66) => P(90, el, d, [x, 0, 1.0]);
  // [início, pose a, pose b, duração da interpolação (opcional), chicote]
  const PLANOS = [
    [0, P(36, 30, 19, [-3.3, 1.3, 1.5]), P(32, 28, 16.5, [-3.5, 1.3, 1.5])],
    [IN(2) - 0.05, P(4, 8, 9.2, [1.85, 2.1, -5.9]), P(2, 6, 8.2, [1.9, 2.1, -5.9]), null, true],
    [tLembram - 0.06, P(40, 34, 21, [-1.6, 1.0, 1.2]), P(46, 36, 19.5, [-2.2, 1.0, 1.3])],
    [IN(3) - 0.04, P(6, 14, 21, [0.15, 2.1, -5.6]), P(9, 17, 23, [0.15, 2.1, -5.4])],
    [IN(4) - 0.04, TOPO(-1.1, 34), TOPO(-1.1, 32.5), null, true],
    [IN(5) - 0.04, TOPO(-1.0, 33, 68), TOPO(-0.9, 31.5, 70)],
    [IN(6) - 0.04, P(0, 6, 8.2, [RX, 1.6, 0]), P(0, 6, 7.2, [RX, 1.7, 0])],
    [tEntao - 0.04, P(0, 10, 7.0, [RX, 1.85, 0]), P(0, 12, 6.6, [RX, 1.85, 0])],
    [tExplode + 0.2, P(12, 26, 7.0, [RX, 0.7, 0]), P(18, 30, 6.2, [RX, 0.6, 0])],
    [IN(7) - 0.04, P(-24, 11, 9.6, [ESTA_P1[0] + 0.55, 1.05, ESTA_P1[1] + 0.1]), P(-30, 12, 8.8, [ESTA_P1[0] + 0.55, 1.05, ESTA_P1[1] + 0.1]), null, true],
    [IN(8) - 0.04, P(-22, 12, 4.8, [ESTA_P1[0] + 0.1, 1.35, ESTA_P1[1]]), P(-22, 12, 4.6, [ESTA_P1[0] + 0.1, 1.35, ESTA_P1[1]])],
    [tVoce8 - 0.05, P(-22, 12, 4.6, [ESTA_P1[0] + 0.1, 1.35, ESTA_P1[1]]), P(26, 12, 62, [0.4, 11.6, 0]), 1.35],
    [tVoce8 + 1.3, P(26, 12, 62, [0.4, 11.6, 0]), P(30, 12, 60, [0.4, 11.8, 0])],
  ];
  const plano = (t) => { let i = 0; while (i + 1 < PLANOS.length && t >= PLANOS[i + 1][0]) i++; return i; };
  const pose = (t) => {
    const i = plano(t), [de, a, b, dur] = PLANOS[i], ate = dur ? de + dur : PLANOS[i + 1] ? PLANOS[i + 1][0] : DUR;
    return mix(a, b, dur ? saida(entre(t, de, ate)) : suave(entre(t, de, ate)));
  };
  const enquadrar = (p, tremor = 0) => {
    const az = rad(p.az), el = rad(p.el), alvo = new THREE.Vector3(...p.alvo);
    camera.fov = p.fov; camera.updateProjectionMatrix();
    camera.position.set(alvo.x + p.d * Math.cos(el) * Math.sin(az), alvo.y + p.d * Math.sin(el) + tremor, alvo.z + p.d * Math.cos(el) * Math.cos(az));
    camera.lookAt(alvo.x, alvo.y + tremor, alvo.z); camera.updateMatrixWorld();
    const meia = Math.min(18, Math.max(6, p.d * 0.6));
    sol.target.position.set(alvo.x, 0, alvo.z); sol.position.set(alvo.x + 6, 14, alvo.z + 7);
    Object.assign(sol.shadow.camera, { left: -meia, right: meia, top: meia, bottom: -meia, near: 1, far: 80 }); sol.shadow.camera.updateProjectionMatrix();
  };

  // ---------- desenho 2D ----------
  const retangulo = (x, y, w, h, r, cor, borda, lw = 8) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, Math.min(r, w / 2, h / 2)); c.fillStyle = cor; c.fill(); if (lw > 0) { c.lineWidth = lw; c.strokeStyle = borda; c.stroke(); } };
  const escrever = (txt, x, y, px, cor, contorno = "#10151d", grossura = 12, alinha = "center") => {
    c.font = `900 ${px}px Cena`; c.textAlign = alinha; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = grossura; c.strokeStyle = contorno; if (grossura > 0) c.strokeText(txt, x, y); c.fillStyle = cor; c.fillText(txt, x, y);
  };
  const em = (x, y, k, giro, desenhar) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(Math.max(0.001, k), Math.max(0.001, k)); desenhar(); c.restore(); };
  function surge(t, t0, d = 0.26) { return voltar(lim((t - t0) / d)); }
  const projetar = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x * 0.5 + 0.5) * L, (-p.y * 0.5 + 0.5) * A]; };
  const brilho = (x, y, r, a, cor = "255,248,200") => { c.save(); c.translate(x, y); c.fillStyle = `rgba(${cor},${a})`; c.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.18 : r, g = (i / 8) * Math.PI * 2; c.lineTo(Math.cos(g) * q, Math.sin(g) * q); } c.closePath(); c.fill(); c.restore(); };
  const puf = (x, y, k) => { for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2, r = 14 + 70 * k; c.beginPath(); c.arc(x + Math.cos(a) * r, y + Math.sin(a) * r * 0.8, 26 * (1 - k) + 8, 0, Math.PI * 2); c.fillStyle = `rgba(255,255,255,${0.95 * (1 - k)})`; c.fill(); } };
  // ícones da pílula, desenhados (sem emoji de fonte)
  const icone = (tipo, r) => {
    if (tipo === "x") { c.beginPath(); c.arc(0, 0, r, 0, Math.PI * 2); c.fillStyle = "#ffffff"; c.fill(); c.strokeStyle = "#ff3b30"; c.lineWidth = r * 0.3; c.lineCap = "round"; c.beginPath(); c.moveTo(-r * 0.42, -r * 0.42); c.lineTo(r * 0.42, r * 0.42); c.moveTo(r * 0.42, -r * 0.42); c.lineTo(-r * 0.42, r * 0.42); c.stroke(); }
    if (tipo === "ok") { c.beginPath(); c.arc(0, 0, r, 0, Math.PI * 2); c.fillStyle = "#ffffff"; c.fill(); c.strokeStyle = "#2f9e44"; c.lineWidth = r * 0.3; c.lineCap = "round"; c.lineJoin = "round"; c.beginPath(); c.moveTo(-r * 0.48, 0); c.lineTo(-r * 0.12, r * 0.38); c.lineTo(r * 0.5, -r * 0.38); c.stroke(); }
    if (tipo === "eng") { c.fillStyle = "#ffffff"; c.beginPath(); for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2, q = i % 2 ? r * 0.72 : r; c.lineTo(Math.cos(a) * q, Math.sin(a) * q); } c.closePath(); c.fill(); c.beginPath(); c.arc(0, 0, r * 0.32, 0, Math.PI * 2); c.fillStyle = "#1c7ed6"; c.fill(); }
    if (tipo === "trofeu") { c.fillStyle = "#10151d"; c.beginPath(); c.moveTo(-r * 0.7, -r * 0.8); c.lineTo(r * 0.7, -r * 0.8); c.lineTo(r * 0.5, r * 0.05); c.quadraticCurveTo(0, r * 0.45, -r * 0.5, r * 0.05); c.closePath(); c.fill(); c.fillRect(-r * 0.12, r * 0.2, r * 0.24, r * 0.4); c.fillRect(-r * 0.5, r * 0.58, r, r * 0.22); c.lineWidth = r * 0.16; c.strokeStyle = "#10151d"; c.beginPath(); c.arc(-r * 0.72, -r * 0.4, r * 0.3, Math.PI * 0.5, Math.PI * 1.5); c.stroke(); c.beginPath(); c.arc(r * 0.72, -r * 0.4, r * 0.3, -Math.PI * 0.5, Math.PI * 0.5); c.stroke(); }
    if (tipo === "porta") { c.fillStyle = "#ffffff"; c.fillRect(-r * 0.55, -r * 0.85, r * 1.1, r * 1.7); c.fillStyle = "#7048e8"; c.fillRect(-r * 0.38, -r * 0.66, r * 0.76, r * 1.5); c.fillStyle = "#ffffff"; c.beginPath(); c.arc(r * 0.18, 0.05 * r, r * 0.1, 0, Math.PI * 2); c.fill(); }
  };
  const COR_P = { x: ["#ff3b30", "#ffffff"], ok: ["#2f9e44", "#ffffff"], eng: ["#1c7ed6", "#ffffff"], trofeu: ["#ffd60a", "#10151d"], porta: ["#7048e8", "#ffffff"] };
  const pilula = (txt, tipo, k, y = 392) => em(L / 2, y, k, 0, () => {
    const px = 58; c.font = `900 ${px}px Cena`; const w = c.measureText(txt).width + 150, [fundo, letra] = COR_P[tipo];
    retangulo(0, 0, w, 104, 52, fundo, "#10151d", 8);
    c.save(); c.translate(-w / 2 + 62, 0); icone(tipo, 30); c.restore();
    escrever(txt, 34, 4, px, letra, "#000", 0);
  });

  // legenda em blocos de até 3 palavras, palavra falada em amarelo, dentro da área segura (termina acima de y=1420)
  const blocos = [];
  for (const s of tempos.cenas) {
    let atual = [];
    s.palavras.forEach((p, i) => {
      atual.push(p);
      if (atual.length === 3 || /[.,:;?!]$/.test(p.text) || i === s.palavras.length - 1) { blocos.push({ palavras: atual, fimCena: s.fim }); atual = []; }
    });
  }
  const limpar = (s) => s.replace(/[.,:;!]+$/g, "").toUpperCase();
  const legenda = (t) => {
    let b = null; for (const x of blocos) if (t * 1000 >= x.palavras[0].start_ms) b = x;
    if (!b || t * 1000 >= b.palavras[b.palavras.length - 1].end_ms + 250 || t * 1000 >= b.fimCena + 250) return;
    let px = 104; c.font = `900 ${px}px Cena`;
    const textos = b.palavras.map((p) => limpar(p.text)), espaco = c.measureText(" ").width;
    let total = textos.reduce((s, w) => s + c.measureText(w).width, 0) + espaco * (textos.length - 1);
    if (total > 860) { px = Math.floor(px * 860 / total); c.font = `900 ${px}px Cena`; total = textos.reduce((s, w) => s + c.measureText(w).width, 0) + c.measureText(" ").width * (textos.length - 1); }
    const atual = b.palavras.filter((p) => t * 1000 >= p.start_ms).length - 1, pop = 0.9 + 0.1 * surge(t, b.palavras[0].start_ms / 1000, 0.14);
    em(500, 1330, pop, 0, () => {
      let x = -total / 2; c.font = `900 ${px}px Cena`; c.textAlign = "left"; c.textBaseline = "middle"; c.lineJoin = "round";
      textos.forEach((w, i) => { c.lineWidth = px * 0.2; c.strokeStyle = "#10151d"; c.strokeText(w, x, 0); c.fillStyle = i === atual ? "#ffd60a" : "#ffffff"; c.fillText(w, x, 0); x += c.measureText(w).width + c.measureText(" ").width; });
    });
  };

  // barra PERMANÊNCIA: vazia no começo, vermelha em f2, sobe a cada ajuste, dourada no fim
  const serie = (pts) => (t) => { let i = 0; while (i + 1 < pts.length - 1 && t >= pts[i + 1][0]) i++; const [t0, v0] = pts[i], [t1, v1] = pts[i + 1]; return lerp(v0, v1, suave(entre(t, t0, t1))); };
  const permanencia = serie([[0, 0.0], [0.25, 0.0], [IN(2) - 0.1, 0.24], [tLembram, 0.24], [tFora, 0.06], [IN(3), 0.06], [tRelogios, 0.18], [tTambem + 0.2, 0.35], [IN(4), 0.35], [tFacil, 0.24], [IN(5), 0.24], [tLabirinto + 0.2, 0.65], [IN(6), 0.65], [tFichas, 0.74], [tBrinquedo, 0.85], [IN(7), 0.85], [tCansam + 0.2, 0.72], [tBebida, 0.76], [tGraca + 0.15, 1.0], [DUR, 1.0]]);
  const hudTopo = (t) => {
    const v = permanencia(t), ouro = v >= 0.985, cor = ouro ? "#ffd60a" : `hsl(${Math.round(120 * v)}, 82%, 48%)`;
    const bump = 1 + 0.05 * Math.max(pulso(t, tFora, 0.35), pulso(t, tTambem + 0.1, 0.35), pulso(t, tLabirinto + 0.1, 0.35), pulso(t, tBrinquedo, 0.35), pulso(t, tGraca, 0.45));
    em(L / 2, 236, bump, 0, () => {
      retangulo(0, 0, 820, 150, 28, "#1d2430", ouro ? "#ffd60a" : v < 0.12 && t > tVida ? "#ff3b30" : "#0b0f16", ouro || (v < 0.12 && t > tVida) ? 12 : 9);
      escrever("PERMANÊNCIA", 0, -38, 46, "#ffffff", "#0b0f16", 0);
      retangulo(0, 26, 760, 52, 16, "#0b0f16", "#5b6575", 4);
      if (v > 0.02) retangulo(-375 + 375 * v, 26, 750 * v, 40, 12, cor, "#000", 0);
      for (let i = 1; i < 5; i++) retangulo(-375 + 150 * i, 26, 3, 42, 1, "#00000044", "#000", 0);
    });
    if (ouro) for (let i = 0; i < 7; i++) brilho(L / 2 + (hash(i) - 0.5) * 760, 236 + (hash(i + 4) - 0.5) * 150, 20 + 30 * hash(i + 9), pulso(t, tGraca + 0.1 + ((t - tGraca) % 1.2 > 0.6 ? 0.6 : 0) + hash(i + 2) * 0.4, 0.5) + 0.25 * pulso((t * 1.7 + hash(i)) % 1, 0, 1));
  };
  const PILULAS = [
    [0, "porta", "HOTEL SEM SAÍDA"], [tVida, "x", "CLIENTES SAINDO"], [tRelogios, "eng", "SEM RELÓGIOS"], [tJanelas, "eng", "SEM JANELAS"],
    [tFacil, "x", "SAÍDA RETA"], [tLabirinto, "ok", "SALÃO LABIRINTO"], [IN(6), "x", "GASTAR DÓI"], [tFichas, "eng", "FICHAS DE PLÁSTICO"],
    [tCansam, "x", "CANSAÇO"], [tBebida, "ok", "BEBIDA GRÁTIS"], [IN(8), null, ""], [tCassino, "trofeu", "CASSINO DE LAS VEGAS"],
  ];

  const hud = (t) => {
    for (const [p, k] of interrogas) { const [x, y] = projetar(p.g.position.x, p.g.position.y + 2.05, p.g.position.z); if (y > 470) em(x, y - 20, k * 0.9, 8, () => { c.beginPath(); c.arc(0, 0, 34, 0, Math.PI * 2); c.fillStyle = "#ffffff"; c.fill(); c.lineWidth = 6; c.strokeStyle = "#10151d"; c.stroke(); escrever("?", 0, 4, 50, "#7048e8", "#000", 0); }); }
    for (const [x, y, z, k] of pufs) { const [px, py] = projetar(x, y, z); puf(px, py, k); }
    // f1: texto grande nos dois primeiros segundos
    if (t < 2.0) em(L / 2, 1075, surge(t, 0, 0.2) * (1 - suave(entre(t, 1.82, 2.0))), -2, () => escrever("HOTEL SEM SAÍDA?", 0, 0, 112, "#ffffff", "#10151d", 18));
    // f2: círculos vermelhos no relógio e na janela
    if (t >= IN(2) + 0.08 && t < IN(3)) {
      const a = 0.65 + 0.35 * Math.sin(t * 14), k = surge(t, IN(2) + 0.08, 0.2);
      for (const [x, y, z, r] of [[RELOGIO[0], RELOGIO[1], RELOGIO[2], 0.95], [JAN[1], 2.05, ZF, 1.35]]) {
        const [cx, cy] = projetar(x, y, z), [rx] = projetar(x + r, y, z), raioPx = Math.abs(rx - cx) * k;
        c.beginPath(); c.arc(cx, cy, raioPx, 0, Math.PI * 2); c.lineWidth = 14; c.strokeStyle = `rgba(255,59,48,${a})`; c.stroke();
      }
    }
    // f4: seta verde reta até a SAÍDA; f5: a seta some e entra o laço amarelo
    const [sx, sy] = projetar(PORTA[0] + 0.4, 0.1, PORTA[1]);
    if (t >= IN(4) && t < IN(6)) em(sx, sy - 70, surge(t, IN(4) + 0.05), 0, () => { retangulo(0, 0, 250, 86, 22, VERDE, "#ffffff", 7); escrever("SAÍDA", 0, 4, 54, "#ffffff", "#000", 0); });
    if (t >= IN(4) + 0.25 && t < IN(5) + 0.2) {
      const cx = GRUPO.slice(0, 8).reduce((s, _, i) => s + gente[i].g.position.x, 0) / 8;
      const [gx, gy] = projetar(cx - 0.4, 0.1, 1.5), k = suave(entre(t, IN(4) + 0.25, IN(4) + 0.6)), op = 1 - entre(t, IN(5) + 0.02, IN(5) + 0.2);
      const ex = lerp(gx, sx, k), ey = lerp(gy, sy + 40, k);
      c.save(); c.globalAlpha = op; c.lineCap = "round"; c.strokeStyle = "#10151d"; c.lineWidth = 30; c.beginPath(); c.moveTo(gx, gy); c.lineTo(ex, ey); c.stroke();
      c.strokeStyle = "#3ddc6a"; c.lineWidth = 18; c.beginPath(); c.moveTo(gx, gy); c.lineTo(ex, ey); c.stroke();
      const ang = Math.atan2(ey - gy, ex - gx); c.translate(ex, ey); c.rotate(ang); c.beginPath(); c.moveTo(26, 0); c.lineTo(-22, -30); c.lineTo(-22, 30); c.closePath(); c.fillStyle = "#3ddc6a"; c.fill(); c.lineWidth = 6; c.strokeStyle = "#10151d"; c.stroke(); c.restore();
    }
    if (t >= tTransforma + 0.15 && t < IN(6)) {
      const pts = LACO.map(([x, z]) => projetar(x, 0.12, z)), k = suave(entre(t, tTransforma + 0.15, tLabirinto + 0.35));
      const seg = []; let tot = 0; for (let i = 0; i + 1 < pts.length; i++) { const d = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]); seg.push(d); tot += d; }
      let resta = tot * k; c.save(); c.lineCap = "round"; c.lineJoin = "round";
      for (const [lw, cor, dash] of [[22, "#10151d", [34, 22]], [13, "#ffd60a", [34, 22]]]) {
        c.setLineDash(dash); c.lineDashOffset = -t * 60; c.lineWidth = lw; c.strokeStyle = cor; c.beginPath(); c.moveTo(...pts[0]); resta = tot * k;
        for (let i = 0; i < seg.length && resta > 0; i++) { const f = Math.min(1, resta / seg[i]); c.lineTo(lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)); resta -= seg[i]; }
        c.stroke();
      }
      c.restore();
    }
    // f6: coração com raio ao lado da nota; feixe que corta; seta DINHEIRO REAL → "BRINQUEDO"
    if (t >= IN(6) && t < IN(7)) {
      if (t >= tNota - 0.1 && t < tExplode) {
        const [nx, ny] = projetar(RX + 0.72, 2.62, 0.1), k = surge(t, tNota - 0.1) * (1 + 0.18 * Math.abs(Math.sin((t - tNota) * 7)) + 0.3 * pulso(t, tDoi, 0.35));
        em(nx, ny, k, -8, () => {
          c.beginPath(); c.moveTo(0, 46); c.bezierCurveTo(-90, -10, -48, -78, 0, -36); c.bezierCurveTo(48, -78, 90, -10, 0, 46); c.closePath(); c.fillStyle = "#ff3b30"; c.fill(); c.lineWidth = 7; c.strokeStyle = "#10151d"; c.stroke();
          c.beginPath(); c.moveTo(6, -40); c.lineTo(-12, -6); c.lineTo(6, -4); c.lineTo(-8, 30); c.lineWidth = 7; c.strokeStyle = "#ffffff"; c.lineJoin = "round"; c.stroke();
        });
        if (t >= tDoi) em(nx - 170, ny - 10, surge(t, tDoi), -4, () => { retangulo(0, 0, 160, 70, 20, "#ff3b30", "#10151d", 6); escrever("DÓI", 0, 3, 46, "#ffffff", "#000", 0); });
      }
      if (t >= tEntao && t < tExplode + 0.1) {
        const k = entre(t, tEntao, tExplode), [ax, ay] = projetar(RX - 1.2, 1.6, 0.1), [bx, by] = projetar(RX + 1.2, 2.3, 0.1);
        c.save(); c.lineCap = "round"; c.strokeStyle = "rgba(160,230,255,0.9)"; c.lineWidth = 34; c.beginPath(); c.moveTo(ax, ay); c.lineTo(lerp(ax, bx, k), lerp(ay, by, k)); c.stroke();
        c.strokeStyle = "#ffffff"; c.lineWidth = 12; c.stroke(); c.restore();
      }
      if (t >= tExplode && t < tExplode + 0.25) { c.fillStyle = `rgba(255,255,255,${0.55 * (1 - entre(t, tExplode, tExplode + 0.25))})`; c.fillRect(0, 0, L, A); }
      if (t >= tParecem - 0.1) em(L / 2, 1140, surge(t, tParecem - 0.1), 0, () => {
        c.font = "900 52px Cena"; const w1 = c.measureText("DINHEIRO REAL").width + 44, w2 = c.measureText("“BRINQUEDO”").width + 44, gap = 120, x1 = -(w1 + gap + w2) / 2 + w1 / 2, x2 = x1 + w1 / 2 + gap + w2 / 2;
        retangulo(x1, 0, w1, 96, 24, VERDE, "#10151d", 7); escrever("DINHEIRO REAL", x1, 4, 52, "#ffffff", "#000", 0);
        c.save(); c.setLineDash([16, 12]); c.lineWidth = 10; c.strokeStyle = "#ffffff"; c.beginPath(); c.moveTo(x1 + w1 / 2 + 10, 0); c.lineTo(x2 - w2 / 2 - 34, 0); c.stroke(); c.restore();
        c.beginPath(); c.moveTo(x2 - w2 / 2 - 6, 0); c.lineTo(x2 - w2 / 2 - 40, -24); c.lineTo(x2 - w2 / 2 - 40, 24); c.closePath(); c.fillStyle = "#ffffff"; c.fill();
        retangulo(x2, 0, w2, 96, 24, "#ffd60a", "#10151d", 7); escrever("“BRINQUEDO”", x2, 4, 52, "#10151d", "#000", 0);
      });
    }
    // f7: Zzz no cansaço; R$ 0 piscando sobre a taça
    if (t >= tCansam && t < tGraca) {
      const [x, y0] = projetar(P1.g.position.x, 1.7, P1.g.position.z), y = Math.max(640, y0), k = surge(t, tCansam);
      ["Z", "z", "z"].forEach((ch, i) => { const tt = (t - tCansam - i * 0.25); if (tt < 0) return; const s = (tt % 0.9) / 0.9; em(x + 40 + i * 34 + 20 * s, y - 40 - i * 46 - 50 * s, k * (1 - 0.3 * s), -10, () => escrever(ch, 0, 0, 64 - i * 10, "#ffffff", "#10151d", 10)); });
    }
    if (t >= tBebida + 0.3 && t < tVoce8 + 0.1 && taca.visible) {
      const [x, y0] = projetar(taca.position.x, taca.position.y + 0.4, taca.position.z), y = Math.max(560, y0), pisca = Math.floor((t - tBebida) * 5) % 2 === 0;
      em(x, y - 30, surge(t, tBebida + 0.3) * (pisca ? 1.06 : 0.96), -6, () => { retangulo(0, 0, 190, 84, 22, pisca ? "#ffd60a" : "#ffe066", "#10151d", 7); escrever("R$ 0", 0, 4, 56, "#10151d", "#000", 0); });
      for (let i = 0; i < 3; i++) brilho(x + (hash(i) - 0.5) * 140, y + 40 + (hash(i + 3) - 0.5) * 60, 22, 0.8 * pulso((t * 2 + hash(i)) % 1, 0, 1));
    }
    if (t >= tBebida - 0.4 && t < tBebida + 0.1 && bandeja.visible) { const wb = bandeja.getWorldPosition(new THREE.Vector3()), [x, y] = projetar(wb.x, wb.y + 0.25, wb.z); for (let i = 0; i < 3; i++) brilho(x + (hash(i + 7) - 0.5) * 90, y + (hash(i + 2) - 0.5) * 50, 20, 0.9 * pulso((t * 3 + hash(i)) % 1, 0, 1)); }
    // f8: brilhos no letreiro
    if (fachada.visible && t >= tCassino) for (let i = 0; i < 10; i++) { const [x, y] = projetar((hash(i) - 0.5) * 11, 17.4 + (hash(i + 5) - 0.5) * 3, 6.3); brilho(x, y, 26 + 20 * hash(i + 3), pulso((t * 1.5 + hash(i)) % 1, 0, 1), "255,220,255"); }
    hudTopo(t);
    // pílula de estado
    let pi = 0; while (pi + 1 < PILULAS.length && t >= PILULAS[pi + 1][0]) pi++;
    const [t0, tipo, txt] = PILULAS[pi]; if (tipo) pilula(txt, tipo, surge(t, t0, 0.22), 392);
    legenda(t);
  };

  const vinheta = (forca) => { const v = c.createRadialGradient(L / 2, A / 2, 600, L / 2, A / 2, 1250); v.addColorStop(0, "rgba(10,20,40,0)"); v.addColorStop(1, `rgba(10,16,30,${forca})`); c.fillStyle = v; c.fillRect(0, 0, L, A); };

  window.renderFrame = (f) => {
    const t = f / FPS;
    const p = pose(t);
    enquadrar(p, 0);
    esconderExtras(); mundoEm(t);
    if (t >= IN(6) && t < IN(7)) scene.background.copy(AZUL_RX);
    const tremor = [[0.02, 0.1], [tRelogios, 0.04], [tJanelas + 0.25, 0.06], [tExplode, 0.08], [tCassino, 0.05]].reduce((s, [q, a]) => s + (t >= q && t < q + 0.3 ? a * (1 - (t - q) / 0.3) : 0), 0) * Math.sin(t * 95);
    enquadrar(p, tremor);
    renderer.render(scene, camera);
    // chicote: nos cortes marcados, o quadro escorrega de lado com rastro por ~0,12 s
    const pl = PLANOS[plano(t)], kc = pl[4] ? 1 - entre(t, pl[0], pl[0] + 0.14) : 0;
    c.drawImage(renderer.domElement, kc > 0 ? 120 * kc : 0, 0);
    if (kc > 0) { for (let i = 1; i <= 5; i++) { c.globalAlpha = 0.22; c.drawImage(renderer.domElement, 120 * kc - i * 70 * kc, 0); } c.globalAlpha = 1; }
    vinheta(0.22);
    hud(t);
    return tela.toDataURL("image/jpeg", 0.92);
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB, corte opcional]; nada passa
  // da última palavra
  const ev = []; const som = (t, nome, db = -12, fim = null) => { if (t < DUR - 0.05) ev.push([+Math.max(0, t).toFixed(3), nome, db, +Math.min(fim ?? DUR, DUR).toFixed(3)]); };
  som(0.0, "cinematic-hits/cinematic-slam-big", -9); som(0.02, "impacts/impact-heavy-hard", -13); som(0.22, "mechanical/mechanical-latch-heavy", -14);
  som(0.4, "notifications/notification-attention-soft", -18); som(tNinguem, "pops/pop-small-in", -17);
  som(IN(2) - 0.05, "whooshes/whoosh-fast-medium", -12); som(IN(2), "time/time-clock-fast", -11, tLembram);
  som(tLembram - 0.06, "swipes/swipe-fast-firm", -15); som(tVida, "notifications/notification-error-clear", -13);
  for (let k = 0; k < 6; k++) som(tVida + 0.2 + k * 0.13, "foley/foley-fabric-touch", -18); som(tFora - 0.2, "mechanical/mechanical-latch-light", -14);
  som(IN(3) - 0.04, "whooshes/whoosh-medium-soft", -14); som(tRelogios, "pops/pop-medium-out", -12); som(tRelogios + 0.1, "appear-and-vanish/appear-poof", -13);
  som(tJanelas, "whooshes/whoosh-slow-hard", -14); som(tJanelas + 0.25, "mechanical/mechanical-shutter-heavy", -11);
  som(tTambem, "mechanical/mechanical-switch-heavy", -11); som(tTambem + 0.03, "digital/digital-power-up", -16);
  som(IN(4) - 0.04, "whooshes/whoosh-medium-medium", -13); for (let k = 0; k < 6; k++) som(IN(4) + 0.2 + k * 0.32, "foley/foley-fabric-touch", -19);
  som(tFacil, "notifications/notification-error-soft", -13);
  const brotas = [...quandoBrota.values()].sort((a, b) => a - b);
  brotas.forEach((tb, n) => { if (n % 2 === 0) som(tb, n % 4 ? "pops/pop-small-in" : "foley/foley-plastic-touch", -15); });
  som(tLabirinto + 0.15, "tones/tone-ding-high", -13);
  som(IN(6) - 0.04, "whooshes/whoosh-slow-soft", -14); som(IN(6) + 0.15, "foley/foley-paper-slide", -13, tDoi + 0.3);
  som(tNota - 0.05, "booms-and-bass/bass-808-short", -12); som(tNota + 0.28, "booms-and-bass/bass-808-short", -15);
  som(tDoi, "booms-and-bass/bass-808-medium", -10); som(tDoi + 0.02, "notifications/notification-alert-clear", -16);
  som(tEntao, "digital/digital-scan-clear", -14); som(tExplode, "impacts/impact-medium-hard", -11); som(tExplode + 0.02, "appear-and-vanish/appear-burst", -13);
  fichas.forEach((f, i) => { if (i % 3 === 0) som(f.t0 + f.voo, i % 2 ? "foley/foley-plastic-touch" : "money/money-coin-drop", -17); });
  som(tExplode + 0.6, "money/money-coin-stack", -14); som(tParecem, "pops/pop-small-bubble", -14);
  som(IN(7) - 0.04, "whooshes/whoosh-medium-soft", -13); som(tCansam, "notifications/notification-failure-deflate", -12);
  som(tJogar - 0.1, "foley/foley-fabric-slide", -15); som(tBebida - 0.05, "foley/foley-glass-slide", -13); som(tBebida + 0.28, "foley/foley-glass-touch", -11);
  som(tGraca, "notifications/notification-success-bubble", -12); som(tGraca + 0.62, "mechanical/mechanical-ratchet-heavy", -14); som(tGraca + 0.7, "money/money-coin-spin", -15);
  som(IN(8), "money/money-coins-pour", -15);
  som(tVoce8 - 0.05, "whooshes/whoosh-fast-hard", -11); som(tVoce8 + 0.1, "risers-and-fallers/riser-1s-strong", -17);
  for (let i = 0; i < 6; i++) som(tInventar + (i / 6) * (tCassino - tInventar - 0.05), "interface/click-toggle-on-firm", -17);
  som(tCassino, "notifications/notification-success-fanfare", -12); som(tCassino + 0.02, "money/money-coins-pour", -13); som(tCassino + 0.05, "logo-stings/sting-bold-short", -15);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
