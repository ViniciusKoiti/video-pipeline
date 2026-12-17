// Piloto (sem ADR): a onça com um felino já animado de biblioteca, no lugar do rig procedural do onca-na-choca.
// NÃO PUBLICAR: o modelo "Black Panther" (Google Data Arts Team, "3 Dreams of Black") é CC BY-NC-SA 3.0, não comercial
// (github.com/dataarts/3-dreams-of-black, deploy/files/models/LICENSE.txt). O "CC-BY 3.0" do Poly Pizza está errado. Ele só traz um ciclo
// de corrida de 0,46 s feito com 12 formas (sem esqueleto); não existe clipe de andar. A pelagem de onça é pintada no
// shader (dourado, ventre claro e rosetas por ruído celular no espaço do modelo). A passada segue a distância: a pata
// no chão recua ~290 unidades/s no modelo (medido nos vértices), ou seja, 2,9 m/s na escala de 2 m de corpo.
// Tudo sai de t = f/30.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const L = 1080, A = 1920, FPS = 30, DUR = 2.5;
const lim = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, k) => a + (b - a) * k;
const suave = (k) => k * k * (3 - 2 * k);
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const ESCALA = 0.01; // o modelo tem ~203 unidades de comprimento: 2 m com a cauda
const V = 2.9; // m/s em que a pata no chão não desliza
const CICLO = 0.4583;

async function iniciar() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(L, A);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const CEU = new THREE.Color("#d7d2bd");
  scene.background = CEU; scene.fog = new THREE.Fog(CEU, 9, 28);
  const camera = new THREE.PerspectiveCamera(38, L / A, 0.05, 80);
  const sol = new THREE.DirectionalLight("#fff0d0", 2.8);
  sol.position.set(-3, 7, 4); sol.target.position.set(0, 0, 0);
  sol.castShadow = true; sol.shadow.mapSize.set(1536, 1536); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  Object.assign(sol.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 25 });
  scene.add(sol, sol.target, new THREE.HemisphereLight("#f4f0e0", "#7a6a40", 1.4));

  // chão de capim seco (canvas)
  const tex = (() => {
    const c = document.createElement("canvas"); c.width = c.height = 512; const p = c.getContext("2d");
    p.fillStyle = "#a89a5a"; p.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 2600; i++) { const k = hash(i); p.fillStyle = `hsl(${48 + 14 * hash(i + 7)}, ${30 + 20 * k}%, ${38 + 22 * hash(i + 3)}%)`; p.fillRect(hash(i + 1) * 512, hash(i + 2) * 512, 2, 6 + 8 * k); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(14, 14); t.anisotropy = 4; return t;
  })();
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshLambertMaterial({ map: tex }));
  chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; scene.add(chao);

  const loader = new GLTFLoader();
  const prop = async (arquivo, pos, rotY, altura) => {
    const g = (await loader.loadAsync(`./town/${arquivo}`)).scene;
    g.traverse((n) => { if (n.isMesh) { n.material = new THREE.MeshLambertMaterial({ map: n.material.map, color: n.material.color }); n.castShadow = n.receiveShadow = true; } });
    const caixa = new THREE.Box3().setFromObject(g); g.scale.setScalar(altura / (caixa.max.y - caixa.min.y));
    g.position.set(...pos); g.rotation.y = rotY; scene.add(g);
  };
  for (const [x, z, h, r] of [[-5.5, -4.5, 4.6, 0], [-2.2, -6.5, 5.2, 1], [1.8, -5.2, 4.2, 2], [5.2, -6.8, 5.0, 3], [8.5, -4.0, 4.4, 4], [-8.5, -3.5, 4.8, 5]])
    await prop(r % 2 ? "tree-high-round.glb" : "tree.glb", [x, 0, z], r, h);
  for (const [x, z, h] of [[-2.8, 1.2, 0.35], [0.6, -1.7, 0.45], [3.9, 1.0, 0.3], [6.5, -1.4, 0.5], [-5.6, -0.9, 0.4]]) await prop("rock-small.glb", [x, 0, z], x, h);

  // onça
  const gltf = await loader.loadAsync("./pacotes/polypizza-pantera/black-panther.glb");
  const onca = gltf.scene; scene.add(onca);
  onca.scale.setScalar(ESCALA);
  onca.traverse((n) => {
    if (!n.isMesh) return;
    n.castShadow = n.receiveShadow = true; n.frustumCulled = false;
    const m = n.material;
    m.onBeforeCompile = (sh) => {
      sh.vertexShader = "varying vec3 vObj;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvObj = transformed;");
      sh.fragmentShader = `varying vec3 vObj;
        vec3 h3(vec3 p) { p = vec3(dot(p, vec3(127.1, 311.7, 74.7)), dot(p, vec3(269.5, 183.3, 246.1)), dot(p, vec3(113.5, 271.9, 124.6))); return fract(sin(p) * 43758.5453); }
        vec2 celula(vec3 p) { vec3 i = floor(p), f = fract(p); float d1 = 9.0, d2 = 9.0;
          for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
            vec3 g = vec3(x, y, z); vec3 o = h3(i + g); float d = length(g + o - f);
            if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
          return vec2(d1, d2); }
        ` + sh.fragmentShader.replace("#include <color_fragment>", `#include <color_fragment>
        { bool olho = vColor.r > 0.5;
          vec3 nObj = normalize(cross(dFdx(vObj), dFdy(vObj))); if (!gl_FrontFacing) nObj = -nObj;
          float ventre = smoothstep(-0.25, -0.7, nObj.y);
          vec3 base = mix(vec3(0.78, 0.55, 0.22), vec3(0.93, 0.86, 0.70), ventre);
          vec2 c = celula(vObj / 9.0);
          float anel = smoothstep(0.17, 0.12, abs(c.x - 0.36)) * step(0.0, c.y - c.x - 0.04);
          float miolo = smoothstep(0.24, 0.16, c.x) * 0.25;
          vec3 pelo = base * (1.0 - miolo) * (1.0 - 0.85 * anel * (1.0 - 0.6 * ventre));
          diffuseColor.rgb = olho ? vec3(0.85, 0.62, 0.12) : pelo; }`);
    };
  });
  const mixer = new THREE.AnimationMixer(onca);
  const corrida = mixer.clipAction(gltf.animations[0]); corrida.play();

  // trajeto: corre da esquerda para a direita, em diagonal leve rumo à câmera
  const X0 = -3.6, Z0 = -1.6, RUMO = 0.38; // rad: em diagonal rumo à câmera
  const pos = (t) => { const s = V * t; return [X0 + s * Math.cos(RUMO), Z0 + s * Math.sin(RUMO)]; };

  window.total = Math.round(DUR * FPS);
  window.eventos = [];
  window.info = { modelo: "Black Panther (Google Data Arts Team, CC BY-NC-SA 3.0, não comercial)", v_ms: V, ciclo_s: CICLO, passada_m: +(V * CICLO).toFixed(3) };
  window.renderFrame = (f) => {
    const t = f / FPS;
    const [x, z] = pos(t);
    onca.position.set(x, 0.04, z);
    onca.rotation.y = Math.PI / 2 - RUMO; // o modelo olha para +z
    corrida.time = ((V * t) / (V * CICLO) * CICLO) % CICLO; // a fase segue a distância (aqui, velocidade constante)
    mixer.update(0);
    // câmera baixa ao lado, acompanhando com atraso e aproximando
    const k = suave(lim(t / DUR));
    const cx = x - 0.35 * Math.cos(RUMO), cz = z - 0.35 * Math.sin(RUMO); // centro do corpo (a origem do modelo fica no peito)
    camera.position.set(lerp(cx - 1.6, cx - 0.6, k), lerp(0.95, 0.7, k), lerp(cz + 7.4, cz + 5.6, k));
    camera.lookAt(cx + 0.2, 0.5, cz);
    renderer.render(scene, camera);
    return renderer.domElement.toDataURL("image/jpeg", 0.92);
  };
  window.pronto = true;
}

iniciar().catch((e) => { console.error(e); window.erro = String(e.stack || e); });
