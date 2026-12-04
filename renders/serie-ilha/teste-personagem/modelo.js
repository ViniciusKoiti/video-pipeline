// Inspeção das malhas do TripoSR: folha (entrada, quatro ângulos e close) e giro. window.folha() e window.giro(f).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
const cena = new THREE.Scene(); cena.background = new THREE.Color("#8fb8d6");
cena.add(new THREE.AmbientLight(0xffffff, 2.5));
const sol = new THREE.DirectionalLight(0xfff4e4, 1.5); sol.position.set(-1.5, 2, 4); cena.add(sol);
const cam = new THREE.PerspectiveCamera(22, 1, 0.01, 50);

async function carregar(nome) {
  const g = (await new GLTFLoader().loadAsync(`./saida/triposr/${nome}.glb`)).scene;
  g.traverse((o) => {
    if (!o.isMesh) return;
    const c = o.geometry.attributes.color, cor = new THREE.Color();
    for (let i = 0; i < c.count; i++) { cor.setRGB(c.getX(i), c.getY(i), c.getZ(i), THREE.SRGBColorSpace); c.setXYZ(i, cor.r, cor.g, cor.b); }
    o.geometry.computeVertexNormals();
    o.material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 });
  });
  const deitado = new THREE.Group(); deitado.rotation.x = -Math.PI / 2; deitado.add(g);
  const virado = new THREE.Group(); virado.rotation.y = -Math.PI / 2; virado.add(deitado);
  virado.updateMatrixWorld(true);
  const caixa = new THREE.Box3().setFromObject(virado, true), centro = caixa.getCenter(new THREE.Vector3()), tam = caixa.getSize(new THREE.Vector3());
  virado.position.sub(centro);
  const eixo = new THREE.Group(); eixo.add(virado);
  return { eixo, alt: tam.y };
}
const modelos = {}; for (const n of ["s1002", "s1000"]) modelos[n] = await carregar(n);
const entradas = {}; for (const n of ["s1002", "s1000"]) { const i = new Image(); i.src = `./saida/triposr/${n}-entrada.png`; await i.decode(); entradas[n] = i; }

function ver(nome, graus, w, h, close) {
  const m = modelos[nome];
  cena.add(m.eixo); m.eixo.rotation.y = THREE.MathUtils.degToRad(graus);
  gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  const meia = Math.tan(THREE.MathUtils.degToRad(11));
  const alvoY = close ? m.alt * (nome === "s1002" ? 0.25 : 0.38) : 0;
  const quadro = close ? m.alt * (nome === "s1002" ? 0.46 : 0.22) : m.alt * 1.12;
  cam.position.set(0, alvoY, quadro / 2 / meia + 0.15); cam.lookAt(0, alvoY, 0);
  gl.render(cena, cam); cena.remove(m.eixo);
  return gl.domElement;
}
const tela = document.createElement("canvas"); const ctx = tela.getContext("2d"); document.body.appendChild(tela);
window.folha = () => {
  tela.width = 2160; tela.height = 1280;
  ["s1002", "s1000"].forEach((n, l) => {
    ctx.fillStyle = "#7f7f7f"; ctx.fillRect(0, l * 640, 360, 640); ctx.drawImage(entradas[n], -140, l * 640, 640, 640, 0, l * 640, 360, 360);
    ctx.fillRect(0, l * 640, 360, 640); ctx.drawImage(entradas[n], 0, l * 640 + 140, 360, 360);
    [0, 35, 90, 180].forEach((g, i) => ctx.drawImage(ver(n, g, 360, 640, false), 360 * (i + 1), l * 640));
    ctx.drawImage(ver(n, 0, 360, 640, true), 1800, l * 640);
    ctx.font = "bold 26px sans-serif"; ctx.fillStyle = "#111";
    ["entrada " + n, "frente", "3/4", "lado", "costas", "close"].forEach((t, i) => ctx.fillText(t, 360 * i + 14, l * 640 + 32));
    ctx.fillRect(0, 639, 2160, 2);
  });
  return tela.toDataURL("image/jpeg", 0.93);
};
window.giro = (f) => {
  tela.width = 1080; tela.height = 960;
  ["s1002", "s1000"].forEach((n, i) => ctx.drawImage(ver(n, f * 3, 540, 960, false), 540 * i, 0));
  return tela.toDataURL("image/jpeg", 0.93);
};
window.pronto = true;
