// "A onça levou meu chapéu" (teste): causo de humor, voz do Caio como substituta. three.js em CPU (render.py).
// Toda ação fica presa a uma palavra de tempos-final.json. window.renderFrame(f) não usa relógio.
import * as THREE from "three";
import { criarPeao, posarPeao, criarFelino, posarFelino, ADULTA } from "./personagens.js";

const L = 1080, A = 1920, FPS = 30;
const rad = (g) => (g * Math.PI) / 180;
const lim = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, k) => a + (b - a) * k;
const suave = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const degrau = (a, b, x) => suave(lim((x - a) / (b - a)));
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g, "");
const resto = (v, m) => ((v % m) + m) % m;
const V3 = THREE.Vector3;
const vec = (x, y, z) => new V3(x, y, z);
const mixV = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
const kf = (arr, t) => { if (t <= arr[0][0]) return arr[0][1]; for (let i = 0; i < arr.length - 1; i++) { const [t0, v0] = arr[i], [t1, v1] = arr[i + 1]; if (t < t1) return lerp(v0, v1, suave((t - t0) / (t1 - t0))); } return arr[arr.length - 1][1]; };
const kfc = (arr, t) => { // cores: [[t, "#hex"], ...]
  if (t <= arr[0][0]) return new THREE.Color(arr[0][1]);
  for (let i = 0; i < arr.length - 1; i++) { const [t0, c0] = arr[i], [t1, c1] = arr[i + 1]; if (t < t1) return new THREE.Color(c0).lerp(new THREE.Color(c1), suave((t - t0) / (t1 - t0))); }
  return new THREE.Color(arr[arr.length - 1][1]);
};

async function iniciar() {
  const fonte = new FontFace("Cena", "url(./fonte.woff2)", { weight: "100 900" });
  document.fonts.add(await fonte.load());
  const tempos = await (await fetch("./tempos-final.json")).json();
  const DUR = tempos.total_ms / 1000;
  const IN = (n) => tempos.cenas[n - 1].inicio / 1000, FIM = (n) => tempos.cenas[n - 1].fim / 1000;
  const T = (n, palavra, k = 0) => {
    const achadas = tempos.cenas[n - 1].palavras.filter((p) => norm(p.text) === norm(palavra));
    if (!achadas[k]) throw new Error(`palavra ${palavra} (${k}) não existe na cena ${n}`);
    return achadas[k].start_ms / 1000;
  };
  // marcos do roteiro
  const C2 = IN(2) - 0.2, C3 = IN(3) - 0.2, C4 = IN(4) - 0.2, C5 = IN(5) - 0.2;
  const tAi = T(2, "Aí"), tEla = T(2, "ela"), tCheirou = T(2, "cheirou"), tCheirei = T(2, "cheirei");
  const tLarguei = T(3, "Larguei"), tSubi = T(3, "subi"), tComeu = T(3, "comeu"), tToda = T(3, "toda"), tDeitou = T(3, "deitou"), tDormiu = T(3, "dormiu"), tRoncando = T(3, "roncando");
  const tComendo = T(4, "noite"), tRezando = T(4, "lá"), tBaix = T(4, "cima"), tNasceu = T(4, "nasceu"), tAcordou = T(4, "acordou"), tOlhou = T(4, "olhou"), tBocejou = T(4, "bocejou"), tFoi = T(4, "foi");
  const tLing5 = T(5, "linguiça"), tBolso = T(5, "bolso"), tPreto = FIM(5) + 1.6;

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  const ESC = 0.75;
  renderer.setPixelRatio(1); renderer.setSize(L * ESC, A * ESC);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.2;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2("#c9a47c", 0.02);
  const camera = new THREE.PerspectiveCamera(46, L / A, 0.05, 400);

  // céu: cúpula com cor por vértice (topo e horizonte mudam com a hora do causo)
  const ceuGeo = new THREE.SphereGeometry(180, 18, 12), ceuCores = new Float32Array(ceuGeo.attributes.position.count * 3);
  ceuGeo.setAttribute("color", new THREE.BufferAttribute(ceuCores, 3));
  const ceu = new THREE.Mesh(ceuGeo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false, depthWrite: false })); ceu.renderOrder = -1; scene.add(ceu);
  const sol = new THREE.DirectionalLight("#ffc890", 2.4); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0005; sol.shadow.normalBias = 0.03;
  Object.assign(sol.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 60 });
  const hemi = new THREE.HemisphereLight("#a0b0e0", "#6a5a48", 1.2);
  scene.add(sol, sol.target, hemi);

  const mundo = new THREE.Group(); scene.add(mundo);
  const mat = (cor, extra = {}) => new THREE.MeshLambertMaterial({ color: cor, flatShading: true, ...extra });
  const malha = (geo, cor, x, y, z, pai = mundo, sombra = true) => { const m = new THREE.Mesh(geo, mat(cor)); m.position.set(x, y, z); m.castShadow = sombra; m.receiveShadow = true; pai.add(m); return m; };

  // terreno facetado (cor por face) e trilha
  {
    const g = new THREE.PlaneGeometry(120, 80, 60, 40); g.rotateX(-Math.PI / 2); g.translate(15, 0, 0);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), amp = 0.35 * lim((Math.abs(z - 1.4) - 2.2) / 5); p.setY(i, amp * (Math.sin(x * 0.21) * Math.cos(z * 0.23) + 0.5 * Math.sin(x * 0.5 + z * 0.37))); }
    const t = g.toNonIndexed(); t.computeVertexNormals();
    const cs = new Float32Array(t.attributes.position.count * 3), base = new THREE.Color("#5b7a3a");
    for (let f = 0; f < cs.length / 9; f++) { const c = base.clone().offsetHSL((hash(f * 1.3) - 0.5) * 0.04, 0, (hash(f * 2.1 + 4) - 0.5) * 0.08); for (let k = 0; k < 3; k++) cs.set([c.r, c.g, c.b], (f * 3 + k) * 3); }
    t.setAttribute("color", new THREE.BufferAttribute(cs, 3));
    const terreno = new THREE.Mesh(t, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true })); terreno.receiveShadow = true; mundo.add(terreno);
    const trilha = new THREE.Mesh(new THREE.PlaneGeometry(60, 1.5), mat("#9a7a4c")); trilha.rotation.x = -Math.PI / 2; trilha.position.set(15, 0.02, 1.4); trilha.receiveShadow = true; mundo.add(trilha);
    for (let i = 0; i < 14; i++) { // colinas de poucas faces
      const a = 0.6 + (i / 13) * 1.9, d = 85 + hash(i) * 25, h = 8 + hash(i + 5) * 14;
      const m = new THREE.Mesh(new THREE.ConeGeometry(16 + hash(i + 9) * 10, h, 5 + (i % 2), 1), new THREE.MeshLambertMaterial({ color: new THREE.Color("#4a5a6a").offsetHSL(0, 0, hash(i + 3) * 0.05), flatShading: true }));
      m.position.set(15 + Math.cos(a) * d * 1.2, h / 2 - 0.4, -Math.sin(a) * d); mundo.add(m);
    }
  }
  // capim e arbustos de poucas faces
  {
    const lam = new THREE.ConeGeometry(0.04, 1, 3, 1, true); lam.translate(0, 0.5, 0); const geos = [];
    for (let i = 0; i < 1500; i++) {
      const x = -3 + hash(i * 3) * 32, z = -12 + hash(i * 3 + 1) * 24; if (Math.abs(z - 1.4) < 1.0) continue;
      const g = lam.clone(), m = new THREE.Matrix4(); m.compose(vec(x, 0, z), new THREE.Quaternion().setFromEuler(new THREE.Euler((hash(i) - 0.5) * 0.4, hash(i + 5) * 6.28, (hash(i + 9) - 0.5) * 0.4)), vec(1.4, 0.35 + hash(i + 2) * 0.5, 1.4)); g.applyMatrix4(m);
      const c = new THREE.Color(["#4a6a30", "#5f7f3a", "#3e5a2c", "#728a40"][i % 4]), cs = new Float32Array(g.attributes.position.count * 3);
      for (let k = 0; k < cs.length; k += 3) { cs[k] = c.r; cs[k + 1] = c.g; cs[k + 2] = c.b; }
      g.setAttribute("color", new THREE.BufferAttribute(cs, 3)); geos.push(g.index ? g.toNonIndexed() : g);
    }
    const cap = new THREE.Mesh(mergeGeos(geos), new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide })); mundo.add(cap);
    for (const [x, z, r] of [[11.2, 1.75, 0.5], [3.0, -1.5, 0.7], [14, -1, 1.0], [1, 4, 0.6], [5, 3.2, 0.5]]) malha(new THREE.IcosahedronGeometry(r, 0), "#3a5a2c", x, r * 0.55, z).scale.y = 0.85;
  }
  function mergeGeos(geos) { // união simples de BufferGeometry não indexadas com position/color
    let n = 0; for (const g of geos) n += g.attributes.position.count;
    const pos = new Float32Array(n * 3), col = new Float32Array(n * 3); let o = 0;
    for (const g of geos) { pos.set(g.attributes.position.array, o * 3); col.set(g.attributes.color.array, o * 3); o += g.attributes.position.count; }
    const r = new THREE.BufferGeometry(); r.setAttribute("position", new THREE.BufferAttribute(pos, 3)); r.setAttribute("color", new THREE.BufferAttribute(col, 3)); r.computeVertexNormals(); return r;
  }

  // jabuticabeira: tronco com jabuticabas pretas, galho para sentar e copa
  const TRONCO = vec(8.2, 0, 0.6), GALHO = { topo: 2.2, de: vec(8.2, 2.2, 0.6), ate: vec(6.5, 2.3, 1.05) };
  {
    malha(new THREE.CylinderGeometry(0.28, 0.42, 3.4, 7), "#5a4232", TRONCO.x, 1.7, TRONCO.z);
    for (let i = 0; i < 70; i++) { const a = hash(i) * 6.28, y = 0.5 + hash(i + 1) * 2.2; malha(new THREE.IcosahedronGeometry(0.035, 0), "#150e1c", TRONCO.x + Math.cos(a) * (0.33 - y * 0.03), y, TRONCO.z + Math.sin(a) * (0.33 - y * 0.03), mundo, false); }
    const d = GALHO.ate.clone().sub(GALHO.de), len = d.length();
    const b = malha(new THREE.CylinderGeometry(0.1, 0.14, len, 6), "#5a4232", (GALHO.de.x + GALHO.ate.x) / 2, GALHO.topo - 0.1, (GALHO.de.z + GALHO.ate.z) / 2);
    b.quaternion.setFromUnitVectors(vec(0, 1, 0), d.clone().normalize()); b.position.y = (GALHO.de.y + GALHO.ate.y) / 2 - 0.12;
    for (let i = 0; i < 9; i++) { const r = 1.0 + hash(i) * 0.5; malha(new THREE.IcosahedronGeometry(r, 0), ["#2f5a34", "#3a6a3a", "#274e2e"][i % 3], TRONCO.x + (hash(i + 3) - 0.5) * 2.6, 3.7 + hash(i + 5) * 0.9, TRONCO.z + (hash(i + 7) - 0.5) * 2.4); }
  }

  // personagens
  const peao = criarPeao({ sombra: true }); mundo.add(peao.obj);
  const onca = criarFelino(ADULTA, { sombra: true }); mundo.add(onca.g);
  // embornal com linguiça
  const bolsa = new THREE.Group(); mundo.add(bolsa);
  const bolsaCorpo = malha(new THREE.IcosahedronGeometry(0.17, 0), "#8a6a3a", 0, 0, 0, bolsa); bolsaCorpo.scale.set(1, 1.1, 0.7);
  const linguicas = Array.from({ length: 4 }, (_, i) => { const m = malha(new THREE.CylinderGeometry(0.035, 0.035, 0.34, 6), "#b5453a", (i - 1.5) * 0.06, 0.2, 0, bolsa); m.rotation.z = (i - 1.5) * 0.18; return m; });
  const pocket = malha(new THREE.CylinderGeometry(0.03, 0.03, 0.22, 6), "#b5453a", 0, 0, 0, peao.pelve, false); pocket.visible = false;
  // Zzz
  const zTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const p = c.getContext("2d"); p.font = "900 100px Cena"; p.textAlign = "center"; p.textBaseline = "middle"; p.lineWidth = 12; p.strokeStyle = "#1a2030"; p.strokeText("Z", 64, 70); p.fillStyle = "#f4f1e6"; p.fillText("Z", 64, 70); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const zzz = Array.from({ length: 3 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: zTex, transparent: true, opacity: 0, depthWrite: false, fog: false })); mundo.add(s); return s; });
  const chapeu = peao.chapeu; let chapeuEm = "peao";
  const poeChapeu = (onde) => { if (onde === chapeuEm) return; chapeuEm = onde; (onde === "peao" ? peao.cab : onde === "onca" ? onca.cab : mundo).add(chapeu); if (onde === "peao") chapeu.scale.setScalar(1); };

  // ---------- tempo de dia, por palavra ----------
  const NOITE_T = "#0e1535", NOITE_H = "#1c2448";
  const clima = (t) => ({
    topo: kfc([[0, NOITE_T], [IN(2) - 0.4, NOITE_T], [IN(2) + 0.3, "#4a72b8"], [tCheirei, "#3a5a98"], [IN(3), "#2a3470"], [tComeu, "#141c44"], [IN(4), NOITE_T], [tBaix, NOITE_T], [tNasceu + 1.2, "#4a72c0"], [IN(5), "#6aa4e6"], [DUR, "#6aa4e6"]], t),
    hor: kfc([[0, NOITE_H], [IN(2) - 0.4, NOITE_H], [IN(2) + 0.3, "#ffc078"], [tCheirei, "#ff9a5c"], [IN(3), "#c06a70"], [tComeu, "#4a3a6a"], [IN(4), NOITE_H], [tBaix, NOITE_H], [tNasceu + 0.4, "#e07a6a"], [tNasceu + 2.0, "#ffc890"], [IN(5), "#ffe2b8"], [DUR, "#ffe2b8"]], t),
    solCor: kfc([[0, "#8aa8ff"], [IN(2) - 0.4, "#8aa8ff"], [IN(2) + 0.3, "#ffcf98"], [tCheirei, "#ff9a58"], [IN(3), "#c0708c"], [tComeu, "#8aa8ff"], [tNasceu - 0.8, "#8aa8ff"], [tNasceu + 1.2, "#ffc890"], [IN(5), "#fff0d0"], [DUR, "#fff0d0"]], t),
    solInt: kf([[0, 2.3], [IN(2) - 0.4, 2.3], [IN(2) + 0.3, 2.4], [tCheirei, 2.0], [IN(3), 1.4], [tComeu, 2.0], [tNasceu - 0.8, 2.0], [tNasceu + 1.2, 2.3], [IN(5), 2.8], [DUR, 2.8]], t),
    solAlt: kf([[0, 0.7], [IN(2) - 0.4, 0.7], [IN(2) + 0.3, 0.34], [tCheirei, 0.16], [IN(3), 0.5], [tComeu, 0.8], [tNasceu - 0.8, 0.8], [tNasceu + 1.2, 0.3], [IN(5), 0.55], [DUR, 0.7]], t),
    hemi: kfc([[0, "#5a72b8"], [IN(2) - 0.4, "#5a72b8"], [IN(2) + 0.3, "#b0b8e8"], [tCheirei, "#a08ab0"], [tComeu, "#5a72b8"], [tNasceu - 0.8, "#5a72b8"], [tNasceu + 2, "#c8b8d8"], [DUR, "#c8d4f0"]], t),
    hemiInt: kf([[0, 1.6], [IN(2) - 0.4, 1.6], [IN(2) + 0.3, 1.4], [tCheirei, 1.2], [tComeu, 1.4], [tNasceu - 0.8, 1.4], [tNasceu + 2, 1.5], [DUR, 1.7]], t),
  });
  const aplicaClima = (t, foco) => {
    const c = clima(t), pos = ceuGeo.attributes.position;
    for (let i = 0; i < pos.count; i++) { const k = lim(pos.getY(i) / 120), cor = c.hor.clone().lerp(c.topo, Math.pow(k, 0.6)); ceuCores.set([cor.r, cor.g, cor.b], i * 3); }
    ceuGeo.attributes.color.needsUpdate = true; ceu.position.copy(camera.position);
    scene.fog.color.copy(c.hor).lerp(c.topo, 0.25); scene.fog.density = lerp(0.016, 0.02, 1 - c.solAlt);
    sol.color.copy(c.solCor); sol.intensity = c.solInt; hemi.color.copy(c.hemi); hemi.intensity = c.hemiInt; hemi.groundColor.set("#5a4a3c");
    const az = rad(60); sol.position.set(foco.x - Math.cos(az) * 30, 12 + c.solAlt * 30, foco.z + Math.sin(az) * -30 - 10); sol.target.position.copy(foco);
    sol.shadow.camera.updateProjectionMatrix();
  };

  // ---------- estados ----------
  const TRILHA_Z = 1.4;
  const PARA = vec(6.2, 0, TRILHA_Z), BASE = vec(7.5, 0, 1.35), SENTA = vec(7.35, 0, 0.9); // onde ele para, corre até e senta
  const ASSENTO_Y = GALHO.topo + 0.1 - 0.54;
  const VELO = 0.95, X0 = PARA.x - VELO * (tEla - IN(2));
  const marcha = (dist, ciclo, duty, passo, lev) => { // pés e braços de uma caminhada (quadro do peão: +z à frente)
    const fase = dist / ciclo, pe = (off) => { const u = resto(fase + off, 1); let z, y = 0; if (u < duty) z = passo / 2 - passo * (u / duty); else { const w = (u - duty) / (1 - duty); z = -passo / 2 + passo * suave(w); y = lev * Math.sin(Math.PI * w); } return [z, y]; };
    const [zr, yr] = pe(0), [zl, yl] = pe(0.5);
    return { peR: [-0.115, yr, zr], peL: [0.115, yl, zl], fase };
  };
  // peão: devolve os parâmetros de posarPeao (ou null se não aparece)
  const estadoPeao = (t) => {
    const base = { t, medo: 0.4, trem: 0.004, maoR: [-0.27, 0.72, 0.03], maoL: [0.27, 0.72, 0.03] };
    // cena 1: sentado no galho, sem chapéu, de frente (a onça vai embora)
    const sentado = (extra = {}) => ({ ...base, x: SENTA.x, z: SENTA.z, y: ASSENTO_Y, yaw: rad(8), crouch: 1, peR: [-0.115, -0.1, 0.30], peL: [0.115, -0.1, 0.30], maoR: [-0.3, 0.56, 0.15], maoL: [0.3, 0.56, 0.15], ...extra });
    if (t < C2) return sentado({ medo: lerp(0.7, 1, degrau(0, C2, t)), trem: 0.01, headYaw: 0.05 * Math.sin(t * 3), headPitch: 0.3, eyeX: 0.15 * Math.sin(t * 7), eyeY: -1, maoR: [-0.3, 0.56, 0.15], maoL: [0.3, 0.56, 0.15] });
    if (t < C3) { // cena 2: anda com o embornal; para na hora da onça
      const k = lim((t - IN(2)) / (tEla - IN(2))), parou = degrau(tEla - 0.6, tEla - 0.1, t), dist = lerp(0, PARA.x - X0, suave(k) * 0 + k), andando = 1 - parou;
      const x = X0 + VELO * Math.min(t - IN(2), tEla - IN(2)), g = marcha(x, 1.15, 0.6, 0.62, 0.11);
      const balanco = Math.sin(g.fase * 2 * Math.PI) * 0.16 * andando;
      const medo = lerp(0.35, 1, degrau(tEla - 0.2, tCheirei, t));
      const cheira = degrau(tCheirou, tCheirei, t);
      return { ...base, x, z: TRILHA_Z, y: 0, yaw: rad(90), crouch: 0.06 + 0.03 * Math.abs(Math.sin(g.fase * 2 * Math.PI)) * andando + 0.3 * parou * cheira, medo, trem: 0.003 + 0.012 * parou,
        peR: andando > 0.5 ? g.peR : [-0.115, 0, 0.1], peL: andando > 0.5 ? g.peL : [0.115, 0, -0.1], headYaw: 0, headPitch: 0.04, eyeX: 0.8 * parou, eyeY: 0,
        maoR: [-0.2, 0.62 + 0.04 * Math.sin(g.fase * 12), 0.05 + balanco * 0.5], maoL: [0.27, 0.72, balanco] };
    }
    if (t < C4) { // cena 3: larga o embornal, corre até a árvore, sobe e senta no galho
      const tCorre = tLarguei + 0.25, k = lim((t - tCorre) / (tSubi - tCorre)), sobe = lim((t - tSubi) / 0.95), corre = t >= tCorre && t < tSubi;
      if (t < tCorre) return { ...base, x: PARA.x, z: TRILHA_Z, yaw: rad(90), crouch: 0.2 * degrau(tLarguei - 0.2, tLarguei, t), medo: 1, trem: 0.012, eyeX: 0.8, maoR: [-0.2, 0.62 - 0.35 * degrau(tLarguei, tLarguei + 0.2, t), 0.1], maoL: [0.27, 0.72, 0.0] };
      if (corre) { const d = lerp(PARA.x, BASE.x, suave(k)), g = marcha(d * 2.2, 1.9, 0.4, 0.95, 0.2); const s = Math.sin(g.fase * 2 * Math.PI);
        return { ...base, x: d, z: lerp(TRILHA_Z, BASE.z, k), yaw: rad(90 - 25 * k), crouch: 0.14 + 0.05 * Math.abs(s), medo: 1, trem: 0.008, peR: g.peR, peL: g.peL, eyeX: 0.4, headPitch: 0.1, maoR: [-0.25, 0.85, 0.1 + 0.3 * s], maoL: [0.25, 0.85, 0.1 - 0.3 * s] }; }
      if (sobe < 1) { const a = suave(sobe), alvo = vec(SENTA.x, ASSENTO_Y, SENTA.z), de = vec(BASE.x, 0, BASE.z), arco = Math.sin(Math.PI * a) * 0.6;
        return { ...base, x: lerp(de.x, alvo.x, a), z: lerp(de.z, alvo.z, a), y: lerp(0, alvo.y, a) + arco, yaw: rad(lerp(65, 8, a)), crouch: lerp(0.3, 1, a), medo: 1, trem: 0.01, peR: [-0.115, 0.15, 0.0], peL: [0.115, 0.15, 0.0], eyeX: 0, maoR: [-0.3, 1.2, 0.2], maoL: [0.3, 1.2, 0.2] }; }
      const treme = 0.012 * (1 - degrau(tDeitou, tRoncando, t));
      return sentado({ medo: lerp(1, 0.7, degrau(tDeitou, tRoncando, t)), trem: treme, headYaw: -0.15, eyeX: -0.6 * Math.sin(Math.min(t - tSubi, 2) * 2) * (1 - degrau(tDormiu, tRoncando, t)), eyeY: -0.5, headPitch: 0.12 });
    }
    if (t < C5) { // cena 4: noite no galho: come jabuticaba, reza, cochila; amanhece; vê a onça indo embora
      const come = degrau(tComendo, tComendo + 0.3, t) * (1 - degrau(tNasceu - 0.5, tNasceu - 0.2, t)), reza = 0;
      const acorda = degrau(tNasceu, tAcordou, t), olha = degrau(tOlhou, tOlhou + 0.4, t);
      const mordida = come * Math.max(0, Math.sin((t - tComendo) * 4.5));
      return sentado({ medo: lerp(0.6, 0.35, acorda), trem: 0.003, headYaw: -0.1, headPitch: 0.12 + 0.18 * reza + 0.02 * mordida, eyeX: -0.2, eyeY: lerp(-0.5, 0.0, olha),
        maoR: mixV(mixV([-0.3, 0.56, 0.15], [-0.06, 1.02 + 0.02 * mordida, 0.3], come), [-0.03, 0.9, 0.32], reza), maoL: mixV(mixV([0.3, 0.56, 0.15], [0.3, 0.56, 0.15], come), [0.03, 0.9, 0.32], reza) });
    }
    // cena 5: sentado, de frente, tranquilo; a linguiça aparece no bolso
    const bate = Math.max(0, Math.sin((t - tBolso) * 7)) * degrau(tBolso - 0.2, tBolso, t) * (1 - degrau(tBolso + 0.5, tBolso + 0.7, t));
    return sentado({ medo: 0.1, trem: 0.002, headYaw: 0.05, headPitch: 0.0, eyeX: 0.1, yaw: rad(2), maoL: mixV([0.3, 0.56, 0.15], [0.21, 0.5, 0.32], bate), maoR: [-0.3, 0.56, 0.15] });
  };
  // onça: posição/pose por tempo (retorna null se fora da cena)
  const dist4 = (t) => 0; // (reservado)
  const estadoOnca = (t) => {
    const e = (o) => ({ t, ...o });
    if (t < C2) return e({ x: 8.35, z: 1.9, yaw: rad(90), fase: 0, vel: 0, passo: 0.5, agacha: 2.0 + 0.015 * Math.sin(t * 2.2), cabPitch: -0.5, rabo: 0.3 }); // cena 1: dormindo embaixo da árvore
    if (t < C3) { // cena 2: some atrás do arbusto, ergue a cabeça, cheira, avança um pouco
      const sobe = degrau(tAi + 0.8, tEla + 0.2, t), cheira = Math.sin((t - tEla) * 6) * degrau(tEla + 0.6, tCheirou, t) * (1 - degrau(tCheirei, tCheirei + 0.6, t));
      const x = lerp(12.7, 11.8, degrau(tCheirou - 0.4, tCheirei + 0.5, t)), z = lerp(0.85, 1.2, degrau(tCheirou - 0.4, tCheirei + 0.5, t));
      return t < tAi + 0.6 ? null : e({ x, z, yaw: rad(-100), fase: resto(lerp(0, 0.6, degrau(tCheirou - 0.4, tCheirei + 0.5, t)), 1), vel: 0.4 * degrau(tCheirou - 0.4, tCheirou, t), passo: 0.5, agacha: lerp(0.9, 0.3, sobe), cabPitch: 0.1 - 0.18 * cheira, alerta: 0.5, rabo: 0.5 });
    }
    if (t < C4) { // cena 3: chega ao embornal, come, deita e dorme
      const vai = degrau(tLarguei, tComeu - 0.2, t), x = lerp(11.6, PARA.x + 0.35, vai), z = lerp(1.2, TRILHA_Z + 0.25, vai);
      const deita = degrau(tDeitou - 0.3, tDeitou + 0.9, t), xs = lerp(x, 8.35, degrau(tToda, tDeitou, t)), zs = lerp(z, 1.9, degrau(tToda, tDeitou, t));
      const come = degrau(tComeu - 0.2, tComeu, t) * (1 - degrau(tToda, tToda + 0.3, t)), mastiga = Math.sin(t * 9) * come;
      const mov = vai < 1 ? 1 : (t > tToda && t < tDeitou + 0.5 ? 1 : 0);
      const d = (vai < 1 ? (x - 11.6) : 0) + (t > tToda ? (xs - (PARA.x + 0.35)) : 0);
      return e({ x: xs, z: zs, yaw: rad(vai < 1 ? -100 : lerp(-100, 90, degrau(tToda, tToda + 0.4, t))), fase: resto(Math.abs(d) * 0.62 / 0.5, 1), vel: 0.7 * mov, passo: 0.5, agacha: 2.0 * deita, cabPitch: lerp(0.25, 0.9, come) - 0.5 * deita + 0.08 * mastiga, alerta: 0, rabo: lerp(1, 0.3, deita), corpoYaw: 0 });
    }
    if (t < C5) { // cena 4: dorme; o chapéu cai nela; acorda, olha para cima, boceja, vai embora
      const acorda = degrau(tAcordou - 0.2, tAcordou + 0.6, t), olha = degrau(tOlhou, tOlhou + 0.4, t), boceja = Math.sin(lim((t - tBocejou) / 1.1) * Math.PI), vai = lim((t - tFoi) / (FIM(4) + 0.4 - tFoi));
      const respira = 0.015 * Math.sin(t * 2.2);
      return e({ x: lerp(8.35, 8.35 + 3.2, vai), z: lerp(1.9, 1.6, vai), yaw: rad(lerp(90, 90, 1)), fase: resto(vai * 3.2 * 0.62 / 0.55 * 1.0, 1), vel: vai > 0 ? 0.8 : 0, passo: 0.55, agacha: 2.0 * (1 - acorda) + 0.0 + respira, cabPitch: lerp(-0.5, 0.2, acorda) - 0.5 * boceja + 0.2 * olha, cabYaw: lerp(0, -0.3, olha) * (1 - vai), alerta: acorda * 0.4, rabo: 0.6 });
    }
    return e({ x: 12.4, z: 1.6, yaw: rad(90), fase: 0, vel: 0, passo: 0.5, cabPitch: 0.2 }); // cena 5: longe, de chapéu
  };

  // ---------- quadro: aplica estados ----------
  const cabecaPeao = new V3(), cabecaOnca = new V3(), tmp = new V3();
  const atualizar = (t) => {
    const ep = estadoPeao(t); posarPeao(peao, { ...ep, lag: 0 });
    const eo = estadoOnca(t); onca.g.visible = !!eo; if (eo) posarFelino(onca, eo);
    // embornal: na mão até largar; no chão até a onça comer
    const maoPos = peao.bra[0].mao.getWorldPosition(new V3());
    if (t < tLarguei + 0.2) { bolsa.visible = t >= C2 || t < 0; bolsa.position.set(maoPos.x, maoPos.y - 0.12, maoPos.z); bolsa.rotation.set(0, 0, 0.05 * Math.sin(t * 5)); }
    else { const q = lim((t - tLarguei - 0.2) / 0.35); bolsa.visible = t < tToda + 0.4; bolsa.position.set(PARA.x + 0.45, lerp(maoPos.y - 0.1, 0.17, q * q), TRILHA_Z - 0.25); bolsa.rotation.set(0, 0.5, lerp(0.05, 1.2, q)); }
    bolsa.visible = bolsa.visible && t >= C2 && t < tToda + 0.4;
    linguicas.forEach((m, i) => { m.visible = t < tComeu + (i + 1) * (tToda - tComeu) / 4; });
    pocket.visible = t >= tLing5; pocket.position.set(0.19, -0.17, 0.09); pocket.rotation.set(0.1, 0, -0.3);
    // chapéu: no peão até cair; voa até a cabeça da onça; fica nela. Na cena 1 já está na onça (flash-forward)
    const tCai = tRezando + 0.15, durCai = 0.8;
    peao.obj.updateMatrixWorld(true); onca.g.updateMatrixWorld(true);
    const cabO = onca.cab.localToWorld(new V3(0, ADULTA.headS * 0.95, ADULTA.headS * 0.3));
    if (t >= tCai + durCai) { poeChapeu("onca"); chapeu.position.set(0, ADULTA.headS * 1.05, ADULTA.headS * 0.2); chapeu.scale.setScalar(0.78); chapeu.rotation.set(-0.12, 0, 0.1); }
    else if (t >= tCai) {
      poeChapeu("mundo"); const k = (t - tCai) / durCai, ini = peao.cab.localToWorld(new V3(0, 0.42, 0)); ini.set(SENTA.x, ASSENTO_Y + 1.55, SENTA.z);
      chapeu.scale.setScalar(0.88); chapeu.position.set(lerp(ini.x, cabO.x, k) + 0.15 * Math.sin(k * 6), lerp(ini.y, cabO.y, k * k) + 0.3 * Math.sin(k * Math.PI), lerp(ini.z, cabO.z, k)); chapeu.rotation.set(0.6 * k, 3 * k, 0.4 * Math.sin(k * 5));
    } else { poeChapeu("peao"); chapeu.position.set(0, 0.4, 0); }
    // Zzz da onça dormindo
    zzz.forEach((s, i) => { const k = resto((t - tDormiu) * 0.45 + i / 3, 1), on = (t >= tDormiu && t < tAcordou) ? Math.sin(Math.PI * k) : 0; s.material.opacity = on; s.scale.setScalar(0.25 + 0.3 * k);
      s.position.set(cabO.x + 0.1 + 0.3 * k, cabO.y + 0.2 + 0.9 * k, cabO.z + 0.2); });
    peao.cab.getWorldPosition(cabecaPeao); onca.cab.getWorldPosition(cabecaOnca);
    onca.olhos.forEach(({ o, s }) => { s.material.opacity = 0; });
  };

  // ---------- câmera ----------
  const olhar = (pos, alvo, fov, tre = [0, 0, 0]) => { camera.fov = fov; camera.updateProjectionMatrix(); camera.position.set(pos.x + tre[0], pos.y + tre[1], pos.z + tre[2]); camera.lookAt(alvo); camera.updateMatrixWorld(); };
  const cabecaPrevista = (eo) => vec(eo.x + Math.sin(eo.yaw) * 1.62, 0.8, eo.z + Math.cos(eo.yaw) * 1.62); // onde fica a cabeça da onça
  let foco = vec(8, 0, 1);
  const cabecaDormindo = vec(8.35 + 1.62, 0.7, 1.9); // cabeça da onça deitada (de frente para +x)
  const HEAD_Y = ASSENTO_Y + 1.32; // altura do rosto dele sentado
  const planoCamera = (t) => {
    const tre = [0.004 * Math.sin(t * 1.7), 0.004 * Math.sin(t * 2.3), 0];
    const rosto = (k) => olhar(vec(SENTA.x + 0.5 - 0.1 * k, HEAD_Y - 0.05, SENTA.z + 2.0 - 0.3 * k), vec(SENTA.x, HEAD_Y - 0.1, SENTA.z), 30, tre);
    // cena 1: gancho tenso. Close dele no galho olhando para baixo; depois, de cima, a onça dormindo embaixo
    if (t < C2) { foco = vec(8.0, 1.5, 1.2); const corte = Math.min(2.0, C2 - 1.2); if (t < corte) return rosto(suave(lim(t / corte)));
      const k = suave(lim((t - corte) / (C2 - corte))); return olhar(vec(SENTA.x + 2.6 - 0.5 * k, ASSENTO_Y + 2.7, SENTA.z + 3.8 - 0.4 * k), vec(8.3, 0.7, 1.9), 62, tre); }
    if (t < C3) {
      const ep = estadoPeao(t), px = ep.x;
      if (t < tEla - 0.15) { foco = vec(px, 1, 1.4); return olhar(vec(px + 0.5, 1.0, 4.8), vec(px + 0.6, 0.95, 1.4), 52, tre); }
      if (t < tCheirou - 0.1) { const eo0 = estadoOnca(t) || { x: 12.7, z: 0.85, yaw: rad(-100) }, cb = cabecaPrevista(eo0); foco = vec(cb.x, 0.8, cb.z); return olhar(vec(cb.x - 3.0, 0.75, cb.z + 1.1), vec(cb.x, 0.8, cb.z), 34, tre); }
      if (t < tCheirei - 0.2) { const eo = estadoOnca(t) || { x: 11.6, z: 1.2, yaw: rad(-100) }, cb = cabecaPrevista(eo); foco = vec(cb.x, 0.8, cb.z); return olhar(vec(cb.x - 2.5, 0.7, cb.z + 0.9), vec(cb.x, 0.82, cb.z), 28, tre); }
      foco = vec(px, 1.1, 1.4); return olhar(vec(px + 0.9, 1.35, TRILHA_Z + 1.5), vec(px, 1.25, TRILHA_Z), 34, tre);
    }
    if (t < C4) {
      if (t < tSubi - 0.1) { foco = vec(7, 0.8, 1.4); return olhar(vec(5.4, 1.0, 5.4), vec(7.2, 0.9, 1.4), 50, tre); }
      if (t < tComeu - 0.2) { foco = vec(7.5, 1.5, 1); return olhar(vec(lerp(5.0, 5.8, suave(lim((t - tSubi) / 1.6))), 0.7, 4.2), vec(7.4, 1.9, 1.0), 56, tre); }
      if (t < tToda + 0.25) { foco = vec(PARA.x + 0.5, 0.4, TRILHA_Z); return olhar(vec(PARA.x - 1.1, 0.75, TRILHA_Z + 2.6), vec(PARA.x + 0.5, 0.45, TRILHA_Z - 0.25), 46, tre); }
      if (t < tDormiu + 0.3) { foco = vec(7.8, 0.8, 1.5); return olhar(vec(4.8, 1.1, 5.8), vec(7.8, 1.4, 1.4), 60, tre); }
      foco = vec(9.0, 0.7, 1.9); return olhar(vec(lerp(7.4, 7.8, suave(lim((t - tDormiu) / 1.5))), 0.8, 3.7), vec(9.0, 0.7, 1.9), 36, tre);
    }
    if (t < C5) {
      const tQueda = tRezando + 0.15, durQ = 0.8;
      if (t < tQueda - 0.1) { foco = vec(8, 1.5, 1.2); return rosto(suave(lim((t - C4) / (tQueda - C4)))); }
      if (t < tQueda + durQ + 0.3) { const k = lim((t - tQueda) / durQ); foco = vec(8.0, 1.2, 1.4); return olhar(vec(SENTA.x + 1.6, ASSENTO_Y + 0.7, SENTA.z + 3.0), vec(8.0, lerp(ASSENTO_Y + 1.5, 0.7, k * k), 1.4), 42, tre); }
      if (t < tAcordou - 0.2) { foco = vec(8.2, 1.2, 1.3); return olhar(vec(4.8, 1.3, 6.0), vec(7.9, 1.5, 1.2), 60, tre); }
      if (t < tBocejou - 0.15) { foco = vec(8.8, 0.9, 1.9); return olhar(vec(6.3, 1.0, 4.3), vec(8.6, 0.8, 1.9), 44, tre); }
      if (t < tFoi - 0.1) { foco = cabecaDormindo; return olhar(vec(cabecaDormindo.x - 1.3, 0.85, cabecaDormindo.z + 2.0), vec(cabecaDormindo.x, 0.85, cabecaDormindo.z), 30, tre); }
      const eo = estadoOnca(t); foco = vec(eo.x + 0.5, 0.8, eo.z); return olhar(vec(eo.x - 1.2, 1.0, 4.4), vec(eo.x + 1.2, 1.0, eo.z), 42, tre);
    }
    foco = vec(7.4, 2.4, 1);
    if (t < tLing5 - 0.25) { const k = suave(lim((t - C5) / (tLing5 - C5))); return olhar(vec(lerp(7.9, 7.6, k), ASSENTO_Y + 1.5, lerp(4.1, 3.5, k)), vec(7.35, ASSENTO_Y + 1.15, 0.9), 36, tre); }
    return olhar(vec(SENTA.x + 0.9, ASSENTO_Y + 0.65, SENTA.z + 1.8), vec(SENTA.x + 0.15, ASSENTO_Y + 0.45, SENTA.z + 0.1), 34, tre);
  };

  // ---------- legenda e quadro ----------
  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");
  const palavras = tempos.cenas.flatMap((s) => s.palavras.map((p) => ({ ...p, fimCena: s.fim })));
  const legenda = (t) => {
    let atual = null; for (const p of palavras) if (t * 1000 >= p.start_ms) atual = p;
    if (!atual || t * 1000 >= atual.fimCena + 120) return;
    const txt = atual.text.replace(/[.,:…]+$/g, "");
    c.save(); c.font = `900 100px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round"; c.lineWidth = 22; c.strokeStyle = "rgba(0,0,0,0.9)"; c.strokeText(txt, L / 2, 1480); c.fillStyle = "#fff6d8"; c.fillText(txt, L / 2, 1480); c.restore();
  };
  const vinheta = (forca) => { const v = c.createRadialGradient(L / 2, A / 2, 420, L / 2, A / 2, 1250); v.addColorStop(0, "rgba(0,0,6,0)"); v.addColorStop(1, `rgba(0,0,6,${forca})`); c.fillStyle = v; c.fillRect(0, 0, L, A); };
  window.renderFrame = (f) => {
    const t = f / FPS;
    if (t >= tPreto) { c.fillStyle = "#000"; c.fillRect(0, 0, L, A); return tela.toDataURL("image/jpeg", 0.92); }
    const T0 = performance.now();
    atualizar(t); planoCamera(t); aplicaClima(t, foco);
    renderer.render(scene, camera); c.clearRect(0, 0, L, A); c.drawImage(renderer.domElement, 0, 0, L, A);
    const T1 = performance.now();
    vinheta(0.4); legenda(t);
    const url = tela.toDataURL("image/jpeg", 0.92); const T2 = performance.now();
    window.dep = { render: Math.round(T1 - T0), overlays_jpeg: Math.round(T2 - T1) };
    return url;
  };
    const ev = []; const som = (t, nome, db = -12, fim = null) => ev.push([+t.toFixed(3), nome, db, fim === null ? null : +fim.toFixed(3)]);
  som(0, "sons/viola", -26, DUR);
  som(IN(2) - 0.3, "sons/grilos", -30, FIM(4) + 0.3);
  for (let k = 0; IN(2) + 0.15 + k * 0.6 < tEla - 0.5; k++) som(IN(2) + 0.15 + k * 0.6, k % 2 ? "sons/passo2" : "sons/passo", -17);
  som(tCheirou - 0.15, "sons/farejo", -13);
  som(tLarguei + 0.45, "impacts/impact-light-soft", -13);
  for (let j = 0; j < 4; j++) som(tLarguei + 0.3 + j * 0.24, j % 2 ? "sons/passo2" : "sons/passo", -12);
  som(tSubi + 0.35, "swishes-and-zips/swish-soft", -16);
  som(tComeu, "sons/mastigar", -15, tToda + 0.3);
  som(tDormiu + 0.1, "sons/ronco", -12, tAcordou - 0.1);
  som(tRezando + 0.15 + 0.8, "bounce-spin-zoom/move-spring", -13);
  som(tAcordou - 0.1, "foley/foley-fabric-slide", -17);
  som(tBocejou - 0.15, "sons/bocejo", -11);
  for (let k = 0; tFoi + 0.2 + k * 0.55 < FIM(4) + 0.3; k++) som(tFoi + 0.2 + k * 0.55, k % 2 ? "sons/passo2" : "sons/passo", -21);
  som(tLing5, "pops/pop-small-in", -15);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS); window.marcos = {}; window.pronto = true;
}
iniciar().catch((err) => { window.erro = String(err.stack || err); });
