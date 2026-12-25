// Short musical da reduflação, 31,5 s. window.frameBlob(f) não usa relógio: tudo sai de t, da batida e das sílabas (canto.js).
// Mundo em metros: cliente em x<0 olhando para +x, atendente em x>0 olhando para -x, gôndola em z<0, câmera em z>0.
import * as THREE from "three";
import { prepararMotor } from "./motor.js";
import { montarMercado, barraDaMao, bone, cartaoLiso, maquininha, ALT, ETQ } from "./mercado.js";
import { carregar } from "./elenco.js";
import { emprestarClipe } from "./ator.js";
import { ESTILOS } from "./estilos.js";
import { EXP } from "./expressoes.js";
import { criarElenco, batida, golpe, FRASES, DUR, m, V, cara, soma } from "./canto.js";
import { L, A, FPS, rad, lim, lerp, entre, voltar, suave, chave } from "./util.js";

async function iniciar() {
  const q = new URLSearchParams(location.search), ESC = Number(q.get("escala") || 1), AM = Number(q.get("amostras") || 24);
  document.fonts.add(await new FontFace("Cena", "url(./fonte.woff2)", { weight: "100 900" }).load());
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(50, L / A, 0.02, 60), motor = await prepararMotor(scene, ESC, AM), { renderer } = motor;
  const mercado = montarMercado(scene);
  const [atendente, cliente] = await Promise.all(["garcom", "cliente"].map((n) => carregar(n, ESTILOS[n], motor.envOlho)));
  emprestarClipe(atendente, cliente, "Idle_Loop");
  scene.add(atendente.obj, cliente.obj);
  // o alto do crânio do cliente encolhe um pouco: furava o cabelo na vista de cima
  for (const x of cliente.malhas) if (/cabeca|^cliente$/.test(x.name)) { const p = x.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const k = lim((p.getY(i) - 1.705) / 0.02) * lim((0.09 - p.getZ(i)) / 0.02); if (k > 0) p.setXYZ(i, p.getX(i) * (1 - 0.12 * k), 1.705 + (p.getY(i) - 1.705) * (1 - 0.40 * k), 0.03 + (p.getZ(i) - 0.03) * (1 - 0.12 * k)); } p.needsUpdate = true; }
  const el = criarElenco({ cliente, atendente, bone: q.get("bone") === "1" ? bone(atendente) : null }), barra = barraDaMao(); scene.add(barra);

  const ENC = [[m(15.47), 200, 150], [m(19.98), 150, 100], [m(24.69), 100, 80]]; // "cinQUENta", "cem", "oiTENta"
  const altura = (t) => { let r = [ALT[200], 200]; for (const [q, p, n] of ENC) if (t >= q) r = [lerp(ALT[p], ALT[n], voltar(lim((t - q) / 0.17))), n]; return r; };
  // objeto na palma: origem perto do punho, crescendo na direção dos dedos
  const naPalma = (obj, ator, lado, sobe, afasta) => { const b = ator.braco[lado], w = b.mao.getWorldPosition(V()), qm = b.mao.getWorldQuaternion(new THREE.Quaternion()), f = b.f.clone().applyQuaternion(qm), n = b.palma.clone().applyQuaternion(qm), x = V().crossVectors(f, n); obj.visible = true; obj.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, f, n)); obj.position.copy(w).addScaledVector(f, sobe).addScaledVector(n, afasta); };
  const naMao = (t, lado = "Right", sobe = 0.058) => { naPalma(barra, cliente, lado, sobe, 0.031); barra.em(...altura(t)); };
  const cartao = cartaoLiso(), maquina = maquininha(); scene.add(cartao, maquina);
  const mixV = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
  const caminho = (a, b, c = (k) => k) => (k0) => { const k = c(k0); return { pos: mixV(a.pos, b.pos, k), alvo: mixV(a.alvo, b.alvo, k), fov: lerp(a.fov, b.fov, k), foco: lerp(a.foco, b.foco, k), abertura: a.abertura ?? 0.004, gira: lerp(a.gira || 0, b.gira || 0, k) }; };
  const CX = -0.47, AX = 0.49, olhoC = V(CX + 0.1, 1.62, 0), olhoA = V(AX - 0.1, 1.62, 0);
  const cl = (t, o) => el.por(cliente, t, { x: CX, z: 0, yaw: 90, alvo: olhoA, ...o });
  const at = (t, o) => el.por(atendente, t, { x: AX, z: 0, yaw: -90, pe: "Left", alvo: olhoC, ...o });
  // cliente mostra a barra ao lado do rosto, palma para a frente; a outra mão marca o tempo
  const mostra = (t, { p = [-0.17, 1.36, 0.30], n = [0, 0.05, 1], livre = true, d = [0.02, 1, 0.06] } = {}) => (B) => ({ Right: { pos: B.p(p[0], p[1] + 0.012 * golpe(t), p[2]), dedos: B.d(...d), palma: B.d(...n), pose: "segura", polo: B.d(-0.5, -0.9, -0.1) }, ...(livre ? { Left: { pos: B.p(0.27, 1.06 + 0.06 * golpe(t), 0.24), dedos: B.d(-0.10, 0.55, 0.85), palma: B.d(-0.35, 0.80, -0.3), pose: "palma" } } : {}) });
  // palma: as mãos se encontram na batida, palma com palma, longe do peito
  const ponto = (t, l) => V(...chave(t, l.map(([q, p]) => [q, p.toArray()])));
  const palmas = (t, y = 1.24, f = 0.36, abre = 0.15) => (B) => { const ab = 0.017 + abre * Math.pow(1 - golpe(t), 1.3), v = 0.02 + 0.5 * (ab - 0.017); return { Left: { pos: B.p(ab, y, f), dedos: B.d(v, 0.62, 0.78), palma: B.d(-1, 0, 0), pose: "aberta2", polo: B.d(0.8, -0.7, -0.1) }, Right: { pos: B.p(-ab, y - 0.012, f), dedos: B.d(-v, 0.62, 0.78), palma: B.d(1, 0, 0), pose: "aberta2", polo: B.d(-0.8, -0.7, -0.1) } }; };
  // mãos abertas de quem não tem culpa; k = 0 (baixas) a 1
  const quemSabe = (k, larg = 0.32, y = 1.10, fora = 0.5) => (B) => Object.fromEntries([["Left", 1], ["Right", -1]].map(([l, s]) => [l, { pos: B.p(0.22 * s, 0.95, 0.12).lerp(B.p(larg * s, y, 0.27), k), dedos: B.d(fora * s, 0.25, 0.8), palma: B.d(0.1 * s, 1, 0.1), pose: "palma" }]));
  const TAG = V(ETQ.x, ETQ.y, ETQ.z);
  // aponta para a etiqueta; k = 0 (recolhida) a 1; dir = para onde vai o dedo
  const aponta = (t, k, ponta = [0.13, -0.05, 0.05], lado = "Right", dir0 = [-0.80, 0.30, -0.45]) => { const alvo = TAG.clone().add(V(...ponta)), dir = V(...dir0).normalize(), pos = alvo.clone().addScaledVector(dir, -0.185 - 0.02 * golpe(t)), s = lado === "Left" ? 1 : -1; return (B) => ({ [lado]: { pos: B.p(0.24 * s, 1.10, 0.24).lerp(pos, k), dedos: B.d(0.1 * s, 0.6, 0.8).lerp(dir, k), palma: V(0, -0.8, 0.5).addScaledVector(dir, -0.2), pose: "palma", outra: "aponta", k: lim(k * 1.6), polo: B.d(0.7 * s, -0.8, -0.2) } }); };

  const CANTA_C = { mouthSmileLeft: 0.6, mouthSmileRight: 0.6, cheekSquintLeft: 0.5, cheekSquintRight: 0.5, browInnerUp: 0.35, browOuterUpLeft: 0.7, browOuterUpRight: 0.7 };
  const ESTRANHA = { browOuterUpRight: 1.7, browInnerUp: 0.3, browDownLeft: 1.0, eyeSquintLeft: 0.45, eyeSquintRight: 0.1, mouthFrownLeft: 0.35, mouthFrownRight: 0.5, mouthLeft: 0.35 };
  const ASSUSTA = soma(EXP.susto, { eyeWideLeft: 0.2, eyeWideRight: 0.2 }), PREOCUPA = soma(EXP.preocupado, { browInnerUp: -0.8 });
  const INDIGNA = { browDownLeft: 0.55, browDownRight: 0.55, browOuterUpLeft: 0.7, browOuterUpRight: 0.7, noseSneerLeft: 0.45, noseSneerRight: 0.45, eyeSquintLeft: 0.25, eyeSquintRight: 0.25, eyeWideLeft: 0.35, eyeWideRight: 0.35, mouthFrownLeft: 0.8, mouthFrownRight: 0.8, mouthStretchLeft: 0.3, mouthStretchRight: 0.3 };
  const TRANQUILO = soma(EXP.contente, { browOuterUpLeft: 0.3 }), SO_CANTA = soma(EXP.contente, { browOuterUpLeft: 0.5, browOuterUpRight: 0.5 });
  const B0 = (n, q = 0) => batida(n) + q; // corte 40 ms antes da batida: a imagem já está lá quando o som bate
  const ABRE = { pos: [CX + 0.80, 1.54, 0.16], alvo: [CX, 1.455, 0.115], fov: 60, foco: 0.70 };
  const lado = (p, a, fov, foco, gira = 0) => ({ pos: p, alvo: a, fov, foco, gira });
  const PLANOS = [
    { id: "a barra e o rosto", t0: 0, luz: 65, cam: caminho({ ...ABRE, pos: [CX + 0.94, 1.55, 0.18], foco: 0.84 }, { ...ABRE, pos: [CX + 0.75, 1.53, 0.14], foco: 0.62 }),
      cena: (t) => { el.esconder(atendente); cl(t, { ginga: 0.6, alvo: V(0.5, 1.56, 0.13), opc: { parte: 0.7 }, tr: { inclina: 3 }, expr: CANTA_C, maos: mostra(t, { p: [-0.215, 1.29, 0.22], n: [0.12, 0.02, 1], livre: false }) }); naMao(t); } },
    { id: "200 no alto", t0: B0(17, -0.04), luz: 50, raio: 1.4, cam: caminho(lado([0.20, 1.12, 0.66], [CX + 0.05, 1.53, 0.05], 63, 0.85, -5), lado([0.12, 1.10, 0.60], [CX + 0.05, 1.56, 0.05], 63, 0.78, 3)),
      cena: (t) => { const k = suave(entre(t, m(10.24), m(10.60))); el.esconder(atendente); cl(t, { alvo: V(0.35, 1.45, 0.55), opc: { parte: 0.8 }, tr: { inclina: -2 }, expr: SO_CANTA, maos: mostra(t, { p: [-0.33, lerp(1.27, 1.36, k), 0.20], n: [-0.45, -0.10, 0.9], livre: false }) }); naMao(t); } },
    { id: "custava 10 (1)", t0: m(11.39), luz: -20, raio: 1.3, cam: caminho(lado([-0.32, 1.38, 0.76], [0.165, 1.47, -0.20], 61, 1.05), lado([-0.27, 1.40, 0.70], [0.165, 1.475, -0.20], 60, 0.98)),
      cena: (t) => { el.esconder(cliente); at(t, { x: 0.45, tr: { inclina: 4, torce: -6 }, alvo: V(-0.28, 1.52, 0.56), opc: { parte: 0.8, tomba: 3 }, expr: SO_CANTA, maos: aponta(t, 0.78 + 0.22 * suave(entre(t, m(11.39), m(11.98)))) }); } },
    { id: "os dois dançam", t0: B0(21, -0.04), luz: 20, raio: 1.5, cam: caminho(lado([0.34, 1.42, 1.72], [0.02, 1.34, -0.1], 56, 1.72, 3), lado([-0.22, 1.44, 1.60], [0.0, 1.35, -0.1], 55, 1.60, -3)),
      cena: (t) => { cl(t, { x: -0.42, expr: EXP.alegre, tr: { torce: -14 }, maos: mostra(t, { p: [-0.12, 1.10, 0.27], n: [-0.9, 0.05, 0.4] }) }); at(t, { x: 0.46, expr: EXP.contente, maos: palmas(t, 1.22, 0.29, 0.12) }); naMao(t); } },
    { id: "ficou com (ombro)", t0: B0(23, -0.04), luz: 60, raio: 1.4, cam: caminho(lado([0.98, 1.78, 0.31], [-0.42, 1.38, 0.02], 48, 1.25), lado([0.88, 1.76, 0.31], [-0.42, 1.40, 0.02], 46, 1.12)),
      cena: (t) => { at(t, { z: -0.05, ginga: 0.5, expr: TRANQUILO }); cl(t, { alvo: V(0.5, 1.62, 0.12), expr: CANTA_C, tr: { inclina: 4 }, maos: mostra(t, { p: [-0.24, 1.34, 0.27], n: [0.12, 0.03, 1] }) }); naMao(t); } },
    { id: "encolhe 150", t0: m(14.70), luz: 65, cam: caminho(lado([CX + 0.76, 1.38, -0.24], [CX + 0.06, 1.46, 0.175], 61, 0.68, 6), lado([CX + 0.68, 1.40, -0.20], [CX + 0.06, 1.47, 0.195], 62, 0.60, 2)),
      cena: (t) => { const s = suave(entre(t, ENC[0][0], ENC[0][0] + 0.16)); el.esconder(atendente); cl(t, { ginga: 0.45, alvo: V(0.28, 1.50, -0.16).lerp(V(CX + 0.45, 1.46, 0.10), s), opc: { parte: 0.6, tomba: 7 * s }, expr: cara(t, [[ENC[0][0], CANTA_C], [ENC[0][0] + 0.16, ESTRANHA]]), maos: mostra(t, { p: [-0.215, 1.335, 0.22], n: [0.40, 0.02, 1], livre: false }) }); naMao(t); } },
    { id: "custava 10 (prateleira)", t0: m(16.00), luz: 150, raio: 1.4, cam: caminho(lado([0.025, 1.52, -0.36], [0.034, 1.44, 0.5], 70, 0.87, 4), lado([0.015, 1.53, -0.32], [0.043, 1.45, 0.5], 74, 0.83, -2)),
      cena: (t) => { at(t, { x: 0.218, z: 0.64, yaw: 188, tr: { inclina: 8 }, alvo: V(0.03, 1.56, -0.30), opc: { parte: 0.8, tomba: -2 }, expr: SO_CANTA, maos: aponta(t, 0.15 + 0.15 * suave(entre(t, m(16.0), m(16.6))), [0.17, -0.12, 0.34], "Right", [-0.15, 0.35, -1]) }); cl(t, { x: -0.21, z: 0.68, yaw: 172, ginga: 0.5, alvo: V(-0.12, 1.45, 0.0), expr: ESTRANHA, maos: mostra(t, { p: [-0.180, 1.265, 0.25], n: [0, 0.05, 1], livre: false }) }); naMao(t); } },
    { id: "olhos do atendente", t0: B0(29, -0.04), luz: 60, raio: 1.4, cam: caminho(lado([AX + 0.02, 1.66, 0.03], [CX, 1.40, 0.075], 58, 0.88, 3), lado([AX - 0.06, 1.65, 0.03], [CX, 1.41, 0.085], 59, 0.80, -1)),
      cena: (t) => { at(t, { x: AX + 0.10, semRosto: true, tr: { ombros: -6 }, maos: palmas(t, 1.27, 0.50, 0.10) }); cl(t, { alvo: ponto(t, [[m(17.55), V(CX + 0.35, 1.42, 0.17)], [m(17.85), V(AX - 0.1, 1.65, 0.03)]]), opc: { parte: 0.6, tomba: 6 }, expr: ESTRANHA, maos: mostra(t, { p: [-0.195, 1.35, 0.24], n: [0.1, 0.03, 1], livre: false }) }); naMao(t); } },
    { id: "depois (perto)", t0: m(18.54), luz: 45, cam: caminho(lado([CX + 0.74, 1.80, -0.30], [CX + 0.05, 1.45, 0.155], 57, 0.78, -6), lado([CX + 0.68, 1.76, -0.27], [CX + 0.05, 1.46, 0.165], 57, 0.70, -3)),
      cena: (t) => { el.esconder(atendente); cl(t, { alvo: V(0.25, 1.72, -0.22), opc: { parte: 0.7 }, expr: ESTRANHA, maos: mostra(t, { p: [-0.20, 1.36, 0.22], n: [0.45, 0.25, 1], livre: false }) }); naMao(t); } },
    { id: "encolhe 100", t0: B0(33, -0.03), luz: 65, cam: caminho(lado([0.36, 1.53, 0.20], [CX, 1.455, 0.10], 58, 0.66), lado([0.30, 1.53, 0.19], [CX, 1.455, 0.10], 58, 0.60)),
      cena: (t) => { const q = ENC[1][0], s = suave(entre(t, q, q + 0.16)); el.esconder(atendente); cl(t, { ginga: 0.45, alvo: V(0.3, 1.56, 0.10).lerp(V(CX + 0.32, 1.50, 0.19), s), opc: { parte: 0.6 }, tr: { inclina: -6 * s }, expr: cara(t, [[q, soma(ESTRANHA, { browInnerUp: 0.4 })], [q + 0.12, ASSUSTA]]), maos: mostra(t, { p: [-0.205, 1.375, 0.22], n: [0.12, 0.02, 1], livre: false }) }); naMao(t); } },
    { id: "custava 10 (3)", t0: m(20.60), luz: -10, raio: 1.3, cam: caminho(lado([-0.12, 1.24, 0.62], [0.19, 1.51, -0.20], 66, 0.80, -7), lado([-0.10, 1.27, 0.55], [0.19, 1.52, -0.20], 66, 0.72, -3)),
      cena: (t) => { el.esconder(cliente); at(t, { x: 0.42, z: -0.03, tr: { inclina: 6 }, alvo: V(-0.12, 1.42, 0.42), opc: { parte: 0.8, tomba: -4 }, expr: SO_CANTA, maos: aponta(t, 0.75 + 0.25 * suave(entre(t, m(20.60), m(21.20))), [0.10, -0.06, 0.05]) }); } },
    { id: "do alto", t0: B0(37, -0.04), luz: 15, raio: 1.5, cam: caminho(lado([0.26, 2.42, 0.92], [-0.02, 1.28, 0.04], 52, 1.30, 9), lado([-0.14, 2.30, 0.88], [-0.04, 1.29, 0.04], 47, 1.18, -6)),
      cena: (t) => { mercado.teto.visible = false; cl(t, { x: -0.36, alvo: V(CX + 0.46, 1.30, 0.12), expr: ASSUSTA, maos: mostra(t, { p: [-0.08, 1.22, 0.30], n: [-0.45, 0.85, -0.25], d: [0.25, 0.35, 0.9] }) }); at(t, { x: 0.54, expr: TRANQUILO, maos: palmas(t, 1.20, 0.27, 0.12) }); naMao(t); } },
    { id: "agora tem", t0: m(23.14), luz: 40, raio: 1.3, cam: caminho(lado([CX + 0.72, 1.33, -0.10], [CX + 0.05, 1.48, 0.18], 62, 0.72, 7), lado([CX + 0.64, 1.34, -0.08], [CX + 0.05, 1.49, 0.185], 66, 0.64, 3)),
      cena: (t) => { el.esconder(atendente); cl(t, { alvo: V(0.20, 1.40, -0.05), opc: { parte: 0.75 }, tr: { inclina: 4 }, expr: PREOCUPA, maos: mostra(t, { p: [-0.21, 1.38, 0.24], n: [0.25, -0.15, 1], livre: false }) }); naMao(t); } },
    { id: "encolhe 80", t0: B0(41, -0.04), luz: 60, cam: (k, t) => { const q = ENC[2][0], s = suave(entre(t, q - 0.10, q + 0.38)), d = lerp(1.05, 0.52, s), alt = lerp(0.84, 0.76, s); return { pos: [CX + 0.13 + d, 1.50 - 0.05 * s, 0.15], alvo: [CX, 1.455, 0.095], fov: (2 * Math.atan(alt / 2 / d) * 180) / Math.PI, foco: d - 0.02, abertura: 0.004, gira: 4 * s }; },
      cena: (t) => { el.esconder(atendente); const q = ENC[2][0], s = suave(entre(t, q, q + 0.16)); cl(t, { ginga: 0.45, alvo: V(0.3, 1.58, 0.12).lerp(V(CX + 0.36, 1.49, 0.16), s), opc: { parte: 0.6 }, tr: { inclina: 2 + 4 * s }, expr: cara(t, [[q - 0.02, PREOCUPA], [q + 0.12, INDIGNA]]), maos: mostra(t, { p: [-0.205, 1.385, 0.22], n: [0.12, 0.02, 1], livre: false }) }); naMao(t); } },
    { id: "olhos do cliente", t0: m(25.20), luz: -60, raio: 1.4, cam: caminho(lado([CX - 0.14, 1.63, 0.03], [0.45, 1.40, 0.01], 56, 0.62), lado([CX - 0.10, 1.63, 0.02], [0.45, 1.41, 0.01], 56, 0.60)), nitido: 0.0015,
      cena: (t) => { const k = suave(entre(t, m(25.24), m(25.60))); cl(t, { semRosto: true, x: CX - 0.14, tr: { ombros: -6 }, maos: (B) => ({ Right: { pos: B.p(-0.100, 1.395 + 0.01 * golpe(t), 0.56), dedos: B.d(0.10, 1, 0.20), palma: B.d(0.10, 0.22, -1), pose: "segura", polo: B.d(-0.7, -0.8, 0) } }) });
        at(t, { x: 0.47, alvo: V(CX, 1.63, 0.04), opc: { tomba: 5 }, tr: { ombros: -11, inclina: 3 }, expr: SO_CANTA, maos: quemSabe(k) }); naMao(t); } },
    { id: "continua 10", t0: B0(45, -0.04), luz: -15, raio: 1.2, cam: caminho(lado([-0.12, 1.40, 0.60], [0.165, 1.50, -0.22], 66, 0.76, 5), lado([-0.09, 1.42, 0.52], [0.165, 1.505, -0.22], 68, 0.68, 0)),
      cena: (t) => { el.esconder(cliente); at(t, { x: 0.45, z: -0.04, tr: { inclina: 7, pende: 1 }, alvo: V(-0.11, 1.50, 0.38), opc: { parte: 0.8, tomba: 6 }, expr: soma(SO_CANTA, { browOuterUpLeft: 0.5 }), maos: aponta(t, 0.75 + 0.25 * suave(entre(t, m(26.35), m(26.75))), [0.14, -0.13, 0.07]) }); } },
    { id: "a etiqueta não mudou", t0: m(27.12), luz: 10, raio: 1.2, cam: caminho(lado([0.02, 1.56, 1.04], [0.02, 1.50, -0.3], 60, 1.12, -3), lado([0.02, 1.57, 0.94], [0.02, 1.51, -0.3], 59, 1.02, 2)),
      cena: (t) => { cl(t, { x: -0.205, z: -0.06, yaw: 10, ginga: 0.6, alvo: V(0.02, 1.58, 0.85), opc: { tomba: -5 }, expr: soma(INDIGNA, { browDownLeft: -0.10, browDownRight: -0.10 }), maos: aponta(t, 1, [-0.11, -0.11, 0.05], "Left", [0.55, 0.7, -0.4]) }); at(t, { x: 0.255, z: -0.06, yaw: -10, ginga: 0.6, alvo: V(0.02, 1.58, 0.85), opc: { tomba: 5 }, expr: SO_CANTA, maos: aponta(t, 1, [0.12, -0.11, 0.05], "Right", [-0.55, 0.7, -0.4]) }); } },
    { id: "quatro barras", t0: m(28.36), leg: 1405, alt: 1580, luz: 25, raio: 1.3, cam: caminho(lado([-0.10, 1.40, 1.72], [0.0, 1.165, 0.2], 46, 1.25, 2), lado([0.06, 1.38, 1.60], [0.0, 1.17, 0.2], 46, 1.13, -1)),
      cena: (t) => { mercado.balcao.visible = true; mercado.fila.forEach((b, i) => { const q = m([28.20, 28.20, 28.42, 28.64][i]), k = voltar(lim((t - q + 0.05) / 0.16)); b.visible = k > 0.5; b.scale.setScalar(Math.max(0.01, k)); });
        const olha = V(lerp(-0.2, 0.2, suave(entre(t, m(28.4), m(29.4)))), 1.42, 0.95); cl(t, { x: -0.265, z: 0.0, yaw: 8, alvo: olha, opc: { parte: 0.6 }, expr: soma(INDIGNA, { browDownLeft: -0.10, browDownRight: -0.10 }) }); at(t, { x: 0.27, z: 0.0, yaw: -8, alvo: olha, opc: { parte: 0.6 }, expr: SO_CANTA }); } },
    { id: "quem pagou", t0: m(29.67), luz: -30, raio: 1.3, cam: caminho(lado([0.02, 1.36, 1.08], [0.06, 1.45, 0], 56, 1.02, -5), lado([0.04, 1.40, 0.95], [0.06, 1.46, 0], 56, 0.90, 1)),
      cena: (t) => { el.esconder(cliente); at(t, { x: 0.06, z: 0, yaw: -4, alvo: V(0.03, 1.50, 0.95), opc: { tomba: 7 }, tr: { inclina: 4 }, expr: soma(SO_CANTA, { browInnerUp: 0.8 }), maos: quemSabe(suave(entre(t, m(29.7), m(30.2))), 0.125, 1.34, 0.35) }); } },
    { id: "a diferença", t0: m(30.64), luz: 30, raio: 1.3, cam: caminho(lado([-0.02, 1.52, 1.02], [-0.10, 1.48, 0], 52, 0.98, 3), lado([-0.06, 1.54, 0.80], [-0.10, 1.51, 0], 50, 0.76, 0)),
      cena: (t) => { el.esconder(atendente); const s = suave(entre(t, m(30.92), m(31.30))); cl(t, { x: -0.10, z: 0, yaw: lerp(48, 14, s), alvo: V(lerp(0.75, -0.05, s), 1.54, 0.85), opc: { parte: 0.85 }, expr: cara(t, [[m(30.9), INDIGNA], [m(31.35), soma(EXP.preocupado, { eyeWideLeft: 0.3, eyeWideRight: 0.3 })]]), maos: quemSabe(1, 0.135, 1.33, 0.35) }); } },
    { id: "eu", t0: m(31.53), leg: 1470, luz: 40, raio: 1.2, selo: false, cam: (k, t) => { const s = suave(entre(t, m(31.55), m(31.95))), d = lerp(1.0, 0.56, s), alt = lerp(0.86, 0.66, s); return { pos: [-0.10, 1.56 - 0.02 * s, d + 0.08], alvo: [-0.10, 1.50, 0.05], fov: (2 * Math.atan(alt / 2 / d) * 180) / Math.PI, foco: d - 0.03, abertura: 0.004, gira: lerp(-3, 3, k) }; },
      cena: (t) => { el.esconder(atendente); cl(t, { x: -0.10, z: 0, yaw: 0, ginga: 0.6, alvo: V(-0.10, 1.57, 0.75), opc: { parte: 0.95, aceno: -5 * suave(entre(t, m(31.5), m(31.7))) }, expr: soma(EXP.murcho, { eyeWideLeft: 0.8, eyeWideRight: 0.8, eyeBlinkLeft: -0.14, eyeBlinkRight: -0.14, browInnerUp: 0.8 }), maos: (B) => ({ Right: { pos: B.p(-0.10, 1.345, 0.195), dedos: B.d(0.95, 0.30, 0.02), palma: B.d(0.05, 0, -1), pose: "palma", polo: B.d(-0.9, -0.6, 0.1) } }) }); } },
    { id: "isso é reduflação", t0: B0(56, -0.30), luz: 20, raio: 1.4, selo: false, cam: caminho(lado([0.18, 1.22, 1.30], [0.0, 1.42, 0], 56, 1.22, 5), lado([-0.10, 1.26, 1.10], [0.0, 1.43, 0], 56, 1.02, -4)),
      cena: (t) => { cl(t, { x: -0.225, z: 0, yaw: 10, alvo: V(0, 1.42, 1.1), opc: { tomba: -4 }, expr: soma(INDIGNA, { browDownLeft: -0.10, browDownRight: -0.10 }), maos: (B) => ({ Left: { pos: B.p(0.20, 1.31 + 0.02 * golpe(t), 0.32), dedos: B.d(-0.05, 1, 0.06), palma: B.d(-0.12, 0.03, 1), pose: "segura", polo: B.d(0.4, -0.9, -0.1) } }) }); at(t, { x: 0.25, z: -0.02, yaw: -12, alvo: V(0, 1.42, 1.1), opc: { tomba: 4 }, expr: SO_CANTA, maos: (B) => ({ Left: { pos: B.p(0.27, 1.14 + 0.05 * golpe(t), 0.26), dedos: B.d(0.35, 0.45, 0.8), palma: B.d(0, 1, 0), pose: "palma" } }) }); naMao(t, "Left"); } },
    { id: "menos na mão", t0: m(34.26), luz: 35, raio: 1.2, selo: false, titulo: true, cam: caminho(lado([-0.12, 1.55, 0.98], [-0.10, 1.50, 0.1], 62, 0.50, -4), lado([-0.13, 1.54, 0.84], [-0.11, 1.50, 0.1], 62, 0.38, 2)), nitido: 0.0025,
      cena: (t) => { el.esconder(atendente); cl(t, { x: -0.06, z: 0, yaw: 0, ginga: 0.5, alvo: V(-0.12, 1.50, 0.80), opc: { parte: 0.8, tomba: 5 }, expr: EXP.murcho, maos: mostra(t, { p: [-0.135, 1.40, 0.40], n: [0.05, 0.10, 1], livre: false }) }); naMao(t, "Right", 0.03); } },
    { id: "olha o preço do quilo", t0: m(35.24), luz: 15, raio: 1.2, etq: 1, cam: caminho(lado([0.36, 1.44, 0.72], [-0.10, 1.50, -0.2], 62, 1.0, 5), lado([0.30, 1.46, 0.62], [-0.08, 1.51, -0.2], 63, 0.9, 1)),
      cena: (t) => { el.esconder(atendente); cl(t, { x: -0.42, z: -0.02, tr: { inclina: 5 }, alvo: ponto(t, [[m(35.42), V(0.33, 1.50, 0.55)], [m(35.98), V(0.0, 1.58, -0.2)]]), opc: { parte: 0.7 }, expr: soma(CANTA_C, { browOuterUpRight: 0.7, browInnerUp: 0.4 }), maos: aponta(t, suave(entre(t, m(35.10), m(35.5))), [-0.15, -0.14, 0.06], "Left", [0.75, 0.5, -0.45]) }); } },
    { id: "o quilo muda", t0: B0(62, -0.04), luz: 10, raio: 0.8, etq: (t) => (t < m(36.46) ? 1 : 2), cam: caminho(lado([0.10, 1.57, 0.36], [0.025, 1.525, -0.385], 47, 0.74, 3), lado([-0.02, 1.58, 0.28], [0.02, 1.53, -0.385], 46, 0.66, -2)),
      cena: (t) => { el.esconder(atendente); el.esconder(cliente); const q = m(36.46), d = 0.16; mercado.etq.rotation.x = t < q ? 1.5 * Math.pow(entre(t, q - d, q), 2) : -1.5 * (1 - voltar(entre(t, q, q + d * 1.4))); } },
    { id: "antes do cartão", t0: m(37.56), etq: 2, luz: 20, raio: 1.4, cam: caminho(lado([0.10, 1.40, 1.22], [0.0, 1.37, 0], 56, 1.22, -4), lado([0.02, 1.40, 1.06], [0.0, 1.37, 0], 54, 1.06, 1)),
      cena: (t) => { const k = suave(entre(t, m(37.6), m(38.45))); cl(t, { x: -0.34, tr: { torce: -12 }, alvo: V(0.0, 1.45, 0.55), expr: CANTA_C, maos: (B) => ({ Right: { pos: B.p(-0.14, 1.345, lerp(0.11, 0.18, k)), dedos: B.d(0.12, 0.10, 1), palma: B.d(0.15, -0.9, 0.1), pose: "cartao", polo: B.d(-0.8, -0.8, 0) } }) }); at(t, { x: 0.40, tr: { torce: 12 }, alvo: V(0.0, 1.45, 0.55), expr: SO_CANTA, maos: (B) => ({ Left: { pos: B.p(0.12, 1.225, 0.20), dedos: B.d(-0.05, 0.35, 0.95), palma: B.d(0.35, 0.95, -0.2), pose: "maquina", polo: B.d(0.7, -0.8, -0.1) } }) }); naPalma(cartao, cliente, "Right", 0.155, 0.030); naPalma(maquina, atendente, "Left", 0.115, 0.036); } },
    { id: "o cartão volta", t0: B0(66, -0.04), luz: -60, raio: 1.4, cam: caminho(lado([CX - 0.04, 1.64, 0.02], [0.40, 1.34, 0.01], 60, 0.62, -2), lado([CX + 0.0, 1.64, 0.02], [0.40, 1.35, 0.01], 60, 0.62, 2)), nitido: 0.0020,
      cena: (t) => { const v = suave(entre(t, m(38.98), m(39.34))), s = suave(entre(t, m(39.02), m(39.66))); cl(t, { semRosto: true, x: CX - 0.12, tr: { ombros: -6 }, maos: (B) => ({ Right: { pos: B.p(lerp(-0.12, -0.24, v), lerp(1.42, 1.12, v), lerp(0.38, 0.24, v)), dedos: B.d(0.55, 0.30, 0.8), palma: B.d(-0.3, -0.9, 0.45), pose: "cartao", polo: B.d(-0.8, -0.8, 0) }, Left: { pos: B.p(0.075, lerp(0.95, 1.37, s), lerp(0.30, 0.54, s)), dedos: B.d(-0.06, 1, 0.20), palma: B.d(-0.10, 0.22, -1), pose: "segura", polo: B.d(0.7, -0.8, 0) } }) });
        at(t, { x: 0.44, alvo: V(CX, 1.62, 0.03), opc: { tomba: 5 }, tr: { ombros: -10 }, expr: cara(t, [[m(39.1), SO_CANTA], [m(39.4), EXP.surpresa]]), maos: (B) => ({ Left: { pos: B.p(0.075, 1.23, 0.30), dedos: B.d(-0.08, 0.92, -0.30), palma: B.d(0.08, 0.30, 0.95), pose: "segura", polo: B.d(0.7, -0.8, -0.1) } }) }); naPalma(cartao, cliente, "Right", 0.155, 0.030); naPalma(maquina, atendente, "Left", 0.110, 0.042); naMao(t, "Left"); } },
    { id: "a barra e o rosto, 80 g", t0: m(39.90), luz: 65, cam: caminho({ ...ABRE, pos: [CX + 0.75, 1.53, 0.14], foco: 0.62 }, { ...ABRE, pos: [CX + 0.94, 1.55, 0.18], foco: 0.84 }),
      cena: (t) => { el.esconder(atendente); const s = suave(entre(t, m(40.22), m(40.38))); cl(t, { ginga: 0.6, alvo: V(CX + 0.36, 1.46, 0.17).lerp(V(0.5, 1.56, 0.13), s), opc: { parte: 0.7 }, tr: { inclina: 3 }, expr: cara(t, [[m(40.22), INDIGNA], [m(40.36), soma(ESTRANHA, { browOuterUpRight: 0.4 })]]), maos: mostra(t, { p: [-0.215, 1.36, 0.22], n: [0.12, 0.02, 1], livre: false }) }); naMao(t); } },
  ];
  const doPlano = (t) => { let i = 0; while (i + 1 < PLANOS.length && t >= PLANOS[i + 1].t0 - 1e-6) i++; return i; };
  const encenar = (t) => {
    const i = doPlano(t), pl = PLANOS[i], de = pl.t0, ate = PLANOS[i + 1]?.t0 ?? DUR; for (const x of [barra, cartao, maquina, mercado.balcao]) x.visible = false; mercado.teto.visible = true; mercado.etiqueta(typeof pl.etq === "function" ? pl.etq(t) : pl.etq || 0);
    pl.cena(t, entre(t, de, ate));
    const poseDe = (dq) => { const tt = Math.min(Math.max(t + dq / FPS, de), ate - 1e-4); const c = pl.cam(entre(tt, de, ate), tt); return pl.nitido ? { ...c, abertura: pl.nitido } : c; };
    mercado.frente.visible = poseDe(0).pos[2] < 2.0; motor.mirar(new THREE.Vector3(...poseDe(0).alvo), pl.luz, pl.raio); motor.aplicar(camera, poseDe(0)); return { pl, i, poseDe };
  };

  // -------------------------------------------------------------------------------------------- texto na tela
  const tela = document.createElement("canvas"); tela.width = Math.round(L * ESC); tela.height = Math.round(A * ESC); document.body.appendChild(tela);
  const c = tela.getContext("2d"), TINTA = "#2a0d0a";
  const LEG = 1318, ALTO = 1500; // meio da legenda e do selo: acima dos botões do celular
  // palavra-conceito: faixa vermelha torta, letra amarela, ocupando a largura
  const cartaz = (txt, y, larg, t0, t) => { let px = 100; c.font = `900 ${px}px Cena`; px = Math.min(230, (px * larg) / c.measureText(txt).width); c.save(); c.translate(500, y); c.rotate(-0.035); const s = 0.6 + 0.4 * voltar(lim((t - t0 + 0.05) / 0.18)); c.scale(s, s); c.font = `900 ${px}px Cena`; const w = c.measureText(txt).width + 70, h = px * 1.32; c.fillStyle = "rgba(30,4,4,.45)"; c.fillRect(-w / 2 + 10, -h / 2 + 14, w, h); c.fillStyle = "#c3161c"; c.fillRect(-w / 2, -h / 2, w, h); c.fillStyle = "#ffd60a"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(txt, 0, px * 0.05); c.restore(); };
  // a frase inteira, em uma ou duas linhas, com a palavra cantada em amarelo; troca no corte
  const legenda = (t, y) => {
    let i = -1; FRASES.forEach((f, k) => { if (t >= f.palavras[0][1] - 0.06) i = k; }); if (i < 0) return; const f = FRASES[i]; if (t > f.fim) return;
    if (f.grande && t >= f.palavras.at(-1)[1] - 0.05) return cartaz(f.grande, y, 860, f.palavras.at(-1)[1], t);
    const px = 104, passo = 112, linhas = []; let n = 0; for (const k of f.linhas) { linhas.push(f.palavras.slice(n, n + k)); n += k; } if (f.grande) linhas.pop();
    const atual = f.palavras.filter(([, q]) => t >= q - 0.03).length - 1; c.save(); c.translate(500, y - (passo * (linhas.length - 1)) / 2); const s = 0.9 + 0.1 * voltar(lim((t - f.palavras[0][1] + 0.06) / 0.14)); c.scale(s, s);
    c.font = `900 ${px}px Cena`; c.textAlign = "left"; c.textBaseline = "middle"; c.lineJoin = "round"; const e = c.measureText(" ").width; let ord = 0;
    linhas.forEach((ps, l) => { const total = ps.reduce((w, [x]) => w + c.measureText(x).width + e, -e); let x = -total / 2; const o0 = ord; for (const passe of [0, 1]) { x = -total / 2; ord = o0; for (const [txt] of ps) { if (!passe) { c.lineWidth = px * 0.22; c.strokeStyle = TINTA; c.strokeText(txt, x, l * passo); } else { c.fillStyle = ord === Math.max(0, atual) ? "#ffd60a" : "#ffffff"; c.fillText(txt, x, l * passo); } x += c.measureText(txt).width + e; ord++; } } }); c.restore();
  };
  const selo = (alto) => { c.font = "800 40px Cena"; const txt = "Preço de exemplo", w = c.measureText(txt).width + 46; c.fillStyle = "rgba(30,8,6,.84)"; c.beginPath(); c.roundRect(500 - w / 2, alto - 32, w, 64, 16); c.fill(); c.fillStyle = "#ffe9c2"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(txt, 500, alto + 2); };
  const vinheta = () => { const v = c.createRadialGradient(L / 2, A / 2, 700, L / 2, A / 2, 1300); v.addColorStop(0, "rgba(40,16,2,0)"); v.addColorStop(1, "rgba(34,12,2,.28)"); c.fillStyle = v; c.fillRect(0, 0, L, A); };
  window.frameBlob = async (f) => {
    const t = f / FPS, { pl, poseDe } = encenar(t); motor.desenhar(camera, poseDe);
    c.setTransform(ESC, 0, 0, ESC, 0, 0); c.drawImage(renderer.domElement, 0, 0, L, A); vinheta(); if (q.get("hud") !== "0") { if (pl.titulo) cartaz("REDUFLAÇÃO", 265, 700, -1, t); legenda(t, pl.leg || LEG); if (pl.selo !== false) selo(pl.alt || ALTO); }
    return new Promise((r) => tela.toBlob(r, "image/jpeg", 0.95));
  };

  const g1 = (x) => +((x * 180) / Math.PI).toFixed(2), v3 = (o) => o.toArray().map((x) => +x.toFixed(4));
  window.medir = (f) => {
    const { i } = encenar(f / FPS), r = { plano: i, camera: v3(camera.position) };
    for (const [n, a] of [["atendente", atendente], ["cliente", cliente]]) if (a.obj.visible) {
      for (const o of ["Head", "LeftHand", "RightHand", "LeftForeArm", "RightForeArm", "LeftHandMiddle3", "RightHandMiddle3", "Spine2", "LeftFoot", "RightFoot"]) r[`${n}.${o}`] = v3(a.ponto(o));
      const fr = a.frenteCab.clone().applyQuaternion(a.ossos.Head.getWorldQuaternion(new THREE.Quaternion())); r[`${n}.cabeca`] = [g1(Math.atan2(fr.x, fr.z)), g1(Math.asin(lim(fr.y, -1, 1)))]; r[`${n}.pisca`] = +a.ultimaPisca.toFixed(3); r[`${n}.boca`] = +(a.ultimaBoca.jawOpen || 0).toFixed(3);
    }
    return r;
  };
  const gl = renderer.getContext(), dbg = gl.getExtension("WEBGL_debug_renderer_info");
  window.placa = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : "?"; window.eventos = []; window.cortes = PLANOS.map((p) => [p.id, +p.t0.toFixed(3)]); window.total = Math.round(DUR * FPS);
  window.pronto = true;
}
iniciar().catch((e) => { console.error(e); window.erro = String(e.stack || e); });
