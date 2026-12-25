// Corredor de mercado, barra de chocolate e etiqueta, tudo por código e sem marca. Gôndola do fundo em z<0; corredor ao
// longo de x; a gôndola da frente (z=2,9) só aparece nos planos que olham para as pontas.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { hash, lerp } from "./util.js";

export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, metalness: 0, ...o });
export const caixa = (w, h, d, m, r = 0.01) => { const x = new THREE.Mesh(r > 0 ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d), m); x.castShadow = x.receiveShadow = true; return x; };
export function pintura(w, h, desenhar) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; desenhar(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export const FRENTE = -0.42; // face da gôndola do fundo
export const PRATS = [0.14, 0.52, 0.90, 1.28, 1.66];
export const ETQ = { x: 0.02, y: 1.60, z: FRENTE + 0.035, w: 0.30, h: 0.20 };

const CORES = ["#c9352b", "#e9b23a", "#3f8f5a", "#2f6fa8", "#e57a2e", "#f1e6cf", "#8d4b2d", "#5aa7a0"];
function rotulo(cor, tipo) { // caixa ou lata genérica: faixa, disco, listras; nenhum texto
  const cl = "#fff5e0";
  return pintura(256, 256, (c, w, h) => {
    c.fillStyle = cor; c.fillRect(0, 0, w, h); c.fillStyle = cl;
    if (tipo === 0) { c.fillRect(0, h * 0.32, w, h * 0.3); c.fillStyle = cor; c.fillRect(w * 0.2, h * 0.42, w * 0.6, h * 0.05); c.fillRect(w * 0.3, h * 0.51, w * 0.4, h * 0.04); }
    if (tipo === 1) { c.beginPath(); c.arc(w / 2, h * 0.46, w * 0.27, 0, 7); c.fill(); c.fillStyle = cor; c.fillRect(w * 0.34, h * 0.44, w * 0.32, h * 0.05); }
    if (tipo === 2) { for (let i = 0; i < 4; i++) c.fillRect(w * (0.08 + 0.25 * i), 0, w * 0.1, h); }
    c.fillStyle = "rgba(0,0,0,.18)"; c.fillRect(0, h * 0.93, w, h * 0.07);
  });
}

function gondola(z, vira, comEspaco) {
  const g = new THREE.Group(), sem = (m) => { m.castShadow = false; return m; }, aco = mat("#e9e4d8", { roughness: 0.45 }), trilho = mat("#d62b22", { roughness: 0.4 });
  const fundo = sem(caixa(12, 2.1, 0.04, mat("#d8d0bf"), 0)); fundo.position.set(0, 1.05, -0.40); g.add(fundo);
  const rodape = sem(caixa(12, 0.12, 0.42, mat("#4a4038"), 0)); rodape.position.set(0, 0.06, -0.2); g.add(rodape);
  const topo = sem(caixa(12, 0.16, 0.06, trilho, 0)); topo.position.set(0, 2.10, -0.02); g.add(topo);
  for (const y of PRATS) { const p = sem(caixa(12, 0.025, 0.42, aco, 0)); p.position.set(0, y, -0.2); g.add(p); const t = sem(caixa(12, 0.05, 0.012, trilho, 0)); t.position.set(0, y - 0.006, 0.014); g.add(t); }
  const lista = CORES.flatMap((c, i) => [0, 1].map((k) => ({ geo: (i + k) % 2, map: rotulo(c, (i + k * 2) % 3), itens: [] })));
  PRATS.forEach((y, j) => {
    for (let x = -5.9, n = 0; x < 5.9; n++) {
      const tipo = Math.floor(hash(n * 1.7 + j * 31 + (vira ? 7 : 0)) * lista.length), L = lista[tipo], larg = L.geo ? 0.095 : 0.12 + 0.07 * hash(tipo), alt = L.geo ? 0.13 + 0.05 * hash(tipo + 3) : 0.17 + 0.12 * hash(tipo + 5), rep = 2 + Math.floor(hash(n + j) * 3);
      for (let r = 0; r < rep && x < 5.9; r++) { if (!(comEspaco && (y === PRATS[3] || y === PRATS[4]) && Math.abs(x + larg / 2) < 0.62)) L.itens.push([x + larg / 2, y + 0.0125 + alt / 2, -0.085, larg * 0.95, alt]); x += larg; }
      x += 0.015;
    }
  });
  const cx = new THREE.BoxGeometry(1, 1, 1), lt = new THREE.CylinderGeometry(0.5, 0.5, 1, 24), m4 = new THREE.Matrix4();
  for (const L of lista) { const m = new THREE.InstancedMesh(L.geo ? lt : cx, mat("#ffffff", { map: L.map, roughness: 0.5 }), Math.max(1, L.itens.length)); m.count = L.itens.length; L.itens.forEach(([x, y, z, w, h], i) => m.setMatrixAt(i, m4.makeScale(w, h, L.geo ? w : 0.13).setPosition(x, y, z))); m.receiveShadow = true; m.frustumCulled = false; g.add(m); }
  // etiquetinhas brancas no trilho, sem número
  const et = new THREE.InstancedMesh(new THREE.BoxGeometry(0.07, 0.036, 0.004), mat("#fffdf5"), 200); let k = 0;
  for (const y of PRATS) for (let x = -5.8; x < 5.8 && k < 200; x += 0.33) if (!(comEspaco && Math.abs(x) < 0.3 && y === PRATS[4])) et.setMatrixAt(k++, m4.makeTranslation(x + 0.1 * hash(k), y - 0.006, 0.024)); et.count = k; et.frustumCulled = false; g.add(et);
  g.position.z = z; if (vira) g.rotation.y = Math.PI; return g;
}

// embalagem genérica: papel azul-petróleo, faixa creme e o peso bem grande; a altura encolhe, a largura não
const PESOS = {}; const LARG = 0.112, ESP = 0.015;
export const ALT = { 200: 0.300, 150: 0.225, 100: 0.150, 80: 0.120 }; // 1,5 mm por grama: em escala
const PAPEIS = new Map(); // uma textura por rótulo: as 44 barras da gôndola usam a mesma
function papel(g, h) { const k = `${g}-${h}`; if (!PAPEIS.has(k)) PAPEIS.set(k, desenharPapel(g, h)); return PAPEIS.get(k); }
function desenharPapel(g, h) {
  const W = 700, H = Math.round((W * h) / LARG);
  return pintura(W, H, (c) => {
    c.fillStyle = "#12636b"; c.fillRect(0, 0, W, H); c.strokeStyle = "rgba(255,255,255,.10)"; c.lineWidth = 14; for (let i = -H; i < W; i += 90) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + H, H); c.stroke(); }
    for (const y of [0, H - 46]) { c.fillStyle = "#e6b54c"; c.fillRect(0, y, W, 46); c.fillStyle = "rgba(90,50,0,.35)"; for (let x = 0; x < W; x += 28) c.fillRect(x, y, 10, 46); }
    if (!g) { c.fillStyle = "#fff4dc"; c.fillRect(0, H * 0.36, W, H * 0.28); }
    c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#fff4dc";
    c.font = "900 98px Cena"; c.fillStyle = g ? "#fff4dc" : "#5b2a14"; c.fillText("CHOCOLATE", W / 2, g ? 46 + (H - 92) * 0.20 : H / 2);
    if (g) { const y0 = 46 + (H - 92) * 0.38, y1 = H - 46 - (H - 92) * 0.08; c.fillStyle = "#fff4dc"; c.beginPath(); c.roundRect(34, y0, W - 68, y1 - y0, 40); c.fill(); c.fillStyle = "#5b2a14"; c.font = "900 205px Cena"; c.fillText(`${g} g`, W / 2, (y0 + y1) / 2 + 14); }
  });
}
function barraMalha(g, h) { const lado = mat("#0e5057", { roughness: 0.4 }), cara = mat("#ffffff", { map: papel(g, h), roughness: 0.38 }), m = new THREE.Mesh(new THREE.BoxGeometry(LARG, h, ESP), [lado, lado, lado, lado, cara, cara]); m.castShadow = m.receiveShadow = true; m.position.y = h / 2; return m; }
// barra da mão: origem no meio da borda de baixo; .em(altura) escolhe o rótulo e estica entre dois tamanhos
export function barraDaMao() {
  const g = new THREE.Group(); for (const p of [200, 150, 100, 80]) { PESOS[p] = barraMalha(p, ALT[p]); g.add(PESOS[p]); }
  g.em = (h, peso) => { for (const p of [200, 150, 100, 80]) { PESOS[p].visible = p === peso; PESOS[p].scale.set(1 + 0.5 * Math.max(0, 1 - h / ALT[peso]), h / ALT[peso], 1); PESOS[p].position.y = h / 2; } };
  return g;
}

export function montarMercado(scene) {
  const g = new THREE.Group(); scene.add(g); const sem = (m) => { m.castShadow = false; return m; };
  const fundo = gondola(FRENTE, false, true), frente = gondola(2.9, true, false); g.add(fundo, frente);
  // chocolates na prateleira do meio e na de baixo, em volta da etiqueta
  for (const y of [PRATS[3], PRATS[4]]) for (let i = -5; i <= 5; i++) for (let k = 0; k < 2; k++) { const b = barraMalha(0, 0.19); b.position.y = 0; const s = new THREE.Group(); s.add(b); b.position.y = 0.095; s.position.set(i * 0.12, y + 0.013, FRENTE - 0.06 - k * 0.05); s.rotation.x = -0.10; g.add(s); }
  // etiqueta de preço: a mesma o vídeo inteiro
  const etq = new THREE.Group(), amarelo = mat("#ffd60a");
  const face = (peso, quilo) => pintura(900, quilo ? 860 : 600, (c, w, h) => {
    c.fillStyle = "#ffd60a"; c.fillRect(0, 0, w, h); c.strokeStyle = "#c3161c"; c.lineWidth = 30; c.strokeRect(15, 15, w - 30, h - 30); c.textAlign = "center"; c.textBaseline = "middle";
    const esc = (txt, px, y, cor, peso = 900) => { c.fillStyle = cor; c.font = `${peso} ${px}px Cena`; c.fillText(txt, w / 2, y); };
    if (!quilo) { esc("CHOCOLATE", 92, 104, "#3a0d0a"); esc("R$ 10", 280, 308, "#c3161c"); esc("preço de exemplo", 78, 508, "#3a0d0a", 800); }
    else { esc(`CHOCOLATE ${peso}`, 78, 92, "#3a0d0a"); esc("R$ 10", 200, 238, "#3a0d0a"); c.fillStyle = "#c3161c"; c.fillRect(30, 352, w - 60, 370); esc(quilo, 250, 500, "#ffffff"); esc("o quilo", 100, 660, "#ffe27a"); esc("preço de exemplo", 74, 788, "#3a0d0a", 800); }
  });
  const placas = [[null, null], ["200 g", "R$ 50"], ["80 g", "R$ 125"]].map(([p, q]) => { const h = q ? ETQ.w * 860 / 900 : ETQ.h, x = new THREE.Mesh(new THREE.BoxGeometry(ETQ.w, h, 0.006), [amarelo, amarelo, amarelo, amarelo, mat("#ffffff", { roughness: 0.5, map: face(p, q) }), amarelo]); x.castShadow = true; etq.add(x); return x; });
  etq.position.set(ETQ.x, ETQ.y, ETQ.z); g.add(etq);
  const etiqueta = (i, gira = 0) => { placas.forEach((x, k) => { x.visible = k === i; }); etq.rotation.x = gira; }; etiqueta(0);
  // movimento de loja: ilhas de caixas e carrinho cheio ao fundo, placas penduradas sem texto
  const ilha = (x, z, cor, cor2) => { const i = new THREE.Group(); for (let a = 0; a < 3; a++) for (let b = 0; b < 3 - (a > 1 ? 1 : 0); b++) for (let d = 0; d < 2; d++) { const k = caixa(0.27, 0.24, 0.27, mat((a + b + d) % 2 ? cor : cor2, { roughness: 0.7 }), 0.006); k.position.set(-0.29 + b * 0.29 + (a > 1 ? 0.14 : 0), 0.13 + a * 0.245, d * 0.29); i.add(k); } i.position.set(x, 0, z); g.add(i); };
  ilha(-3.3, 0.55, "#d99a3a", "#c9652b"); ilha(3.5, 0.30, "#3f8f5a", "#e8dcc0"); ilha(-4.6, 1.75, "#2f6fa8", "#e8dcc0"); ilha(4.9, 1.60, "#c9352b", "#e9b23a");
  const carro = new THREE.Group(), arame = mat("#9aa3a8", { roughness: 0.35, metalness: 0.7 });
  for (const [w, h, d, x, y, z] of [[0.86, 0.02, 0.02, 0, 0.98, 0.25], [0.86, 0.02, 0.02, 0, 0.98, -0.25], [0.02, 0.02, 0.5, 0.43, 0.98, 0], [0.02, 0.02, 0.5, -0.43, 1.05, 0], [0.74, 0.015, 0.46, 0.02, 0.55, 0], [0.70, 0.02, 0.44, 0, 0.18, 0]]) { const k = caixa(w, h, d, arame, 0); k.position.set(x, y, z); carro.add(k); }
  for (let i = 0; i <= 10; i++) for (const z of [-0.24, 0.24]) { const k = caixa(0.007, 0.43, 0.007, arame, 0); k.position.set(-0.40 + i * 0.08, 0.77, z); carro.add(k); }
  for (const [x, z] of [[-0.3, 0.2], [0.3, 0.2], [-0.3, -0.2], [0.3, -0.2]]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.03, 20), mat("#2a2a2c")); r.rotation.x = Math.PI / 2; r.position.set(x, 0.06, z); carro.add(r); }
  for (let i = 0; i < 6; i++) { const k = caixa(0.16, 0.24 + 0.1 * hash(i), 0.14, mat(CORES[(i * 3) % 8]), 0.006); k.position.set(-0.28 + (i % 3) * 0.24, 0.72 + 0.03 * (i % 2), i < 3 ? 0.1 : -0.1); k.rotation.y = hash(i + 9) - 0.5; carro.add(k); }
  carro.position.set(-2.5, 0, 1.55); carro.rotation.y = 0.35; g.add(carro);
  for (const [x, cor] of [[-3.8, "#2f6fa8"], [-1.9, "#3f8f5a"], [1.9, "#e9b23a"], [3.8, "#2f6fa8"]]) { const p = sem(caixa(0.05, 0.34, 1.1, mat(cor, { roughness: 0.6 }), 0.01)); p.position.set(x, 2.62, 1.15); g.add(p); const f = sem(caixa(0.055, 0.07, 0.8, mat("#fff5e0"), 0)); f.position.set(x, 2.62, 1.15); g.add(f); }
  // balcão baixo para a comparação das quatro barras
  const balcao = new THREE.Group(), tampo = caixa(1.5, 0.05, 0.34, mat("#c08a52", { roughness: 0.5 }), 0.008), saia = caixa(1.5, 1.0, 0.30, mat("#b8402f", { roughness: 0.7 }), 0); tampo.position.y = -0.025; saia.position.y = -0.55; balcao.add(tampo, saia); balcao.position.set(0, 1.10, 0.46); balcao.visible = false; g.add(balcao);
  const fila = [200, 150, 100, 80].map((p, i) => { const k = new THREE.Group(); k.add(barraMalha(p, ALT[p])); k.position.x = -0.204 + 0.136 * i; balcao.add(k); return k; });
  // piso, teto com luminárias e pontas do corredor
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(14, 8), mat("#ffffff", { roughness: 0.32, map: pintura(1024, 1024, (c, w, h) => { for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { c.fillStyle = (i + j) % 2 ? "#e4dccb" : "#d3c8b3"; c.fillRect(i * w / 2, j * h / 2, w / 2, h / 2); } c.strokeStyle = "rgba(90,70,50,.35)"; c.lineWidth = 6; c.strokeRect(0, 0, w / 2, h / 2); c.strokeRect(w / 2, h / 2, w / 2, h / 2); }) }));
  piso.material.map.wrapS = piso.material.map.wrapT = THREE.RepeatWrapping; piso.material.map.repeat.set(14, 8); piso.rotation.x = -Math.PI / 2; piso.position.z = 1.2; piso.receiveShadow = true; g.add(piso);
  const teto = new THREE.Mesh(new THREE.PlaneGeometry(14, 8), new THREE.MeshBasicMaterial({ color: "#c9c0ae" })); teto.rotation.x = Math.PI / 2; teto.position.set(0, 3.1, 1.2); g.add(teto);
  for (let i = -5; i <= 5; i += 2) { const l = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.26), new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff6e6").multiplyScalar(2.6) })); l.rotation.x = Math.PI / 2; l.position.set(i, 3.08, 1.1); g.add(l); }
  const paredao = sem(caixa(13, 3.2, 0.1, mat("#e8d9b8", { roughness: 0.9 }), 0)); paredao.position.set(0, 1.6, FRENTE - 0.5); g.add(paredao); const outra = paredao.clone(); outra.position.set(0, 1.6, 3.55); g.add(outra);
  for (const s of [-1, 1]) { // parede do fundo do corredor: geladeiras acesas
    const p = sem(caixa(0.1, 3.1, 8, mat("#b8402f", { roughness: 0.8 }), 0)); p.position.set(s * 6.05, 1.55, 1.2); g.add(p);
    for (let i = -2; i <= 2; i++) { const v = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 1.9), new THREE.MeshBasicMaterial({ map: pintura(256, 512, (c, w, h) => { c.fillStyle = "#cfe6ea"; c.fillRect(0, 0, w, h); for (let a = 0; a < 5; a++) for (let b = 0; b < 6; b++) { c.fillStyle = CORES[Math.floor(hash(a * 7 + b * 3 + i + s) * 8)]; c.fillRect(b * 42 + 8, a * 100 + 28, 32, 66); } c.fillStyle = "#6f7d80"; for (let a = 0; a < 5; a++) c.fillRect(0, a * 100 + 94, w, 6); }) })); v.material.color.setScalar(1.05); v.rotation.y = (-s * Math.PI) / 2; v.position.set(s * 5.98, 1.1, 1.2 + i * 0.95); g.add(v); }
  }
  return { g, etq, etiqueta, frente, teto, balcao, fila };
}

// cartão liso (chip e tarja, sem nome nem bandeira) e maquininha genérica
export function cartaoLiso() {
  const m = mat("#ffffff", { roughness: 0.35, map: pintura(856, 540, (c, w, h) => { const d = c.createLinearGradient(0, 0, w, h); d.addColorStop(0, "#5a3fa0"); d.addColorStop(1, "#2b2560"); c.fillStyle = d; c.fillRect(0, 0, w, h); c.fillStyle = "#e6c36a"; c.beginPath(); c.roundRect(80, 190, 130, 100, 18); c.fill(); c.strokeStyle = "#8a6a20"; c.lineWidth = 5; c.strokeRect(115, 190, 60, 100); c.fillStyle = "rgba(255,255,255,.75)"; for (let i = 0; i < 4; i++) c.fillRect(80 + i * 180, 370, 130, 26); }) }), lado = mat("#2b2560");
  const x = new THREE.Mesh(new THREE.BoxGeometry(0.0856, 0.054, 0.0012), [lado, lado, lado, lado, m, m]); x.castShadow = true; return x;
}
export function maquininha() {
  const g = new THREE.Group(), corpo = caixa(0.078, 0.165, 0.030, mat("#26282d", { roughness: 0.45 }), 0.008); g.add(corpo);
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.062, 0.050), new THREE.MeshStandardMaterial({ roughness: 0.4, emissive: "#ffffff", emissiveIntensity: 0.55, color: "#ffffff", map: pintura(620, 500, (c, w, h) => { c.fillStyle = "#e9f6ee"; c.fillRect(0, 0, w, h); c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#17352a"; c.font = "900 200px Cena"; c.fillText("R$ 10", w / 2, h / 2); }) })); tela.material.emissiveMap = tela.material.map; tela.position.set(0, 0.045, 0.0155); g.add(tela);
  for (let i = 0; i < 12; i++) { const k = caixa(0.015, 0.010, 0.004, mat(i === 9 ? "#c9352b" : i === 11 ? "#3f8f5a" : "#d9dbe0"), 0.002); k.position.set(-0.021 + (i % 3) * 0.021, 0.004 - Math.floor(i / 3) * 0.018, 0.0165); g.add(k); }
  return g;
}

// boné de seis gomos: frente alta, botão no topo e aba curva inclinada para baixo, que aparece também de frente
export function bone(a) {
  const b = new THREE.Group(), pano = mat("#ffffff", { roughness: 0.88, side: THREE.DoubleSide, map: pintura(1536, 512, (c, w, h) => { c.fillStyle = "#b5141a"; c.fillRect(0, 0, w, h); for (let i = 0; i <= 6; i++) { const x = (i * w) / 6; c.fillStyle = "rgba(60,0,4,.75)"; c.fillRect(x - 3, 0, 6, h); c.setLineDash([16, 10]); c.strokeStyle = "rgba(255,205,195,.55)"; c.lineWidth = 3; for (const q of [-14, 14]) { c.beginPath(); c.moveTo(x + q, 0); c.lineTo(x + q, h); c.stroke(); } } c.fillStyle = "rgba(60,0,4,.55)"; c.fillRect(0, h - 48, w, 5); }) });
  const malha = (ps, uv, NI, NK, m) => { const ix = []; for (let k = 0; k < NK; k++) for (let i = 0; i < NI; i++) { const o = k * (NI + 1) + i; ix.push(o, o + NI + 1, o + 1, o + 1, o + NI + 1, o + NI + 2); } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(ps, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals(); const x = new THREE.Mesh(g, m); x.castShadow = x.receiveShadow = true; b.add(x); return x; };
  const creme = pano.clone(); creme.map = pintura(1536, 512, (c, w, h) => { c.fillStyle = "#f3e6cc"; c.fillRect(0, 0, w, h); c.fillStyle = "rgba(120,80,40,.5)"; for (const x of [0, w / 6, (w * 5) / 6, w - 3]) c.fillRect(x - 2, 0, 5, h); c.fillRect(0, h - 48, w, 4); });
  // copa: o raio segura até perto do topo e a frente sobe reta antes de virar; de -60 a 60 graus o pano é creme
  for (const [q0, q1, m] of [[-Math.PI / 3, Math.PI / 3, creme], [Math.PI / 3, (Math.PI * 5) / 3, pano]]) { const ps = [], uv = [], N = 64, K = 24;
    for (let k = 0; k <= K; k++) for (let i = 0; i <= N; i++) { const q = q0 + ((q1 - q0) * i) / N, u = k / K, fr = Math.max(0, Math.cos(q)), n = 2.15 + 0.9 * fr, r = Math.pow(Math.max(0, 1 - Math.pow(1 - u, n)), 1 / n), y = (1 - u) * (0.084 + 0.012 * fr * u); ps.push(Math.sin(q) * 0.0925 * r, y, Math.cos(q) * 0.1145 * r); uv.push(q / (2 * Math.PI) + 1, 1 - u); }
    m.map.wrapS = THREE.RepeatWrapping; malha(ps, uv, N, K, m); }
  const bot = new THREE.Mesh(new THREE.SphereGeometry(0.0075, 16, 10), mat("#8d0f14", { roughness: 0.8 })); bot.scale.y = 0.55; bot.position.y = 0.0845; b.add(bot);
  { const ps = [], uv = [], N = 48, K = 12, aba = mat("#ffffff", { roughness: 0.85, side: THREE.DoubleSide, map: pintura(512, 256, (c, w, h) => { c.fillStyle = "#b5141a"; c.fillRect(0, 0, w, h); c.strokeStyle = "rgba(255,190,180,.35)"; c.lineWidth = 2; for (let i = 1; i < 6; i++) { c.beginPath(); c.moveTo(0, (i * h) / 6); c.lineTo(w, (i * h) / 6); c.stroke(); } }) }); // costuras acompanham a borda
    for (let k = 0; k <= K; k++) for (let i = 0; i <= N; i++) { const q = -1.12 + (2.24 * i) / N, u = k / K, av = 0.084 * Math.pow(Math.max(0, Math.cos(q * 1.40)), 0.60) * u, sx = Math.sin(q); ps.push(sx * (0.0925 - 0.006 * u), 0.003 - 0.46 * av - 0.018 * sx * sx * u, Math.cos(q) * 0.1145 + av); uv.push(i / N, 1 - u); }
    malha(ps, uv, N, K, aba); }
  b.position.set(0, 1.660, 0.048); b.rotation.x = -0.09; a.obj.add(b); a.obj.updateMatrixWorld(true); a.ossos.Head.attach(b);
  // o crânio e o cabelo que ficam debaixo do pano encolhem, para nada furar a copa
  for (const m of a.malhas) { const p = m.geometry.attributes.position; if (p.userData?.boné || !/cabeca|short0|^garcom$/.test(m.name)) continue; p.userData = { boné: true }; for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = Math.min(1, Math.max(0, (y - 1.668) / 0.02)); if (k > 0) p.setXYZ(i, p.getX(i) * (1 - 0.10 * k), 1.668 + (y - 1.668) * (1 - 0.35 * k), 0.048 + (p.getZ(i) - 0.048) * (1 - 0.10 * k)); } p.needsUpdate = true; }
  for (const m of a.malhas) if (/short0/.test(m.name) || /short0/.test(m.material.name)) { const q = m.geometry.attributes.position, ix = m.geometry.index; if (!ix || ix.userData?.aparado) continue; const fica = []; for (let i = 0; i < ix.count; i += 3) { const v = [0, 1, 2].map((j) => ix.getX(i + j)); if (v.some((j) => q.getY(j) < 1.674)) fica.push(...v); } m.geometry.setIndex(fica); m.geometry.index.userData = { aparado: true }; }
  return b;
}
