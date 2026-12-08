// Protótipo de 8 s "imposto das janelas" no estilo low-poly com contador (referência de formato, nada copiado).
// window.renderFrame(f) desenha o quadro f sem relógio: o mesmo quadro sai sempre igual.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const L = 1080, A = 1920, FPS = 30;
const rad = (g) => (g * Math.PI) / 180;
const lim = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, k) => a + (b - a) * k;
const suave = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const voltar = (k) => 1 + 2.70158 * Math.pow(k - 1, 3) + 1.70158 * Math.pow(k - 1, 2); // passa do ponto e volta
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const JANELAS = [[-2.1, 3.25], [-0.7, 3.25], [0.7, 3.25], [2.1, 3.25], [-2.1, 1.35], [-0.7, 1.35], [2.1, 1.35]];
const ALVO = 6; // a janela de baixo, à direita
const T_JANELA = 1.0, PASSO_JANELA = 0.18;
const T_TIJOLO = 3.5, PASSO_TIJOLO = 0.085, QUEDA_TIJOLO = 0.22;
const T_CONTA = 5.0; // o contador cai de 7 para 6

// tempo, azimute, elevação, distância, alvo
const CAMERA = [
  [0.0, 30, 29, 25, [0, 2.0, 1]],
  [2.2, 20, 23, 22.5, [0, 2.5, 1]],
  [3.5, 12, 13, 10.2, [1.55, 1.7, 2]],
  [5.6, 7, 12, 9.6, [1.65, 1.75, 2]],
  [7.0, -16, 20, 22, [0, 2.4, 1]],
  [8.0, -20, 21, 23, [0, 2.4, 1]],
];

const mat = (cor, extra = {}) => new THREE.MeshLambertMaterial({ color: cor, ...extra });
function caixa(w, h, d, cor, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(cor));
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  return m;
}

async function iniciar() {
  const fonte = new FontFace("Cena", "url(./fonte.woff2)", { weight: "100 900" });
  document.fonts.add(await fonte.load());

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(L, A);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const ceu = document.createElement("canvas"); ceu.width = 4; ceu.height = 512;
  const g = ceu.getContext("2d"); const grad = g.createLinearGradient(0, 0, 0, 512);
  grad.addColorStop(0, "#3f8fe8"); grad.addColorStop(0.4, "#bfe3ff"); grad.addColorStop(1, "#d9f0ff");
  g.fillStyle = grad; g.fillRect(0, 0, 4, 512);
  const texCeu = new THREE.CanvasTexture(ceu); texCeu.colorSpace = THREE.SRGBColorSpace;
  scene.background = texCeu;
  scene.fog = new THREE.Fog("#cfe9f7", 34, 85);

  const camera = new THREE.PerspectiveCamera(40, L / A, 0.1, 200);
  const sol = new THREE.DirectionalLight("#fff6e6", 2.25);
  sol.position.set(6, 12, 12); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, near: 1, far: 50 });
  sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  scene.add(sol, new THREE.HemisphereLight("#ffffff", "#d3d8c6", 1.85));

  // chão, caminho, árvores, arbustos e morros
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(260, 260), mat("#6fc23f"));
  chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; scene.add(chao);
  const trilha = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 30), mat("#9a6a38"));
  trilha.rotation.x = -Math.PI / 2; trilha.position.set(0.7, 0.006, 17); trilha.receiveShadow = true; scene.add(trilha);

  const arvore = (x, z, s) => {
    const a = new THREE.Group();
    const tronco = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.2, 0.8, 6), mat("#5a3417"));
    tronco.position.y = 0.4; tronco.castShadow = true; a.add(tronco);
    [[1.0, 1.4, 1.35], [0.8, 1.2, 2.05], [0.55, 1.0, 2.7]].forEach(([r, h, y]) => {
      const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7), mat("#23700f", { flatShading: true }));
      c.position.y = y; c.castShadow = true; a.add(c);
    });
    a.position.set(x, 0, z); a.scale.setScalar(s); scene.add(a);
  };
  [[-7.5, -1], [-6, -6], [-9.5, -8], [-2.5, -8.5], [3, -7.5], [7, -5], [9, -10], [8.5, 0.5], [-11, 3], [11.5, 5],
    [-5.8, 6.5], [7.2, 8], [-13, -4], [13.5, -3], [0.5, -13], [-8, -15], [6, -16], [-10, 11], [10.5, 13]]
    .forEach(([x, z], i) => arvore(x, z, 0.85 + hash(i) * 0.55));
  [[-3.9, 2.4, 0.45], [-4.4, 1.4, 0.32], [3.9, 2.2, 0.4], [-3.2, 6, 0.3], [4.6, 6.4, 0.35]].forEach(([x, z, r]) => {
    const b = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 0), mat("#3d9a22", { flatShading: true }));
    b.position.set(x, r * 0.75, z); b.castShadow = true; scene.add(b);
  });
  [[-26, -42, 11], [4, -52, 15], [30, -40, 10], [-44, -18, 9], [44, -16, 12]].forEach(([x, z, r]) => {
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 0), mat("#4fa534", { flatShading: true }));
    m.position.set(x, -r * 0.35, z); m.scale.y = 0.62; scene.add(m);
  });

  // a casa, peça por peça; cada peça cai no seu tempo
  const quedas = [];
  const poeiras = [];
  const cair = (obj, t0, dur = 0.34, alto = 6) => { scene.add(obj); quedas.push({ obj, t0, dur, alto, y: obj.position.y }); return obj; };
  const grupo = (y = 0) => { const o = new THREE.Group(); o.position.y = y; return o; };

  const base = grupo(); base.add(caixa(6.4, 0.3, 4.4, "#8f9499", 0, 0.15, 0)); cair(base, -0.08);
  const parede = grupo(); parede.add(caixa(6, 4.3, 4, "#ecdcb8", 0, 2.45, 0), caixa(6.14, 0.14, 4.14, "#fff6e2", 0, 2.35, 0), caixa(6.2, 0.2, 4.2, "#fff6e2", 0, 4.55, 0)); cair(parede, 0.22);
  const telhado = grupo();
  const perfil = new THREE.Shape([new THREE.Vector2(-2.4, 0), new THREE.Vector2(2.4, 0), new THREE.Vector2(0, 1.7)]);
  const geoT = new THREE.ExtrudeGeometry(perfil, { depth: 6.5, bevelEnabled: false });
  geoT.rotateY(Math.PI / 2); geoT.translate(-3.25, 4.64, 0);
  const agua = new THREE.Mesh(geoT, mat("#2c5078", { flatShading: true })); agua.castShadow = agua.receiveShadow = true;
  telhado.add(agua); cair(telhado, 0.52);
  [-2.2, 2.2].forEach((x, i) => {
    const c = grupo(); c.add(caixa(0.55, 1.5, 0.55, "#a9452f", x, 5.7, -0.2), caixa(0.7, 0.14, 0.7, "#6d2c1e", x, 6.5, -0.2));
    cair(c, 0.82 + i * 0.07, 0.28, 5);
  });
  const porta = grupo();
  porta.add(caixa(1.15, 2.1, 0.1, "#fff6e2", 0.7, 1.35, 2.03), caixa(0.9, 1.9, 0.1, "#6b3d18", 0.7, 1.25, 2.09),
    caixa(0.12, 0.12, 0.1, "#f2c94c", 0.98, 1.25, 2.17), caixa(1.4, 0.16, 0.55, "#b9bec3", 0.7, 0.38, 2.4));
  cair(porta, 0.92, 0.24, 2);

  const janelas = JANELAS.map(([x, y]) => {
    const j = new THREE.Group(); j.position.set(x, y, 2.0);
    j.add(caixa(1.03, 1.35, 0.08, "#fffaf0", 0, 0, 0.03), caixa(0.85, 1.15, 0.05, "#6cc4ee", 0, 0, 0.07),
      caixa(0.05, 1.15, 0.02, "#fffaf0", 0, 0, 0.105), caixa(0.85, 0.05, 0.02, "#fffaf0", 0, 0, 0.105),
      caixa(1.15, 0.12, 0.22, "#d8cba9", 0, -0.72, 0.09));
    scene.add(j); return j;
  });

  // tijolos: 6 fiadas amarradas (2 inteiros ou meio + inteiro + meio), com a massa atrás de cada um
  const tijolos = [];
  const [ax, ay] = JANELAS[ALVO];
  const alt = 1.15 / 6;
  for (let f = 0; f < 6; f++) {
    const larguras = f % 2 === 0 ? [0.5, 0.5] : [0.25, 0.5, 0.25];
    let x = -0.425;
    for (const frac of larguras) {
      const w = 0.85 * frac, i = tijolos.length;
      const cor = ["#c4462c", "#b13c26", "#d25434"][Math.floor(hash(i + 3) * 3)];
      const peca = new THREE.Group();
      peca.add(caixa(w, alt, 0.03, "#d9cdb6", 0, 0, -0.04), caixa(w - 0.022, alt - 0.022, 0.12, cor, 0, 0, 0));
      peca.position.set(ax + x + w / 2, ay - 0.575 + alt * (f + 0.5), 2.17);
      scene.add(peca);
      tijolos.push({ peca, y: peca.position.y, t0: T_TIJOLO + i * PASSO_TIJOLO });
      x += w;
    }
  }
  const fimTijolos = tijolos[tijolos.length - 1].t0 + QUEDA_TIJOLO;
  poeiras.push({ t: 0.26, p: [0, 0.2, 2.2], r: 3.4 }, { t: 0.56, p: [0, 0.3, 2.2], r: 3.2 }, { t: fimTijolos, p: [ax, ay - 0.7, 2.4], r: 0.9 });
  const particulas = poeiras.map((e, k) => Array.from({ length: 14 }, (_, i) => {
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({ color: "#fffaf0", transparent: true, depthWrite: false }));
    scene.add(m); return { m, e, n: k * 20 + i };
  }));

  // morador: o mascote (Kenney Mini Characters, CC0) com a roupa por regra de cor do teste 3D
  const roupa = { tunica: "#7a5232", calca: "#5b4a3a", sapato: "#2f2219", gola: "#e6dcc3", cabelo: "#c8693a", cinto: "#c2a26a", y_calca: 0.09, y_sapato: 0.04, y_cinto: 0.195 };
  const gltf = await new GLTFLoader().loadAsync("./chars/character-male-d.glb");
  const boneco = gltf.scene;
  boneco.traverse((n) => {
    if (!n.isMesh) return;
    n.castShadow = n.receiveShadow = true; n.frustumCulled = false;
    const cabeca = /head/.test(n.name);
    const m = n.material = new THREE.MeshLambertMaterial({ map: n.material.map });
    m.onBeforeCompile = (sh) => {
      const cor = (h) => ({ value: new THREE.Color(h) });
      Object.assign(sh.uniforms, { cTunica: cor(roupa.tunica), cCalca: cor(roupa.calca), cSapato: cor(roupa.sapato), cGola: cor(roupa.gola),
        cCabelo: cor(roupa.cabelo), cCinto: cor(roupa.cinto), yCalca: { value: roupa.y_calca }, ySapato: { value: roupa.y_sapato },
        yCinto: { value: roupa.y_cinto }, ehCabeca: { value: cabeca ? 1 : 0 } });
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
    m.customProgramCacheKey = () => "roupa";
  });
  scene.add(boneco);
  const mixer = new THREE.AnimationMixer(boneco);
  const clipes = Object.fromEntries(gltf.animations.map((c) => [c.name, c]));
  const ossos = Object.fromEntries(["leg-left", "leg-right", "torso", "arm-left", "arm-right", "head"].map((n) => [n, boneco.getObjectByName(n)]));
  const escalas = Object.fromEntries(Object.entries(ossos).map(([n, o]) => [n, o.scale.clone()]));
  const ESCALA = 1.75;
  const ATOS = [
    { de: 0, anim: "walk", rota: [[-3.4, 6.4], [0.75, 3.35]], t0: 1.2, t1: 3.0 },
    { de: 3.0, anim: "idle", olhar: 130 },
    { de: 3.25, anim: "interact-right", olhar: 130 },
    { de: 4.3, anim: "idle", olhar: 130 },
    { de: 5.05, anim: "emote-yes", olhar: 25 },
    { de: 6.5, anim: "idle", olhar: -15 },
  ];
  const animar = (t) => {
    const a = [...ATOS].reverse().find((x) => t >= x.de);
    boneco.visible = t >= 1.2;
    if (a.rota) {
      const k = lim((t - a.t0) / (a.t1 - a.t0)); const [p, q] = a.rota;
      boneco.position.set(lerp(p[0], q[0], k), 0, lerp(p[1], q[1], k));
      boneco.rotation.y = Math.atan2(q[0] - p[0], q[1] - p[1]);
    } else {
      boneco.position.set(0.75, 0, 3.35); boneco.rotation.y = rad(a.olhar);
    }
    mixer.stopAllAction();
    for (const [n, o] of Object.entries(ossos)) o.scale.copy(escalas[n]);
    const clipe = clipes[a.anim]; const acao = mixer.clipAction(clipe); acao.play();
    acao.time = Math.max(0, t - a.de) % clipe.duration; mixer.update(0);
    // proporção do mascote, depois do mixer
    for (const n of ["leg-left", "leg-right"]) ossos[n].scale.y *= 1.7;
    ossos.torso.scale.y *= 1.3;
    for (const n of ["arm-left", "arm-right"]) ossos[n].scale.y /= 1.3;
    ossos.head.scale.y /= 1.3; ossos.head.scale.multiplyScalar(0.85);
    boneco.scale.setScalar(ESCALA);
    boneco.position.y = 0.176 * 0.7 * ESCALA;
  };

  // camada de texto, desenhada por cima do quadro 3D
  const tela = document.createElement("canvas"); tela.width = L; tela.height = A;
  document.body.appendChild(tela);
  const c = tela.getContext("2d");
  const pilula = (x, y, w, h, cor, borda) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, h / 2.6); c.fillStyle = cor; c.fill(); c.lineWidth = 8; c.strokeStyle = borda; c.stroke(); };
  const escrever = (txt, x, y, px, cor, contorno = "#10151f", grossura = 12) => {
    c.font = `900 ${px}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = grossura; c.strokeStyle = contorno; c.strokeText(txt, x, y); c.fillStyle = cor; c.fillText(txt, x, y);
  };
  const emTela = (x, y, k, giro, desenhar) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(k, k); desenhar(); c.restore(); };

  const hud = (t) => {
    const abertas = JANELAS.filter((_, i) => t >= T_JANELA + i * PASSO_JANELA).length;
    const n = t >= T_CONTA ? 6 : abertas;
    const ultimo = t >= T_CONTA ? T_CONTA : abertas ? T_JANELA + (abertas - 1) * PASSO_JANELA : -9;
    const pulo = 1 + (t >= T_CONTA ? 0.3 : 0.12) * Math.sin(Math.PI * lim((t - ultimo) / 0.3));
    const vermelho = t >= T_CONTA && t < T_CONTA + 0.7;
    emTela(L / 2, 200, pulo, 0, () => {
      pilula(0, 0, 520, 130, vermelho ? "#e5382f" : "#2fb84a", "#0d2b16");
      escrever(`JANELAS: ${n}`, 0, 5, 70, "#ffffff");
    });
    if (t >= T_CONTA && t < T_CONTA + 1.1) {
      const k = (t - T_CONTA) / 1.1; c.globalAlpha = 1 - Math.pow(k, 3);
      escrever("−1", L / 2, 350 - 55 * k, 100, "#ff453a", "#3d0905", 16); c.globalAlpha = 1;
    }
    if (t >= T_CONTA + 0.08 && t < 6.7) {
      const k = lim((t - T_CONTA - 0.08) / 0.28);
      emTela(L / 2, 560, voltar(k), -4, () => escrever("TIJOLO", 0, 0, 190, "#ffd60a", "#2a1c00", 30));
    }
    if (t >= 7.05) {
      const p = new THREE.Vector3(ax, ay - 0.45, 2.25).project(camera);
      const px = (p.x * 0.5 + 0.5) * L, py = (-p.y * 0.5 + 0.5) * A;
      const k = voltar(lim((t - 7.05) / 0.3)); const bx = Math.min(L - 250, px), by = py + 360;
      c.beginPath(); c.moveTo(bx, by - 40); c.lineTo(px, py); c.lineWidth = 7; c.strokeStyle = "#ffffff"; c.stroke();
      emTela(bx, by, k, 0, () => { pilula(0, 0, 440, 92, "#ffffff", "#10151f"); escrever("UMA A MENOS", 0, 3, 46, "#10151f", "#ffffff", 0.1); });
    }
  };

  window.renderFrame = (f) => {
    const t = f / FPS;
    for (const q of quedas) {
      const k = lim((t - q.t0) / q.dur);
      q.obj.visible = t >= q.t0;
      const depois = lim((t - q.t0 - q.dur) / 0.2);
      q.obj.position.y = q.y + q.alto * (1 - k * k);
      q.obj.scale.y = 1 - 0.07 * Math.sin(Math.PI * depois);
    }
    janelas.forEach((j, i) => {
      const k = lim((t - T_JANELA - i * PASSO_JANELA) / 0.26);
      j.visible = k > 0; j.scale.setScalar(Math.max(0.001, voltar(k)));
    });
    for (const b of tijolos) {
      const k = lim((t - b.t0) / QUEDA_TIJOLO);
      b.peca.visible = t >= b.t0;
      b.peca.position.y = b.y + 2.6 * (1 - k * k);
      const bate = lim((t - b.t0 - QUEDA_TIJOLO) / 0.12);
      b.peca.scale.set(1 + 0.08 * Math.sin(Math.PI * bate), 1 - 0.14 * Math.sin(Math.PI * bate), 1);
    }
    for (const lista of particulas) for (const { m, e, n } of lista) {
      const k = (t - e.t) / 0.55;
      m.visible = k >= 0 && k < 1;
      if (!m.visible) continue;
      const lado = hash(n) * 2 - 1;
      m.position.set(e.p[0] + lado * e.r * (0.55 + 0.6 * k), e.p[1] + hash(n + 1) * 0.9 * k, e.p[2] + hash(n + 2) * 0.8 * k);
      m.scale.setScalar((0.1 + hash(n + 3) * 0.14) * Math.min(1.6, e.r) * Math.sin(Math.PI * Math.min(1, 0.15 + k * 0.85)));
      m.material.opacity = 0.7 * (1 - k);
    }
    animar(t);

    let i = CAMERA.findIndex((q) => q[0] > t); if (i < 0) i = CAMERA.length - 1;
    const a = CAMERA[Math.max(0, i - 1)], b = CAMERA[i];
    const k = a === b ? 1 : suave(lim((t - a[0]) / (b[0] - a[0])));
    const az = rad(lerp(a[1], b[1], k)), el = rad(lerp(a[2], b[2], k)), d = lerp(a[3], b[3], k);
    const alvo = new THREE.Vector3(...a[4]).lerp(new THREE.Vector3(...b[4]), k);
    // tremida curta quando algo pesado bate
    const tremor = [0.56, 0.86, fimTijolos].reduce((s, q) => s + (t >= q && t < q + 0.25 ? 0.07 * (1 - (t - q) / 0.25) : 0), 0);
    camera.position.set(alvo.x + d * Math.cos(el) * Math.sin(az), alvo.y + d * Math.sin(el) + tremor * Math.sin(t * 95), alvo.z + d * Math.cos(el) * Math.cos(az));
    camera.lookAt(alvo.x, alvo.y + tremor * Math.sin(t * 95), alvo.z);
    camera.updateMatrixWorld();

    renderer.render(scene, camera);
    c.drawImage(renderer.domElement, 0, 0);
    hud(t);
    return tela.toDataURL("image/jpeg", 0.93);
  };
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
