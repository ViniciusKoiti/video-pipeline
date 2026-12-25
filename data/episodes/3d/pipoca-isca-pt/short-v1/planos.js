// Os 17 planos: câmera, luz, foco e o que cada um faz. Tudo preso às palavras de tempos-final.json. Mundo em metros: tampo do
// balcão em y=1,02; cliente em +Z olhando para -Z; atendente em -Z olhando para +Z. x cresce para a esquerda de quem vê
// pelo lado do atendente e para a direita de quem vê pelo lado do cliente.
import { V, cara, soma, ponto } from "./atuacao.js";
import { EXP } from "./expressoes.js";
import { TAMPO } from "./cenario.js";
import { chave, entre, lerp, pulso, rad, suave, suave3, voltar, hash } from "./util.js";

const FELIZ = soma(EXP.alegre, { mouthSmileLeft: 0.2, mouthSmileRight: 0.2, jawOpen: 0.16, mouthUpperUpLeft: 0.3, mouthUpperUpRight: 0.3, mouthLowerDownLeft: -0.2, mouthLowerDownRight: -0.2, browInnerUp: 1.0, browOuterUpLeft: 0.9, browOuterUpRight: 0.9, eyeWideLeft: 0.5, eyeWideRight: 0.5, eyeSquintLeft: -0.25, eyeSquintRight: -0.25 });
const mixV = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
const caminho = (a, b) => (k) => ({ pos: mixV(a.pos, b.pos, k), alvo: mixV(a.alvo, b.alvo, k), fov: lerp(a.fov, b.fov, k), foco: lerp(a.foco, b.foco, k), abertura: lerp(a.abertura ?? 0.008, b.abertura ?? 0.008, k), gira: lerp(a.gira || 0, b.gira || 0, k) });

export function criarPlanos({ T, IN, DUR, el, cliente, atendente, P, M, G, coisas, cenario }) {
  const X = { P: -0.30, M: 0.0, G: 0.36 };
  const chao = (b, x, z = 0, y = TAMPO, giro = 0) => { b.visible = true; b.position.set(x, y, z); b.rotation.set(0, rad(giro), 0); b.scale.setScalar(1); b.updateMatrixWorld(true); };
  const topo = (b) => b.position.clone().add(V(0, b.h, 0));
  const cl = (t, o) => el.por(cliente, t, { x: 0, z: 0.70, yaw: 180, tr: { inclina: 8 }, ...o });
  const at = (t, o) => el.por(atendente, t, { x: 0, z: -0.78, yaw: 0, tr: { inclina: 6 }, ...o });
  const mesa = (x, z, extra = {}) => ({ tipo: "mesa", pos: V(x, 0, z), ...extra });
  const m = { gig: T(1, "Gigante"), trinta1: T(1, "trinta"), qual: T(1, "Qual"), leva: T(1, "leva"), entra: T(2, "entra"), media2: T(2, "média"), seis: T(2, "trinta") + 0.62, so: T(2, "Só"), reais2: T(2, "reais"), menos: T(2, "menos"), gig2: T(2, "gigante"),
    tent: T(3, "tentadora"), uma: T(3, "Uma"), como: T(3, "como"), isca: T(3, "isca"), pipoca4: T(4, "pipoca"), doo: T(5, "Do"), metade: T(5, "metade"), filme: T(5, "filme"), no: T(5, "No"), maior: T(5, "maior"), cinema: T(5, "cinema"),
    media5: T(6, "média"), peq5: T(6, "pequena"), gig5: T(6, "gigante"), sao: T(6, "são"), dez: T(6, "dezesseis"), mais5: T(6, "mais"), escolhe: T(6, "Escolhe"), fome: T(6, "fome"), antes: T(6, "antes"), preco: T(6, "preço") };

  // ---- 1 e 16: a composição do quadro 0. O último plano chega nela por fora e para exatamente nela.
  const abre = { pos: [-0.20, 1.19, -0.50], alvo: [-0.125, 1.150, 0.30], fov: 66, foco: 0.62, abertura: 0.0022 };
  const PX = X.P + 0.16, LENTE = [-0.20, 1.20, -0.50];
  const clienteAbre = (t, u) => cl(t, { x: -0.06, z: 0.60, y: -0.17, tr: { inclina: 25, torce: 0, pende: 3 }, alvo: ponto(u, [[0, LENTE], [0.45, LENTE], [0.65, topo(P)], [1.05, topo(P)], [1.3, LENTE]]), opc: { parte: 0.70, parteP: 0.40, tomba: -5 },
    expr: cara(u, [[0, "contente"], [1.0, "contente"], [1.25, soma(EXP.contente, { browOuterUpLeft: 0.6, browInnerUp: 0.3 })]]), maos: { Left: mesa(-0.44, 0.20), Right: mesa(0.20, 0.20) } });

  const lista = [
    { id: "balcao", t0: 0, luz: 215, leg: 1365, cam: caminho(abre, { ...abre, pos: [-0.185, 1.195, -0.47], fov: 64 }),
      cena: (t) => { chao(P, PX, 0.0, TAMPO, 190); clienteAbre(t, t); } },

    { id: "predio", t0: m.gig - 0.07, luz: -38, raio: 1.6, leg: 1355, cam: caminho({ pos: [0.04, 1.075, 0.62], alvo: [0.15, 1.37, -0.10], fov: 78, foco: 0.66, abertura: 0.003 }, { pos: [0.02, 1.055, 0.56], alvo: [0.14, 1.38, -0.10], fov: 75, foco: 0.60, abertura: 0.003 }),
      cena: (t) => { // ele já está de pé e traz a gigante pelo lado, por cima do tampo
        const s = suave(entre(t, m.gig - 0.22, m.gig + 0.42)), bate = pulso(t, m.gig + 0.42, 0.16), falta = 1 - s;
        chao(G, X.G - 0.03 + 0.10 * falta, -0.12 * falta, TAMPO + 0.17 * falta + 0.004 * bate, -24); G.rotation.z = rad(-9 * falta); G.updateMatrixWorld(true);
        at(t, { x: lerp(0.10, 0.02, s), z: -0.54, tr: { inclina: 9, pende: lerp(4, 5, s) }, alvo: ponto(t, [[m.trinta1 - 0.35, topo(G)], [m.trinta1 - 0.05, V(0.04, 1.15, 0.58)]]), opc: { parte: 0.6, parteP: 0.45, tomba: 5 }, expr: cara(t, [[m.trinta1 - 0.3, "alegre"], [m.trinta1 + 0.2, soma(EXP.alegre, { browOuterUpLeft: 0.8, browOuterUpRight: 0.8 })], [m.trinta1 + 0.65, "esperto"]]),
          maos: { Left: { tipo: "balde", b: G, ang: 205, alt: 0.80 }, Right: mesa(-0.24, -0.24) } });
      } },

    { id: "olhosCliente", t0: m.qual - 0.07, luz: -30, raio: 1.6, cam: (k, t) => ({ pos: [0.012 * Math.sin(t * 5), 1.635 + 0.006 * Math.sin(t * 7), 0.60], alvo: [0.02, lerp(1.29, 1.36, k), -0.45], fov: 84, foco: 1.15, abertura: 0.004 }),
      cena: (t) => {
        const ergue = 0.055 * pulso(t, m.qual, 0.45), ergueG = 0.045 * pulso(t, m.qual + 0.30, 0.50);
        cenario.letreiro.visible = false; chao(P, -0.155, 0.13, TAMPO + ergue, 12); chao(G, 0.235, -0.02, TAMPO + ergueG, -12);
        cl(t, { z: 0.72, semRosto: true, tr: { inclina: 10 }, alvo: V(0, 1.4, -0.6), maos: { Left: { tipo: "balde", b: P, ang: -72, alt: 0.50, sobe: 0.5 }, Right: { tipo: "balde", b: G, ang: 68, alt: 0.60, sobe: 0.55 } } });
        at(t, { x: 0.0, z: -0.62, tr: { inclina: 13 }, alvo: V(0, 1.635, 0.60), opc: { parte: 0.9, aceno: 5 * pulso(t, m.leva, 0.4), tomba: 7 }, expr: cara(t, [[m.qual, "esperto"], [m.leva, soma(EXP.esperto, { browOuterUpLeft: 1.4, browInnerUp: 0.8, eyeWideRight: 0.4 })]]), maos: { Left: mesa(0.50, -0.25), Right: mesa(-0.42, -0.25) } });
      } },

    { id: "pino", t0: IN(2) - 0.10, luz: 160, raio: 1.5, cam: caminho({ pos: [0, 3.35, -0.15], alvo: [0, 1.0, -0.17], cima: 1, fov: 56, foco: 2.2, abertura: 0.012, gira: -8 }, { pos: [0, 2.80, 0.02], alvo: [0, 1.0, 0], fov: 56, foco: 1.65, abertura: 0.012, gira: 3 }), cima: [0, 0, -1],
      cena: (t) => {
        const cai = entre(t, m.media2 - 0.42, m.media2 + 0.02), bate = pulso(t, m.media2 + 0.02, 0.25), abreP = suave(entre(t, m.media2 - 0.25, m.media2));
        chao(P, lerp(-0.17, -0.265, abreP), 0, TAMPO + 0.02 * bate, 90); chao(G, lerp(0.20, 0.300, abreP), 0, TAMPO + 0.012 * bate, 90);
        chao(M, 0, 0, TAMPO + 1.55 * (1 - cai * cai), 90 + 160 * (1 - cai)); M.scale.set(1 + 0.10 * bate, 1 - 0.14 * bate, 1 + 0.10 * bate); M.visible = t > m.media2 - 0.42;
        const alvo = V(0, lerp(1.95, 1.2, suave(entre(t, m.media2 - 0.42, m.media2 + 0.16))), 0);
        cl(t, { z: 0.66, tr: { inclina: 9 - 6 * bate }, alvo, opc: { parte: 0.85, maxP: 45 }, expr: EXP.surpresa, maos: { Left: mesa(-0.47, 0.22), Right: mesa(0.62, 0.22) } });
        at(t, { z: -0.70, tr: { inclina: 8 }, alvo, opc: { parte: 0.85, maxP: 45 }, expr: EXP.alegre, maos: { Left: mesa(0.62, -0.22), Right: mesa(-0.48, -0.22) } });
        coisas.salto.visible = t >= m.media2; coisas.salto.userData.em(t);
      } },

    { id: "olhosMedia", t0: T(2, "trinta") - 0.07, luz: 140, raio: 1.5, cam: (k, t) => { // primeiro o atendente, depois gira até o cliente
        const g = suave3(entre(t, m.seis - 0.32, m.seis + 0.05)), az = lerp(188, 8, g), a = rad(az), e = rad(19 - 5 * Math.sin(Math.PI * g));
        const pos = [0.0 - 0.055 * Math.sin(a), 1.335, -0.055 * Math.cos(a)];
        return { pos, alvo: [pos[0] + Math.sin(a) * Math.cos(e), pos[1] + Math.sin(e) - 0.02, pos[2] + Math.cos(a) * Math.cos(e)], fov: 92, foco: 0.55, abertura: 0.0008 };
      },
      cena: (t) => {
        chao(M, 0, 0, TAMPO, 90); chao(P, -0.20, 0.0, TAMPO, 90); chao(G, 0.305, 0, TAMPO, 90); const olho = V(0, 1.31, 0);
        at(t, { x: -0.02, z: -0.62, tr: { inclina: 17 }, alvo: olho, opc: { parte: 0.8, tomba: 6 }, expr: cara(t, [[m.seis - 0.7, "alegre"], [m.seis - 0.3, "esperto"]]), maos: { Left: mesa(0.55, -0.26), Right: mesa(-0.44, -0.26) } });
        cl(t, { x: -0.02, z: 0.60, tr: { inclina: 17 }, alvo: olho, opc: { parte: 0.8, tomba: -7 }, expr: cara(t, [[m.seis - 0.1, "preocupado"], [m.seis + 0.18, soma(EXP.desejo, { browOuterUpLeft: 0.8 })]]), maos: { Left: mesa(-0.48, 0.24), Right: mesa(0.55, 0.24) } });
      } },

    { id: "lateral", t0: m.so - 0.07, luz: 200, raio: 1.4, leg: 1360, cam: (k) => ({ pos: [-0.74 + 0.12 * k, 1.27, -0.34], alvo: [0.36, lerp(1.095, 1.10, k), 0.13], fov: lerp(56, 53, k), foco: lerp(0.62, 0.50, k), abertura: 0.010 }),
      cena: (t) => {
        chao(M, -0.12, 0.0, TAMPO, 240); chao(G, 0.47, 0.03, TAMPO, 252);
        el.esconder(cliente); // desfocado atrás da média só sobrava meia testa; ele entra no plano seguinte
        el.esconder(atendente);
      } },

    { id: "tentado", t0: m.menos - 0.07, luz: 150, raio: 1.4, leg: 440, cam: caminho({ pos: [0.14, 1.76, -0.92], alvo: [0.03, 1.47, 0.20], fov: 58, foco: 1.35, abertura: 0.006 }, { pos: [0.08, 1.76, -0.82], alvo: [0.03, 1.46, 0.20], fov: 54, foco: 1.2, abertura: 0.006 }),
      cena: (t) => { // por trás da gigante: ele desiste da média e se inclina para a grande
        chao(G, 0.14, -0.04, TAMPO, 180); chao(M, -0.27, 0.02, TAMPO, 180);
        const vem = suave(entre(t, m.menos + 0.05, m.gig2 + 0.35));
        cl(t, { x: -0.06, z: 0.70, tr: { inclina: lerp(7, 15, vem), pende: 3 * vem }, alvo: ponto(t, [[m.menos, topo(M)], [m.menos + 0.12, topo(M)], [m.menos + 0.42, topo(G).add(V(0, 0.06, 0.05))]]), opc: { parte: 0.7, parteP: 0.5, tomba: 6 * vem }, expr: cara(t, [[m.menos, "neutro"], [m.menos + 0.2, "neutro"], [m.gig2 - 0.1, soma(EXP.desejo, { mouthSmileLeft: 0.2, mouthSmileRight: 0.2 })]]), maos: { Left: mesa(-0.42, 0.24), Right: mesa(0.42, 0.24) } });
        el.esconder(atendente);
      } },

    { id: "vertigem", t0: IN(3) - 0.10, luz: 145, leg: 1352, cam: (k) => { const q = suave(k), dist = lerp(2.05, 0.62, q), alt = 0.60; return { pos: [0.02, 1.60, 0.545 - dist], alvo: [cliente.ponto("Head").x, 1.540, 0.545], fov: (2 * Math.atan(alt / 2 / dist * 1.0) * 180) / Math.PI, foco: dist - 0.05, abertura: 0.010 }; },
      cena: (t) => {
        const esp = suave(entre(t, m.tent - 0.1, m.tent + 0.2));
        cl(t, { z: 0.66, tr: { inclina: 6, pende: 4 * esp, torce: -3 }, alvo: ponto(t, [[IN(3), [0.45, 1.42, -0.2]], [m.tent - 0.15, [0.45, 1.42, -0.2]], [m.tent + 0.12, [0.0, 1.60, -0.3]]]), opc: { parte: 0.65, tomba: 9 * esp }, expr: cara(t, [[IN(3), "desejo"], [m.tent - 0.1, "desejo"], [m.tent + 0.22, soma(EXP.esperto, { browOuterUpRight: 0.9 })]]), maos: { Left: mesa(-0.36, 0.26), Right: mesa(0.36, 0.26) } });
      } },

    { id: "ombro", t0: m.uma - 0.07, luz: 150, raio: 1.5, leg: 440, cam: caminho({ pos: [-0.40, 1.83, -1.42], alvo: [0.08, 1.42, 0.40], fov: 44, foco: 1.75, abertura: 0.014 }, { pos: [-0.30, 1.80, -1.28], alvo: [0.08, 1.42, 0.40], fov: 39, foco: 1.62, abertura: 0.014 }),
      cena: (t) => {
        const abraca = suave(entre(t, m.uma + 0.02, m.uma + 0.45)), bal = 0.7 * Math.sin(t * 6) * abraca;
        chao(G, -0.24, lerp(0.05, 0.30, abraca), TAMPO + 0.05 * abraca); G.rotation.z = rad(bal * 2); G.updateMatrixWorld(true); chao(M, 0.16, -0.05); 
        cl(t, { x: 0.04, z: 0.68, tr: { inclina: lerp(14, 5, abraca), pende: bal * 2 + 7 }, alvo: topo(G).add(V(0, 0.05, 0)).lerp(V(-0.4, 1.8, -1.4), 0.25 * abraca), opc: { parte: 0.5, parteP: 0.35, tomba: 9 * abraca }, expr: cara(t, [[m.uma, "encantado"], [m.uma + 0.6, soma(EXP.alegre, { eyeBlinkLeft: 0.25, eyeBlinkRight: 0.25 })]]), maos: { Left: { tipo: "balde", b: G, ang: 262, alt: 0.45 }, Right: { tipo: "balde", b: G, ang: 125, alt: 0.62 } } });
        at(t, { x: -0.02, z: -0.74, tr: { inclina: 3, torce: -4 }, alvo: V(0.05, 1.6, 0.6), opc: { parte: 0.8, tomba: 5 }, expr: EXP.esperto, maos: { Left: mesa(0.34, -0.25), Right: mesa(-0.40, -0.25) } });
      } },

    { id: "anzol", t0: m.como - 0.05, luz: 205, cam: caminho({ pos: [0.12, 1.40, -0.62], alvo: [0.02, 1.475, 0.20], fov: 56, foco: 0.55, abertura: 0.011, gira: 15 }, { pos: [0.05, 1.38, -0.54], alvo: [0.02, 1.47, 0.20], fov: 54, foco: 0.47, abertura: 0.011, gira: 10 }),
      cena: (t) => {
        const a = coisas.anzol, bal = 9 * Math.sin((t - m.como) * 5.2) * Math.exp(-(t - m.como) * 0.5), desce = 1 - suave(entre(t, m.como - 0.05, m.como + 0.28)); a.visible = true; a.position.set(0.085, 1.585 + 0.35 * desce, -0.07); a.rotation.set(0, rad(-12), rad(bal)); a.updateMatrixWorld(true);
        const p = a.localToWorld(a.userData.balde.clone()); chao(M, p.x, p.z, p.y); M.quaternion.copy(a.quaternion).multiply(M.userData.meiaVolta); M.updateMatrixWorld(true);
        cl(t, { x: -0.20, y: -0.06, z: 0.55, tr: { inclina: 15, pende: 5 }, alvo: topo(M), opc: { parte: 0.8, tomba: -5 }, expr: cara(t, [[m.como, "desejo"], [m.isca, "encantado"]]), maos: { Left: mesa(-0.46, 0.24), Right: mesa(0.40, 0.24) } });
      } },

    { id: "dentroDoBalde", t0: IN(4) - 0.10, luz: 160, raio: 1.4, cima: [0, 0, -1], leg: 1350, cam: caminho({ pos: [X.G, 1.075, -0.02], alvo: [X.G, 2.0, 0.37], fov: 78, foco: 0.72, abertura: 0.003, gira: -4 }, { pos: [X.G, 1.115, -0.02], alvo: [X.G, 2.0, 0.39], fov: 74, foco: 0.68, abertura: 0.003, gira: 3 }),
      cena: (t) => {
        chao(G, X.G, 0, TAMPO, 45); G.monte.visible = false; const mete = suave(entre(t, IN(4), IN(4) + 0.30));
        cl(t, { x: X.G - 0.01, z: 0.52, y: 0.20, tr: { inclina: 30 }, alvo: V(X.G, 1.2, 0), opc: { parte: 0.62, maxP: 42, tomba: 5 }, expr: cara(t, [[IN(4), "surpresa"], [m.pipoca4, "surpresa"], [m.pipoca4 + 0.25, "contente"]]), maos: { Left: { tipo: "balde", b: G, ang: 275, alt: 0.93, sobe: 0.2 }, Right: { pos: V(X.G + 0.135, lerp(1.66, 1.575, mete) - 0.075 * (0.5 - 0.5 * Math.cos((t - IN(4)) * 5.2)) * mete, 0.055), dedos: V(-0.25, -1, -0.18), palma: V(-0.75, 0.1, -0.5), polo: V(0.8, 0.35, 0.3), pose: "relaxada", outra: "pinca", k: mete } } });
        coisas.pulo.visible = true; coisas.pulo.userData.em(t);
      } },

    { id: "ingresso", t0: m.doo - 0.10, luz: 185, raio: 1.4, ceu: "tela", cam: (k, t) => {
        const r = suave3(entre(t, m.metade + 0.12, m.filme + 0.15)), perto = suave(entre(t, m.doo - 0.1, m.metade));
        return { pos: mixV([0.05, 1.60, lerp(-1.02, -0.95, perto)], [0, 1.95, 3.3], r), alvo: mixV([0, 1.555, -0.36], [0, 2.12, 7.0], r), fov: lerp(53, 58, r), foco: lerp(lerp(0.66, 0.59, perto), 3.6, r), abertura: 0.0045, gira: lerp(-5, 0, r) };
      },
      cena: (t) => {
        cenario.tela.visible = true; const i = coisas.ingresso; i.visible = true;
        const rasga = suave(entre(t, m.metade - 0.03, m.metade + 0.13)), voa = suave3(entre(t, m.metade + 0.12, m.filme + 0.25)), c = V(0, 1.535 + 0.004 * Math.sin(t * 6), -0.36);
        i.position.copy(c); i.rotation.set(rad(-6), Math.PI, 0); i.updateMatrixWorld(true);
        i.e.position.set(-0.030 * rasga, -0.012 * rasga, 0); i.e.rotation.z = rad(9) * rasga; i.e.position.y -= 0.6 * suave(entre(t, m.metade + 0.2, m.metade + 0.55));
        const alvo = i.worldToLocal(ponto(voa, [[0, c.clone().add(V(-0.03, 0.01, 0))], [0.45, V(-0.05, 1.88, 2.5)], [1, V(0, 2.36, 7.0)]])); i.d.position.copy(rasga < 1 ? V(0.030 * rasga, 0.010 * rasga, 0) : alvo);
        i.d.rotation.set(0.5 * Math.sin(voa * 9) * voa * (1 - voa) * 4, 0, rad(-9) * rasga + voa * 6.6); i.d.scale.setScalar(1 + 3.6 * voa * voa); i.d.visible = voa < 0.995;
        // as mãos do atendente, vistas por ele: cada uma segura uma ponta
        const larga = suave(entre(t, m.metade + 0.12, m.metade + 0.4));
        at(t, { z: -1.04, semRosto: true, tr: { inclina: 4 }, alvo: V(0, 1.5, 0.5), maos: {
          Left: { pos: V(0.195 + 0.03 * rasga + 0.10 * larga, 1.475 - 0.45 * larga, -0.435), dedos: V(-0.55, 0.55, 0.6), palma: V(-0.55, -0.25, 0.1), polo: V(0.8, -0.8, 0), pose: "pinca" },
          Right: { pos: V(-0.195 - 0.03 * rasga - 0.10 * larga, 1.475 - 0.45 * larga, -0.435), dedos: V(0.55, 0.55, 0.6), palma: V(0.55, -0.25, 0.1), polo: V(-0.8, -0.8, 0), pose: "pinca" } } });
        atendente.obj.visible = t < m.metade + 0.45;
      } },

    { id: "gaveta", t0: m.no - 0.07, luz: 200, raio: 1.4, leg: 1330, cam: caminho({ pos: [0.03, 0.985, -0.17], alvo: [0.0, 1.285, -1.10], fov: 86, foco: 0.62, abertura: 0.0025, gira: -3 }, { pos: [-0.01, 0.980, -0.20], alvo: [0.0, 1.285, -1.10], fov: 83, foco: 0.60, abertura: 0.0025, gira: 2 }),
      cena: (t) => { // a câmera fica no fundo da gaveta aberta e olha para quem a abriu
        coisas.gaveta.visible = true; coisas.gaveta.position.set(0, 0.79, -0.555); cenario.balcao.visible = false;
        const ri = suave(entre(t, m.maior, m.maior + 0.4));
        at(t, { x: 0, z: -1.18, tr: { inclina: 17 + 2 * Math.sin(t * 4) }, alvo: V(0, 0.90, -0.45), opc: { parte: 0.55, maxP: 34, tomba: 6, aceno: 3 * Math.sin(t * 7) * ri }, expr: cara(t, [[m.no, "alegre"], [m.maior, "alegre"], [m.maior + 0.35, soma(EXP.alegre, { mouthSmileLeft: 0.15, mouthSmileRight: 0.15, browOuterUpRight: 0.9 })]]), maos: { Left: { pos: V(0.235, 0.965, -0.86), dedos: V(-0.25, -0.15, 0.9), palma: V(-0.2, -1, -0.1), pose: "mesa" }, Right: { pos: V(-0.235, 0.965, -0.86), dedos: V(0.25, -0.15, 0.9), palma: V(0.2, -1, -0.1), pose: "mesa" } } });
        coisas.dinheiro(t, m.no + 0.05);
      } },

    { id: "olhosAtendente", t0: IN(6) - 0.10, luz: 150, raio: 1.5, leg: 430, cam: (k, t) => ({ pos: [0.012 * Math.sin(t * 4), 1.68 + 0.005 * Math.sin(t * 6), -0.66], alvo: ponto(t, [[IN(6), [0, 1.30, 0.30]], [m.media5, [0, 1.27, 0.24]], [m.peq5, [-0.03, 1.32, 0.35]], [m.gig5 + 0.2, [0.05, 1.35, 0.38]]]).toArray(), fov: 76, foco: 1.05, abertura: 0.004 }),
      cena: (t) => {
        const vai = suave(entre(t, m.media5 - 0.12, m.media5 + 0.34)), queda = entre(t, m.media5 + 0.34, m.media5 + 0.72), z = -0.40 * vai - 0.12 * queda;
        chao(P, -0.245, 0.05, TAMPO, 180); chao(G, 0.275, 0.05, TAMPO, 180); chao(M, -0.035, z, TAMPO - 1.3 * queda * queda, 180); M.rotation.x = rad(-70 * queda); M.visible = queda < 1;
        const p = suave(entre(t, m.peq5 - 0.20, m.peq5 + 0.10)), g = suave(entre(t, m.gig5 - 0.22, m.gig5 + 0.08)), volta = suave(entre(t, m.media5 + 0.30, m.media5 + 0.62));
        const empurra = V(0.02, 1.115, lerp(0.30, -0.19, vai)).lerp(V(0.62, TAMPO + 0.046, 0.26), volta);
        cl(t, { x: 0.0, y: -0.09, z: 0.66, tr: { inclina: 9 + 13 * vai * (1 - volta), torce: 7 * p * (1 - g) - 9 * g }, alvo: ponto(t, [[IN(6), topo(M)], [m.media5 + 0.3, V(0.02, 1.1, -0.35)], [m.peq5 - 0.12, V(0.02, 1.1, -0.35)], [m.peq5 + 0.12, topo(P)], [m.gig5 - 0.15, topo(P)], [m.gig5 + 0.12, topo(G)]]), opc: { parte: 0.8, parteP: 0.45 },
          expr: cara(t, [[IN(6), "resignado"], [m.media5 + 0.4, "resignado"], [m.peq5, "neutro"], [m.gig5, "neutro"], [m.gig5 + 0.25, "desejo"]]),
          maos: { Left: mesa(lerp(-0.50, -0.47, p), 0.26), Right: { pos: empurra, dedos: V(lerp(-0.30, -0.3, volta), lerp(0.80, 0, volta), lerp(-0.45, -0.9, volta)), palma: V(lerp(-0.1, 0, volta), lerp(-0.35, -1, volta), lerp(-0.9, 0, volta)), polo: V(0.8, -0.6, 0.2), pose: "aberta", outra: "mesa", k: volta } } });
      } },

    { id: "maquininha", t0: m.sao - 0.07, luz: 155, leg: 430, cam: caminho({ pos: [0.030, 1.150, -0.43], alvo: [0.0, 1.325, 0.35], fov: 84, foco: 0.30, abertura: 0.0025, gira: -4 }, { pos: [0.015, 1.165, -0.375], alvo: [0.0, 1.330, 0.35], fov: 80, foco: 0.27, abertura: 0.0025, gira: 2 }),
      cena: (t) => {
        const q = coisas.maquina, s = suave(entre(t, m.dez - 0.10, m.dez + 0.10)), calma = suave(entre(t, m.mais5 - 0.2, m.mais5 + 0.3)); q.visible = true; q.position.set(0.0, 1.125 + 0.006 * pulso(t, m.sao, 0.2), -0.13); q.rotation.set(rad(-10), Math.PI, 0);
        chao(G, 0.40, 0.10, TAMPO, 180); 
        cl(t, { x: -0.02, y: -0.06, z: 0.58, tr: { inclina: lerp(15, 7, s) + 5 * calma, ombros: 9 * s * (1 - 0.6 * calma) }, alvo: V(0, 1.17, -0.12), opc: { parte: 0.75, parteP: 0.45, tomba: -6 * calma }, expr: cara(t, [[m.sao, "neutro"], [m.dez - 0.1, "neutro"], [m.dez + 0.08, "susto"], [m.mais5 - 0.1, "susto"], [m.mais5 + 0.3, "preocupado"]]), maos: { Left: mesa(-0.40, 0.24), Right: mesa(0.24, 0.30) } });
      } },

    { id: "giro", t0: m.escolhe - 0.10, luz: 165, raio: 1.4, leg: 1360, cam: (k) => { const q = suave(k); return { pos: [lerp(0.20, 0.00, q), lerp(1.44, 1.40, q), lerp(-1.06, -1.00, q)], alvo: [0.030, 1.250, 0.10], fov: 61, foco: 1.12, abertura: 0.0035 }; },
      cena: (t) => { // ele entre a pequena e a gigante: olha uma, olha a outra
        const ar = suave(entre(t, m.escolhe, m.escolhe + 0.35)) * (1 - suave(entre(t, m.fome - 0.1, m.fome + 0.3)));
        chao(P, -0.21, -0.02, TAMPO, 180); chao(G, 0.25, 0.02, TAMPO, 180);
        cl(t, { x: -0.07, z: 0.56, tr: { inclina: 13 - 4 * ar, ombros: 5 * ar }, alvo: ponto(t, [[m.escolhe - 0.1, topo(P)], [m.escolhe + 0.28, topo(P)], [m.escolhe + 0.52, topo(G)], [m.fome - 0.02, topo(G)], [m.fome + 0.20, topo(P)], [m.antes, topo(P)]]), opc: { parte: 0.8, parteP: 0.4, tomba: 4 * (1 - ar) }, expr: cara(t, [[m.escolhe, "neutro"], [m.escolhe + 0.4, soma(EXP.neutro, { browInnerUp: 1.2, mouthLeft: 0.4, browDownLeft: 0.5 })], [m.fome, soma(EXP.neutro, { browInnerUp: 0.8 })], [m.antes - 0.05, "contente"]]), maos: { Left: mesa(-0.44, 0.24), Right: mesa(0.50, 0.26) } });
      } },

    { id: "volta", t0: m.antes - 0.07, luz: 215, leg: 1365, cam: (k, t) => { const q = suave3(entre(t, m.antes - 0.07, DUR - 0.10)), de = { ...abre, pos: [-0.46, 1.36, -0.66], alvo: [-0.10, 1.150, 0.35], fov: 60, foco: 0.72 }; return caminho(de, abre)(q); },
      cena: (t) => { chao(P, PX, 0.0, TAMPO, 190); clienteAbre(t - DUR, 0); } },

  ];
  return { lista, m };
}
