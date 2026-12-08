// "Rodízio só de carne cara quebra?" (storyboard.md v3). Short 3D low-poly: salão de rodízio.
// Toda ação fica presa a uma palavra de tempos-final.json (ou ?tempos=... para os quadros de teste).
// window.renderFrame(f) não usa relógio. Base: renders/pagar-a-vista/short-v1/cena.js.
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
  const tCara = T(1, "cara"), tNada = T(1, "nada"), tServe = T(1, "serve");
  const tFixo = T(2, "fixo"), tCome = T(2, "come"), tAguenta = T(2, "aguenta");
  const tBaratos = T(3, "baratos"), tNobre3 = T(3, "nobre"), tCheio = T(3, "cheio");
  const tEng = T(4, "engenharia"), tOrdem = T(4, "ordem");
  const tDecidir = T(4, "decidir"), tPassa = T(4, "passa"), tMesa = T(4, "mesa");
  const PARADAS = [tDecidir + 0.45, tPassa, tMesa + 0.2]; // o garçom serve duas mesas por parada: uma em cima, outra embaixo
  const SERVE = PARADAS.flatMap((x) => [x, x + 0.18]);
  const tBarato5 = T(5, "barato"), tNobre5 = T(5, "nobre"), tPoucos = T(5, "poucos");
  const tVenda = T(6, "venda"), tBebida = T(6, "bebida"), tSobremesa = T(6, "sobremesa"), tLuxo = T(6, "luxo");
  const tFechar = T(7, "fechar");
  const tPreco8 = T(8, "preço"), tApetite = T(8, "apetite"), tPlaneja = T(8, "planeja");
  const tPicanha = T(9, "picanha"), tComenta = T(9, "Comenta");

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
  placa.position.set(0, 5.1, -5.75); mundoGrupo.add(placa);
  const lustres = new THREE.Group();
  for (const x of [-6, 0, 6]) { cil(0.03, 0.03, 2.2, "#3a2a20", x, 6.9, -2.5, lustres, 6); const b = new THREE.Mesh(new THREE.SphereGeometry(0.42, 12, 8), new THREE.MeshBasicMaterial({ color: "#fff2c0" })); b.position.set(x, 5.7, -2.5); lustres.add(b); }
  mundoGrupo.add(lustres);
  const fundo = new THREE.Group();
  const mesaAoFundo = (x, z) => { caixa(2.2, 0.12, 1.2, "#f6efe2", x, 0.64, z, fundo); caixa(2.24, 0.34, 1.24, "#c8402e", x, 0.47, z, fundo); for (const dx of [-0.9, 0.9]) caixa(0.12, 0.5, 0.12, "#6a3f1e", x + dx, 0.25, z, fundo); cil(0.28, 0.24, 0.05, "#ffffff", x - 0.4, 0.71, z, fundo, 12); cil(0.28, 0.24, 0.05, "#ffffff", x + 0.5, 0.71, z + 0.1, fundo, 12); };
  [[-7.5, -2.6], [7.5, -2.6], [-5.2, -4.6], [5.2, -4.6]].forEach(([x, z]) => mesaAoFundo(x, z));
  caixa(5.5, 0.8, 1.2, "#6a3f1e", 9.2, 0.4, -4.9, fundo); caixa(5.7, 0.1, 1.3, "#c9a06c", 9.2, 0.85, -4.9, fundo);
  for (let i = 0; i < 4; i++) caixa(1.0, 0.16, 0.7, ["#c4562c", "#4f8a3c", "#e0a53a", "#a8452f"][i], 7.7 + i * 1.2, 0.98, -4.9, fundo);
  mundoGrupo.add(achatar(fundo));

  // mesa do cliente, prato, quadro do plano
  const mesa = new THREE.Group();
  caixa(2.4, 0.12, 1.5, "#f6efe2", 0, TOPO - 0.06, 0.2, mesa); caixa(2.46, 0.4, 1.56, "#c8402e", 0, TOPO - 0.32, 0.2, mesa);
  for (const [x, z] of [[-1.05, -0.4], [1.05, -0.4], [-1.05, 0.8], [1.05, 0.8]]) caixa(0.12, 0.5, 0.12, "#6a3f1e", x, 0.4, z, mesa);
  cil(0.5, 0.42, 0.06, "#ffffff", MESA[0], TOPO + 0.03, MESA[1], mesa, 20); cil(0.34, 0.34, 0.02, "#e9e2d2", MESA[0], TOPO + 0.065, MESA[1], mesa, 20);
  mundoGrupo.add(achatar(mesa));
  const quadro = new THREE.Group(); quadro.position.set(-4.3, 0, -1.2); quadro.rotation.y = rad(24); mundoGrupo.add(quadro);
  { caixa(0.14, 2.6, 0.14, "#5a3418", -1.0, 1.3, -0.1, quadro); caixa(0.14, 2.6, 0.14, "#5a3418", 1.0, 1.3, -0.1, quadro);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 1.9), new THREE.MeshLambertMaterial({
      map: textura(600, 456, (p, W, H) => {
        p.fillStyle = "#f6efe2"; p.fillRect(0, 0, W, H); p.strokeStyle = "#5a3418"; p.lineWidth = 14; p.strokeRect(7, 7, W - 14, H - 14);
        texto(p, "PLANO DO DONO", W / 2, 62, 58, "#5a3418");
        [["1  O BARATO ENCHE", "#b5543c"], ["2  O NOBRE, AOS POUCOS", "#7a2a1a"], ["3  O QUE SE PAGA À PARTE", "#1f5a3a"]].forEach(([s, cor], i) => { p.fillStyle = cor; p.fillRect(40, 118 + i * 100, 14, 70); p.textAlign = "left"; p.fillStyle = "#2a1404"; p.font = "900 38px Cena"; p.fillText(s, 74, 154 + i * 100); });
      }),
    })); m.position.set(0, 1.85, -0.02); quadro.add(m); }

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
  const dono = await personagem("dono", { tunica: "#f4f0e6", calca: "#2f3b52", sapato: "#1b1410", gola: "#c8402e", cabelo: "#3a2418", cinto: "#8a8f99" });
  const garcom = await personagem("garcom", { tunica: "#1f1f24", calca: "#15151a", sapato: "#0d0a08", gola: "#ffffff", cabelo: "#2a1c12", cinto: "#d9b24a" });
  const cliente = await personagem("cliente", { tunica: "#3a7bd5", calca: "#5a4a3a", sapato: "#2a1c12", gola: "#f2f2f2", cabelo: "#6a3f1e", cinto: "#3a2a20" });
  const toque = new THREE.Group(); cil(0.27, 0.27, 0.26, "#ffffff", 0, 0.08, 0, toque); { const s = malha(new THREE.SphereGeometry(0.36, 12, 8), "#ffffff", 0, 0.34, 0, toque); s.scale.y = 0.68; }
  mundoGrupo.add(toque);

  // f4: o salão visto de cima, seis mesas servidas uma a uma, a ordem numerada (1 a 4 barato, 5 e 6 nobre)
  const CAL = [0, 8], COLS = [-2.15, 0, 2.15], LINHAS = [-1.1, 1.1];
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
  const comidaAlto = MESAS_ALTO.map(([x, z], i) => {
    const g = new THREE.Group(), cor = i < 4 ? "#d9a074" : "#8a2f1c";
    [[-0.12, -0.05, 0.4, 0.07], [0.1, 0.08, 1.2, 0.07], [0.02, -0.14, 2.0, 0.07], [0.08, -0.04, 2.8, 0.16]].slice(0, i < 4 ? 4 : 2).forEach(([dx, dz, r, y]) => { const m = caixa(0.2, 0.1, 0.16, cor, dx, y, dz, g); m.rotation.y = r; });
    g.position.set(CAL[0] + x, TOPO + 0.08, CAL[1] + z); g.visible = false; mundoGrupo.add(g); return g;
  });

  const NA_MESA = [1.3, 0.4];
  const ATOS_DONO = [
    { de: 0, anim: "idle", pos: [-2.2, 0.45], olhar: 62 }, { de: tNada - 0.2, anim: "emote-no", pos: [-2.2, 0.45], olhar: 30 },
    { de: IN(2), anim: "idle", pos: [-2.2, 0.45], olhar: 62 },
    { de: IN(4), anim: "interact-right", pos: [-2.6, -0.5], olhar: -62 }, { de: tOrdem + 0.4, anim: "idle", pos: [-2.6, -0.5], olhar: -40 },
    { de: IN(5), anim: "idle", pos: [-2.2, 0.45], olhar: 62 }, { de: tFechar, anim: "emote-yes", pos: [-2.2, 0.45], olhar: 35 },
  ];
  const ATOS_CLIENTE = [
    { de: 0, anim: "idle", pos: [0, -0.9], olhar: 8 }, { de: tCheio, anim: "emote-no", pos: [0, -0.9], olhar: 0 },
    { de: IN(4), anim: "idle", pos: [0, -0.9], olhar: 0 }, { de: tFechar, anim: "emote-yes", pos: [0, -0.9], olhar: 0 },
  ];
  const ATOS_GARCOM = [
    { de: 0, anim: "walk", rota: [[1.45, 0.45], NA_MESA], ate: 0.5 }, { de: tServe + 0.3, anim: "idle", pos: NA_MESA, olhar: -62 },
    { de: IN(2) - 0.1, anim: "walk", rota: [NA_MESA, [5.2, 1.1]], ate: IN(2) + 0.9 },
    { de: tBaratos - 0.9, anim: "walk", rota: [[5.0, 1.1], NA_MESA], ate: tBaratos + 0.2 }, { de: tBaratos + 0.2, anim: "idle", pos: NA_MESA, olhar: -62 },
    { de: tNobre3 - 1.1, anim: "walk", rota: [NA_MESA, [5.2, 1.1], [5.0, 1.1], NA_MESA], ate: tNobre3 + 0.5 }, { de: tNobre3 + 0.5, anim: "idle", pos: NA_MESA, olhar: -62 },
    { de: tCheio + 0.8, anim: "walk", rota: [NA_MESA, [5.2, 1.1]], ate: tCheio + 1.9 },
    ...[[[-3.5, 0], [-2.15, 0], tDecidir - 0.1, PARADAS[0]], [[-2.15, 0], [0, 0], PARADAS[0], PARADAS[1]], [[0, 0], [2.15, 0], PARADAS[1], PARADAS[2]], [[2.15, 0], [3.7, 0], PARADAS[2], PARADAS[2] + 0.5]]
      .map(([a, b, de, ate]) => ({ de, anim: "walk", rota: [[CAL[0] + a[0], CAL[1]], [CAL[0] + b[0], CAL[1]]], ate })),
    { de: IN(5) - 0.05, anim: "walk", rota: [[5.0, 1.1], NA_MESA], ate: tNobre5 + 0.2 }, { de: tNobre5 + 0.2, anim: "idle", pos: NA_MESA, olhar: -62 },
    { de: IN(6) - 0.1, anim: "walk", rota: [NA_MESA, [5.2, 1.1]], ate: IN(6) + 0.9 },
  ];
  const garcomEm = (t) => (t < IN(2) + 0.9) || (t >= tDecidir - 0.1 && t < PARADAS[2] + 0.5) || (t >= tBaratos - 0.9 && t < tCheio - 0.1) || (t >= IN(5) - 0.05 && t < IN(6) + 0.9);
  const segurando = (t) => (t >= tDecidir - 0.1 && t < IN(5) ? (t < SERVE[4] - 0.05 ? "barato" : "nobre") : t < IN(2) + 0.2 ? "nobre" : t < tNobre3 - 0.9 ? "barato" : t < tCheio + 1.9 ? (t < tNobre3 - 0.1 ? null : "nobre") : t < tNobre5 ? "barato" : t < IN(6) ? "nobre" : null);

  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");

  // nível do prato e do medidor "SOBRA"
  const nobresNoPrato = (t) => (t >= tBaratos - 0.1 ? 0 : Math.floor(entre(t, tCome, tAguenta + 0.4) * 9));
  const baratasNoPrato = (t) => (t < tBaratos + 0.5 ? 0 : Math.floor(entre(t, tBaratos + 0.5, tCheio - 0.1) * 17));
  const NIVEIS = [[0, 0.55], [tCara - 0.3, 0.55], [tCara + 0.4, 0.1], [tBaratos, 0.12], [tCheio, 0.36], [tEng, 0.42], [tBarato5, 0.52], [tNobre5, 0.62], [tBebida, 0.72], [tLuxo + 0.5, 0.88], [tFechar, 0.96], [DUR, 0.96]];
  const nivel = (t) => { let i = 0; while (i + 1 < NIVEIS.length - 1 && t >= NIVEIS[i + 1][0]) i++; const [t0, v0] = NIVEIS[i], [t1, v1] = NIVEIS[i + 1]; return lerp(v0, v1, suave(entre(t, t0, t1))); };

  const mundo = (t) => {
    const g = garcomEm(t), q = segurando(t);
    garcom.animar(t, ATOS_GARCOM); dono.animar(t, ATOS_DONO, 0.3); cliente.animar(t, ATOS_CLIENTE, 0.7);
    garcom.obj.visible = g;
    const donoVisivel = t < IN(2) + 0.1 || (t >= IN(4) - 0.05 && t < IN(6) - 0.05); dono.obj.visible = toque.visible = donoVisivel;
    // espeto na mão do garçom, inclinado sobre o prato quando ele para
    const parado = t < IN(2) - 0.1 || (t >= tBaratos + 0.2 && t < tNobre3 - 1.1) || (t >= tNobre3 + 0.5 && t < tCheio + 0.8) || (t >= tNobre5 + 0.2 && t < IN(6) - 0.1);
    const mao = new THREE.Vector3(0.4, 0.62, 0.3).applyAxisAngle(new THREE.Vector3(0, 1, 0), garcom.obj.rotation.y).add(garcom.obj.position);
    for (const [pivo, tipo] of [[pivoNobre, "nobre"], [pivoBarato, "barato"]]) {
      pivo.visible = g && q === tipo; pivo.position.copy(mao); pivo.rotation.set(0, garcom.obj.rotation.y, 0);
      pivo.children[0].rotation.set(rad(parado ? 84 : 58), 0, 0);
    }
    // uma fatia nobre vai do espeto ao prato, aos poucos (f5)
    const kf = entre(t, tPoucos - 0.2, tPoucos + 0.45); fatia.visible = kf > 0 && kf < 1;
    fatia.position.set(lerp(mao.x - 0.3, MESA[0] + 0.15, kf), lerp(mao.y - 0.2, TOPO + 0.2, kf) + 0.5 * Math.sin(Math.PI * kf), lerp(mao.z + 0.3, MESA[1], kf));
    const nn = nobresNoPrato(t), nb = baratasNoPrato(t);
    pecasNobres.forEach((m, i) => { m.visible = i < nn; }); pecasBaratas.forEach((m, i) => { m.visible = i < nb || (t >= tPoucos + 0.45 && i === 15); });
    comidaAlto.forEach((gp, i) => { gp.visible = t >= SERVE[i]; gp.scale.setScalar(Math.max(0.001, 1.45 * voltar(entre(t, SERVE[i], SERVE[i] + 0.3)))); });
    sobremesa.visible = t >= tSobremesa; sobremesa.scale.setScalar(Math.max(0.001, voltar(entre(t, tSobremesa, tSobremesa + 0.3))));
    garrafa.visible = t >= tBebida; garrafa.scale.setScalar(Math.max(0.001, voltar(entre(t, tBebida, tBebida + 0.3))));
    // toque do dono
    const h = dono.ossos.head.getWorldPosition(new THREE.Vector3()); toque.position.set(h.x, h.y + 0.55, h.z); toque.rotation.set(0, dono.obj.rotation.y, 0);
  };

  // câmera: cada plano começa num corte; dentro dele, interpola entre duas poses
  const P = (az, el, d, alvo, fov = 40) => ({ az, el, d, alvo, fov });
  const rosto = (quem, aproxima) => (k) => {
    const h = quem.ossos.head.getWorldPosition(new THREE.Vector3());
    return P((quem.obj.rotation.y * 180) / Math.PI * 0.75, 2, lerp(3.6, aproxima, k), [h.x, h.y + 0.36, h.z], 30);
  };
  const mix = (a, b, k) => P(lerp(a.az, b.az, k), lerp(a.el, b.el, k), lerp(a.d, b.d, k), a.alvo.map((v, n) => lerp(v, b.alvo[n], k)), lerp(a.fov, b.fov, k));
  const PLANOS = [
    [0, P(-6, 4, 7.4, [0.55, 1.0, -0.1]), P(-3, 5, 6.8, [0.55, 1.0, -0.1])],
    [tNada - 0.35, rosto(dono, 3.0)],
    [IN(2), P(7, 6, 5.0, [0, 0.95, -0.4]), P(-3, 7, 4.4, [0, 0.95, -0.4])],
    [tCome, P(0, 32, 4.4, [0, 0.7, 0.1]), P(0, 38, 3.9, [0, 0.68, 0.1])],
    [IN(3), P(-9, 5, 6.4, [0.7, 1.0, 0]), P(-4, 5, 5.8, [0.7, 1.0, 0])],
    [tNobre3 - 0.3, P(12, 5, 6.0, [0.7, 1.0, 0.1]), P(6, 5, 5.4, [0.7, 1.0, 0.1])],
    [tCheio - 0.1, rosto(cliente, 3.2)],
    [IN(4), P(-16, 5, 5.6, [-3.3, 1.05, -0.5]), P(-8, 6, 5.0, [-3.3, 1.05, -0.5])],
    [tDecidir - 0.1, P(0, 85, 16.6, [CAL[0], 0, CAL[1] + 0.12]), P(0, 83, 16.2, [CAL[0], 0, CAL[1] + 0.12])],
    [IN(5), P(-8, 5, 6.4, [0.7, 1.0, 0]), P(2, 5, 5.8, [0.7, 1.0, 0])],
    [IN(6), P(9, 14, 5.4, [0, 0.85, 0.3]), P(0, 17, 4.8, [0, 0.85, 0.3])],
    [IN(7), P(0, 16, 5.6, [0, 0.85, 0.3]), P(0, 16, 4.6, [0, 0.85, 0.3])],
    [IN(8), P(-8, 5, 7.4, [0, 1.0, -0.2]), P(-2, 6, 6.6, [0, 1.0, -0.2])],
    [IN(9), P(0, 5, 6.4, [0, 1.0, -0.2]), P(0, 5, 5.6, [0, 1.0, -0.2])],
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

  const medidor = (t) => {
    const v = nivel(t), cor = `hsl(${Math.round(6 + 114 * v)}, 82%, 46%)`;
    em(L / 2, 245, 1 + 0.07 * Math.max(pulso(t, tCara + 0.4, 0.4), pulso(t, tFechar, 0.45)), 0, () => {
      retangulo(0, 0, 990, 170, 30, "#7a4318", "#2a1404", 12); retangulo(0, 0, 950, 134, 18, "#3a1c08", "#f3cf92", 5);
      escrever("SOBRA", -352, 0, 60, "#ffe4a8", "#2a1404", 8);
      retangulo(110, 0, 620, 70, 14, "#241006", "#f3cf92", 4); if (v > 0.02) retangulo(110 - 310 + (620 * v) / 2, 0, 620 * v - 10, 58, 10, cor, "#000", 0);
      for (let i = 1; i < 5; i++) retangulo(110 - 310 + (620 * i) / 5, 0, 3, 60, 1, "#00000055", "#000", 0);
    });
    if (t >= 0.8) em(L / 2, 392, surge(t, 0.8), 0, () => { retangulo(0, 0, 900, 50, 25, "rgba(42,20,4,0.78)", "#000", 0); escrever("EXEMPLO ILUSTRATIVO · NÃO É DADO DE NENHUMA CASA", 0, 2, 33, "#ffeccb", "#000", 0); });
  };

  const hud = (t) => {
    if (t >= tCara + 0.05 && t < IN(2)) selo(L / 2, 590, "CARNE CARA", 84, "#d6352c", "#ffffff", surge(t, tCara + 0.05), -4);
    if (t >= tFixo && t < tAguenta + 0.6) selo(L / 2, 530, "PREÇO FIXO", 100, "#ffd60a", "#2a1404", surge(t, tFixo), -3);
    if (t >= tBaratos && t < tNobre3 - 0.3) { const [x, y] = projetar(pivoBarato.position.x, pivoBarato.position.y + 0.9, pivoBarato.position.z); selo(Math.min(900, Math.max(180, x)), Math.max(560, y), "BARATO", 76, "#f0b86a", "#2a1404", surge(t, tBaratos)); }
    if (t >= tNobre3 && t < tCheio) { const [x, y] = projetar(pivoNobre.position.x, pivoNobre.position.y + 0.9, pivoNobre.position.z); selo(Math.min(900, Math.max(180, x)), Math.max(560, y), "NOBRE", 76, "#d6352c", "#ffffff", surge(t, tNobre3)); }
    if (t >= tCheio && t < IN(4)) { const [x, y] = projetar(cliente.obj.position.x, 3.5, cliente.obj.position.z); selo(Math.min(900, Math.max(180, x)), Math.max(560, y), "CHEIO!", 92, "#ffffff", "#d6352c", surge(t, tCheio), 5); }
    if (t >= tEng && t < tDecidir - 0.1) em(L / 2, 640, surge(t, tEng), -3, () => { retangulo(0, 0, 900, 240, 30, "#1f5a3a", "#f3d27a", 12); escrever("ENGENHARIA", 0, -52, 98, "#ffe9a8", "#000", 0); escrever("DE CARDÁPIO", 0, 54, 98, "#ffffff", "#000", 0); });
    if (t >= tDecidir - 0.1 && t < IN(5)) selo(L / 2, 535, "ENGENHARIA DE CARDÁPIO", 50, "#1f5a3a", "#ffe9a8", 1, -2);
    if (t >= SERVE[0] && t < IN(5)) MESAS_ALTO.forEach(([x, z], i) => {
      if (t < SERVE[i]) return;
      const [px, py] = projetar(CAL[0] + x - 0.56, TOPO + 0.12, CAL[1] + z), k = surge(t, SERVE[i], 0.22) + 0.25 * pulso(t, tOrdem + 0.05 + i * 0.07, 0.3);
      em(px, py, k, 0, () => { c.beginPath(); c.arc(0, 0, 38, 0, Math.PI * 2); c.fillStyle = i < 4 ? "#f0b86a" : "#d6352c"; c.fill(); c.lineWidth = 6; c.strokeStyle = "#2a1404"; c.stroke(); escrever(String(i + 1), 0, 3, 50, i < 4 ? "#2a1404" : "#ffffff", "#000", 0); });
    });
    if (t >= tBarato5 && t < IN(6)) selo(L / 2, 520, "1 · O BARATO ENCHE", 62, "#f0b86a", "#2a1404", surge(t, tBarato5), -2);
    if (t >= tNobre5 && t < IN(6)) selo(L / 2, 625, "2 · O NOBRE, AOS POUCOS", 62, "#d6352c", "#ffffff", surge(t, tNobre5), 2);
    if (t >= tVenda && t < IN(8)) selo(L / 2, 520, "3 · VENDA ADICIONAL", 70, "#2f9e44", "#ffffff", surge(t, tVenda), -3);
    if (t >= tLuxo && t < IN(7)) { const [x, y] = projetar(0.95, TOPO + 1.4, 0.45); selo(Math.min(900, Math.max(180, x)), Math.max(700, y), "DE LUXO", 62, "#d9b24a", "#2a1404", surge(t, tLuxo)); for (let i = 0; i < 5; i++) brilho(x + (hash(i) - 0.5) * 260, y + (hash(i + 3) - 0.2) * 200, 20 + 30 * hash(i + 8), pulso(t, tLuxo + hash(i + 2) * 0.5, 0.5)); }
    if (t >= tFechar && t < IN(8)) { em(L / 2, 640, surge(t, tFechar), 0, () => { c.lineWidth = 56; c.lineCap = "round"; c.lineJoin = "round"; c.strokeStyle = "#2a1404"; c.beginPath(); c.moveTo(-120, 10); c.lineTo(-30, 100); c.lineTo(130, -90); c.stroke(); c.lineWidth = 34; c.strokeStyle = "#3ddc97"; c.stroke(); }); }
    if (t >= tPreco8 && t < FIM(8) + 0.2) em(L / 2, 600, surge(t, tPreco8), -2, () => escrever("PREÇO FIXO.", 0, 0, 118, "#ffd60a", "#2a1404", 22));
    if (t >= tApetite && t < FIM(8) + 0.2) em(L / 2, 740, surge(t, tApetite), 2, () => escrever("APETITE NÃO.", 0, 0, 118, "#ffffff", "#2a1404", 22));
    if (t >= tComenta) { const k = surge(t, tComenta); em(L / 2, 640, k, -3, () => { c.beginPath(); c.roundRect(-330, -105, 660, 210, 40); c.moveTo(-60, 105); c.lineTo(-120, 175); c.lineTo(10, 105); c.fillStyle = "#ffffff"; c.fill(); c.lineWidth = 12; c.strokeStyle = "#2a1404"; c.stroke(); escrever("COMENTA AÍ", 0, 0, 100, "#d6352c", "#000", 0); }); }
    medidor(t); legenda(t);
  };

  const vinheta = (forca) => { const v = c.createRadialGradient(L / 2, A / 2, 560, L / 2, A / 2, 1250); v.addColorStop(0, "rgba(60,20,0,0)"); v.addColorStop(1, `rgba(50,16,0,${forca})`); c.fillStyle = v; c.fillRect(0, 0, L, A); };

  window.renderFrame = (f) => {
    const t = f / FPS;
    mundo(t);
    const tremor = [[tCara + 0.3, 0.1], [tNada, 0.1], [tCheio, 0.08], [tLuxo, 0.05]].reduce((s, [q, a]) => s + (t >= q && t < q + 0.3 ? a * (1 - (t - q) / 0.3) : 0), 0) * Math.sin(t * 95);
    enquadrar(pose(t), tremor);
    renderer.render(scene, camera); c.drawImage(renderer.domElement, 0, 0); vinheta(0.28);
    hud(t);
    return tela.toDataURL("image/jpeg", 0.92);
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB, corte opcional]
  const ev = []; const som = (t, nome, db = -12, fim = null) => ev.push([+t.toFixed(3), nome, db, fim === null ? null : +fim.toFixed(3)]);
  som(0.04, "swishes-and-zips/swish-soft", -13); som(0.5, "foley/foley-wood-touch", -16);
  som(tCara + 0.05, "shape-changes/transform-deflate", -13); som(tCara + 0.1, "pops/pop-medium-in", -13); som(tNada, "booms-and-bass/boom-hit-soft", -10);
  som(tFixo, "everyday-props/props-shop-bell", -12);
  for (let i = 0; i < 9; i++) som(tCome + (i * (tAguenta + 0.4 - tCome)) / 9, "foley/foley-wood-touch", -17);
  som(tBaratos - 0.4, "swishes-and-zips/swish-soft", -13);
  for (let i = 0; i < 8; i++) som(tBaratos + 0.5 + (i * (tCheio - 0.6 - tBaratos)) / 8, "pops/pop-small-bubble", -17);
  som(tNobre3 - 0.5, "whooshes/whoosh-medium-soft", -14); som(tNobre3, "pops/pop-medium-in", -14);
  som(tCheio, "tones/tone-ding-low", -13); som(tCheio + 0.05, "impacts/impact-heavy-firm", -15);
  som(IN(4) - 0.04, "swipes/swipe-fast-firm", -13); som(tDecidir - 0.1, "swishes-and-zips/swish-soft", -14); SERVE.forEach((x) => som(x, "pops/pop-small-bubble", -15)); som(tOrdem, "tones/tone-ding-mid", -15);
  som(tEng, "pops/pop-medium-in", -12); som(tEng + 0.05, "shimmers/shimmer-short-soft", -17);
  som(tBarato5, "tones/tone-step-1", -14); som(tNobre5, "tones/tone-step-2", -14); som(tPoucos, "pops/pop-small-bubble", -14);
  som(tVenda, "tones/tone-step-3", -13); som(tBebida, "foley/foley-glass-touch", -12); som(tSobremesa, "pops/pop-small-bubble", -13);
  som(tLuxo, "shimmers/shimmer-medium-sparkle", -12); som(tLuxo + 0.25, "money/money-register", -13);
  som(tFechar, "notifications/notification-success-warm", -14);
  som(tPreco8, "impacts/impact-heavy-firm", -14); som(tApetite, "impacts/impact-heavy-firm", -13); som(tPlaneja, "tones/tone-ding-mid", -16);
  som(tComenta, "pops/pop-medium-in", -12); som(FIM(9) + 0.1, "everyday-props/props-shop-bell", -10);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
