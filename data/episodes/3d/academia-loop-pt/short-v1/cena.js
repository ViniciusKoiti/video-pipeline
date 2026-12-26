// "…que a academia torce pra você não ir treinar" (storyboard.md: roteiro de ~29 s com loop, colado pelo dono em
// 2026-12-15). Short 3D low-poly numa academia vista do alto, com HUD de tycoon (LOTAÇÃO e LUCRO). Toda ação fica
// presa a uma palavra de tempos-final.json; window.renderFrame(f) não usa relógio. Base: ../../rodizio-loop-pt.
// Bonecos: Kenney Mini Characters 2.0 (CC0). Aparelhos, catraca, calendário, cartão, notas e sala: feitos aqui.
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

// junta as peças paradas de um grupo em uma malha por cor: menos chamadas de desenho no render por CPU
function achatar(raiz) {
  raiz.updateMatrixWorld(true);
  const volta = raiz.matrixWorld.clone().invert(), porCor = new Map();
  raiz.traverse((n) => {
    if (!n.isMesh) return;
    const geo = n.geometry.index ? n.geometry.toNonIndexed() : n.geometry.clone();
    for (const k of Object.keys(geo.attributes)) if (!["position", "normal"].includes(k)) geo.deleteAttribute(k);
    geo.applyMatrix4(volta.clone().multiply(n.matrixWorld)); geo.clearGroups();
    const chave = `${n.material.type}|${n.material.color.getHexString()}`;
    if (!porCor.has(chave)) porCor.set(chave, { material: n.material, geos: [] });
    porCor.get(chave).geos.push(geo);
  });
  raiz.clear();
  for (const { material, geos } of porCor.values()) {
    const m = new THREE.Mesh(mergeGeometries(geos), material); m.castShadow = m.receiveShadow = !material.isMeshBasicMaterial; raiz.add(m);
  }
  return raiz;
}

const PISO = 0.08; // chão da academia
const TX = [-3.3, -1.1, 1.1, 3.3], TZ = -5.6; // esteiras: centro de cada uma (de frente para a câmera)
const BX = [-2.4, 2.4], BZ = -1.6; // supinos: centro do banco (ao longo de z, rack no fundo)
const FAIXA = [1.75, 2.75]; // as duas passagens da catraca (z = 5)
const JANELA = [-1.8, 5.0]; // balcão da recepção, aberto para a calçada
const CAIXA = [-1.0, 1.25, 5.0]; // caixa registradora no balcão
const SX = 40; // a sala de casa fica longe da academia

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
  const FIMP = (n, palavra, k = 0) => {
    const achadas = tempos.cenas[n - 1].palavras.filter((p) => norm(p.text) === norm(palavra));
    return achadas[k].end_ms / 1000;
  };

  // marcos do roteiro
  const tTorce = T(1, "torce"), tTreinar = T(1, "treinar");
  const tTodo = T(2, "todo"), tAparecesse = T(2, "aparecesse"), tMesmo = T(2, "mesmo"), tDia = T(2, "dia"), tTravava = T(2, "travava");
  const tOver = T(3, "overbooking"), tVendem = T(3, "vendem"), tMuito = T(3, "muito"), tCabe = T(3, "cabe");
  const tConta = T(4, "conta"), tJaneiro = T(4, "janeiro"), tTreina = T(4, "treina"), tSemanas = T(4, "semanas"), tSome = T(4, "some");
  const tDebito = T(5, "débito"), tContinua = T(5, "continua"), tFirme = T(5, "firme");
  const tLuz = T(6, "luz"), tDesgasta = T(6, "desgasta"), tAparelho = T(6, "aparelho"), tOcupa = T(6, "ocupa"), tEspaco = T(6, "espaço");
  const tMelhor = T(7, "melhor"), tPaga = T(7, "paga"), tSofa = T(7, "sofá"), tIsso = T(7, "isso");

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
  const placa = (w, h, tex, x, y, z, pai, ry = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: tex, transparent: true })); m.position.set(x, y, z); m.rotation.y = ry; pai.add(m); return m; };

  const scene = new THREE.Scene();
  scene.background = new THREE.Color("#dfe8ee");
  const camera = new THREE.PerspectiveCamera(34, L / A, 0.1, 300);
  const sol = new THREE.DirectionalLight("#fff6e8", 2.1);
  sol.castShadow = true; sol.shadow.mapSize.set(1536, 1536); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  const ceu = new THREE.HemisphereLight("#ffffff", "#9aa3ad", 1.85);
  scene.add(sol, sol.target, ceu);
  const mundo = new THREE.Group(); scene.add(mundo);

  // ---------- rua, calçada e prédio ----------
  const rua = new THREE.Group();
  caixa(140, 0.02, 140, "#cdd4da", 0, -0.02, 0, rua);
  caixa(60, 0.06, 4.2, "#c4c8cd", 0, 0.03, 7.1, rua); caixa(60, 0.14, 0.22, "#9aa0a8", 0, 0.07, 9.2, rua);
  caixa(60, 0.03, 8, "#4a5058", 0, 0.015, 13.3, rua);
  for (let x = -28; x <= 28; x += 3.2) caixa(1.3, 0.035, 0.16, "#f2f2f2", x, 0.03, 13.3, rua);
  mundo.add(achatar(rua));

  const piso = new THREE.Mesh(new THREE.BoxGeometry(9, 0.08, 12), new THREE.MeshLambertMaterial({
    map: textura(512, 512, (p, W, H) => { p.fillStyle = "#dde1e6"; p.fillRect(0, 0, W, H); p.strokeStyle = "#c8cdd4"; p.lineWidth = 6; for (let i = 0; i <= 4; i++) { p.beginPath(); p.moveTo(i * W / 4, 0); p.lineTo(i * W / 4, H); p.stroke(); p.beginPath(); p.moveTo(0, i * H / 4); p.lineTo(W, i * H / 4); p.stroke(); } }, [4.5, 6]),
  }));
  piso.position.set(0, 0.04, -1); piso.receiveShadow = true; mundo.add(piso);

  const predio = new THREE.Group();
  const PAREDE = "#f4f1ea", LARANJA = "#ff6b2c", ESCURO = "#2b2f36", METAL = "#aeb4bd";
  caixa(9.5, 3.4, 0.25, PAREDE, 0, 1.7, -7.12, predio); caixa(0.25, 3.4, 12.25, PAREDE, -4.62, 1.7, -0.99, predio);
  caixa(9.5, 0.32, 0.05, LARANJA, 0, 1.0, -6.98, predio); caixa(0.05, 0.32, 12, LARANJA, -4.48, 1.0, -1, predio);
  caixa(0.25, 0.9, 12.25, PAREDE, 4.62, 0.45, -0.99, predio); // parede direita baixa (corte de maquete)
  for (const x of TX) caixa(1.7, 1.5, 0.04, "#bfe0ee", x, 2.15, -6.98, predio); // espelhos
  // fachada baixa: parede, balcão da recepção (laranja) e o vão da porta com a catraca
  caixa(1.5, 1.0, 0.25, PAREDE, -3.75, 0.5, 5.0, predio); caixa(2.4, 1.0, 0.25, LARANJA, -1.8, 0.5, 5.0, predio);
  caixa(2.7, 0.08, 0.8, PAREDE, -1.8, 1.04, 5.0, predio); caixa(1.5, 1.0, 0.25, PAREDE, 0.15, 0.5, 5.0, predio);
  caixa(1.4, 1.0, 0.25, PAREDE, 3.8, 0.5, 5.0, predio);
  // portal com o letreiro sobre a porta
  caixa(0.16, 2.75, 0.16, ESCURO, 0.82, 1.37, 5.25, predio); caixa(0.16, 2.75, 0.16, ESCURO, 3.18, 1.37, 5.25, predio);
  caixa(2.6, 0.16, 0.18, ESCURO, 2.0, 2.76, 5.25, predio);
  // caixa registradora e monitor no balcão
  caixa(0.5, 0.24, 0.4, ESCURO, CAIXA[0], 1.2, CAIXA[2] - 0.05, predio); caixa(0.36, 0.05, 0.22, "#5fd38d", CAIXA[0], 1.33, CAIXA[2] - 0.08, predio);
  caixa(0.6, 0.38, 0.05, ESCURO, -2.4, 1.32, 4.85, predio); caixa(0.52, 0.3, 0.02, "#4fd1ff", -2.4, 1.33, 4.88, predio);
  // esteiras
  for (const x of TX) {
    caixa(0.85, 0.22, 1.9, ESCURO, x, PISO + 0.11, TZ, predio); caixa(0.66, 0.03, 1.72, "#15171b", x, PISO + 0.235, TZ, predio);
    for (const s of [-1, 1]) { caixa(0.08, 0.06, 1.9, METAL, x + s * 0.4, PISO + 0.25, TZ, predio); cil(0.035, 0.035, 1.05, METAL, x + s * 0.38, PISO + 0.75, TZ + 0.82, predio, 8); caixa(0.05, 0.05, 0.5, METAL, x + s * 0.38, PISO + 1.05, TZ + 0.6, predio); }
    caixa(0.82, 0.32, 0.22, ESCURO, x, PISO + 1.32, TZ + 0.85, predio); caixa(0.6, 0.2, 0.02, "#4fd1ff", x, PISO + 1.34, TZ + 0.73, predio);
    caixa(1.2, 0.02, 2.4, "#343a44", x, PISO + 0.01, TZ, predio);
  }
  // supinos: banco vermelho, rack no fundo
  for (const x of BX) {
    caixa(1.6, 0.02, 2.4, "#343a44", x, PISO + 0.01, BZ - 0.1, predio);
    caixa(0.42, 0.1, 1.3, "#c0392b", x, PISO + 0.46, BZ, predio); caixa(0.12, 0.41, 0.12, ESCURO, x, PISO + 0.2, BZ - 0.5, predio); caixa(0.12, 0.41, 0.12, ESCURO, x, PISO + 0.2, BZ + 0.5, predio);
    caixa(0.5, 0.06, 0.12, ESCURO, x, PISO + 0.03, BZ - 0.5, predio); caixa(0.5, 0.06, 0.12, ESCURO, x, PISO + 0.03, BZ + 0.5, predio);
    for (const s of [-1, 1]) { caixa(0.1, 1.4, 0.1, ESCURO, x + s * 0.55, PISO + 0.7, BZ - 0.78, predio); caixa(0.14, 0.06, 0.16, METAL, x + s * 0.55, PISO + 1.25, BZ - 0.7, predio); }
    caixa(1.2, 0.08, 0.1, ESCURO, x, PISO + 0.04, BZ - 0.78, predio);
  }
  // halteres na parede esquerda, bebedouro e planta
  caixa(0.55, 0.7, 2.6, ESCURO, -4.15, PISO + 0.35, -2.0, predio);
  for (let i = 0; i < 6; i++) { const z = -3.0 + i * 0.4; caixa(0.12, 0.1, 0.32, "#555b66", -4.05, PISO + 0.76, z, predio); caixa(0.16, 0.16, 0.07, "#1d1f23", -4.05, PISO + 0.76, z - 0.15, predio); caixa(0.16, 0.16, 0.07, "#1d1f23", -4.05, PISO + 0.76, z + 0.15, predio); }
  caixa(0.45, 1.05, 0.45, "#e6e9ee", -4.15, PISO + 0.52, 2.2, predio); cil(0.17, 0.17, 0.42, "#8fd3ff", -4.15, PISO + 1.26, 2.2, predio, 12);
  cil(0.28, 0.22, 0.5, "#b5673a", -4.05, PISO + 0.25, 4.3, predio); malha(new THREE.IcosahedronGeometry(0.5, 0), "#3f9e4d", -4.05, PISO + 0.9, 4.3, predio);
  cil(0.28, 0.22, 0.5, "#b5673a", 4.1, PISO + 0.25, -6.5, predio); malha(new THREE.IcosahedronGeometry(0.5, 0), "#3f9e4d", 4.1, PISO + 0.9, -6.5, predio);
  // pedestais da catraca
  for (const f of FAIXA) { caixa(0.3, 0.95, 0.6, METAL, f - 0.5, PISO + 0.475, 5.0, predio); caixa(0.32, 0.05, 0.62, ESCURO, f - 0.5, PISO + 0.97, 5.0, predio); }
  caixa(0.3, 0.95, 0.6, METAL, FAIXA[1] + 0.5, PISO + 0.475, 5.0, predio); caixa(0.32, 0.05, 0.62, ESCURO, FAIXA[1] + 0.5, PISO + 0.97, 5.0, predio);
  mundo.add(achatar(predio));

  const letreiro = placa(2.35, 0.55, textura(1024, 240, (p, W, H) => { p.fillStyle = LARANJA; p.beginPath(); p.roundRect(0, 0, W, H, 40); p.fill(); texto(p, "ACADEMIA", W / 2, H * 0.54, 150, "#ffffff"); }), 2.0, 2.38, 5.36, mundo);
  letreiro.material.side = THREE.DoubleSide;

  // luzes de teto: uma lâmpada pendurada sobre cada esteira (f6 apaga uma)
  const lampadas = TX.map((x) => {
    const g = new THREE.Group(); g.position.set(x, 0, -6.3); mundo.add(g);
    cil(0.012, 0.012, 2.8, ESCURO, 0, 4.7, 0, g, 5);
    const cupula = malha(new THREE.ConeGeometry(0.34, 0.3, 14, 1, true), ESCURO, 0, 3.22, 0, g); cupula.material.side = THREE.DoubleSide;
    const bulbo = malha(new THREE.SphereGeometry(0.13, 12, 8), basico("#fff3c4"), 0, 3.08, 0, g); bulbo.castShadow = false;
    const cone = new THREE.Mesh(new THREE.ConeGeometry(1.0, 2.6, 24, 1, true), basico("#fff1b8", { transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
    cone.position.set(0, 1.78, 0); g.add(cone); cone.visible = false;
    return { g, bulbo, cone };
  });

  // barras dos supinos (sobem e descem com quem treina)
  const barras = BX.map((x) => {
    const g = new THREE.Group(); mundo.add(g);
    malha(new THREE.CylinderGeometry(0.03, 0.03, 1.7, 8).rotateZ(Math.PI / 2), METAL, 0, 0, 0, g);
    for (const s of [-1, 1]) { malha(new THREE.CylinderGeometry(0.24, 0.24, 0.07, 16).rotateZ(Math.PI / 2), "#1d1f23", s * 0.62, 0, 0, g); malha(new THREE.CylinderGeometry(0.18, 0.18, 0.06, 14).rotateZ(Math.PI / 2), "#1d1f23", s * 0.7, 0, 0, g); }
    g.position.set(x, PISO + 1.25, BZ - 0.45); return g;
  });

  // catraca: braços de tripé que giram 120° a cada passagem; luz verde ou vermelha no topo
  const rotores = FAIXA.map((f) => {
    const g = new THREE.Group(); g.position.set(f - 0.33, PISO + 0.82, 5.0); g.rotation.z = rad(-40); mundo.add(g);
    const giro = new THREE.Group(); g.add(giro);
    cil(0.07, 0.07, 0.1, ESCURO, 0, 0, 0, giro, 10);
    for (let i = 0; i < 3; i++) { const b = new THREE.Group(); b.rotation.y = (i * 2 * Math.PI) / 3; giro.add(b); const m = malha(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 8).rotateZ(Math.PI / 2), METAL, 0.27, 0, 0, b); m.castShadow = true; }
    const luz = malha(new THREE.SphereGeometry(0.06, 10, 8), basico("#3ddc6a"), f - 0.5, PISO + 1.05, 5.22, mundo); luz.castShadow = false;
    return { giro, luz };
  });

  // calendário (f4): JAN, FEV e MAR viram por cima
  const calendario = new THREE.Group(); calendario.position.set(0, 3.0, -1.0); mundo.add(calendario); calendario.visible = false;
  malha(new RoundedBoxGeometry(1.8, 2.0, 0.12, 2, 0.06), "#ffffff", 0, 0, 0, calendario);
  caixa(1.8, 0.4, 0.16, "#e03131", 0, 0.82, 0, calendario);
  for (const s of [-1, 1]) malha(new THREE.TorusGeometry(0.09, 0.025, 6, 14), ESCURO, s * 0.5, 1.02, 0.03, calendario);
  const pagina = (mes) => textura(512, 460, (p, W, H) => {
    p.fillStyle = "#ffffff"; p.fillRect(0, 0, W, H); texto(p, mes, W / 2, 120, 190, "#e03131");
    for (let l = 0; l < 4; l++) for (let c2 = 0; c2 < 7; c2++) { p.fillStyle = (l * 7 + c2) % 5 === 0 ? "#ffd2d2" : "#e9edf2"; p.fillRect(40 + c2 * 63, 250 + l * 52, 52, 40); }
  });
  const paginas = ["MAR", "FEV", "JAN"].map((mes, i) => {
    const pivo = new THREE.Group(); pivo.position.set(0, 0.6, 0.07 + i * 0.006); calendario.add(pivo);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 1.46), new THREE.MeshLambertMaterial({ map: pagina(mes), side: THREE.DoubleSide })); m.position.y = -0.76; pivo.add(m);
    return pivo;
  }).reverse(); // [JAN, FEV, MAR]

  // cartão de débito (f5) e notas de R$
  const texCartao = textura(512, 320, (p, W, H) => {
    const g = p.createLinearGradient(0, 0, W, H); g.addColorStop(0, "#5b3df5"); g.addColorStop(1, "#1fb6ff"); p.fillStyle = g; p.fillRect(0, 0, W, H);
    p.fillStyle = "#f2c94c"; p.beginPath(); p.roundRect(52, 120, 92, 70, 12); p.fill(); p.strokeStyle = "#c9a227"; p.lineWidth = 4; p.stroke();
    texto(p, "DÉBITO", 52, 62, 58, "#ffffff", "left"); texto(p, "•••• •••• ••••", 52, 250, 46, "#ffffffcc", "left");
    p.strokeStyle = "#ffffff"; p.lineWidth = 8; for (let i = 0; i < 3; i++) { p.beginPath(); p.arc(400, 160, 26 + i * 20, -0.7, 0.7); p.stroke(); }
  });
  const cartao = new THREE.Group(); mundo.add(cartao); cartao.visible = false;
  const corpoCartao = new THREE.Mesh(new RoundedBoxGeometry(0.95, 0.6, 0.05, 2, 0.04), mat("#4a5be8")); corpoCartao.castShadow = true; cartao.add(corpoCartao);
  const faceCartao = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.56), new THREE.MeshBasicMaterial({ map: texCartao })); faceCartao.position.z = 0.027; cartao.add(faceCartao);
  const texNota = textura(256, 128, (p, W, H) => { p.fillStyle = "#2f9e44"; p.fillRect(0, 0, W, H); p.strokeStyle = "#b2f2bb"; p.lineWidth = 8; p.strokeRect(10, 10, W - 20, H - 20); texto(p, "R$", W / 2, H / 2 + 4, 78, "#ffffff"); });
  const notas = Array.from({ length: 16 }, () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.46, 0.23), new THREE.MeshLambertMaterial({ map: texNota, side: THREE.DoubleSide })); m.castShadow = true; m.visible = false; mundo.add(m); return m; });
  const moedas = Array.from({ length: 14 }, () => { const m = cil(0.11, 0.11, 0.03, "#f2c94c", 0, 0, 0, mundo, 14); m.visible = false; return m; });

  // ---------- sala de casa (f7) ----------
  const sala = new THREE.Group();
  const chaoSala = new THREE.Mesh(new THREE.BoxGeometry(9, 0.08, 8), new THREE.MeshLambertMaterial({
    map: textura(512, 512, (p, W, H) => { for (let i = 0; i < 8; i++) { p.fillStyle = i % 2 ? "#c8945c" : "#bb8650"; p.fillRect(0, i * H / 8, W, H / 8 - 3); } }, [3, 3]),
  }));
  chaoSala.position.set(SX, 0.04, 0.5); chaoSala.receiveShadow = true; mundo.add(chaoSala);
  caixa(9, 3.4, 0.2, "#f1e3c8", SX, 1.7, -2.7, sala); caixa(0.2, 3.4, 8, "#ead7b5", SX - 4.5, 1.7, 0.5, sala);
  caixa(1.7, 1.15, 0.06, "#bfe6ff", SX + 2.4, 1.95, -2.58, sala); caixa(1.84, 0.1, 0.1, "#8a5a31", SX + 2.4, 1.33, -2.55, sala);
  caixa(1.1, 0.75, 0.05, "#7a5cc2", SX - 2.1, 2.05, -2.58, sala); caixa(0.9, 0.55, 0.06, "#f6c453", SX - 2.1, 2.05, -2.56, sala);
  caixa(3.6, 0.02, 2.4, "#6d8fd8", SX, 0.09, -0.3, sala);
  caixa(2.9, 0.42, 1.0, "#e07a3c", SX, 0.29, -1.7, sala); caixa(2.9, 0.85, 0.3, "#cf6a30", SX, 0.82, -2.15, sala);
  for (const s of [-1, 1]) { caixa(0.3, 0.66, 1.0, "#cf6a30", SX + s * 1.45, 0.41, -1.7, sala); caixa(1.3, 0.16, 0.85, "#f39a5e", SX + s * 0.67, 0.58, -1.62, sala); }
  caixa(0.5, 0.55, 0.5, "#6b4426", SX + 2.05, 0.3, -1.8, sala); cil(0.05, 0.05, 0.5, ESCURO, SX + 2.05, 0.82, -1.8, sala, 6); malha(new THREE.ConeGeometry(0.22, 0.3, 12, 1, true), "#f6e3a1", SX + 2.05, 1.18, -1.8, sala);
  cil(0.28, 0.22, 0.5, "#b5673a", SX - 2.25, 0.3, -1.95, sala); malha(new THREE.IcosahedronGeometry(0.55, 0), "#3f9e4d", SX - 2.25, 0.98, -1.95, sala);
  caixa(1.3, 0.36, 0.62, "#6b4426", SX, 0.22, -0.35, sala); cil(0.06, 0.06, 0.15, "#d6283a", SX + 0.35, 0.48, -0.3, sala, 10);
  mundo.add(achatar(sala));
  const pipoca = new THREE.Group(); mundo.add(pipoca);
  const balde = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.12, 0.32, 16, 1, true), new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, map: textura(256, 64, (p, W, H) => { for (let i = 0; i < 8; i++) { p.fillStyle = i % 2 ? "#ffffff" : "#e03131"; p.fillRect(i * W / 8, 0, W / 8, H); } }) }));
  balde.castShadow = true; pipoca.add(balde);
  for (let i = 0; i < 9; i++) { const a = i * 2.4, r = 0.09 * Math.sqrt(i / 9); malha(new THREE.IcosahedronGeometry(0.05, 0), i % 3 ? "#fff6d8" : "#f6d365", Math.cos(a) * r, 0.17 + 0.02 * hash(i), Math.sin(a) * r, pipoca); }
  const grao = malha(new THREE.IcosahedronGeometry(0.05, 0), "#fff6d8", 0, 0, 0, mundo); grao.visible = false;

  // ---------- elenco: os 13 bonecos do pacote, clonados ----------
  const loader = new GLTFLoader();
  const MOD = ["male-a", "female-a", "male-b", "female-b", "male-c", "female-c", "male-d", "female-d", "male-e", "female-e", "male-f", "female-f", "male-g"];
  const bases = {};
  for (const n of MOD) bases[n] = await loader.loadAsync(`${MC}character-${n}.glb`);
  const ESCALA = 1.75;
  const criar = (nome) => {
    const gl = bases[nome], raiz = SkeletonUtils.clone(gl.scene), mats = [];
    raiz.traverse((n) => { if (!n.isMesh) return; n.castShadow = n.receiveShadow = true; n.frustumCulled = false; n.material = n.material.clone(); n.material.transparent = true; mats.push(n.material); });
    const g = new THREE.Group(); g.add(raiz); mundo.add(g); g.visible = false;
    const mixer = new THREE.AnimationMixer(raiz), clipes = Object.fromEntries(gl.animations.map((c) => [c.name, c])), cache = {};
    const acao = (n) => cache[n] || (cache[n] = mixer.clipAction(clipes[n]));
    const ossos = Object.fromEntries(["leg-left", "leg-right", "torso", "arm-left", "arm-right", "head"].map((n) => [n, raiz.getObjectByName(n)]));
    const escalas = Object.fromEntries(Object.entries(ossos).map(([n, o]) => [n, o.scale.clone()]));
    return { g, raiz, mats, mixer, acao, ossos, escalas, op: 1 };
  };
  const N = 36;
  const gente = Array.from({ length: N }, (_, i) => criar(i === 6 ? "male-e" : MOD[i % MOD.length])); // o 6 (supino) sem terno
  const recepcionista = criar("female-c"), voce = criar("male-a"); // "você" no sofá
  const todos = [...gente, recepcionista, voce];
  // o: {x, z, r, anim, de, fase, y, op, s, deitado}
  const posar = (p, o, t) => {
    p.g.visible = true;
    p.g.position.set(o.x, o.y ?? PISO, o.z);
    p.g.rotation.set(o.deitado ? -Math.PI / 2 : 0, o.deitado ? 0 : o.r ?? 0, 0);
    p.g.scale.setScalar(Math.max(0.001, o.s ?? 1));
    const op = o.op ?? 1;
    if (op !== p.op) { p.mats.forEach((m) => { m.opacity = op; m.depthWrite = op > 0.99; }); p.op = op; }
    p.mixer.stopAllAction();
    for (const [n, os] of Object.entries(p.ossos)) os.scale.copy(p.escalas[n]);
    const a = p.acao(o.anim || "idle"); a.play();
    const d = a.getClip().duration; a.time = d > 0 ? (Math.max(0, t - (o.de ?? 0)) + (o.fase ?? 0)) % d : 0;
    p.mixer.update(0);
    for (const n of ["leg-left", "leg-right"]) p.ossos[n].scale.y *= 1.7;
    p.ossos.torso.scale.y *= 1.3;
    for (const n of ["arm-left", "arm-right"]) p.ossos[n].scale.y /= 1.3;
    p.ossos.head.scale.y /= 1.3; p.ossos.head.scale.multiplyScalar(0.85);
    p.raiz.scale.setScalar(ESCALA); p.raiz.position.y = 0.176 * 0.7 * ESCALA;
  };

  // anda por uma lista de pontos [x, z] com velocidade v a partir de t0
  const trajeto = (pts, t0, v, t) => {
    const seg = []; let tot = 0;
    for (let i = 0; i + 1 < pts.length; i++) { const d = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]); seg.push(d); tot += d; }
    let s = lim((t - t0) * v / tot) * tot; const andando = t >= t0 && s < tot;
    let i = 0; while (i < seg.length - 1 && s > seg[i]) { s -= seg[i]; i++; }
    const k = seg[i] > 0 ? Math.min(1, s / seg[i]) : 1, [a, b] = [pts[i], pts[i + 1]];
    return { x: lerp(a[0], b[0], k), z: lerp(a[1], b[1], k), r: Math.atan2(b[0] - a[0], b[1] - a[1]), andando, chega: t0 + tot / v };
  };
  const distAte = (pts, n) => { let d = 0; for (let i = 0; i < n; i++) d += Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]); return d; };
  const andar = (p, pts, t0, v, t, rFim, fase = 0, correndo = false) => {
    const q = trajeto(pts, t0, v, t);
    posar(p, { x: q.x, z: q.z, r: q.andando || rFim === undefined ? q.r : rFim, anim: q.andando ? (correndo ? "sprint" : "walk") : "idle", de: q.andando ? t0 : q.chega, fase }, t);
    return q;
  };

  // quem está onde em cada trecho
  const CORREDOR = (i, t, op = 1, s = 1) => posar(gente[1 + i], { x: TX[i], z: TZ - 0.15, y: PISO + 0.25, r: 0, anim: "sprint", fase: hash(i) * 2, op, s }, t);
  const SUPINO = (i, t, op = 1, s = 1) => posar(gente[5 + i], { x: BX[i], z: BZ + 0.72, y: PISO + 0.86, deitado: true, anim: "holding-both", fase: hash(i + 3), op, s }, t);
  const EXTRAS = [[-3.55, -2.6, -90], [-3.55, 2.2, -90], [3.8, 0.9, -90]];
  const EXTRA = (i, t, op = 1, s = 1) => posar(gente[7 + i], { x: EXTRAS[i][0], z: EXTRAS[i][1], r: rad(EXTRAS[i][2]), anim: i === 0 ? "interact-right" : "idle", fase: hash(i + 5) * 2, op, s }, t);
  const barraSobe = (i, t) => { barras[i].position.y = PISO + 1.05 + 0.18 * (0.5 + 0.5 * Math.sin(t * 4.2 + i * 1.7)); };
  const RECEP = (t) => posar(recepcionista, { x: JANELA[0], z: 4.35, r: 0, anim: "idle", fase: 0.4 }, t);

  // f1: um fluxo de alunos entra pela catraca
  const ENTRA_ALVO = [[0.2, 2.6], [-0.8, 1.2], [1.6, 0.5], [-1.8, 3.0]];
  const caminhoEntra = (j) => { const f = FAIXA[j % 2]; return [[7.6 + j * 0.3, 6.7], [f, 6.3], [f, 4.3], ENTRA_ALVO[j]]; };
  const tEntra = (j) => -2.2 + j * 0.62;
  // f2: o mundo todo aparece; filas atrás das esteiras e dos supinos; seis travam a catraca
  const FILA2 = [...TX.flatMap((x) => [-4.25, -3.55, -2.85].map((z) => [x, z])), ...BX.flatMap((x) => [-0.15, 0.55].map((z) => [x, z]))];
  const ORIGEM2 = FILA2.map((_, k) => [3.6 + (k % 6) * 0.8 + hash(k) * 0.3, 6.1 + Math.floor(k / 6) * 0.75]);
  const caminho2 = (k) => { const f = FAIXA[k % 2]; return [ORIGEM2[k], [f, 6.0], [f, 4.2], FILA2[k]]; };
  const parte2 = (k) => tTodo + 0.05 + (k * (tDia - tTodo - 0.1)) / FILA2.length;
  const TRAVA = [[FAIXA[0], 5.55], [FAIXA[1], 5.6], [1.25, 6.15], [2.25, 6.2], [3.2, 6.15], [1.8, 6.8]];
  const ORIGEM_TRAVA = TRAVA.map((_, k) => [0.4 + k * 0.9, 8.2 + hash(k + 11) * 0.5]);
  // f3: fila na calçada até o balcão; de cada três que pagam, um entra
  const FILA3 = [[JANELA[0], 5.75], [JANELA[0], 6.5], [JANELA[0] + 0.2, 7.3], ...Array.from({ length: 19 }, (_, n) => [-0.8 + n * 0.78, 7.55])];
  const NF3 = 20; // gente[14..33] na fila
  const slot3 = (q) => { const i = Math.min(FILA3.length - 2, Math.floor(q)), k = q - i; return [lerp(FILA3[i][0], FILA3[i + 1][0], k), lerp(FILA3[i][1], FILA3[i + 1][1], k)]; };
  const T3 = IN(3) + 0.15, D3 = (IN(4) - 0.2 - T3) / 11; // um pagamento por período
  const paga3 = (j) => T3 + j * D3;
  // f4: em janeiro a academia enche; ao "some", metade vira fantasma e some
  const POS4 = [[-2.9, 0.5], [-1.0, 0.6], [0.9, 0.5], [2.6, 0.4], [-2.0, 1.8], [0.0, 1.9], [2.0, 1.8], [-2.9, 3.1], [-1.0, 3.2], [1.0, 3.1], [2.9, 3.2], [0.0, -0.4]];
  const SOMEM = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 11, 15, 19]; // índices em "gente"
  const quandoSome = (i) => tSome + 0.04 + SOMEM.indexOf(i) * 0.035;
  const opFantasma = (i, t) => (SOMEM.includes(i) ? lerp(1, 0.38, suave(entre(t, tSemanas, tSome))) : 1);
  const escalaSome = (i, t) => (SOMEM.includes(i) ? 1 - suave(entre(t, quandoSome(i), quandoSome(i) + 0.13)) : 1);
  const vivo = (i, t) => !SOMEM.includes(i) || t < quandoSome(i) + 0.13;

  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");
  const raiva = []; // [x, y, k] de cada balão de raiva neste quadro
  const pufs = []; // [x, y, k]

  const mundoEm = (t) => {
    for (const p of todos) p.g.visible = false;
    raiva.length = 0; pufs.length = 0;
    calendario.visible = cartao.visible = pipoca.visible = grao.visible = false;
    notas.forEach((m) => (m.visible = false)); moedas.forEach((m) => (m.visible = false));
    lampadas.forEach((l) => { l.bulbo.material.color.set("#fff3c4"); l.cone.visible = false; });
    barras.forEach((b, i) => { b.position.y = PISO + 1.25; });
    const giros = [0, 0];
    rotores.forEach((r) => r.luz.material.color.set("#3ddc6a"));
    ceu.intensity = 1.85;

    if (t < IN(3)) {
      RECEP(t);
      for (let i = 0; i < 4; i++) CORREDOR(i, t);
      for (let i = 0; i < 2; i++) { SUPINO(i, t); barraSobe(i, t); }
      for (let i = 0; i < 3; i++) EXTRA(i, t);
      for (let j = 0; j < 4; j++) {
        const pts = caminhoEntra(j), t0 = tEntra(j);
        andar(gente[10 + j], pts, t0, 2.3, t, Math.PI);
        giros[j % 2] += suave(entre(t, t0 + distAte(pts, 1) / 2.3 + 0.1, t0 + distAte(pts, 2) / 2.3 - 0.3));
      }
      if (t >= IN(2) - 0.3) {
        FILA2.forEach((_, k) => {
          const pts = caminho2(k), t0 = parte2(k), q = andar(gente[14 + k], pts, t0, 3.4, t, Math.PI, hash(k), true);
          giros[k % 2] += suave(entre(t, t0 + distAte(pts, 1) / 3.4, t0 + distAte(pts, 2) / 3.4 - 0.2));
          const tb = Math.max(t0 + 0.4, tMesmo) + (k % 8) * 0.06;
          if (t >= tb && q.x < 4.4) raiva.push([gente[14 + k], surge(t, tb)]);
        });
        TRAVA.forEach((alvo, k) => {
          const p = gente[30 + k], t0 = tDia - 0.35 + k * 0.06;
          const q = andar(p, [ORIGEM_TRAVA[k], alvo], t0, 3.6, t, Math.PI, hash(k + 2), true);
          if (t >= tTravava - 0.1) { p.g.position.x += 0.04 * Math.sin(t * 31 + k * 2); p.g.rotation.y += 0.15 * Math.sin(t * 17 + k); }
          if (t >= Math.max(q.chega, tTravava - 0.1) + k * 0.05) raiva.push([p, surge(t, Math.max(q.chega, tTravava - 0.1) + k * 0.05)]);
        });
        if (t >= tTravava) rotores.forEach((r) => r.luz.material.color.set(Math.floor(t * 8) % 2 ? "#ff3b30" : "#7a0d08"));
      }
    } else if (t < IN(4)) {
      RECEP(t);
      for (let i = 0; i < 4; i++) CORREDOR(i, t);
      for (let i = 0; i < 2; i++) { SUPINO(i, t); barraSobe(i, t); }
      for (let i = 0; i < 3; i++) EXTRA(i, t);
      const u = Math.max(0, (t - T3) / D3), k = Math.floor(u), passo = k + suave(lim((u - k) / 0.5));
      for (let j = 0; j < NF3; j++) {
        const p = gente[14 + j], q = j - passo;
        if (q >= 0) {
          const [x, z] = slot3(q), andando = (u - k) < 0.5 && t >= T3;
          posar(p, { x, z, r: Math.PI + (q > 2 ? Math.PI / 2 : 0), anim: andando ? "walk" : "idle", de: T3 + k * D3, fase: hash(j) * 2 }, t);
          continue;
        }
        const tp = paga3(j), entra = j % 3 === 0;
        const pts = entra ? [FILA3[0], [FAIXA[0], 5.9], [FAIXA[0], 4.2], [0.6 - (j / 3) * 0.8, 2.2 + (j % 2) * 0.5]] : [FILA3[0], [JANELA[0] - 1.6, 6.1], [-9.5, 6.3]];
        const qq = andar(p, pts, tp + 0.25, 2.4, t, Math.PI, hash(j));
        if (!entra && qq.x < -7.5) p.g.visible = false;
        if (entra) giros[0] += suave(entre(t, tp + 0.25 + distAte(pts, 1) / 2.4, tp + 0.25 + distAte(pts, 2) / 2.4 - 0.2));
        // a moeda vai da mão ao caixa
        const km = entre(t, tp - 0.05, tp + 0.35), m = moedas[j % moedas.length];
        if (km > 0 && km < 1) { m.visible = true; m.position.set(lerp(JANELA[0], CAIXA[0], km), lerp(1.3, CAIXA[1] + 0.25, km) + 0.6 * Math.sin(Math.PI * km), lerp(5.75, CAIXA[2], km)); m.rotation.set(t * 9, 0, t * 5); }
      }
    } else if (t < IN(5)) {
      RECEP(t);
      for (let i = 0; i < 4; i++) if (vivo(1 + i, t)) CORREDOR(i, t, opFantasma(1 + i, t), escalaSome(1 + i, t));
      for (let i = 0; i < 2; i++) { if (vivo(5 + i, t)) { SUPINO(i, t, opFantasma(5 + i, t), escalaSome(5 + i, t)); barraSobe(i, t); } }
      for (let i = 0; i < 3; i++) if (vivo(7 + i, t)) EXTRA(i, t, opFantasma(7 + i, t), escalaSome(7 + i, t));
      POS4.forEach(([x, z], n) => {
        const i = 10 + n, ti = tJaneiro + n * 0.045;
        if (t < ti || !vivo(i, t)) return;
        posar(gente[i], { x, z, r: Math.PI + (hash(n) - 0.5) * 0.8, anim: "idle", fase: hash(n + 1) * 2, op: opFantasma(i, t), s: Math.max(0.001, voltar(entre(t, ti, ti + 0.25))) * escalaSome(i, t) }, t);
      });
      // o calendário aparece no "conta" e vira em "treina" e em "semanas"
      calendario.visible = t >= tConta - 0.05;
      calendario.scale.setScalar(1.5 * Math.max(0.001, voltar(entre(t, tConta - 0.05, tConta + 0.25))));
      calendario.rotation.y = Math.atan2(camera.position.x - calendario.position.x, camera.position.z - calendario.position.z);
      [tTreina, tSemanas].forEach((tv, i) => { const k = suave(entre(t, tv - 0.05, tv + 0.3)); paginas[i].rotation.x = -Math.PI * 0.98 * k; paginas[i].visible = k < 0.55; });
      paginas[2].visible = true;
      for (const i of SOMEM) if (t >= quandoSome(i) && t < quandoSome(i) + 0.45) {
        const p = gente[i]; if (!p) continue;
        const pos = i >= 10 ? POS4[i - 10] : i <= 4 ? [TX[i - 1], TZ] : i <= 6 ? [BX[i - 5], BZ] : EXTRAS[i - 7];
        pufs.push([pos[0], i <= 4 ? PISO + 1.1 : PISO + 0.9, pos[1], entre(t, quandoSome(i), quandoSome(i) + 0.45)]);
      }
    } else if (t < IN(7)) {
      RECEP(t);
      for (const i of [1, 3]) CORREDOR(i - 1, t);
      SUPINO(0, t); barraSobe(0, t); EXTRA(0, t); if (t < IN(6)) EXTRA(2, t);
      for (const n of t < IN(6) ? [3, 7, 11] : [7, 11]) posar(gente[10 + n], { x: POS4[n][0], z: POS4[n][1], r: Math.PI, anim: "idle", fase: hash(n) }, t);
      if (t < IN(6)) {
        // o cartão na frente da catraca vazia cospe notas até o caixa
        cartao.visible = true;
        cartao.position.set(2.25, 1.55 + 0.07 * Math.sin(t * 5), 6.05);
        cartao.rotation.set(0.05 * Math.sin(t * 3), Math.atan2(camera.position.x - 2.25, camera.position.z - 6.05) + 0.12 * Math.sin(t * 2.3), 0.04 * Math.sin(t * 4));
        cartao.scale.setScalar(Math.max(0.001, voltar(entre(t, IN(5), IN(5) + 0.25))));
        notas.forEach((m, n) => {
          const t0 = IN(5) + 0.2 + n * 0.16, k = entre(t, t0, t0 + 0.75);
          if (k <= 0 || k >= 1) return;
          m.visible = true;
          m.position.set(lerp(2.25, CAIXA[0], k), lerp(1.5, CAIXA[1] + 0.3, k) + 1.2 * Math.sin(Math.PI * k), lerp(6.0, CAIXA[2] + 0.1, k));
          m.rotation.set(t * 6 + n, t * 4, t * 3);
        });
      } else {
        // f6: a luz apaga, a esteira e o banco ficam parados
        const l = lampadas[1], apaga = entre(t, tLuz + 0.05, tLuz + 0.2);
        l.bulbo.material.color.lerpColors(new THREE.Color("#fff3c4"), new THREE.Color("#3a3a3a"), apaga);
        l.cone.visible = t < tDesgasta - 0.1 && apaga < 1; l.cone.material.opacity = 0.22 * (1 - apaga);
        if (t < tDesgasta - 0.1) ceu.intensity = 1.85 - 0.35 * apaga;
      }
    } else {
      // f7: o sofá
      const base = [SX + 0.2, -1.55];
      posar(voce, { x: base[0], z: base[1], y: 0.37, r: 0, anim: "sit", fase: 0.2 }, t);
      voce.ossos.head.rotation.x += 0.05 * Math.sin(t * 9) * (t % 0.8 < 0.35 ? 1 : 0);
      pipoca.visible = true; pipoca.position.set(base[0] + 0.26, 0.84, base[1] + 0.36);
      const kp = ((t - IN(7)) % 0.85) / 0.35;
      if (kp < 1) { grao.visible = true; grao.position.set(base[0] + 0.26 * (1 - kp), 1.05 + 0.5 * Math.sin(Math.PI * kp) + 0.3 * kp, base[1] + 0.36 * (1 - kp) + 0.15 * kp); }
    }
    // braços da catraca: 120° por passagem
    rotores.forEach((r, i) => { r.giro.rotation.y = giros[i] * (2 * Math.PI) / 3; });
  };

  // ---------- câmera: cada plano começa num corte; dentro dele, interpola entre duas poses ----------
  const P = (az, el, d, alvo, fov = 34) => ({ az, el, d, alvo, fov });
  const mix = (a, b, k) => P(lerp(a.az, b.az, k), lerp(a.el, b.el, k), lerp(a.d, b.d, k), a.alvo.map((v, n) => lerp(v, b.alvo[n], k)), lerp(a.fov, b.fov, k));
  // no quadro vertical, com fov 34, a largura vista é ~0,34 × a distância: distâncias longas dão o ar isométrico
  const PLANOS = [
    [0, P(26, 32, 19.5, [0.8, 1.0, 3.6]), P(22, 34, 17.5, [0.8, 1.0, 3.4])],
    [tTorce - 0.06, P(18, 50, 30, [0, 0.4, -1.0]), P(22, 52, 28, [0, 0.4, -1.2])],
    [IN(2), P(8, 34, 18, [2.4, 0.8, 5.6]), P(4, 38, 19, [2.0, 0.8, 5.2])],
    [tAparecesse - 0.08, P(24, 56, 31, [0, 0.3, -0.8]), P(18, 58, 29, [0, 0.3, -1.0])],
    [tTravava - 0.12, P(14, 30, 9.5, [2.2, 1.0, 5.6]), P(8, 28, 8.6, [2.2, 1.0, 5.6])],
    [IN(3), P(-4, 30, 16, [-0.6, 1.4, 6.4]), P(-2, 32, 17, [-0.4, 1.4, 6.4])],
    [tVendem - 0.06, P(10, 50, 22, [1.4, 0.4, 6.2]), P(24, 54, 36, [2.6, 0.4, 5.0])],
    [IN(4), P(12, 28, 21, [0, 1.9, -0.6]), P(8, 30, 19.5, [0, 1.9, -0.6])],
    [tSome - 0.3, P(22, 56, 30, [0, 0.4, -0.8]), P(28, 58, 28, [0, 0.4, -0.8])],
    [IN(5), P(-14, 14, 9.5, [2.1, 1.45, 5.9]), P(-8, 16, 8.6, [2.1, 1.45, 5.9])],
    [tContinua - 0.08, P(20, 20, 10, [1.4, 1.4, 5.7]), P(26, 22, 9.2, [1.4, 1.4, 5.7])],
    [IN(6), P(6, 4, 5.2, [TX[1], 2.5, -6.1]), P(2, 2, 4.6, [TX[1], 2.5, -6.1])],
    [tDesgasta - 0.1, P(34, 24, 8.0, [TX[1], 0.7, TZ + 0.2]), P(40, 26, 7.2, [TX[1], 0.7, TZ + 0.2])],
    [tOcupa - 0.1, P(38, 34, 8.0, [BX[1], 0.6, BZ - 0.2]), P(44, 36, 7.2, [BX[1], 0.6, BZ - 0.2])],
    [IN(7), P(12, 12, 13, [SX + 0.2, 1.05, -1.2]), P(8, 12, 11.5, [SX + 0.2, 1.05, -1.2])],
    [tPaga - 0.06, P(-26, 18, 9.5, [SX + 0.2, 1.1, -1.3]), P(-20, 18, 8.8, [SX + 0.2, 1.1, -1.3])],
    [tSofa - 0.1, P(0, 16, 11.5, [SX + 0.2, 1.2, -1.2]), P(0, 16, 10.2, [SX + 0.2, 1.2, -1.2])],
  ];
  const pose = (t) => {
    let i = 0; while (i + 1 < PLANOS.length && t >= PLANOS[i + 1][0]) i++;
    const [de, a, b] = PLANOS[i], ate = PLANOS[i + 1] ? PLANOS[i + 1][0] : DUR, k = suave(entre(t, de, ate));
    return mix(a, b, k);
  };
  const enquadrar = (p, tremor = 0) => {
    const az = rad(p.az), el = rad(p.el), alvo = new THREE.Vector3(...p.alvo);
    camera.fov = p.fov; camera.updateProjectionMatrix();
    camera.position.set(alvo.x + p.d * Math.cos(el) * Math.sin(az), alvo.y + p.d * Math.sin(el) + tremor, alvo.z + p.d * Math.cos(el) * Math.cos(az));
    camera.lookAt(alvo.x, alvo.y + tremor, alvo.z); camera.updateMatrixWorld();
    const meia = Math.min(16, Math.max(7, p.d * 0.75));
    sol.target.position.set(alvo.x, 0, alvo.z); sol.position.set(alvo.x + 6, 14, alvo.z + 7);
    Object.assign(sol.shadow.camera, { left: -meia, right: meia, top: meia, bottom: -meia, near: 1, far: 60 }); sol.shadow.camera.updateProjectionMatrix();
  };

  // ---------- desenho 2D ----------
  const retangulo = (x, y, w, h, r, cor, borda, lw = 8) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, Math.min(r, w / 2, h / 2)); c.fillStyle = cor; c.fill(); if (lw > 0) { c.lineWidth = lw; c.strokeStyle = borda; c.stroke(); } };
  const escrever = (txt, x, y, px, cor, contorno = "#10151d", grossura = 12) => {
    c.font = `900 ${px}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = grossura; c.strokeStyle = contorno; if (grossura > 0) c.strokeText(txt, x, y); c.fillStyle = cor; c.fillText(txt, x, y);
  };
  const em = (x, y, k, giro, desenhar) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(Math.max(0.001, k), Math.max(0.001, k)); desenhar(); c.restore(); };
  function surge(t, t0, d = 0.26) { return voltar(lim((t - t0) / d)); }
  const projetar = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x * 0.5 + 0.5) * L, (-p.y * 0.5 + 0.5) * A]; };
  const selo = (x, y, txt, px, cor, corTexto, k, giro = 0) => em(x, y, k, giro, () => {
    c.font = `900 ${px}px Cena`; const w = c.measureText(txt).width + px * 1.0;
    retangulo(0, 0, w, px * 1.55, px * 0.4, cor, "#10151d", Math.max(6, px * 0.1)); escrever(txt, 0, px * 0.05, px, corTexto, "#000", 0);
  });
  const brilho = (x, y, r, a) => { c.save(); c.translate(x, y); c.fillStyle = `rgba(255,248,200,${a})`; c.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.18 : r, g = (i / 8) * Math.PI * 2; c.lineTo(Math.cos(g) * q, Math.sin(g) * q); } c.closePath(); c.fill(); c.restore(); };
  const balaoRaiva = (x, y, k) => em(x, y, k, 0, () => {
    c.lineJoin = "round"; c.beginPath(); c.moveTo(-12, 30); c.lineTo(-2, 58); c.lineTo(12, 30); c.closePath(); c.fillStyle = "#ffffff"; c.fill(); c.lineWidth = 6; c.strokeStyle = "#10151d"; c.stroke();
    c.beginPath(); c.ellipse(0, 0, 46, 40, 0, 0, Math.PI * 2); c.fill(); c.stroke();
    c.beginPath(); c.ellipse(0, 2, 30, 28, 0, 0, Math.PI * 2); c.fillStyle = "#ff4d3d"; c.fill();
    c.strokeStyle = "#10151d"; c.lineWidth = 5; c.lineCap = "round";
    c.beginPath(); c.moveTo(-19, -12); c.lineTo(-5, -4); c.moveTo(19, -12); c.lineTo(5, -4); c.stroke();
    c.fillStyle = "#10151d"; c.beginPath(); c.arc(-10, 4, 4, 0, Math.PI * 2); c.arc(10, 4, 4, 0, Math.PI * 2); c.fill();
    c.beginPath(); c.arc(0, 22, 9, Math.PI * 1.15, Math.PI * 1.85); c.stroke();
  });
  const puf = (x, y, k) => { for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2, r = 14 + 58 * k; c.beginPath(); c.arc(x + Math.cos(a) * r, y + Math.sin(a) * r * 0.8, 22 * (1 - k) + 6, 0, Math.PI * 2); c.fillStyle = `rgba(255,255,255,${0.95 * (1 - k)})`; c.fill(); } };
  const cartao2d = (x, y, k, giro) => em(x, y, k, giro, () => {
    const g = c.createLinearGradient(-80, -50, 80, 50); g.addColorStop(0, "#5b3df5"); g.addColorStop(1, "#1fb6ff");
    c.beginPath(); c.roundRect(-80, -50, 160, 100, 14); c.fillStyle = g; c.fill(); c.lineWidth = 6; c.strokeStyle = "#10151d"; c.stroke();
    c.fillStyle = "#f2c94c"; c.fillRect(-60, -14, 34, 26); escrever("DÉBITO", 14, -28, 24, "#ffffff", "#000", 0);
  });
  const coroa = (x, y, k) => em(x, y, k, -6, () => {
    c.beginPath(); c.moveTo(-50, 24); c.lineTo(-56, -26); c.lineTo(-26, 0); c.lineTo(0, -36); c.lineTo(26, 0); c.lineTo(56, -26); c.lineTo(50, 24); c.closePath();
    c.fillStyle = "#ffd60a"; c.fill(); c.lineWidth = 7; c.strokeStyle = "#10151d"; c.lineJoin = "round"; c.stroke();
  });
  const check = (x, y, s) => { c.beginPath(); c.moveTo(x - 18 * s, y); c.lineTo(x - 5 * s, y + 14 * s); c.lineTo(x + 20 * s, y - 16 * s); c.lineWidth = 10 * s; c.lineCap = "round"; c.lineJoin = "round"; c.strokeStyle = "#ffffff"; c.stroke(); };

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

  // HUD de tycoon: LOTAÇÃO (verde → vermelho) e LUCRO (vermelho → verde), sem número
  const serie = (pts) => (t) => { let i = 0; while (i + 1 < pts.length - 1 && t >= pts[i + 1][0]) i++; const [t0, v0] = pts[i], [t1, v1] = pts[i + 1]; return lerp(v0, v1, suave(entre(t, t0, t1))); };
  const lotacao = serie([[0, 0.42], [tTreinar, 0.46], [tTodo, 0.5], [tAparecesse, 0.74], [tDia, 0.97], [tTravava, 1.0], [IN(3) - 0.02, 1.0], [IN(3), 0.56], [tJaneiro, 0.58], [tJaneiro + 0.6, 0.9], [tSemanas, 0.86], [tSome + 0.5, 0.3], [IN(5), 0.28], [DUR, 0.22]]);
  const lucro = serie([[0, 1.0], [tTodo, 1.0], [tDia, 0.38], [tTravava + 0.2, 0.1], [IN(3) - 0.02, 0.1], [IN(3), 0.14], [IN(4), 0.46], [tSome, 0.5], [tSome + 0.5, 0.64], [IN(5), 0.66], [IN(6), 0.8], [IN(7), 0.86], [tPaga + 0.6, 0.9], [tPaga + 0.7, 0.97], [tSofa, 1.0], [DUR, 1.0]]);
  const painel = (cx, rotulo, v, cor, alerta, escala) => em(cx, 238, escala, 0, () => {
    retangulo(0, 0, 470, 150, 28, "#1d2430", alerta ? "#ff3b30" : "#0b0f16", alerta ? 12 : 9);
    escrever(rotulo, 0, -38, 44, "#ffffff", "#0b0f16", 0);
    retangulo(0, 26, 410, 52, 16, "#0b0f16", "#5b6575", 4);
    if (v > 0.03) retangulo(-200 + 200 * v, 26, 400 * v, 40, 12, cor, "#000", 0);
    for (let i = 1; i < 5; i++) retangulo(-200 + 80 * i, 26, 3, 42, 1, "#00000044", "#000", 0);
  });
  const hudTopo = (t) => {
    const vl = lotacao(t), vg = lucro(t);
    const alerta = vl >= 0.9 && Math.floor(t * 7) % 2 === 0;
    painel(290, "LOTAÇÃO", vl, `hsl(${Math.round(120 * (1 - vl))}, 80%, ${alerta ? 58 : 48}%)`, alerta, 1 + 0.06 * Math.max(pulso(t, tDia, 0.35), pulso(t, tTravava, 0.35), pulso(t, tSome + 0.2, 0.4)));
    painel(790, "LUCRO", vg, `hsl(${Math.round(120 * vg)}, 80%, ${t >= tSofa ? 54 : 46}%)`, false, 1 + 0.06 * Math.max(pulso(t, tTravava, 0.35), pulso(t, tPaga + 0.5, 0.35), pulso(t, tSofa, 0.45)));
    if (vl >= 0.9) em(500, 168, surge(t, tDia), 0, () => { c.beginPath(); c.moveTo(0, -34); c.lineTo(34, 26); c.lineTo(-34, 26); c.closePath(); c.fillStyle = alerta ? "#ff3b30" : "#ffd60a"; c.fill(); c.lineWidth = 6; c.strokeStyle = "#10151d"; c.lineJoin = "round"; c.stroke(); escrever("!", 0, 6, 44, "#10151d", "#000", 0); });
    if (t >= tSofa) for (let i = 0; i < 7; i++) brilho(790 + (hash(i) - 0.5) * 440, 238 + (hash(i + 4) - 0.5) * 150, 20 + 30 * hash(i + 9), pulso(t, tSofa + hash(i + 2) * 0.5, 0.5));
  };

  const hud = (t) => {
    let cimaDoHud = null;
    for (const [p, k] of raiva) { const [x, y] = projetar(p.g.position.x, p.g.position.y + 1.95, p.g.position.z); if (y > 320) balaoRaiva(x, y - 30, k * 0.9); }
    for (const [x, y, z, k] of pufs) { const [px, py] = projetar(x, y, z); puf(px, py, k); }
    if (t >= tTravava && t < IN(3)) selo(L / 2, 640, "TRAVOU!", 120, "#ff3b30", "#ffffff", surge(t, tTravava), -4);
    // placa OVERBOOKING pendurada
    if (t >= tOver && t < IN(4)) {
      const k = surge(t, tOver, 0.32), giro = 3 * Math.sin((t - tOver) * 5) * Math.exp(-(t - tOver) * 1.5);
      em(L / 2, 420, 1, giro, () => {
        c.strokeStyle = "#10151d"; c.lineWidth = 6; c.beginPath(); c.moveTo(-250, -90); c.lineTo(-250, 60 * k); c.moveTo(250, -90); c.lineTo(250, 60 * k); c.stroke();
        em(0, 140, k, 0, () => { retangulo(0, 0, 820, 170, 26, LARANJA, "#10151d", 12); escrever("OVERBOOKING", 0, 6, 112, "#ffffff", "#10151d", 0); });
      });
    }
    if (t >= tDebito && t < IN(6)) selo(L / 2, 560, "DÉBITO AUTOMÁTICO", 70, "#5b3df5", "#ffffff", surge(t, tDebito), -3);
    if (t >= tFirme && t < IN(6)) { const meses = ["FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET"], mes = meses[Math.floor((t - tFirme) / 0.22) % meses.length]; selo(L / 2, 1130, `TODO MÊS · ${mes}`, 62, "#2f9e44", "#ffffff", surge(t, tFirme), 3); }
    // f6: lista do que não se gasta
    const itens = [[tLuz, "SEM GASTO DE LUZ"], [tAparelho, "SEM DESGASTE"], [tEspaco, "ESPAÇO LIVRE"]];
    if (t >= IN(6) && t < IN(7)) itens.forEach(([t0, txt], i) => {
      if (t < t0) return;
      em(L / 2, 600 + i * 132, surge(t, t0), i % 2 ? 2 : -2, () => {
        c.font = "900 66px Cena"; const w = c.measureText(txt).width + 150;
        retangulo(0, 0, w, 104, 26, "#2f9e44", "#10151d", 9); c.beginPath(); c.arc(-w / 2 + 58, 0, 32, 0, Math.PI * 2); c.fillStyle = "#1f6f30"; c.fill(); check(-w / 2 + 58, 2, 1);
        escrever(txt, 36, 4, 66, "#ffffff", "#000", 0);
      });
    });
    // f7: coroa, cartão que voa da carteira ao LUCRO e a placa LUCRO LIMPO
    if (t >= IN(7)) {
      if (t >= tMelhor) { const [x, y] = projetar(voce.g.position.x, 2.05, voce.g.position.z); coroa(x, y - 40, surge(t, tMelhor)); if (t < tSofa) selo(x, y - 150, "MELHOR CLIENTE", 62, "#ffd60a", "#10151d", surge(t, tMelhor + 0.08), -3); }
      const kc = entre(t, tPaga - 0.05, tPaga + 0.7);
      if (kc > 0 && kc < 1) cimaDoHud = () => {
        const [x0, y0] = projetar(voce.g.position.x + 0.25, 0.75, voce.g.position.z + 0.3), kk = kc * kc * (3 - 2 * kc);
        const onde = (k) => [lerp(x0, 790, k), lerp(y0, 262, k) - 260 * Math.sin(Math.PI * k)];
        for (let i = 1; i < 6; i++) { const [x, y] = onde(Math.max(0, kk - i * 0.045)); brilho(x, y, 20, 0.75 - i * 0.12); }
        const [x, y] = onde(kk); cartao2d(x, y, voltar(lim(kc / 0.2)) * (1.25 - 0.6 * kk), 540 * kk);
      };
      if (t >= tSofa) em(L / 2, 640, surge(t, tSofa), -3, () => { retangulo(0, 0, 780, 190, 30, "#2f9e44", "#10151d", 12); escrever("LUCRO LIMPO", 0, 6, 120, "#ffffff", "#10151d", 0); });
    }
    hudTopo(t); if (cimaDoHud) cimaDoHud(); legenda(t);
  };

  const vinheta = (forca) => { const v = c.createRadialGradient(L / 2, A / 2, 600, L / 2, A / 2, 1250); v.addColorStop(0, "rgba(10,20,40,0)"); v.addColorStop(1, `rgba(10,16,30,${forca})`); c.fillStyle = v; c.fillRect(0, 0, L, A); };

  window.renderFrame = (f) => {
    const t = f / FPS;
    const p = pose(t);
    enquadrar(p, 0); // a câmera primeiro: o calendário e o cartão olham para ela
    mundoEm(t);
    const tremor = [[tTravava, 0.12], [tDia, 0.06], [tOver, 0.05], [tSome, 0.05]].reduce((s, [q, a]) => s + (t >= q && t < q + 0.3 ? a * (1 - (t - q) / 0.3) : 0), 0) * Math.sin(t * 95);
    enquadrar(p, tremor);
    renderer.render(scene, camera); c.drawImage(renderer.domElement, 0, 0); vinheta(0.22);
    hud(t);
    return tela.toDataURL("image/jpeg", 0.92);
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB, corte opcional]; nada passa
  // da última palavra: o vídeo corta seco para o quadro 0 (loop)
  const ev = []; const som = (t, nome, db = -12, fim = null) => { if (t < DUR - 0.05) ev.push([+t.toFixed(3), nome, db, +Math.min(fim ?? DUR, DUR).toFixed(3)]); };
  som(0.02, "swishes-and-zips/swish-soft", -15);
  for (let j = 0; j < 4; j++) { const t0 = tEntra(j) + distAte(caminhoEntra(j), 1) / 2.3 + 0.1; if (t0 > 0.05 && t0 < IN(2)) som(t0, "mechanical/mechanical-ratchet-light", -17); }
  som(tTorce, "pops/pop-small-in", -16);
  som(IN(2) - 0.03, "whooshes/whoosh-medium-soft", -14); som(tTodo, "booms-and-bass/bass-rumble-medium", -14, tTravava + 0.4);
  for (let k = 0; k < 8; k++) som(parte2(k * 2) + 0.4, "foley/foley-fabric-touch", -18);
  som(tAparecesse - 0.08, "swipes/swipe-fast-firm", -14);
  for (let k = 0; k < 6; k++) som(tMesmo + k * 0.14, "pops/pop-small-in", -18);
  som(tDia, "notifications/notification-alert-clear", -14);
  som(tTravava - 0.12, "swipes/swipe-fast-firm", -14); som(tTravava, "mechanical/mechanical-lock-heavy", -10); som(tTravava + 0.02, "impacts/impact-heavy-hard", -13); som(tTravava + 0.15, "notifications/notification-error-clear", -15);
  som(IN(3) - 0.03, "swipes/swipe-fast-firm", -14); som(tOver, "impacts/impact-medium-firm", -12); som(tOver + 0.02, "pops/pop-large-in", -14);
  som(tVendem - 0.06, "whooshes/whoosh-slow-soft", -15);
  for (let j = 0; j < 11; j++) { const tp = paga3(j); if (tp > IN(3) && tp < IN(4) - 0.1) som(tp + 0.3, j % 3 ? "money/money-coin-drop" : "money/money-register", j % 3 ? -17 : -15); }
  som(IN(4) - 0.03, "swipes/swipe-fast-firm", -14); som(tConta - 0.05, "appear-and-vanish/appear-flip-quick", -13);
  for (let n = 0; n < 6; n++) som(tJaneiro + n * 0.09, "pops/pop-small-in", -16);
  som(tTreina, "everyday-props/props-page-turn", -11); som(tSemanas, "everyday-props/props-page-turn", -11);
  som(tSome, "appear-and-vanish/appear-poof", -12); for (let n = 0; n < 5; n++) som(tSome + 0.05 + n * 0.09, "pops/pop-medium-out", -17);
  som(IN(5) - 0.03, "swipes/swipe-fast-firm", -14); som(tDebito, "money/money-card-tap", -12); som(IN(5) + 0.2, "money/money-notes", -14);
  som(tContinua - 0.08, "whooshes/whoosh-fast-soft", -15); som(tFirme, "money/money-register", -13);
  som(IN(6) - 0.03, "swipes/swipe-fast-firm", -14); som(tLuz + 0.05, "mechanical/mechanical-switch-heavy", -10); som(tLuz + 0.1, "tones/tone-step-1", -16);
  som(tDesgasta - 0.1, "swipes/swipe-fast-soft", -15); som(tAparelho, "tones/tone-step-3", -16);
  som(tOcupa - 0.1, "swipes/swipe-fast-soft", -15); som(tEspaco, "tones/tone-step-5", -16);
  som(IN(7) - 0.03, "whooshes/whoosh-medium-soft", -13); som(tMelhor, "shimmers/shimmer-short-bright", -15);
  som(tPaga - 0.05, "foley/foley-card-slide", -13); som(tPaga + 0.62, "money/money-register", -12);
  som(tSofa, "notifications/notification-success-sparkle", -13); som(tSofa + 0.02, "impacts/impact-heavy-firm", -15);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
