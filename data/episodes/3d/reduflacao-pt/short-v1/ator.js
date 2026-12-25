// Ator riggado (MPFB, esqueleto de nomes Mixamo): clipe de base por t e, por cima, tronco, cabeça, olhar, braços com IK,
// mãos e rosto calculados. Nada depende do quadro anterior: pose(t) parte sempre da pose de repouso.
import * as THREE from "three";
import { lim, lerp, mod, rad, suave, entre, hash } from "./util.js";

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const Q = () => new THREE.Quaternion();
export const Y = V(0, 1, 0);
const DEDOS = ["Index", "Middle", "Ring", "Pinky"];

// curvatura dos dedos por pose, em graus: [junta1, junta2, junta3] por dedo; polegar [oposição, junta1, junta2, junta3]
export const MAOS = {
  relaxada: { Index: [14, 22, 12], Middle: [20, 26, 14], Ring: [25, 28, 16], Pinky: [28, 28, 16], Thumb: [8, 6, 8, 8] },
  mesa: { Index: [3, 5, 3], Middle: [3, 6, 3], Ring: [4, 6, 4], Pinky: [5, 7, 4], Thumb: [0, -4, 0, 0] },
  aberta: { Index: [2, 5, 3], Middle: [0, 5, 3], Ring: [3, 7, 4], Pinky: [7, 9, 5], Thumb: [-6, -4, 2, 2] },
  punho: { Index: [62, 78, 42], Middle: [66, 80, 44], Ring: [69, 80, 46], Pinky: [72, 78, 46], Thumb: [34, 18, 26, 30] },
  // palma na parede do balde: dedos quase retos, abraçando a curva
  balde: { Index: [10, 16, 10], Middle: [10, 18, 12], Ring: [12, 20, 12], Pinky: [15, 22, 12], Thumb: [-4, 0, 6, 8] },
  aponta: { Index: [4, 6, 4], Middle: [62, 78, 42], Ring: [68, 80, 44], Pinky: [70, 78, 44], Thumb: [30, 18, 24, 26] },
  pinca: { Index: [42, 38, 16], Middle: [46, 44, 22], Ring: [52, 50, 26], Pinky: [54, 50, 26], Thumb: [34, 14, 14, 10] },
  talher: { Index: [38, 42, 18], Middle: [58, 66, 36], Ring: [66, 74, 42], Pinky: [70, 74, 42], Thumb: [30, 16, 20, 22] },
};

export class Ator {
  constructor(gltf) {
    this.obj = new THREE.Group();
    this.corpo = gltf.scene; this.obj.add(this.corpo);
    this.ossos = {}; this.malhas = []; this.formas = [];
    this.corpo.traverse((n) => {
      if (n.isBone) this.ossos[n.name] = n;
      if (n.isMesh) { this.malhas.push(n); n.frustumCulled = false; if (n.morphTargetDictionary) this.formas.push(n); }
    });
    this.repouso = Object.values(this.ossos).map((o) => [o, o.position.clone(), o.quaternion.clone()]);
    this.mixer = new THREE.AnimationMixer(this.corpo);
    this.acoes = Object.fromEntries(gltf.animations.map((c) => [c.name, this.mixer.clipAction(c)]));
    this.medir();
  }

  // eixos das mãos e dos dedos, tirados da pose de repouso (independem do giro dos ossos no arquivo)
  medir() {
    this.obj.updateMatrixWorld(true);
    const p = (n) => this.ossos[n].getWorldPosition(V());
    this.braco = {};
    for (const lado of ["Left", "Right"]) {
      const mao = this.ossos[`${lado}Hand`], volta = mao.matrixWorld.clone().invert();
      const loc = (n) => p(n).applyMatrix4(volta);
      const f = loc(`${lado}HandMiddle1`).normalize();
      const s = loc(`${lado}HandIndex1`).sub(loc(`${lado}HandPinky1`)); s.addScaledVector(f, -s.dot(f)).normalize();
      const palma = V().crossVectors(f, s).multiplyScalar(lado === "Left" ? 1 : -1);
      const dedos = {};
      const noOsso = (osso, v) => v.clone().applyQuaternion(mao.getWorldQuaternion(Q())).applyQuaternion(osso.getWorldQuaternion(Q()).invert()).normalize();
      // girar o dedo para a palma: eixo = f x palma
      const eixo = V().crossVectors(f, palma).normalize();
      for (const d of DEDOS) dedos[d] = [1, 2, 3].map((i) => { const o = this.ossos[`${lado}Hand${d}${i}`]; return [o, o.quaternion.clone(), noOsso(o, eixo)]; });
      const op = f.clone().multiplyScalar(lado === "Left" ? 1 : -1);
      dedos.Thumb = [1, 2, 3].map((i) => {
        const o = this.ossos[`${lado}HandThumb${i}`], d = i < 3 ? loc(`${lado}HandThumb${i + 1}`).sub(loc(`${lado}HandThumb${i}`)).normalize() : null;
        const ex = d ? V().crossVectors(d, V().copy(palma).addScaledVector(s, -0.9).normalize()).normalize() : null;
        return [o, o.quaternion.clone(), ex ? noOsso(o, ex) : null, noOsso(o, op)];
      });
      dedos.Thumb[2][2] = dedos.Thumb[1][2].clone();
      this.braco[lado] = {
        ombro: this.ossos[`${lado}Arm`], cotovelo: this.ossos[`${lado}ForeArm`], mao, f, palma, dedos,
        l1: p(`${lado}Arm`).distanceTo(p(`${lado}ForeArm`)), l2: p(`${lado}ForeArm`).distanceTo(p(`${lado}Hand`)),
        palmo: p(`${lado}Hand`).distanceTo(p(`${lado}HandMiddle1`)),
      };
    }
    const cab = this.ossos.Head;
    this.frenteCab = V(0, 0, 1).applyQuaternion(cab.getWorldQuaternion(Q()).invert());
    this.cimaCab = Y.clone().applyQuaternion(cab.getWorldQuaternion(Q()).invert());
  }

  // camadas = {clipe: [peso, tempo]}; os pesos somam 1
  base(camadas) {
    this.mixer.stopAllAction(); // sem isso o mixer acha que o osso já está na pose e não escreve nada
    for (const [o, p, q] of this.repouso) { o.position.copy(p); o.quaternion.copy(q); }
    for (const [k, a] of Object.entries(this.acoes)) {
      const c = camadas[k];
      if (!c || c[0] <= 0) { a.stop(); continue; }
      a.reset(); a.play(); a.setEffectiveWeight(c[0]); a.time = mod(c[1], a.getClip().duration);
    }
    this.mixer.update(0);
    this.obj.updateMatrixWorld(true);
  }

  girar(osso, q) { // gira o osso no mundo, em torno da própria cabeça
    const pai = osso.parent.getWorldQuaternion(Q()), atual = osso.getWorldQuaternion(Q());
    osso.quaternion.copy(pai.invert().multiply(q.clone().multiply(atual)));
    osso.updateMatrixWorld(true);
  }

  eixos() { // frente e esquerda do personagem no mundo
    const q = this.obj.getWorldQuaternion(Q());
    return { frente: V(0, 0, 1).applyQuaternion(q), esq: V(1, 0, 0).applyQuaternion(q) };
  }

  // inclina (frente +), torce (para a esquerda do personagem +) e pende (para a esquerda +), em graus, repartido na coluna
  tronco({ inclina = 0, torce = 0, pende = 0, ombros = 0 }) {
    const { frente, esq } = this.eixos();
    for (const [n, w] of [["Spine", 0.3], ["Spine1", 0.35], ["Spine2", 0.35]]) {
      const q = Q().setFromAxisAngle(Y, rad(torce * w));
      q.multiply(Q().setFromAxisAngle(esq, rad(inclina * w))).multiply(Q().setFromAxisAngle(frente, rad(-pende * w)));
      this.girar(this.ossos[n], q);
    }
    if (ombros) for (const [n, s] of [["LeftShoulder", 1], ["RightShoulder", -1]]) this.girar(this.ossos[n], Q().setFromAxisAngle(frente, rad(ombros * s)));
  }

  // cabeça e olhos rumo a um ponto do mundo; parte = quanto a cabeça leva (o resto vai para os olhos)
  olhar(alvo, { parte = 0.75, parteP = parte, aceno = 0, nega = 0, tomba = 0, maxY = 62, maxP = 34, desvio = [0, 0], olho = null } = {}) { // olho: quando os olhos chegam antes da cabeça
    const cab = this.ossos.Head, pesc = this.ossos.Neck;
    const c = cab.getWorldPosition(V()); c.y += 0.07;
    const local = alvo.clone().sub(c);
    const dir = (osso) => { const q = osso.getWorldQuaternion(Q()); return this.frenteCab.clone().applyQuaternion(q); };
    const ang = (v) => [Math.atan2(v.x, v.z), Math.atan2(v.y, Math.hypot(v.x, v.z))];
    const base = new THREE.Vector3().copy(this.eixos().frente), [by] = ang(base), [ay0, ap] = ang(local);
    const dentro = (a) => mod(a + Math.PI, 2 * Math.PI) - Math.PI;
    const ay = dentro(ay0 - by);
    const querY = lim(ay * parte, -rad(maxY), rad(maxY)) + rad(nega), querP = lim(ap * parteP, -rad(maxP), rad(maxP)) - rad(aceno);
    const [cy, cp] = ang(dir(cab)); const dy = dentro(by + querY - cy), dp = querP - cp;
    for (const [o, w] of [[pesc, 0.45], [cab, 0.55]]) {
      const q = Q().setFromAxisAngle(Y, dy * w); this.girar(o, q);
      const lado = V().crossVectors(Y, dir(cab)).setY(0).normalize();
      this.girar(o, Q().setFromAxisAngle(lado, -dp * w));
    }
    if (tomba) this.girar(cab, Q().setFromAxisAngle(dir(cab), rad(-tomba)));
    // o que falta vai para os olhos
    const v = (olho ? olho.clone().sub(c) : local).normalize().applyQuaternion(cab.getWorldQuaternion(Q()).invert());
    const lado = V().crossVectors(this.cimaCab, this.frenteCab);
    const yaw = Math.atan2(v.dot(lado), v.dot(this.frenteCab)), pitch = Math.asin(lim(v.dot(this.cimaCab), -1, 1));
    const gx = lim(yaw / rad(32), -1, 1) + desvio[0], gy = lim(pitch / rad(26), -1, 1) + desvio[1];
    return {
      eyeLookOutLeft: lim(gx), eyeLookInRight: lim(gx), eyeLookInLeft: lim(-gx), eyeLookOutRight: lim(-gx),
      eyeLookUpLeft: lim(gy), eyeLookUpRight: lim(gy), eyeLookDownLeft: lim(-gy), eyeLookDownRight: lim(-gy),
    };
  }

  // braço com IK: pos = punho no mundo; dedos e palma = direções no mundo; polo = para onde o cotovelo aponta
  alcancar(lado, { pos, dedos, palma, polo, peso = 1 }) {
    if (peso <= 0) return;
    const b = this.braco[lado];
    const S = b.ombro.getWorldPosition(V()), E0 = b.cotovelo.getWorldPosition(V()), W0 = b.mao.getWorldPosition(V());
    const qMao0 = b.mao.getWorldQuaternion(Q());
    const alvo = W0.clone().lerp(pos, peso);
    const d = V().subVectors(alvo, S); const max = (b.l1 + b.l2) * 0.998, min = Math.abs(b.l1 - b.l2) * 1.05;
    const dist = lim(d.length(), min, max); d.normalize();
    const cosA = lim((b.l1 * b.l1 + dist * dist - b.l2 * b.l2) / (2 * b.l1 * dist), -1, 1), senA = Math.sqrt(1 - cosA * cosA);
    const pl = polo.clone(); const pl0 = V().subVectors(E0, S); pl0.addScaledVector(d, -pl0.dot(d));
    pl.addScaledVector(d, -pl.dot(d)).normalize(); if (pl0.lengthSq() > 1e-6 && peso < 1) pl.lerp(pl0.normalize(), 1 - peso).normalize();
    const E = S.clone().addScaledVector(d, b.l1 * cosA).addScaledVector(pl, b.l1 * senA), T = S.clone().addScaledVector(d, dist);
    this.girar(b.ombro, Q().setFromUnitVectors(V().subVectors(E0, S).normalize(), V().subVectors(E, S).normalize()));
    const W1 = b.mao.getWorldPosition(V()), E1 = b.cotovelo.getWorldPosition(V());
    this.girar(b.cotovelo, Q().setFromUnitVectors(V().subVectors(W1, E1).normalize(), V().subVectors(T, E1).normalize()));
    if (!dedos) return;
    // orientação da mão a partir de dedos e palma
    const f = dedos.clone().normalize(), n = palma.clone().addScaledVector(f, -palma.dot(f)).normalize();
    const deBase = (a, c) => { const m = new THREE.Matrix4().makeBasis(a, c, V().crossVectors(a, c)); return Q().setFromRotationMatrix(m); };
    let qMao = deBase(f, n).multiply(deBase(b.f, b.palma).invert());
    if (peso < 1) qMao = qMao0.slerp(qMao, peso);
    // parte do giro do punho vai para o antebraço (pronação): sem isso a pele do punho torce
    const eixo = V().subVectors(b.mao.getWorldPosition(V()), b.cotovelo.getWorldPosition(V())).normalize();
    const qAgora = b.mao.getWorldQuaternion(Q()), dif = qMao.clone().multiply(qAgora.invert());
    const proj = eixo.x * dif.x + eixo.y * dif.y + eixo.z * dif.z; let giro = 2 * Math.atan2(proj, dif.w);
    giro = mod(giro + Math.PI, 2 * Math.PI) - Math.PI;
    this.girar(b.cotovelo, Q().setFromAxisAngle(eixo, lim(giro, -2.4, 2.4) * 0.6));
    const pai = b.mao.parent.getWorldQuaternion(Q()).invert();
    b.mao.quaternion.copy(pai.multiply(qMao)); b.mao.updateMatrixWorld(true);
  }

  // perna com IK: leva o tornozelo a um ponto do mundo e devolve ao pé a direção que ele tinha (pé travado no chão)
  pisar(lado, pos) {
    const A0 = this.ossos[`${lado}UpLeg`], B0 = this.ossos[`${lado}Leg`], C0 = this.ossos[`${lado}Foot`], q0 = C0.getWorldQuaternion(Q());
    const S = A0.getWorldPosition(V()), E = B0.getWorldPosition(V()), W = C0.getWorldPosition(V()), l1 = S.distanceTo(E), l2 = E.distanceTo(W);
    const d = V().subVectors(pos, S), dist = lim(d.length(), 0.2, (l1 + l2) * 0.999); d.normalize();
    const cosA = lim((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1), senA = Math.sqrt(1 - cosA * cosA);
    const pl = this.eixos().frente.addScaledVector(this.eixos().esq, lado === "Left" ? 0.15 : -0.15); pl.addScaledVector(d, -pl.dot(d)).normalize();
    const E1 = S.clone().addScaledVector(d, l1 * cosA).addScaledVector(pl, l1 * senA), T = S.clone().addScaledVector(d, dist);
    this.girar(A0, Q().setFromUnitVectors(V().subVectors(E, S).normalize(), V().subVectors(E1, S).normalize()));
    this.girar(B0, Q().setFromUnitVectors(V().subVectors(C0.getWorldPosition(V()), B0.getWorldPosition(V())).normalize(), V().subVectors(T, B0.getWorldPosition(V())).normalize()));
    C0.quaternion.copy(C0.parent.getWorldQuaternion(Q()).invert().multiply(q0)); C0.updateMatrixWorld(true);
  }

  // dedos: pose fixa ou mistura de duas
  mao(lado, pose, outra = null, k = 0) {
    const a = MAOS[pose], c = outra ? MAOS[outra] : a, b = this.braco[lado];
    for (const d of DEDOS) b.dedos[d].forEach(([o, q0, eixo], i) => o.quaternion.copy(q0).multiply(Q().setFromAxisAngle(eixo, rad(lerp(a[d][i], c[d][i], k)))));
    b.dedos.Thumb.forEach(([o, q0, eixo, op], i) => {
      o.quaternion.copy(q0);
      if (i === 0) o.quaternion.multiply(Q().setFromAxisAngle(op, rad(lerp(a.Thumb[0], c.Thumb[0], k))));
      o.quaternion.multiply(Q().setFromAxisAngle(eixo, rad(lerp(a.Thumb[i + 1], c.Thumb[i + 1], k))));
    });
    b.mao.updateMatrixWorld(true);
  }

  rosto(pesos, canta = 0) { // cantando, a arcada de baixo some mais cedo: nas vogais fechadas ela aparecia torta por cima do lábio
    const aberta = Math.max(suave(entre(pesos.jawOpen || 0, 0.29, 0.35)), canta * suave(entre(pesos.jawOpen || 0, 0.03, 0.12))); // daqui para cima aparece o fundo da boca
    for (const m of this.malhas) if (m.material.userData.aberta) m.material.userData.aberta.value = aberta;
    for (const m of this.formas) {
      m.morphTargetInfluences.fill(0);
      // os dentes de baixo descem mais que o lábio: sem isso a boca aberta mostra só a arcada de baixo; com a boca
      // bem aberta, descem até sumir no escuro
      const dente = /teeth|tongue/.test(m.name);
      for (const [n, w] of Object.entries(pesos)) { const i = m.morphTargetDictionary[n]; if (i !== undefined) m.morphTargetInfluences[i] = dente && n === "jawOpen" ? w * lerp(1.45 + 0.95 * suave(entre(w, 0.29, 0.42)), 2.6, canta) : w; }
    }
  }

  ponto(osso, dx = 0, dy = 0, dz = 0) { return this.ossos[osso].getWorldPosition(V()).add(V(dx, dy, dz)); }
}

// piscadas de 2 a 5 s, com um par rápido de vez em quando; lista fixa por semente
export function piscadas(dur, semente, inicio = 0.7) {
  const a = []; let x = inicio;
  for (let k = 0; x < dur; k++) { a.push(x); x += 1.9 + 2.2 * hash(k + semente); }
  return a;
}
export const piscar = (t, lista) => lista.reduce((w, b) => {
  const d = t - b; return Math.max(w, d < 0 || d > 0.21 ? 0 : d < 0.07 ? d / 0.07 : d < 0.1 ? 1 : 1 - (d - 0.1) / 0.11);
}, 0);
// sacadas: pequenos desvios do olhar, trocados a cada 0,5 a 1,2 s
export function sacadas(dur, semente) {
  const a = []; let x = 0;
  for (let k = 0; x < dur; k++) { a.push([x, (hash(k * 3 + semente) - 0.5) * 0.16, (hash(k * 3 + semente + 1) - 0.5) * 0.1]); x += 0.5 + 0.7 * hash(k * 3 + semente + 2); }
  return (t) => { let i = 0; while (i + 1 < a.length && t >= a[i + 1][0]) i++; const p = a[Math.max(0, i - 1)], s = a[i], k = suave(entre(t, s[0], s[0] + 0.06)); return [lerp(p[1], s[1], k), lerp(p[2], s[2], k)]; };
}

// leva um clipe de um ator para outro de mesmo esqueleto e proporções diferentes: só o giro relativo ao repouso, sem
// mexer no comprimento dos ossos (o cliente veio só com clipes sentados)
export function emprestarClipe(de, para, nome) {
  const clipe = de.acoes[nome].getClip(), rep = (a) => Object.fromEntries(a.repouso.map(([o, , q]) => [o.name, q])), qa = rep(de), qb = rep(para), faixas = [];
  for (const f of clipe.tracks) {
    const [osso, prop] = f.name.split("."); if (prop !== "quaternion" || !qb[osso]) continue;
    const v = f.values.slice(), q = Q(); for (let i = 0; i < v.length; i += 4) { q.fromArray(v, i).premultiply(qa[osso].clone().invert()).premultiply(qb[osso]); q.toArray(v, i); }
    faixas.push(new THREE.QuaternionKeyframeTrack(f.name, f.times.slice(), v));
  }
  para.acoes[nome] = para.mixer.clipAction(new THREE.AnimationClip(nome, clipe.duration, faixas));
}
