// Atuação: põe um ator no lugar, inclina, olha, coloca as mãos e a cara. Cada plano (planos.js) diz o que quer; aqui só
// mora o como. Tudo sai de t.
import * as THREE from "three";
import { piscadas, piscar, sacadas } from "./ator.js";
import { EXP } from "./expressoes.js";
import { chave, rad, ruido } from "./util.js";
import { TAMPO } from "./cenario.js";

export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const CIMA = V(0, 1, 0);
export const cara = (t, lista) => Object.fromEntries(Object.entries(chave(t, lista.map(([q, e]) => [q, typeof e === "string" ? EXP[e] : e]))));
export const soma = (...ps) => { const r = {}; for (const p of ps) for (const [k, w] of Object.entries(p)) r[k] = (r[k] || 0) + w; return r; };
export const ponto = (t, lista) => V(...chave(t, lista.map(([q, p]) => [q, p.toArray ? p.toArray() : p])));

const ROSTO = /cabeca|eyebrow|eyelash|high-poly|teeth|short0/;

export function criarElenco({ cliente, atendente, extras, DUR }) {
  const vivo = new Map([[cliente, { pisca: piscadas(DUR, 17, 0.75), sac: sacadas(DUR, 5), s: 1 }], [atendente, { pisca: piscadas(DUR, 91, 1.1), sac: sacadas(DUR, 41), s: 4 }]]);
  for (const a of vivo.keys()) a.partesRosto = a.malhas.filter((m) => ROSTO.test(m.name) || /eyebrow|eyelash|high-poly|short0/.test(m.material.name)).map((m) => [m, m.visible]);
  const lados = (a) => { const { frente, esq } = a.eixos(); return (lado) => ({ s: lado === "Left" ? 1 : -1, frente, fora: esq.clone().multiplyScalar(lado === "Left" ? 1 : -1) }); };

  const mao = (a, lado, m) => {
    const { frente, fora } = lados(a)(lado);
    if (!m) { a.mao(lado, "relaxada"); return; }
    if (m.tipo === "mesa") { // palma no tampo, dedos para a frente e um pouco para dentro
      const pos = m.pos.clone(); pos.y = TAMPO + 0.046 + (m.sobe || 0);
      a.alcancar(lado, { pos, dedos: frente.clone().multiplyScalar(0.9).addScaledVector(fora, m.abre ?? -0.35), palma: V(0, -1, 0).addScaledVector(fora, -0.1), polo: fora.clone().multiplyScalar(0.7).addScaledVector(CIMA, -0.6).addScaledVector(frente, -0.4) });
      a.mao(lado, "mesa");
    } else if (m.tipo === "balde") { // palma na parede do balde, num ângulo em volta dele e numa altura (0 a 1)
      const b = m.b, o = V(Math.sin(rad(m.ang)), 0, Math.cos(rad(m.ang))).applyQuaternion(b.quaternion), eixo = CIMA.clone().applyQuaternion(b.quaternion), R = b.rb + (b.rt - b.rb) * m.alt;
      const tang = V().crossVectors(eixo, o); if (tang.dot(frente) < 0) tang.negate();
      const dedos = tang.multiplyScalar(0.85).addScaledVector(eixo, m.sobe ?? 0.35).normalize();
      const toque = b.position.clone().addScaledVector(eixo, b.h * m.alt).addScaledVector(o, R + 0.026);
      a.alcancar(lado, { pos: toque.addScaledVector(dedos, -0.075), dedos, palma: o.clone().negate(), polo: fora.clone().multiplyScalar(0.75).addScaledVector(CIMA, -0.8).addScaledVector(frente, -0.2) });
      a.mao(lado, "balde");
    } else { a.alcancar(lado, { ...m, polo: m.polo || fora.clone().multiplyScalar(0.7).addScaledVector(CIMA, -0.8) }); a.mao(lado, m.pose || "relaxada", m.outra, m.k || 0); }
  };

  // o = { x, z, yaw, y, tr, alvo, opc, expr, maos: { Left, Right }, semRosto }
  function por(a, t, o) {
    const me = vivo.get(a), r = ruido(t, me.s); a.obj.visible = true;
    a.obj.position.set(o.x, o.y || 0, o.z); a.obj.rotation.set(0, rad(o.yaw), 0); a.obj.scale.setScalar(1);
    a.base({ Idle_Loop: [1, t * 0.9 + me.s] });
    const tr = o.tr || {}; a.tronco({ inclina: (tr.inclina || 0) + r * 0.8, torce: (tr.torce || 0) + r * 0.5, pende: tr.pende || 0, ombros: tr.ombros || 0 });
    const olhos = a.olhar(o.alvo, { parte: 0.75, ...o.opc, desvio: me.sac(t) });
    for (const lado of ["Left", "Right"]) mao(a, lado, o.maos?.[lado]);
    const b = piscar(t, me.pisca), rosto = soma(olhos, o.expr || EXP.neutro);
    for (const l of ["Left", "Right"]) { rosto[`eyeBlink${l}`] = Math.max(rosto[`eyeBlink${l}`] || 0, b * (1 - 0.24 * Math.min(1, rosto[`cheekSquint${l}`] || 0))); for (const n of ["eyeWide", "eyeSquint", "eyeLookDown"]) rosto[n + l] = (rosto[n + l] || 0) * (1 - b); } // olho fechado não soma aperto nem olhar baixo: a pálpebra atravessaria o olho
    a.rosto(rosto);
    for (const [m, v] of a.partesRosto) m.visible = v && !o.semRosto;
    if (a === atendente) for (const x of Object.values(extras)) x.visible = !o.semRosto;
  }
  return { por, esconder: (a) => { a.obj.visible = false; } };
}
