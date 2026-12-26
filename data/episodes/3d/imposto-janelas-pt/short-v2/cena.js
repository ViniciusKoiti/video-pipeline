// "Tijolo na janela" v2: Short de ~24 s, final seco em "fica" (storyboard.md, versão B). Base: renders/imposto-janelas/short-v1.
// Toda ação fica presa a uma palavra de tempos-final.json. window.renderFrame(f) não usa relógio.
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

const JANELAS = [[-2.1, 3.25], [-0.7, 3.25], [0.7, 3.25], [2.1, 3.25], [-2.1, 1.35], [-0.7, 1.35], [2.1, 1.35]];
const ALVO = 6; // janela de baixo, à direita (casa do morador)
const ALVO_VIZINHA = 3; // as vizinhas tapam uma de cima, que se vê do alto
const QUEDA = 0.22;

const mat = (cor, extra = {}) => new THREE.MeshLambertMaterial({ color: cor, ...extra });
function caixa(w, h, d, cor, x = 0, y = 0, z = 0, pai = null) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(cor));
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  if (pai) pai.add(m);
  return m;
}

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
}

async function iniciar() {
  const fonte = new FontFace("Cena", "url(./fonte.woff2)", { weight: "100 900" });
  document.fonts.add(await fonte.load());
  const tempos = await (await fetch("./tempos-final.json")).json();
  const DUR = tempos.total_ms / 1000;
  const IN = (n) => tempos.cenas[n - 1].inicio / 1000;
  const T = (n, palavra, k = 0) => {
    const achadas = tempos.cenas[n - 1].palavras.filter((p) => norm(p.text) === norm(palavra));
    if (!achadas[k]) throw new Error(`palavra ${palavra} (${k}) não existe na cena ${n}`);
    return achadas[k].start_ms / 1000;
  };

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
  scene.background = texCeu;
  scene.fog = new THREE.Fog("#cfe9f7", 34, 85);

  const camera = new THREE.PerspectiveCamera(40, L / A, 0.1, 300);
  const sol = new THREE.DirectionalLight("#fff6e6", 2.25);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
  sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  scene.add(sol, sol.target, new THREE.HemisphereLight("#ffffff", "#d3d8c6", 1.85));

  const chao = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), mat("#6fc23f"));
  chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; scene.add(chao);
  const trilha = (x, z, w, d) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat("#9a6a38"));
    m.rotation.x = -Math.PI / 2; m.position.set(x, 0.006 + hash(x * z) * 0.004, z); m.receiveShadow = true; scene.add(m); return m;
  };
  trilha(0.7, 17, 1.5, 30);

  const arvores = [];
  const arvore = (x, z, s, sai = false) => {
    const a = new THREE.Group();
    const tronco = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.2, 0.8, 6), mat("#5a3417"));
    tronco.position.y = 0.4; tronco.castShadow = true; a.add(tronco);
    [[1.0, 1.4, 1.35], [0.8, 1.2, 2.05], [0.55, 1.0, 2.7]].forEach(([r, h, y]) => {
      const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7), mat("#23700f", { flatShading: true }));
      c.position.y = y; c.castShadow = true; a.add(c);
    });
    achatar(a); a.position.set(x, 0, z); a.scale.setScalar(s); scene.add(a); arvores.push({ a, s, sai });
  };
  // as do quintal de trás (sai = true) dão lugar às vizinhas
  [[-6, -6], [-2.5, -8.5], [3, -7.5], [7, -5], [9, -10], [0.5, -13], [-6.5, -22], [6, -16], [8.5, 0.5], [11.5, 5]]
    .forEach(([x, z], i) => arvore(x, z, 0.85 + hash(i) * 0.55, true));
  [[-7.5, -1], [-9.5, -8], [-11, 3], [-5.8, 6.5], [-13, -4], [-8, -15], [-10, 11], [-9, -24], [-12, -33], [17, -2],
    [18, -13], [16.5, -24], [19, -33], [-3, -39], [4, -41], [11, -38], [15, 12], [-14, -17]]
    .forEach(([x, z], i) => arvore(x, z, 0.85 + hash(i + 40) * 0.55));
  [[-3.9, 2.4, 0.45], [-4.4, 1.4, 0.32], [3.9, 2.2, 0.4], [-3.2, 7, 0.3], [4.6, 6.4, 0.35]].forEach(([x, z, r]) => {
    const b = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 0), mat("#3d9a22", { flatShading: true }));
    b.position.set(x, r * 0.75, z); b.castShadow = true; scene.add(b);
  });
  [[-42, -74, 14], [6, -86, 18], [48, -70, 13], [-70, -34, 12], [72, -30, 15]].forEach(([x, z, r]) => {
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 0), mat("#4fa534", { flatShading: true }));
    m.position.set(x, -r * 0.35, z); m.scale.y = 0.62; scene.add(m);
  });

  // uma casa de sete janelas; devolve as peças separadas para a queda
  const casa = (corParede, corTelhado) => {
    const raiz = new THREE.Group(); const parte = () => { const o = new THREE.Group(); raiz.add(o); return o; };
    const base = parte(); caixa(6.4, 0.3, 4.4, "#8f9499", 0, 0.15, 0, base);
    const parede = parte();
    caixa(6, 4.3, 4, corParede, 0, 2.45, 0, parede); caixa(6.14, 0.14, 4.14, "#fff6e2", 0, 2.35, 0, parede);
    caixa(6.2, 0.2, 4.2, "#fff6e2", 0, 4.55, 0, parede);
    const telhado = parte();
    const perfil = new THREE.Shape([new THREE.Vector2(-2.4, 0), new THREE.Vector2(2.4, 0), new THREE.Vector2(0, 1.7)]);
    const geo = new THREE.ExtrudeGeometry(perfil, { depth: 6.5, bevelEnabled: false });
    geo.rotateY(Math.PI / 2); geo.translate(-3.25, 4.64, 0);
    const agua = new THREE.Mesh(geo, mat(corTelhado, { flatShading: true })); agua.castShadow = agua.receiveShadow = true; telhado.add(agua);
    const chamines = [-2.2, 2.2].map((x) => { const c = parte(); caixa(0.55, 1.5, 0.55, "#a9452f", x, 5.7, -0.2, c); caixa(0.7, 0.14, 0.7, "#6d2c1e", x, 6.5, -0.2, c); return c; });
    const porta = parte();
    caixa(1.15, 2.1, 0.1, "#fff6e2", 0.7, 1.35, 2.03, porta); caixa(0.9, 1.9, 0.1, "#6b3d18", 0.7, 1.25, 2.09, porta);
    caixa(0.12, 0.12, 0.1, "#f2c94c", 0.98, 1.25, 2.17, porta); caixa(1.4, 0.16, 0.55, "#b9bec3", 0.7, 0.38, 2.4, porta);
    const janelas = JANELAS.map(([x, y]) => {
      const j = parte(); j.position.set(x, y, 2.0);
      caixa(1.03, 1.35, 0.08, "#fffaf0", 0, 0, 0.03, j); caixa(0.85, 1.15, 0.05, "#6cc4ee", 0, 0, 0.07, j);
      caixa(0.05, 1.15, 0.02, "#fffaf0", 0, 0, 0.105, j); caixa(0.85, 0.05, 0.02, "#fffaf0", 0, 0, 0.105, j);
      caixa(1.15, 0.12, 0.22, "#d8cba9", 0, -0.72, 0.09, j); return j;
    });
    return { raiz, base, parede, telhado, chamines, porta, janelas };
  };
  const tijolada = (pai, indice) => { // 6 fiadas amarradas sobre a janela
    const [ax, ay] = JANELAS[indice]; const alt = 1.15 / 6; const lista = [];
    for (let f = 0; f < 6; f++) {
      let x = -0.425;
      for (const frac of f % 2 === 0 ? [0.5, 0.5] : [0.25, 0.5, 0.25]) {
        const w = 0.85 * frac, i = lista.length;
        const cor = ["#c4462c", "#b13c26", "#d25434"][Math.floor(hash(i + 3) * 3)];
        const peca = new THREE.Group();
        caixa(w, alt, 0.03, "#d9cdb6", 0, 0, -0.04, peca);
        const face = caixa(w - 0.022, alt - 0.022, 0.12, cor, 0, 0, 0, peca);
        peca.position.set(ax + x + w / 2, ay - 0.575 + alt * (f + 0.5), 2.17);
        pai.add(peca); lista.push({ peca, face, cor: new THREE.Color(cor), y: peca.position.y });
        x += w;
      }
    }
    return lista;
  };
  const cairTijolos = (lista, t, t0, passo) => lista.forEach((b, i) => {
    const ini = t0 + i * passo; const k = lim((t - ini) / QUEDA);
    b.peca.visible = t >= ini; b.peca.position.y = b.y + 2.6 * (1 - k * k);
    const bate = lim((t - ini - QUEDA) / 0.12);
    b.peca.scale.set(1 + 0.08 * Math.sin(Math.PI * bate), 1 - 0.14 * Math.sin(Math.PI * bate), 1);
  });

  // tempos das ações
  const tJanela0 = T(1, "sete") - 0.1, tJanelaPasso = 0.085;
  const tCinza = T(2, "imposto"), tSetima = T(2, "sétima"), tConta = T(2, "conta");
  const tNum0 = T(2, "janela") + 0.2, passoNum = (tSetima - tNum0) / 6; // 1 a 6 contam, a 7ª cai em "sétima"
  const tCor = T(3, "Tijolo"), tSeis = T(3, "seis");
  const tTij0 = tCor + 0.05, tTijFim = tSeis - 0.12;
  const passoTij = (tTijFim - tTij0 - QUEDA) / 14;
  const tVermelho = tSetima;
  const tRevela = T(4, "muita"), tCaiu = T(4, "igual") + 0.1, tQuase = T(4, "quase");
  const tVelho = T(5, "tijolo"), tHoje = T(5, "hoje"), tO = T(5, "o"), tCarimbo = T(5, "sai"), tCorte = T(5, "a");

  const minha = casa("#ecdcb8", "#2c5078"); scene.add(minha.raiz);
  // a casa já está de pé no quadro 0 (forma do Short, item 1): as quedas da v1 acabam antes do começo
  const quedas = [[minha.base, -0.12], [minha.parede, 0.08], [minha.telhado, 0.3], [minha.chamines[0], 0.52],
    [minha.chamines[1], 0.58], [minha.porta, 0.66]].map(([o, t0]) => ({ o, t0: t0 - 1.5, alto: 5.5, dur: 0.3 }));
  const meusTijolos = tijolada(minha.raiz, ALVO);
  const borda = new THREE.Group(); scene.add(borda);
  { const [ax, ay] = JANELAS[ALVO];
    for (const [w, h, x, y] of [[1.35, 0.1, 0, 0.75], [1.35, 0.1, 0, -0.84], [0.1, 1.66, -0.64, -0.045], [0.1, 1.66, 0.64, -0.045]]) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.06), new THREE.MeshBasicMaterial({ color: "#ffd60a" }));
      m.position.set(ax + x, ay + y, 2.24); borda.add(m);
    } }
  const musgo = Array.from({ length: 11 }, (_, i) => {
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.035 + hash(i) * 0.045, 0), mat("#48712a", { flatShading: true }));
    const [ax, ay] = JANELAS[ALVO];
    m.position.set(ax - 0.42 + hash(i + 5) * (i < 7 ? 0.5 : 0.85), ay - 0.55 + hash(i + 9) * (i < 7 ? 0.25 : 0.9), 2.24);
    scene.add(m); return m;
  });

  // as vizinhas: sete casas em duas colunas e quatro fiadas; quatro delas tapam uma janela
  const LUGARES = [[8.6, 0, true], [0, -9.5, true], [8.6, -9.5, false], [0, -19, false], [8.6, -19, true], [0, -28.5, true], [8.6, -28.5, false]];
  const CORES = [["#e6c9a8", "#8a3b2e"], ["#d9e0c4", "#4a5568"], ["#efd3c0", "#356b57"], ["#d6dce8", "#8a3b2e"], ["#ecdcb8", "#356b57"], ["#e6c9a8", "#2c5078"], ["#d9e0c4", "#8a3b2e"]];
  const vizinhas = LUGARES.map(([x, z, muda], i) => {
    const c = casa(...CORES[i]); achatar(c.raiz); c.raiz.position.set(x, 0, z); scene.add(c.raiz);
    let tijolos = null;
    if (muda) { // remendo ampliado para se ver do alto
      const [ax, ay] = JANELAS[ALVO_VIZINHA]; const fora = new THREE.Group(), dentro = new THREE.Group();
      fora.position.set(ax, ay, 0); fora.scale.set(1.5, 1.45, 1); dentro.position.set(-ax, -ay, 0.04); fora.add(dentro); c.raiz.add(fora);
      tijolos = tijolada(dentro, ALVO_VIZINHA);
    }
    return { c, x, z, muda, t0: tRevela + i * 0.09, tijolos };
  });
  const mudam = vizinhas.filter((v) => v.muda);
  mudam.forEach((v, i) => { v.tCai = tCaiu + i * 0.2; });
  const trilhas = [trilha(4.3, -14, 1.4, 38), trilha(4.3, 4.1, 12, 1.1), trilha(4.3, -5.4, 12, 1.1), trilha(4.3, -14.9, 12, 1.1), trilha(4.3, -24.4, 12, 1.1)];
  const contornos = [[0, 0], ...mudam.map((v) => [v.x, v.z])].map(([x, z]) => {
    const o = new THREE.Group(); o.position.set(x, 0, z);
    for (const [w, d, px, pz] of [[7.6, 0.28, 0, 3.0], [7.6, 0.28, 0, -2.75], [0.28, 6.0, -3.66, 0.12], [0.28, 6.0, 3.66, 0.12]]) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.16, d), new THREE.MeshBasicMaterial({ color: "#ffd60a" }));
      m.position.set(px, 0.1, pz); o.add(m);
    }
    scene.add(o); return o;
  });

  // personagens: o mascote e o cobrador (mesmo modelo CC0, outra roupa e chapéu)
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
    scene.add(obj);
    const mixer = new THREE.AnimationMixer(obj);
    const clipes = Object.fromEntries(gltf.animations.map((c) => [c.name, c]));
    const ossos = Object.fromEntries(["leg-left", "leg-right", "torso", "arm-left", "arm-right", "head"].map((n) => [n, obj.getObjectByName(n)]));
    const escalas = Object.fromEntries(Object.entries(ossos).map(([n, o]) => [n, o.scale.clone()]));
    const ESCALA = 1.75;
    // atos: {de, anim, pos|rota+ate, olhar}
    const animar = (t, atos) => {
      let a = atos[0]; for (const x of atos) if (t >= x.de) a = x;
      obj.visible = t >= atos[0].de && !a.fora;
      if (a.rota) {
        const k = lim((t - a.de) / (a.ate - a.de)); const [p, q] = a.rota;
        obj.position.set(lerp(p[0], q[0], k), 0, lerp(p[1], q[1], k)); obj.rotation.y = Math.atan2(q[0] - p[0], q[1] - p[1]);
      } else { obj.position.set(a.pos[0], 0, a.pos[1]); obj.rotation.y = rad(a.olhar); }
      mixer.stopAllAction();
      for (const [n, o] of Object.entries(ossos)) o.scale.copy(escalas[n]);
      const clipe = clipes[a.anim]; const acao = mixer.clipAction(clipe); acao.play();
      acao.time = Math.max(0, t - a.de) % clipe.duration; mixer.update(0);
      for (const n of ["leg-left", "leg-right"]) ossos[n].scale.y *= 1.7;
      ossos.torso.scale.y *= 1.3;
      for (const n of ["arm-left", "arm-right"]) ossos[n].scale.y /= 1.3;
      ossos.head.scale.y /= 1.3; ossos.head.scale.multiplyScalar(0.85);
      obj.scale.setScalar(ESCALA); obj.position.y = 0.176 * 0.7 * ESCALA;
      obj.updateMatrixWorld(true);
    };
    return { obj, ossos, animar };
  };
  const morador = await personagem("morador", { tunica: "#7a5232", calca: "#5b4a3a", sapato: "#2f2219", gola: "#e6dcc3", cabelo: "#c8693a", cinto: "#c2a26a" });
  const cobrador = await personagem("cobrador", { tunica: "#22345c", calca: "#232733", sapato: "#111111", gola: "#ffffff", cabelo: "#9a9a9a", cinto: "#d9a521" });
  const chapeu = new THREE.Group();
  { const aba = new THREE.Mesh(new THREE.CylinderGeometry(0.43, 0.43, 0.07, 10), mat("#17171c")); const copa = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.28, 0.3, 10), mat("#17171c"));
    copa.position.y = 0.17; const fita = new THREE.Mesh(new THREE.CylinderGeometry(0.285, 0.285, 0.07, 10), mat("#d9a521")); fita.position.y = 0.07; chapeu.add(aba, copa, fita); scene.add(chapeu); }

  const PORTA = [0.75, 3.35], COBRA = [-1.05, 4.15];
  const ATOS_MORADOR = [
    { de: T(1, "e") - 0.7, anim: "walk", rota: [[-3.4, 6.4], PORTA], ate: T(1, "precisa") },
    { de: T(1, "precisa"), anim: "idle", pos: PORTA, olhar: 125 },
    { de: tCinza, anim: "idle", pos: PORTA, olhar: -65 },
    { de: T(3, "Que"), anim: "emote-no", pos: PORTA, olhar: 5 },
    { de: tCor, anim: "holding-right", pos: PORTA, olhar: 15 },
    { de: T(3, "nela"), anim: "interact-right", pos: PORTA, olhar: 130 },
    { de: tSeis, anim: "emote-yes", pos: PORTA, olhar: 10 },
    { de: T(3, "sai"), anim: "idle", pos: PORTA, olhar: -55 },
    { de: IN(4), anim: "idle", pos: PORTA, olhar: 0 },
    { de: tVelho, anim: "idle", pos: PORTA, olhar: 100 },
  ];
  const ATOS_COBRADOR = [
    { de: tCinza - 0.55, anim: "sprint", rota: [[-5.4, 5.8], COBRA], ate: tCinza + 0.35 },
    { de: tCinza + 0.35, anim: "idle", pos: COBRA, olhar: 65 },
    { de: tSetima, anim: "interact-right", pos: COBRA, olhar: 80 },
    { de: tConta + 0.3, anim: "idle", pos: COBRA, olhar: 60 },
    { de: T(3, "sai"), anim: "interact-right", pos: COBRA, olhar: 75 },
    { de: T(3, "da"), anim: "emote-no", pos: COBRA, olhar: 15 },
    { de: T(3, "conta") + 0.2, anim: "walk", rota: [COBRA, [-6.2, 6.0]], ate: IN(4) + 0.9 },
    { de: IN(4) + 0.9, anim: "idle", pos: [-6.2, 6.0], olhar: 0, fora: true },
  ];
  const lista = new THREE.Group(); scene.add(lista);
  { const folha = new THREE.Group(); folha.name = "folha";
    caixa(0.62, 1.25, 0.03, "#fdf6df", 0, -0.625, 0, folha);
    for (let i = 0; i < 7; i++) caixa(0.42 - (i % 3) * 0.07, 0.035, 0.012, "#4a4036", -0.02, -0.18 - i * 0.14, 0.025, folha);
    lista.add(folha);
    const rolo = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.74, 8), mat("#e7d6a8")); rolo.rotation.z = Math.PI / 2; rolo.castShadow = true; lista.add(rolo); }
  const naMao = caixa(0.62, 0.3, 0.3, "#c4462c"); scene.add(naMao);

  // poeira dos impactos
  const POEIRAS = [{ t: tTijFim, p: [2.1, 0.7, 2.4], r: 0.9 },
    ...vizinhas.map((v) => ({ t: v.t0 + 0.3, p: [v.x, 0.3, v.z + 2.3], r: 3 }))];
  const particulas = POEIRAS.map((e, k) => Array.from({ length: 10 }, (_, i) => {
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({ color: "#fffaf0", transparent: true, depthWrite: false }));
    scene.add(m); return { m, e, n: k * 20 + i };
  }));

  // câmera: [tempo, azimute, elevação, distância, alvo]; dois tempos colados = corte seco
  const A1 = [8, 17, 18.5, [-0.1, 2.3, 1.5]];
  const CAMERA = [
    [0, 30, 27, 24, [0, 2.2, 1]],
    [T(1, "sete"), 22, 22, 22.5, [0, 2.4, 1]],
    [T(1, "uma"), 18, 20, 21, [0.2, 2.3, 1]],
    [T(1, "precisa"), 12, 12, 10.8, [1.45, 1.65, 2]],
    [IN(2), 11, 12, 10.4, [1.55, 1.65, 2]],
    [IN(2) + 0.55, 16, 22, 23, [-0.2, 2.4, 1]],
    [tCinza - 0.05, 14, 21, 22.5, [-0.2, 2.4, 1]],
    [tCinza + 0.2, 12, 19, 19.5, [-0.1, 2.3, 1.5]],
    [IN(3) - 0.01, ...A1],
    [IN(3), 15, 9, 8.6, [-0.1, 1.25, 3.6]],
    [tCor - 0.05, 12, 9, 8.1, [-0.05, 1.3, 3.6]],
    [tCor + 0.35, 12, 13, 10.4, [1.45, 1.7, 2]],
    [tSeis, 9, 12, 9.8, [1.55, 1.75, 2]],
    [T(3, "você"), 6, 13, 15.5, [0.2, 1.7, 2.5]],
    [IN(4), 4, 14, 16, [0.1, 1.7, 2.5]],
    [T(4, "igual"), 0, 41, 63, [4.3, 2.9, -12]],
    [IN(5), -4, 41, 64, [4.3, 2.9, -12]],
    [IN(5) + 1.0, -14, 21, 23.5, [0.3, 2.3, 1]],
    [tCorte - 0.02, -8, 19, 20, [0.6, 2.2, 1]],
    [tCorte, 19, 8, 7.0, [2.15, 1.4, 2]], // corte seco para a parede de tijolo em "a marca fica"
    [DUR, 21, 8, 6.3, [2.15, 1.4, 2]],
  ];

  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");
  const retangulo = (x, y, w, h, r, cor, borda, lw = 8) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, r); c.fillStyle = cor; c.fill(); c.lineWidth = lw; c.strokeStyle = borda; c.stroke(); };
  const escrever = (txt, x, y, px, cor, contorno = "#10151f", grossura = 12) => {
    c.font = `900 ${px}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = grossura; c.strokeStyle = contorno; if (grossura > 0) c.strokeText(txt, x, y); c.fillStyle = cor; c.fillText(txt, x, y);
  };
  const em = (x, y, k, giro, desenhar) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(Math.max(0.001, k), Math.max(0.001, k)); desenhar(); c.restore(); };
  const surge = (t, t0, d = 0.26) => voltar(lim((t - t0) / d));
  const projetar = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x * 0.5 + 0.5) * L, (-p.y * 0.5 + 0.5) * A]; };
  // legenda em blocos de até 3 palavras, com a palavra falada em amarelo (forma do Short, itens 5 e 6)
  const BLOCOS = [];
  for (const s of tempos.cenas) {
    let g = []; const solta = () => { if (g.length) BLOCOS.push(g); g = []; };
    for (const p of s.palavras) {
      if (g.length && (g.length === 3 || [...g, p].map((x) => x.text).join(" ").length > 20)) solta();
      g.push(p); if (/[.?!:,]$/.test(p.text)) solta();
    }
    solta();
  }
  const legenda = (t) => {
    let i = -1; BLOCOS.forEach((b, n) => { if (t >= b[0].start_ms / 1000 - 0.06) i = n; });
    if (i < 0) return; const b = BLOCOS[i];
    c.save(); c.font = "900 92px Cena"; c.textAlign = "left"; c.textBaseline = "middle"; c.lineJoin = "round";
    const txt = b.map((p) => p.text.replace(/[.,:;]+$/g, "").toUpperCase());
    const esp = c.measureText(" ").width, ws = txt.map((x) => c.measureText(x).width);
    const w = ws.reduce((a, q) => a + q, 0) + esp * (txt.length - 1);
    const s = Math.min(1, 860 / w), pop = 1 + 0.09 * Math.exp(-Math.max(0, t - b[0].start_ms / 1000 + 0.06) * 16);
    c.translate(500, 1290); c.scale(s * pop, s * pop);
    let atual = 0; b.forEach((p, n) => { if (t * 1000 >= p.start_ms) atual = n; });
    let x = -w / 2;
    txt.forEach((p, n) => { c.lineWidth = 18; c.strokeStyle = "#10151f"; c.strokeText(p, x, 0); c.fillStyle = n === atual ? "#ffd60a" : "#ffffff"; c.fillText(p, x, 0); x += ws[n] + esp; });
    c.restore();
  };

  const hud = (t) => {
    // contador, abaixo dos 288 px do topo (área segura): neutro, vermelho em "sétima", verde em "seis"
    const n = t >= tSeis ? 6 : 7;
    const vermelho = t >= tVermelho && t < tSeis, verde = t >= tSeis;
    const salto = 1 + 0.28 * pulso(t, tSeis, 0.35) + 0.18 * pulso(t, tVermelho, 0.3) + 0.14 * pulso(t, tConta, 0.3);
    const treme = vermelho && t >= tConta && t < tConta + 0.5 ? Math.sin(t * 80) * 9 : 0;
    em(L / 2 + treme, 365, salto, 0, () => {
      retangulo(0, 0, 520, 130, 50, vermelho ? "#e5382f" : verde ? "#2fb84a" : "#243042", vermelho ? "#4a0804" : verde ? "#0d2b16" : "#0b0f17");
      escrever(`JANELAS: ${n}`, 0, 5, 70, "#ffffff");
      if (vermelho) em(250, -52, surge(t, tVermelho, 0.22), 0, () => {
        c.beginPath(); c.arc(0, 0, 40, 0, Math.PI * 2); c.fillStyle = "#ffffff"; c.fill(); c.lineWidth = 6; c.strokeStyle = "#4a0804"; c.stroke();
        c.lineWidth = 11; c.lineCap = "round"; c.strokeStyle = "#e5382f"; c.beginPath(); c.moveTo(-16, -16); c.lineTo(16, 16); c.moveTo(16, -16); c.lineTo(-16, 16); c.stroke(); c.lineCap = "butt"; });
    });

    // cena 2: placa, X e numeração das janelas (a 7ª é a do morador e cai em "sétima")
    const tPlaca = T(2, "Inglaterra");
    if (t >= tPlaca && t < tCinza) {
      const k = lim((t - tPlaca) / 0.35); const y = lerp(-180, 580, voltar(k));
      em(L / 2, y, 1, Math.sin((t - tPlaca) * 9) * 5 * Math.exp(-(t - tPlaca) * 2.5), () => {
        retangulo(0, 0, 640, 200, 22, "#a8692f", "#4a2a0e", 12); escrever("INGLATERRA", 0, -42, 70, "#fff3d6", "#4a2a0e"); escrever("1766", 0, 46, 84, "#ffd60a", "#4a2a0e"); });
    }
    if (t >= tCinza && t < tCor + 0.35) {
      const quebra = lim((t - tCor) / 0.35);
      for (const [dir, giro] of [[-1, 45], [1, -45]]) {
        c.globalAlpha = 1 - quebra;
        em(L / 2 + dir * quebra * 320, 600 + quebra * quebra * 260, surge(t, tCinza), giro + dir * quebra * 70, () => retangulo(0, 0, 280, 56, 20, "#ff3b30", "#4a0804", 10));
        c.globalAlpha = 1;
      }
    }
    if (t >= tNum0 && t < IN(3)) {
      JANELAS.forEach(([x, y], i) => {
        const t0 = tNum0 + i * passoNum; if (t < t0) return;
        const setima = i === 6, [px, py] = projetar(x, y, 2.2);
        const k = surge(t, t0, 0.2) * (setima ? 1.3 : 1) * (1 + 0.25 * pulso(t, tConta, 0.35));
        em(px, py, k, 0, () => {
          retangulo(0, 0, 76, 76, 38, setima || t >= tConta ? "#ff3b30" : "#10151f", "#ffffff", 6); escrever(String(i + 1), 0, 3, 46, "#ffffff", "#000", 0); });
      });
    }
    // cena 3
    if (t >= tCor && t < T(3, "nela") + 0.45) em(L / 2, 660, surge(t, tCor), -4, () => escrever("TIJOLO", 0, 0, 190, "#ffd60a", "#2a1c00", 30));
    if (t >= tSeis && t < tSeis + 1.1) { const k = (t - tSeis) / 1.1; c.globalAlpha = 1 - k * k * k; escrever("−1", L / 2, 520 - 60 * k, 104, "#ff453a", "#3d0905", 16); c.globalAlpha = 1; }
    // cena 4
    if (t >= tQuase && t < IN(5)) em(L / 2, 540, surge(t, tQuase), -2, () => {
      escrever("QUASE 2/3 A MENOS", 0, 0, 74, "#ffd60a", "#2a1c00", 20); // cabe entre x=150 e 930 (área segura)
      retangulo(0, 88, 600, 68, 30, "#ffffff", "#10151f", 6); escrever("CASAS COM 7 JANELAS", 0, 91, 40, "#10151f", "#fff", 0); });
    // cena 5: "o imposto" traz a folha e o ano, "sai" carimba FIM, "a marca fica" corta para a parede
    if (t >= tO && t < tCorte) {
      em(L / 2, lerp(-180, 580, surge(t, tO, 0.3)), 1, Math.sin((t - tO) * 9) * 4 * Math.exp(-(t - tO) * 3), () => { retangulo(0, 0, 400, 150, 22, "#a8692f", "#4a2a0e", 12); escrever("1851", 0, 6, 104, "#ffd60a", "#4a2a0e"); });
      em(L / 2, 900, surge(t, tO), -3, () => {
        retangulo(0, 0, 520, 330, 18, "#fdf6df", "#4a4036", 8); escrever("IMPOSTO", 0, -88, 76, "#4a4036", "#000", 0);
        for (let i = 0; i < 3; i++) retangulo(0, -4 + i * 48, 380 - i * 50, 12, 6, "#a99d86", "#a99d86", 0.1);
      });
      if (t >= tCarimbo) em(L / 2 + 20, 940, 2.2 - 1.2 * lim((t - tCarimbo) / 0.16), -17, () => { c.lineWidth = 14; c.strokeStyle = "#d7261b"; c.strokeRect(-165, -82, 330, 164); escrever("FIM", 0, 6, 128, "#d7261b", "#000", 0); });
    }

    legenda(t);
  };

  window.renderFrame = (f) => {
    const t = f / FPS;
    for (const q of quedas) {
      const k = lim((t - q.t0) / q.dur), depois = lim((t - q.t0 - q.dur) / 0.2);
      q.o.visible = t >= q.t0; q.o.position.y = q.alto * (1 - k * k); q.o.scale.y = 1 - 0.07 * Math.sin(Math.PI * depois);
    }
    // as sete janelas já estão no quadro 0 e pulam uma a uma em "sete janelas"
    minha.janelas.forEach((j, i) => { j.visible = true; j.scale.setScalar(1 + 0.22 * pulso(t, tJanela0 + i * tJanelaPasso, 0.24)); });
    // a janela-alvo já começa em amarelo, pisca em "delas" e treme em "precisa sumir"
    const tDelas = T(1, "delas");
    borda.visible = t < IN(2) && (t < tDelas || (t - tDelas) % 0.34 < 0.22 || t >= T(1, "precisa"));
    const tremeJ = t >= T(1, "precisa") && t < IN(2) ? Math.sin(t * 70) * 0.045 : 0;
    minha.janelas[ALVO].position.x = JANELAS[ALVO][0] + tremeJ; borda.position.x = tremeJ;
    cairTijolos(meusTijolos, t, tTij0, passoTij);
    const velho = lim((t - tVelho) / 0.9);
    meusTijolos.forEach((b) => b.face.material.color.copy(b.cor).multiplyScalar(1 - 0.28 * velho));
    musgo.forEach((m, i) => { const k = lim((t - tVelho - 0.15 - i * 0.07) / 0.3); m.visible = k > 0; m.scale.set(1.3 * k, 0.75 * k, 0.2 * k); });

    for (const v of vizinhas) {
      const k = lim((t - v.t0) / 0.32); v.c.raiz.visible = t >= v.t0; v.c.raiz.position.y = 9 * (1 - k * k);
      v.c.raiz.scale.y = 1 - 0.08 * pulso(t, v.t0 + 0.32, 0.2);
      if (v.muda) cairTijolos(v.tijolos, t, v.tCai, 0.018);
    }
    const some = lim((t - tRevela + 0.1) / 0.25);
    arvores.forEach(({ a, s, sai }) => { if (sai) { a.visible = some < 1; a.scale.setScalar(Math.max(0.001, s * (1 - some))); } });
    trilhas.forEach((m) => { m.visible = t >= tRevela; });
    contornos.forEach((o, i) => { o.visible = t >= tQuase + i * 0.07 && t < IN(5) + 0.3; });

    morador.animar(t, ATOS_MORADOR); morador.obj.visible = t >= ATOS_MORADOR[0].de;
    cobrador.animar(t, ATOS_COBRADOR);
    cobrador.obj.visible = t >= ATOS_COBRADOR[0].de && t < IN(4) + 0.9;
    chapeu.visible = lista.visible = cobrador.obj.visible;
    const h = cobrador.ossos.head.getWorldPosition(new THREE.Vector3());
    chapeu.position.set(h.x, h.y + 0.6, h.z); chapeu.rotation.y = cobrador.obj.rotation.y;
    const abre = lim((t - tCinza - 0.4) / 0.4) * (1 - lim((t - T(3, "conta")) / 0.3));
    lista.visible = cobrador.obj.visible && abre > 0;
    lista.position.set(COBRA[0] + 0.62, 1.42, COBRA[1] + 0.2); lista.rotation.y = 0.2;
    lista.getObjectByName("folha").scale.y = Math.max(0.01, abre);
    naMao.visible = t >= tCor && t < T(3, "nela");
    naMao.scale.setScalar(0.75); naMao.position.set(PORTA[0] - 0.33, 0.86 + 0.18 * surge(t, tCor), PORTA[1] + 0.62); naMao.rotation.set(0, 0.35, 0.1);

    for (const grupo of particulas) for (const { m, e, n } of grupo) {
      const k = (t - e.t) / 0.55; m.visible = k >= 0 && k < 1; if (!m.visible) continue;
      const lado = hash(n) * 2 - 1;
      m.position.set(e.p[0] + lado * e.r * (0.55 + 0.6 * k), e.p[1] + hash(n + 1) * 0.9 * k, e.p[2] + hash(n + 2) * 0.8 * k);
      m.scale.setScalar((0.1 + hash(n + 3) * 0.14) * Math.min(1.6, e.r) * Math.sin(Math.PI * Math.min(1, 0.15 + k * 0.85)));
      m.material.opacity = 0.7 * (1 - k);
    }

    // câmera
    let i = CAMERA.findIndex((q) => q[0] > t); if (i < 0) i = CAMERA.length - 1;
    const a = CAMERA[Math.max(0, i - 1)], b = CAMERA[i];
    const k = a === b ? 1 : suave(lim((t - a[0]) / (b[0] - a[0])));
    const az = rad(lerp(a[1], b[1], k)), el = rad(lerp(a[2], b[2], k)), d = lerp(a[3], b[3], k);
    const alvo = new THREE.Vector3(...a[4]).lerp(new THREE.Vector3(...b[4]), k);
    const tremor = [tTijFim, tCinza + 0.05, tCarimbo].reduce((s, q) => s + (t >= q && t < q + 0.25 ? 0.07 * (1 - (t - q) / 0.25) : 0), 0) * Math.sin(t * 95);
    camera.position.set(alvo.x + d * Math.cos(el) * Math.sin(az), alvo.y + d * Math.sin(el) + tremor, alvo.z + d * Math.cos(el) * Math.cos(az));
    camera.lookAt(alvo.x, alvo.y + tremor, alvo.z); camera.updateMatrixWorld();
    scene.fog.near = Math.max(34, d + 14); scene.fog.far = scene.fog.near + 66;

    // sol: fixo, menos na passagem de tempo da cena 5 (uma volta pelo céu até "hoje")
    const giro = lim((t - IN(5)) / (tHoje - IN(5)));
    const ang = Math.atan2(6, 12) + suave(giro) * Math.PI * 2;
    const aberto = t >= tRevela && t < IN(5) + 0.8;
    const centro = aberto ? new THREE.Vector3(4, 0, -13) : new THREE.Vector3(0, 0, 0);
    const meia = aberto ? 28 : 15;
    sol.position.set(centro.x + 13.4 * Math.sin(ang), 12 - 5 * Math.sin(Math.PI * giro), centro.z + 13.4 * Math.cos(ang));
    sol.target.position.copy(centro);
    Object.assign(sol.shadow.camera, { left: -meia, right: meia, top: meia, bottom: -meia, near: 1, far: 80 }); sol.shadow.camera.updateProjectionMatrix();

    renderer.render(scene, camera);
    const cinza = lim((t - tCinza) / 0.2) * (1 - lim((t - tCor) / 0.35));
    c.filter = cinza > 0 ? `grayscale(${cinza}) brightness(${1 - 0.12 * cinza})` : "none";
    c.drawImage(renderer.domElement, 0, 0); c.filter = "none";
    // entardecer e noite passando
    const noite = t >= IN(5) && t < tHoje ? Math.pow(Math.sin(Math.PI * giro), 2) : 0;
    if (noite > 0) { c.fillStyle = `rgba(38, 28, 92, ${0.45 * noite})`; c.fillRect(0, 0, L, A); }
    hud(t);
    return tela.toDataURL("image/jpeg", 0.92);
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB]
  const ev = []; const som = (t, nome, db = -12) => ev.push([+t.toFixed(3), nome, db, null]); // [t, efeito, dB, fim]
  som(0.02, "impacts/impact-light-soft", -12);
  for (let i = 0; i < 7; i++) som(tJanela0 + i * tJanelaPasso, "pops/pop-small-in", -14);
  som(T(1, "delas"), "tones/tone-ding-mid", -17); som(T(1, "precisa"), "tones/tone-step-3", -17);
  som(T(2, "Inglaterra") + 0.18, "impacts/impact-light-firm", -11);
  som(tCinza - 0.4, "swipes/swipe-fast-soft", -14); som(tCinza + 0.02, "booms-and-bass/bass-sub-drop-short", -9);
  som(tCinza + 0.45, "foley/foley-paper-slide", -10);
  for (let i = 0; i < 6; i++) som(tNum0 + i * passoNum, "data/data-tick", -15);
  som(tSetima, "impacts/impact-light-firm", -10);
  som(tConta, "notifications/notification-error-soft", -12);
  som(tCor, "swipes/swipe-fast-firm", -12);
  for (let i = 0; i < 15; i += 2) som(tTij0 + i * passoTij + QUEDA, "impacts/impact-light-hard", -17);
  som(tTijFim, "impacts/impact-medium-hard", -9); som(tTijFim + 0.02, "appear-and-vanish/appear-poof", -14);
  som(tSeis, "money/money-coin-drop", -9);
  som(T(3, "da"), "notifications/notification-failure-fall", -16); som(T(3, "conta"), "foley/foley-paper-slide", -14);
  som(tRevela - 0.05, "whooshes/whoosh-medium-soft", -13);
  vizinhas.forEach((v) => som(v.t0 + 0.3, "impacts/impact-light-soft", -18));
  mudam.forEach((v) => som(v.tCai + 0.3, "impacts/impact-light-hard", -9));
  som(tQuase, "tones/tone-ding-high", -13);
  som(IN(5) + 0.05, "whooshes/whoosh-slow-soft", -11);
  som(tO, "impacts/impact-light-firm", -12);
  som(tCarimbo, "impacts/impact-medium-hard", -9);
  som(tCorte, "impacts/impact-light-soft", -14);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
