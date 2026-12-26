// "Por que o garçom NUNCA traz a picanha primeiro no rodízio?" (storyboard.md: roteiro de 28 s com loop, teste do dono de
// 2026-12-13). Short 3D low-poly no salão do rodizio-short-pt; toda ação fica presa a uma palavra de tempos-final.json.
// window.renderFrame(f) não usa relógio. Base: ../../rodizio-short-pt/short-v1/cena.js.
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
const entre = (t, t0, t1) => lim((t - t0) / (t1 - t0));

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

const TOPO = 0.64; // tampo da mesa (as figuras têm ~1,45 de altura)
const MESA = [0, 0.2]; // x, z do prato

async function iniciar() {
  const fonte = new FontFace("Cena", "url(./fonte.woff2)", { weight: "100 900" });
  document.fonts.add(await fonte.load());
  const arquivo = new URLSearchParams(location.search).get("tempos") || "tempos-final.json";
  const tempos = await (await fetch(`./${arquivo}`)).json();
  const DUR = tempos.total_ms / 1000;
  const IN = (n) => tempos.cenas[n - 1].inicio / 1000;
  const FIM = (n) => tempos.cenas[n - 1].fim / 1000;
  const T = (n, palavra, k = 0) => {
    const achadas = tempos.cenas[n - 1].palavras.filter((p) => norm(p.text) === norm(palavra));
    if (!achadas[k]) throw new Error(`palavra ${palavra} (${k}) não existe na cena ${n}`);
    return achadas[k].start_ms / 1000;
  };

  // marcos do roteiro
  const tNunca = T(1, "NUNCA"), tPicanha1 = T(1, "picanha"), tPrimeiro1 = T(1, "primeiro");
  const tLiberasse = T(2, "liberasse"), tNobre2 = T(2, "nobre"), tLucro2 = T(2, "lucro"), tZerava = T(2, "zerava"), tMinutos = T(2, "minutos");
  const tEng = T(3, "engenharia"), tPrimeiro3 = T(3, "primeiro"), tBaratos = T(3, "baratos"), tEncher = T(3, "encher"), tPrato = T(3, "prato");
  const tPicanha4 = T(4, "picanha"), tChega = T(4, "chega"), tEspaco = T(4, "espaço"), tMenos = T(4, "menos");
  const tFora = T(5, "fora"), tBebida = T(5, "bebida"), tSobremesa = T(5, "sobremesa"), tFecham = T(5, "fecham"), tFolga = T(5, "folga");
  const tPreco6 = T(6, "preço"), tApetite = T(6, "apetite");

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  renderer.setPixelRatio(1); renderer.setSize(L, A);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const textura = (w, h, desenhar) => {
    const t = document.createElement("canvas"); t.width = w; t.height = h; const p = t.getContext("2d"); desenhar(p, w, h);
    const tex = new THREE.CanvasTexture(t); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    return tex;
  };
  const texto = (p, txt, x, y, px, cor) => { p.fillStyle = cor; p.font = `900 ${px}px Cena`; p.textAlign = "center"; p.textBaseline = "middle"; p.fillText(txt, x, y); };

  const scene = new THREE.Scene();
  scene.background = new THREE.Color("#f0cfa0");
  const camera = new THREE.PerspectiveCamera(40, L / A, 0.1, 200);
  const sol = new THREE.DirectionalLight("#fff0d6", 2.2);
  sol.castShadow = true; sol.shadow.mapSize.set(1536, 1536); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  scene.add(sol, sol.target, new THREE.HemisphereLight("#fff4e4", "#b07a4a", 1.9));
  const mundoGrupo = new THREE.Group(); scene.add(mundoGrupo);

  // salão: piso de tábuas, paredes, placa, lustres, mesas ao fundo, balcão de bufê
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), new THREE.MeshLambertMaterial({
    map: textura(512, 512, (p, W, H) => { p.fillStyle = "#b9793f"; p.fillRect(0, 0, W, H); for (let i = 0; i < 8; i++) { p.fillStyle = i % 2 ? "#c4854a" : "#ae6f38"; p.fillRect(0, i * H / 8, W, H / 8 - 4); } }),
  }));
  piso.map = null; piso.material.map.wrapS = piso.material.map.wrapT = THREE.RepeatWrapping; piso.material.map.repeat.set(6, 5);
  piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; mundoGrupo.add(piso);
  const parede = new THREE.Group();
  caixa(40, 8, 0.3, "#f0cfa0", 0, 4, -6, parede); caixa(40, 1.5, 0.4, "#9a5a32", 0, 0.75, -5.95, parede);
  caixa(0.3, 8, 30, "#e8c291", -13, 4, 8, parede); caixa(0.3, 8, 30, "#e8c291", 13, 4, 8, parede);
  for (let x = -11; x <= 11; x += 2.2) caixa(0.14, 6.2, 0.1, "#c9a06c", x, 4.6, -5.8, parede);
  mundoGrupo.add(achatar(parede));
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(7, 1.7), new THREE.MeshLambertMaterial({
    map: textura(1024, 248, (p, W, H) => { p.fillStyle = "#1f5a3a"; p.fillRect(0, 0, W, H); p.strokeStyle = "#f3d27a"; p.lineWidth = 12; p.strokeRect(14, 14, W - 28, H - 28); texto(p, "RODÍZIO", W / 2, H * 0.55, 150, "#f3d27a"); }),
  }));
  placa.position.set(0, 5.1, -5.75); // fora da cena: o topo fica só com o medidor
  const lustres = new THREE.Group();
  for (const x of [-6, 0, 6]) { cil(0.03, 0.03, 2.2, "#3a2a20", x, 6.9, -2.5, lustres, 6); const b = new THREE.Mesh(new THREE.SphereGeometry(0.42, 12, 8), new THREE.MeshBasicMaterial({ color: "#fff2c0" })); b.position.set(x, 5.7, -2.5); lustres.add(b); }
  mundoGrupo.add(lustres);
  const fundo = new THREE.Group();
  const mesaAoFundo = (x, z) => { caixa(2.2, 0.12, 1.2, "#f6efe2", x, 0.64, z, fundo); caixa(2.24, 0.34, 1.24, "#c8402e", x, 0.47, z, fundo); for (const dx of [-0.9, 0.9]) caixa(0.12, 0.5, 0.12, "#6a3f1e", x + dx, 0.25, z, fundo); cil(0.28, 0.24, 0.05, "#ffffff", x - 0.4, 0.71, z, fundo, 12); cil(0.28, 0.24, 0.05, "#ffffff", x + 0.5, 0.71, z + 0.1, fundo, 12); };
  [[-7.5, -2.6], [7.5, -2.6], [-5.2, -4.6], [5.2, -4.6]].forEach(([x, z]) => mesaAoFundo(x, z));
  caixa(5.5, 0.8, 1.2, "#6a3f1e", 9.2, 0.4, -4.9, fundo); caixa(5.7, 0.1, 1.3, "#c9a06c", 9.2, 0.85, -4.9, fundo);
  for (let i = 0; i < 4; i++) caixa(1.0, 0.16, 0.7, ["#c4562c", "#4f8a3c", "#e0a53a", "#a8452f"][i], 7.7 + i * 1.2, 0.98, -4.9, fundo);
  mundoGrupo.add(achatar(fundo));

  // mesa do cliente e prato
  const mesa = new THREE.Group();
  caixa(2.4, 0.12, 1.5, "#f6efe2", 0, TOPO - 0.06, 0.2, mesa); caixa(2.46, 0.4, 1.56, "#c8402e", 0, TOPO - 0.32, 0.2, mesa);
  for (const [x, z] of [[-1.05, -0.4], [1.05, -0.4], [-1.05, 0.8], [1.05, 0.8]]) caixa(0.12, 0.5, 0.12, "#6a3f1e", x, 0.4, z, mesa);
  cil(0.5, 0.42, 0.06, "#ffffff", MESA[0], TOPO + 0.03, MESA[1], mesa, 20); cil(0.34, 0.34, 0.02, "#e9e2d2", MESA[0], TOPO + 0.065, MESA[1], mesa, 20);
  mundoGrupo.add(achatar(mesa));

  // espetos: nobre (pedaços grandes e vermelhos) e baratos (linguiça, frango, cubos claros)
  const haste = (g) => { cil(0.025, 0.025, 1.9, "#c9ced6", 0, 0.95, 0, g, 6); cil(0.055, 0.055, 0.36, "#3a2a20", 0, 0.05, 0, g, 8); };
  const espetoNobre = new THREE.Group(); haste(espetoNobre);
  for (let i = 0; i < 4; i++) { caixa(0.3, 0.2, 0.3, "#8a2f1c", 0, 0.8 + i * 0.27, 0, espetoNobre); caixa(0.32, 0.04, 0.32, "#f1d9b0", 0, 0.91 + i * 0.27, 0, espetoNobre); }
  achatar(espetoNobre); const pivoNobre = new THREE.Group(); pivoNobre.add(espetoNobre); mundoGrupo.add(pivoNobre);
  const espetoBarato = new THREE.Group(); haste(espetoBarato);
  cil(0.1, 0.1, 0.48, "#a8452f", 0, 0.7, 0, espetoBarato, 8); malha(new THREE.SphereGeometry(0.16, 8, 6), "#e0a05a", 0, 1.08, 0, espetoBarato);
  caixa(0.2, 0.2, 0.2, "#d9a074", 0, 1.34, 0, espetoBarato); cil(0.1, 0.1, 0.4, "#a8452f", 0, 1.6, 0, espetoBarato, 8);
  achatar(espetoBarato); const pivoBarato = new THREE.Group(); pivoBarato.add(espetoBarato); mundoGrupo.add(pivoBarato);
  const fatia = new THREE.Group(); caixa(0.3, 0.12, 0.22, "#8a2f1c", 0, 0, 0, fatia); caixa(0.32, 0.03, 0.24, "#f1d9b0", 0, 0.07, 0, fatia); mundoGrupo.add(achatar(fatia));

  // pedaços no prato
  const posPrato = (i) => { const anel = i < 8 ? 0.3 : 0.14, a = (i % 8) / 8 * Math.PI * 2 + (i < 8 ? 0 : 0.4); return [MESA[0] + Math.cos(a) * anel * (i < 8 ? 1 : 0.8), TOPO + 0.09 + (i < 8 ? 0 : 0.09), MESA[1] + Math.sin(a) * anel * (i < 8 ? 1 : 0.8) * 0.8]; };
  const mkPeca = (cor) => Array.from({ length: 16 }, (_, i) => { const m = caixa(0.2, 0.1, 0.16, cor, ...posPrato(i), mundoGrupo); m.rotation.y = i * 1.3; m.visible = false; return m; });
  const pecasNobres = mkPeca("#8a2f1c"), pecasBaratas = mkPeca("#d9a074");

  // sobremesa e garrafa de luxo
  const sobremesa = new THREE.Group(); cil(0.3, 0.3, 0.2, "#f2c9d2", 0, 0.1, 0, sobremesa, 16); cil(0.31, 0.31, 0.05, "#a0522d", 0, 0.03, 0, sobremesa, 16); malha(new THREE.SphereGeometry(0.07, 8, 6), "#d6283a", 0, 0.24, 0, sobremesa);
  sobremesa.position.set(-0.78, TOPO, 0.5); achatar(sobremesa); mundoGrupo.add(sobremesa);
  const garrafa = new THREE.Group(); cil(0.15, 0.15, 0.72, "#10281c", 0, 0.36, 0, garrafa, 14); cil(0.06, 0.1, 0.34, "#10281c", 0, 0.88, 0, garrafa, 12); cil(0.065, 0.065, 0.06, "#d9b24a", 0, 1.08, 0, garrafa, 12); caixa(0.27, 0.26, 0.04, "#d9b24a", 0, 0.4, 0.15, garrafa);
  garrafa.position.set(0.8, TOPO, 0.5); achatar(garrafa); mundoGrupo.add(garrafa);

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
    mundoGrupo.add(obj);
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

  const garcom = await personagem("garcom", { tunica: "#1f1f24", calca: "#15151a", sapato: "#0d0a08", gola: "#ffffff", cabelo: "#2a1c12", cinto: "#d9b24a" });
  const cliente = await personagem("cliente", { tunica: "#3a7bd5", calca: "#5a4a3a", sapato: "#2a1c12", gola: "#f2f2f2", cabelo: "#6a3f1e", cinto: "#3a2a20" });

  // f3: o salão visto de cima, quatro mesas servidas uma a uma com o corte barato, numeradas de 1 a 4
  const CAL = [0, 12], COLS = [-1.15, 1.15], LINHAS = [-1.1, 1.1];
  const MESAS_ALTO = COLS.flatMap((x) => LINHAS.map((z) => [x, z])); // ordem de servir: cima e baixo de cada coluna
  const altoFixo = new THREE.Group();
  MESAS_ALTO.forEach(([x, z]) => {
    caixa(1.64, 0.28, 1.14, "#c8402e", x, TOPO - 0.3, z, altoFixo); caixa(1.55, 0.1, 1.05, "#f6efe2", x, TOPO - 0.05, z, altoFixo);
    cil(0.34, 0.28, 0.05, "#ffffff", x, TOPO + 0.05, z, altoFixo, 18);
    const lado = z < 0 ? -1 : 1, zc = z + lado * 0.78;
    caixa(0.6, 0.08, 0.5, "#6a3f1e", x, 0.35, zc, altoFixo); caixa(0.52, 0.5, 0.3, "#3a7bd5", x, 0.72, zc, altoFixo);
    caixa(0.3, 0.28, 0.3, "#e0a874", x, 1.1, zc - lado * 0.04, altoFixo); caixa(0.32, 0.1, 0.32, "#6a3f1e", x, 1.3, zc - lado * 0.04, altoFixo);
  });
  achatar(altoFixo); altoFixo.position.set(CAL[0], 0, CAL[1]); mundoGrupo.add(altoFixo);
  const comidaAlto = MESAS_ALTO.map(([x, z]) => {
    const g = new THREE.Group();
    [[-0.12, -0.05, 0.4, 0.07], [0.1, 0.08, 1.2, 0.07], [0.02, -0.14, 2.0, 0.07], [0.08, -0.04, 2.8, 0.16]].forEach(([dx, dz, r, y]) => { const m = caixa(0.2, 0.1, 0.16, "#d9a074", dx, y, dz, g); m.rotation.y = r; });
    g.position.set(CAL[0] + x, TOPO + 0.08, CAL[1] + z); g.visible = false; mundoGrupo.add(g); return g;
  });

  // quem está onde: o garçom desvia a picanha (f1), serve nobre sem parar (f2), passa o barato nas mesas (f3) e
  // passa rápido com uma fatia de picanha (f4); o cliente olha, enche o prato e recusa
  const NA_MESA = [1.3, 0.4];
  const w0 = tPrimeiro3 - 0.1, w1 = tEncher - 0.1; // janela da vista de cima
  const PARADAS = [lerp(w0, w1, 0.36), lerp(w0, w1, 0.76)];
  const SERVE = PARADAS.flatMap((x) => [x, x + 0.15]);
  const SAI4 = tChega + 1.5;
  const ATOS_GARCOM = [
    { de: 0, anim: "idle", pos: NA_MESA, olhar: -62 },
    { de: tNunca + 0.05, anim: "walk", rota: [NA_MESA, [2.2, 0.9], [3.4, 1.4]], ate: IN(2) },
    { de: IN(2) - 0.02, anim: "idle", pos: NA_MESA, olhar: -62 },
    ...[[-2.9, -1.15, w0, PARADAS[0]], [-1.15, 1.15, PARADAS[0], PARADAS[1]], [1.15, 2.9, PARADAS[1], w1]]
      .map(([a, b, de, ate]) => ({ de, anim: "walk", rota: [[CAL[0] + a, CAL[1]], [CAL[0] + b, CAL[1]]], ate })),
    { de: IN(4) - 0.05, anim: "walk", rota: [[3.0, 1.0], [1.5, 0.5]], ate: tChega + 0.05 },
    { de: tChega + 0.05, anim: "walk", rota: [[1.5, 0.5], [-0.6, 1.4], [-3.6, 1.6]], ate: SAI4 },
  ];
  const ATOS_CLIENTE = [
    { de: 0, anim: "idle", pos: [0, -0.9], olhar: 25 }, { de: IN(2), anim: "idle", pos: [0, -0.9], olhar: 8 },
    { de: tPrato, anim: "emote-yes", pos: [0, -0.9], olhar: 0 }, { de: IN(4), anim: "idle", pos: [0, -0.9], olhar: 20 },
    { de: tEspaco - 0.1, anim: "emote-no", pos: [0, -0.9], olhar: 0 }, { de: IN(5), anim: "idle", pos: [0, -0.9], olhar: 0 },
    { de: tFolga, anim: "emote-yes", pos: [0, -0.9], olhar: 0 }, { de: IN(6), anim: "idle", pos: [0, -0.9], olhar: 0 },
  ];
  const garcomEm = (t) => t < IN(3) - 0.02 || (t >= w0 && t < w1) || (t >= IN(4) - 0.05 && t < SAI4);
  const segurando = (t) => (t >= w0 && t < w1 ? "barato" : "nobre");

  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");

  // prato: nobre que não para (f2), barato que enche (f3) e uma fatia de picanha por cima (f4)
  const nobresNoPrato = (t) => (t >= IN(2) - 0.05 && t < IN(3) ? Math.floor(entre(t, tLiberasse, tMinutos + 0.3) * 13) : 0);
  const baratasNoPrato = (t) => (t < w1 ? 0 : Math.floor(entre(t, w1, tPrato + 0.25) * 17));
  // medidor "LUCRO": cheio no quadro 0 (igual ao fim, para o loop), cai no gancho, vazio na f2, sobe até encher na f5
  const NIVEIS = [[0, 0.96], [tNunca, 0.96], [tPrimeiro1 + 0.2, 0.14], [tNobre2, 0.1], [tZerava + 0.2, 0.03], [IN(3), 0.05],
    [tBaratos, 0.25], [tPrato, 0.5], [tChega, 0.6], [tMenos, 0.78], [tBebida, 0.86], [tSobremesa, 0.93], [tFolga, 1.0], [DUR, 1.0]];
  const nivel = (t) => { let i = 0; while (i + 1 < NIVEIS.length - 1 && t >= NIVEIS[i + 1][0]) i++; const [t0, v0] = NIVEIS[i], [t1, v1] = NIVEIS[i + 1]; return lerp(v0, v1, suave(entre(t, t0, t1))); };

  // garrafa e bolo caem do alto na mesa e achatam no impacto (f5)
  const queda = (obj, t0, t) => {
    const k = entre(t, t0 - 0.28, t0), s = 1 - 0.28 * pulso(t, t0, 0.22);
    obj.visible = t >= t0 - 0.28; obj.position.y = TOPO + 2.8 * (1 - k * k);
    obj.scale.set(1 + (1 - s) * 0.6, Math.max(0.001, s), 1 + (1 - s) * 0.6);
  };

  const mundo = (t) => {
    const g = garcomEm(t), q = segurando(t);
    garcom.animar(t, ATOS_GARCOM); cliente.animar(t, ATOS_CLIENTE, 0.7);
    garcom.obj.visible = g;
    // espeto na mão do garçom, inclinado sobre o prato quando ele serve (f2)
    const parado = t < tNunca + 0.05 || (t >= IN(2) - 0.02 && t < IN(3));
    const mao = new THREE.Vector3(0.4, 0.62, 0.3).applyAxisAngle(new THREE.Vector3(0, 1, 0), garcom.obj.rotation.y).add(garcom.obj.position);
    for (const [pivo, tipo] of [[pivoNobre, "nobre"], [pivoBarato, "barato"]]) {
      pivo.visible = g && q === tipo; pivo.position.copy(mao); pivo.rotation.set(0, garcom.obj.rotation.y, 0);
      pivo.children[0].rotation.set(rad(parado ? 84 : t >= tNunca + 0.05 && t < IN(2) ? 12 : 58), 0, 0); // em pé ao se afastar: a picanha fica à vista
    }
    // uma fatia pequena de picanha vai do espeto ao prato quando ela "finalmente chega" (f4)
    const kf = entre(t, tChega - 0.15, tChega + 0.4); fatia.visible = kf > 0 && kf < 1;
    fatia.position.set(lerp(mao.x - 0.3, MESA[0] + 0.15, kf), lerp(mao.y - 0.2, TOPO + 0.2, kf) + 0.5 * Math.sin(Math.PI * kf), lerp(mao.z + 0.3, MESA[1], kf));
    const nn = nobresNoPrato(t), nb = baratasNoPrato(t);
    pecasNobres.forEach((m, i) => { m.visible = i < nn || (i === 15 && t >= tChega + 0.4); });
    pecasBaratas.forEach((m, i) => { m.visible = i < nb; });
    comidaAlto.forEach((gp, i) => { gp.visible = t >= SERVE[i]; gp.scale.setScalar(Math.max(0.001, 1.45 * voltar(entre(t, SERVE[i], SERVE[i] + 0.3)))); });
    queda(garrafa, tBebida, t); queda(sobremesa, tSobremesa, t);
  };


  // câmera: cada plano começa num corte; dentro dele, interpola entre duas poses
  const P = (az, el, d, alvo, fov = 40) => ({ az, el, d, alvo, fov });
  const rosto = (quem, aproxima) => (k) => {
    const h = quem.ossos.head.getWorldPosition(new THREE.Vector3());
    return P((quem.obj.rotation.y * 180) / Math.PI * 0.75, 2, lerp(3.6, aproxima, k), [h.x, h.y + 0.36, h.z], 30);
  };
  const mix = (a, b, k) => P(lerp(a.az, b.az, k), lerp(a.el, b.el, k), lerp(a.d, b.d, k), a.alvo.map((v, n) => lerp(v, b.alvo[n], k)), lerp(a.fov, b.fov, k));
  // a câmera segue um personagem (close do garçom no gancho)
  const segue = (quem, az0, az1, el, d0, d1, dy = 1.15, fov = 36, ox = -0.25) => (k) => {
    const p = quem.obj.position; return P(lerp(az0, az1, k), el, lerp(d0, d1, k), [p.x + ox, dy, p.z], fov);
  };
  // um corte a cada 2 a 3 s; nenhum plano parado por mais de 4 s
  const PLANOS = [
    [0, P(-6, 4, 6.0, [0.6, 1.0, -0.1]), P(-3, 5, 5.2, [0.7, 1.0, -0.1])],
    [tPicanha1 - 0.08, segue(garcom, -16, -8, 9, 5.8, 5.4, 1.4, 40, 0.2)],
    [IN(2), P(9, 7, 5.0, [0.5, 0.95, -0.1]), P(3, 8, 4.5, [0.5, 0.95, -0.1])],
    [tLucro2 - 0.1, P(0, 34, 4.2, [0, 0.7, 0.1]), P(0, 40, 3.7, [0, 0.68, 0.1])],
    [IN(3), P(-6, 7, 7.6, [0.2, 1.3, -0.6]), P(-2, 7, 6.8, [0.2, 1.3, -0.6])],
    [w0, P(0, 85, 12.0, [CAL[0], 0, CAL[1] + 0.1]), P(0, 83, 11.4, [CAL[0], 0, CAL[1] + 0.1])],
    [w1, P(0, 30, 3.9, [0, 0.7, 0.1]), P(0, 24, 4.6, [0, 0.75, 0.1])],
    [IN(4), P(-10, 5, 6.2, [0.9, 1.0, 0.2]), P(-5, 5, 5.6, [0.6, 1.0, 0.2])],
    [tChega - 0.2, P(6, 30, 3.6, [0, 0.72, 0.15]), P(0, 36, 3.3, [0, 0.72, 0.15])],
    [tEspaco - 0.25, rosto(cliente, 3.0)],
    [IN(5), P(10, 9, 6.0, [0, 0.95, 0.2]), P(4, 10, 5.4, [0, 0.95, 0.2])],
    [tBebida - 0.32, P(-8, 16, 3.9, [0.6, 0.95, 0.45]), P(-3, 17, 3.6, [0.6, 0.95, 0.45])],
    [tSobremesa - 0.32, P(8, 16, 3.9, [-0.6, 0.85, 0.45]), P(3, 17, 3.6, [-0.6, 0.85, 0.45])],
    [tFecham - 0.1, P(0, 12, 5.6, [0, 0.95, 0.2]), P(0, 12, 5.0, [0, 0.95, 0.2])],
    [IN(6), P(-8, 5, 7.4, [0, 1.0, -0.2]), P(-3, 6, 6.8, [0, 1.0, -0.2])],
    [tApetite - 0.1, P(6, 5, 6.4, [0, 1.0, -0.2]), P(1, 5, 5.8, [0, 1.0, -0.2])],
  ];


  const pose = (t) => {
    let i = 0; while (i + 1 < PLANOS.length && t >= PLANOS[i + 1][0]) i++;
    const [de, a, b] = PLANOS[i], ate = PLANOS[i + 1] ? PLANOS[i + 1][0] : DUR, k = suave(entre(t, de, ate));
    return typeof a === "function" ? a(k) : mix(a, b, k);
  };
  const enquadrar = (p, tremor = 0) => {
    const az = rad(p.az), el = rad(p.el), alvo = new THREE.Vector3(...p.alvo);
    camera.fov = p.fov; camera.updateProjectionMatrix();
    camera.position.set(alvo.x + p.d * Math.cos(el) * Math.sin(az), alvo.y + p.d * Math.sin(el) + tremor, alvo.z + p.d * Math.cos(el) * Math.cos(az));
    camera.lookAt(alvo.x, alvo.y + tremor, alvo.z); camera.updateMatrixWorld();
    const meia = Math.min(16, Math.max(7, p.d * 0.9));
    sol.target.position.set(alvo.x, 0, alvo.z); sol.position.set(alvo.x + 7, 12, alvo.z + 8);
    Object.assign(sol.shadow.camera, { left: -meia, right: meia, top: meia, bottom: -meia, near: 1, far: 60 }); sol.shadow.camera.updateProjectionMatrix();
  };

  // HUD
  const retangulo = (x, y, w, h, r, cor, borda, lw = 8) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, r); c.fillStyle = cor; c.fill(); if (lw > 0) { c.lineWidth = lw; c.strokeStyle = borda; c.stroke(); } };
  const escrever = (txt, x, y, px, cor, contorno = "#2a1404", grossura = 12) => {
    c.font = `900 ${px}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = grossura; c.strokeStyle = contorno; if (grossura > 0) c.strokeText(txt, x, y); c.fillStyle = cor; c.fillText(txt, x, y);
  };
  const em = (x, y, k, giro, desenhar) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(Math.max(0.001, k), Math.max(0.001, k)); desenhar(); c.restore(); };
  const surge = (t, t0, d = 0.26) => voltar(lim((t - t0) / d));
  const projetar = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x * 0.5 + 0.5) * L, (-p.y * 0.5 + 0.5) * A]; };
  const selo = (x, y, txt, px, cor, corTexto, k, giro = 0) => em(x, y, k, giro, () => {
    c.font = `900 ${px}px Cena`; const w = c.measureText(txt).width + px * 1.0;
    retangulo(0, 0, w, px * 1.55, px * 0.4, cor, "#2a1404", Math.max(6, px * 0.1)); escrever(txt, 0, px * 0.05, px, corTexto, "#000", 0);
  });
  const brilho = (x, y, r, a) => { c.save(); c.translate(x, y); c.fillStyle = `rgba(255,248,200,${a})`; c.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.18 : r, g = (i / 8) * Math.PI * 2; c.lineTo(Math.cos(g) * q, Math.sin(g) * q); } c.closePath(); c.fill(); c.restore(); };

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
    if (!b || t * 1000 >= Math.max(b.palavras[b.palavras.length - 1].end_ms + 250, 0) || t * 1000 >= b.fimCena + 250) return;
    let px = 104; c.font = `900 ${px}px Cena`;
    const textos = b.palavras.map((p) => limpar(p.text)), espaco = c.measureText(" ").width;
    let total = textos.reduce((s, w) => s + c.measureText(w).width, 0) + espaco * (textos.length - 1);
    if (total > 860) { px = Math.floor(px * 860 / total); c.font = `900 ${px}px Cena`; total = textos.reduce((s, w) => s + c.measureText(w).width, 0) + c.measureText(" ").width * (textos.length - 1); }
    const atual = b.palavras.filter((p) => t * 1000 >= p.start_ms).length - 1, pop = 0.9 + 0.1 * surge(t, b.palavras[0].start_ms / 1000, 0.14);
    em(500, 1330, pop, 0, () => {
      let x = -total / 2; c.font = `900 ${px}px Cena`; c.textAlign = "left"; c.textBaseline = "middle"; c.lineJoin = "round";
      textos.forEach((w, i) => { c.lineWidth = px * 0.2; c.strokeStyle = "#2a1404"; c.strokeText(w, x, 0); c.fillStyle = i === atual ? "#ffd60a" : "#ffffff"; c.fillText(w, x, 0); x += c.measureText(w).width + c.measureText(" ").width; });
    });
  };

  // medidor "LUCRO" no alto, sem número e sem faixa de ressalva (a ressalva fica na descrição)
  const medidor = (t) => {
    const v = nivel(t), pisca = t >= tNobre2 && t < IN(3) && Math.floor(t * 7) % 2 === 0;
    const cor = `hsl(${Math.round(6 + 114 * v)}, 82%, ${pisca ? 62 : 46}%)`;
    em(L / 2, 245, 1 + 0.07 * Math.max(pulso(t, tPrimeiro1 + 0.2, 0.4), pulso(t, tZerava, 0.4), pulso(t, tFolga, 0.45)), 0, () => {
      retangulo(0, 0, 990, 170, 30, "#7a4318", pisca ? "#ff3b30" : "#2a1404", 12); retangulo(0, 0, 950, 134, 18, "#3a1c08", "#f3cf92", 5);
      escrever("LUCRO", -352, 0, 60, "#ffe4a8", "#2a1404", 8);
      retangulo(110, 0, 620, 70, 14, "#241006", pisca ? "#ff3b30" : "#f3cf92", 4); if (v > 0.02) retangulo(110 - 310 + (620 * v) / 2, 0, 620 * v - 10, 58, 10, cor, "#000", 0);
      for (let i = 1; i < 5; i++) retangulo(110 - 310 + (620 * i) / 5, 0, 3, 60, 1, "#00000055", "#000", 0);
    });
    if (t >= tFolga && t < IN(6)) for (let i = 0; i < 6; i++) brilho(L / 2 + 110 + (hash(i) - 0.5) * 640, 245 + (hash(i + 4) - 0.5) * 150, 22 + 28 * hash(i + 9), pulso(t, tFolga + hash(i + 2) * 0.5, 0.5));
  };
  const noEspeto = (pivo) => { const [x, y] = projetar(pivo.position.x, pivo.position.y + 0.9, pivo.position.z); return [Math.min(750, Math.max(330, x)), Math.min(1150, Math.max(560, y))]; };
  const em3d = (x, y, z, minY = 560) => { const [px, py] = projetar(x, y, z); return [Math.min(880, Math.max(200, px)), Math.min(1150, Math.max(minY, py))]; };

  const hud = (t) => {
    if (t >= tPicanha1 && t < IN(2)) { const [x, y] = noEspeto(pivoNobre); selo(x, y, "PICANHA", 78, "#d6352c", "#ffffff", surge(t, tPicanha1), -4); }
    if (t >= tNobre2 && t < tLucro2 - 0.1) { const [x, y] = noEspeto(pivoNobre); selo(x, y, "CARNE NOBRE", 72, "#d6352c", "#ffffff", surge(t, tNobre2), 3); }
    if (t >= tEng && t < w0) em(L / 2, 640, surge(t, tEng), -3, () => { retangulo(0, 0, 900, 240, 30, "#1f5a3a", "#f3d27a", 12); escrever("ENGENHARIA", 0, -52, 98, "#ffe9a8", "#000", 0); escrever("DE CARDÁPIO", 0, 54, 98, "#ffffff", "#000", 0); });
    if (t >= w0 && t < w1) {
      if (t < tBaratos) selo(L / 2, 535, "ENGENHARIA DE CARDÁPIO", 50, "#1f5a3a", "#ffe9a8", 1, -2);
      else selo(L / 2, 535, "BARATO PRIMEIRO", 66, "#f0b86a", "#2a1404", surge(t, tBaratos), -2);
      MESAS_ALTO.forEach(([x, z], i) => {
        if (t < SERVE[i]) return;
        const [px, py] = projetar(CAL[0] + x - 0.56, TOPO + 0.12, CAL[1] + z);
        em(px, py, surge(t, SERVE[i], 0.22), 0, () => { c.beginPath(); c.arc(0, 0, 42, 0, Math.PI * 2); c.fillStyle = "#f0b86a"; c.fill(); c.lineWidth = 6; c.strokeStyle = "#2a1404"; c.stroke(); escrever(String(i + 1), 0, 3, 56, "#2a1404", "#000", 0); });
      });
    }
    if (t >= tPrato && t < IN(4)) selo(L / 2, 620, "CHEIO!", 110, "#ffffff", "#d6352c", surge(t, tPrato), 5);
    if (t >= tPicanha4 && t < tChega - 0.2) { const [x, y] = noEspeto(pivoNobre); selo(x, y, "PICANHA", 78, "#d6352c", "#ffffff", surge(t, tPicanha4), -4); }
    if (t >= tEspaco && t < IN(5)) selo(L / 2, 600, "SEM ESPAÇO", 96, "#ffffff", "#d6352c", surge(t, tEspaco), -4);
    if (t >= tFora && t < tBebida - 0.32) selo(L / 2, 560, "FORA DO PREÇO FIXO", 72, "#2f9e44", "#ffffff", surge(t, tFora), -3);
    if (t >= tBebida && t < tSobremesa - 0.32) { const [x, y] = em3d(0.8, TOPO + 1.45, 0.5, 520); selo(x, y, "BEBIDA", 80, "#d9b24a", "#2a1404", surge(t, tBebida), -3); }
    if (t >= tSobremesa && t < tFecham - 0.1) { const [x, y] = em3d(-0.78, TOPO + 0.9, 0.5, 520); selo(x, y, "SOBREMESA", 80, "#f2c9d2", "#2a1404", surge(t, tSobremesa), 3); }
    if (t >= tPreco6) em(L / 2, 600, surge(t, tPreco6), -2, () => escrever("PREÇO FIXO.", 0, 0, 118, "#ffd60a", "#2a1404", 22));
    if (t >= tApetite) em(L / 2, 740, surge(t, tApetite), 2, () => escrever("APETITE NÃO.", 0, 0, 118, "#ffffff", "#2a1404", 22));
    medidor(t); legenda(t);
  };

  const vinheta = (forca) => { const v = c.createRadialGradient(L / 2, A / 2, 560, L / 2, A / 2, 1250); v.addColorStop(0, "rgba(60,20,0,0)"); v.addColorStop(1, `rgba(50,16,0,${forca})`); c.fillStyle = v; c.fillRect(0, 0, L, A); };

  window.renderFrame = (f) => {
    const t = f / FPS;
    mundo(t);
    const tremor = [[tPrimeiro1 + 0.15, 0.1], [tZerava, 0.1], [tPrato, 0.08], [tBebida, 0.06], [tSobremesa, 0.06]].reduce((s, [q, a]) => s + (t >= q && t < q + 0.3 ? a * (1 - (t - q) / 0.3) : 0), 0) * Math.sin(t * 95);
    const p = pose(t); p.fov *= 1 - 0.1 * (pulso(t, tBebida, 0.3) + pulso(t, tSobremesa, 0.3)); // zoom curto na queda
    enquadrar(p, tremor);
    renderer.render(scene, camera); c.drawImage(renderer.domElement, 0, 0); vinheta(0.28);
    hud(t);
    return tela.toDataURL("image/jpeg", 0.92);
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB, corte opcional]; nada depois da
  // última palavra: o vídeo corta seco para o quadro 0 (loop)
  const ev = []; const som = (t, nome, db = -12, fim = null) => ev.push([+t.toFixed(3), nome, db, fim === null ? null : +fim.toFixed(3)]);
  som(0.02, "swishes-and-zips/swish-soft", -14); som(tNunca, "pops/pop-medium-in", -14);
  som(tPicanha1, "whooshes/whoosh-medium-soft", -14); som(tPrimeiro1 + 0.15, "shape-changes/transform-deflate", -13);
  som(IN(2) - 0.03, "swipes/swipe-fast-firm", -14);
  for (let i = 0; i < 12; i++) som(tLiberasse + (i * (tMinutos + 0.3 - tLiberasse)) / 12, "foley/foley-wood-touch", -17);
  som(tZerava, "booms-and-bass/boom-hit-soft", -10);
  som(IN(3) - 0.03, "swipes/swipe-fast-firm", -14); som(tEng, "pops/pop-medium-in", -12); som(tEng + 0.05, "shimmers/shimmer-short-soft", -17);
  som(w0, "swishes-and-zips/swish-soft", -14); SERVE.forEach((x) => som(x, "pops/pop-small-bubble", -15));
  for (let i = 0; i < 8; i++) som(w1 + (i * (tPrato + 0.2 - w1)) / 8, "pops/pop-small-bubble", -17);
  som(tPrato, "tones/tone-ding-low", -13); som(tPrato + 0.05, "impacts/impact-heavy-firm", -15);
  som(IN(4) - 0.03, "whooshes/whoosh-medium-soft", -13); som(tChega + 0.4, "pops/pop-small-bubble", -14); som(tEspaco, "tones/tone-ding-low", -14);
  som(tFora, "swipes/swipe-fast-firm", -13);
  som(tBebida, "foley/foley-glass-touch", -11); som(tBebida + 0.02, "impacts/impact-heavy-firm", -16);
  som(tSobremesa, "pops/pop-medium-in", -12); som(tSobremesa + 0.02, "impacts/impact-heavy-firm", -17);
  som(tFecham, "money/money-register", -13); som(tFolga, "notifications/notification-success-warm", -14);
  som(tPreco6, "impacts/impact-heavy-firm", -14); som(tApetite, "impacts/impact-heavy-firm", -13);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
