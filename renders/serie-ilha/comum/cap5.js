// ---------- capítulo 5: os juros ----------
const A1 = I.b - 0.22, A2 = M.sobe - 0.6, A3 = M.caro - 0.55, A4 = I.c - 0.25, A5 = M.divida - 0.45, A6 = I.d - 0.25;
// segunda placa, a dos juros
const jCv = document.createElement("canvas"); jCv.width = 512; jCv.height = 400;
const jTx = new THREE.CanvasTexture(jCv); jTx.colorSpace = THREE.SRGBColorSpace;
const placaJ = new THREE.Group(); cena.add(placaJ);
malha(cil(0.08, 0.1, 2.6, 8), mat(0x6b4426), 0, 1.3, -0.1, placaJ);
const tabuaJ = new THREE.Group(); tabuaJ.position.y = 2.75; placaJ.add(tabuaJ);
malha(caixa(1.72, 1.38, 0.11), mat(0x7a3b22), 0, 0, 0, tabuaJ);
{ const f = new THREE.Mesh(new THREE.PlaneGeometry(1.58, 1.235), new THREE.MeshBasicMaterial({ map: jTx, toneMapped: false })); f.position.z = 0.06; tabuaJ.add(f); }
let nivelJ = -1;
function juros(n, x, z, y = 0, r = 0) {
  placaJ.visible = true; placaJ.position.set(x, y, z); placaJ.rotation.y = r;
  const v = Math.round(n * 40) / 40; if (v === nivelJ) return; nivelJ = v;
  const c = jCv.getContext("2d"); c.fillStyle = "#fff3da"; c.fillRect(0, 0, 512, 400); c.textAlign = "center"; c.fillStyle = "#2b1c12"; c.font = "900 96px sans-serif"; c.fillText("JUROS", 256, 100);
  [0, 1, 2, 3].forEach((i) => { const h = 55 + i * 52, aceso = i === 0 || v * 3 >= i - 0.02; c.fillStyle = aceso ? (v > 0.6 ? "#c2301f" : "#e8a317") : "#e3d5bb"; c.fillRect(58 + i * 105, 370 - h, 74, h); });
  if (v > 0.6) { c.fillStyle = "#c2301f"; c.beginPath(); c.moveTo(96, 118); c.lineTo(146, 178); c.lineTo(116, 178); c.lineTo(116, 232); c.lineTo(76, 232); c.lineTo(76, 178); c.lineTo(46, 178); c.closePath(); c.fill(); }
  jTx.needsUpdate = true;
}
const nivel = (t) => corte(t, M.sobe - 0.05, M.sobe + 0.9);
const VITRINE = [["P", "tenta"], ["L", "ninguem"], ["C", "sem"]];
const rotuloPedra = (t) => (t >= M.despenca + 1.0 ? "?" : t >= M.despenca ? "20" : t >= M.sem ? "80" : "160");
function pose(t) {
  placaJ.visible = false;
  if (t >= SF) return poseFecho(t);
  if (t < A1) { // 5.1: o Sapateiro e a placa subindo ao fundo
    const S = parado("S", -1.25, 1.55, 0.1, t), b = bocaEm(t); falaSap(b); S.osso.head.rotation.x += -0.07 * b + Math.sin(t * 6) * 0.03 * b; S.osso.head.rotation.y -= 0.35 * janela(t, 0.05, M.juros0 + 0.4, 0.25);
    apontar(S, "arm-left", V(0.5, 1.6, 0.4), janela(t, M.juros0 - 0.1, A1, 0.3) * 0.75);
    juros(corte(t, M.juros0, A1), 0.95, 0.1, lerp(-1.6, -0.75, mola(k1(t, 0.1, 0.8))), -0.1);
  } else if (t < A3) { // o guardião observa, toca o sino e gira a placa
    placa.visible = true; placa.position.set(3.65, 0, -0.1); placaTexto("PEIXE", "20", "conchas", "#c2301f");
    const puxa = Math.sin(t * 8) * 0.16, K = parado("K", -3.95 + puxa, 1.45, 1.25, t), Lh = parado("L", -2.35 + puxa, 1.45, -1.25, t);
    bracos(K, 0.22, 1.05, 0.72, 0.95); bracos(Lh, 0.22, 1.05, 0.72, 0.95); porPedra(meio(K).lerp(meio(Lh), 0.5).add(V(0, 0.1, 0.1)), 1, t, 0.85); K.face({ bravo: 1, abre: 0.3 }); Lh.face({ bravo: 1, abre: 0.4 });
    juros(nivel(t), 1.55, 0.0, 0, -0.08); tabuaJ.rotation.y = Math.PI * 2 * corte(t, M.sobe - 0.2, M.sobe + 0.5);
    const u = corte(t, A1, M.guardiao + 0.25), G = lugar("G", lerp(5.6, 0.1, u), 1.35, u < 0.96 ? -Math.PI / 2 : lerp(-Math.PI / 2, -0.15, corte(t, M.guardiao + 0.25, M.guardiao + 0.55)));
    anima("G", [[A1 - 5, "walk"], [M.guardiao + 0.2, "idle"]], t);
    const toca = janela(t, M.guardiao + 0.05, M.sobe - 0.35, 0.15), gira = janela(t, M.sobe - 0.35, A3, 0.2);
    apontar(G, "arm-right", frente(G, -0.55, 1.85, 0.5), 0.95 * (1 - gira)); apontar(G, "arm-left", V(1.0, 2.5, 0.2), gira * 0.95);
    porSino(G, Math.sin(t * 18) * 0.6 * toca); G.osso.head.rotation.y += -0.45 * janela(t, M.guardiao - 0.9, M.guardiao + 0.4, 0.3);
  } else if (t < A4) { // emprestar fica caro, guardar passa a render
    juros(1, 0.2, -0.35, 0, 0); tabuaJ.rotation.y = 0;
    const G = parado("G", -1.15, 0.45, 0.2, t); apontar(G, "arm-left", V(0.0, 2.2, 0.2), 0.6);
    const K = lugar("K", -3.15, 1.75, 0.8); anima("K", [[A3 - 5, "idle"], [M.caro + 0.15, "emote-no"], [M.caro + 1.7, "idle"]], t); K.face({ triste: corte(t, M.caro, M.caro + 0.4), fecha: piscar(t, 0.5) });
    cofre(2.9, 0.25, { r: -0.45 }); const D = parado("D", 4.55, 1.2, -0.75, t); D.face({ abre: janela(t, M.render, A4, 0.3) * 0.2, fecha: piscar(t, 1) });
    const n = Math.round(40 * corte(t, M.render - 0.15, A4 - 0.2)); for (let i = 0; i < n; i++) { const r = 0.085 * Math.sqrt(i + 1), a = i * 2.39996; colocar(pilha, i, V(1.95 + Math.cos(a) * r, 0.07 + Math.max(0, 0.34 - r * 0.7) + (1 - lim((t - M.render + 0.15) * 3 - i * 0.04)) * 0.9, 1.75 + Math.sin(a) * r * 0.75), 0.2, i * 1.7, 0.15, 1.05); }
  } else if (t < A5) { // ninguém quer se endividar pela pedra
    const brilho = 1 - 0.45 * corte(t, M.sem, M.despenca) - 0.55 * corte(t, M.despenca, M.despenca + 0.6);
    const passo = corte(t, A4, M.tenta + 0.4), K = parado("K", lerp(-4.0, -2.95, passo), 1.55, 1.05, t); bracos(K, 0.25, 1.15, 0.72, 0.96); porPedra(meio(K).add(V(0, 0.16, 0.16)), brilho, t, 0.95);
    K.face({ abre: janela(t, M.tenta, M.ninguem, 0.25) * 0.4, triste: corte(t, M.ninguem, M.despenca), fecha: piscar(t, 0.5) });
    [["P", 0.05, 0.95], ["L", 1.75, 1.15], ["C", 3.45, 1.6]].forEach(([q, x, z], i) => { const nega = M.ninguem - 0.15 + i * 0.45, a = lugar(q, x, z, -0.75); anima(q, [[A4 - 5, "idle"], [nega, "emote-no"], [nega + 1.5, "idle"]], t); a.face({ duvida: t < nega ? 1 : 0, bravo: t >= nega ? 0.35 : 0, fecha: piscar(t, i) }); if (t > M.despenca) a.g.rotation.y = lerp(-0.75, 0.35, corte(t, M.despenca + i * 0.15, M.despenca + 0.7 + i * 0.15)); });
  } else if (t < A6) { // a dívida continua inteira
    abrirCad(0.35, 2.0, 2.35, 0, 1.05, { soTotal: true, total: 160, rotulo: "o construtor deve", cor: "#c2301f" });
    const K = parado("K", -1.6, 1.45, 0.55, t); K.face({ triste: 1, fecha: piscar(t, 0.5) }); const D = parado("D", 2.15, 1.35, -0.55, t); D.face({ fecha: piscar(t, 1) });
  } else { // 5.4: a pedra numa mão, a anotação na outra
    const K = parado("K", 0.0, 1.55, 0.0, t);
    apontar(K, "arm-right", frente(K, -0.8, 1.25, 0.55), 0.95); apontar(K, "arm-left", frente(K, 0.8, 1.25, 0.55), 0.95);
    porPedra(mao(K, "arm-right").add(V(-0.08, 0.18, 0.12)), 0.5 * (1 - corte(t, M.esfria - 0.2, M.esfria + 0.8)), t, 0.85);
    nota.visible = true; nota.position.copy(mao(K, "arm-left")).add(V(0.1, 0.22, 0.16)); nota.rotation.set(0, 0, -0.08 + Math.sin(t * 2.2) * 0.04); nota.scale.setScalar(1.05);
    K.face({ triste: 0.8, fecha: piscar(t, 0.5) }); K.osso.head.rotation.y += Math.sin((t - A6) * 0.9) * 0.4;
  }
}
function poseFecho(t) {
  const b = bocaEm(t), S = parado("S", -2.35, 1.6, 0.3, t); falaSap(b); S.osso.head.rotation.x -= 0.07 * b;
  const aponta = janela(t, M.divida2 + 0.4, M.segue - 0.2, 0.3), publico = corte(t, M.segue - 0.2, M.segue + 0.1);
  apontar(S, "arm-left", V(1.5, 1.2, 0.2), aponta * 0.95); apontar(S, "arm-left", V(-1.8, 1.9, 6.5), publico * 0.9); S.osso.head.rotation.y += 0.45 * janela(t, M.correu - 0.2, M.segue - 0.2, 0.3);
  cofre(1.35, -0.25, { r: -0.2 }); const D = parado("D", -0.15, -0.35, 0.25, t); D.face({ surpreso: corte(t, M.correu, M.correu + 0.5), fecha: piscar(t, 1) });
  [["P", 2.4, 0.9, 7.5], ["L", 3.35, 1.4, 9.0], ["C", 4.25, 1.9, 10.4], ["K", 5.1, 2.45, 11.8]].forEach(([q, x, z, de], i) => { const ini = M.correu - 0.35 + i * 0.22, u = lim((t - ini) / 1.35); if (t < ini) return; const a = lugar(q, lerp(de, x, 1 - (1 - u) ** 2), z, u < 0.85 ? -Math.PI / 2 : lerp(-Math.PI / 2, -0.95, corte(u, 0.85, 1))); anima(q, [[SF - 5, "sprint"], [ini + 1.25, "idle"]], t); a.face({ surpreso: 0.7, abre: 0.25 }); });
}
function enquadrar(t) {
  if (t >= SF) { const abre = corte(t, M.correu - 0.5, M.correu + 0.8); camera(mist([-1.7, 2.25, 7.6], [0.5, 3.1, 12.2], abre), mist([-1.8, 1.3, 1.4], [0.65, 1.15, 0.9], abre)); }
  else if (t < A1) { const k = corte(t, 0, A1); camera(mist([-0.2, 2.15, 7.4], [-0.4, 2.0, 6.5], k), [-0.25, 1.45, 1.0]); }
  else if (t < A2) { const k = corte(t, A1, A2); camera(mist([0.3, 4.0, 13.6], [0.3, 3.6, 12.2], k), [0.2, 1.45, 0.8]); }
  else if (t < A3) { const k = corte(t, A2, A3); camera(mist([1.0, 2.7, 8.8], [1.2, 2.6, 7.6], k), [0.85, 1.9, 0.5]); }
  else if (t < A4) { const k = corte(t, A3, A4); camera(mist([0.4, 3.8, 12.8], [0.6, 3.4, 11.8], k), [0.45, 1.35, 0.7]); }
  else if (t < A5) { const k = corte(t, A4, A5); camera(mist([-0.2, 3.5, 12.4], [0.1, 3.1, 11.2], k), [0.1, 1.35, 1.2]); }
  else if (t < A6) { const k = corte(t, A5, A6); camera(mist([0.35, 2.7, 9.0], [0.35, 2.5, 8.1], k), [0.35, 1.65, 2.1]); }
  else { const k = corte(t, A6, SF); camera(mist([0.0, 2.4, 9.0], [0.0, 2.2, 8.2], k), [0.0, 1.45, 1.55]); }
}
function enfeites(t) {
  if (t >= SF) { pilulas([["ANOTADAS", 360, "caderneta"], ["JUROS", "ALTOS", "juros"]]); if (t >= M.divida2 && t < M.correu - 0.1) etiqueta([L / 2, 165], "a dívida ficou", k1(t, M.divida2, 0.3), "#ffe27a", "#2b1c12", 34); return; }
  const alto = t >= M.sobe + 0.4;
  if (t < A4) pilulas([["ANOTADAS", 360, "caderneta"], ["JUROS", alto ? "ALTOS" : "baixos", "juros", "", pulso(t, M.sobe + 0.4)]]);
  if (t < A1) { if (t >= M.bolha) textoGrande("MURCHAR?", 255, 280, 70, -0.1, k1(t, M.bolha, 0.3)); }
  else if (t >= A3 && t < A4) {
    if (t >= M.caro) { const [x, y] = acima(ELENCO.K, 0.5); etiqueta([x, y], "emprestar: CARO", k1(t, M.caro, 0.3), "#ffd9d2", "#8e1f12", 28); }
    if (t >= M.render) { const [x, y] = tela(V(2.5, 2.45, 0.4)); etiqueta([x, Math.max(160, y)], "guardar: RENDE", k1(t, M.render, 0.3), "#d9f5cf", "#1e5c14", 28); }
  } else if (t >= A4 && t < A5) {
    const v = rotuloPedra(t); pilulas([["ANOTADAS", 360, "caderneta"], ["PEDRA", v, "pedra", t >= M.despenca ? "despencou" : "", Math.max(pulso(t, M.sem), pulso(t, M.despenca), pulso(t, M.despenca + 1.0))]]);
    const [x, y] = acima(ELENCO.K, 0.45); etiqueta([x, y], v, k1(t, M.tenta, 0.3), v === "160" ? "#ffe27a" : "#ffd9d2", "#2b1c12", 44);
    ["P", "L", "C"].forEach((q, i) => { const nega = M.ninguem - 0.15 + i * 0.45; if (t >= nega && t < M.despenca) { const p = acima(ELENCO[q], 0.35); xis(p, k1(t, nega, 0.25), 30); } });
  } else if (t >= A5 && t < A6) { pilulas([["ANOTADAS", 360, "caderneta"], ["PEDRA", "?", "pedra"]]); if (t >= M.inteira) textoGrande("INTEIRA", 1095, 195, 70, 0.1, k1(t, M.inteira, 0.3)); }
  else if (t >= A6) {
    pilulas([["ANOTADAS", 360, "caderneta"], ["JUROS", "ALTOS", "juros", "", pulso(t, M.freia)]]);
    const kr = k1(t, M.real - 0.1, 0.35), ke = k1(t, M.euforia - 0.1, 0.35);
    if (kr > 0) { balao([205, 330], "peixe", kr, 72); balao([205, 520], "sandalia", kr, 72); etiqueta([205, 160], "VALOR REAL", kr, "#d9f5cf", "#1e5c14", 32); }
    if (ke > 0) { etiqueta([1075, 160], "SÓ EUFORIA", ke, "#ffd9d2", "#8e1f12", 32); ctx.save(); ctx.translate(1075, 335); const e = mola(ke); ctx.scale(e * 3.6, e * 3.6); iconePilula("pedra"); ctx.restore(); xis([1075, 335], k1(t, M.euforia + 0.25, 0.25), 58); }
  }
}
