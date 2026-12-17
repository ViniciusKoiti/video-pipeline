// Objetos da mesa feitos por código, com as texturas originais de arte/comidas.py, e os modelos CC0 do Poly Haven
// (tampo de madeira e cadeira). Medidas reais, em metros.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { hash, rad, lerp, lim } from "./util.js";

const COMIDA = "./pacotes/rodizio-adulto/comida/", POLY = "./pacotes/polyhaven/texturas/";
const texturas = new THREE.TextureLoader();
async function tex(url, cor = true, rx = 1, ry = rx) {
  const t = await texturas.loadAsync(url); if (cor) t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; return t;
}
async function comida(nome, extra = {}, rug = true, rx = 1, ry = rx) {
  const [map, normalMap, roughnessMap] = await Promise.all([tex(`${COMIDA}${nome}.jpg`, true, rx, ry), tex(`${COMIDA}${nome}_nrm.jpg`, false, rx, ry), rug ? tex(`${COMIDA}${nome}_rug.jpg`, false, rx, ry) : null]);
  return new THREE.MeshStandardMaterial({ map, normalMap, roughnessMap, roughness: rug ? 1 : 0.4, metalness: 0, ...extra });
}
const malha = (geo, m, sombra = true) => { const x = new THREE.Mesh(geo, m); x.castShadow = sombra; x.receiveShadow = true; return x; };
const ruido3 = (x, y, z) => (Math.sin(x * 3.1 + y * 1.7) + Math.sin(y * 4.3 + z * 2.3 + 1.3) + Math.sin(z * 3.7 + x * 2.9 + 4.1)) / 3;

// superfície fechada em torno de uma curva: ponto(u,v) -> [x,y,z]
function superficie(nu, nv, ponto, fechaV = true, mapa = (u, v) => [u, v]) {
  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { pos.push(...ponto(i / nu, j / nv)); uv.push(...mapa(i / nu, j / nv)); }
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * (nv + 1) + j, b = a + nv + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry();
  // volume com sinal: se a parametrização saiu do avesso, inverte os triângulos
  let vol = 0;
  for (let i = 0; i < idx.length; i += 3) {
    const [a, b, d] = [idx[i] * 3, idx[i + 1] * 3, idx[i + 2] * 3];
    vol += pos[a] * (pos[b + 1] * pos[d + 2] - pos[b + 2] * pos[d + 1]) - pos[a + 1] * (pos[b] * pos[d + 2] - pos[b + 2] * pos[d]) + pos[a + 2] * (pos[b] * pos[d + 1] - pos[b + 1] * pos[d]);
  }
  if (vol < 0) for (let i = 0; i < idx.length; i += 3) [idx[i + 1], idx[i + 2]] = [idx[i + 2], idx[i + 1]];
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g.computeVertexNormals();
  if (fechaV) { // costura v=0/v=1: mesma normal nos dois lados
    const n = g.attributes.normal;
    for (let i = 0; i <= nu; i++) { const a = i * (nv + 1), b = a + nv; const s = new THREE.Vector3(n.getX(a) + n.getX(b), n.getY(a) + n.getY(b), n.getZ(a) + n.getZ(b)).normalize(); n.setXYZ(a, s.x, s.y, s.z); n.setXYZ(b, s.x, s.y, s.z); }
  }
  return g;
}

// picanha dobrada em C, com a gordura do lado de fora; o espeto passa pelo eixo Y
function geoPicanha(semente) {
  const R0 = 0.034, A0 = 0.0245, B0 = 0.034, abre = rad(138); // a textura depende desta conta: superficie_picanha em arte/comidas.py
  return superficie(48, 32, (u, v) => {
    const ang = lerp(-abre, abre, u), ponta = Math.sqrt(Math.max(0, 1 - Math.pow(Math.abs(2 * u - 1), 7)));
    const f = v * 2 * Math.PI, c = -Math.cos(f), s = -Math.sin(f);
    const sup = (x, e) => Math.sign(x) * Math.pow(Math.abs(x), e); // seção: retângulo de cantos redondos
    const n = 1 + 0.16 * ruido3(u * 5 + semente * 3, v * 5, semente * 7) + 0.05 * ruido3(u * 17, v * 15, semente);
    const r = R0 + sup(c, 0.62) * A0 * ponta * n, y = sup(s, 0.62) * B0 * ponta * n * (0.92 + 0.12 * Math.sin(u * 4 + semente));
    // o C fica deitado num plano que contém o espeto: a curva aparece de lado
    return [y, Math.sin(ang) * r, Math.cos(ang) * r - 0.018];
  });
}

// fatia: meia-lua com capa de gordura, levemente dobrada; a face usa a textura "fatia" no quadrado -1..1
function geoFatia(semente, meio = 0.5) {
  const contorno = [], n = 44;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2; let x = Math.cos(a), y = Math.sin(a);
    if (y >= -0.1) { x *= 0.97; y = y * 1.30 - 0.45; } else { y = Math.max(-0.60, y * 1.5 - 0.45); x *= 0.97; }
    contorno.push([x, y]);
  }
  const e = 0.0065, esc = 0.052, pos = [], uv = [], idx = [];
  const alto = (x, y) => 0.010 * Math.sin(x * 1.5 + semente * 2.3) * Math.cos(y * 1.1 + semente) + 0.003 * ruido3(x * 2, y * 2, semente);
  const aneis = [[0, 1], [0.45, 1], [0.8, 1], [0.95, 0.85], [1, 0.35], [1, -0.35], [0.95, -0.85], [0.6, -1], [0, -1]];
  aneis.forEach(([k, z]) => contorno.forEach(([x, y]) => {
    const px = x * k, py = -0.05 + (y + 0.05) * k;
    pos.push(px * esc, alto(px, py) + z * e, -py * esc * 0.86);
    const m = z > -0.4 ? 1 : 0.985; uv.push(0.5 + px * 0.5 * m, 0.5 + py * 0.5 * m);
  }));
  for (let r = 0; r < aneis.length - 1; r++) for (let i = 0; i < n; i++) { const a = r * n + i, b = r * n + ((i + 1) % n), c = a + n, d = b + n; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  void meio; return g;
}

function geoLinguica(comp, raio, curva, semente) {
  return superficie(30, 14, (u, v) => {
    const s = (u - 0.5) * 2, ponta = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(s), 5)), 0.5), a = v * Math.PI * 2;
    const r = raio * ponta * (1 + 0.05 * ruido3(u * 6, v * 3, semente)) + (Math.abs(s) > 0.985 ? 0 : 0.0004);
    const x = s * comp / 2, y0 = curva * (1 - s * s);
    return [x, y0 + Math.cos(a) * r, Math.sin(a) * r];
  });
}

// coxinha da asa / coxa: gorda de um lado, osso do outro
function geoFrango(semente) {
  return superficie(26, 16, (u, v) => {
    const a = v * Math.PI * 2, perfil = u < 0.68 ? Math.sin(Math.PI * Math.pow(u / 0.95, 0.62)) : lerp(Math.sin(Math.PI * Math.pow(0.68 / 0.95, 0.62)), 0.22, Math.pow((u - 0.68) / 0.32, 0.7));
    const r = 0.026 * Math.max(0.0, perfil) * (1 + 0.10 * ruido3(u * 5, v * 4 + semente, semente * 3)) * (u >= 1 ? 0 : 1);
    return [(u - 0.4) * 0.105, Math.cos(a) * r * 0.92, Math.sin(a) * r];
  });
}

// o perfil tem de ir de baixo para cima por fora; "desce" marca os que foram escritos ao contrário
const torno = (perfil, lados = 48, desce = false) => new THREE.LatheGeometry((desce ? [...perfil].reverse() : perfil).map(([r, y]) => new THREE.Vector2(r, y)), lados);

export async function criarObjetos() {
  const mPics = await Promise.all([1, 2, 3].map((i) => comida(`picanha${i}`, { envMapIntensity: 1.25 })));
  const [mFat, mLin, mFra, mPud, tampoC, tampoN, tampoR, rotulo, linho] = await Promise.all([
    comida("fatia"), comida("linguica"), comida("frango"), comida("pudim"),
    tex(`${POLY}oak_wood_planks/Diffuse.jpg`, true, 1.15, 0.8), tex(`${POLY}oak_wood_planks/nor_gl.jpg`, false, 1.15, 0.8), tex(`${POLY}oak_wood_planks/Rough.jpg`, false, 1.15, 0.8),
    tex(`${COMIDA}rotulo.jpg`), tex(`${POLY}rough_linen/nor_gl.jpg`, false, 3),
  ]);
  for (const m of mPics) m.normalScale.set(0.8, 0.8); mLin.normalScale.set(0.28, 0.28); mFra.normalScale.set(0.4, 0.4); mFat.normalScale.set(0.6, 0.6); mFat.envMapIntensity = 1.2; mLin.envMapIntensity = 1.2;
  const aco = new THREE.MeshStandardMaterial({ color: "#d9dde0", metalness: 0.6, roughness: 0.26, envMapIntensity: 1.4 });
  const madeira = new THREE.MeshStandardMaterial({ color: "#4a2815", roughness: 0.55 });
  const latao = new THREE.MeshStandardMaterial({ color: "#b98a3a", metalness: 1, roughness: 0.32 });
  const louca = new THREE.MeshStandardMaterial({ color: "#f3efe8", roughness: 0.16, envMapIntensity: 0.9 });
  const tampo = new THREE.MeshStandardMaterial({ map: tampoC, normalMap: tampoN, roughnessMap: tampoR, roughness: 0.85, color: "#8f7763" }); tampo.normalScale.set(0.5, 0.5);

  // ---- mesa de madeira maciça, com quina chanfrada
  const mesa = () => {
    const g = new THREE.Group(), L0 = 1.24, P = 0.86, e = 0.045, f = new THREE.Shape(), q = 0.03;
    f.moveTo(-L0 / 2 + q, -P / 2); f.lineTo(L0 / 2 - q, -P / 2); f.quadraticCurveTo(L0 / 2, -P / 2, L0 / 2, -P / 2 + q); f.lineTo(L0 / 2, P / 2 - q); f.quadraticCurveTo(L0 / 2, P / 2, L0 / 2 - q, P / 2); f.lineTo(-L0 / 2 + q, P / 2); f.quadraticCurveTo(-L0 / 2, P / 2, -L0 / 2, P / 2 - q); f.lineTo(-L0 / 2, -P / 2 + q); f.quadraticCurveTo(-L0 / 2, -P / 2, -L0 / 2 + q, -P / 2);
    const geo = new THREE.ExtrudeGeometry(f, { depth: e - 0.012, bevelEnabled: true, bevelSize: 0.006, bevelThickness: 0.006, bevelSegments: 2, curveSegments: 6 });
    geo.rotateX(Math.PI / 2); geo.translate(0, 0.75 - 0.006, 0);
    const p = geo.attributes.position, u = geo.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / L0 + 0.5, (p.getZ(i) + p.getY(i) * 0.9) / P + 0.1);
    g.add(malha(geo, tampo));
    const pe = new THREE.MeshStandardMaterial({ color: "#2e1a0f", roughness: 0.6 });
    const pes = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, z]) => new THREE.BoxGeometry(0.075, 0.70, 0.075).translate(x * (L0 / 2 - 0.09), 0.35, z * (P / 2 - 0.09)));
    pes.push(new THREE.BoxGeometry(L0 - 0.18, 0.08, 0.03).translate(0, 0.66, P / 2 - 0.09), new THREE.BoxGeometry(L0 - 0.18, 0.08, 0.03).translate(0, 0.66, -P / 2 + 0.09));
    g.add(malha(mergeGeometries(pes), pe));
    return g;
  };
  const geoPrato = torno([[0, 0.006], [0.085, 0.006], [0.097, 0.009], [0.112, 0.018], [0.146, 0.0255], [0.1475, 0.0245], [0.114, 0.0135], [0.098, 0.0], [0, 0.0]], 64, true);
  const prato = (esc = 1) => { const p = malha(geoPrato, louca); p.scale.setScalar(esc); return p; };

  // ---- talheres
  const cabo = (z0, z1, l0, l1) => { const g = new THREE.BoxGeometry(1, 0.004, 1, 1, 1, 6), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = p.getZ(i) + 0.5; p.setXYZ(i, p.getX(i) * lerp(l0, l1, k), p.getY(i), lerp(z0, z1, k)); } g.computeVertexNormals(); return g; };
  const geoGarfo = mergeGeometries([cabo(0, 0.125, 0.018, 0.008), cabo(0.125, 0.152, 0.008, 0.025), ...[-1.5, -0.5, 0.5, 1.5].map((i) => new THREE.BoxGeometry(0.0036, 0.0035, 0.05).translate(i * 0.0068, 0.0, 0.177))]);
  const geoFaca = mergeGeometries([cabo(0, 0.105, 0.019, 0.015), cabo(0.105, 0.2, 0.021, 0.019), cabo(0.2, 0.222, 0.019, 0.004)]);
  const cabinho = malha(new THREE.BoxGeometry(0.019, 0.010, 0.098).translate(0, 0, 0.049), madeira);
  const comCabo = (geo) => { const g = new THREE.Group(); g.add(malha(geo, aco), cabinho.clone()); return g; };
  const garfo = () => comCabo(geoGarfo), faca = () => comCabo(geoFaca);
  const guardanapo = () => { const g = new THREE.BoxGeometry(0.13, 0.006, 0.20, 10, 1, 12), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + 0.002 * ruido3(p.getX(i) * 40, 0, p.getZ(i) * 30)); g.computeVertexNormals(); return malha(g, new THREE.MeshStandardMaterial({ color: "#8e1f1a", roughness: 0.92, normalMap: linho })); };

  // ---- espetos: cabo no começo, ponta em +Y; origem no meio do cabo
  const baseEspeto = () => {
    const g = new THREE.Group();
    g.add(malha(new THREE.CylinderGeometry(0.0155, 0.0175, 0.135, 14), madeira)); // cabo: -0,0675 a 0,0675
    const anel = malha(new THREE.CylinderGeometry(0.0165, 0.0165, 0.012, 14), latao); anel.position.y = 0.0735; g.add(anel);
    const pomo = malha(new THREE.SphereGeometry(0.019, 12, 8), latao); pomo.position.y = -0.072; pomo.scale.y = 0.6; g.add(pomo);
    const lamina = malha(new THREE.BoxGeometry(0.009, 0.60, 0.0045), aco); lamina.position.y = 0.38; g.add(lamina);
    const ponta = malha(new THREE.ConeGeometry(0.0066, 0.04, 4), aco); ponta.position.y = 0.70; ponta.scale.z = 0.35; ponta.rotation.y = Math.PI / 4; g.add(ponta);
    return g;
  };
  const espetoNobre = () => {
    const g = baseEspeto();
    for (let i = 0; i < 3; i++) { const m = malha(geoPicanha(i + 1), mPics[i]); m.position.y = 0.285 + i * 0.128; m.rotation.y = [-1.12, -0.88, -1.25][i]; m.scale.setScalar([1.18, 1.24, 1.12][i]); g.add(m); }
    return g;
  };
  const gLin = [0, 1, 2, 3].map((i) => geoLinguica(0.125 + 0.01 * i, 0.0165, 0.012 + 0.004 * (i % 2), i)), gFra = [0, 1, 2].map((i) => geoFrango(i + 1));
  const espetoBarato = () => {
    const g = baseEspeto();
    for (let i = 0; i < 7; i++) {
      const lin = i % 2 === 0, m = malha(lin ? gLin[i % 4] : gFra[i % 3], lin ? mLin : mFra);
      m.position.set(lin ? 0 : 0.008, 0.225 + i * 0.060, 0); m.rotation.set(0, [0.1, 2.9, -0.15, 0.3, 0.2, 3.2, 0][i], [0.06, -0.1, -0.05, 0.12, 0.08, 0.1, -0.06][i]); m.scale.setScalar(lin ? 1 : 1.12); g.add(m);
    }
    return g;
  };
  const gFat = [0, 1, 2, 3].map((i) => geoFatia(i + 1));
  const fatia = (i) => malha(gFat[i % 4], mFat);
  // um pedaço barato: linguiça ou frango
  const barato = (i) => (i % 5 < 3 ? malha(gLin[i % 4], mLin) : malha(gFra[i % 3], mFra));

  // ---- garrafa de vinho e taça
  const vidro = new THREE.MeshStandardMaterial({ color: "#0b1f12", roughness: 0.06, metalness: 0, envMapIntensity: 1.9 });
  const garrafa = () => {
    const g = new THREE.Group();
    g.add(malha(torno([[0, 0], [0.034, 0], [0.0375, 0.004], [0.0378, 0.185], [0.0355, 0.205], [0.024, 0.226], [0.0158, 0.242], [0.0142, 0.262], [0.0140, 0.262]], 40), vidro));
    g.add(malha(torno([[0.0146, 0.238], [0.0150, 0.30], [0.0162, 0.302], [0.0162, 0.312], [0.0145, 0.3145], [0, 0.3145]], 28), new THREE.MeshStandardMaterial({ color: "#a37a2c", metalness: 0.9, roughness: 0.34 })));
    const rot = malha(new THREE.CylinderGeometry(0.0382, 0.0382, 0.086, 32, 1, true, -1.15, 2.3), new THREE.MeshStandardMaterial({ map: rotulo, roughness: 0.75 }), false); rot.position.y = 0.098; g.add(rot);
    return g;
  };
  const taca = () => {
    const g = new THREE.Group();
    const cristal = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.02, transparent: true, opacity: 0.16, envMapIntensity: 2.4, side: THREE.DoubleSide, depthWrite: false });
    const v = malha(torno([[0, 0.084], [0.018, 0.088], [0.030, 0.102], [0.035, 0.122], [0, 0.122]], 28), new THREE.MeshStandardMaterial({ color: "#4a0712", roughness: 0.06, envMapIntensity: 1.4 }), false); g.add(v);
    const c = malha(torno([[0.033, 0], [0.030, 0.003], [0.005, 0.006], [0.004, 0.075], [0.012, 0.080], [0.026, 0.092], [0.036, 0.115], [0.037, 0.140], [0.031, 0.185]], 32), cristal, false); c.renderOrder = 6; g.add(c);
    return g;
  };
  // ---- pudim no pratinho, com a calda
  const pudim = () => {
    const g = new THREE.Group();
    const perfil = [[0.022, 0.052], [0.026, 0.0565], [0.034, 0.0585], [0.052, 0.0585], [0.0600, 0.0565], [0.0645, 0.051], [0.0685, 0.034], [0.0730, 0.010], [0.0735, 0.006]];
    const geo = torno(perfil, 64, true), u = geo.attributes.uv; for (let i = 0; i < u.count; i++) { u.setY(i, lim(u.getY(i))); }
    g.add(malha(geo, mPud));
    g.add(malha(torno([[0.0215, 0.006], [0.021, 0.030], [0.022, 0.052]], 40), new THREE.MeshStandardMaterial({ color: "#4a1c06", roughness: 0.2, side: THREE.DoubleSide })));
    const poca = malha(new THREE.CircleGeometry(0.098, 56).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#5a2206", roughness: 0.06, envMapIntensity: 1.4 }), false); poca.position.y = 0.0075;
    const pp = poca.geometry.attributes.position; for (let i = 1; i < pp.count; i++) { const k = 0.86 + 0.12 * Math.sin(i * 0.7) * Math.sin(i * 0.23 + 1); pp.setX(i, pp.getX(i) * k); pp.setZ(i, pp.getZ(i) * k); }
    const base = malha(geoPrato, louca); base.scale.setScalar(0.86); g.add(poca, base);
    return g;
  };

  const cad = (await new GLTFLoader().loadAsync("./pacotes/rodizio-adulto/cadeira.glb")).scene;
  cad.traverse((n) => { if (n.isMesh) { n.castShadow = n.receiveShadow = true; const m = n.material; n.material = new THREE.MeshStandardMaterial({ map: m.map, normalMap: m.normalMap, roughness: 0.55, color: "#b98f78" }); } });
  const cadeira = () => cad.clone(true);
  return { mesa, prato, garfo, faca, guardanapo, espetoNobre, espetoBarato, fatia, barato, garrafa, taca, pudim, cadeira, mat: { aco, louca } };
}

// posições das fatias no prato: roda de fora, roda de dentro e o monte
export function lugarNoPrato(i, raio = 1) {
  const anel = i < 7 ? 0.068 : i < 12 ? 0.038 : 0.014, n = i < 7 ? 7 : i < 12 ? 5 : 4, a = ((i < 7 ? i : i < 12 ? i - 7 : i - 12) / n) * Math.PI * 2 + i * 0.13 + (i < 7 ? 0 : 0.6);
  return { x: Math.cos(a) * anel * raio, z: Math.sin(a) * anel * raio, y: i < 7 ? 0.020 : i < 12 ? 0.038 : 0.055, giro: -a + Math.PI / 2 + (hash(i + 3) - 0.5) * 0.7, cai: (hash(i + 11) - 0.5) * 0.35 };
}
