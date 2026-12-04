// "Duas filas" (storyboard.md, Short 1 de Roma em 3D). Rua de Roma ao amanhecer, bonecos low-poly de toga.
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
const DONO = 2; // quem, na fila da porta maior, é o dono da casa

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
  const tRico = T(1, "rico"), tPede = T(2, "pede"), tVolta = T(2, "volta"), tAmanha = T(2, "amanha");
  const tHomem = T(3, "homem"), tAlguem = T(3, "alguem"), tPoderoso = T(3, "poderoso");
  const tDinheiro = T(4, "dinheiro"), tFogo = T(4, "vizinha"), tTibre = T(4, "Tibre"), tFebre = T(4, "febre");
  const tDeixa = T(5, "deixa"), tGostar = T(5, "gostar");
  const tDuas = T(6, "duas"), tSua = T(6, "porta", 0), tOnde = T(6, "porta", 1);
  const tCartao = FIM(6) + 0.25, tFim = IN(7);
  const tSai1 = tVolta - 0.05, tSai2 = tVolta + 0.5;
  const tFecha = tDeixa - 0.1, tFechou = tGostar + 0.5;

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
  scene.background = textura(4, 512, (p) => {
    const g = p.createLinearGradient(0, 0, 0, 512);
    g.addColorStop(0, "#5b6fae"); g.addColorStop(0.3, "#b98fb0"); g.addColorStop(0.47, "#f5b48a"); g.addColorStop(1, "#ffd9a8"); p.fillStyle = g; p.fillRect(0, 0, 4, 512);
  });
  scene.fog = new THREE.Fog("#efb995", 34, 120);
  const camera = new THREE.PerspectiveCamera(40, L / A, 0.1, 400);
  const sol = new THREE.DirectionalLight("#ffc99a", 2.1);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  const hemi = new THREE.HemisphereLight("#d6dcff", "#8a6a52", 1.55);
  scene.add(sol, sol.target, hemi);
  const mundoG = new THREE.Group(); scene.add(mundoG);

  // chão e rua
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), mat("#b9a687")); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; mundoG.add(chao);
  const rua = new THREE.Mesh(new THREE.PlaneGeometry(13, 40), mat("#a79677")); rua.rotation.x = -Math.PI / 2; rua.position.set(0, 0.01, 9); rua.receiveShadow = true; mundoG.add(rua);
  { const g = new THREE.Group(); // lajes
    for (let i = 0; i < 90; i++) { const x = (hash(i) - 0.5) * 11.5, z = -1 + hash(i + 50) * 22; caixa(0.9 + hash(i + 9) * 0.7, 0.03, 0.7 + hash(i + 3) * 0.5, i % 2 ? "#9b8a6c" : "#b3a283", x, 0.03, z, g); }
    mundoG.add(achatar(g)); }

  // fachada romana: parede com porta aberta no meio, colunas, entablamento, telhado e o interior com luz do átrio
  const fachada = (x, z, w, h, pw, ph, parede, giro, nomeCor) => {
    const raiz = new THREE.Group(), g = new THREE.Group(), prof = 1.3;
    caixa((w - pw) / 2, h, prof, parede, -(w + pw) / 4, h / 2, -prof / 2, g); caixa((w - pw) / 2, h, prof, parede, (w + pw) / 4, h / 2, -prof / 2, g);
    caixa(pw + 0.02, h - ph, prof, parede, 0, ph + (h - ph) / 2, -prof / 2, g);
    caixa(w + 0.6, 0.35, prof + 0.7, "#e6d8bd", 0, h + 0.17, -prof / 2 + 0.2, g); caixa(w + 1.0, 0.3, prof + 1.3, "#b4533a", 0, h + 0.5, -prof / 2 + 0.3, g);
    for (const s of [-1, 1]) { cil(0.26, 0.3, h, "#eadfc6", s * (pw / 2 + 0.55), h / 2, 0.45, g, 14); caixa(0.7, 0.18, 0.7, "#d8c8a8", s * (pw / 2 + 0.55), h + 0.02, 0.45, g); caixa(0.7, 0.2, 0.7, "#d8c8a8", s * (pw / 2 + 0.55), 0.1, 0.45, g); }
    caixa(pw + 1.9, 0.18, 1.0, "#d8c8a8", 0, 0.09, 0.9, g); caixa(pw + 1.5, 0.18, 0.7, "#cdbb98", 0, 0.27, 0.8, g);
    for (const s of [-1, 1]) for (const k of [1, 2]) caixa(0.8, 1.0, 0.1, "#3a2a22", s * (pw / 2 + 2.0 * k + 0.6), h * 0.68, 0.02, g); // janelas altas
    caixa(pw + 0.4, 0.15, 6.2, "#3b2a20", 0, 0.05, -3.4, g); // piso interno
    for (const s of [-1, 1]) { caixa(0.1, ph + 0.4, 6, "#4a3628", s * (pw / 2 + 0.05), ph / 2, -3.4, g); cil(0.18, 0.2, ph - 0.2, "#e8dcc0", s * (pw / 2 - 0.55), ph / 2, -4.4, g, 10); }
    raiz.add(achatar(g));
    const luz = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), new THREE.MeshBasicMaterial({ map: textura(64, 128, (p, W, H) => { const q = p.createLinearGradient(0, 0, 0, H); q.addColorStop(0, "#ffd990"); q.addColorStop(1, "#ffb05a"); p.fillStyle = q; p.fillRect(0, 0, W, H); }), fog: false }));
    luz.position.set(0, ph / 2, -6.3); raiz.add(luz);
    raiz.position.set(x, 0, z); raiz.rotation.y = rad(giro); mundoG.add(raiz); raiz.userData.cor = nomeCor; return raiz;
  };
  fachada(PORTA_A, Z_A, 17, 6.0, 2.2, 3.5, "#d3b48a", 0, "A"); // a casa dele
  fachada(PORTA_B, Z_B, 17, 8.4, 3.6, 5.2, "#c99a72", 180, "B"); // a casa do mais poderoso, porta maior
  // prédios dos lados da rua
  { const g = new THREE.Group();
    for (const [x, z, alt, cor] of [[-9.2, 4, 5.2, "#cfa77a"], [-9.2, 9.3, 6.4, "#d9bf94"], [-9.2, 14.6, 5.6, "#c99472"], [9.2, 4.2, 6.2, "#d6b48a"], [9.2, 9.5, 5.4, "#c6906a"], [9.2, 14.8, 6.8, "#dcc49c"]]) {
      caixa(3.6, alt, 5.2, cor, x, alt / 2, z, g); caixa(4.0, 0.35, 5.6, "#b4533a", x, alt + 0.18, z, g);
      for (let k = 0; k < 3; k++) caixa(0.1, 0.9, 0.7, "#3a2a22", x - Math.sign(x) * 1.82, alt * 0.62, z - 1.4 + k * 1.4, g);
    }
    mundoG.add(achatar(g)); }

  // portas: duas folhas que giram
  const folha = (x, z, pw, ph, lado, sentido) => {
    const piv = new THREE.Group(); piv.position.set(x + lado * pw / 2, 0, z); mundoG.add(piv);
    const m = caixa(pw / 2, ph, 0.14, "#6a3f22", -lado * pw / 4, ph / 2, 0, piv); caixa(pw / 2 - 0.2, 0.1, 0.18, "#c0903c", -lado * pw / 4, ph * 0.62, 0, piv); return { piv, sentido };
  };
  const folhasA = [folha(PORTA_A, Z_A - 0.05, 2.2, 3.5, -1, 1), folha(PORTA_A, Z_A - 0.05, 2.2, 3.5, 1, -1)];
  const folhasB = [folha(PORTA_B, Z_B + 0.05, 3.6, 5.2, -1, -1), folha(PORTA_B, Z_B + 0.05, 3.6, 5.2, 1, 1)];
  const abrir = (fs, graus, sinal) => { for (const f of fs) f.piv.rotation.y = rad(graus) * f.sentido * sinal; };

  // personagens: Kenney Mini Characters (CC0) com a roupa de época aplicada por cor
  const loader = new GLTFLoader();
  const gltf = await loader.loadAsync("./chars/character-male-d.glb");
  const ESCALA = 1.75;
  const personagem = (nome, roupa) => {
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
    return { obj, animar, atos: [], fase: 0 };
  };
  // toga lisa e túnica em cremes diferentes, sem faixa nem posto; cabelos variados
  const CREMES = ["#efe4c9", "#e8dcc0", "#f2e8d0", "#e3d6b8", "#ece0c4"], CABELOS = ["#2a1a10", "#5a3a22", "#8a8a88", "#1c1410", "#7a4a22", "#3a2a1a"];
  const roupa = (i) => ({ tunica: CREMES[i % CREMES.length], calca: CREMES[(i + 2) % CREMES.length], sapato: "#5a3a22", gola: "#f4ecd8", cabelo: CABELOS[i % CABELOS.length], cinto: CREMES[i % CREMES.length] });
  const filaA = Array.from({ length: 9 }, (_, i) => personagem(`toga${i % 5}-${CABELOS[i % 6]}`, roupa(i)));
  const filaB = Array.from({ length: 6 }, (_, i) => personagem(`togb${i % 5}-${CABELOS[(i + 3) % 6]}`, roupa(i + 3)));
  const dono = filaB[DONO];

  // roteiro de movimento de cada homem
  const ficar = (de, pos, olhar) => ({ de, anim: "idle", pos, olhar });
  filaA.forEach((h, i) => {
    h.fase = hash(i * 7) * 3;
    if (i === 0) h.atos = [ficar(0, slotA(0), 180), { de: tSai1, anim: "walk", rota: [slotA(0), [-3.7, 2.5], [-5.0, 3.4], [-5.2, 11]], ate: tSai1 + 3.2 }, ficar(tSai1 + 3.2, [-5.2, 11], 0)];
    else if (i === 1) h.atos = [ficar(0, slotA(1), 180), { de: tSai1 + 0.1, anim: "walk", rota: [slotA(1), slotA(0)], ate: tSai1 + 0.75 }, ficar(tSai1 + 0.75, slotA(0), 180),
      { de: tSai2, anim: "walk", rota: [slotA(0), [-3.7, 2.5], [-5.0, 3.4], [-5.2, 11]], ate: tSai2 + 3.2 }, ficar(tSai2 + 3.2, [-5.2, 11], 0)];
    else h.atos = [ficar(0, slotA(i), 180), { de: tSai1 + 0.15 + 0.04 * i, anim: "walk", rota: [slotA(i), slotA(i - 1)], ate: tSai1 + 0.8 + 0.04 * i }, ficar(tSai1 + 0.8 + 0.04 * i, slotA(i - 1), 180),
      { de: tSai2 + 0.1 + 0.04 * i, anim: "walk", rota: [slotA(i - 1), slotA(i - 2)], ate: tSai2 + 0.75 + 0.04 * i }, ficar(tSai2 + 0.75 + 0.04 * i, slotA(i - 2), 180)];
  });
  filaB.forEach((h, i) => { h.fase = hash(i * 11 + 3) * 3; h.atos = [ficar(0, slotB(i), 0)]; });

  // a cestinha de quem sai com um presente
  const cesta = new THREE.Group(); cil(0.2, 0.15, 0.2, "#a8743a", 0, 0, 0, cesta, 10); caixa(0.46, 0.04, 0.04, "#7a4e24", 0, 0.16, 0, cesta); cil(0.04, 0.04, 0.08, "#e8c15a", 0.05, 0.13, 0.03, cesta, 8); mundoG.add(cesta);

  // três mini-cenas (cena 4): fogo, cheia do Tibre, janela quente; e o saco de moedas no centro
  const DIO = { fogo: [2.4, 6.4], tibre: [-2.4, 6.4], febre: [0, 12.4], saco: [0, 9.4] };
  const dioramas = new THREE.Group(); mundoG.add(dioramas);
  const base = (x, z) => { const g = new THREE.Group(); g.position.set(x, 0, z); cil(1.7, 1.85, 0.3, "#8f8577", 0, 0.15, 0, g, 28); cil(1.55, 1.55, 0.05, "#b9ad98", 0, 0.32, 0, g, 28); dioramas.add(g); return g; };
  const casinha = (g, x, z, s = 1, cor = "#d6bd94") => { const h = new THREE.Group(); caixa(1.2 * s, 0.95 * s, 1.0 * s, cor, 0, 0.8 * s, 0, h); const t = malha(new THREE.ConeGeometry(0.95 * s, 0.6 * s, 4), "#b4533a", 0, 1.55 * s, 0, h); t.rotation.y = Math.PI / 4; h.position.set(x, 0, z); g.add(h); return h; };
  const dFogo = base(...DIO.fogo), dTibre = base(...DIO.tibre), dFebre = base(...DIO.febre);
  casinha(dFogo, -0.6, 0.1); casinha(dFogo, 0.7, -0.5, 0.8, "#cfa77a");
  const chamas = Array.from({ length: 7 }, (_, i) => { const m = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.7, 6), new THREE.MeshBasicMaterial({ color: i % 2 ? "#ffd60a" : "#ff6a1a" })); m.position.set(-0.85 + (i % 4) * 0.34, 1.75 + (i > 3 ? 0.25 : 0), 0.1 + (i % 2) * 0.2); dFogo.add(m); return m; });
  casinha(dTibre, -0.7, -0.5, 0.9); casinha(dTibre, 0.8, 0.2, 0.8, "#cfa77a"); casinha(dTibre, -0.1, 0.8, 0.7, "#d9c9a6");
  const aguaMat = new THREE.MeshLambertMaterial({ color: "#3a7fc4", transparent: true, opacity: 0.78 });
  const agua = new THREE.Mesh(new THREE.BoxGeometry(2.9, 1, 2.9), aguaMat); agua.position.set(0, 0.34, 0); dTibre.add(agua);
  const casaF = casinha(dFebre, 0, 0, 1.15); casaF.rotation.y = Math.PI;
  const janela = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.5), new THREE.MeshBasicMaterial({ color: "#ffb347" })); janela.position.set(0, 1.0, 0.64); casaF.add(janela);
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.6), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: textura(128, 128, (p, W, H) => { const q = p.createRadialGradient(W / 2, H / 2, 4, W / 2, H / 2, W / 2); q.addColorStop(0, "rgba(255,150,60,0.9)"); q.addColorStop(1, "rgba(255,120,40,0)"); p.fillStyle = q; p.fillRect(0, 0, W, H); }) }));
  halo.position.set(0, 1.0, 0.7); casaF.add(halo);
  const brilhoChao = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3.2), halo.material.clone()); brilhoChao.rotation.x = -Math.PI / 2; brilhoChao.position.set(0, 0.4, -0.9); dFebre.add(brilhoChao);
  const saco = new THREE.Group(); saco.position.set(DIO.saco[0], 0, DIO.saco[1]); mundoG.add(saco);
  { const b = malha(new THREE.SphereGeometry(0.62, 14, 10), "#c79a5a", 0, 0.52, 0, saco, { flatShading: true }); b.scale.set(1.05, 0.86, 0.9);
    cil(0.19, 0.34, 0.34, "#c79a5a", 0, 1.1, 0, saco); cil(0.23, 0.23, 0.1, "#6a3a18", 0, 1.24, 0, saco); cil(0.34, 0.19, 0.24, "#b88a4c", 0, 1.38, 0, saco);
    for (const [x, z] of [[0.8, 0.5], [1.0, 0.1], [-0.85, 0.55]]) cil(0.22, 0.22, 0.07, "#ffc524", x, 0.04, z, saco, 20); }

  const faixa = (x, cor) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 15.4), new THREE.MeshBasicMaterial({ color: cor, transparent: true, opacity: 0, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.set(x, 0.05, 9); mundoG.add(m); return m; };
  const faixaA = faixa(PORTA_A, "#ffd21f"), faixaB = faixa(PORTA_B, "#4cc9f0");
  // tela de saída: o 3D vai para o canvas 2D, onde ficam legenda, rodapé, selos e pictogramas
  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");

  const P = (az, el, d, alvo, fov = 40) => ({ az, el, d, alvo, fov });
  const entre = (a, b, k) => P(lerp(a.az, b.az, k), lerp(a.el, b.el, k), lerp(a.d, b.d, k), a.alvo.map((v, n) => lerp(v, b.alvo[n], k)), lerp(a.fov, b.fov, k));
  const ALTO = P(180, 76, 30, [0, 0, 9]), ALTO2 = P(180, 70, 27, [0, 0, 9.6]);
  const FIM5 = P(180, 5, 6.8, [PORTA_B, 2.4, 16.6]);
  const PLANOS = [
    [0, P(180, 7, 11, [PORTA_B, 1.9, 14.2]), P(172, 9, 9, [PORTA_B, 2.0, 14.2])],
    [IN(2) - 0.12, P(38, 9, 6.2, [PORTA_A, 1.7, 2.8]), P(14, 24, 12.5, [PORTA_A, 1.6, 5.8])],
    [IN(3) - 0.15, P(160, 7, 6.0, [PORTA_B, 1.9, 12.7]), P(172, 14, 8, [PORTA_B, 1.8, 12.5])],
    [tAlguem - 0.1, P(172, 14, 8, [PORTA_B, 1.8, 12.5]), P(180, 75, 24, [0, 0, 9])],
    [IN(4) - 0.1, P(180, 66, 25, [0, 0, 9.6]), P(180, 62, 21.5, [0, 0, 9.6])],
    [IN(5) - 0.1, P(180, 6, 9.5, [PORTA_B, 2.3, 16.3]), FIM5],
    [IN(6) - 0.1, FIM5, ALTO],
    [IN(6) + 2.2, ALTO, ALTO2],
    [tCartao - 0.2, ALTO2, P(180, 60, 36, [0, 0, 9])],
  ];
  const pose = (t) => {
    let i = 0; while (i + 1 < PLANOS.length && t >= PLANOS[i + 1][0]) i++;
    const [de, a, b] = PLANOS[i], ate = PLANOS[i + 1] ? PLANOS[i + 1][0] : DUR;
    return entre(a, b, suave(lim((t - de) / (ate - de))));
  };
  const enquadrar = (p) => {
    const az = rad(p.az), el = rad(p.el), alvo = new THREE.Vector3(...p.alvo);
    camera.fov = p.fov; camera.updateProjectionMatrix();
    camera.position.set(alvo.x + p.d * Math.cos(el) * Math.sin(az), alvo.y + p.d * Math.sin(el), alvo.z + p.d * Math.cos(el) * Math.cos(az));
    camera.lookAt(alvo.x, alvo.y, alvo.z); camera.updateMatrixWorld();
    scene.fog.near = Math.max(34, p.d + 18); scene.fog.far = scene.fog.near + 90;
    const meia = Math.min(20, Math.max(8, p.d * 0.8));
    sol.target.position.set(alvo.x, 0, alvo.z); sol.position.set(alvo.x + 9, 14, alvo.z + 10);
    Object.assign(sol.shadow.camera, { left: -meia, right: meia, top: meia, bottom: -meia, near: 1, far: 70 }); sol.shadow.camera.updateProjectionMatrix();
  };

  const emS1 = (t) => t < IN(2) - 0.12, emS2 = (t) => t >= IN(2) - 0.12 && t < IN(3) - 0.15;
  const emS4 = (t) => t >= IN(4) - 0.1 && t < IN(5) - 0.1;
  const mundo = (t) => {
    const s4 = emS4(t);
    filaA.forEach((h) => { h.obj.visible = !s4 && !emS1(t); });
    filaB.forEach((h) => { h.obj.visible = !s4 && !emS2(t); });
    dioramas.visible = saco.visible = s4;
    filaA.forEach((h) => h.animar(t, h.atos, h.fase)); filaB.forEach((h) => h.animar(t, h.atos, h.fase));
    const ligar = (t0) => 0.55 * suave(lim((t - t0) / 0.4));
    faixaA.material.opacity = t >= tDuas - 0.1 && t < tCartao ? ligar(tDuas - 0.1) * (0.55 + 0.45 * Math.sin(Math.max(0, t - tSua) * 7) * (t >= tSua && t < tOnde ? 1 : 0)) : 0;
    faixaB.material.opacity = t >= tDuas - 0.1 && t < tCartao ? ligar(tDuas - 0.1) * (0.55 + 0.45 * Math.sin(Math.max(0, t - tOnde) * 7) * (t >= tOnde ? 1 : 0)) : 0;
    // porta menor sempre aberta; a maior fecha na cara dele (cena 5)
    abrir(folhasA, 82, 1);
    const fecha = suave(lim((t - tFecha) / (tFechou - tFecha)));
    abrir(folhasB, lerp(104, 0, fecha), 1);
    // cestinha
    const quem = [[filaA[0], tSai1], [filaA[1], tSai2]].find(([h, t0]) => t >= t0 + 0.2 && t < t0 + 3.2);
    cesta.visible = !!quem && !s4;
    if (quem) { const o = quem[0].obj; cesta.position.set(o.position.x + Math.cos(o.rotation.y) * 0.42 + Math.sin(o.rotation.y) * 0.25, 1.35, o.position.z - Math.sin(o.rotation.y) * 0.42 + Math.cos(o.rotation.y) * 0.25); }
    // dioramas: cada uma pulsa na sua palavra
    const pop = (t0) => 1 + 0.12 * pulso(t, t0, 0.5);
    dFogo.scale.setScalar(pop(tFogo)); dTibre.scale.setScalar(pop(tTibre)); dFebre.scale.setScalar(pop(tFebre));
    chamas.forEach((m, i) => { const k = lim((t - (tFogo - 0.35 + i * 0.05)) / 0.3); m.scale.set(k, k * (1 + 0.35 * Math.sin(t * 18 + i * 2)), k); m.visible = k > 0.01; });
    const sobe = suave(lim((t - (tTibre - 0.4)) / 1.7)); agua.scale.y = 0.1 + 1.0 * sobe; agua.position.y = 0.34 + agua.scale.y * 0.5;
    const bat = 0.55 + 0.45 * Math.sin((t - tFebre) * 9); const q = t >= tFebre - 0.2 ? bat : 0.25;
    janela.material.color.set(new THREE.Color("#ff9a2e").lerp(new THREE.Color("#fff0b0"), q)); halo.material.opacity = 0.35 + 0.6 * q; halo.scale.setScalar(0.9 + 0.35 * q); brilhoChao.material.opacity = 0.2 + 0.7 * q;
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
  const seta = (x, y, t, t0) => { // marca o dono da casa
    const k = surge(t, t0, 0.3), salto = 14 * Math.sin(t * 9);
    em(x, y - 30 + salto, k, 0, () => { c.beginPath(); c.moveTo(-34, -46); c.lineTo(34, -46); c.lineTo(0, 12); c.closePath(); c.fillStyle = "#ffd21f"; c.fill(); c.lineWidth = 9; c.strokeStyle = "#2a1404"; c.lineJoin = "round"; c.stroke(); });
  };
  const picto = (x, y, tipo, k) => em(x, y, k, 0, () => {
    c.beginPath(); c.arc(0, 0, 54, 0, Math.PI * 2); c.fillStyle = "#fff3dc"; c.fill(); c.lineWidth = 8; c.strokeStyle = "#2a1404"; c.stroke();
    c.lineWidth = 6; c.strokeStyle = "#2a1404"; c.fillStyle = "#e9b23a";
    if (tipo === 0) { // moeda
      c.beginPath(); c.arc(0, 0, 30, 0, Math.PI * 2); c.fill(); c.stroke(); c.beginPath(); c.arc(0, 0, 17, 0, Math.PI * 2); c.stroke();
    } else if (tipo === 1) { // mão aberta: o favor
      c.fillStyle = "#e0a070"; c.beginPath(); c.roundRect(-20, -2, 40, 34, 10); c.fill(); c.stroke();
      for (const [dx, dy, h] of [[-20, -26, 36], [-7, -34, 44], [7, -34, 44], [20, -26, 36]]) { c.beginPath(); c.roundRect(dx - 6, dy, 12, h, 6); c.fill(); c.stroke(); }
    } else { // convite: envelope
      c.fillStyle = "#f6e6b8"; c.beginPath(); c.roundRect(-32, -22, 64, 44, 6); c.fill(); c.stroke(); c.beginPath(); c.moveTo(-32, -22); c.lineTo(0, 4); c.lineTo(32, -22); c.stroke();
    }
  });
  const fumaca = (t, t0, x, y) => { // 2D: manchas macias que sobem
    for (let i = 0; i < 9; i++) { const k = (t - t0 - i * 0.18) % 1.8 / 1.8; if (t < t0 + i * 0.18 || k < 0) continue; const r = 40 + 80 * k, a = 0.5 * (1 - k);
      const g = c.createRadialGradient(x + (hash(i) - 0.5) * 70, y - 200 * k, r * 0.1, x + (hash(i) - 0.5) * 70, y - 200 * k, r); g.addColorStop(0, `rgba(60,55,55,${a})`); g.addColorStop(1, "rgba(60,55,55,0)"); c.fillStyle = g; c.beginPath(); c.arc(x + (hash(i) - 0.5) * 70, y - 200 * k, r, 0, Math.PI * 2); c.fill(); }
  };
  const brilho = (x, y, r, a) => { c.save(); c.translate(x, y); c.fillStyle = `rgba(255,248,200,${a})`; c.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.18 : r, g = (i / 8) * Math.PI * 2; c.lineTo(Math.cos(g) * q, Math.sin(g) * q); } c.closePath(); c.fill(); c.restore(); };
  const cabeca = (h, dy = 2.0) => [h.obj.position.x, dy, h.obj.position.z];

  const hud = (t) => {
    if (t < IN(2) - 0.12) seta(...projetar(...cabeca(dono)), t, tRico);
    if (emS2(t) && t >= tPede) {
      filaA.forEach((h, i) => { const ap = tPede + i * 0.1; if (t < ap || t >= tSai1 + 0.7 + (i < 2 ? 0 : 99)) return; if (i < 2 && t >= (i === 0 ? tSai1 : tSai2) + 0.1) return;
        const [x, y] = projetar(...cabeca(h, 2.55)); picto(x, y, i % 3, surge(t, ap)); });
    }
    if (t >= IN(3) - 0.15 && t < tAlguem + 0.4) seta(...projetar(...cabeca(dono)), t, tHomem);
    if (t >= tAlguem && t < IN(4) - 0.1) { const [x, y] = projetar(PORTA_B, 5.6, Z_B); selo(L / 2, Math.min(A * 0.55, Math.max(300, y - 30)), "MAIS PODEROSO", 60, "#e8c15a", "#2a1404", surge(t, tPoderoso - 0.1), -2); }
    if (emS4(t)) {
      const rot = [[tFogo, DIO.fogo, "FOGO NA VIZINHA", -150], [tTibre, DIO.tibre, "TIBRE SOBE", -150], [tFebre, DIO.febre, "FEBRE", -170]];
      for (const [t0, [dx, dz], txt, dy] of rot) if (t >= t0 - 0.1) { const [x, y] = projetar(dx, 0.2, dz); selo(Math.min(900, Math.max(180, x)), y + dy, txt, 48, "#fff3dc", "#2a1404", surge(t, t0 - 0.1)); }
      { const [x, y] = projetar(DIO.saco[0], 1.6, DIO.saco[1]); if (t >= tDinheiro) selo(x, y - 110, "SEU DINHEIRO", 48, "#ffd21f", "#2a1404", surge(t, tDinheiro)); }
      { const [x, y] = projetar(DIO.fogo[0], 2.6, DIO.fogo[1]); fumaca(t, tFogo - 0.2, x, y); }
    }
    if (t >= IN(5) - 0.1 && t < IN(6) - 0.1 && t >= tDeixa - 0.1) { const [x, y] = projetar(PORTA_B, 4.2, Z_B); selo(x, y - 20, "FECHADA", 64, "#d9d2c0", "#2a1404", surge(t, tFechou - 0.1), 3); }
    if (t >= IN(6) && t < tCartao) {
      const [xa, ya] = projetar(PORTA_A + 0.9, 0.1, 5.5), [xb, yb] = projetar(PORTA_B - 0.9, 0.1, 14.5);
      if (t >= tSua - 0.1) selo(Math.min(900, Math.max(180, xa)), Math.min(1180, ya), "ESPERAM EM SUA PORTA", 46, "#fff3dc", "#2a1404", surge(t, tSua - 0.1), -2);
      if (t >= tOnde - 0.1) selo(Math.min(900, Math.max(180, xb)), yb, "VOCÊ ESPERA NA DELE", 46, "#e8c15a", "#2a1404", surge(t, tOnde - 0.1), 2);
    }
    if (t >= tCartao) { // cartão final com o nome do canal
      const k = suave(lim((t - tCartao) / 0.45)); c.fillStyle = `rgba(30,18,10,${0.55 * k})`; c.fillRect(0, 0, L, A);
      em(L / 2, 760, surge(t, tCartao + 0.1, 0.4), 0, () => { retangulo(0, 0, 880, 330, 40, "#2a1608", "#e8c15a", 10); escrever("CENA E CONCEITO", 0, -60, 84, "#fff3dc", "#000", 0); escrever("VÍDEO COMPLETO NO CANAL", 0, 70, 50, "#e8c15a", "#000", 0); });
      for (let i = 0; i < 6; i++) brilho(L / 2 + (hash(i) - 0.5) * 880, 760 + (hash(i + 4) - 0.5) * 380, 20 + 30 * hash(i + 8), pulso(t, tCartao + 0.2 + hash(i + 2) * 0.8, 0.6));
    }
    if (t < tCartao) { legenda(t, 1380); rodape(); }
    else if (t * 1000 < tempos.cenas[6].fim + 120) { legenda(t, 1380); rodape(); } else rodape();
  };

  window.renderFrame = (f) => {
    const t = f / FPS;
    mundo(t);
    enquadrar(pose(t));
    const cinza = lim((t - tDeixa) / 1.0) * (1 - lim((t - (IN(6) + 0.2)) / 1.0));
    renderer.render(scene, camera);
    c.filter = cinza > 0 ? `grayscale(${0.92 * cinza}) brightness(${1 - 0.15 * cinza})` : "none"; c.drawImage(renderer.domElement, 0, 0); c.filter = "none";
    const v = c.createRadialGradient(L / 2, A / 2, 560, L / 2, A / 2, 1250); v.addColorStop(0, "rgba(40,16,0,0)"); v.addColorStop(1, `rgba(40,16,0,${0.32 + 0.2 * cinza})`); c.fillStyle = v; c.fillRect(0, 0, L, A);
    hud(t);
    return tela.toDataURL("image/jpeg", 0.92);
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB, corte opcional]
  const ev = []; const som = (t, nome, db = -12, fim = null) => ev.push([+t.toFixed(3), nome, db, fim === null ? null : +fim.toFixed(3)]);
  som(0.04, "cinematic-hits/cinematic-metal-big", -10, 1.6); for (const q of [0.2, 0.62, 1.05, 1.5, 1.95, 2.4]) som(q, "foley/foley-fabric-touch", -17);
  som(tRico - 0.03, "pops/pop-medium-in", -13);
  som(IN(2) - 0.14, "whooshes/whoosh-medium-soft", -14);
  for (let i = 0; i < 7; i++) som(tPede + i * 0.1, "pops/pop-small-bubble", -17);
  som(tSai1 + 0.05, "money/money-coin-drop", -13); som(tSai2 + 0.05, "money/money-coin-drop", -13); som(tSai1, "foley/foley-fabric-slide", -16); som(tSai2, "foley/foley-fabric-slide", -16);
  som(IN(3) - 0.17, "swipes/swipe-fast-firm", -13); som(tHomem - 0.03, "pops/pop-medium-in", -13);
  som(tPoderoso - 0.12, "booms-and-bass/boom-hit-soft", -10); som(tPoderoso - 0.1, "cinematic-hits/cinematic-metal-big", -15, tPoderoso + 1.2);
  som(IN(4) - 0.12, "swipes/swipe-fast-firm", -13); som(tDinheiro, "pops/pop-medium-in", -14);
  som(tFogo - 0.1, "whooshes/whoosh-fast-soft", -11); som(tFogo, "booms-and-bass/bass-rumble-short", -12);
  som(tTibre - 0.1, "everyday-props/props-splash", -11); som(tTibre + 0.3, "whooshes/whoosh-slow-medium", -16);
  som(tFebre, "booms-and-bass/boom-hit-soft", -14); som(tFebre + 0.45, "booms-and-bass/boom-hit-soft", -14);
  som(IN(5) - 0.12, "swipes/swipe-fast-firm", -14);
  som(tFecha, "mechanical/mechanical-slider-heavy", -9, tFechou); som(tFechou - 0.05, "cinematic-hits/cinematic-slam-big", -7, tFechou + 1.4); som(tFechou, "booms-and-bass/bass-sub-drop-short", -12);
  som(IN(6) - 0.12, "swipes/swipe-fast-firm", -13); som(tDuas, "pops/pop-medium-in", -14);
  som(tSua - 0.1, "pops/pop-medium-in", -13); som(tOnde - 0.1, "pops/pop-medium-in", -13);
  som(tCartao, "logo-stings/sting-warm-short", -10); som(tCartao + 0.3, "shimmers/shimmer-medium-sparkle", -15);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.marcos = {};
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
