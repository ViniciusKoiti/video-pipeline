// Salão da churrascaria: panorama CC0 do Poly Haven (warm_restaurant_night) com o branco corrigido, usado como fundo
// desfocado e como luz de reflexo; por cima, uma luz principal quente com sombra e um contraluz.
import * as THREE from "three";
import { RGBELoader } from "three/addons/loaders/RGBELoader.js";
import { GroundedSkybox } from "three/addons/objects/GroundedSkybox.js";
import { L, A } from "./util.js";

export async function prepararLuz(scene, escala = 1) {
  const W = Math.round(L * escala), H = Math.round(A * escala);
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.setClearColor(0x000000, 0);

  const hdr = await new RGBELoader().setDataType(THREE.FloatType).loadAsync("./pacotes/polyhaven/hdris/warm_restaurant_night_4k.hdr");
  const d = hdr.image.data; // branco corrigido: a foto tem temperatura muito laranja
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i] * 0.84, g = d[i + 1] * 1.06, b = d[i + 2] * 1.9 + d[i + 1] * 0.17;
    d[i] = r; d[i + 1] = g; d[i + 2] = b;
  }
  hdr.needsUpdate = true; hdr.mapping = THREE.EquirectangularReflectionMapping;
  const pm = new THREE.PMREMGenerator(renderer); pm.compileEquirectangularShader();
  // ambiente da luz: o salão mais dois painéis claros (janela e softbox), que dão brilho aos olhos e à carne
  const amb = new THREE.Scene();
  const esfera = new THREE.Mesh(new THREE.SphereGeometry(50, 48, 24), new THREE.MeshBasicMaterial({ map: hdr, side: THREE.BackSide }));
  hdr.wrapS = THREE.RepeatWrapping; amb.add(esfera);
  const painel = (x, y, z, w, h, cor, f) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(cor).multiplyScalar(f), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 1, 0); amb.add(m);
  };
  painel(7, 8, 12, 7, 7, "#fff1dd", 11); painel(-13, 5, 5, 4, 8, "#ffe2bd", 4); painel(3, 7, -14, 10, 4, "#ffd09a", 5);
  const env = pm.fromScene(amb, 0.01, 0.1, 100).texture;
  scene.environment = env; scene.environmentIntensity = 0.62;

  // reflexo da córnea: uma janela só; com o salão inteiro o olho vira bola de vidro
  const ambOlho = new THREE.Scene(); ambOlho.background = new THREE.Color("#0a0706");
  const janela = (x, y, z, w, h, f) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff6ea").multiplyScalar(f), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); ambOlho.add(m); };
  janela(4.5, 5.5, 9, 3.2, 3.2, 26); janela(-9, 2, 6, 1.2, 4, 5);
  const envOlho = pm.fromScene(ambOlho, 0, 0.1, 100).texture;

  const fundo = new THREE.Scene();
  const mapa = hdr.clone(); mapa.mapping = THREE.UVMapping; mapa.colorSpace = THREE.LinearSRGBColorSpace; mapa.needsUpdate = true;
  const ceu = new GroundedSkybox(mapa, 1.55, 11, 64); ceu.position.y = 1.55 - 0.001; ceu.rotation.y = ((Number(new URLSearchParams(location.search).get("ceu") ?? -25)) * Math.PI) / 180;
  ceu.material.toneMapped = true; ceu.material.color.setScalar(0.85);
  fundo.add(ceu);

  const sol = new THREE.DirectionalLight("#ffeedd", 2.3);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0005; sol.shadow.normalBias = 0.012; sol.shadow.radius = 4;
  const contra = new THREE.DirectionalLight("#ffb877", 1.5);
  const enche = new THREE.HemisphereLight("#fff0df", "#7a4526", 0.55);
  scene.add(sol, sol.target, contra, contra.target, enche);
  // a luz acompanha o alvo da câmera para a sombra usar bem o mapa
  const mirar = (alvo, raio = 1.6, lado = 1) => {
    sol.target.position.copy(alvo); sol.position.set(alvo.x + 2.2 * lado, alvo.y + 3.6, alvo.z + 3.4);
    Object.assign(sol.shadow.camera, { left: -raio, right: raio, top: raio, bottom: -raio, near: 0.5, far: 11 }); sol.shadow.camera.updateProjectionMatrix();
    contra.target.position.copy(alvo); contra.position.set(alvo.x - 2.4 * lado, alvo.y + 2.2, alvo.z - 2.6);
    sol.target.updateMatrixWorld(); contra.target.updateMatrixWorld();
  };
  return { renderer, giro: Number(new URLSearchParams(location.search).get("ceu") ?? -25), envOlho, fundo, ceu, sol, contra, enche, mirar };
}

// chão invisível que só recebe sombra (o piso que se vê é o do panorama)
export function chaoDeSombra() {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.ShadowMaterial({ opacity: 0.45, color: "#1a0a02" }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.002; m.receiveShadow = true; return m;
}

// desenha o fundo em um quarto do tamanho e desfoca: economiza CPU e separa os personagens do salão
export function pintarFundo(renderer, fundo, camera, c, desfoque = 11, escala = 1) {
  const W = Math.round(L * escala), H = Math.round(A * escala), w = Math.round(L / 4), h = Math.round(A / 4); desfoque *= escala;
  renderer.setViewport(0, 0, w, h); renderer.setScissor(0, 0, w, h); renderer.setScissorTest(true);
  renderer.clear(); renderer.render(fundo, camera);
  c.save(); c.filter = `blur(${desfoque}px)`;
  const m = desfoque * 1.5; // sobra nas bordas para o desfoque não clarear o contorno
  c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(renderer.domElement, 0, H - h, w, h, -m, -m, W + 2 * m, H + 2 * m);
  c.restore();
  renderer.setScissorTest(false); renderer.setViewport(0, 0, W, H);
}
