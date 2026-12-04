// "A onça enxerga no escuro" (storyboard.md). Short 3D de suspense, three.js em CPU (render.py).
// Toda ação fica presa a uma palavra de tempos-final.json. window.renderFrame(f) não usa relógio.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const L = 1080, A = 1920, FPS = 30;
const rad = (g) => (g * Math.PI) / 180;
const lim = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, k) => a + (b - a) * k;
const suave = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const degrau = (a, b, x) => suave(lim((x - a) / (b - a)));
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g, "");
const resto = (v, m) => ((v % m) + m) % m;

const R = 2.3, ALTO = 2.6; // choça: raio e altura da parede
const LUA = new THREE.Vector3(-0.42, 0.2, -0.9).normalize(); // direção da Lua (atrás da parede de trás, -Z)
const YAW_LUA = Math.atan2(LUA.x, LUA.z);
const RC = 3.9; // raio do passeio da onça ao redor da choça (cena 4)
const PASSEIO = [60, 300]; // ângulo (graus, 0 = +Z) no começo e no fim do passeio; o mesmo em sons.py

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

  // marcos do roteiro (o corte para cada cena chega 0,3 s antes da voz)
  const CORTE = [0, IN(2) - 0.3, IN(3) - 0.3, IN(4) - 0.3, IN(5) - 0.3];
  const tSombra = T(1, "Só"), DUR_SOMBRA = 2.6, tEnxerga = T(1, "enxerga");
  const tPisada = T(2, "pisada"), tMudo = T(2, "mudo"), tRabo = T(2, "batendo"), tSeco = T(2, "seco"), tEstalo = T(2, "estalo");
  const tLig3 = T(3, "acendi") - 0.02, tOlhos3 = T(3, "olhando"), tApaga = T(3, "luz"), tParou = T(3, "parou");
  const tSaiu = T(4, "saiu"), tCede = T(4, "rodear"), tFareja = T(4, "farejando");
  const tLig5 = T(5, "acender") + 0.15, tAdulta = T(5, "vi") - 0.15, tFilhote = tAdulta + 0.7, tPreto = T(5, "sozinha") + 1.5;

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  const ESC = 0.75; // a cena é desenhada em 810x1440 e ampliada; legenda e vinheta saem em 1080x1920
  renderer.setPixelRatio(1); renderer.setSize(L * ESC, A * ESC);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.35;
  renderer.shadowMap.enabled = true; renderer.shadowMap.autoUpdate = false; renderer.shadowMap.type = THREE.PCFShadowMap;

  const textura = (w, h, desenhar) => {
    const t = document.createElement("canvas"); t.width = w; t.height = h; const p = t.getContext("2d"); desenhar(p, w, h);
    const tex = new THREE.CanvasTexture(t); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; return tex;
  };

  const scene = new THREE.Scene();
  scene.background = textura(4, 512, (p) => {
    const g = p.createLinearGradient(0, 0, 0, 512);
    g.addColorStop(0, "#04060d"); g.addColorStop(0.55, "#0b1528"); g.addColorStop(0.8, "#142443"); g.addColorStop(1, "#18294a"); p.fillStyle = g; p.fillRect(0, 0, 4, 512);
  });
  scene.fog = new THREE.FogExp2("#101d38", 0.03);
  const camera = new THREE.PerspectiveCamera(40, L / A, 0.05, 300);

  // luzes: Lua com sombra (as frestas), céu azul, enchimento do rosto e a lanterna
  const lua = new THREE.DirectionalLight("#86a8f7", 3.4);
  lua.castShadow = true; lua.shadow.mapSize.set(2048, 2048); lua.shadow.bias = -0.0004; lua.shadow.normalBias = 0.03;
  Object.assign(lua.shadow.camera, { left: -7.5, right: 7.5, top: 7.5, bottom: -7.5, near: 5, far: 90 }); lua.shadow.camera.updateProjectionMatrix();
  lua.position.copy(LUA).multiplyScalar(40);
  const ceu = new THREE.HemisphereLight("#4a66a8", "#161d33", 1.6);
  const enche = new THREE.DirectionalLight("#9db2e0", 0.0);
  const lanterna = new THREE.SpotLight("#ffd580", 0, 70, 0.14, 0.8, 0);
  scene.add(lua, lua.target, ceu, enche, enche.target, lanterna, lanterna.target);

  const mundo = new THREE.Group(), perto = new THREE.Group(); scene.add(mundo, perto);

  // peão: o mesmo modelo CC0 com outras cores
  const loader = new GLTFLoader();
  const personagem = async (nome, roupa) => {
    const gltf = await loader.loadAsync("./chars/character-male-d.glb");
    const obj = gltf.scene;
    obj.traverse((n) => {
      if (!n.isMesh) return;
      n.castShadow = true; n.receiveShadow = false; n.frustumCulled = false;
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
    perto.add(obj);
    const mixer = new THREE.AnimationMixer(obj);
    const clipes = Object.fromEntries(gltf.animations.map((c) => [c.name, c]));
    const ossos = Object.fromEntries(["leg-left", "leg-right", "torso", "arm-left", "arm-right", "head"].map((n) => [n, obj.getObjectByName(n)]));
    const escalas = Object.fromEntries(Object.entries(ossos).map(([n, o]) => [n, o.scale.clone()]));
    const ESCALA = 1.75;
    const animar = (t, atos, extra = {}) => {
      let a = atos[0]; for (const x of atos) if (t >= x.de) a = x;
      obj.position.set(a.pos[0], 0, a.pos[1]); obj.rotation.y = rad(a.olhar);
      mixer.stopAllAction();
      for (const [n, o] of Object.entries(ossos)) o.scale.copy(escalas[n]);
      const clipe = clipes[a.anim]; const acao = mixer.clipAction(clipe); acao.play();
      acao.time = Math.max(0, t - a.de) % clipe.duration; mixer.update(0);
      for (const n of ["leg-left", "leg-right"]) ossos[n].scale.y *= 1.7;
      ossos.torso.scale.y *= 1.3 * (1 + (extra.respira || 0));
      for (const n of ["arm-left", "arm-right"]) ossos[n].scale.y /= 1.3;
      ossos.head.scale.y /= 1.3; ossos.head.scale.multiplyScalar(0.85);
      ossos.head.rotation.y += extra.cabeca || 0;
      obj.scale.setScalar(ESCALA); obj.position.y = 0.176 * 0.7 * ESCALA;
      obj.updateMatrixWorld(true);
    };
    return { obj, ossos, animar };
  };
  const peao = await personagem("peao", { tunica: "#8f8268", calca: "#4a3b2c", sapato: "#2a1d12", gola: "#8a7a5e", cabelo: "#241509", cinto: "#5e4326" });
  const chapeu = new THREE.Group();
  cil(0.66, 0.66, 0.06, "#b99a52", 0, 0, 0, chapeu, 20); cil(0.27, 0.34, 0.4, "#b99a52", 0, 0.2, 0, chapeu, 16); cil(0.345, 0.355, 0.09, "#4a3520", 0, 0.08, 0, chapeu, 16);
  chapeu.traverse((n) => { if (n.isMesh) n.castShadow = true; });
  perto.add(chapeu);
  // a lanterna na mão (cena 2)
  const lampiao = new THREE.Group();
  cil(0.13, 0.15, 0.34, "#3a4a38", 0, 0, 0, lampiao, 10); cil(0.1, 0.1, 0.25, "#1d2326", 0, 0.01, 0, lampiao, 10); cil(0.06, 0.15, 0.1, "#3a4a38", 0, 0.22, 0, lampiao, 10);
  { const a = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.014, 6, 12, Math.PI), mat("#222a28")); a.position.y = 0.27; lampiao.add(a); }
  perto.add(lampiao);

  // medidas do peão em repouso: centro do rosto e largura da cabeça
  const ATOS = [
    { de: 0, anim: "idle", pos: [0, -0.9], olhar: 0 },
    { de: CORTE[1], anim: "holding-right", pos: [0, 0.2], olhar: 0 },
    { de: CORTE[2], anim: "idle", pos: [0, 0.2], olhar: 0 },
    { de: CORTE[3], anim: "idle", pos: [0, -0.9], olhar: 0 },
  ];
  peao.animar(0, ATOS);
  const cabecaMalha = peao.obj.getObjectByName("head-mesh");
  const caixaCab = new THREE.Box3().setFromObject(cabecaMalha);
  const CARA = caixaCab.getCenter(new THREE.Vector3()).sub(peao.obj.position), LARG = caixaCab.getSize(new THREE.Vector3()).x;
  const ESC_CHAP = LARG / 0.675;
  const OLHO = new THREE.Vector3(0, CARA.y, -0.1); // rosto do peão nos planos de buraco (cena 3 e 5)
  console.error("DEP " + JSON.stringify({ CARA, LARG, topo: caixaCab.max.y }));
  { // rosto de medo: placa na frente da cabeça, com olhos arregalados, sobrancelhas e suor
    cabecaMalha.geometry.computeBoundingBox(); const b = cabecaMalha.geometry.boundingBox;
    const cx = (b.min.x + b.max.x) / 2, w = (b.max.x - b.min.x) * 0.86, h = (b.max.y - b.min.y) * 0.80;
    const tex = textura(512, 410, (p, W, H) => {
      p.fillStyle = "#e0b088"; p.fillRect(0, 0, W, H);
      for (const lado of [-1, 1]) {
        const x = W / 2 + lado * 112, y = H * 0.46;
        p.fillStyle = "#f6f2ea"; p.beginPath(); p.ellipse(x, y, 58, 70, 0, 0, 7); p.fill();
        p.strokeStyle = "#2a1a10"; p.lineWidth = 6; p.stroke();
        p.fillStyle = "#1b110a"; p.beginPath(); p.arc(x - lado * 6, y + 4, 17, 0, 7); p.fill();
        p.strokeStyle = "#2a1a10"; p.lineWidth = 15; p.lineCap = "round"; p.beginPath(); p.moveTo(x - lado * 62, y - 112 + lado * 16); p.lineTo(x + lado * 58, y - 126 - lado * 4); p.stroke();
      }
      p.strokeStyle = "#5a2a1a"; p.lineWidth = 14; p.lineCap = "round"; p.beginPath(); p.moveTo(W / 2 - 58, H * 0.84); p.quadraticCurveTo(W / 2, H * 0.8, W / 2 + 58, H * 0.85); p.stroke();
      p.fillStyle = "rgba(190,225,255,0.85)";
      for (const [gx, gy, gr] of [[W * 0.2, H * 0.3, 14], [W * 0.79, H * 0.5, 11], [W * 0.5, H * 0.12, 10]]) { p.beginPath(); p.arc(gx, gy + gr * 0.4, gr, 0, 7); p.moveTo(gx, gy - gr * 1.6); p.lineTo(gx - gr * 0.9, gy + gr * 0.2); p.lineTo(gx + gr * 0.9, gy + gr * 0.2); p.fill(); }
    });
    const cara = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: tex, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    cara.position.set(cx, (b.min.y + b.max.y) / 2 - 0.015, b.max.z + 0.06); cabecaMalha.add(cara);
  }
  // chão e capim
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), mat("#26402c")); chao.rotation.x = -Math.PI / 2; mundo.add(chao);
  const livres = [[0.8, 12.8, 2.0], [-0.4, 14.5, 2.2], [-1.3, 14.2, 1.6]]; // onde a onça fica agachada (sem capim por cima)
  {
    const lamina = new THREE.ConeGeometry(0.032, 1, 3, 1, true); lamina.translate(0, 0.5, 0);
    const geos = [], tons = ["#20382c", "#27443a", "#1b3029", "#2f4d40"];
    let n = 0;
    for (let i = 0; i < 9000 && n < 2600; i++) {
      const z = 4.2 + Math.pow(hash(i * 3 + 1), 1.3) * 30, x = (hash(i * 3 + 2) - 0.5) * (6 + z * 1.1);
      if (x > -2.3 && x < 1.7 && z < 16) continue; // corredor limpo até a onça
      if (livres.some(([lx, lz, r]) => Math.hypot(x - lx, z - lz) < r)) continue;
      const h = 0.45 + hash(i * 3 + 3) * 0.4, g = lamina.clone(), m = new THREE.Matrix4();
      m.compose(new THREE.Vector3(x, 0, z), new THREE.Quaternion().setFromEuler(new THREE.Euler((hash(i) - 0.5) * 0.35, hash(i + 5) * 6.28, (hash(i + 9) - 0.5) * 0.35)), new THREE.Vector3(1 + hash(i + 2), h, 1 + hash(i + 4)));
      g.applyMatrix4(m);
      const cor = new THREE.Color(tons[n % 4]), cs = new Float32Array(g.attributes.position.count * 3);
      for (let k = 0; k < cs.length; k += 3) { cs[k] = cor.r; cs[k + 1] = cor.g; cs[k + 2] = cor.b; }
      g.setAttribute("color", new THREE.BufferAttribute(cs, 3)); geos.push(g.index ? g.toNonIndexed() : g); n++;
    }
    // capim ao redor da choça, fora do caminho da onça
    for (let i = 0; i < 700; i++) {
      const a = hash(i + 800) * 6.283, d = 2.9 + hash(i + 900) * 12;
      if (d > 3.5 && d < 4.9) continue;
      const x = Math.sin(a) * d, z = Math.cos(a) * d;
      if (z > 3 && Math.abs(x) < 4 + z * 0.4) continue;
      const g = lamina.clone(), m = new THREE.Matrix4();
      m.compose(new THREE.Vector3(x, 0, z), new THREE.Quaternion().setFromEuler(new THREE.Euler((hash(i + 3) - 0.5) * 0.3, hash(i + 5) * 6.28, 0)), new THREE.Vector3(1.4, 0.45 + hash(i + 6) * 0.4, 1.4));
      g.applyMatrix4(m);
      const cor = new THREE.Color(tons[i % 4]), cs = new Float32Array(g.attributes.position.count * 3);
      for (let k = 0; k < cs.length; k += 3) { cs[k] = cor.r; cs[k + 1] = cor.g; cs[k + 2] = cor.b; }
      g.setAttribute("color", new THREE.BufferAttribute(cs, 3)); geos.push(g.index ? g.toNonIndexed() : g);
    }
    const capim = new THREE.Mesh(mergeGeometries(geos), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })); mundo.add(capim);
  }
  // o tufo que balança (cena 2): lâminas soltas
  const tufo = new THREE.Group(); tufo.position.set(0.5, 0, 6.8); mundo.add(tufo);
  const laminasTufo = Array.from({ length: 16 }, (_, i) => {
    const pivo = new THREE.Group(); pivo.position.set((hash(i) - 0.5) * 0.7, 0, (hash(i + 20) - 0.5) * 0.7);
    const g = new THREE.ConeGeometry(0.06, 1, 3, 1, true); g.translate(0, 0.5, 0);
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: "#1b3426", side: THREE.DoubleSide })); m.scale.y = 1.0 + hash(i + 3) * 0.4; pivo.add(m); tufo.add(pivo); return { pivo, i };
  });

  // choça: tábuas de palha com vãos; as de trás (lado da Lua) cedem na cena 4
  const choca = new THREE.Group(); mundo.add(choca);
  const NT = 44, estaticas = new THREE.Group(); choca.add(estaticas);
  const cores = ["#92793f", "#7f6836", "#a28849", "#705b2f"];
  const traseiras = [];
  for (let i = 0; i < NT; i++) {
    const ang = (i / NT) * Math.PI * 2, graus = (i / NT) * 360, h = ALTO * (0.95 + 0.08 * hash(i + 5)), cor = cores[i % 4];
    const pivo = new THREE.Group(); pivo.position.set(R * Math.sin(ang), 0, R * Math.cos(ang)); pivo.rotation.y = ang;
    const inclinar = new THREE.Group(); pivo.add(inclinar);
    if (i === 0) { // a fresta de espiar: uma tábua cortada ao meio
      const y0 = CARA.y - 0.5, y1 = CARA.y + 0.62; caixa(0.3, y0, 0.1, cor, 0, y0 / 2, 0, inclinar); caixa(0.3, h - y1, 0.1, cor, 0, y1 + (h - y1) / 2, 0, inclinar);
    } else {
      caixa(0.3, h, 0.1, cor, 0, h / 2, 0, inclinar);
    }
    if (Math.abs(graus - 180) < 38) { traseiras.push({ inclinar, peso: Math.exp(-Math.pow((graus - 180) / 17, 2)), graus }); choca.add(pivo); }
    else estaticas.add(pivo);
  }
  achatar(estaticas);
  const teto = new THREE.Mesh(new THREE.ConeGeometry(R + 0.6, 2.2, 28, 1, true), mat("#7d6531", { side: THREE.DoubleSide }));
  teto.position.y = ALTO + 0.95; teto.castShadow = teto.receiveShadow = true; choca.add(teto);
  const piso = new THREE.Mesh(new THREE.CircleGeometry(R, 32), mat("#4a3b27")); piso.rotation.x = -Math.PI / 2; piso.position.y = 0.012; piso.receiveShadow = true; choca.add(piso);

  // feixes de luar pelas frestas do lado da Lua (planos aditivos; sombra de verdade vem da luz)
  const gradiente = textura(256, 4, (p) => { const g = p.createLinearGradient(0, 0, 256, 0); g.addColorStop(0, "#fff"); g.addColorStop(0.5, "#777"); g.addColorStop(1, "#000"); p.fillStyle = g; p.fillRect(0, 0, 256, 4); });
  const feixes = [], frestas = [];
  {
    const trav = LUA.clone().negate(), ex = trav.clone().multiplyScalar(5.0), ey = new THREE.Vector3(0, ALTO, 0), ez = new THREE.Vector3(0, 0, 1);
    for (let i = 0; i < NT; i++) {
      const ang = ((i + 0.5) / NT) * Math.PI * 2;
      if (Math.cos(ang - YAW_LUA) < Math.cos(rad(72))) continue;
      const glow = new THREE.Mesh(new THREE.PlaneGeometry(0.075, ALTO * 0.97), new THREE.MeshBasicMaterial({ color: "#a9c3ff", transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
      glow.position.set((R - 0.03) * Math.sin(ang), ALTO * 0.485, (R - 0.03) * Math.cos(ang)); glow.rotation.y = ang; mundo.add(glow);
      frestas.push({ m: glow, x: R * Math.sin(ang), z: R * Math.cos(ang) });
      if (i % 2) continue;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: "#8fb0ff", transparent: true, opacity: 0.1, alphaMap: gradiente, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
      const base = new THREE.Vector3(R * Math.sin(ang), 0, R * Math.cos(ang));
      m.matrixAutoUpdate = false;
      m.matrix.makeBasis(ex, ey, ez).setPosition(base.clone().addScaledVector(ex, 0.5).addScaledVector(ey, 0.5));
      m.frustumCulled = false; mundo.add(m); feixes.push({ m, x: base.x, z: base.z });
    }
  }
  // poeira nos feixes
  const NP = 150, pPos = new Float32Array(NP * 3), poeiraGeo = new THREE.BufferGeometry();
  poeiraGeo.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
  const bolinha = textura(32, 32, (p, w, h) => { const g = p.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(1, "rgba(255,255,255,0)"); p.fillStyle = g; p.fillRect(0, 0, w, h); });
  const poeira = new THREE.Points(poeiraGeo, new THREE.PointsMaterial({ map: bolinha, color: "#d0e0ff", size: 0.05, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  poeira.frustumCulled = false; mundo.add(poeira);
  // poeira e palha que caem na cena 4
  const NQ = 90, qPos = new Float32Array(NQ * 3), quedaGeo = new THREE.BufferGeometry();
  quedaGeo.setAttribute("position", new THREE.BufferAttribute(qPos, 3));
  const queda = new THREE.Points(quedaGeo, new THREE.PointsMaterial({ map: bolinha, color: "#c9d6f2", size: 0.07, transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  queda.frustumCulled = false; mundo.add(queda);
  const palhas = Array.from({ length: 14 }, (_, i) => { const m = caixa(0.035, 0.015, 0.34, "#b79a52"); m.castShadow = false; m.visible = false; mundo.add(m); return m; });

  // a sombra larga (bloqueia a Lua de verdade: só projeta sombra, não aparece)
  const laje = new THREE.Mesh(new THREE.BoxGeometry(2.4, 3.9, 0.35), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }));
  laje.castShadow = true; laje.rotation.y = YAW_LUA; laje.visible = false; mundo.add(laje);
  const bloqueio = (x, y, z) => {
    if (!laje.visible) return 0;
    const dx = x - laje.position.x, dz = z - laje.position.z, c = Math.cos(YAW_LUA), s = Math.sin(YAW_LUA);
    const lx = dx * c - dz * s, lz = dx * s + dz * c, h = Math.hypot(LUA.x, LUA.z), passo = -lz / h;
    if (passo <= 0) return 0;
    const yy = y + passo * LUA.y;
    return lim((1.2 - Math.abs(lx)) / 0.35) * (yy > 0 && yy < 3.9 ? 1 : 0);
  };

  // brilho dos olhos e do facho
  const brilho = textura(128, 128, (p, w, h) => {
    const g = p.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    g.addColorStop(0, "rgba(255,236,170,1)"); g.addColorStop(0.18, "rgba(255,176,60,0.8)"); g.addColorStop(0.5, "rgba(255,120,20,0.22)"); g.addColorStop(1, "rgba(255,100,10,0)");
    p.fillStyle = g; p.fillRect(0, 0, w, h);
  });

  // a onça: primitivas e uma textura de manchas
  const manchas = textura(512, 256, (p, w, h) => {
    p.fillStyle = "#5e4017"; p.fillRect(0, 0, w, h);
    for (let i = 0; i < 120; i++) {
      const x = hash(i) * w, y = hash(i + 300) * h, r = 9 + hash(i + 600) * 11;
      p.strokeStyle = "#1a0f06"; p.lineWidth = 5; p.beginPath(); p.arc(x, y, r, 0.3, Math.PI * 2 - 0.5); p.stroke();
      p.fillStyle = "#26160a"; p.beginPath(); p.arc(x + 2, y, 3.4, 0, 7); p.fill();
    }
  });
  const criarOnca = (esc) => {
    const g = new THREE.Group(), corpo = new THREE.Group(); g.add(corpo); g.scale.setScalar(esc);
    const pele = new THREE.MeshLambertMaterial({ map: manchas }), lisa = new THREE.MeshLambertMaterial({ color: "#4c3513" });
    const parte = (geo, m, x, y, z, pai = corpo) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; pai.add(o); return o; };
    parte(new THREE.SphereGeometry(1, 20, 14), pele, 0, 0.72, 0).scale.set(0.42, 0.4, 0.98);
    parte(new THREE.SphereGeometry(0.3, 16, 12), pele, 0, 0.8, 1.0).scale.set(1, 0.9, 1.05);
    parte(new THREE.BoxGeometry(0.2, 0.14, 0.2), lisa, 0, 0.74, 1.3);
    for (const l of [-1, 1]) parte(new THREE.SphereGeometry(0.075, 8, 6), lisa, l * 0.17, 1.04, 0.93);
    const olhos = [-1, 1].map((l) => {
      const o = parte(new THREE.SphereGeometry(0.05, 10, 8), new THREE.MeshBasicMaterial({ color: "#ffe9a0", fog: false }), l * 0.12, 0.86, 1.25);
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: brilho, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false, opacity: 0 }));
      s.scale.setScalar(0.42); o.add(s); return { o, s };
    });
    const pernas = [[-1, 0.55], [1, 0.55], [-1, -0.55], [1, -0.55]].map(([lx, lz]) => {
      const pv = new THREE.Group(); pv.position.set(lx * 0.2, 0.7, lz); corpo.add(pv);
      const c = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.075, 0.7, 8), lisa); c.position.y = -0.35; c.castShadow = true; pv.add(c); return pv;
    });
    const cauda = [], raizCauda = new THREE.Group(); raizCauda.position.set(0, 0.78, -0.95); corpo.add(raizCauda);
    let pai = raizCauda;
    for (let i = 0; i < 6; i++) {
      const seg = new THREE.Group(); seg.position.z = i ? -0.2 : 0; pai.add(seg);
      const c = new THREE.Mesh(new THREE.CylinderGeometry(0.06 - i * 0.004, 0.065 - i * 0.004, 0.22, 7), i % 2 ? lisa : pele); c.rotation.x = Math.PI / 2; c.position.z = -0.1; c.castShadow = true; seg.add(c);
      cauda.push(seg); pai = seg;
    }
    // andar: fase em radianos (null = parada); agacha 0..1; rabo em rad/s
    const poser = (x, z, yaw, t, { andar = null, agacha = 0, rabo = 1.2 } = {}) => {
      g.position.set(x, 0, z); g.rotation.y = yaw;
      corpo.position.y = -0.32 * agacha + (andar === null ? 0 : 0.03 * Math.abs(Math.sin(andar)));
      pernas.forEach((pv, i) => {
        const lado = i === 1 || i === 2 ? 1 : -1, sw = andar === null ? 0 : 0.55 * Math.sin(andar + (lado > 0 ? Math.PI : 0));
        pv.rotation.x = sw + agacha * (i < 2 ? -0.7 : 0.9); pv.scale.y = 1 - 0.38 * agacha; pv.position.y = 0.7 - 0.2 * agacha;
      });
      cauda.forEach((seg, i) => { seg.rotation.x = -0.18 + 0.2 * Math.sin(t * rabo - i * 0.7) + (agacha ? 0.1 : 0); seg.rotation.y = 0.28 * Math.sin(t * rabo * 0.8 - i * 0.9); });
    };
    return { g, olhos, poser };
  };
  const adulta = criarOnca(1.0), filhote = criarOnca(0.5);
  mundo.add(adulta.g, filhote.g);
  adulta.g.visible = filhote.g.visible = false;

  // luz e posição do rosto do peão, para câmera e chapéu
  const cabecaMundo = new THREE.Vector3(), maoMundo = new THREE.Vector3();

  // ---------- estado por tempo ----------
  const cenaDe = (t) => { let k = 1; CORTE.forEach((c, i) => { if (t >= c) k = i + 1; }); return k; };
  const tremorSeco = (t, t0, a) => (t >= t0 && t < t0 + 0.6 ? a * Math.exp(-(t - t0) * 9) * Math.sin((t - t0) * 70) : 0);
  const pontoOnca = (t) => { // posição da onça na cena 4 e no começo
    const k = lim((t - tSaiu) / (FIM(4) - tSaiu)), ph = rad(lerp(PASSEIO[0], PASSEIO[1], k));
    return { x: RC * Math.sin(ph), z: RC * Math.cos(ph), yaw: Math.atan2(Math.cos(ph), -Math.sin(ph)), ph, k };
  };
  // facho da lanterna nos planos de buraco: [guinada em rad] e quanto está acesa
  const facho = (t, cena) => {
    if (cena === 3) {
      const ligada = t >= tLig3 && t < tApaga, k = degrau(tLig3, tOlhos3, t);
      const psi = lerp(0.2, 0.0195, k) + 0.05 * Math.sin(k * Math.PI * 2) * (1 - k) + (t >= tOlhos3 ? 0.002 * Math.sin(t * 40) : 0);
      return { psi, ligada };
    }
    const ligada = t >= tLig5 && t < tPreto, k = degrau(tAdulta - 0.8, tFilhote + 0.8, t);
    return { psi: lerp(0.3, -0.05, k) + (t < tAdulta - 0.8 ? 0.01 * Math.sin(t * 1.7) : 0) + 0.003 * Math.sin(t * 37), ligada };
  };
  const mira = (psi) => new THREE.Vector3(Math.sin(psi), -0.045, Math.cos(psi)).normalize();

  const atualizar = (t, cena) => {
    const noite = cena === 2 ? 0.045 : cena === 3 || cena === 5 ? 0.05 : 0.025;
    scene.fog.density = noite;
    // onças e a sombra larga
    laje.visible = false; adulta.g.visible = filhote.g.visible = false;
    if (cena === 1 && t >= tSombra && t < tSombra + DUR_SOMBRA) {
      const k = (t - tSombra) / DUR_SOMBRA, u = lerp(6.5, -6.5, k), d = R + 1.6;
      const x = d * Math.sin(YAW_LUA) + u * Math.cos(YAW_LUA), z = d * Math.cos(YAW_LUA) - u * Math.sin(YAW_LUA);
      adulta.g.visible = true; adulta.poser(x, z, Math.atan2(-Math.cos(YAW_LUA), Math.sin(YAW_LUA)), t, { andar: t * 5.2 });
      laje.visible = true; laje.position.set(x, 1.95, z);
    }
    if (cena === 4) {
      const o = pontoOnca(t); adulta.g.visible = true;
      adulta.poser(o.x, o.z, o.yaw, t, { andar: (t - tSaiu) * 4.2 });
      laje.visible = true; laje.position.set(o.x, 1.95, o.z);
    }
    if (cena === 3 && t >= tOlhos3 - 0.3 && t < tApaga + 0.1) { adulta.g.visible = true; adulta.poser(0.25, 12.8, Math.PI, t, { agacha: 1, rabo: 0.8 }); }
    if (cena === 5) {
      if (t >= tAdulta - 0.3) { adulta.g.visible = true; adulta.poser(-0.15, 14.5, Math.PI, t, { agacha: 0.7 }); }
      if (t >= tFilhote - 0.3) { filhote.g.visible = true; filhote.poser(-0.95, 14.0, Math.PI + 0.15, t, { agacha: 0.5 }); }
    }
    adulta.g.updateMatrixWorld(true); filhote.g.updateMatrixWorld(true);
    // luar: feixes, poeira
    const fracBloq = [];
    for (const f of feixes) { const b = bloqueio(f.x, 1.6, f.z); fracBloq.push(b); f.m.material.opacity = 0.14 * (1 - b); }
    for (const f of frestas) f.m.material.opacity = 0.85 * (1 - bloqueio(f.x, 1.3, f.z));
    for (let i = 0; i < NP; i++) {
      pPos[i * 3] = (hash(i) - 0.5) * 4.4 + 0.14 * Math.sin(t * 0.35 + i);
      pPos[i * 3 + 1] = 0.25 + resto(0.1 + hash(i + 9) * 2.9 - t * 0.04 * (0.5 + hash(i + 4)), 2.9);
      pPos[i * 3 + 2] = -2.3 + hash(i + 19) * 3.4 + 0.12 * Math.cos(t * 0.3 + i * 1.3);
    }
    poeiraGeo.attributes.position.needsUpdate = true;
    // parede de trás cede
    const kc = lim((t - tCede) / 0.9), cede = cena === 4 ? suave(kc) - 0.12 * Math.sin(lim((t - tCede - 0.9) / 1.2) * Math.PI) * (t > tCede + 0.9 ? 1 : 0) : 0;
    for (const p of traseiras) p.inclinar.rotation.x = -rad(7) * p.peso * Math.max(0, cede);
    // poeira e palha caindo no chapéu
    const kq = (t - tCede - 0.1) / 3.0;
    for (let i = 0; i < NQ; i++) {
      const ok = cena === 4 && kq > 0 && kq < 1 + hash(i) * 0.3, y0 = 3.2 + hash(i + 2) * 0.4, v = 1.4 + hash(i + 3) * 0.9;
      qPos[i * 3] = ok ? (hash(i + 4) - 0.5) * 1.2 + 0.1 * Math.sin(t * 2 + i) : 0;
      qPos[i * 3 + 1] = ok ? Math.max(0.2, y0 - kq * v * 1.6) : -50;
      qPos[i * 3 + 2] = ok ? -0.15 + (hash(i + 5) - 0.5) * 0.9 : 0;
    }
    quedaGeo.attributes.position.needsUpdate = true;
    palhas.forEach((m, i) => {
      const k = (t - tCede - 0.05 - hash(i) * 0.5) / 1.4; m.visible = cena === 4 && k > 0;
      m.position.set((hash(i + 7) - 0.5) * 0.7, Math.max(2.5 + 0.02 * i % 3, 3.3 - 1.2 * k * k), -0.1 + (hash(i + 8) - 0.5) * 0.5); m.rotation.set(0.3 * k, hash(i) * 6, 0.4 * hash(i + 1));
    });
    // capim que balança (cena 2)
    const sopro = Math.max(Math.exp(-Math.pow((t - tPisada - 0.1) / 0.35, 2)) * 0.5, Math.exp(-Math.pow((t - tRabo - 0.3) / 0.45, 2)));
    laminasTufo.forEach(({ pivo, i }) => { pivo.rotation.z = (0.05 + sopro * 0.5) * Math.sin(t * 17 + i * 1.9); pivo.rotation.x = sopro * 0.3 * Math.sin(t * 13 + i); });
    // peão, chapéu e lanterna
    const emBuraco = cena === 3 || cena === 5;
    peao.obj.visible = chapeu.visible = !emBuraco; lampiao.visible = cena === 2;
    const respira = 0.012 * Math.sin(t * 2.7) * (cena === 1 && t > tEnxerga ? 0.15 : 1) * (cena === 4 ? 0.4 : 1);
    let cabeca = 0;
    if (cena === 4) { const o = pontoOnca(t); cabeca = Math.max(-0.7, Math.min(0.7, Math.atan2(o.x, o.z) * 0.35)); }
    peao.animar(t, ATOS, { respira, cabeca });
    peao.ossos.head.getWorldPosition(cabecaMundo);
    chapeu.scale.setScalar(ESC_CHAP); chapeu.position.set(cabecaMundo.x, cabecaMundo.y + 0.56 * ESC_CHAP, cabecaMundo.z); chapeu.rotation.set(0, rad(0) + cabeca * 0.8, 0);
    peao.ossos["arm-right"].getWorldPosition(maoMundo);
    lampiao.position.set(maoMundo.x - 0.32, maoMundo.y - 0.28, maoMundo.z + 0.4); lampiao.scale.setScalar(1.2);
    lampiao.rotation.set(rad(-8) * (t >= tSeco + 0.2 ? 1 : 0), 0, 0);
    lampiao.position.y += tremorSeco(t, tSeco + 0.2, 0.03) + tremorSeco(t, tEstalo, 0.05);
  };

  // ---------- câmera ----------
  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");
  const olhar = (pos, alvo, fov, tremor = [0, 0, 0]) => {
    camera.fov = fov; camera.updateProjectionMatrix();
    camera.position.set(pos.x + tremor[0], pos.y + tremor[1], pos.z + tremor[2]); camera.lookAt(alvo); camera.updateMatrixWorld();
  };
  const vetor = (x, y, z) => new THREE.Vector3(x, y, z);
  const planoCamera = (t, cena) => {
    if (window.dbg) { olhar(vetor(...window.dbg.pos), vetor(...window.dbg.alvo), window.dbg.fov || 40); teto.visible = !window.dbg.semTeto; return; }
    if (cena === 1) {
      const k = lim(t / CORTE[1]), rosto = vetor(0, CARA.y + 0.12, -0.9);
      const resp = (t > tEnxerga ? 0.2 : 1) * 0.004;
      olhar(rosto.clone().add(vetor(0.03, 0.02, lerp(2.9, 2.65, suave(k)))), rosto, 32, [0.002 * Math.sin(t * 1.9), resp * Math.sin(t * 2.7), 0]);
    } else if (cena === 2) {
      const k = lim((t - CORTE[1]) / (CORTE[2] - CORTE[1])), e = tremorSeco(t, tEstalo, 0.035);
      olhar(vetor(lerp(-0.5, -0.45, k), CARA.y + 0.2, lerp(-0.75, -0.62, k)), vetor(0, CARA.y - 0.05, R), 42, [e, e * 0.6, 0]);
    } else if (cena === 3) {
      const { psi } = facho(t, 3), zoom = degrau(tOlhos3 - 0.02, tOlhos3 + 0.2, t);
      const dir = mira(psi); olhar(OLHO, OLHO.clone().addScaledVector(dir, 10), lerp(40, 28, zoom), [0.002 * Math.sin(t * 8), 0.002 * Math.sin(t * 6), 0]);
    } else if (cena === 4) {
      const k = suave(lim((t - CORTE[3]) / (CORTE[4] - CORTE[3]))), az = rad(lerp(0, 45, k)), centro = vetor(0, CARA.y - 0.15, -0.9);
      olhar(centro.clone().add(vetor(2.6 * Math.sin(az), 0.2, 2.6 * Math.cos(az))), centro, 40, [0.002 * Math.sin(t * 1.9), 0.003 * Math.sin(t * 3.1), 0]);
    } else {
      const m = 0.006;
      const dir = mira(-0.04 + m * Math.sin(t * 9.1) + 0.5 * m * Math.sin(t * 14.3)); dir.y += m * Math.sin(t * 11.7);
      olhar(OLHO, OLHO.clone().addScaledVector(dir, 10), 42);
    }
  };

  // ---------- quadro ----------
  const palavras = tempos.cenas.flatMap((s) => s.palavras.map((p) => ({ ...p, fimCena: s.fim })));
  const legenda = (t) => {
    let atual = null; for (const p of palavras) if (t * 1000 >= p.start_ms) atual = p;
    if (!atual || t * 1000 >= atual.fimCena + 120) return;
    const txt = atual.text.replace(/[.,:…]+$/g, "");
    c.save(); c.font = `900 96px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = 20; c.strokeStyle = "rgba(0,0,0,0.92)"; c.strokeText(txt, L / 2, 1480); c.fillStyle = "#f4f1e6"; c.fillText(txt, L / 2, 1480); c.restore();
  };
  const vinheta = (forca) => {
    const v = c.createRadialGradient(L / 2, A / 2, 380, L / 2, A / 2, 1250);
    v.addColorStop(0, "rgba(0,0,6,0)"); v.addColorStop(1, `rgba(0,0,6,${forca})`); c.fillStyle = v; c.fillRect(0, 0, L, A);
  };
  const brilhoLuz = (t, cena, ligada, psi) => { // facho: halo quente na direção da lanterna, e brilho (bloom barato) quando há luz forte
    if (!ligada) return;
    const p = vetor(0, CARA.y, R - 0.15).addScaledVector(mira(psi), 9).project(camera);
    const x = (p.x * 0.5 + 0.5) * L, y = (-p.y * 0.5 + 0.5) * A;
    c.save(); c.globalCompositeOperation = "screen";
    const g = c.createRadialGradient(x, y, 0, x, y, 620); g.addColorStop(0, "rgba(255,205,120,0.34)"); g.addColorStop(0.45, "rgba(255,170,80,0.12)"); g.addColorStop(1, "rgba(255,150,60,0)");
    c.fillStyle = g; c.fillRect(0, 0, L, A); c.restore();
  };
  const pequena = document.createElement("canvas"); pequena.width = L / 4; pequena.height = A / 4;
  const cp = pequena.getContext("2d");
  const bloom = (forca) => {
    if (forca <= 0.01) return;
    cp.filter = "contrast(2.4) brightness(0.5) blur(4px)"; cp.clearRect(0, 0, L / 4, A / 4); cp.drawImage(tela, 0, 0, L / 4, A / 4); cp.filter = "none";
    c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = forca; c.imageSmoothingEnabled = true; c.drawImage(pequena, 0, 0, L, A); c.restore();
  };

  const mascara = document.createElement("canvas"); mascara.width = L / 4; mascara.height = A / 4;
  const cm = mascara.getContext("2d");
  const borrar = (cx, cy, rx, ry, px) => { // borra o que já está em `tela` dentro de uma elipse macia
    if (px < 0.4) return;
    cp.filter = `blur(${(px / 4).toFixed(2)}px)`; cp.clearRect(0, 0, L / 4, A / 4); cp.drawImage(tela, 0, 0, L / 4, A / 4); cp.filter = "none";
    cm.globalCompositeOperation = "copy"; cm.drawImage(pequena, 0, 0);
    cm.globalCompositeOperation = "destination-in"; cm.save(); cm.translate(cx / 4, cy / 4); cm.scale(rx / ry, 1);
    const g = cm.createRadialGradient(0, 0, ry / 4 * 0.35, 0, 0, ry / 4); g.addColorStop(0, "rgba(0,0,0,1)"); g.addColorStop(1, "rgba(0,0,0,0)");
    cm.fillStyle = g; cm.fillRect(-1000, -1000, 2000, 2000); cm.restore();
    c.drawImage(mascara, 0, 0, L, A);
  };
  const desenharBorrado = (fonte, px) => { // borrão barato: reduz, borra no tamanho pequeno e amplia
    if (px < 0.4) { c.drawImage(fonte, 0, 0); return; }
    cp.filter = `blur(${(px / 4).toFixed(2)}px)`; cp.clearRect(0, 0, L / 4, A / 4); cp.drawImage(fonte, 0, 0, L / 4, A / 4); cp.filter = "none";
    c.drawImage(pequena, -8, -14, L + 16, A + 28);
  };
  let ultimaCena = 0;
  window.renderFrame = (f) => {
    const t = f / FPS;
    if (t >= tPreto) { c.fillStyle = "#000"; c.fillRect(0, 0, L, A); return tela.toDataURL("image/jpeg", 0.92); }
    const T0 = performance.now(); const cena = cenaDe(t);
    atualizar(t, cena); const T1 = performance.now();
    planoCamera(t, cena);
    const flags = window.flags || {};
    renderer.shadowMap.needsUpdate = !flags.semSombra && (cena === 1 || cena === 4 || cena !== ultimaCena);
    ultimaCena = cena;
    // lanterna e olhos
    const { psi, ligada } = cena === 3 || cena === 5 ? facho(t, cena) : { psi: 0, ligada: false };
    const dirF = mira(psi);
    lanterna.position.set(0, CARA.y, R - 0.15); lanterna.target.position.copy(OLHO).addScaledVector(dirF, 20);
    lanterna.intensity = 1.7; lanterna.visible = ligada;
    // fill leve no rosto nas cenas de dentro
    enche.intensity = cena === 1 ? 0.8 : cena === 4 ? 0.7 : cena === 2 ? 0.35 : 0;
    enche.visible = enche.intensity > 0;
    for (const f of feixes) f.m.visible = cena !== 3 && cena !== 5;
    for (const f of frestas) f.m.visible = cena !== 3 && cena !== 5;
    enche.position.copy(camera.position); enche.target.position.copy(cabecaMundo);
    let olhosVis = 0;
    const eixo = dirF.clone();
    for (const [quem, desde] of [[adulta, cena === 3 ? tOlhos3 : tAdulta], [filhote, tFilhote]]) {
      for (const { o, s } of quem.olhos) {
        const p = o.getWorldPosition(new THREE.Vector3());
        const ang = eixo.angleTo(p.clone().sub(lanterna.position).normalize());
        const cone = 1 - degrau(0.12, 0.2, ang), vis = quem.g.visible && ligada && t >= desde - 0.02 ? cone * degrau(desde - 0.02, desde + 0.1, t) : 0;
        s.material.opacity = vis; o.visible = vis > 0.05; olhosVis = Math.max(olhosVis, vis);
      }
    }
    if (cena !== 3 && cena !== 5) for (const q of [adulta, filhote]) for (const { s, o } of q.olhos) { s.material.opacity = 0; o.visible = false; }

    c.clearRect(0, 0, L, A);
    if (cena === 2) { // rack focus: da mão na lanterna para a névoa lá fora (máscaras macias sobre uma cópia borrada)
      const k = degrau(CORTE[1] + 1.2, tMudo, t);
      renderer.render(scene, camera); c.drawImage(renderer.domElement, 0, 0, L, A);
      borrar(0.5 * L, 0.35 * A, 0.3 * L, 0.27 * A, 8 * (1 - k)); // a névoa e a fresta
      borrar(0.22 * L, 0.68 * A, 0.45 * L, 0.42 * A, 10 * k); // o peão e a lanterna
    } else {
      renderer.render(scene, camera); c.drawImage(renderer.domElement, 0, 0, L, A);
    }
    const T2 = performance.now();
    brilhoLuz(t, cena, ligada, psi);
    bloom(Math.min(0.75, 0.25 * (ligada ? 1 : 0) + 0.6 * olhosVis));
    let escuro = 0;
    if (cena === 2) escuro = 0.12;
    if (cena === 3 && t >= tApaga) escuro = 0.82 * degrau(tApaga, tApaga + 0.1, t);
    if (cena === 5 && t < tLig5) escuro = 0.25;
    if (escuro > 0) { c.fillStyle = `rgba(0,0,5,${escuro})`; c.fillRect(0, 0, L, A); }
    const cerco = cena === 4 ? lerp(0.35, 0.82, suave(lim((t - CORTE[3]) / (CORTE[4] - CORTE[3])))) : 0.45;
    vinheta(cerco);
    legenda(t);
    const T3 = performance.now(); const url = tela.toDataURL("image/jpeg", 0.92); const T4 = performance.now();
    window.dep = { atualizar: Math.round(T1 - T0), render: Math.round(T2 - T1), overlays: Math.round(T3 - T2), jpeg: Math.round(T4 - T3) };
    return url;
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo, ganho em dB, corte opcional]
  // "sons/…" são os WAVs sintéticos de sons.py; o resto é do SFX Kit
  const ev = []; const som = (t, nome, db = -12, fim = null) => ev.push([+t.toFixed(3), nome, db, fim === null ? null : +fim.toFixed(3)]);
  som(0, "sons/grilos", -27, tMudo + 0.05);
  som(0.2, "sons/respira", -19); som(2.5, "sons/respira", -19); som(4.8, "sons/respira", -19, tEnxerga - 0.45); som(tEnxerga - 0.4, "sons/inspira", -18);
  som(tSombra + 0.05, "sons/capim-passa", -19);
  som(tPisada + 0.05, "sons/capim-curto", -24); som(tRabo - 0.05, "sons/capim-rabo", -17);
  som(tSeco + 0.2, "impacts/impact-medium-soft", -22);
  som(tEstalo + 0.02, "sons/estalo-osso", -5);
  som(tLig3 - 0.01, "interface/click-latch-firm", -9);
  som(tOlhos3, "booms-and-bass/boom-hit-soft", -8); som(tOlhos3, "booms-and-bass/bass-rumble-short", -16);
  som(tApaga, "interface/click-latch-medium", -9);
  som(tApaga + 0.3, "sons/capim-longo", -24, tParou + 0.05);
  som(tSaiu, "sons/passos", -15, FIM(4) + 0.4);
  som(FIM(4) + 0.3 - 9, "sons/batimento", -19, FIM(4) + 0.3);
  som(tFareja - 0.1, "sons/farejo", -13); som(tCede, "sons/range-palha", -17);
  som(tLig5 - 0.01, "interface/click-latch-firm", -9);
  som(tAdulta, "booms-and-bass/boom-hit-soft", -15);
  som(tFilhote, "sons/rosnado", -9, tPreto);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.marcos = {};
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
