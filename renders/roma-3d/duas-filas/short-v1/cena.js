// "Duas filas" v2 (direção de câmera do dono, 02/12): Roma ao amanhecer, bonecos low-poly de toga.
// Toda ação fica presa a uma palavra de tempos-final.json. window.renderFrame(f) não usa relógio.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { clone as clonar } from "three/addons/utils/SkeletonUtils.js";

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
const cil = (r1, r2, h, cor, x, y, z, pai, lados = 12) => malha(new THREE.CylinderGeometry(r1, r2, h, lados), cor, x, y, z, pai);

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

const PORTA_A = -2.4, PORTA_B = 2.4, Z_A = 0, Z_B = 18; // as duas portas, uma em frente da outra
const slotA = (i) => [PORTA_A, 2.7 + 1.35 * i];
const slotB = (i) => [PORTA_B, 15.3 - 1.35 * i];
const Z_FILHO = -0.3; // o filho fica na soleira da casa do pai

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

  // marcos do roteiro e dos planos
  const tPai = T(3, "pai"), tVoce = T(5, "voce");
  const tB0 = IN(2) - 0.1, tC0 = IN(3) - 0.1, tD0 = IN(4) - 0.1;
  const tD2 = T(4, "Tibre") - 0.35, tD3 = T(4, "E") - 0.05;
  const tE0 = IN(5) - 0.1, tE2 = T(5, "onde") - 0.3, tF0 = IN(6) - 0.1, tCartao = FIM(6) + 0.25;
  const tFecha0 = T(4, "deixa") - 0.25, tFecha1 = FIM(4) - 0.2;
  const tAjusta = tC0 - 1.15;
  const quem = (t) => (t < tB0 ? "A" : t < tC0 ? "B" : t < tD0 ? "C" : t < tD2 ? "Da" : t < tD3 ? "Db" : t < tE0 ? "Dc" : t < tE2 ? "E1" : t < tF0 ? "E2" : "F");

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  renderer.setPixelRatio(1); renderer.setSize(L, A);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const textura = (w, h, desenhar) => {
    const t = document.createElement("canvas"); t.width = w; t.height = h; const p = t.getContext("2d"); desenhar(p, w, h);
    const tex = new THREE.CanvasTexture(t); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    return tex;
  };

  const scene = new THREE.Scene();
  const ceu = textura(4, 512, (p) => {
    const g = p.createLinearGradient(0, 0, 0, 512);
    g.addColorStop(0, "#121a3c"); g.addColorStop(0.32, "#27356c"); g.addColorStop(0.5, "#6b5a8c"); g.addColorStop(0.62, "#d98b66"); g.addColorStop(1, "#f2b98a"); p.fillStyle = g; p.fillRect(0, 0, 4, 512);
  });
  scene.background = ceu;
  scene.fog = new THREE.Fog("#2c3a66", 34, 120);
  const camera = new THREE.PerspectiveCamera(40, L / A, 0.1, 400);
  const sol = new THREE.DirectionalLight("#6d83c4", 0.9);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  const hemi = new THREE.HemisphereLight("#4f63a8", "#5a4a52", 0.85);
  const atrioLuz = new THREE.PointLight("#ffd29a", 26, 20, 1.3); atrioLuz.position.set(PORTA_A, 3.6, -5.6);
  const focoLuz = new THREE.PointLight("#ffb060", 0, 14, 1.4); focoLuz.position.set(1.2, 2.6, 203.2);
  scene.add(sol, sol.target, hemi, atrioLuz, focoLuz);
  for (const l of [sol, hemi, atrioLuz, focoLuz]) l.layers.enable(1);
  const mundoG = new THREE.Group(); scene.add(mundoG);

  // chão molhado e rua
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), mat("#6f6a68")); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; mundoG.add(chao);
  const rua = new THREE.Mesh(new THREE.PlaneGeometry(13, 40), mat("#5f5a58")); rua.rotation.x = -Math.PI / 2; rua.position.set(0, 0.01, 9); rua.receiveShadow = true; mundoG.add(rua);
  { const g = new THREE.Group(); // lajes
    for (let i = 0; i < 110; i++) { const x = (hash(i) - 0.5) * 11.5, z = -1 + hash(i + 50) * 22; caixa(0.9 + hash(i + 9) * 0.7, 0.03, 0.7 + hash(i + 3) * 0.5, i % 2 ? "#6a6462" : "#7a746f", x, 0.03, z, g); }
    mundoG.add(achatar(g)); }
  for (const [x, z, r] of [[-1.4, 1.6, 0.9], [-3.4, 4.8, 0.7], [-1.1, 7.4, 1.0], [1.3, 3.3, 0.8], [0.4, 10.5, 1.1], [3.4, 12.2, 0.9]]) { // poças
    const p = new THREE.Mesh(new THREE.CircleGeometry(r, 20), new THREE.MeshBasicMaterial({ color: "#7d93c0", transparent: true, opacity: 0.55, depthWrite: false })); p.rotation.x = -Math.PI / 2; p.position.set(x, 0.045, z); mundoG.add(p);
  }

  // fachada romana: parede com porta aberta no meio, colunas, entablamento e telhado
  const fachada = (x, z, w, h, pw, ph, parede, giro, op = {}) => {
    const raiz = new THREE.Group(), g = new THREE.Group(), prof = 1.3, esc = op.esc ?? 1;
    caixa((w - pw) / 2, h, prof, parede, -(w + pw) / 4, h / 2, -prof / 2, g); caixa((w - pw) / 2, h, prof, parede, (w + pw) / 4, h / 2, -prof / 2, g);
    caixa(pw + 0.02, h - ph, prof, parede, 0, ph + (h - ph) / 2, -prof / 2, g);
    caixa(w + 0.6, 0.35 * esc, prof + 0.7, op.marmore ? "#f1ece0" : "#e6d8bd", 0, h + 0.17, -prof / 2 + 0.2, g); caixa(w + 1.0, 0.3, prof + 1.3, "#b4533a", 0, h + 0.5 * esc, -prof / 2 + 0.3, g);
    for (const s of [-1, 1]) {
      const cx = s * (pw / 2 + 0.55 + 0.6 * (esc - 1));
      cil(0.26 * esc, 0.3 * esc, h, op.marmore ? "#f6f1e6" : "#eadfc6", cx, h / 2, 0.45, g, 16); caixa(0.7 * esc, 0.18, 0.7 * esc, "#d8c8a8", cx, h + 0.02, 0.45, g); caixa(0.7 * esc, 0.2, 0.7 * esc, "#d8c8a8", cx, 0.1, 0.45, g);
    }
    const dg = op.degraus ?? 2;
    for (let k = 0; k < dg; k++) caixa(pw + 1.9 + 0.7 * k, 0.18 * (dg - k), 1.0, k % 2 ? "#cdbb98" : "#d8c8a8", 0, 0.09 * (dg - k), 0.9 + 0.9 * k, g);
    for (const s of [-1, 1]) for (const k of [1, 2]) caixa(0.8, 1.0, 0.1, "#2a1f1a", s * (pw / 2 + 2.0 * k + 0.6 + 1.2 * (esc - 1)), h * 0.68, 0.02, g); // janelas altas
    if (op.atrio) {
      const fl = "#b9a58a", zc = -5.6;
      caixa(9.2, 0.12, 8.8, fl, 0, 0.06, zc, g); // piso
      caixa(9.4, 3.2, 0.3, "#a8452e", 0, 1.6, -9.9, g); caixa(9.4, 2.65, 0.3, "#d9c9a0", 0, 4.52, -9.9, g); // parede do fundo
      for (const s of [-1, 1]) caixa(0.3, 5.85, 8.9, "#d9bd90", s * 4.7, 2.92, zc, g); // paredes laterais
      for (const [cx, cz, lw, ld] of [[0, -2.65, 9.4, 2.7], [0, -8.5, 9.4, 2.6], [-3.15, zc, 3.1, 3.2], [3.15, zc, 3.1, 3.2]]) caixa(lw, 0.3, ld, "#7a5436", cx, 5.7, cz, g); // forro com o compluvium aberto
      caixa(3.5, 0.25, 3.5, "#9a8f80", 0, 0.13, zc, g); // impluvium
      for (const [cx, cz] of [[-2.5, -3.4], [2.5, -3.4], [-2.5, -7.8], [2.5, -7.8]]) { cil(0.3, 0.34, 5.6, "#efe4cc", cx, 2.8, cz, g, 14); caixa(0.8, 0.2, 0.8, "#d8c8a8", cx, 5.5, cz, g); }
    } else {
      caixa(pw + 0.4, 0.15, 6.2, "#3b2a20", 0, 0.05, -3.4, g);
      for (const s of [-1, 1]) { caixa(0.1, ph + 0.4, 6, "#4a3628", s * (pw / 2 + 0.05), ph / 2, -3.4, g); cil(0.18, 0.2, ph - 0.2, "#e8dcc0", s * (pw / 2 - 0.55), ph / 2, -4.4, g, 10); }
    }
    raiz.add(achatar(g));
    const luzTex = textura(64, 128, (p, W, H) => { const q = p.createLinearGradient(0, 0, 0, H); q.addColorStop(0, "#ffd990"); q.addColorStop(1, "#ffb05a"); p.fillStyle = q; p.fillRect(0, 0, W, H); });
    if (op.atrio) {
      const luz = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 3.6), new THREE.MeshBasicMaterial({ map: luzTex, fog: false })); luz.position.set(0, 1.9, -9.72); raiz.add(luz);
      const feixe = new THREE.Mesh(new THREE.BoxGeometry(3.1, 5.6, 3.1), new THREE.MeshBasicMaterial({ color: "#fff0c4", transparent: true, opacity: 0.13, depthWrite: false, fog: false })); feixe.position.set(0, 2.9, -5.6); feixe.renderOrder = 4; raiz.add(feixe);
      const agua = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 3.0), new THREE.MeshBasicMaterial({ color: "#8cc3e0" })); agua.rotation.x = -Math.PI / 2; agua.position.set(0, 0.27, -5.6); raiz.add(agua);
      const poca = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 2.6), new THREE.MeshBasicMaterial({ color: "#fff6d0", transparent: true, opacity: 0.35, depthWrite: false })); poca.rotation.x = -Math.PI / 2; poca.position.set(0, 0.29, -5.6); raiz.add(poca);
    } else {
      const luz = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), new THREE.MeshBasicMaterial({ map: luzTex, fog: false })); luz.position.set(0, ph / 2, -6.3); raiz.add(luz);
    }
    raiz.position.set(x, 0, z); raiz.rotation.y = rad(giro); mundoG.add(raiz); return raiz;
  };
  fachada(PORTA_A, Z_A, 17, 6.0, 2.2, 3.5, "#d3b48a", 0, { atrio: true, degraus: 2 }); // a casa dele
  fachada(PORTA_B, Z_B, 17, 11, 4.2, 6.2, "#e9e3d5", 180, { marmore: true, esc: 1.9, degraus: 2 }); // o pórtico de mármore do mais poderoso
  // prédios dos lados da rua
  { const g = new THREE.Group();
    for (const [x, z, alt, cor] of [[-9.2, 4, 5.2, "#b88f68"], [-9.2, 9.3, 6.4, "#c4a97f"], [-9.2, 14.6, 5.6, "#b2805e"], [9.2, 4.2, 6.2, "#c09a72"], [9.2, 9.5, 5.4, "#ad7b56"], [9.2, 14.8, 6.8, "#c8b088"]]) {
      caixa(3.6, alt, 5.2, cor, x, alt / 2, z, g); caixa(4.0, 0.35, 5.6, "#9a4630", x, alt + 0.18, z, g);
      for (let k = 0; k < 3; k++) caixa(0.1, 0.9, 0.7, "#2a1f1a", x - Math.sign(x) * 1.82, alt * 0.62, z - 1.4 + k * 1.4, g);
    }
    mundoG.add(achatar(g)); }

  // portas: duas folhas que giram. A da casa dele abre para dentro; a do pórtico abre para a rua e fecha em direção a quem está dentro
  const folha = (x, z, pw, ph, lado, sentido) => {
    const piv = new THREE.Group(); piv.position.set(x + lado * pw / 2, 0, z); mundoG.add(piv);
    caixa(pw / 2, ph, 0.14, "#5a3319", -lado * pw / 4, ph / 2, 0, piv); caixa(pw / 2 - 0.2, 0.1, 0.18, "#c0903c", -lado * pw / 4, ph * 0.62, 0, piv);
    for (const k of [0.3, 0.55, 0.8]) caixa(pw / 2 - 0.24, 0.06, 0.2, "#3f2412", -lado * pw / 4, ph * k, 0, piv);
    return { piv, sentido };
  };
  const folhasA = [folha(PORTA_A, Z_A - 0.05, 2.2, 3.5, -1, 1), folha(PORTA_A, Z_A - 0.05, 2.2, 3.5, 1, -1)];
  const folhasB = [folha(PORTA_B, Z_B + 0.05, 4.2, 6.2, -1, -1), folha(PORTA_B, Z_B + 0.05, 4.2, 6.2, 1, 1)];
  const abrir = (fs, graus, sinal) => { for (const f of fs) f.piv.rotation.y = rad(graus) * f.sentido * sinal; };
  const derrame = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 8), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: false, opacity: 0,
    map: textura(64, 128, (p, W, H) => { const q = p.createLinearGradient(0, 0, 0, H); q.addColorStop(0, "rgba(255,176,90,0.95)"); q.addColorStop(1, "rgba(255,176,90,0)"); p.fillStyle = q; p.fillRect(0, 0, W, H); }) }));
  derrame.rotation.x = -Math.PI / 2; derrame.rotation.z = Math.PI; derrame.position.set(PORTA_A, 0.05, 4.4); mundoG.add(derrame); // luz da porta no chão da rua

  // personagens: Kenney Mini Characters (CC0) com a roupa de época aplicada por cor
  const loader = new GLTFLoader();
  const gltf = await loader.loadAsync("./chars/character-male-d.glb");
  const ESCALA = 1.75;
  const personagem = (nome, roupa, cabecaBaixa = 0) => {
    const obj = clonar(gltf.scene);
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
    mundoG.add(obj);
    const mixer = new THREE.AnimationMixer(obj);
    const clipes = Object.fromEntries(gltf.animations.map((c) => [c.name, c]));
    const ossos = Object.fromEntries(["leg-left", "leg-right", "torso", "arm-left", "arm-right", "head"].map((n) => [n, obj.getObjectByName(n)]));
    const escalas = Object.fromEntries(Object.entries(ossos).map(([n, o]) => [n, o.scale.clone()]));
    const animar = (t, atos, fase = 0) => {
      let a = atos[0]; for (const x of atos) if (t >= x.de) a = x;
      obj.position.set(a.pos[0], 0, a.pos[1]); obj.rotation.y = rad(a.olhar);
      mixer.stopAllAction();
      for (const [n, o] of Object.entries(ossos)) o.scale.copy(escalas[n]);
      const clipe = clipes[a.anim]; const acao = mixer.clipAction(clipe); acao.play();
      acao.time = (Math.max(0, t - a.de) + fase) % clipe.duration; mixer.update(0);
      for (const n of ["leg-left", "leg-right"]) ossos[n].scale.y *= 1.7;
      ossos.torso.scale.y *= 1.3;
      for (const n of ["arm-left", "arm-right"]) ossos[n].scale.y /= 1.3;
      ossos.head.scale.y /= 1.3; ossos.head.scale.multiplyScalar(0.85);
      ossos.head.rotation.x += cabecaBaixa; // cabeça baixa: cansaço de quem espera
      obj.scale.setScalar(ESCALA); obj.position.y = 0.176 * 0.7 * ESCALA;
      obj.updateMatrixWorld(true);
    };
    return { obj, animar, atos: [], fase: 0 };
  };
  // toga lisa e túnica em cremes diferentes, sem faixa nem posto; cabelos variados
  const CREMES = ["#efe4c9", "#e8dcc0", "#f2e8d0", "#e3d6b8", "#ece0c4"], CABELOS = ["#2a1a10", "#5a3a22", "#8a8a88", "#1c1410", "#7a4a22", "#3a2a1a"];
  const roupa = (i) => ({ tunica: CREMES[i % CREMES.length], calca: CREMES[(i + 2) % CREMES.length], sapato: "#7a4e2a", gola: "#f4ecd8", cabelo: CABELOS[i % CABELOS.length], cinto: CREMES[i % CREMES.length] });
  const filaA = Array.from({ length: 9 }, (_, i) => personagem(`toga${i % 5}-${CABELOS[i % 6]}`, roupa(i), 0.5));
  const filaB = Array.from({ length: 6 }, (_, i) => personagem(`togb${i % 5}-${CABELOS[(i + 3) % 6]}`, roupa(i + 3), 0.5));
  const pai = filaB[0]; // o dono da casa, primeiro da fila diante do pórtico
  const filho = personagem("filho", { tunica: "#f3e5bf", calca: "#ecdcb4", sapato: "#6a4426", gola: "#f8f0dc", cabelo: "#1c1410", cinto: "#f3e5bf" }, 0);
  const ficar = (de, pos, olhar, anim = "idle") => ({ de, anim, pos, olhar });
  filaA.forEach((h, i) => { h.fase = hash(i * 7) * 3; h.atos = [ficar(0, slotA(i), 180)]; });
  filaA[4].atos = [ficar(0, slotA(4), 180), ficar(tAjusta, slotA(4), 180, "interact-right"), ficar(tC0 + 0.5, slotA(4), 180)]; // acerta a toga: gesto do corte de ação
  filaB.forEach((h, i) => { h.fase = hash(i * 11 + 3) * 3; h.atos = [ficar(0, slotB(i), 0)]; });
  filho.atos = [ficar(0, [PORTA_A, Z_FILHO], 0), ficar(tE2, slotB(6), 0)];
  // nitidez: o que fica em foco nos planos de profundidade rasa fica só na camada 1
  const nitido = (o) => o.traverse((n) => n.layers.set(1));
  nitido(filaA[0].obj); nitido(filho.obj);

  // palco 1: a moeda de ouro com o fogo da vizinha ao fundo (longe da rua, para não aparecer nela)
  const palco1 = new THREE.Group(); palco1.position.set(0, 0, 200); scene.add(palco1);
  caixa(16, 0.3, 16, "#24160f", 0, -0.15, -2, palco1); caixa(1.5, 0.7, 1.5, "#3a2a20", 0, 0.35, 0, palco1);
  const moeda = new THREE.Group(); moeda.position.set(0, 1.9, 0); moeda.rotation.y = -0.4; moeda.scale.setScalar(0.95); palco1.add(moeda);
  const matMoeda = new THREE.MeshPhongMaterial({ color: "#ffd23a", shininess: 150, specular: "#fff2b8", emissive: "#1a0e00" });
  { const a = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.1, 36), matMoeda); a.rotation.x = Math.PI / 2; moeda.add(a);
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.44, 0.13, 36), new THREE.MeshPhongMaterial({ color: "#f2b52a", shininess: 120, specular: "#ffe08a" })); b.rotation.x = Math.PI / 2; moeda.add(b);
    const c3 = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.16, 20), matMoeda); c3.rotation.x = Math.PI / 2; moeda.add(c3); }
  nitido(moeda);
  const chamas = Array.from({ length: 14 }, (_, i) => { const m = new THREE.Mesh(new THREE.ConeGeometry(0.5 + hash(i) * 0.4, 2.2 + hash(i + 2) * 1.6, 7), new THREE.MeshBasicMaterial({ color: i % 2 ? "#ffd60a" : "#ff6a1a" })); m.position.set((hash(i + 4) - 0.5) * 7, 1.1, -3.4 - hash(i + 6) * 2.6); palco1.add(m); return m; });
  for (const [x, w, h] of [[-4.2, 2.6, 3.2], [4.4, 2.2, 2.6]]) caixa(w, h, 1.6, "#1c120d", x, h / 2, -7.4, palco1);

  // palco 2: o mosaico romano coberto por água barrenta, visto de cima
  const palco2 = new THREE.Group(); palco2.position.set(0, 0, -200); scene.add(palco2);
  const mosaico = textura(1024, 1024, (p, W) => {
    const cores = ["#ece0c2", "#b4533a", "#1f1a17", "#d6a24a", "#7a8a6a"]; const n = 16, s = W / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const di = Math.max(Math.abs(i - 7.5), Math.abs(j - 7.5)), r = Math.hypot(i - 7.5, j - 7.5);
      const k = di > 6.4 ? 2 : di > 5.4 ? 1 : di > 4.4 ? ((i + j) % 2 ? 0 : 2) : r > 2.6 ? ((Math.floor(r) + (i + j) % 2) % 4 === 0 ? 3 : 0) : ((i + j) % 2 ? 1 : 3);
      p.fillStyle = cores[k]; p.fillRect(i * s, j * s, s, s); p.strokeStyle = "rgba(40,30,20,0.55)"; p.lineWidth = 3; p.strokeRect(i * s, j * s, s, s);
    }
  });
  const tapete = new THREE.Mesh(new THREE.PlaneGeometry(7, 7), new THREE.MeshLambertMaterial({ map: mosaico })); tapete.rotation.x = -Math.PI / 2; palco2.add(tapete);
  caixa(9, 0.3, 9, "#2a1f1a", 0, -0.2, 0, palco2);
  const aguas = Array.from({ length: 9 }, (_, i) => { const a = i * (Math.PI * 2 / 9) + 0.3, m = new THREE.Mesh(new THREE.CircleGeometry(1.6, 28), new THREE.MeshBasicMaterial({ color: i % 2 ? "#5e4128" : "#6e4d2e", transparent: true, opacity: 0.93, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.set(Math.cos(a) * 3.9, 0.04 + i * 0.002, Math.sin(a) * 3.9); m.scale.setScalar(0.001); palco2.add(m); return m; });

  // tela de saída: o 3D vai para o canvas 2D, onde ficam legenda, rodapé, selos e a fumaça
  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");

  const orb = (az, el, d, alvo, fov = 40) => { const a = rad(az), e = rad(el); return { pos: [alvo[0] + d * Math.cos(e) * Math.sin(a), alvo[1] + d * Math.sin(e), alvo[2] + d * Math.cos(e) * Math.cos(a)], alvo, fov }; };
  const entre = (a, b, k) => ({ pos: a.pos.map((v, n) => lerp(v, b.pos[n], k)), alvo: a.alvo.map((v, n) => lerp(v, b.alvo[n], k)), fov: lerp(a.fov, b.fov, k) });
  const PLANOS = [
    [0, { pos: [-1.0, 0.4, 5.0], alvo: [PORTA_A, 0.55, 3.0], fov: 34 }, { pos: [-1.1, 0.9, 4.6], alvo: [PORTA_A, 1.0, 2.8], fov: 36 }], // detalhe da barra da toga e das sandálias; a fila de pés ao fundo
    [tB0, { pos: [-1.2, 1.3, 12.5], alvo: [PORTA_A, 1.9, 2.0], fov: 42 }, { pos: [-1.3, 1.4, 6.8], alvo: [PORTA_A, 2.0, 1.4], fov: 42 }], // contra-plongée e dolly pelos rostos
    [tC0, orb(165, 26, 12.5, [PORTA_B, 2.3, 15.4]), orb(172, 18, 10, [PORTA_B, 2.3, 15.4])], // o pai de costas, pequeno, diante do pórtico (plongée)
    [tD0, orb(14, 6, 5.4, [0, 2.5, 200]), orb(6, 5, 4.6, [0, 2.5, 200])], // moeda
    [tD2, orb(0, 88, 15, [0, 0, -200]), orb(28, 88, 13, [0, 0, -200])], // mosaico visto de cima
    [tD3, orb(0, 2, 8, [PORTA_B, 2.8, 18], 55), orb(0, 2, 6.2, [PORTA_B, 2.8, 18], 55)], // por dentro, a porta pesada vem fechando
    [tE0, orb(186, 6, 4.4, [PORTA_A, 2.3, Z_FILHO]), orb(176, 4, 2.9, [PORTA_A, 2.3, Z_FILHO])], // push-in no rosto do filho
    [tE2, orb(200, 6, 5.0, [PORTA_B, 2.2, 7.8]), orb(192, 5, 3.6, [PORTA_B, 2.2, 7.8])], // o mesmo filho, de costas, na fila maior
    [tF0, { pos: [PORTA_A, 1.5, 5.8], alvo: [PORTA_A, 2.2, -8], fov: 42 }, { pos: [PORTA_A, 1.8, -1.4], alvo: [PORTA_A, 3.4, -6.5], fov: 44 }], // atravessa a soleira até o átrio
  ];
  const pose = (t) => {
    let i = 0; while (i + 1 < PLANOS.length && t >= PLANOS[i + 1][0]) i++;
    const [de, a, b] = PLANOS[i], ate = PLANOS[i + 1] ? PLANOS[i + 1][0] : DUR;
    return entre(a, b, suave(lim((t - de) / (ate - de))));
  };
  const enquadrar = (p) => {
    camera.fov = p.fov; camera.updateProjectionMatrix(); camera.position.set(...p.pos); camera.lookAt(...p.alvo); camera.updateMatrixWorld();
    const d = new THREE.Vector3(...p.pos).distanceTo(new THREE.Vector3(...p.alvo)), meia = Math.min(20, Math.max(8, d * 0.8));
    scene.fog.near = Math.max(34, d + 18); scene.fog.far = scene.fog.near + 90;
    const v0 = new THREE.Vector3(p.pos[0] - p.alvo[0], 0, p.pos[2] - p.alvo[2]).normalize().multiplyScalar(11);
    sol.target.position.set(p.alvo[0], 0, p.alvo[2]); sol.position.set(p.alvo[0] + v0.x + 5, 14, p.alvo[2] + v0.z);
    Object.assign(sol.shadow.camera, { left: -meia, right: meia, top: meia, bottom: -meia, near: 1, far: 70 }); sol.shadow.camera.updateProjectionMatrix();
  };

  const COR = (a, b, k) => new THREE.Color(a).lerp(new THREE.Color(b), k);
  const mundo = (t) => {
    const q = quem(t), palco = q === "Da" || q === "Db";
    mundoG.visible = !palco; palco1.visible = q === "Da"; palco2.visible = q === "Db";
    const k = 0.7 * suave(lim((t - IN(3)) / (IN(6) - IN(3)))); // o céu vai clareando
    sol.color.copy(COR("#6d83c4", "#ffc99a", k)); sol.intensity = lerp(0.9, 2.0, k);
    hemi.color.copy(COR("#4f63a8", "#d6dcff", k)); hemi.groundColor.copy(COR("#5a4a52", "#8a6a52", k)); hemi.intensity = lerp(0.85, 1.5, k);
    scene.fog.color.copy(COR("#2c3a66", "#efb995", k));
    atrioLuz.intensity = palco ? 0 : 26;
    if (palco) { scene.background = new THREE.Color(q === "Da" ? "#120804" : "#0d0b0a"); hemi.intensity = q === "Da" ? 0.35 : 0.9; sol.intensity = q === "Da" ? 0 : 1.2; sol.castShadow = false; } else { scene.background = ceu; sol.castShadow = true; }
    // pessoas
    filaA.forEach((h, i) => { h.obj.visible = q !== "F" && !(q === "E1" && i < 2); h.animar(t, h.atos, h.fase); });
    filaB.forEach((h) => { h.obj.visible = true; h.animar(t, h.atos, h.fase); });
    filho.obj.visible = q === "E1" || q === "E2"; filho.animar(t, filho.atos, filho.fase);
    // portas: a da casa dele abre devagar, rangendo; a do pórtico fecha nas últimas palavras do dinheiro
    const aberta = suave(lim((t - (tB0 - 0.3)) / 2.8));
    abrir(folhasA, lerp(14, 82, aberta), 1);
    derrame.material.opacity = 0.25 + 0.4 * aberta; derrame.visible = q === "A" || q === "B" || q === "E1";
    abrir(folhasB, lerp(100, 0, suave(lim((t - tFecha0) / (tFecha1 - tFecha0)))), -1);
    // fogo e moeda
    const flick = 0.8 + 0.2 * Math.sin(t * 23) + 0.12 * Math.sin(t * 41);
    focoLuz.intensity = q === "Da" ? 9 * flick : 0; matMoeda.emissive.setRGB(0.3 * flick, 0.15 * flick, 0.02);
    chamas.forEach((m, i) => { const s = 0.85 + 0.3 * Math.sin(t * (14 + i) + i * 2); m.scale.set(s, 0.8 + 0.5 * Math.sin(t * (10 + i) + i), s); });
    // água que invade o mosaico
    aguas.forEach((m, i) => { const kk = suave(lim((t - (tD2 + 0.08 + 0.05 * i)) / 1.0)); m.scale.setScalar(0.001 + 3.6 * kk); });
  };

  // HUD
  const escrever = (txt, x, y, px, cor, contorno = "#2a1404", grossura = 12) => {
    c.font = `900 ${px}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = grossura; c.strokeStyle = contorno; if (grossura > 0) c.strokeText(txt, x, y); c.fillStyle = cor; c.fillText(txt, x, y);
  };
  const retangulo = (x, y, w, h, r, cor, borda, lw = 8) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, r); c.fillStyle = cor; c.fill(); if (lw > 0) { c.lineWidth = lw; c.strokeStyle = borda; c.stroke(); } };
  const em = (x, y, k, giro, desenhar) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(Math.max(0.001, k), Math.max(0.001, k)); desenhar(); c.restore(); };
  const surge = (t, t0, d = 0.26) => voltar(lim((t - t0) / d));
  const projetar = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x * 0.5 + 0.5) * L, (-p.y * 0.5 + 0.5) * A]; };
  const selo = (x, y, txt, px, cor, corTexto, k, giro = 0) => em(x, y, k, giro, () => {
    c.font = `900 ${px}px Cena`; const w = c.measureText(txt).width + px * 1.0;
    retangulo(0, 0, w, px * 1.55, px * 0.4, cor, "#2a1404", Math.max(6, px * 0.1)); escrever(txt, 0, px * 0.05, px, corTexto, "#000", 0);
  });
  const palavras = tempos.cenas.flatMap((s) => s.palavras.map((p) => ({ ...p, fimCena: s.fim })));
  const legenda = (t, y) => {
    let atual = null; for (const p of palavras) if (t * 1000 >= p.start_ms) atual = p;
    if (atual && t * 1000 < atual.fimCena + 120) em(L / 2, y, 0.86 + 0.14 * surge(t, atual.start_ms / 1000, 0.14), 0, () => escrever(atual.text.replace(/[.,:?]+$/g, ""), 0, 0, 108, "#ffffff", "#2a1404", 22));
  };
  const rodape = () => escrever("RECONSTRUÇÃO · ROMA, CERCA DE 100 D.C.", L / 2, 1560, 38, "#fff3dc", "#2a1404", 9);
  const fumaca = (t, t0, x, y) => { // 2D: manchas macias que sobem
    for (let i = 0; i < 10; i++) { const k = ((t - t0 - i * 0.16) % 1.9) / 1.9; if (t < t0 + i * 0.16 || k < 0) continue; const r = 60 + 110 * k, a = 0.5 * (1 - k), cx = x + (hash(i) - 0.5) * 220, cy = y - 520 * k;
      const g = c.createRadialGradient(cx, cy, r * 0.1, cx, cy, r); g.addColorStop(0, `rgba(70,60,58,${a})`); g.addColorStop(1, "rgba(70,60,58,0)"); c.fillStyle = g; c.beginPath(); c.arc(cx, cy, r, 0, Math.PI * 2); c.fill(); }
  };
  const brilho = (x, y, r, a) => { c.save(); c.translate(x, y); c.fillStyle = `rgba(255,248,200,${a})`; c.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.18 : r, g = (i / 8) * Math.PI * 2; c.lineTo(Math.cos(g) * q, Math.sin(g) * q); } c.closePath(); c.fill(); c.restore(); };

  const hud = (t) => {
    const q = quem(t);
    if (q === "C" && t >= tPai) { const [x, y] = projetar(pai.obj.position.x, 1.9, pai.obj.position.z); selo(x, Math.max(260, y - 50), "SEU PAI", 56, "#e8c15a", "#2a1404", surge(t, tPai - 0.05)); }
    if (q === "Da") { const [x, y] = projetar(0, 3.2, 195.5); fumaca(t, tD0, x, y + 300); }
    if (q === "E2" && t >= tVoce - 0.1) { const [x, y] = projetar(filho.obj.position.x, 1.9, filho.obj.position.z); selo(x, Math.max(300, y - 50), "VOCÊ", 60, "#fff3dc", "#2a1404", surge(t, tVoce - 0.1)); }
    if (t >= tCartao) { // cartão final com o nome do canal
      const k = suave(lim((t - tCartao) / 0.45)); c.fillStyle = `rgba(30,18,10,${0.5 * k})`; c.fillRect(0, 0, L, A);
      em(L / 2, 760, surge(t, tCartao + 0.1, 0.4), 0, () => { retangulo(0, 0, 880, 330, 40, "#2a1608", "#e8c15a", 10); escrever("CENA E CONCEITO", 0, -60, 84, "#fff3dc", "#000", 0); escrever("VÍDEO COMPLETO NO CANAL", 0, 70, 50, "#e8c15a", "#000", 0); });
      for (let i = 0; i < 6; i++) brilho(L / 2 + (hash(i) - 0.5) * 880, 760 + (hash(i + 4) - 0.5) * 380, 20 + 30 * hash(i + 8), pulso(t, tCartao + 0.2 + hash(i + 2) * 0.8, 0.6));
    }
    if (t * 1000 < tempos.cenas[5].fim + 120) legenda(t, 1380);
    rodape();
  };

  window.renderFrame = (f) => {
    const t = f / FPS;
    mundo(t);
    enquadrar(pose(t));
    const q = quem(t), px = q === "A" ? 9 : q === "Da" ? 11 : q === "E1" ? 6 : 0;
    camera.layers.enableAll();
    if (px > 0) { // profundidade de campo rasa: o fundo borra e o foco fica só no que está na camada 1
      camera.layers.set(0); renderer.render(scene, camera);
      c.filter = `blur(${px}px)`; c.drawImage(renderer.domElement, -22, -39, L + 44, A + 78); c.filter = "none";
      const fundo = scene.background; scene.background = null; renderer.setClearColor(0x000000, 0);
      camera.layers.set(1); renderer.render(scene, camera); scene.background = fundo; camera.layers.enableAll();
      c.drawImage(renderer.domElement, 0, 0);
    } else { renderer.render(scene, camera); c.drawImage(renderer.domElement, 0, 0); }
    const v = c.createRadialGradient(L / 2, A / 2, 560, L / 2, A / 2, 1250); v.addColorStop(0, "rgba(10,8,20,0)"); v.addColorStop(1, "rgba(10,8,20,0.42)"); c.fillStyle = v; c.fillRect(0, 0, L, A);
    const corte = [tC0, tD0, tD2, tD3, tE0, tE2, tF0].find((q0) => t >= q0 && t < q0 + 0.1); // lampejo nos cortes secos
    if (corte !== undefined) { c.fillStyle = `rgba(255,255,255,${0.3 * (1 - (t - corte) / 0.1)})`; c.fillRect(0, 0, L, A); }
    hud(t);
    return tela.toDataURL("image/jpeg", 0.92);
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB, corte opcional]
  const ev = []; const som = (t, nome, db = -12, fim = null) => ev.push([+t.toFixed(3), nome, db, fim === null ? null : +fim.toFixed(3)]);
  som(0.2, "booms-and-bass/boom-hit-strong", -9); som(0.05, "whooshes/whoosh-slow-medium", -23, 3.3); // impacto sub-grave na primeira palavra e o vento frio
  for (const q of [0.9, 1.6, 2.3]) som(q, "foley/foley-fabric-touch", -19);
  som(tB0 - 0.25, "foley/foley-wood-slide", -9, tB0 + 2.7); // o ranger da porta que se abre
  for (const q of [tB0 + 0.4, tB0 + 1.9, tB0 + 3.4, tB0 + 5.0]) som(q, "foley/foley-fabric-touch", -21); // o murmúrio abafado de quem espera
  som(tAjusta, "foley/foley-fabric-slide", -14); som(tC0 - 0.03, "swipes/swipe-fast-firm", -14); // o corte de ação, na toga que se ajeita
  som(tC0, "booms-and-bass/bass-rumble-long", -17, tD0); // nota grave sustentada
  som(tPai - 0.05, "pops/pop-medium-in", -14);
  som(tD0 - 0.03, "swipes/swipe-fast-firm", -13); som(tD0, "whooshes/whoosh-fast-soft", -12, tD2);
  for (let q = tD0 + 0.1; q < tD2 - 0.1; q += 0.09 + 0.1 * hash(Math.floor(q * 10))) som(q, "foley/foley-paper-touch", -23 + 6 * hash(q * 37), q + 0.07); // estalo do fogo
  som(tD2 - 0.03, "swipes/swipe-fast-firm", -13); som(tD2, "everyday-props/props-splash", -11); som(tD2 + 0.1, "booms-and-bass/bass-rumble-medium", -13, tD3 - 0.02); // rugido da água, cortado seco
  // a partir de "E também não segura" não há som algum: o silêncio abrupto
  for (let q = tE0 + 0.1; q < tF0; q += 0.72) som(q, "foley/foley-wood-touch", -16, q + 0.2); // passos lentos, como um relógio
  som(tE2 - 0.03, "swipes/swipe-fast-firm", -13);
  som(tF0, "whooshes/whoosh-slow-medium", -16, tF0 + 2.5); for (const q of [tF0 + 0.3, tF0 + 1.0, tF0 + 1.7]) som(q, "foley/foley-wood-touch", -18, q + 0.25); // passos no mármore
  som(tCartao, "logo-stings/sting-warm-short", -10); som(tCartao + 0.25, "shimmers/shimmer-medium-sparkle", -15); som(tF0 + 1.8, "booms-and-bass/bass-sub-drop-long", -15, tCartao + 1.4);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.marcos = {};
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
