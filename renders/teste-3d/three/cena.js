// Lê ../cena.json e desenha um quadro por chamada (window.renderFrame), sem relógio: o mesmo quadro sai sempre igual.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

const rad = (g) => (g * Math.PI) / 180;
const lerp = (a, b, k) => a + (b - a) * k;
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const hex = (h) => new THREE.Color(h);
function vestir(mesh, cab) {
  const m = mesh.material = mesh.material.clone();
  const roupa = mesh.userData.roupa;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, {
      cTunica: { value: hex(roupa.tunica) }, cCalca: { value: hex(roupa.calca) }, cSapato: { value: hex(roupa.sapato) },
      cGola: { value: hex(roupa.gola) }, cCabelo: { value: hex(roupa.cabelo) }, yCalca: { value: roupa.y_calca },
      ySapato: { value: roupa.y_sapato }, ehCabeca: { value: cab ? 1 : 0 },
      cCinto: { value: hex(roupa.cinto) }, yCinto: { value: roupa.y_cinto } });
    sh.vertexShader = "varying float vY;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvY = position.y;");
    sh.fragmentShader = "varying float vY; uniform vec3 cTunica, cCalca, cSapato, cGola, cCabelo; uniform float yCalca, ySapato, ehCabeca, yCinto; uniform vec3 cCinto;\n" +
      sh.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
        { vec2 uv = vMapUv; float lum = dot(diffuseColor.rgb, vec3(0.333)) ;
          float px = uv.x * 512.0, py = uv.y * 512.0;
          if (ehCabeca > 0.5) {
            if (px < 64.0 && py >= 256.0 && py < 384.0) diffuseColor.rgb = cCabelo * (lum / 0.42);
          } else {
            if (px >= 224.0 && px < 256.0 && py >= 384.0) {
              vec3 alvo = vY < ySapato ? cSapato : (vY < yCalca ? cCalca : (abs(vY - yCinto) < 0.009 ? cCinto : cTunica));
              diffuseColor.rgb = alvo * (lum / 0.045);
            } else if (px >= 448.0 && py >= 384.0) { diffuseColor.rgb = cGola * (lum / 0.85); }
            else if (px >= 448.0 && py >= 256.0 && py < 384.0) { diffuseColor.rgb = cGola * 0.9; }
          } }`);
  };
}

function tingir(mesh, tinta) {  // troca a cor da peça mantendo o sombreado da textura (ex.: telhado verde -> palha)
  const m = mesh.material = mesh.material.clone();
  m.onBeforeCompile = (sh) => {
    sh.uniforms.cTinta = { value: new THREE.Color(tinta.cor) };
    sh.uniforms.refTinta = { value: tinta.ref };
    sh.fragmentShader = "uniform vec3 cTinta; uniform float refTinta;\n" + sh.fragmentShader.replace("#include <map_fragment>",
      "#include <map_fragment>\n diffuseColor.rgb = cTinta * (dot(diffuseColor.rgb, vec3(0.333)) / refTinta);");
  };
}

function proporcionar(o, prop) {  // depois do mixer: a animação reescreve escala e posição dos ossos
  const osso = (n) => o.getObjectByName(n);
  for (const n of ["leg-left", "leg-right"]) osso(n).scale.y *= prop.pernas;
  osso("torso").scale.y *= prop.tronco;
  for (const n of ["arm-left", "arm-right"]) osso(n).scale.y /= prop.tronco;
  const h = osso("head"); h.scale.y /= prop.tronco; h.scale.multiplyScalar(prop.cabeca);
}

async function iniciar() {
  const cena = await (await fetch("../cena.json")).json();
  const { largura, altura, fps } = cena.video;
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(largura, altura);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  // "neutro" (Khronos PBR Neutral) preserva matiz e saturação do céu e dos modelos; ACES dessatura sob o composer
  renderer.toneMapping = (cena.acabamento || {}).tom === "neutro" ? THREE.NeutralToneMapping : THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = (cena.acabamento || {}).exposicao || 1;
  renderer.shadowMap.enabled = true;
  const acab = cena.acabamento || {};
  // sombra de borda macia: VSM aceita raio de desfoque; sem acabamento, PCF suave como antes
  renderer.shadowMap.type = acab.sombra_suave ? THREE.VSMShadowMap : THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(cena.ceu);
  const camera = new THREE.PerspectiveCamera(cena.camera.fov, largura / altura, 0.1, 200);

  const sol = new THREE.DirectionalLight(cena.luz.sol.cor, cena.luz.sol.intensidade);
  sol.position.set(...cena.luz.sol.direcao);
  sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 0.5, far: 40 });
  sol.shadow.bias = -0.0005;
  if (acab.sombra_suave) { sol.shadow.radius = acab.sombra_suave.raio; sol.shadow.blurSamples = acab.sombra_suave.amostras; }
  scene.add(sol);
  const amb = cena.luz.ambiente;
  scene.add(new THREE.HemisphereLight(amb.ceu, amb.chao, amb.intensidade));

  const chao = new THREE.Mesh(
    new THREE.PlaneGeometry(cena.chao.tamanho, cena.chao.tamanho),
    new THREE.MeshStandardMaterial({ color: cena.chao.cor, roughness: 1 })
  );
  chao.rotation.x = -Math.PI / 2;
  chao.receiveShadow = true;
  scene.add(chao);
  for (const m of cena.chao.manchas) {
    const d = new THREE.Mesh(new THREE.CircleGeometry(m.raio, 48), new THREE.MeshStandardMaterial({ color: m.cor, roughness: 1 }));
    d.rotation.x = -Math.PI / 2;
    d.position.set(m.centro[0], 0.003, m.centro[1]);
    d.receiveShadow = true;
    scene.add(d);
  }

  const loader = new GLTFLoader();
  const cache = new Map();
  const carregar = async (url) => {
    if (!cache.has(url)) cache.set(url, loader.loadAsync("../assets/" + url));
    return cache.get(url);
  };
  const sombras = (o) => o.traverse((n) => { if (n.isMesh) { n.castShadow = true; n.receiveShadow = true; } });

  for (const p of cena.props) {
    const g = (await carregar(p.modelo)).scene.clone(true);
    g.position.set(...p.pos);
    g.rotation.y = rad(p.rot || 0);
    g.scale.setScalar(p.escala || 1);
    if (p.tinta) g.traverse((n) => { if (n.isMesh) tingir(n, p.tinta); });
    sombras(g);
    scene.add(g);
  }

  const personagens = [];
  for (const c of cena.personagens) {
    const gltf = await carregar(c.modelo);
    const obj = gltf.scene;
    if (c.roupa) obj.traverse((n) => { if (n.isMesh) { n.userData.roupa = c.roupa; vestir(n, /head/.test(n.name)); } });
    sombras(obj);
    scene.add(obj);
    const mixer = new THREE.AnimationMixer(obj);
    const clips = Object.fromEntries(gltf.animations.map((a) => [a.name, a]));
    personagens.push({ c, obj, mixer, clips });
  }

  const fogos = cena.efeitos.filter((e) => e.tipo === "fogo").map((e) => {
    const grupo = new THREE.Group();
    const geo = new THREE.IcosahedronGeometry(1, 0);
    // cor acima de 1 (HDR) faz só o fogo passar do limiar do bloom
    const mats = e.cores.map((cor) => new THREE.MeshBasicMaterial({ color: new THREE.Color(cor).multiplyScalar(acab.fogo_hdr || 1) }));
    const parts = Array.from({ length: e.particulas }, () => { const m = new THREE.Mesh(geo, mats[0]); grupo.add(m); return m; });
    const luz = new THREE.PointLight(e.luz.cor, 0, 6);
    luz.position.set(e.centro[0], e.centro[1] + 0.3, e.centro[2]);
    scene.add(grupo, luz);
    return { e, parts, mats, luz };
  });

  let composer = null;
  if (acab.ao || acab.bloom) {
    composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(largura, altura, { type: THREE.HalfFloatType, samples: 2 }));
    composer.addPass(new RenderPass(scene, camera));
    if (acab.ao) {
      const k = acab.ao_meia_resolucao ? 0.5 : 1;
      const ao = new GTAOPass(scene, camera, largura * k, altura * k);
      ao.updateGtaoMaterial({ radius: acab.ao.raio, samples: acab.ao.amostras, distanceExponent: 1, thickness: 1, scale: 1 });
      ao.blendIntensity = acab.ao.intensidade;
      composer.addPass(ao);
    }
    if (acab.bloom) composer.addPass(new UnrealBloomPass(new THREE.Vector2(largura, altura), acab.bloom.forca, acab.bloom.raio, acab.bloom.limiar));
    composer.addPass(new OutputPass());
  }

  window.renderFrame = (f) => {
    const t = f / fps;
    for (const { c, obj, mixer, clips } of personagens) {
      const a = c.acoes.find((x) => t >= x.de && t < x.ate) || c.acoes[c.acoes.length - 1];
      if (a.caminho) {
        const k = Math.min(1, (t - a.de) / (a.ate - a.de));
        const [p0, p1] = a.caminho;
        obj.position.set(lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k), lerp(p0[2], p1[2], k));
        obj.rotation.y = Math.atan2(p1[0] - p0[0], p1[2] - p0[2]);
      } else {
        obj.position.set(...a.pos);
        obj.rotation.y = rad(a.olhar || 0);
      }
      const clip = clips[a.anim];
      mixer.stopAllAction();
      const act = mixer.clipAction(clip);
      act.play();
      act.time = (t - a.de) % clip.duration;
      mixer.update(0);
      if (c.proporcao) { proporcionar(obj, c.proporcao); obj.position.y += 0.176 * (c.proporcao.pernas - 1); }
    }
    for (const { e, parts, mats, luz } of fogos) {
      const ativo = t >= e.de;
      parts.forEach((m, i) => {
        if (!ativo) { m.visible = false; return; }
        const fase = ((t - e.de) / e.vida + hash(i)) % 1;
        const nasceu = t - e.de >= hash(i) * e.vida;
        m.visible = nasceu;
        const x = e.centro[0] + (hash(i + 10) * 2 - 1) * e.espalhar[0] * (1 - fase * 0.6);
        const z = e.centro[2] + (hash(i + 20) * 2 - 1) * e.espalhar[1];
        m.position.set(x, e.centro[1] + fase * e.subida, z);
        m.scale.setScalar(lerp(e.tamanho[0], e.tamanho[1], fase));
        m.rotation.set(hash(i + 30) * 6 + fase * 3, hash(i + 40) * 6 + fase * 2, 0);
        m.material = mats[Math.min(mats.length - 1, Math.floor(fase * mats.length))];
      });
      luz.intensity = ativo ? e.luz.intensidade * (acab.luz_fogo_mult || 1) * (0.8 + 0.2 * Math.sin(t * 23) * Math.sin(t * 7.3)) : 0;
    }
    const cam = cena.camera;
    const az = rad(lerp(cam.azimute[0], cam.azimute[1], t / cena.video.duracao));
    camera.position.set(cam.alvo[0] + cam.raio * Math.sin(az), cam.altura, cam.alvo[2] + cam.raio * Math.cos(az));
    camera.lookAt(...cam.alvo);
    if (composer) composer.render(); else renderer.render(scene, camera);
    return renderer.domElement.toDataURL("image/jpeg", 0.93);
  };
  window.pronto = true;
}

iniciar().catch((err) => { window.erro = String(err.stack || err); });
