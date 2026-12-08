// Teste 2,5D: praia 3D (three.js, CPU) com o desenho do peão deformado em malha (cabeça, sobrancelhas, respiração)
// e pálpebra e queixo desenhados na textura. window.renderFrame(f) não usa relógio.
import * as THREE from "three";

const L = 1080, A = 1920, FPS = 30, TOPO = 90, W = 896, H = 1242, S = 1.4;
const lim = (x) => Math.min(1, Math.max(0, x));
const suave = (k) => { k = lim(k); return k * k * (3 - 2 * k); };
const kf = (arr, t) => { if (t <= arr[0][0]) return arr[0][1]; for (let i = 0; i < arr.length - 1; i++) { const [a, va] = arr[i], [b, vb] = arr[i + 1]; if (t <= b) return va + (vb - va) * suave((t - a) / (b - a)); } return arr.at(-1)[1]; };
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const env = await (await fetch("./envelope.json")).json();
const img = new Image(); img.src = "./figura.png"; await img.decode();

const gl = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
gl.setSize(L, A, false);
const out = document.createElement("canvas"); out.width = L; out.height = A; document.body.appendChild(out);
const ctx = out.getContext("2d");
const cam = new THREE.PerspectiveCamera(35, L / A, 0.1, 2000);
const D = 9.6 / Math.tan(THREE.MathUtils.degToRad(17.5));

// ---------- praia ----------
const praia = new THREE.Scene();
const ceu = document.createElement("canvas"); ceu.width = 4; ceu.height = 512;
{ const c = ceu.getContext("2d"), g = c.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, "#3f8fd6"); g.addColorStop(0.35, "#8cc6ea"); g.addColorStop(0.5, "#ffe3b5"); g.addColorStop(1, "#ffd9a0"); c.fillStyle = g; c.fillRect(0, 0, 4, 512); }
praia.background = new THREE.CanvasTexture(ceu); praia.background.colorSpace = THREE.SRGBColorSpace;
praia.add(new THREE.HemisphereLight(0xdcefff, 0x9a7448, 1.35));
const sol = new THREE.DirectionalLight(0xffe2b0, 1.9); sol.position.set(-8, 14, 10); praia.add(sol);
const mat = (cor) => new THREE.MeshStandardMaterial({ color: cor, flatShading: true, roughness: 0.95 });
const peca = (geo, cor, x, y, z, pai = praia) => { const m = new THREE.Mesh(geo, mat(cor)); m.position.set(x, y, z); pai.add(m); return m; };
const CHAO = -11;
const plano = (w, h, nx, ny, cor, y, z, rug) => { const g = new THREE.PlaneGeometry(w, h, nx, ny); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, (hash(i) - 0.5) * rug); g.computeVertexNormals(); const m = peca(g, cor, 0, y, z); m.rotation.x = -Math.PI / 2; return m; };
plano(160, 80, 70, 36, 0xe8c285, CHAO, -10, 0.45);
const mar = plano(900, 560, 90, 70, 0x1f9aa8, CHAO - 0.15, -328, 0.8);
const espuma = plano(160, 1.6, 80, 1, 0xf6f4ea, CHAO + 0.12, -48, 0.25);
for (const [x, z, r] of [[-38, -260, 22], [-20, -270, 13], [70, -330, 28]]) { const m = peca(new THREE.IcosahedronGeometry(r, 1), 0x3f7f63, x, CHAO - r * 0.45, z); m.scale.y = 0.75; }
const nuvens = [];
for (const [x, y, z, s] of [[-30, 48, -190, 5], [-22, 46, -190, 3.6], [26, 62, -210, 4.5], [34, 60, -210, 3], [8, 30, -240, 3.5]]) { const m = peca(new THREE.IcosahedronGeometry(s, 2), 0xffffff, x, y, z); m.scale.y = 0.45; m.material = new THREE.MeshBasicMaterial({ color: 0xfdf8ef, transparent: true, opacity: 0.85 }); nuvens.push(m); }
function coqueiro(x, z, alt, lado) {
  const g = new THREE.Group(); g.position.set(x, CHAO, z); praia.add(g);
  let px = 0;
  for (let i = 0; i < 8; i++) { const k = i / 8; const seg = peca(new THREE.CylinderGeometry(0.42 - k * 0.15, 0.5 - k * 0.15, alt / 8 + 0.15, 7), i % 2 ? 0x8a5a32 : 0x7a4e2b, px, (i + 0.5) * alt / 8, 0, g); seg.rotation.z = -lado * k * 0.22; px += lado * k * 0.42; }
  const copa = new THREE.Group(); copa.position.set(px, alt, 0); g.add(copa);
  for (let i = 0; i < 8; i++) { const f = new THREE.Group(); f.rotation.y = i * Math.PI / 4 + 0.3; copa.add(f); const folha = peca(new THREE.ConeGeometry(0.9, 6.4, 4), i % 2 ? 0x2f8a3e : 0x3ea34a, 2.8, -0.5, 0, f); folha.rotation.z = -Math.PI / 2 - 0.35; folha.scale.z = 0.22; }
  for (let i = 0; i < 3; i++) peca(new THREE.IcosahedronGeometry(0.55, 1), 0x6b4423, (i - 1) * 0.7, -0.6, 0.4, copa);
  return copa;
}
const copas = [coqueiro(-11.5, -30, 20, 1), coqueiro(-17, -43, 17, -1), coqueiro(15, -40, 19, -1)];
// banca de peixe
const banca = new THREE.Group(); banca.position.set(7.4, CHAO, -27); banca.rotation.y = -0.35; praia.add(banca);
peca(new THREE.BoxGeometry(7, 0.5, 3), 0x9b6a3c, 0, 3.4, 0, banca); peca(new THREE.BoxGeometry(6.6, 2.6, 0.3), 0x7f5330, 0, 1.8, 1.3, banca);
for (const x of [-3.2, 3.2]) { peca(new THREE.BoxGeometry(0.35, 9, 0.35), 0x6e4627, x, 4.5, -1.2, banca); peca(new THREE.BoxGeometry(0.35, 3.4, 0.35), 0x6e4627, x, 1.7, 1.2, banca); }
for (let i = 0; i < 8; i++) { const t = peca(new THREE.BoxGeometry(0.98, 0.25, 4), i % 2 ? 0xf1e6cf : 0xc8452f, -3.43 + i * 0.98, 9.1, -0.1, banca); t.rotation.x = 0.28; }
for (let i = 0; i < 6; i++) { const f = new THREE.Group(); f.position.set(-2.5 + (i % 3) * 2.2 + (i > 2 ? 0.6 : 0), 3.9, i > 2 ? 0.7 : -0.5); f.rotation.y = hash(i) * 0.6 - 0.3; banca.add(f); const c = peca(new THREE.IcosahedronGeometry(0.75, 1), 0x8fb6c9, 0, 0, 0, f); c.scale.set(1, 0.38, 0.45); const r = peca(new THREE.ConeGeometry(0.34, 0.6, 3), 0x6d95ab, 0.92, 0, 0, f); r.rotation.z = Math.PI / 2; r.scale.z = 0.3; }
// choça, pedras e barco
const choca = new THREE.Group(); choca.position.set(-8, CHAO, -41); praia.add(choca);
peca(new THREE.BoxGeometry(6, 4.6, 4), 0xb98a56, 0, 2.3, 0, choca); const teto = peca(new THREE.ConeGeometry(5.2, 3.8, 4), 0xc9a14a, 0, 6.4, 0, choca); teto.rotation.y = Math.PI / 4; peca(new THREE.BoxGeometry(1.5, 2.7, 0.2), 0x4a301c, 0.8, 1.35, 2.05, choca);
for (let i = 0; i < 26; i++) peca(new THREE.IcosahedronGeometry(0.15 + hash(i + 9) * 0.45, 0), 0xb9a58a, (hash(i) - 0.5) * 44, CHAO + 0.2, -12 - hash(i + 40) * 30);
const barco = peca(new THREE.CylinderGeometry(1.1, 0.5, 6, 6, 1, false, 0, Math.PI), 0x2f6f8f, 3, CHAO + 0.8, -44); barco.rotation.set(0, 0, Math.PI / 2); barco.rotation.x = Math.PI / 2;

// ---------- personagem ----------
const tela = document.createElement("canvas"); tela.width = W; tela.height = H;
const t2 = tela.getContext("2d", { willReadFrequently: true });
t2.drawImage(img, 0, 0);
const pele = (x, y) => { const d = t2.getImageData(x - 3, y + TOPO - 2, 6, 4).data; let r = 0, g = 0, b = 0, n = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; } return `rgb(${r / n | 0},${g / n | 0},${b / n | 0})`; };
const OLHOS = [{ x: 248, y: 108, rx: 30, ry: 20, giro: -0.22, cima: pele(244, 81), baixo: pele(250, 137) }, { x: 358, y: 96, rx: 29, ry: 21, giro: -0.08, cima: pele(364, 69), baixo: pele(366, 128) }];
const tex = new THREE.CanvasTexture(tela); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
const geo = new THREE.PlaneGeometry(W * S / 100, H * S / 100, 112, 156);
const base = geo.attributes.position.array.slice();
const heroi = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false }));
heroi.position.set((W / 2 - 290) * S / 100, -9.75 + H * S / 200, 0);
const frente = new THREE.Scene(); frente.add(heroi);

const interp = (pts, x) => { if (x <= pts[0][0]) return pts[0][1]; for (let i = 0; i < pts.length - 1; i++) if (x <= pts[i + 1][0]) return pts[i][1] + (pts[i + 1][1] - pts[i][1]) * (x - pts[i][0]) / (pts[i + 1][0] - pts[i][0]); return pts.at(-1)[1]; };
const LABIO = [[262, 232], [285, 225], [320, 221], [350, 222], [376, 227]];
const QUEIXO = [[262, 279], [275, 291], [290, 301], [340, 299], [358, 290], [376, 268]];

function boca(d) {
  if (d < 0.6) return;
  const x0 = 264, x1 = 374, abre = (x) => d * Math.pow(Math.sin(Math.PI * (x - x0) / (x1 - x0)), 0.65);
  for (let x = x0; x < x1; x += 1) {
    const a = interp(LABIO, x) + 1, b = interp(QUEIXO, x) + 5, s = abre(x + 0.5);
    t2.drawImage(img, x, a + TOPO, 1, b - a, x, a + TOPO + s, 1.35, b - a);
  }
  const borda = (extra) => { t2.beginPath(); for (let x = x0; x <= x1; x += 2) t2.lineTo(x, interp(LABIO, x) + TOPO); for (let x = x1; x >= x0; x -= 2) t2.lineTo(x, interp(LABIO, x) + TOPO + abre(x) * extra + 1.5); t2.closePath(); };
  borda(1); t2.fillStyle = "#2b0f0c"; t2.fill(); t2.strokeStyle = "#241310"; t2.lineWidth = 2.5; t2.stroke();
  if (d > 6) { t2.save(); borda(1); t2.clip(); t2.fillStyle = "#e9dcc6"; t2.fillRect(284, 218 + TOPO, 72, 8); t2.fillStyle = "#8c3a34"; t2.beginPath(); t2.ellipse(322, 224 + TOPO + d, 26, d * 0.4, 0, 0, 7); t2.fill(); t2.restore(); }
}
function palpebra(b) {
  if (b < 0.02) return;
  for (const o of OLHOS) {
    t2.save(); t2.translate(o.x, o.y + TOPO); t2.rotate(o.giro);
    const y = -o.ry - 4 + b * (2 * o.ry - 2);
    const tinta = t2.createLinearGradient(0, -o.ry - 3, 0, o.ry + 3); tinta.addColorStop(0, o.cima); tinta.addColorStop(1, o.baixo);
    t2.save(); t2.beginPath(); t2.ellipse(0, 0, o.rx + 2, o.ry + 3, 0, 0, 7); t2.clip();
    t2.beginPath(); t2.moveTo(-o.rx - 6, -o.ry - 9); t2.lineTo(o.rx + 6, -o.ry - 9); t2.lineTo(o.rx + 6, y); t2.quadraticCurveTo(0, y + 13 * b, -o.rx - 6, y); t2.closePath();
    t2.filter = "blur(1px)"; t2.fillStyle = tinta; t2.fill(); t2.filter = "none";
    if (b > 0.9) { t2.fillStyle = o.baixo; t2.beginPath(); t2.moveTo(-o.rx - 6, y); t2.quadraticCurveTo(0, y + 13 * b, o.rx + 6, y); t2.lineTo(o.rx + 6, o.ry + 9); t2.lineTo(-o.rx - 6, o.ry + 9); t2.fill(); }
    t2.restore();
    t2.lineCap = "round"; t2.strokeStyle = "#241310"; t2.lineWidth = 4.5; t2.beginPath(); t2.moveTo(-o.rx + 2, y - 1); t2.quadraticCurveTo(0, y + 13 * b, o.rx - 2, y - 1); t2.stroke();
    t2.strokeStyle = "rgba(50,24,18,0.55)"; t2.lineWidth = 2.2; t2.beginPath(); t2.moveTo(-o.rx + 6, -o.ry + 3); t2.quadraticCurveTo(0, -o.ry - 5, o.rx - 6, -o.ry + 3); t2.stroke();
    t2.restore();
  }
}
function deformar(t, giro, sobe, aceno, folego) {
  const p = geo.attributes.position.array;
  const k = S / 100, c = Math.cos(giro), s = Math.sin(giro);
  for (let i = 0; i < p.length; i += 3) {
    const ix = base[i] / k + W / 2, iy = H / 2 - base[i + 1] / k - TOPO;
    let w = 1 - suave((iy - 285) / 130);
    if (ix < 215 && iy > 270) w *= suave((ix - 150) / 65);  // a caixa no ombro fica parada
    const dx = ix - 300, dy = iy - 320;
    let nx = ix + w * (dx * c - dy * s - dx), ny = iy + w * (dx * s + dy * c - dy + aceno);
    for (const [bx, by] of [[240, 50], [354, 47]]) ny -= sobe * w * Math.exp(-(((ix - bx) / 42) ** 2) - (((iy - by) / 17) ** 2));
    const corpo = lim((1080 - iy) / 560);
    ny -= folego * 4 * corpo; nx += folego * 0.007 * (ix - 300) * corpo * (iy > 330 ? 1 : 0.3);
    p[i] = (nx - W / 2) * k; p[i + 1] = (H / 2 - ny - TOPO) * k;
  }
  geo.attributes.position.needsUpdate = true;
}

const piscadas = [0.22, 2.75, 4.72];
window.total = env.boca.length;
window.dep = {};
window.renderFrame = (f) => {
  const t = f / FPS;
  const a = env.boca, fala = (0.25 * (a[f - 1] ?? 0) + 0.55 * (a[f] ?? 0) + 0.2 * (a[f + 1] ?? 0));
  let b = 0; for (const q of piscadas) { const u = t - q; if (u >= 0 && u < 0.22) b = Math.max(b, u < 0.08 ? u / 0.08 : u < 0.12 ? 1 : 1 - (u - 0.12) / 0.1); }
  t2.clearRect(0, 0, W, H); t2.drawImage(img, 0, 0); boca(fala * 15); palpebra(b); tex.needsUpdate = true;
  const giro = THREE.MathUtils.degToRad(kf([[0, 0], [0.7, -1.3], [1.9, 0.8], [2.9, -0.9], [3.9, 0.2], [4.6, 2.2], [5.3, 1.9]], t));
  const sobe = kf([[0, 0], [0.6, 3], [1.4, 1], [2.6, 5], [3.4, 2], [4.2, 8], [5.3, 7]], t);
  deformar(t, giro, sobe, fala * 3 + Math.sin(t * 2.3) * 0.8, Math.sin(t * 2.1));
  const p = suave(t / 5.3);
  cam.position.set(-0.45 + 0.8 * p, 0, D - 1.5 * p); cam.lookAt(-0.45 + 0.8 * p, 0, -1000);
  copas.forEach((c2, i) => { c2.rotation.z = Math.sin(t * 1.4 + i * 2) * 0.045; });
  nuvens.forEach((n) => { n.position.x += 0; });
  espuma.position.z = -48 + Math.sin(t * 1.7) * 0.9;
  mar.position.y = CHAO - 0.15 + Math.sin(t * 1.9) * 0.05;
  gl.setClearAlpha(1); gl.render(praia, cam);
  ctx.filter = "blur(3.5px)"; ctx.drawImage(gl.domElement, -8, -8, L + 16, A + 16); ctx.filter = "none";
  gl.setClearColor(0x000000, 0); gl.render(frente, cam);
  ctx.shadowColor = "rgba(60,30,10,0.35)"; ctx.shadowBlur = 34; ctx.shadowOffsetX = 14; ctx.drawImage(gl.domElement, 0, 0); ctx.shadowColor = "transparent"; ctx.shadowBlur = 0; ctx.shadowOffsetX = 0;
  const v = ctx.createRadialGradient(L / 2, A * 0.45, A * 0.28, L / 2, A * 0.5, A * 0.68); v.addColorStop(0, "rgba(40,16,0,0)"); v.addColorStop(1, "rgba(40,16,0,0.34)"); ctx.fillStyle = v; ctx.fillRect(0, 0, L, A);
  return out.toDataURL("image/jpeg", 0.93);
};
window.pronto = true;
