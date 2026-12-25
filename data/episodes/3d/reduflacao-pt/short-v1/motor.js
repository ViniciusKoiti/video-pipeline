// Motor (cópia do pipoca-isca-pt, sem a foto da sala): renderizador, luz do mercado e lente. Cada quadro é a média de várias passadas com a câmera deslocada dentro da
// abertura (foco de verdade, bordas lisas e rastro da câmera nos giros), somadas em ponto flutuante.
import * as THREE from "three";
import { L, A, rad } from "./util.js";

const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };

export async function prepararMotor(scene, escala, amostras) {
  const W = Math.round(L * escala), H = Math.round(A * escala);
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false;

  const pm = new THREE.PMREMGenerator(renderer);
  const amb = new THREE.Scene(); amb.add(new THREE.Mesh(new THREE.SphereGeometry(50, 48, 24), new THREE.MeshBasicMaterial({ color: "#b9b2a4", side: THREE.BackSide })));
  const painel = (cena, x, y, z, w, h, cor, f, alvo = [0, 1, 0]) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(cor).multiplyScalar(f), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(...alvo); cena.add(m); };
  painel(amb, 8, 8, 11, 7, 7, "#fff3e4", 9); painel(amb, -8, 8, -11, 7, 7, "#fff3e4", 9); painel(amb, -13, 5, 4, 4, 8, "#ffd9b0", 3.5); painel(amb, 13, 5, -4, 4, 8, "#ffd9b0", 3.5);
  scene.environment = pm.fromScene(amb, 0.01, 0.1, 100).texture; scene.environmentIntensity = 0.55;
  // reflexo do olho: uma janela clara para cada lado do balcão
  const ambOlho = new THREE.Scene(); ambOlho.background = new THREE.Color("#0a0706");
  for (const s of [1, -1]) { painel(ambOlho, 4.5 * s, 5.5, 9 * s, 3.2, 3.2, "#fff6ea", 9, [0, 0, 0]); painel(ambOlho, -9 * s, 2, 6 * s, 1.2, 4, "#fff6ea", 2, [0, 0, 0]); }
  const envOlho = pm.fromScene(ambOlho, 0, 0.1, 100).texture;

  const sol = new THREE.DirectionalLight("#fff0e0", 2.1);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0005; sol.shadow.normalBias = 0.012; sol.shadow.radius = 5;
  const contra = new THREE.DirectionalLight("#ffe2b8", 1.5), enche = new THREE.HemisphereLight("#ffffff", "#8c7a64", 0.7);
  const rosto = new THREE.DirectionalLight("#fff1e2", 0.85); // vem da câmera, sem sombra: abre o rosto debaixo da aba e do contraluz
  scene.add(sol, sol.target, contra, contra.target, enche, rosto, rosto.target);
  // luz = de que lado vem a principal, em graus (0 = do lado do cliente, 180 = do lado do atendente)
  const mirar = (alvo, graus, raio = 1.25, altura = 2.9) => {
    const s = Math.sin(rad(graus)), c = Math.cos(rad(graus));
    sol.target.position.copy(alvo); sol.position.set(alvo.x + 3.6 * s, alvo.y + altura, alvo.z + 3.6 * c);
    Object.assign(sol.shadow.camera, { left: -raio, right: raio, top: raio, bottom: -raio, near: 0.5, far: 11 }); sol.shadow.camera.updateProjectionMatrix();
    contra.target.position.copy(alvo); contra.position.set(alvo.x - 3 * s, alvo.y + 2.2, alvo.z - 3 * c);
    sol.target.updateMatrixWorld(); contra.target.updateMatrixWorld();
  };

  const passada = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 0 });
  const soma = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
  const plana = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), tela = new THREE.Scene(); tela.add(quad); quad.frustumCulled = false;
  const vs = "varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }";
  const somar = new THREE.ShaderMaterial({ uniforms: { t: { value: passada.texture }, p: { value: 1 } }, vertexShader: vs, fragmentShader: "uniform sampler2D t; uniform float p; varying vec2 u; void main(){ gl_FragColor = vec4(min(texture2D(t, u).rgb, vec3(14.0)) * p, 1.0); }", blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, toneMapped: false });
  const revelar = new THREE.ShaderMaterial({ uniforms: { t: { value: soma.texture } }, vertexShader: vs, fragmentShader: "uniform sampler2D t; varying vec2 u; void main(){ gl_FragColor = vec4(texture2D(t, u).rgb, 1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}", depthTest: false, depthWrite: false });
  const lente = Array.from({ length: amostras }, (_, i) => { const r = Math.sqrt((i + 0.5) / amostras), g = i * 2.39996; return [r * Math.cos(g), r * Math.sin(g), halton(i + 1, 2) - 0.5, halton(i + 1, 3) - 0.5, (halton(i + 1, 5) - 0.5)]; });

  // poseDe(dt) devolve a câmera dt quadros adiante (só a câmera deixa rastro)
  const aplicar = (camera, c, ox = 0, oy = 0) => {
    const pos = new THREE.Vector3(...c.pos), alvo = new THREE.Vector3(...c.alvo), fr = alvo.clone().sub(pos).normalize();
    const cima = new THREE.Vector3(...(c.cima || [0, 1, 0])).applyAxisAngle(fr, rad(c.gira || 0));
    const dir = new THREE.Vector3().crossVectors(fr, cima).normalize(), alto = new THREE.Vector3().crossVectors(dir, fr);
    const foco = pos.clone().addScaledVector(fr, c.foco), ab = c.abertura ?? 0.008;
    camera.up.copy(cima); camera.fov = c.fov; camera.position.copy(pos).addScaledVector(dir, ox * ab).addScaledVector(alto, oy * ab);
    camera.lookAt(foco); camera.updateMatrixWorld(true);
  };
  const desenhar = (camera, poseDe) => {
    renderer.shadowMap.needsUpdate = true; const c0 = poseDe(0); rosto.position.set(...c0.pos); rosto.target.position.set(...c0.alvo); rosto.updateMatrixWorld(); rosto.target.updateMatrixWorld();
    renderer.setRenderTarget(soma); renderer.setClearColor(0x000000, 0); renderer.autoClear = true; renderer.clear();
    for (const [ox, oy, jx, jy, dt] of lente) {
      aplicar(camera, poseDe(dt * 0.6), ox, oy); camera.setViewOffset(W, H, jx, jy, W, H);
      renderer.setRenderTarget(passada); renderer.autoClear = true; renderer.render(scene, camera);
      renderer.setRenderTarget(soma); renderer.autoClear = false; quad.material = somar; somar.uniforms.p.value = 1 / lente.length; renderer.render(tela, plana);
    }
    camera.clearViewOffset(); aplicar(camera, poseDe(0));
    renderer.setRenderTarget(null); renderer.autoClear = true; quad.material = revelar; renderer.render(tela, plana);
  };
  return { renderer, envOlho, mirar, desenhar, aplicar, sol, W, H };
}
