// Piloto de validação (sem ADR): humano adulto pronto no lugar do boneco Kenney.
// - corpo: mpfb.glb do TalkingHead (CC0) com clipes da Quaternius UAL (CC0) retargetados no Blender (converter_blender.py);
// - boca: visemas pt-BR do TalkingHead (visemas.json, gerado offline dos tempos de palavra); rosto por t (piscar,
//   sobrancelha na ênfase, olhar);
// - ?ator=kenney troca o elenco pelo boneco atual dos Shorts (character-male-d com o tratamento do rodízio), com a mesma
//   cena e a mesma câmera, para a comparação e a medida de tempo.
// Tudo sai de t = f/30: nada de crossFadeTo, relógio ou estado entre quadros.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";

const L = 1080, A = 1920, FPS = 30, DUR = 8;
const PARAMS = new URLSearchParams(location.search);
const ATOR = PARAMS.get("ator") || "mpfb";
const rad = (g) => (g * Math.PI) / 180;
const lim = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, k) => a + (b - a) * k;
const suave = (k) => k * k * (3 - 2 * k);
const entre = (t, t0, t1) => lim((t - t0) / (t1 - t0));
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g, "");
const mod = (a, b) => ((a % b) + b) % b;
const EIXO_Y = new THREE.Vector3(0, 1, 0);

async function iniciar() {
  const tempos = await (await fetch("./tempos-fala.json")).json();
  const visemas = await (await fetch("./visemas.json")).json();
  const conv = await (await fetch("./pacotes/piloto-riggado/passada.json")).json();
  const pal = tempos.cenas[0].palavras;
  const T = (w, k = 0) => {
    const a = pal.filter((p) => norm(p.text) === norm(w));
    if (!a[k]) throw new Error(`palavra ${w} não existe na fala`);
    return a[k].start_ms / 1000;
  };
  const FALA0 = pal[0].start_ms / 1000, FALA1 = pal.at(-1).end_ms / 1000;
  const tFixo = T("fixo"), tPreco = T("preço"), tAguenta = T("aguenta");

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(L, A);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);
  renderer.domElement.addEventListener("webglcontextlost", () => console.error("contexto WebGL perdido"));
  const SOMBRA_ATOR = PARAMS.get("sombra") !== "0";

  const scene = new THREE.Scene();
  const CEU = new THREE.Color("#cfdde6");
  scene.background = CEU; scene.fog = new THREE.Fog(CEU, 11, 26);
  const camera = new THREE.PerspectiveCamera(35, L / A, 0.05, 80);
  const sol = new THREE.DirectionalLight("#fff1dc", 2.6);
  sol.position.set(3.5, 6.5, 5.5); sol.target.position.set(0, 0.8, -0.5);
  sol.castShadow = true; sol.shadow.mapSize.set(1536, 1536); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  Object.assign(sol.shadow.camera, { left: -4.5, right: 4.5, top: 4.5, bottom: -4.5, near: 1, far: 20 });
  const preenche = new THREE.DirectionalLight("#dfe8ff", 0.7); preenche.position.set(-4, 2.5, 3);
  scene.add(sol, sol.target, preenche, new THREE.HemisphereLight("#eef4ff", "#9c8366", 1.5));

  // chão de pedra (textura desenhada no canvas)
  const tex = (() => {
    const c = document.createElement("canvas"); c.width = c.height = 512; const p = c.getContext("2d");
    p.fillStyle = "#b9a58a"; p.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
      const k = hash(i * 8 + j); p.fillStyle = `hsl(32, ${18 + k * 10}%, ${58 + k * 10}%)`;
      p.fillRect(j * 64 + (i % 2) * 32 + 3, i * 64 + 3, 58, 58);
    }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(18, 18); t.anisotropy = 4; return t;
  })();
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshLambertMaterial({ map: tex }));
  chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; scene.add(chao);

  // props Kenney (Fantasy Town Kit, CC0), com material Lambert como nos Shorts
  const loader = new GLTFLoader();
  const prop = async (arquivo, pos, rotY, altura) => {
    const g = (await loader.loadAsync(`./town/${arquivo}`)).scene;
    g.traverse((n) => { if (n.isMesh) { n.material = new THREE.MeshLambertMaterial({ map: n.material.map, color: n.material.color }); n.castShadow = n.receiveShadow = true; } });
    const caixa = new THREE.Box3().setFromObject(g); g.scale.setScalar(altura / (caixa.max.y - caixa.min.y));
    g.position.set(...pos); g.rotation.y = rotY; scene.add(g); return g;
  };
  for (let x = -5; x <= 5; x += 1) await prop("fence.glb", [x, 0, -3.4], 0, 0.95);
  await prop("lantern.glb", [-1.75, 0, -1.05], 0.3, 2.3);
  await prop("cart.glb", [2.5, 0, -1.9], -0.6, 1.35);
  await prop("tree.glb", [-3.4, 0, -4.6], 0, 4.2);
  await prop("tree-high-round.glb", [3.6, 0, -5.0], 0.5, 4.8);
  await prop("rock-small.glb", [1.35, 0, 1.05], 0.8, 0.28);

  // ---------- atores ----------
  const carregarMpfb = async () => {
    const gltf = await loader.loadAsync("./pacotes/piloto-riggado/ator.glb");
    return { gltf, clipes: Object.fromEntries(gltf.animations.map((c) => [c.name, c])) };
  };

  // roupa do mpfb por shader: a camiseta do pacote tem o logo do MakeHuman (coberto com o tecido ao lado), a cor da
  // camisa vira um tom sóbrio e os pés descalços ganham sapato pela altura na pose de ligação (como o Kenney do rodízio)
  function vestir(material, nome, roupa) {
    const ehRoupa = /casualsuit/.test(material.name), ehCorpo = material.name === "Human.body";
    if (!ehRoupa && !ehCorpo) return material;
    const m = material.clone();
    m.onBeforeCompile = (sh) => {
      sh.uniforms.cCamisa = { value: new THREE.Color(roupa.camisa) };
      sh.uniforms.cSapato = { value: new THREE.Color(roupa.sapato) };
      // a roupa infla 8 mm pela normal: sem isso a pele fura a gola quando o tronco deforma
      const inflar = ehRoupa ? "\ntransformed += normalize(objectNormal) * 0.008;" : "";
      sh.vertexShader = "varying float vY;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvY = position.y;" + inflar);
      const troca = ehRoupa ? `
        { vec2 px = vMapUv * 1024.0;
          vec2 d = (px - vec2(812.0, 237.0)) / vec2(90.0, 86.0);
          if (dot(d, d) < 1.0) diffuseColor.rgb = texture2D(map, vMapUv - vec2(190.0 / 1024.0, 0.0)).rgb;
          bool camisa = px.y < 430.0 || (px.x > 740.0 && px.y > 580.0 && px.y < 880.0);
          if (camisa) { float lum = dot(diffuseColor.rgb, vec3(0.333)); bool listra = diffuseColor.r > diffuseColor.b + 0.12;
            diffuseColor.rgb = cCamisa * (listra ? 0.85 : clamp(lum / 0.26, 0.6, 1.25)); } }`
        : `{ float k = 1.0 - smoothstep(0.072, 0.09, vY); diffuseColor.rgb = mix(diffuseColor.rgb, cSapato * (0.7 + 0.3 * dot(diffuseColor.rgb, vec3(0.333))), k); }`;
      sh.fragmentShader = "varying float vY; uniform vec3 cCamisa, cSapato;\n" + sh.fragmentShader.replace("#include <map_fragment>", "#include <map_fragment>\n" + troca);
    };
    m.customProgramCacheKey = () => `${nome}-${material.name}`;
    return m;
  }

  function atorMpfb(base, raiz, nome, roupa) {
    const obj = raiz;
    const malhas = [];
    obj.traverse((n) => {
      if (!n.isMesh) return;
      n.frustumCulled = false;
      const fino = /eyebrows|eyelashes/.test(n.name);
      n.castShadow = !fino && SOMBRA_ATOR; n.receiveShadow = !fino;
      n.material = vestir(n.material, nome, roupa);
      if (roupa.cabelo && n.material.name === "Human.ponytail01") { n.material = n.material.clone(); n.material.color.set(roupa.cabelo); }
      if (PARAMS.get("rosto") === "0") { n.geometry.morphAttributes = {}; n.morphTargetInfluences = undefined; n.morphTargetDictionary = undefined; }
      if (n.morphTargetDictionary) malhas.push(n);
    });
    scene.add(obj);
    const mixer = new THREE.AnimationMixer(obj);
    const acoes = Object.fromEntries(Object.entries(base.clipes).map(([k, c]) => [k, mixer.clipAction(c)]));
    const osso = (n) => obj.getObjectByName(n);
    const pescoco = osso("Neck"), cabeca = osso("Head");
    // ajustes por cima do clipe (o idle da Quaternius é pose de jogo: punho fechado e pernas abertas)
    const dedos = [];
    obj.traverse((n) => { if (n.isBone && /Hand(Index|Middle|Ring|Pinky|Thumb)\d/.test(n.name)) dedos.push([n, n.quaternion.clone()]); });
    const coxas = [[osso("LeftUpLeg"), osso("LeftFoot"), 1], [osso("RightUpLeg"), osso("RightFoot"), -1]];
    const ajustar = (relaxa, fecha) => {
      for (const [d, repouso] of dedos) d.quaternion.slerp(repouso, relaxa);
      if (fecha > 0) {
        obj.updateMatrixWorld(true);
        const frente = new THREE.Vector3(0, 0, 1).applyAxisAngle(EIXO_Y, obj.rotation.y);
        for (const [coxa, pe, lado] of coxas) {
          girarNoMundo(coxa, new THREE.Quaternion().setFromAxisAngle(frente, -lado * fecha));
          girarNoMundo(pe, new THREE.Quaternion().setFromAxisAngle(frente, lado * fecha));
        }
      }
      obj.updateMatrixWorld(true);
    };
    // camadas: {clipe: [peso, tempo]}; os pesos somam 1
    const pose = (camadas) => {
      for (const [k, a] of Object.entries(acoes)) {
        const c = camadas[k];
        if (!c || c[0] <= 0) { a.stop(); continue; }
        a.reset(); a.play(); a.setEffectiveWeight(c[0]); a.time = mod(c[1], a.getClip().duration);
      }
      mixer.update(0);
    };
    const rosto = (pesos) => {
      for (const m of malhas) {
        m.morphTargetInfluences.fill(0);
        for (const [nome, w] of Object.entries(pesos)) { const i = m.morphTargetDictionary[nome]; if (i !== undefined) m.morphTargetInfluences[i] = w; }
      }
    };
    return { obj, pose, rosto, pescoco, cabeca, ajustar, tem: (k) => k in acoes, passada: conv.passada };
  }

  // boneco atual: Kenney Mini Characters (CC0), com a roupa por cor e a proporção do rodízio (rodizio-short-pt/short-v1/cena.js:165-214)
  async function atorKenney(nome, roupa) {
    const gltf = await loader.loadAsync("./chars/character-male-d.glb");
    const obj = new THREE.Group(), corpo = gltf.scene; obj.add(corpo);
    corpo.traverse((n) => {
      if (!n.isMesh) return;
      n.castShadow = n.receiveShadow = true; n.frustumCulled = false;
      const ehCabeca = /head/.test(n.name);
      const m = n.material = new THREE.MeshLambertMaterial({ map: n.material.map });
      m.onBeforeCompile = (sh) => {
        const cor = (h) => ({ value: new THREE.Color(h) });
        Object.assign(sh.uniforms, { cTunica: cor(roupa.tunica), cCalca: cor(roupa.calca), cSapato: cor(roupa.sapato), cGola: cor(roupa.gola),
          cCabelo: cor(roupa.cabelo), cCinto: cor(roupa.cinto), yCalca: { value: 0.09 }, ySapato: { value: 0.04 }, yCinto: { value: 0.195 }, ehCabeca: { value: ehCabeca ? 1 : 0 } });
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
    const mixer = new THREE.AnimationMixer(corpo);
    const clipes = Object.fromEntries(gltf.animations.map((c) => [c.name, c]));
    const MAPA = { walk: "walk", walk_formal: "walk", idle: "idle", talk: "idle", interact: "interact-right" };
    const acoes = Object.fromEntries(Object.entries(MAPA).map(([k, n]) => [k, mixer.clipAction(clipes[n].clone())]));
    const ossos = Object.fromEntries(["leg-left", "leg-right", "torso", "arm-left", "arm-right", "head"].map((n) => [n, corpo.getObjectByName(n)]));
    const escalas = Object.fromEntries(Object.entries(ossos).map(([n, o]) => [n, o.scale.clone()]));
    let ESCALA = 1.75; // a do rodízio (~1,47 m de altura); abaixo, levada à altura do mpfb para a cena ser a mesma
    const pose = (camadas) => {
      for (const [n, o] of Object.entries(ossos)) o.scale.copy(escalas[n]); // os clipes não animam escala: sem isso, acumula
      for (const [k, a] of Object.entries(acoes)) {
        const c = camadas[k];
        if (!c || c[0] <= 0) { a.stop(); continue; }
        a.reset(); a.play(); a.setEffectiveWeight(c[0]); a.time = mod(c[1], a.getClip().duration);
      }
      mixer.update(0);
      for (const n of ["leg-left", "leg-right"]) ossos[n].scale.y *= 1.7;
      ossos.torso.scale.y *= 1.3;
      for (const n of ["arm-left", "arm-right"]) ossos[n].scale.y /= 1.3;
      ossos.head.scale.y /= 1.3; ossos.head.scale.multiplyScalar(0.85);
      corpo.scale.setScalar(ESCALA); corpo.position.y = 0.176 * 0.7 * ESCALA;
    };
    pose({ idle: [1, 0] }); obj.updateMatrixWorld(true);
    corpo.traverse((n) => { if (n.isSkinnedMesh) n.skeleton.update(); }); // sem isso a caixa sai da pose de ligação
    const alturaKenney = new THREE.Box3().setFromObject(corpo, true).max.y;
    ESCALA *= 1.77 / alturaKenney;
    console.log("kenney: altura no rodízio", alturaKenney.toFixed(3), "m -> escala", ESCALA.toFixed(3));
    // o Kenney não tem rosto: a boca e os olhos são parte da textura
    return { obj, pose, rosto: () => {}, pescoco: null, cabeca: ossos.head, kenney: true };
  }

  let heroi, fundo;
  if (ATOR === "kenney") {
    heroi = await atorKenney("heroi", { tunica: "#3b5f8a", calca: "#2f3340", sapato: "#1b1410", gola: "#f2f2f2", cabelo: "#3a2418", cinto: "#8a8f99" });
    fundo = await atorKenney("fundo", { tunica: "#8a3b3b", calca: "#3a3a3a", sapato: "#1b1410", gola: "#e8e2d0", cabelo: "#6a3f1e", cinto: "#3a2a20" });
  } else {
    const base = await carregarMpfb();
    // o clone sai antes de vestir o herói, para não herdar os materiais trocados
    const copia = SkeletonUtils.clone(base.gltf.scene);
    heroi = atorMpfb(base, base.gltf.scene, "heroi", { camisa: "#4a5560", sapato: "#2a211c" });
    // clone ao fundo: SkeletonUtils.clone (mesmo esqueleto, mesmos clipes), com roupa e cabelo de outra cor
    fundo = atorMpfb(base, copia, "fundo", { camisa: "#7a6a52", sapato: "#3a2a20", cabelo: "#a07850" });
  }

  // ---------- trajeto do herói: curva até a marca, passada casada com o chão ----------
  const P0 = new THREE.Vector2(-1.9, -1.35), P1 = new THREE.Vector2(-0.55, -0.45), P2 = new THREE.Vector2(0, 0.3);
  const bez = (u) => new THREE.Vector2(
    (1 - u) * (1 - u) * P0.x + 2 * (1 - u) * u * P1.x + u * u * P2.x,
    (1 - u) * (1 - u) * P0.y + 2 * (1 - u) * u * P1.y + u * u * P2.y);
  const TAB = [{ u: 0, s: 0 }];
  for (let i = 1; i <= 400; i++) { const u = i / 400; TAB.push({ u, s: TAB[i - 1].s + bez(u).distanceTo(bez((i - 1) / 400)) }); }
  const COMPR = TAB.at(-1).s;
  const noTrajeto = (s) => {
    let i = 1; while (i < TAB.length - 1 && TAB[i].s < s) i++;
    const a = TAB[i - 1], b = TAB[i], u = lerp(a.u, b.u, lim((s - a.s) / (b.s - a.s || 1)));
    const p = bez(u), q = bez(Math.min(1, u + 0.002)), r = bez(Math.max(0, u - 0.002));
    return { p, yaw: Math.atan2(q.x - r.x, q.y - r.y) };
  };
  const ANDAR = "walk";
  const PASSADA = conv.passada[ANDAR].metros_por_ciclo_alvo, CICLO = conv.passada[ANDAR].duracao_s;
  const V = PASSADA / CICLO; // m/s em que o clipe não desliza
  const FREIO = 0.55; // s de desaceleração no fim
  const T_FREIO = (COMPR - V * FREIO / 2) / V, T_PARA = T_FREIO + FREIO;
  const andado = (t) => {
    if (t <= T_FREIO) return V * t;
    const tau = Math.min(FREIO, t - T_FREIO);
    return V * T_FREIO + V * (tau - (tau * tau) / (2 * FREIO));
  };
  const YAW_FINAL = rad(16);
  const T_GESTO = tFixo - 0.68; // o pico do clipe "interact" (0,6-1,0 s) cai em "fixo"

  // pesos dos clipes por t (somam 1); o tempo do andar segue a distância andada
  const camadasHeroi = (t) => {
    const s = andado(t);
    const wAndar = 1 - suave(entre(t, T_FREIO, T_PARA + 0.1));
    const wFala = suave(entre(t, FALA0 - 0.35, FALA0 + 0.1)) * (1 - suave(entre(t, FALA1 + 0.2, FALA1 + 0.7)));
    const wGesto = suave(entre(t, T_GESTO, T_GESTO + 0.3)) * (1 - suave(entre(t, T_GESTO + 1.55, T_GESTO + 2.0)));
    const resto = 1 - wAndar;
    const fala = resto * wFala * (1 - wGesto), gesto = resto * wFala * wGesto;
    const tAndar = heroi.kenney ? t : (s / PASSADA) * CICLO;
    return {
      [ANDAR]: [wAndar, tAndar], idle: [resto * (1 - wFala), t - T_FREIO],
      talk: [fala, t - FALA0 + 0.4], interact: [gesto, t - T_GESTO],
    };
  };

  // ---------- rosto por t ----------
  const PISCADAS = (() => { const a = []; let x = 0.9; for (let k = 0; x < DUR; k++) { a.push(x); x += 2 + 4 * hash(k + 17); } return a; })();
  const PISCADAS_FUNDO = (() => { const a = []; let x = 1.6; for (let k = 0; x < DUR; k++) { a.push(x); x += 2 + 4 * hash(k + 91); } return a; })();
  const piscar = (t, lista) => {
    let w = 0;
    for (const b of lista) { const d = t - b; if (d >= 0 && d < 0.06) w = Math.max(w, d / 0.06); else if (d >= 0.06 && d < 0.2) w = Math.max(w, 1 - (d - 0.06) / 0.14); }
    return w;
  };
  const boca = (t) => {
    const w = {};
    for (const v of visemas) {
      const [a, b, c] = v.ts;
      if (t <= a || t >= c) continue;
      const x = t < b ? v.val * suave((t - a) / (b - a)) : v.val * (1 - suave((t - b) / (c - b)));
      w[v.v] = Math.max(w[v.v] || 0, x);
    }
    return w;
  };
  const sobrancelha = (t) => Math.max(
    0.75 * suave(entre(t, tFixo - 0.15, tFixo + 0.05)) * (1 - suave(entre(t, tFixo + 0.55, tFixo + 0.95))),
    0.35 * suave(entre(t, tAguenta - 0.1, tAguenta + 0.08)) * (1 - suave(entre(t, tAguenta + 0.4, tAguenta + 0.8))));
  // olhar: rumo à câmera depois de chegar, com pequenas sacadas trocadas a cada 0,5-1,1 s
  const SACADAS = (() => { const a = []; let x = 0; for (let k = 0; x < DUR; k++) { a.push([x, (hash(k * 3 + 1) - 0.5) * 9, (hash(k * 3 + 2) - 0.5) * 5]); x += 0.5 + 0.6 * hash(k * 3 + 3); } return a; })();
  const sacada = (t) => { let s = SACADAS[0]; for (const x of SACADAS) if (t >= x[0]) s = x; return s; };

  const quat = new THREE.Quaternion(), v3 = new THREE.Vector3();
  function girarNoMundo(osso, qMundo) {
    const pai = osso.parent.getWorldQuaternion(new THREE.Quaternion());
    const atual = osso.getWorldQuaternion(new THREE.Quaternion());
    osso.quaternion.copy(pai.invert().multiply(qMundo.clone().multiply(atual)));
    osso.updateMatrixWorld(true);
  }

  function mundo(t) {
    // herói
    const s = andado(t), { p, yaw } = noTrajeto(Math.min(s, COMPR));
    const kVira = suave(entre(t, T_FREIO - 0.2, T_PARA + 0.35));
    heroi.obj.position.set(p.x, 0, p.y);
    heroi.obj.rotation.y = lerp(yaw, YAW_FINAL, kVira);
    const cam = camadasHeroi(t);
    heroi.pose(cam);
    heroi.obj.updateMatrixWorld(true);
    if (heroi.ajustar) heroi.ajustar(0.5 + 0.3 * cam.interact[0], rad(8) * (1 - cam[ANDAR][0]));
    // fundo: idle parado, olhando para o herói
    fundo.obj.position.set(-0.85, 0, -2.75); fundo.obj.rotation.y = rad(22);
    fundo.pose({ idle: [1, t + 1.1] });
    fundo.obj.updateMatrixWorld(true);
    if (fundo.ajustar) fundo.ajustar(0.5, rad(8));
    fundo.obj.updateMatrixWorld(true);

    // cabeça do herói rumo à câmera (por cima do clipe), mais forte quando fala
    const wOlhar = suave(entre(t, T_FREIO - 0.4, T_PARA + 0.2));
    let yawOlho = 0, pitchOlho = 0;
    if (heroi.pescoco && wOlhar > 0) {
      heroi.cabeca.getWorldPosition(v3);
      const local = camera.position.clone().sub(v3).applyAxisAngle(EIXO_Y, -heroi.obj.rotation.y);
      const yawAlvo = Math.max(-0.6, Math.min(0.6, Math.atan2(local.x, local.z)));
      const pitchAlvo = Math.max(-0.25, Math.min(0.25, Math.atan2(local.y, Math.hypot(local.x, local.z))));
      const lado = new THREE.Vector3(1, 0, 0).applyAxisAngle(EIXO_Y, heroi.obj.rotation.y);
      for (const [osso, parte] of [[heroi.pescoco, 0.35], [heroi.cabeca, 0.45]]) {
        quat.setFromAxisAngle(EIXO_Y, yawAlvo * parte * wOlhar).multiply(new THREE.Quaternion().setFromAxisAngle(lado, -pitchAlvo * parte * wOlhar));
        girarNoMundo(osso, quat);
      }
      yawOlho = yawAlvo * 0.2 * wOlhar; pitchOlho = pitchAlvo * 0.2 * wOlhar;
    }
    // aceno de cabeça leve em "aguenta"
    if (heroi.cabeca && !heroi.kenney) {
      const lado = new THREE.Vector3(1, 0, 0).applyAxisAngle(EIXO_Y, heroi.obj.rotation.y);
      const aceno = rad(7) * Math.sin(Math.PI * entre(t, tAguenta - 0.05, tAguenta + 0.45));
      if (aceno) girarNoMundo(heroi.cabeca, new THREE.Quaternion().setFromAxisAngle(lado, aceno));
    }
    const [, sy, sp] = sacada(t);
    const olhoYaw = (yawOlho * 180 / Math.PI + sy * (0.4 + 0.6 * wOlhar)) / 30, olhoPitch = (pitchOlho * 180 / Math.PI + sp) / 25;
    const bocaT = boca(t);
    // os visemas do mpfb abrem pouco a mandíbula: um reforço de jawOpen nas vogais abertas
    const queixo = 0.28 * Math.min(1, (bocaT.viseme_aa || 0) + 0.6 * (bocaT.viseme_O || 0) + 0.4 * (bocaT.viseme_E || 0));
    const rostoH = {
      ...bocaT, jawOpen: queixo,
      eyeBlinkLeft: piscar(t, PISCADAS), eyeBlinkRight: piscar(t, PISCADAS),
      browInnerUp: sobrancelha(t), browOuterUpLeft: sobrancelha(t) * 0.8, browOuterUpRight: sobrancelha(t) * 0.8,
      eyeLookOutLeft: lim(olhoYaw), eyeLookInRight: lim(olhoYaw), eyeLookInLeft: lim(-olhoYaw), eyeLookOutRight: lim(-olhoYaw),
      eyeLookUpLeft: lim(olhoPitch), eyeLookUpRight: lim(olhoPitch), eyeLookDownLeft: lim(-olhoPitch), eyeLookDownRight: lim(-olhoPitch),
      mouthSmileLeft: 0.12 + 0.3 * suave(entre(t, FALA1 + 0.1, FALA1 + 0.6)), mouthSmileRight: 0.12 + 0.3 * suave(entre(t, FALA1 + 0.1, FALA1 + 0.6)),
    };
    heroi.rosto(rostoH);
    fundo.rosto({ eyeBlinkLeft: piscar(t, PISCADAS_FUNDO), eyeBlinkRight: piscar(t, PISCADAS_FUNDO), mouthSmileLeft: 0.1, mouthSmileRight: 0.1 });
  }

  // ---------- câmera: segue a entrada, assenta e aproxima durante a fala ----------
  // altura do rosto do ator (o Kenney tem a cabeça-bloco acima do osso): a câmera de perto mira o rosto de cada um
  heroi.pose(camadasHeroi(FALA0)); heroi.obj.position.set(P2.x, 0, P2.y); heroi.obj.updateMatrixWorld(true);
  const ROSTO = heroi.cabeca.getWorldPosition(new THREE.Vector3()).y + (heroi.kenney ? 0.34 : 0.1);
  const dy = ROSTO - 1.6;
  const camPose = (t) => {
    const { p: h } = noTrajeto(Math.min(andado(t), COMPR)), hx = h.x, hz = h.y;
    const larga = { pos: [hx * 0.55 + 0.9, 1.45, hz * 0.4 + 5.4], alvo: [hx * 0.8, 0.95, hz * 0.8] };
    const media = { pos: [0.55, 1.52 + dy * 0.5, 3.4], alvo: [0.05, 1.18 + dy * 0.5, 0.25] };
    const perto = { pos: [0.28, 1.6 + dy, 1.72], alvo: [0.02, 1.5 + dy, 0.28] };
    const fim = { pos: [0.22, 1.62 + dy, 1.5], alvo: [0.02, 1.52 + dy, 0.28] };
    const k1 = suave(entre(t, T_FREIO - 0.3, FALA0)), k2 = suave(entre(t, FALA0 - 0.1, FALA1 - 0.6)), k3 = suave(entre(t, FALA1, DUR));
    const mistura = (a, b, k) => a.map((x, i) => lerp(x, b[i], k));
    let pos = mistura(larga.pos, media.pos, k1), alvo = mistura(larga.alvo, media.alvo, k1);
    pos = mistura(pos, perto.pos, k2); alvo = mistura(alvo, perto.alvo, k2);
    pos = mistura(pos, fim.pos, k3); alvo = mistura(alvo, fim.alvo, k3);
    return { pos, alvo };
  };

  window.total = Math.round(DUR * FPS);
  window.eventos = [];
  window.info = { ator: ATOR, rosto_m: +ROSTO.toFixed(3), comprimento_m: +COMPR.toFixed(3), v_ms: +V.toFixed(3), t_para: +T_PARA.toFixed(3), t_gesto: +T_GESTO.toFixed(3), fala: [FALA0, FALA1], fixo: tFixo };
  window.renderFrame = (f) => {
    const t = f / FPS;
    const { pos, alvo } = camPose(t); // antes do mundo: o olhar usa a posição da câmera deste quadro
    camera.position.set(...pos); camera.lookAt(...alvo); camera.updateMatrixWorld(true);
    mundo(t);
    renderer.render(scene, camera);
    window.posicoes = { obj: heroi.obj.position.toArray().map((v) => +v.toFixed(3)), cabeca: heroi.cabeca.getWorldPosition(new THREE.Vector3()).toArray().map((v) => +v.toFixed(3)), camera: camera.position.toArray().map((v) => +v.toFixed(3)) };
    return renderer.domElement.toDataURL("image/jpeg", 0.92);
  };
  // medida do deslize: posição no mundo dos dois pés (osso do dedo) por quadro, sem desenhar
  window.medirPes = (f) => {
    mundo(f / FPS);
    const pe = (n) => { const o = heroi.obj.getObjectByName(n); return o ? o.getWorldPosition(new THREE.Vector3()).toArray().map((v) => +v.toFixed(4)) : null; };
    return heroi.kenney ? null : [pe("LeftToeBase"), pe("RightToeBase")];
  };
  window.pronto = true;
}

iniciar().catch((e) => { console.error(e); window.erro = String(e.stack || e); });
