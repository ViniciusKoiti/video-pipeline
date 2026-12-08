// "Duelo no balcão: à vista ou parcelado?" (storyboard-v2.md). Short low-poly de faroeste.
// Toda ação fica presa a uma palavra de tempos-final.json. window.renderFrame(f) não usa relógio.
// tau é o tempo do pote: só difere de t no rebobinar, quando roda ao contrário.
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

const FORNO = [1.3, -3.6];
const TOPO = 1.05; // tampo do balcão
const TAXA = 0.008;
const SALDOS = Array.from({ length: 13 }).reduce((s, _, k) => (k ? [...s, s[k - 1] * (1 + TAXA) - 100] : [1200]), []);
const reais = (v) => `R$ ${Math.round(v).toLocaleString("pt-BR")}`;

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
  const tBate = 0.1, tPerde = T(1, "perder");
  const tRosto1 = 0.95, tBrota = 1.45, tForno = IN(2) - 0.02;
  const tRostoV = T(2, "De") - 0.55, tCartazA = T(2, "De") + 0.05, tRostoP = T(2, "hoje") + 0.32, tDuelo = T(2, "Do") + 0.05, tCartazB = T(2, "outro"), tDoze = T(2, "doze");
  const tPote = IN(3), tPago = IN(4) + 0.08, tMergulho = IN(4) + 0.95, tSobram = T(4, "sobram"), tSessenta = T(4, "sessenta");
  const tRebo = IN(5), tVolta = T(5, "Com") - 0.05, tDez = T(5, "dez"), tEco = T(5, "economiza"), tCento = T(5, "cento", 1), tGanha = T(5, "ganha");
  const tLinha = IN(6), tCinco = T(6, "cinco"), tEmpata = T(6, "empata"), tAbaixo = T(6, "Abaixo");
  const tGasta = T(7, "gastar"), tFumaca = T(7, "pote"), tAtraso = T(7, "a") - 0.58, tSumir = T(7, "sumir");
  const tFim = IN(8);
  const tMes = (k) => (k >= 12 ? tPago : tPote + 0.85 + 3.0 * Math.sqrt((k - 1) / 10.6));
  const meses = (tau) => { let k = 0; while (k < 12 && tau >= tMes(k + 1)) k++; return k; };
  const tempoPote = (t) => (t >= tRebo && t < tVolta ? lerp(tRebo - 0.15, tPote + 0.4, suave(lim((t - tRebo - 0.1) / (tVolta - tRebo - 0.1)))) : t);

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  renderer.setPixelRatio(1); renderer.setSize(L, A);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const textura = (w, h, desenhar) => {
    const t = document.createElement("canvas"); t.width = w; t.height = h; const p = t.getContext("2d"); desenhar(p, w, h);
    const tex = new THREE.CanvasTexture(t); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    tex.redesenhar = (f) => { p.clearRect(0, 0, w, h); f(p, w, h); tex.needsUpdate = true; };
    return tex;
  };
  const texto = (p, txt, x, y, px, cor) => { p.fillStyle = cor; p.font = `900 ${px}px Cena`; p.textAlign = "center"; p.textBaseline = "middle"; p.fillText(txt, x, y); };

  const scene = new THREE.Scene();
  scene.background = textura(4, 512, (p) => {
    const g = p.createLinearGradient(0, 0, 0, 512);
    g.addColorStop(0, "#5a63b8"); g.addColorStop(0.28, "#e8806a"); g.addColorStop(0.46, "#ffc27a"); g.addColorStop(1, "#ffdca0"); p.fillStyle = g; p.fillRect(0, 0, 4, 512);
  });
  scene.fog = new THREE.Fog("#f0b27a", 30, 110);

  const camera = new THREE.PerspectiveCamera(40, L / A, 0.1, 400);
  const sol = new THREE.DirectionalLight("#ffdcae", 2.35);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
  sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  const hemi = new THREE.HemisphereLight("#fff0e0", "#a86f46", 1.65);
  scene.add(sol, sol.target, hemi);

  // fundo (desfocado nas cenas do pote) e frente (balcão e o que está em cima dele)
  const fundo = new THREE.Group(), frente = new THREE.Group(); scene.add(fundo, frente);

  // chão, pedras, mesas ao longe, sol
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), mat("#d79d5f"));
  chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; fundo.add(chao);
  const pedras = new THREE.Group();
  for (let i = 0; i < 70; i++) {
    const x = (hash(i) - 0.5) * 34, z = (hash(i + 90) - 0.5) * 30;
    if (Math.abs(x) < 4.2 && z > 4 && z < 7.2) continue; // a linha da cena 6 fica limpa
    const m = malha(new THREE.DodecahedronGeometry(0.07 + hash(i + 7) * 0.13, 0), i % 2 ? "#b57a45" : "#c68c52", x, 0.03, z, pedras, { flatShading: true }); m.scale.y = 0.5;
  }
  fundo.add(achatar(pedras));
  [[-34, -62, 9, 7], [-8, -80, 14, 11], [28, -66, 8, 9], [52, -50, 10, 6], [-58, -34, 11, 8]].forEach(([x, z, r, h]) => {
    malha(new THREE.CylinderGeometry(r * 0.72, r, h, 7), "#b0583a", x, h / 2 - 0.4, z, fundo, { flatShading: true });
  });
  const disco = new THREE.Mesh(new THREE.CircleGeometry(5.5, 32), new THREE.MeshBasicMaterial({ color: "#fff0b4", fog: false })); disco.position.set(13, 11, -75); fundo.add(disco);
  const cacto = (x, z, s) => {
    const g = new THREE.Group(); cil(0.28, 0.3, 2.6, "#4f8a3c", 0, 1.3, 0, g, 8);
    for (const [lado, y] of [[-1, 1.2], [1, 1.6]]) { caixa(0.55, 0.26, 0.26, "#4f8a3c", lado * 0.45, y, 0, g); cil(0.15, 0.15, 0.85, "#4f8a3c", lado * 0.68, y + 0.34, 0, g, 8); }
    achatar(g); g.position.set(x, 0, z); g.scale.setScalar(s); fundo.add(g);
  };
  [[-9.5, -5, 1.1], [9.8, -4, 0.9], [-12, 3, 0.8], [11.5, 6, 1.2], [-6, -16, 1.4], [8, -18, 1.1], [-16, -11, 1.3], [15, -12, 1]].forEach(([x, z, s]) => cacto(x, z, s));

  // fachadas de faroeste
  const placa = (txt, w, h, corFundo, cor) => new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({
    map: textura(768, Math.round(768 * h / w), (p, W, H) => { p.fillStyle = corFundo; p.fillRect(0, 0, W, H); p.strokeStyle = cor; p.lineWidth = H * 0.07; p.strokeRect(H * 0.08, H * 0.08, W - H * 0.16, H - H * 0.16); texto(p, txt, W / 2, H * 0.54, H * 0.56, cor); }),
  }));
  const fachada = (x, z, w, h, cor, escuro, nome, giro = 0) => {
    const raiz = new THREE.Group(), g = new THREE.Group();
    caixa(w, h * 0.72, 2.4, cor, 0, h * 0.36, 0, g); caixa(w + 0.3, h * 0.42, 0.3, cor, 0, h * 0.8, 1.15, g); caixa(w + 0.55, 0.18, 0.5, escuro, 0, h * 1.02, 1.15, g);
    caixa(w + 0.5, 0.14, 1.5, escuro, 0, h * 0.52, 1.9, g); for (const px of [-w / 2, w / 2]) cil(0.08, 0.1, h * 0.52, escuro, px, h * 0.26, 2.55, g, 6);
    caixa(1.0, h * 0.4, 0.08, "#4a2a14", 0, h * 0.2, 1.23, g);
    for (const px of [-w * 0.3, w * 0.3]) { caixa(0.95, 0.95, 0.07, escuro, px, h * 0.27, 1.22, g); caixa(0.72, 0.72, 0.08, "#7fb0c0", px, h * 0.27, 1.24, g); }
    caixa(w, 0.12, 0.6, "#8a5a30", 0, 0.06, 1.7, g);
    raiz.add(achatar(g)); const p = placa(nome, w * 0.82, h * 0.2, "#f4ddb0", "#5a2c10"); p.position.set(0, h * 0.8, 1.32); raiz.add(p);
    raiz.position.set(x, 0, z); raiz.rotation.y = rad(giro); fundo.add(raiz);
  };
  fachada(-6.6, -9.5, 5, 4.6, "#c9884e", "#7a4322", "BANCO", 14); fachada(0, -11, 6.2, 5.6, "#b9603f", "#6d321e", "ARMAZÉM"); fachada(6.8, -9.2, 5, 4.4, "#d3a066", "#80512a", "SALOON", -16);

  // forno à venda
  const forno = new THREE.Group(); forno.position.set(FORNO[0], 0, FORNO[1]); fundo.add(forno);
  { const g = new THREE.Group(); cil(1.4, 1.5, 0.7, "#8f8a86", 0, 0.35, 0, g, 14);
    for (let k = 0; k < 5; k++) {
      const r = 1.24 * Math.cos(rad(k * 17)), y = 0.86 + 1.32 * Math.sin(rad(k * 17)), n = Math.max(6, Math.round((2 * Math.PI * r) / 0.5));
      for (let i = 0; i < n; i++) {
        const a = ((i + (k % 2) * 0.5) / n) * Math.PI * 2, frenteB = Math.atan2(Math.sin(a), Math.cos(a));
        if (k < 3 && Math.abs(frenteB) < 0.52) continue;
        const b = caixa(0.46, 0.34, 0.28, ["#c4562c", "#a84224", "#d46634"][Math.floor(hash(k * 31 + i) * 3)], Math.sin(a) * r, y, Math.cos(a) * r, g); b.rotation.y = a; b.rotation.x = rad(-k * 15);
      }
    }
    const cup = malha(new THREE.SphereGeometry(0.66, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), "#a84224", 0, 2.02, 0, g, { flatShading: true }); cup.scale.y = 0.62;
    cil(0.2, 0.24, 1.1, "#6d2a1a", 0, 2.75, -0.5, g); cil(0.3, 0.3, 0.13, "#4f1c10", 0, 3.34, -0.5, g); forno.add(achatar(g)); }
  { const f = new THREE.Mesh(new THREE.CircleGeometry(0.62, 20, 0, Math.PI), new THREE.MeshBasicMaterial({ color: "#2a0f06" })); f.position.set(0, 0.7, 1.08); forno.add(f); }
  const chamas = Array.from({ length: 5 }, (_, i) => { const m = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.5, 6), new THREE.MeshBasicMaterial({ color: i % 2 ? "#ffd60a" : "#ff7a1a" })); m.position.set(-0.36 + i * 0.18, 0.92, 1.12); forno.add(m); return m; });

  // calendário num poste
  const folha = (n) => (p, W, H) => {
    p.fillStyle = "#fdf3da"; p.fillRect(0, 0, W, H); p.fillStyle = "#b3261c"; p.fillRect(0, 0, W, H * 0.24);
    texto(p, "MÊS", W / 2, H * 0.13, H * 0.14, "#ffffff"); texto(p, String(n), W / 2, H * 0.64, H * 0.5, "#2a1a0c");
  };
  const texMes = textura(400, 440, folha(1));
  const calendario = new THREE.Group(); calendario.position.set(-1.35, 3.15, -4.2); fundo.add(calendario);
  caixa(2.3, 2.5, 0.15, "#5a3418", 0, 0, -0.1, calendario); caixa(0.2, 3.2, 0.2, "#5a3418", 0, -1.7, -0.2, calendario);
  const paginaMes = new THREE.Mesh(new THREE.PlaneGeometry(2.05, 2.25), new THREE.MeshBasicMaterial({ map: texMes })); calendario.add(paginaMes);
  const virando = new THREE.Group(); virando.position.set(0, 1.12, 0.02); calendario.add(virando);
  { const m = new THREE.Mesh(new THREE.PlaneGeometry(2.05, 2.25), new THREE.MeshBasicMaterial({ color: "#efe2c0", side: THREE.DoubleSide })); m.position.y = -1.12; virando.add(m); }

  // cartazes de procurado
  const papel = (p, W, H) => {
    p.fillStyle = "#ecd6a4"; p.beginPath(); p.moveTo(0, 0);
    for (let i = 1; i <= 12; i++) p.lineTo(W * i / 12, i % 2 ? 12 : 0);
    for (let i = 1; i <= 14; i++) p.lineTo(W - (i % 2 ? 10 : 0), H * i / 14);
    for (let i = 11; i >= 0; i--) p.lineTo(W * i / 12, H - (i % 2 ? 12 : 0));
    for (let i = 13; i >= 0; i--) p.lineTo(i % 2 ? 10 : 0, H * i / 14);
    p.fill(); p.strokeStyle = "#6a3d17"; p.lineWidth = 8; p.strokeRect(34, 34, W - 68, H - 68);
    texto(p, "PROCURADO", W / 2, 112, 82, "#4a2408");
  };
  const cartazA = (p, W, H) => {
    papel(p, W, H); texto(p, "À VISTA", W / 2, 250, 136, "#b3261c");
    p.fillStyle = "#b98a4c"; p.beginPath(); p.ellipse(W / 2, 505, 130, 120, 0, 0, Math.PI * 2); p.fill();
    p.beginPath(); p.moveTo(W / 2 - 70, 400); p.lineTo(W / 2 + 70, 400); p.lineTo(W / 2 + 34, 355); p.lineTo(W / 2 + 60, 325); p.lineTo(W / 2 - 60, 325); p.lineTo(W / 2 - 34, 355); p.fill();
    p.fillStyle = "#5a2c10"; p.fillRect(W / 2 - 50, 372, 100, 18); texto(p, "R$", W / 2, 510, 110, "#4a2408"); texto(p, "R$ 1.200", W / 2, 715, 118, "#2a1604");
  };
  const cartazB = (cartas, semJuros) => (p, W, H) => {
    papel(p, W, H); texto(p, "12 × R$ 100", W / 2, 250, 100, "#1f4f8a");
    for (let i = 0; i < cartas; i++) {
      const x = 112 + (i % 4) * 126, y = 340 + Math.floor(i / 4) * 104;
      p.fillStyle = "#3d7fc4"; p.beginPath(); p.roundRect(x, y, 108, 82, 10); p.fill(); texto(p, "100", x + 54, y + 44, 40, "#ffffff");
    }
    if (semJuros) texto(p, "SEM JUROS", W / 2, 715, 100, "#2a1604");
  };
  const texB = textura(600, 800, cartazB(0, false));
  const cartaz = (tex, x) => {
    const g = new THREE.Group(); caixa(0.18, 3.0, 0.16, "#5a3418", 0, -1.6, -0.14, g); caixa(2.3, 0.16, 0.2, "#5a3418", 0, 1.46, -0.06, g);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 2.8), new THREE.MeshBasicMaterial({ map: tex, transparent: true, fog: false })); g.add(m);
    g.position.set(x, 3.0, -1.5); fundo.add(g); return g;
  };
  const posteA = cartaz(textura(600, 800, cartazA), -1.75), posteB = cartaz(texB, 1.75);

  // balcão
  const balcao = new THREE.Group();
  caixa(4.6, 0.16, 1.45, "#8a5326", 0, TOPO - 0.08, 0, balcao); caixa(4.4, 0.9, 0.1, "#6a3a18", 0, 0.45, 0.58, balcao);
  for (const x of [-2.15, 2.15]) caixa(0.16, 0.95, 1.25, "#5a3014", x, 0.47, 0, balcao);
  for (let i = 0; i < 9; i++) caixa(0.04, 0.88, 0.02, "#4f290f", -1.9 + i * 0.475, 0.45, 0.64, balcao);
  for (let i = 0; i < 3; i++) caixa(4.5, 0.012, 0.02, "#6f401a", 0, TOPO + 0.006, -0.4 + i * 0.4, balcao);
  frente.add(achatar(balcao));

  // saco de dinheiro
  const saco = new THREE.Group(); frente.add(saco);
  { const b = malha(new THREE.SphereGeometry(0.55, 14, 10), "#c79a5a", 0, 0.46, 0, saco, { flatShading: true }); b.scale.set(1.05, 0.86, 0.9);
    cil(0.17, 0.3, 0.32, "#c79a5a", 0, 0.98, 0, saco); cil(0.2, 0.2, 0.09, "#6a3a18", 0, 1.1, 0, saco); cil(0.3, 0.17, 0.22, "#b88a4c", 0, 1.24, 0, saco);
    const r = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.44), new THREE.MeshBasicMaterial({ transparent: true, map: textura(320, 224, (p) => texto(p, "R$", 160, 118, 170, "#4a2408")) })); r.position.set(0, 0.47, 0.52); saco.add(r); }

  const matOuro = mat("#ffc524", { emissive: "#5a3a00" }), matMiolo = mat("#e39a0c", { emissive: "#3a2400" });
  const matCinza = mat("#8d8780"), matCinzaM = mat("#6f6a64");
  const geoMoeda = new THREE.CylinderGeometry(0.2, 0.2, 0.07, 20), geoMiolo = new THREE.CylinderGeometry(0.125, 0.125, 0.082, 20);
  const novaMoeda = () => { const m = new THREE.Group(); const a = new THREE.Mesh(geoMoeda, matOuro), b = new THREE.Mesh(geoMiolo, matMiolo); a.castShadow = true; m.add(a, b); frente.add(m); return m; };
  // moedas que iam brotar do saco, com folhinhas
  const brotos = Array.from({ length: 7 }, (_, i) => {
    const m = novaMoeda(); const folhas = new THREE.Group(); m.add(folhas);
    for (const lado of [-1, 1]) { const f = malha(new THREE.SphereGeometry(0.1, 8, 6), "#4fb83a", lado * 0.13, 0, -0.24, folhas); f.scale.set(1.3, 0.25, 0.7); f.rotation.y = lado * 0.6; }
    return { m, folhas, x: -0.7 + Math.cos(rad(15 + i * 25)) * 0.82, y: 2.35 + Math.sin(rad(15 + i * 25)) * 0.85 };
  });

  // pote de vidro
  const pote = new THREE.Group(); pote.position.set(0, TOPO, 0.1); frente.add(pote);
  { const vidro = new THREE.MeshPhongMaterial({ color: "#d8f4ff", transparent: true, opacity: 0.17, shininess: 90, side: THREE.DoubleSide, depthWrite: false });
    const corpo = new THREE.Mesh(new THREE.CylinderGeometry(0.92, 0.92, 1.8, 32, 1, true), vidro); corpo.position.y = 0.9; corpo.renderOrder = 5; pote.add(corpo);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.93, 0.93, 0.05, 32), mat("#b9dbe6")); base.position.y = 0.025; pote.add(base);
    for (const [y, r] of [[1.82, 0.93], [0.06, 0.93]]) { const a = new THREE.Mesh(new THREE.TorusGeometry(r, 0.045, 8, 40), mat("#e8fbff", { emissive: "#28444c" })); a.rotation.x = Math.PI / 2; a.position.y = y; pote.add(a); }
    for (const [ang, w, o] of [[-38, 0.13, 0.5], [-28, 0.05, 0.4], [44, 0.08, 0.28]]) { const b = new THREE.Mesh(new THREE.PlaneGeometry(w, 1.5), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: o, depthWrite: false })); b.position.set(Math.sin(rad(ang)) * 0.93, 0.93, Math.cos(rad(ang)) * 0.93); b.rotation.y = rad(ang); b.renderOrder = 6; pote.add(b); } }
  const texNota = textura(256, 138, (p, W, H) => { p.fillStyle = "#3f9e58"; p.fillRect(0, 0, W, H); p.strokeStyle = "#d9f5d0"; p.lineWidth = 8; p.strokeRect(12, 12, W - 24, H - 24); p.fillStyle = "#d9f5d0"; p.beginPath(); p.arc(W / 2, H / 2, 46, 0, Math.PI * 2); p.fill(); texto(p, "100", W / 2, H / 2 + 3, 48, "#1c5a2e"); });
  const lateral = mat("#2f7d44"), topoNota = new THREE.MeshLambertMaterial({ map: texNota });
  const geoNota = new THREE.BoxGeometry(1.1, 0.075, 0.6);
  const notas = Array.from({ length: 12 }, () => { const m = new THREE.Mesh(geoNota, [lateral, lateral, topoNota, lateral, lateral, lateral]); m.castShadow = true; frente.add(m); return m; });
  const lugarNota = (i) => [(hash(i) - 0.5) * 0.16, TOPO + 0.3 + i * 0.105, 0.1 + (hash(i + 20) - 0.5) * 0.14];
  const LUGAR_SOBRA = [[-0.45, 0.1, 0.35], [0.02, 0.1, 0.5], [0.46, 0.1, 0.3], [-0.24, 0.1, -0.15], [0.28, 0.1, -0.1], [-0.2, 0.18, 0.3], [0.2, 0.19, 0.2]];
  const sobra = LUGAR_SOBRA.map(() => novaMoeda());

  // duas pilhas: desconto de 120 × sobra de 66
  const geoDisco = new THREE.CylinderGeometry(0.44, 0.44, 0.15, 28);
  const pilha = (n, x, claro, escuro) => Array.from({ length: n }, (_, i) => { const m = new THREE.Mesh(geoDisco, mat(i % 2 ? claro : escuro)); m.castShadow = m.receiveShadow = true; m.position.set(x + (hash(i + n) - 0.5) * 0.06, TOPO + 0.08 + i * 0.162, 0.1); frente.add(m); return m; });
  const alta = pilha(12, -0.72, "#ffcb30", "#eba312"), baixa = pilha(7, 0.72, "#ffcb30", "#eba312");

  // linha do desconto no chão
  const linha = new THREE.Group(); fundo.add(linha);
  const tracos = Array.from({ length: 48 }, (_, i) => caixa(0.128, 0.05, 0.26, "#fff6dd", -3 + i * 0.1277, 0.04, 5.4, linha));
  const marcas = Array.from({ length: 11 }, (_, i) => caixa(0.07, 0.06, i % 5 ? 0.45 : 0.85, "#fff6dd", -3 + i * 0.6, 0.045, 5.4, linha));
  const zona = (x, cor) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(2.95, 2.0), new THREE.MeshBasicMaterial({ color: cor, transparent: true, opacity: 0.55, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.set(x, 0.02, 5.4); linha.add(m); return m; };
  const zonaE = zona(-1.52, "#2f7fe0"), zonaD = zona(1.52, "#ffcf1a");
  const bandeira = new THREE.Group(); linha.add(bandeira);
  cil(0.05, 0.06, 1.9, "#5a3418", 0, 0.95, 0, bandeira, 8);
  { const f = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(0.95, -0.27), new THREE.Vector2(0, -0.55)]); const m = new THREE.Mesh(new THREE.ShapeGeometry(f), new THREE.MeshBasicMaterial({ color: "#e5382f", side: THREE.DoubleSide })); m.position.set(0.03, 1.9, 0); bandeira.add(m); }

  // confete
  const CORES = ["#ff4d6d", "#ffd60a", "#3ddc97", "#4cc9f0", "#b517ff", "#ff8c1a"];
  const geoConf = new THREE.PlaneGeometry(0.1, 0.15);
  const confete = Array.from({ length: 110 }, (_, i) => { const m = new THREE.Mesh(geoConf, new THREE.MeshBasicMaterial({ color: CORES[i % CORES.length], side: THREE.DoubleSide })); frente.add(m); return m; });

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
    fundo.add(obj);
    const mixer = new THREE.AnimationMixer(obj);
    const clipes = Object.fromEntries(gltf.animations.map((c) => [c.name, c]));
    const ossos = Object.fromEntries(["leg-left", "leg-right", "torso", "arm-left", "arm-right", "head"].map((n) => [n, obj.getObjectByName(n)]));
    const escalas = Object.fromEntries(Object.entries(ossos).map(([n, o]) => [n, o.scale.clone()]));
    const ESCALA = 1.75;
    const animar = (t, atos, fase = 0) => {
      let a = atos[0]; for (const x of atos) if (t >= x.de) a = x;
      if (a.rota) {
        const k = lim((t - a.de) / (a.ate - a.de)), n = a.rota.length - 1, s = Math.min(n - 1, Math.floor(k * n)), r = k * n - s;
        const [p, q] = [a.rota[s], a.rota[s + 1]];
        obj.position.set(lerp(p[0], q[0], r), 0, lerp(p[1], q[1], r)); obj.rotation.y = Math.atan2(q[0] - p[0], q[1] - p[1]);
      } else { obj.position.set(a.pos[0], 0, a.pos[1]); obj.rotation.y = rad(a.olhar); }
      mixer.stopAllAction();
      for (const [n, o] of Object.entries(ossos)) o.scale.copy(escalas[n]);
      const clipe = clipes[a.anim]; const acao = mixer.clipAction(clipe); acao.play();
      acao.time = (Math.max(0, t - a.de) + fase) % clipe.duration; mixer.update(0);
      for (const n of ["leg-left", "leg-right"]) ossos[n].scale.y *= 1.7;
      ossos.torso.scale.y *= 1.3;
      for (const n of ["arm-left", "arm-right"]) ossos[n].scale.y /= 1.3;
      ossos.head.scale.y /= 1.3; ossos.head.scale.multiplyScalar(0.85);
      obj.scale.setScalar(ESCALA); obj.position.y = 0.176 * 0.7 * ESCALA;
      obj.updateMatrixWorld(true);
    };
    return { obj, ossos, animar };
  };
  const padeiro = await personagem("padeiro", { tunica: "#f2ede0", calca: "#6b5a4a", sapato: "#2f2219", gola: "#d4452f", cabelo: "#7a4a22", cinto: "#c2a26a" });
  const vendedor = await personagem("vendedor", { tunica: "#5a2230", calca: "#2a2630", sapato: "#150f0b", gola: "#e8c98a", cabelo: "#1c1410", cinto: "#d9a521" });
  const chapeuPao = new THREE.Group();
  cil(0.27, 0.27, 0.24, "#ffffff", 0, 0.08, 0, chapeuPao); { const s = malha(new THREE.SphereGeometry(0.36, 12, 8), "#ffffff", 0, 0.32, 0, chapeuPao); s.scale.y = 0.68; }
  const chapeuVende = new THREE.Group();
  cil(0.66, 0.66, 0.06, "#6a3f1e", 0, 0, 0, chapeuVende, 20); cil(0.27, 0.34, 0.4, "#6a3f1e", 0, 0.2, 0, chapeuVende, 16); cil(0.345, 0.355, 0.09, "#c0392b", 0, 0.08, 0, chapeuVende, 16);
  fundo.add(chapeuPao, chapeuVende);

  const CASA_P = [-2.3, 1.9], CASA_V = [2.3, 1.9], PERTO_A = [-3.0, 0.3];
  const ATOS_P = [
    { de: 0, anim: "idle", pos: CASA_P, olhar: 48 }, { de: tCartazA, anim: "interact-right", pos: PERTO_A, olhar: 40 }, { de: tRostoP, anim: "idle", pos: CASA_P, olhar: 48 },
    { de: tPote, anim: "idle", pos: CASA_P, olhar: 55 }, { de: tGanha, anim: "emote-yes", pos: CASA_P, olhar: 25 },
    { de: tLinha, anim: "idle", pos: [-3.0, 5.4], olhar: 90 }, { de: tLinha + 0.25, anim: "walk", rota: [[-3.0, 5.4], [-0.5, 5.4]], ate: tEmpata },
    { de: tEmpata, anim: "emote-yes", pos: [-0.5, 5.4], olhar: 8 }, { de: tAbaixo, anim: "idle", pos: [-0.5, 5.4], olhar: -25 },
    { de: IN(7), anim: "interact-right", pos: [-1.7, 1.15], olhar: 58 }, { de: tFumaca + 0.5, anim: "idle", pos: [-1.75, 1.1], olhar: 40 }, { de: tAtraso, anim: "emote-no", pos: [-1.75, 1.1], olhar: 10 },
    { de: tFim, anim: "idle", pos: [-3.05, 0.35], olhar: 22 },
  ];
  const ATOS_V = [
    { de: 0, anim: "idle", pos: CASA_V, olhar: -48 }, { de: tCartazB, anim: "interact-left", pos: CASA_V, olhar: -35 }, { de: tCartazB + 0.9, anim: "idle", pos: CASA_V, olhar: -48 },
    { de: tGanha, anim: "emote-no", pos: CASA_V, olhar: -30 }, { de: tLinha, anim: "idle", pos: CASA_V, olhar: -45 },
    { de: tFim, anim: "idle", pos: [3.05, 0.35], olhar: -22 },
  ];

  // poeira desenhada no HUD
  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");

  const mundo = (t, tau) => {
    const cena7 = t >= IN(7) && t < tFim, dividida = t >= tFim;
    const emPote = (t >= tPote && t < tPago - 0.08) || (t >= tMergulho && t < tVolta) || cena7;
    // saco
    saco.visible = t < tPote || dividida;
    const queda = 1 - lim(t / tBate), achata = pulso(t, tBate, 0.22);
    saco.position.set(dividida || t >= tRostoV ? 0 : -0.9, TOPO + 0.9 * queda * queda, 0.1); saco.scale.set(1 + 0.22 * achata, 1 - 0.22 * achata, 1 + 0.22 * achata);
    brotos.forEach(({ m, folhas, x, y }, i) => {
      const nasce = lim((t - tBrota - i * 0.04) / 0.22), morre = lim((t - tPerde - 0.05 - i * 0.09) / 0.45);
      m.visible = t >= tBrota && t < tForno && nasce > 0 && morre < 1;
      m.position.set(x, y + 0.04 * Math.sin(t * 5 + i) - 1.1 * morre * morre, 0.25); m.rotation.set(rad(90) + morre * 1.5, 0, morre * 2); m.scale.setScalar(Math.max(0.001, voltar(nasce) * (1 - 0.75 * morre)));
      const apagada = morre > 0.02; m.children[0].material = apagada ? matCinza : matOuro; m.children[1].material = apagada ? matCinzaM : matMiolo; folhas.visible = !apagada;
    });
    // cartazes
    for (const [g, de] of [[posteA, tCartazA], [posteB, tCartazB]]) {
      const visivel = (t >= de - 0.12 && t < tPote) || dividida; g.visible = visivel;
      const k = dividida ? 1 : lim((t - de + 0.12) / 0.16);
      g.position.y = 3.0 + 3.4 * (1 - k * k); g.rotation.z = (g === posteA ? 1 : -1) * 0.05 * (dividida ? 0.4 : Math.exp(-Math.max(0, t - de) * 6) * Math.sin((t - de) * 28) + 0.4);
    }
    const cartas = dividida || t >= T(2, "juros") ? 12 : Math.max(0, Math.min(12, Math.floor((t - tDoze) / 0.065) + 1));
    const chaveB = `${cartas}|${dividida || t >= T(2, "sem")}`;
    if (chaveB !== texB.chave) { texB.redesenhar(cartazB(cartas, dividida || t >= T(2, "sem"))); texB.chave = chaveB; }
    // forno
    chamas.forEach((m, n) => { m.scale.y = 0.75 + 0.35 * Math.abs(Math.sin(t * 9 + n * 1.7)); });
    // calendário
    calendario.visible = emPote && !cena7;
    const mes = Math.max(1, meses(tau));
    if (mes !== texMes.mes) { texMes.redesenhar(folha(mes)); texMes.mes = mes; }
    const kv = lim((tau - tMes(Math.max(1, meses(tau)))) / 0.2); virando.visible = meses(tau) >= 2 && meses(tau) <= 5 && kv < 0.8; virando.rotation.x = -rad(150) * kv;
    // pote: notas saem a cada mês, moedas do rendimento brotam no fundo
    pote.visible = emPote;
    notas.forEach((m, i) => {
      m.visible = pote.visible; if (!m.visible) return;
      const [x, y, z] = lugarNota(i); m.position.set(x, y, z); m.rotation.set(0, (hash(i + 3) - 0.5) * 0.7, 0); m.scale.setScalar(1);
      if (cena7) {
        if (i >= 6) { m.visible = false; return; }
        const k = lim((t - tGasta - (5 - i) * 0.07) / 0.42);
        if (k > 0) m.position.set(lerp(x, -1.6, suave(k)), lerp(y, 2.0, k) + 1.5 * Math.sin(Math.PI * k), lerp(z, 1.3, k));
        m.rotation.z = k * 3; m.visible = k < 1;
        return;
      }
      const ordem = 12 - i, k = lim((tau - tMes(ordem) + 0.1) / 0.4); // a de cima sai primeiro
      if (k > 0) { m.position.set(lerp(x, 3.4, k * k), y + 2.2 * Math.sin(Math.PI * k * 0.75), lerp(z, 0.7, k)); m.rotation.set(k * 1.2, k * 4, -k * 2); m.visible = k < 1; }
    });
    sobra.forEach((m, j) => {
      const nasce = cena7 ? 1 : lim((tau - tMes(1 + Math.floor((j * 11) / 7)) - 0.05) / 0.25);
      m.visible = pote.visible && nasce > 0 && !(cena7 && t >= tFumaca + 0.2);
      const [x, y, z] = LUGAR_SOBRA[j]; m.position.set(x, TOPO + y, 0.1 + z * 0.9); m.rotation.set(0, j, 0);
      const brilho = !cena7 && t >= tSessenta && t < tRebo ? pulso(t, tSessenta + j * 0.05, 0.5) : 0;
      m.scale.setScalar(Math.max(0.001, voltar(nasce)) * (1 + 0.35 * brilho));
    });
    matOuro.emissive.set("#5a3a00").multiplyScalar(t >= tSessenta && t < tRebo ? 2.0 : 1);
    // pilhas 120 × 66
    const nasPilhas = t >= tVolta && t < tLinha;
    const sobe = lim((t - tEco) / (tCento + 0.5 - tEco));
    alta.forEach((m, i) => { m.visible = nasPilhas && sobe * 12 > i; m.material.emissive.set("#ffae00").multiplyScalar(0.42 * lim((t - tGanha) / 0.25)); });
    baixa.forEach((m, i) => {
      const k = lim((t - tVolta - 0.1 - i * 0.05) / 0.22); m.visible = nasPilhas && k > 0; m.scale.set(1, i === 6 ? 0.6 : 1, 1); m.scale.multiplyScalar(Math.max(0.001, voltar(k)));
      m.material.color.set(i % 2 ? "#ffcb30" : "#eba312").multiplyScalar(1 - 0.45 * sobe);
    });
    // linha do desconto
    linha.visible = t >= tLinha && t < IN(7);
    const risco = lim((t - tLinha - 0.05) / 0.95);
    tracos.forEach((m, i) => { m.visible = risco * 48 > i; });
    marcas.forEach((m, i) => { m.visible = risco * 10.5 > i; });
    const kb = lim((t - tEmpata + 0.05) / 0.18); bandeira.visible = t >= tEmpata - 0.05; bandeira.position.set(0, 3 * (1 - kb * kb), 5.4);
    zonaE.visible = t >= tAbaixo; zonaE.material.opacity = 0.55 * lim((t - tAbaixo) / 0.25);
    zonaD.visible = t >= tAbaixo + 0.35; zonaD.material.opacity = 0.5 * lim((t - tAbaixo - 0.35) / 0.25);
    // confete
    confete.forEach((m, i) => {
      const d = t - tFumaca - hash(i) * 0.1; m.visible = cena7 && d > 0 && t < tAtraso; if (!m.visible) return;
      const a = hash(i + 1) * Math.PI * 2, f = 1 - Math.exp(-d * 4);
      m.position.set(Math.cos(a) * (0.4 + hash(i + 2) * 1.8) * f, 2.2 + (hash(i + 3) * 2.2) * f - 1.5 * d * d, 0.9 + Math.sin(a) * 0.9 * f); m.rotation.set(d * 7 + i, d * 5, i);
    });
    // gente
    padeiro.animar(t, ATOS_P); vendedor.animar(t, ATOS_V, 0.4);
    const soForno = (t >= tForno && t < tRostoV) || (t >= tPago - 0.08 && t < tMergulho);
    const semGente = soForno || t < tRosto1 || (t >= tRebo && t < tLinha); // sem boneco cortado na borda
    padeiro.obj.visible = chapeuPao.visible = !semGente; vendedor.obj.visible = chapeuVende.visible = !semGente; balcao.visible = !(t >= tPago - 0.08 && t < tMergulho);
    for (const [quem, chapeu, alto] of [[padeiro, chapeuPao, 0.6], [vendedor, chapeuVende, 0.56]]) {
      const h = quem.ossos.head.getWorldPosition(new THREE.Vector3()); chapeu.position.set(h.x, h.y + alto, h.z); chapeu.rotation.set(0, quem.obj.rotation.y, 0);
    }
  };

  // câmera: cada plano começa num corte; dentro dele, [fração, azimute, elevação, distância, alvo]
  const P = (az, el, d, alvo, fov = 40) => ({ az, el, d, alvo, fov });
  const rosto = (quem, aproxima) => (k) => {
    const h = quem.ossos.head.getWorldPosition(new THREE.Vector3());
    return P((quem.obj.rotation.y * 180) / Math.PI * 0.75, 2, lerp(3.5, aproxima, k), [h.x, h.y + 0.36, h.z], 30);
  };
  const FIM_MERGULHO = P(0, 46, 4.6, [0, 1.5, 0.25]);
  const PLANOS = [
    [0, P(-10, 6, 7.4, [-0.9, 1.85, 0]), P(-5, 7, 6.5, [-0.9, 1.85, 0])],
    [tRosto1, rosto(padeiro, 3.0)],
    [tBrota, P(4, 11, 10.2, [-0.15, 2.15, -0.8]), P(0, 12, 9.3, [-0.3, 2.2, -0.8])],
    [tForno, P(16, 15, 11.0, [1.0, 1.9, -3.0]), P(8, 13, 9.2, [1.2, 1.8, -3.4])],
    [tRostoV, rosto(vendedor, 3.0)],
    [tCartazA, P(16, 8, 10.6, [-2.2, 2.25, -0.8]), P(10, 8, 9.9, [-2.2, 2.25, -0.8])],
    [tRostoP, rosto(padeiro, 2.8)],
    [tDuelo, P(0, 9, 18.2, [0, 2.0, -0.4]), P(0, 10, 16.6, [0, 2.05, -0.4])],
    [tPote, P(-6, 13, 8.4, [0, 2.15, 0.1]), P(4, 11, 7.6, [0, 2.1, 0.1])],
    [IN(4), P(18, 14, 10.0, [1.3, 1.9, -3.4]), P(10, 13, 8.8, [1.3, 1.85, -3.4])],
    [tMergulho, null],
    [tRebo, null],
    [tVolta, P(-9, 15, 10.8, [0, 2.75, 0]), P(-3, 13, 9.8, [0, 2.72, 0])],
    [tLinha, P(-8, 38, 20.5, [0, 0.4, 4.6]), P(0, 33, 18.0, [0, 0.8, 4.8])],
    [IN(7), P(-10, 14, 11.0, [-0.75, 2.15, 0.2]), P(-5, 13, 10.0, [-0.55, 2.15, 0.2])],
    [tFumaca, P(0, 14, 10.0, [-0.4, 2.15, 0.2]), P(-3, 16, 9.4, [-0.45, 2.05, 0.3])],
  ];
  const entre = (a, b, k) => P(lerp(a.az, b.az, k), lerp(a.el, b.el, k), lerp(a.d, b.d, k), a.alvo.map((v, n) => lerp(v, b.alvo[n], k)), lerp(a.fov, b.fov, k));
  const pose = (t) => {
    if (t >= tMergulho && t < tRebo) { // desce para dentro do pote
      const ini = P(0, 15, 8.0, [0, 2.1, 0.1]);
      if (t < tSobram) return entre(ini, P(0, 18, 7.2, [0, 2.0, 0.1]), lim((t - tMergulho) / (tSobram - tMergulho)));
      return entre(P(0, 18, 7.2, [0, 2.0, 0.1]), FIM_MERGULHO, suave(lim((t - tSobram) / 1.5)));
    }
    if (t >= tRebo && t < tVolta) return entre(FIM_MERGULHO, P(-9, 15, 10.8, [0, 2.75, 0]), suave(lim((t - tRebo) / (tVolta - tRebo))));
    let i = 0; while (i + 1 < PLANOS.length && t >= PLANOS[i + 1][0]) i++;
    const [de, a, b] = PLANOS[i], ate = PLANOS[i + 1] ? PLANOS[i + 1][0] : tFim, k = suave(lim((t - de) / (ate - de)));
    return typeof a === "function" ? a(k) : entre(a, b, k);
  };
  const enquadrar = (p, tremor = 0, lado = 1) => {
    const az = rad(p.az), el = rad(p.el), alvo = new THREE.Vector3(...p.alvo);
    camera.fov = p.fov; camera.updateProjectionMatrix();
    camera.position.set(alvo.x + p.d * Math.cos(el) * Math.sin(az), alvo.y + p.d * Math.sin(el) + tremor, alvo.z + p.d * Math.cos(el) * Math.cos(az));
    camera.lookAt(alvo.x, alvo.y + tremor, alvo.z); camera.updateMatrixWorld();
    scene.fog.near = Math.max(30, p.d + 16); scene.fog.far = scene.fog.near + 90;
    const meia = Math.min(18, Math.max(7, p.d * 0.85));
    sol.target.position.set(alvo.x, 0, alvo.z); sol.position.set(alvo.x + 10 * lado, lado < 0 ? 9 : 13, alvo.z + 8);
    Object.assign(sol.shadow.camera, { left: -meia, right: meia, top: meia, bottom: -meia, near: 1, far: 70 }); sol.shadow.camera.updateProjectionMatrix();
  };

  // HUD
  const retangulo = (x, y, w, h, r, cor, borda, lw = 8) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, r); c.fillStyle = cor; c.fill(); if (lw > 0) { c.lineWidth = lw; c.strokeStyle = borda; c.stroke(); } };
  const escrever = (txt, x, y, px, cor, contorno = "#2a1404", grossura = 12) => {
    c.font = `900 ${px}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = grossura; c.strokeStyle = contorno; if (grossura > 0) c.strokeText(txt, x, y); c.fillStyle = cor; c.fillText(txt, x, y);
  };
  const em = (x, y, k, giro, desenhar) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(Math.max(0.001, k), Math.max(0.001, k)); desenhar(); c.restore(); };
  const surge = (t, t0, d = 0.26) => voltar(lim((t - t0) / d));
  const bate = (t, t0) => (t < t0 ? 0.001 : 1 + 1.6 * Math.pow(1 - lim((t - t0) / 0.14), 2));
  const projetar = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x * 0.5 + 0.5) * L, (-p.y * 0.5 + 0.5) * A]; };
  const selo = (x, y, txt, px, cor, corTexto, k, giro = 0) => em(x, y, k, giro, () => {
    c.font = `900 ${px}px Cena`; const w = c.measureText(txt).width + px * 1.0;
    retangulo(0, 0, w, px * 1.55, px * 0.4, cor, "#2a1404", Math.max(6, px * 0.1)); escrever(txt, 0, px * 0.05, px, corTexto, "#000", 0);
  });
  const palavras = tempos.cenas.flatMap((s) => s.palavras.map((p) => ({ ...p, fimCena: s.fim })));
  const legenda = (t, y) => {
    let atual = null; for (const p of palavras) if (t * 1000 >= p.start_ms) atual = p;
    if (atual && t * 1000 < atual.fimCena + 120) em(L / 2, y, 0.86 + 0.14 * surge(t, atual.start_ms / 1000, 0.14), 0, () => escrever(atual.text.replace(/[.,:?]+$/g, (f) => (f === "?" ? "?" : "")), 0, 0, 108, "#ffffff", "#2a1404", 22));
  };
  const poeira = (t, t0, x, y, raio) => {
    const k = (t - t0) / 0.7; if (k < 0 || k >= 1) return;
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2 + hash(i), d = raio * (0.35 + 0.65 * (1 - Math.pow(1 - k, 3))) * (0.6 + hash(i + 3) * 0.6);
      c.beginPath(); c.arc(x + Math.cos(a) * d, y + Math.sin(a) * d * 0.32 - 40 * k * hash(i + 5), (26 + 44 * hash(i + 9)) * (0.5 + k), 0, Math.PI * 2);
      c.fillStyle = `rgba(238,203,150,${0.55 * (1 - k)})`; c.fill();
    }
  };
  const brilho = (x, y, r, a) => { c.save(); c.translate(x, y); c.fillStyle = `rgba(255,248,200,${a})`; c.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.18 : r, g = (i / 8) * Math.PI * 2; c.lineTo(Math.cos(g) * q, Math.sin(g) * q); } c.closePath(); c.fill(); c.restore(); };
  const fita = (t, forca) => { // linhas de fita cassete
    const q = Math.floor(t * FPS);
    for (let i = 0; i < 18; i++) {
      const y = hash(q + i * 13) * A, h = 6 + hash(q + i * 7) * 46, dx = (hash(q + i * 3) - 0.5) * 150 * forca;
      c.drawImage(tela, 0, y, L, h, dx, y, L, h); c.fillStyle = `rgba(255,255,255,${0.22 * forca * hash(q + i)})`; c.fillRect(0, y, L, 4);
    }
    c.fillStyle = `rgba(0,0,0,${0.16 * forca})`; for (let y = 0; y < A; y += 8) c.fillRect(0, y, L, 3);
  };
  const setas = (y, alfa) => { c.globalAlpha = alfa; for (const dx of [-90, 70]) { c.beginPath(); c.moveTo(L / 2 + dx - 80, y); c.lineTo(L / 2 + dx + 70, y - 90); c.lineTo(L / 2 + dx + 70, y + 90); c.closePath(); c.fillStyle = "#ffffff"; c.fill(); c.lineWidth = 10; c.strokeStyle = "#2a1404"; c.stroke(); } c.globalAlpha = 1; };

  const contas = (t, tau) => {
    if (t >= IN(7)) return { pote: t >= tFumaca + 0.2 ? "R$ 0" : reais(600), parc: t >= tAtraso ? "✕" : "6/12", desc: "5%" };
    if (t >= tVolta) return { pote: reais(1200), parc: "0/12", desc: t >= tCinco && t >= tLinha ? "5%" : (t >= tDez && t < tLinha ? "10%" : "?") };
    if (t >= tPago && t < tRebo) return { pote: t >= tSessenta ? "R$ 66" : "?", parc: "12/12", desc: "?" };
    const k = t < tPote ? 0 : meses(tau);
    return { pote: reais(SALDOS[k]), parc: `${k}/12`, desc: "?" };
  };
  const contador = (t, tau) => {
    const v = contas(t, tau);
    const saltos = [pulso(t, tPago, 0.4), pulso(t, tSessenta, 0.5), pulso(t, tDez, 0.45), pulso(t, tCinco, 0.45), pulso(t, tFumaca + 0.2, 0.4), pulso(t, tAtraso, 0.45)];
    em(L / 2, 245, 1 + 0.09 * Math.max(...saltos), 0, () => {
      retangulo(0, 0, 990, 200, 30, "#7a4318", "#2a1404", 12); retangulo(0, 0, 950, 164, 18, "#8f5322", "#f3cf92", 5);
      for (const dy of [-26, 34]) retangulo(0, dy, 940, 3, 1, "#6b3a15", "#000", 0);
      const destaque = [t >= tSessenta && t < tRebo ? "#2f9e44" : (t >= tFumaca + 0.2 && t >= IN(7) ? "#d6352c" : null), t >= tAtraso && t < tFim ? "#d6352c" : null, v.desc !== "?" ? "#c98a08" : null];
      [["POTE", v.pote, -318, 400], ["PARCELAS", v.parc, 22, 270], ["DESCONTO", v.desc, 322, 280]].forEach(([nome, valor, x], i) => {
        if (destaque[i]) retangulo(x, 0, i === 0 ? 300 : 272, 150, 22, destaque[i], "#2a1404", 0);
        escrever(nome, x, -46, 36, "#ffe4a8", "#2a1404", 7); escrever(String(valor), x, 30, i === 0 ? 78 : 86, "#ffffff", "#2a1404", 11);
      });
      for (const x of [-148, 176]) retangulo(x, 0, 5, 130, 2, "#f3cf9266", "#fff", 0);
    });
    if (t >= tPote + 0.3 && t < IN(7)) em(L / 2, 392, surge(t, tPote + 0.3), 0, () => {
      retangulo(0, 0, 960, 58, 29, "rgba(42,20,4,0.78)", "#000", 0); escrever("EXEMPLO: 0,8% AO MÊS, LÍQUIDO · 1ª PARCELA EM 30 DIAS", 0, 2, 30, "#ffeccb", "#000", 0);
    });
  };

  const hud = (t, tau) => {
    { const [x, y] = projetar(-0.9, TOPO, 0.5); if (t < tRosto1) poeira(t, tBate, x, y, 420); }
    if (t >= tBrota && t < tForno) { const [x, y] = projetar(FORNO[0], 3.2, FORNO[1] + 0.8); brilho(x - 90, y + 30, 60, 0.9 * Math.abs(Math.sin(t * 6))); brilho(x + 110, y + 150, 42, 0.8 * Math.abs(Math.cos(t * 7))); }
    if (t >= tForno && t < tRostoV) {
      const [x, y] = projetar(FORNO[0], 3.9, FORNO[1]); brilho(x - 230, y + 260, 70, 0.85 * Math.abs(Math.sin(t * 5))); brilho(x + 240, y + 90, 48, 0.8 * Math.abs(Math.cos(t * 6.5)));
      const tp = T(2, "mil"); if (t >= tp) selo(x, Math.max(560, y - 40), "R$ 1.200", 96, "#ffd60a", "#2a1404", surge(t, tp), -5);
    }
    for (const [x3, de] of [[-1.75, tCartazA], [1.75, tCartazB]]) if (t < tPote) { const [x, y] = projetar(x3, 1.5, -1.4); poeira(t, de + 0.03, x, y, 300); }
    // pote: cada mês sai uma parcela
    if (t >= tPote && t < tPago) for (let k = Math.max(1, meses(t)); k <= meses(t); k++) { const d = t - tMes(k); if (d >= 0 && d < 0.55) { const [x, y] = projetar(0.95, 3.35, 0.5); c.globalAlpha = 1 - d / 0.55; escrever("−R$ 100", Math.min(880, x), y - 150 * d, 70, "#ff6a55", "#ffffff", 14); c.globalAlpha = 1; brilho(...projetar(...[LUGAR_SOBRA[k % 7][0], TOPO + 0.2, 0.1 + LUGAR_SOBRA[k % 7][2]]), 46, 0.9 * (1 - d / 0.55)); } }
    if (t >= tPago && t < tMergulho) {
      const [x, y] = projetar(FORNO[0], 1.8, FORNO[1] + 1.2);
      em(x, Math.max(700, y), bate(t, tPago), -13, () => { retangulo(0, 0, 640, 260, 34, "rgba(255,246,225,0.9)", "#c1281d", 22); retangulo(0, 0, 570, 196, 20, "rgba(0,0,0,0)", "#c1281d", 8); escrever("PAGO", 0, 10, 190, "#c1281d", "#fff", 0); });
      poeira(t, tPago + 0.1, x, y + 190, 360);
    }
    if (t >= tMergulho + 0.15 && t < tSessenta) { const [, y] = projetar(0, TOPO + 2.2, 0.1); selo(L / 2, Math.max(520, y - 60), "RENDENDO 0,8% AO MÊS", 56, "#bff0a8", "#14380a", surge(t, tMergulho + 0.15), -3); }
    if (t >= tSessenta && t < tRebo) {
      const [x, y] = projetar(0, TOPO + 0.15, 0.4);
      em(x, y - 400, surge(t, tSessenta), -4, () => escrever("R$ 66", 0, 0, 230, "#ffd21f", "#3a1c00", 34));
      em(x, y - 255, surge(t, tSessenta + 0.25), -4, () => escrever("DE SOBRA", 0, 0, 84, "#ffffff", "#3a1c00", 18));
      for (let i = 0; i < 7; i++) brilho(x + (hash(i) - 0.5) * 560, y + (hash(i + 4) - 0.6) * 330, 22 + 36 * hash(i + 8), pulso(t, tSessenta + hash(i + 2) * 0.9, 0.5));
    }
    if (t >= tDez && t < tGanha) em(L / 2, 545, bate(t, tDez), 4, () => { retangulo(0, 0, 620, 230, 16, "#ecd6a4", "#6a3d17", 14); escrever("10% À VISTA", 0, -28, 84, "#b3261c", "#000", 0); escrever("DE DESCONTO", 0, 58, 50, "#4a2408", "#000", 0); });
    if (t >= tVolta + 0.3 && t < tLinha) {
      const [xb, yb] = projetar(0.72, TOPO + 7 * 0.162 + 0.25, 0.1); selo(xb, yb - 55, "R$ 66", 64, t >= tEco ? "#b79a66" : "#ffd60a", "#2a1404", surge(t, tVolta + 0.35));
      if (t >= tEco) { const k = lim((t - tEco) / (tCento + 0.5 - tEco)); const [xa, ya] = projetar(-0.72, TOPO + Math.max(1, 12 * k) * 0.162 + 0.25, 0.1); selo(xa, ya - 55, reais(120 * k), 76, "#ffd60a", "#2a1404", surge(t, tEco) * (1 + 0.3 * pulso(t, tGanha, 0.45))); }
      if (t >= tGanha) selo(L / 2, 545, "À VISTA GANHA", 96, "#2f9e44", "#ffffff", bate(t, tGanha), -4);
    }
    if (t >= tLinha && t < IN(7)) {
      for (const [nome, x3, k] of [["0%", -3, 0], ["5%", 0, 5], ["10%", 3, 10]]) {
        const ap = tLinha + 0.1 + k * 0.085; if (t < ap) continue;
        const [px, y] = projetar(x3, 0.05, 6.35), x = Math.min(975, Math.max(105, px)); selo(x, y + 45, nome, k === 5 && t >= tCinco ? 96 : 62, k === 5 && t >= tCinco ? "#e5382f" : "#fff6dd", k === 5 && t >= tCinco ? "#ffffff" : "#2a1404", surge(t, ap) * (k === 5 ? 1 + 0.3 * pulso(t, tCinco, 0.4) : 1));
      }
      { const [x, y] = projetar(0, 0.05, 5.4); poeira(t, tEmpata + 0.1, x, y, 300); }
      for (const [x3, de, a, b, cor, corT] of [[-2.0, tAbaixo, "PARCELAR", "GANHA", "#2f7fe0", "#ffffff"], [2.0, tAbaixo + 0.45, "À VISTA", "GANHA", "#ffcf1a", "#2a1404"]]) {
        if (t < de) continue; const [x] = projetar(x3, 0, 5.4);
        em(x, 640, surge(t, de), x3 < 0 ? -4 : 4, () => { retangulo(0, 0, 430, 230, 30, cor, "#2a1404", 11); escrever(a, 0, -42, 70, corT, "#000", 0); escrever(b, 0, 50, 70, corT, "#000", 0); });
      }
    }
    if (t >= IN(7) && t < tFim) {
      const [fx, fy] = projetar(0, 2.1, 0.7);
      for (let i = 0; i < 70; i++) { // fumaça colorida: manchas macias que abrem e somem
        const k = (t - tFumaca - hash(i) * 0.14) / 0.95; if (k <= 0 || k >= 1) continue;
        const abre = 1 - Math.pow(1 - k, 3), x = fx + (hash(i + 1) - 0.5) * 1150 * abre, y = fy + (hash(i + 2) - 0.5) * 1150 * abre - 120 * k, r = 90 + abre * (130 + 150 * hash(i + 4));
        const cor = new THREE.Color(CORES[i % CORES.length]).lerp(new THREE.Color("#ffffff"), 0.3).convertLinearToSRGB(), rgb = [cor.r, cor.g, cor.b].map((v) => Math.round(v * 255)).join(",");
        const g = c.createRadialGradient(x, y, r * 0.15, x, y, r), a = 0.8 * (1 - lim((k - 0.4) / 0.6));
        g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(0.6, `rgba(${rgb},${a * 0.55})`); g.addColorStop(1, `rgba(${rgb},0)`);
        c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill();
      }
      if (t >= tAtraso) {
        const [, y] = projetar(0, 2.0, 0.5);
        em(L / 2, Math.min(1050, y - 80), bate(t, tAtraso), -9, () => { retangulo(0, 0, 900, 270, 34, "rgba(255,240,225,0.93)", "#d11f14", 24); escrever("ATRASOU", 0, 12, 182, "#d11f14", "#fff", 0); });
        poeira(t, tAtraso + 0.1, L / 2, Math.min(1050, y - 80) + 190, 480);
      }
      if (t >= T(7, "vantagem")) {
        const k = lim((t - tSumir) / 0.55);
        c.globalAlpha = 1 - k; selo(L / 2, 590 - 90 * k, "VANTAGEM: R$ 66", 70, "#ffd60a", "#2a1404", surge(t, T(7, "vantagem"))); c.globalAlpha = 1;
        if (k > 0) for (let i = 0; i < 40; i++) { c.fillStyle = `rgba(255,214,10,${(1 - k) * 0.9})`; c.fillRect(L / 2 + (hash(i) - 0.5) * (640 + 300 * k), 590 + (hash(i + 2) - 0.5) * 100 - 260 * k * hash(i + 4), 14, 14); }
      }
    }
    contador(t, tau);
    legenda(t, 1450);
  };

  const vinheta = (forca) => {
    const v = c.createRadialGradient(L / 2, A / 2, 520, L / 2, A / 2, 1250);
    v.addColorStop(0, "rgba(60,20,0,0)"); v.addColorStop(1, `rgba(50,16,0,${forca})`); c.fillStyle = v; c.fillRect(0, 0, L, A);
  };

  window.renderFrame = (f) => {
    const t = f / FPS;
    if (t >= tFim) { // duelo em tela dividida: à vista em cima, parcelado embaixo
      mundo(t, t); renderer.setScissorTest(true); camera.aspect = L / (A / 2);
      const entra = 1 - Math.pow(1 - lim((t - tFim) / 0.5), 3), chega = lim((t - tFim) / (DUR - tFim));
      for (const [y, lado] of [[A / 2, -1], [0, 1]]) {
        posteA.visible = lado < 0; posteB.visible = lado > 0;
        enquadrar(P(-lado * lerp(14, 6, chega), 7, lerp(8.4, 7.6, chega) * (1.15 - 0.15 * entra), [lado * 2.3, 2.15, -0.4]));
        renderer.setViewport(0, y, L, A / 2); renderer.setScissor(0, y, L, A / 2); renderer.render(scene, camera);
      }
      renderer.setScissorTest(false); renderer.setViewport(0, 0, L, A); camera.aspect = L / A;
      c.drawImage(renderer.domElement, 0, 0); vinheta(0.35);
      retangulo(L / 2, A / 2, L + 40, 160, 0, "#3a1c08", "#f3cf92", 8);
      if (t * 1000 < tempos.cenas[7].fim + 120) legenda(t, A / 2 + 4);
      else em(L / 2, A / 2 + 4, surge(t, FIM(8) + 0.12), 0, () => escrever("QUANTO SAI À VISTA?", 0, 0, 82, "#ffd60a", "#000", 14));
      return tela.toDataURL("image/jpeg", 0.92);
    }
    const tau = tempoPote(t);
    mundo(t, tau);
    const tremor = [[tBate, 0.1], [tCartazA + 0.03, 0.08], [tCartazB + 0.03, 0.08], [tPago + 0.1, 0.07], [tEmpata + 0.1, 0.14], [tAtraso + 0.1, 0.16]].reduce((s, [q, a]) => s + (t >= q && t < q + 0.3 ? a * (1 - (t - q) / 0.3) : 0), 0) * Math.sin(t * 95);
    enquadrar(pose(t), tremor, t >= tVolta && t < tLinha ? -1 : 1);
    const cinza = t >= tAtraso - 0.55 && t < tFim ? lim((t - tAtraso + 0.55) / 0.35) : 0;
    const emPote = (t >= tPote && t < IN(4)) || (t >= tMergulho && t < tVolta);
    const desfoque = emPote ? 9 * lim((t - tPote) / 0.7) * (1 - lim((t - tRebo - 0.5) / 0.5)) : 0;
    const filtro = cinza > 0 ? `grayscale(${0.92 * cinza}) brightness(${1 - 0.18 * cinza})` : "";
    if (desfoque > 0.4) { // rack focus: fundo borrado e frente nítida, em duas camadas
      frente.visible = false; renderer.render(scene, camera); frente.visible = true;
      c.filter = `blur(${desfoque.toFixed(1)}px)`; c.drawImage(renderer.domElement, -22, -39, L + 44, A + 78); c.filter = "none";
      const ceu = scene.background; scene.background = null; fundo.visible = false; renderer.setClearColor(0x000000, 0);
      renderer.render(scene, camera); fundo.visible = true; scene.background = ceu; c.drawImage(renderer.domElement, 0, 0);
    } else {
      renderer.render(scene, camera); c.filter = filtro || "none"; c.drawImage(renderer.domElement, 0, 0); c.filter = "none";
    }
    vinheta(0.34 + 0.3 * cinza);
    if (t >= tRebo && t < tVolta) { const k = Math.min(1, Math.sin(Math.PI * lim((t - tRebo) / (tVolta - tRebo))) * 1.6); fita(t, k); setas(760, k); }
    if (t >= tRebo && t < tRebo + 0.14) { c.strokeStyle = `rgba(255,255,255,${1 - (t - tRebo) / 0.14})`; c.lineWidth = 26; c.lineCap = "round"; c.beginPath(); c.moveTo(-40, 1250); c.quadraticCurveTo(560, 520, 1120, 760); c.stroke(); }
    hud(t, tau);
    return tela.toDataURL("image/jpeg", 0.92);
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB, corte opcional]
  const ev = []; const som = (t, nome, db = -12, fim = null) => ev.push([+t.toFixed(3), nome, db, fim === null ? null : +fim.toFixed(3)]);
  som(tBate - 0.04, "cinematic-hits/cinematic-slam-big", -9, 1.3); som(tBate, "foley/foley-wood-touch", -7); som(tBate + 0.04, "money/money-coins-pour", -15);
  som(tRosto1 - 0.05, "swishes-and-zips/swish-soft", -13); som(tBrota, "pops/pop-small-bubble", -14);
  som(tPerde + 0.05, "shape-changes/transform-deflate", -13);
  som(tForno - 0.05, "whooshes/whoosh-fast-soft", -14); som(tForno + 0.3, "shimmers/shimmer-short-soft", -17); som(T(2, "mil"), "pops/pop-medium-in", -12);
  som(tRostoV - 0.05, "swishes-and-zips/swish-soft", -12); som(tRostoP - 0.05, "swishes-and-zips/swish-soft", -12);
  for (const q of [tCartazA, tCartazB]) { som(q - 0.03, "cinematic-hits/cinematic-metal-big", -13, q + 1.1); som(q + 0.02, "impacts/impact-heavy-firm", -11); }
  for (let i = 0; i < 6; i++) som(tDoze + i * 0.13, "data/data-tick", -15);
  som(tPote - 0.05, "whooshes/whoosh-medium-soft", -15); som(tPote + 0.15, "time/time-clock", -17, tMes(5)); som(tMes(5), "time/time-clock-fast", -15, tPago - 0.1);
  for (let k = 1; k <= 11; k++) { som(tMes(k), "data/data-tick", -13); if (k % 3 === 1) som(tMes(k) + 0.08, "money/money-coin-drop", -17); }
  som(tPago, "money/money-register", -9); som(tPago + 0.05, "impacts/impact-heavy-hard", -12);
  som(tMergulho, "whooshes/whoosh-slow-medium", -16); som(tSobram + 0.2, "risers-and-fallers/riser-1s-soft", -16, tSessenta);
  som(tSessenta, "shimmers/shimmer-medium-sparkle", -11); som(tSessenta + 0.05, "notifications/notification-success-warm", -15);
  som(tRebo - 0.02, "swishes-and-zips/swish-hard", -4); som(tRebo + 0.2, "@rebobinar", -9, tVolta); som(tRebo + 0.15, "reverse-whooshes/reverse-whoosh-long-strong", -14, tVolta + 0.2);
  som(tVolta + 0.1, "money/money-coin-stack", -14); som(tDez - 0.02, "cinematic-hits/cinematic-metal-big", -15, tDez + 0.9);
  for (let i = 0; i < 6; i++) som(tEco + i * (tCento + 0.4 - tEco) / 6, "money/money-coin-stack", -15);
  som(tCento + 0.5, "cinematic-hits/cinematic-drum-big", -13, tCento + 1.6); som(tGanha, "notifications/notification-success-pluck", -13);
  som(tLinha - 0.04, "swipes/swipe-fast-firm", -13); som(tLinha + 0.08, "writing-and-drawing/writing-chalk-draw", -9, tLinha + 1.05);
  for (let q = tLinha + 0.35; q < tEmpata - 0.1; q += 0.3) som(q, "foley/foley-wood-touch", -16);
  som(tEmpata + 0.06, "booms-and-bass/boom-hit-soft", -9); som(tCinco, "tones/tone-ding-mid", -15);
  som(tAbaixo, "pops/pop-medium-in", -12); som(tAbaixo + 0.45, "pops/pop-medium-in", -14);
  som(IN(7) - 0.04, "swipes/swipe-fast-firm", -13); som(tGasta, "money/money-notes", -9);
  som(tFumaca, "celebration/celebration-popper", -10, tAtraso - 0.4); som(tFumaca + 0.05, "celebration/celebration-confetti", -13, tAtraso - 0.4);
  som(tAtraso + 0.06, "cinematic-hits/cinematic-slam-big", -6, tAtraso + 1.5); som(tSumir, "shape-changes/transform-deflate", -14);
  som(tFim - 0.05, "swipes/swipe-fast-firm", -12); som(tFim + 0.1, "time/time-clock", -18, FIM(8));
  som(FIM(8) + 0.12, "everyday-props/props-shop-bell", -9); som(FIM(8) + 0.45, "shimmers/shimmer-medium-soft", -15);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.marcos = { festa: [tPote, tPago], rebobinar: tVolta - tRebo - 0.2 };
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
