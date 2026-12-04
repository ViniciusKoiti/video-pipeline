// Comparação de arte para a ilha: mesmo cenário (Kenney Pirate Kit) com elenco KayKit (A) ou Quaternius (B).
// window.renderFrame(f) não usa relógio; window.quadro(estilo, plano) gera os parados.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { FBXLoader } from "three/addons/loaders/FBXLoader.js";

const L = 1280, A = 720, FPS = 30;
const lim = (x) => Math.min(1, Math.max(0, x));
const suave = (k) => { k = lim(k); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const gltf = new GLTFLoader(), fbx = new FBXLoader();
const P = "./pacotes/kenney-pirate/Models/GLB%20format/";
const Q = "./pacotes/quaternius/Ultimate%20Animated%20Character%20Pack%20-%20Nov%202019/FBX/";
const K = "./pacotes/kaykit/adv/addons/kaykit_character_pack_adventures/Characters/gltf/";

const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
gl.setSize(L, A, false); gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.05;
const out = document.createElement("canvas"); out.width = L; out.height = A; document.body.appendChild(out);
const ctx = out.getContext("2d");
const cena = new THREE.Scene();
const ceu = document.createElement("canvas"); ceu.width = 4; ceu.height = 256;
{ const c = ceu.getContext("2d"), g = c.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, "#3d8fdc"); g.addColorStop(0.5, "#9fd2f0"); g.addColorStop(0.72, "#ffe6bd"); c.fillStyle = g; c.fillRect(0, 0, 4, 256); }
cena.background = new THREE.CanvasTexture(ceu); cena.background.colorSpace = THREE.SRGBColorSpace;
cena.fog = new THREE.Fog(0xcfe6ee, 38, 110);
cena.add(new THREE.HemisphereLight(0xdbeeff, 0xb78a55, 1.5));
const sol = new THREE.DirectionalLight(0xffe4b8, 2.6); sol.position.set(-9, 14, 10); sol.castShadow = true;
sol.shadow.mapSize.set(2048, 2048); sol.shadow.radius = 4; Object.assign(sol.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, far: 60 }); sol.shadow.bias = -0.0006; sol.shadow.normalBias = 0.03; cena.add(sol);
const cam = new THREE.PerspectiveCamera(30, L / A, 0.1, 400);
const preencher = new THREE.DirectionalLight(0xdfe9ff, 0); preencher.position.set(4, 5, 14); cena.add(preencher);

// ilha e mar
const mat = (cor, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: 0.95, flatShading: true, ...extra });
const ilha = new THREE.Mesh(new THREE.CylinderGeometry(12.5, 14.5, 1.4, 48, 1), mat(0xf0cd8c)); ilha.position.y = -0.7; ilha.receiveShadow = true; cena.add(ilha);
const raso = new THREE.Mesh(new THREE.CircleGeometry(18, 64), new THREE.MeshBasicMaterial({ color: 0x66d3d0, transparent: true, opacity: 0.85 })); raso.rotation.x = -Math.PI / 2; raso.position.y = -0.62; cena.add(raso);
const espuma = new THREE.Mesh(new THREE.RingGeometry(13.9, 14.5, 80), new THREE.MeshBasicMaterial({ color: 0xffffff })); espuma.rotation.x = -Math.PI / 2; espuma.position.y = -0.58; cena.add(espuma);
const gm = new THREE.PlaneGeometry(260, 260, 90, 90); const marBase = gm.attributes.position.array.slice();
const mar = new THREE.Mesh(gm, mat(0x1aa0b4, { roughness: 0.55 })); mar.rotation.x = -Math.PI / 2; mar.position.y = -0.8; cena.add(mar);
const nuvens = new THREE.Group(); cena.add(nuvens);
for (const [x, y, z, s] of [[-26, 14, -70, 3.2], [-22, 13, -70, 2.2], [18, 18, -80, 3], [23, 17, -80, 2], [2, 21, -90, 2.4]]) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 2), new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false })); m.scale.y = 0.45; m.position.set(x, y, z); nuvens.add(m); }

async function peca(nome, alt, x, z, giro = 0, y = 0) {
  const o = (await gltf.loadAsync(P + nome + ".glb")).scene;
  const cx = new THREE.Box3().setFromObject(o), t = cx.getSize(new THREE.Vector3());
  const k = alt / t.y; o.scale.setScalar(k);
  const g = new THREE.Group(); o.position.y = -cx.min.y * k; g.add(o); g.position.set(x, y, z); g.rotation.y = giro;
  o.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); cena.add(g); return g;
}
const palmas = [await peca("palm-detailed-bend", 5.4, -7.2, -4.5, 0.4), await peca("palm-detailed-straight", 4.6, -9, -1.5, 2), await peca("palm-bend", 4.8, 7.6, -5.5, 3.4), await peca("palm-straight", 3.9, 9.4, -2.2, 1)];
await peca("structure-platform-small", 1.3, -4.4, -3.4, 0.2); await peca("barrel", 0.75, -3, -2.4); await peca("crate", 0.65, -5.9, -2.2, 0.5); await peca("crate-bottles", 0.7, -2.4, -3.7, -0.4);
await peca("structure-roof", 2.9, 5, -4.2, -0.35); await peca("barrel", 0.75, 6.4, -2.8); await peca("tower-watch", 6.2, 8.2, -9.2, -0.5);
const bau = await peca("chest", 1.0, 3.4, -0.7, -0.45 + Math.PI);
await peca("structure-platform-dock-small", 1.0, -0.6, -8.4, 0.1); await peca("boat-row-large", 1.1, 2.6, -8.6, 1.4);
await peca("boat-row-small", 0.9, -10.5, 5, 0.9, -0.55); await peca("structure-platform-dock", 1.1, 11.8, 3, -1.3, -1.0); await peca("ship-small", 7, -17, -34, 1.2, -1.6);
await peca("rocks-sand-a", 1.4, 10, -7, 0.3); await peca("rocks-sand-b", 1.0, -11.4, -5, 2); for (let i = 0; i < 14; i++) await peca(i % 2 ? "grass-plant" : "grass-patch", 0.22 + hash(i) * 0.18, (hash(i + 3) - 0.5) * 20, -5 - hash(i + 7) * 4, hash(i) * 6);

// elencos
const esconder = /axe|shield|sword|mug|cape|knife|crossbow|wand|staff|spellbook|throwable|helmet|barbarian_hat|dagger|arrow|badge/i;
function ator(obj, clips, alt, nomeIdle) {
  const mixer = new THREE.AnimationMixer(obj);
  const acao = {}; for (const c of clips) acao[c.name.split("|").pop()] = mixer.clipAction(c);
  obj.updateMatrixWorld(true);
  acao[nomeIdle].play(); mixer.update(0); obj.updateMatrixWorld(true);
  const cx = new THREE.Box3();
  obj.traverse((o) => { if (o.isMesh && o.visible) { o.castShadow = true; o.frustumCulled = false; if (o.isSkinnedMesh) o.computeBoundingBox(); cx.expandByObject(o, true); } });
  const k = alt / (cx.max.y - cx.min.y); obj.scale.multiplyScalar(k);
  const g = new THREE.Group(); obj.position.y -= cx.min.y * k; g.add(obj);
  let cabeca = null; obj.traverse((o) => { if (o.isBone && /^head$/i.test(o.name)) cabeca = o; });
  return { g, mixer, acao, cabeca, alt };
}
async function kay(nome, alt) {
  const r = await gltf.loadAsync(K + nome + ".glb");
  r.scene.traverse((o) => { if (o.isMesh && esconder.test(o.name)) o.visible = false; });
  return ator(r.scene, r.animations, alt, "Idle");
}
async function quat(nome, alt, cores) {
  const o = await fbx.loadAsync(Q + nome + ".fbx");
  o.traverse((m) => { if (!m.isMesh) return; const troca = (x) => { const c = cores[x.name] ?? x.color.clone().offsetHSL(0, 0.06, 0.07); return new THREE.MeshStandardMaterial({ name: x.name, color: c, roughness: 0.9, flatShading: true }); }; m.material = Array.isArray(m.material) ? m.material.map(troca) : troca(m.material); });
  return ator(o, o.animations, alt, "Idle");
}
const pele = new THREE.Color("#c98a62"), pele2 = new THREE.Color("#9c603f");
const olho = { Face: new THREE.Color("#231208") };
const MC = "./pacotes/kenney-mini/Models/GLB%20format/";
async function mini(nome, alt) { const r = await gltf.loadAsync(MC + nome + ".glb"); r.scene.traverse((o) => { if (o.isMesh) o.material.roughness = 0.9; }); return ator(r.scene, r.animations, alt, "idle"); }
const nomes = ["Pescador", "Sapateiro", "Lenhador", "Cozinheira", "Construtor"];
const elencos = {
  A: [await kay("Rogue_Hooded", 2.05), await kay("Barbarian", 2.2), await kay("Knight", 2.15), await kay("Rogue", 2.0), await kay("Mage", 2.05)],
  C: [await mini("character-male-f", 2.0), await mini("character-male-b", 2.05), await mini("character-male-g", 2.1), await mini("character-female-b", 1.95), await mini("character-worker", 2.0)],
  B: [await quat("Cowboy_Male", 2.25, { Skin: pele, ...olho }), await quat("OldClassy_Male", 2.25, { Skin: pele, ...olho }), await quat("Viking_Male", 2.35, { Skin: pele2, ...olho }), await quat("Chef_Female", 2.2, { Skin: pele2, ...olho }), await quat("Worker_Male", 2.25, { Skin: pele, ...olho })],
};
const POS = [[-3.9, 1.6], [-0.9, 0.9], [1.2, -0.5], [-2.2, -1.2], [4.9, 0.7]];
for (const e of Object.values(elencos)) for (const a of e) { a.g.visible = false; cena.add(a.g); }
const CLIPE = {
  A: { idle: "Idle", anda: "Walking_A", entrega: "Interact", pega: "PickUp", festa: "Cheer" },
  C: { idle: "idle", anda: "walk", entrega: "interact-right", pega: "pick-up", festa: "emote-yes", nega: "emote-no" },
  B: { idle: "Idle", anda: "Walk", entrega: "PickUp", pega: "PickUp", festa: "Victory" },
};
// mistura suave entre animações: faixas [[inicio, clipe], ...]
function animar(a, est, faixas, t, fase) {
  for (const x of Object.values(a.acao)) { x.stop(); }
  let i = 0; while (i < faixas.length - 1 && t >= faixas[i + 1][0]) i++;
  const k = i === 0 ? 1 : suave((t - faixas[i][0]) / 0.28);
  const por = (j, peso) => { const nome = CLIPE[est][faixas[j][1]], x = a.acao[nome], d = x.getClip().duration; x.play(); x.setEffectiveWeight(peso); const u = Math.max(0, t - faixas[j][0]) + (faixas[j][1] === "idle" ? fase : 0); x.time = (faixas[j][1] === "idle" || faixas[j][1] === "anda" || (est === "C" && (faixas[j][1] === "festa" || faixas[j][1] === "nega"))) ? u % d : Math.min(u, d - 0.001); };
  por(i, k); if (k < 1 && faixas[i][1] !== faixas[i - 1][1]) por(i - 1, 1 - k); else if (k < 1) por(i, 1);
  a.mixer.update(0);
}
const olhar = (de, para) => Math.atan2(para[0] - de[0], para[1] - de[1]);
function montar(est, t) {
  preencher.intensity = est === "C" ? 1.1 : 0;
  for (const [n, e] of Object.entries(elencos)) e.forEach((a) => { a.g.visible = n === est; });
  const e = elencos[est];
  const chega = [-2.55, 1.25], anda = suave((t - 1.0) / 1.9);
  const p0 = [lerp(POS[0][0], chega[0], lim((t - 1.0) / 1.9)), lerp(POS[0][1], chega[1], lim((t - 1.0) / 1.9))];
  e.forEach((a, i) => {
    const p = i === 0 ? p0 : POS[i]; a.g.position.set(p[0], 0, p[1]);
    let giro = olhar(p, [0, 10]) * 0.7;
    if (i === 0) giro = lerp(lerp(0.35, olhar(POS[0], chega), suave((t - 0.8) / 0.35)), 1.05, suave((t - 2.8) / 0.4));
    if (i === 1) giro = lerp(0.15, -0.95, suave((t - 2.2) / 0.5));
    if (t > 6.3) giro = lerp(giro, olhar(p, [0, 14]), suave((t - 6.3) / 0.4));
    a.g.rotation.y = giro;
    const faixas = i === 0 ? [[0, "idle"], [1.0, "anda"], [2.9, "idle"], [3.2, "entrega"], [4.8, "idle"], [5.2, "pega"], [6.4, "festa"]]
      : i === 1 ? [[0, "idle"], ...(est === "C" ? [[3.7, "nega"]] : []), [4.8, "entrega"], [6.0, "idle"], [6.5, "festa"]] : [[0, "idle"], [6.6 + i * 0.12, "festa"]];
    animar(a, est, faixas, t, i * 0.7);
    if (i === 1 && est !== "C" && a.cabeca && t > 3.7 && t < 4.7) a.cabeca.rotation.y += Math.sin((t - 3.7) * 4 * Math.PI) * 0.45 * Math.sin(Math.PI * (t - 3.7));
  });
}
function mundo(t) {
  const p = gm.attributes.position.array;
  for (let i = 0; i < p.length; i += 3) p[i + 2] = Math.sin(marBase[i] * 0.55 + t * 1.6) * 0.09 + Math.cos(marBase[i + 1] * 0.7 + t * 1.2) * 0.08;
  gm.attributes.position.needsUpdate = true; gm.computeVertexNormals();
  espuma.scale.setScalar(1 + Math.sin(t * 1.5) * 0.012);
  palmas.forEach((g, i) => { g.rotation.z = Math.sin(t * 1.3 + i * 1.7) * 0.025; });
}
const camera = (px, py, pz, ax, ay, az) => { cam.position.set(px, py, pz); cam.lookAt(ax, ay, az); };
function legenda(texto, sub) {
  ctx.fillStyle = "rgba(20,12,6,0.72)"; ctx.beginPath(); ctx.roundRect(24, 22, 420, 78, 14); ctx.fill();
  ctx.fillStyle = "#fff"; ctx.font = "bold 30px sans-serif"; ctx.fillText(texto, 44, 56); ctx.font = "20px sans-serif"; ctx.fillStyle = "#ffe3b0"; ctx.fillText(sub, 44, 86);
}
function desenhar(est) { gl.render(cena, cam); ctx.drawImage(gl.domElement, 0, 0); legenda({ A: "A · KayKit", B: "B · Quaternius", C: "C · Kenney" }[est], "cenário: Kenney Pirate Kit · licença CC0"); }
const DUR = 8.4;
window.total = Math.round(2 * DUR * FPS);
window.renderFrame = (f) => {
  const g = f / FPS, est = window.so ?? (g < DUR ? "A" : "B"), t = g % DUR;
  montar(est, t); mundo(g);
  if (t < 3.0) { const k = suave(t / 3); camera(lerp(1.5, -1.2, k), lerp(4.8, 3.6, k), lerp(17, 12.5, k), lerp(0, -1.4, k), lerp(0.9, 1.15, k), 0); }
  else if (t < 6.3) { const k = (t - 3) / 3.3; camera(-1.2 + k * 0.5, 2.4, 7.4 - k * 0.5, -1.45, 1.25, 0.9); }
  else { const k = suave((t - 6.3) / 2.1); camera(lerp(-0.4, 0.4, k), lerp(3.2, 4.4, k), lerp(11, 15.5, k), 0, 1.0, -0.4); }
  desenhar(est);
  return out.toDataURL("image/jpeg", 0.92);
};
window.quadro = (est, plano) => {
  montar(est, plano === "close" ? 0.4 : 0.4); mundo(1);
  const a = elencos[est][0], p = a.g.position;
  if (plano === "close") { a.g.rotation.y = 0.25; camera(p.x + 0.7, 1.95, p.z + 3.9, p.x, 1.45, p.z); }
  else if (plano === "elenco") camera(0.4, 3.3, 14.6, 0.4, 1.0, 0);
  else camera(1.5, 5.6, 19, 0, 0.9, -1);
  desenhar(est);
  return out.toDataURL("image/jpeg", 0.93);
};
window.pronto = true;
