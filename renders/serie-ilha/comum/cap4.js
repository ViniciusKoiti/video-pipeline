// ---------- capítulo 4: a pedra brilhante ----------
const A1 = I.b - 0.22, A2 = M.fome - 1.0, A3 = M.casa - 0.35, A4 = M.atencao - 0.5, A5 = I.c - 0.22, A6 = I.d - 0.25;
const FILA4 = { P: [-4.6, 2.0, 1.05], S: [-2.75, 1.35, 0.55], L: [-0.85, 1.05, 0.15], C: [1.05, 1.1, -0.3], K: [3.0, 1.55, -0.85] };
const VENDAS = [["P", "S", "vinte", 20], ["S", "L", "quarenta", 40], ["L", "C", "oitenta", 80], ["C", "K", "cento", 160]];
const precoPedra = (t) => VENDAS.reduce((v, [, , m, n]) => (t >= M[m] + 0.45 ? n : v), 0);
const RODA4 = { S: [-2.35, 1.15, 0.65], L: [-1.2, 0.4, 0.35], K: [0.05, 1.55, 0.0], C: [1.35, 0.55, -0.4], P: [2.45, 1.25, -0.7] };
const raioBolha = (t) => 0.1 + 0.85 * mola(k1(t, M.proximo - 0.15, 1.1)) + 0.12 * suave((t - M.bolha) / 0.4);
const abraco = (K, t, dy = 0) => { bracos(K, 0.3, 0.7 + dy, 0.7, 0.97); return frente(K, 0, 0.72 + dy, 0.82); };
function pose(t) {
  if (t >= SF) return poseFecho(t);
  if (t < A1) { // 4.1
    const K = parado("K", -1.0, 1.55, 0.08, t), b = bocaEm(t); const p = abraco(K, t, Math.sin(t * 2.4) * 0.03);
    porPedra(p, 0.85, t, 0.9); K.face({ abre: b, surpreso: 0.3, fecha: piscar(t, 0.5) }); K.osso.head.rotation.z += 0.1 * janela(t, M.nada - 0.3, A1, 0.3);
  } else if (t < A2) { // 4.2: o Pescador acha a pedra
    const chega = corte(t, A1, M.encontra + 0.3), pega = corte(t, M.pedra + 0.05, M.pedra + 0.6);
    const P = lugar("P", lerp(-3.6, -0.55, chega), 4.2, chega < 0.97 ? Math.PI / 2 : lerp(Math.PI / 2, 0.75, corte(t, M.encontra + 0.3, M.pedra)));
    anima("P", [[A1 - 5, "walk"], [M.encontra + 0.25, "idle"], [M.pedra - 0.25, "pick-up"], [M.pedra + 0.6, "idle"]], t);
    const chao = V(0.35, 0.16, 4.75); if (pega > 0) bracos(P, 0.25, 1.0, 0.7, pega * 0.95);
    porPedra(pega <= 0 ? chao : chao.clone().lerp(meio(P).add(V(0, 0.15, 0.15)), pega), 0.7 + 0.5 * janela(t, M.encontra, M.pedra + 1.4, 0.4), t, 0.9);
    P.face({ surpreso: corte(t, M.encontra, M.encontra + 0.4) * 0.8, abre: janela(t, M.pedra, A2, 0.3) * 0.3, fecha: piscar(t, 1.2) });
  } else if (t < A3) { // tenta morder
    const P = parado("P", -0.55, 4.2, 0.25, t), leva = corte(t, A2, M.fome - 0.5), morde = janela(t, M.fome - 0.5, A3 - 0.1, 0.12);
    bracos(P, 0.2, 0.9 + 0.1 * leva, 0.62, 0.97); porPedra(frente(P, 0, 0.78 + 0.34 * leva, 0.66), 0.6, 0.4, 0.62);
    P.osso.head.rotation.x += 0.16 * morde; P.osso.head.rotation.z += Math.sin(t * 22) * 0.06 * morde;
    P.face({ abre: morde * (0.5 + 0.5 * Math.abs(Math.sin(t * 14))), triste: morde * 0.6, fecha: morde * 0.7 });
  } else if (t < A4) { // tenta usar de martelo
    crateSandalias.visible = true; crateSandalias.position.set(0.55, 0, 4.7);
    const P = parado("P", -0.55, 4.2, 0.75, t), ciclo = Math.abs(Math.sin((t - M.casa) * 7.5));
    apontar(P, "arm-left", V(0.5, 0.82 + 1.15 * ciclo, 4.75), 0.97); porPedra(mao(P, "arm-left").add(V(0.06, 0.04, 0.12)), 0.5, 0.4, 0.75);
    P.osso.torso.rotation.x += 0.12 * (1 - ciclo); P.face({ bravo: 0.7, abre: (1 - ciclo) * 0.35 });
  } else if (t < A5) { // chama atenção
    const sobe = corte(t, A4, M.atencao), P = parado("P", -0.1, 4.4, 0.05, t); bracos(P, 0.55, 1.0 + 1.9 * sobe, 0.35, 0.97);
    porPedra(frente(P, 0, 0.9 + 1.75 * sobe, 0.4), 0.7 + 0.9 * corte(t, M.atencao - 0.2, M.atencao + 0.2), t, 1.0); P.face({ surpreso: 0.6, abre: 0.35 });
    [["S", -4.3, -2.2, 3.3, 0.7], ["L", -3.5, -1.5, 2.2, 0.4], ["C", 3.5, 1.4, 2.7, -0.45], ["K", 4.6, 2.35, 3.7, -0.8]].forEach(([q, de, x, z, r], i) => { const u = corte(t, M.atencao - 0.45 + i * 0.12, M.atencao + 0.45 + i * 0.12); const a = lugar(q, lerp(de, x, u), z, r); anima(q, [[A4 - 5, "walk"], [M.atencao + 0.5 + i * 0.12, "idle"]], t); a.face({ surpreso: u, abre: u * 0.35 }); a.osso.head.rotation.x -= 0.18 * u; });
  } else if (t < A6) { // 4.3: de mão em mão, cada vez mais caro
    const atores = {};
    for (const [q, [x, z, r]] of Object.entries(FILA4)) { const a = q === "K" && t < M.construtor - 0.2 ? lugar(q, x, z, r) : parado(q, x, z, r, t); if (q === "K" && t < M.construtor - 0.2) { anima("K", [[A5 - 5, "interact-right"]], t); a.face({}); } atores[q] = a; }
    let dono = "P", voando = null;
    for (const [de, para, m] of VENDAS) { const u = (t - M[m] + 0.2) / 0.65; if (u >= 1) dono = para; else if (u > 0) { voando = [de, para, u]; break; } }
    const quem = voando ? [voando[0], voando[1]] : [dono];
    for (const q of quem) bracos(atores[q], 0.26, 1.05, 0.68, 0.95);
    const base = (q) => meio(atores[q]).add(V(0, 0.14, 0.14));
    porPedra(voando ? voo(base(voando[0]), base(voando[1]), suave(voando[2]), 1.0) : base(dono), 1, t, 0.95);
    VENDAS.forEach(([de, para, m]) => { if (t >= M[m] + 0.45) { atores[para].face({ surpreso: 0.4, abre: janela(t, M[m] + 0.45, M[m] + 1.2, 0.2) * 0.45, fecha: piscar(t, FASE[para]) }); atores[de].face({ abre: 0, fecha: piscar(t, FASE[de]) }); } });
  } else { // 4.4: todos olham a pedra; a bolha
    const atores = {};
    for (const [q, [x, z, r]] of Object.entries(RODA4)) atores[q] = parado(q, x, z, r, t);
    const K = atores.K; bracos(K, 0.5, 2.3, 0.4, 0.97);
    const p = frente(K, 0, 2.62, 0.35); porPedra(p, 1.1, t, 0.95);
    for (const q of ["S", "L", "C", "P"]) { const a = atores[q]; bracos(a, 0.3, 1.05, 0.8, janela(t, M.todo, SF, 0.4) * 0.6); a.face({ surpreso: 1, abre: 0.25 + 0.15 * Math.abs(Math.sin(t * 3 + FASE[q])) }); a.osso.head.rotation.x -= 0.1; }
    K.face({ surpreso: 0.5, abre: janela(t, M.proximo, SF, 0.4) * 0.3, fecha: piscar(t, 0.5) });
    if (t >= M.proximo - 0.15) { bolha.visible = true; const r = raioBolha(t); bolha.position.copy(p); bolha.scale.set(r * (1 + 0.04 * Math.sin(t * 7)), r * (1 - 0.04 * Math.sin(t * 7)), r); }
  }
}
function poseFecho(t) {
  const K = parado("K", -0.15, 1.55, 0.06, t), b = bocaEm(t), susto = corte(t, M.guardiao - 0.15, M.guardiao + 0.2);
  const p = abraco(K, t, Math.sin(t * 9) * 0.025); porPedra(p, 0.85 - 0.35 * susto, t, 0.9);
  K.face({ abre: b, surpreso: 0.35 + 0.6 * susto, triste: 0.5, fecha: piscar(t, 0.5) }); K.osso.head.rotation.y -= 0.55 * janela(t, M.guardiao + 0.15, M.segue - 0.2, 0.25); K.osso.head.rotation.z += Math.sin(t * 11) * 0.025;
  if (t >= M.guardiao - 0.5) { const u = corte(t, M.guardiao - 0.5, M.guardiao + 0.35), G = lugar("G", lerp(-5.4, -2.35, u), 0.75, u < 0.95 ? Math.PI / 2 : lerp(Math.PI / 2, 0.55, corte(t, M.guardiao + 0.35, M.guardiao + 0.6))); anima("G", [[SF - 5, "walk"], [M.guardiao + 0.3, "idle"]], t); apontar(G, "arm-right", frente(G, -0.55, 1.7, 0.55), 0.9); porSino(G, Math.sin(t * 16) * 0.55); }
}
function enquadrar(t) {
  if (t >= SF) { const abre = corte(t, M.guardiao - 0.6, M.guardiao + 0.3); camera(mist([-0.1, 2.05, 6.9], [-0.7, 2.35, 8.6], abre), mist([-0.15, 1.3, 1.4], [-0.9, 1.3, 1.2], abre)); }
  else if (t < A1) { const k = corte(t, 0, A1); camera(mist([-0.4, 2.15, 7.2], [-0.8, 1.9, 6.0], k), [-0.8, 1.28, 1.55]); }
  else if (t < A2) { const k = corte(t, A1, A2); camera(mist([0.4, 3.0, 11.6], [0.9, 2.2, 9.6], k), mist([-0.9, 0.8, 4.3], [0.0, 0.85, 4.4], k)); }
  else if (t < A3) { const k = corte(t, A2, A3); camera(mist([0.25, 2.1, 9.2], [0.0, 2.0, 8.6], k), [-0.35, 1.25, 4.3]); }
  else if (t < A4) { const k = corte(t, A3, A4); camera(mist([2.3, 2.5, 9.6], [1.9, 2.35, 9.0], k), [0.0, 1.05, 4.4]); }
  else if (t < A5) { const k = corte(t, A4, A5); camera(mist([0.0, 2.1, 11.0], [0.0, 2.35, 12.4], k), [0.0, 1.6, 3.9]); }
  else if (t < A6) { const foco = lerp(lerp(lerp(-1.4, -0.5, corte(t, M.quarenta - 0.5, M.quarenta + 0.5)), 0.2, corte(t, M.oitenta - 0.5, M.oitenta + 0.5)), 0.75, corte(t, M.construtor - 0.5, M.cento)); camera([foco, 3.5, 12.4], [foco * 0.9 - 0.1, 1.35, 1.3]); }
  else { const k = corte(t, A6, SF), perto = corte(t, M.bolha - 0.4, M.bolha + 0.6); camera(mist(mist([0.0, 3.0, 11.0], [0.0, 2.8, 10.0], k), [0.0, 2.85, 8.9], perto), mist([0.05, 1.75, 1.2], [0.05, 2.35, 1.3], perto)); }
}
function enfeites(t) {
  if (t >= SF) { pilulas([["ANOTADAS", 360, "caderneta"], ["PEDRA", 160, "pedra"]]); gota(((p) => [p[0] + 70, p[1] + 30])(acima(ELENCO.K, -0.2)), t, 1); gota(((p) => [p[0] - 78, p[1] + 55])(acima(ELENCO.K, -0.2)), t + 0.45, 1); if (t >= M.trezentas && t < M.guardiao - 0.1) textoGrande("300?", 1000, 300, 110, 0.1, k1(t, M.trezentas, 0.3)); return; }
  if (t < A1) { pilulas([["ANOTADAS", 360, "caderneta"], ["PEDRA", "?", "pedra"]]); if (t >= 0.9) textoGrande("160?", 1010, 320, 120, 0.1, k1(t, 0.9, 0.35)); }
  else if (t < A5) {
    pilulas([["ANOTADAS", 360, "caderneta"], ["PEDRA", "?", "pedra"]]);
    if (t >= M.fome - 0.35 && t < A3) { const [x, y] = tela(meio(ELENCO.P)); xis([x + 200, y], k1(t, M.fome - 0.15, 0.25), 46); textoGrande("NÃO MATA FOME", L / 2, 165, 58, -0.03, k1(t, M.fome - 0.35, 0.25)); }
    if (t >= A3 && t < A4) { const [x, y] = tela(V(0.55, 0.9, 4.75)); xis([x + 200, y - 60], k1(t, A3 + 0.25, 0.2), 46); textoGrande("NÃO CONSTRÓI CASA", L / 2, 165, 58, -0.03, k1(t, A3, 0.25)); }
    if (t >= M.atencao) textoGrande("MAS CHAMA ATENÇÃO", L / 2, 150, 58, 0.03, k1(t, M.atencao, 0.3));
  } else if (t < A6) {
    const v = precoPedra(t); pilulas([["ANOTADAS", 360, "caderneta"], ["PEDRA", v || "?", "pedra", v ? "preço" : "", Math.max(...VENDAS.map(([, , m]) => pulso(t, M[m] + 0.45)))]]);
    VENDAS.forEach(([, para, m, n]) => { const [x, y] = acima(ELENCO[para], 0.55); etiqueta([x, Math.max(150, y)], String(n), k1(t, M[m] + 0.45, 0.3), n === 160 ? "#ffe27a" : "#fffdf6", "#2b1c12", n === 160 ? 46 : 34); });
  } else {
    pilulas([["ANOTADAS", 360, "caderneta"], ["PEDRA", 160, "pedra"]]);
    const olhos = janela(t, M.todo, M.proximo + 0.5, 0.3);
    if (olhos > 0) for (const q of ["S", "L", "C", "P"]) for (const sx of [-0.068, 0.068]) { const a = ELENCO[q]; a.cabeca.updateMatrixWorld(true); const [x, y] = tela(a.cabeca.localToWorld(V(sx, 0.474, 0.2))); ctx.save(); ctx.translate(x, y - 3); ctx.globalAlpha = olhos; iconeConcha(0.34 + 0.05 * Math.sin(t * 9)); ctx.restore(); }
    if (t >= M.proximo) { const [x, y] = tela(bolha.position.clone().add(V(0, raioBolha(t) * 0.86, 0))); textoGrande("160", x, Math.max(165, y), 78, -0.04, k1(t, M.proximo, 0.3)); }
    if (t >= M.bolha) textoGrande("A BOLHA", 1045, 245, 76, 0.1, k1(t, M.bolha, 0.3));
  }
}
