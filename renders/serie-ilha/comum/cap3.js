// ---------- capítulo 3: a caderneta ----------
const A1 = I.b - 0.2, A2 = M.tranca - 0.5, A3 = M.anota - 0.3, A4 = I.c - 0.22, A5 = M.anota2 - 0.55, A6 = M.papel - 0.35, A7 = I.d - 0.25;
const COTAS = [["P", 20], ["L", 60], ["S", 40], ["C", 40], ["K", 40]];
const RODA = { P: [-4.35, 1.95], L: [-3.0, 1.2], S: [-1.65, 0.75], C: [3.35, 1.15], K: [4.65, 1.95], D: [1.95, 0.35] };
const saiEm = (k) => M.guardar - 0.35 + k * 0.52;
const noCofre = (t) => Math.round(COTAS.reduce((s, [, n], k) => s + n * lim((t - saiEm(k) - 0.55) / 0.45), 0));
const linhasEscritas = (t) => 5 * lim((t - M.anota) / Math.max(1, A4 - 0.45 - M.anota));
const totalLinhas = (n) => SALDOS.slice(0, Math.floor(n + 0.02)).reduce((a, b) => a + b, 0);
const total160 = (t) => Math.round(200 + 160 * corte(t, M.anota2 + 0.45, M.anota2 + 1.15));
function pose(t) {
  if (t >= SF) return poseFecho(t);
  if (t < A1) { // 3.1: o Lenhador aponta o cofre trancado
    cofre(0.55, 0.35, { r: -0.18 });
    const Lh = parado("L", -1.85, 1.45, 0.22, t), b = bocaEm(t); apontar(Lh, "arm-left", V(0.2, 1.15, 0.9), corte(t, 0.5, 1.0) * 0.95);
    Lh.face({ abre: b, duvida: 1, fecha: piscar(t, 2) }); Lh.osso.head.rotation.y += 0.3 * janela(t, M.mexeu - 0.2, M.emprestou, 0.3);
    const D = parado("D", 2.35, 0.55, -0.45, t); D.face({ fecha: piscar(t, 1) });
  } else if (t < A3) { // 3.2: todos depositam; o dono fecha a porta
    const aberta = corte(t, A1, A1 + 0.5) * (1 - corte(t, M.tranca - 0.15, M.tranca + 0.3));
    cofre(0.4, 0.2, { aberta, n: noCofre(t) });
    COTAS.forEach(([q, n], k) => {
      const [x, z] = RODA[q], a = parado(q, x, z, olhar([x, z], [0.4, 3.2]), t), vai = saiEm(k);
      const ergue = janela(t, vai - 0.25, vai + 0.55, 0.22); bracos(a, 0.34, 0.95 + ergue * 0.5, 0.8, 0.9);
      const m = meio(a);
      for (let j = 0; j < 8; j++) { const u = (t - vai - j * 0.05) / 0.6; if (u >= 1) continue; const p0 = m.clone().add(V((hash(k * 9 + j) - 0.5) * 0.3, 0.1 + (j % 3) * 0.05, (hash(k * 7 + j) - 0.5) * 0.2)); colocar(moedas, k * 8 + j, u <= 0 ? p0 : voo(p0, bocaCofre(), suave(u), 1.1), u > 0 ? u * 7 : 0, j, u > 0 ? u * 4 : 0, 1.05); }
    });
    const D = parado("D", RODA.D[0], RODA.D[1], -0.35, t); apontar(D, "arm-right", V(1.1, 1.0, 0.95), janela(t, M.tranca - 0.45, M.tranca + 0.5, 0.2));
    D.face({ fecha: piscar(t, 1) });
  } else if (t < A4) { // anota o saldo de cada um
    cofre(0.4, -0.2, {});
    const D = parado("D", 1.75, 1.35, -0.55, t); D.face({ fecha: piscar(t, 1) });
    const n = linhasEscritas(t); abrirCad(0.3, 2.0, 2.35, 0, 1, { linhas: n, total: totalLinhas(n) });
    apontar(D, "arm-right", V(1.2, 1.7, 2.3), 0.9);
    if (n > 0 && n < 5) escrever(60 + 380 * (n % 1), 180 + Math.floor(n) * 104, t);
  } else if (t < A5) { // o Construtor pede 160; o cofre fica fechado
    cofre(-1.75, -0.15, { r: 0.25 });
    const chega = corte(t, A4, M.pede), K = lugar("K", lerp(5.2, 2.35, chega), 1.55, chega < 0.98 ? -Math.PI / 2 : -1.0); anima("K", [[A4 - 5, "walk"], [M.pede - 0.15, "idle"]], t);
    bracos(K, 0.45, 1.05, 0.75, janela(t, M.pede, M.nao, 0.25) * 0.9); K.face({ fecha: piscar(t, 0.5), surpreso: janela(t, M.nao + 0.2, A5, 0.3) * 0.7 });
    const D = lugar("D", 0.05, 1.4, 0.85); anima("D", [[A4 - 5, "idle"], [M.nao - 0.1, "emote-no"], [M.nao + 1.5, "idle"]], t); D.face({ fecha: piscar(t, 1) });
    abrirCad(0.9, 0.95, 2.45, -0.15, 0.46, {});
  } else if (t < A6) { // só anota: +160
    cofre(-1.4, -0.2, {});
    const D = parado("D", 1.85, 1.35, -0.55, t); D.face({ fecha: piscar(t, 1) }); apontar(D, "arm-right", V(1.3, 1.7, 2.3), 0.9);
    const extra = corte(t, M.anota2, M.anota2 + 0.75); abrirCad(0.3, 2.0, 2.35, 0, 1, { extra, total: total160(t) });
    if (extra < 1) escrever(455 + 140 * extra, 596, t); else escrever(600, 620, 0);
  } else if (t < A7) { // paga só transferindo anotações
    cofre(0.25, -0.65, {});
    abrirCad(0.25, 1.05, 2.5, 0, 0.62, { extra: 1, total: 360 });
    const K = parado("K", 3.35, 1.55, -1.05, t); bracos(K, 0.4, 1.15, 0.75, janela(t, M.pagar - 0.2, A7, 0.3) * 0.85); K.face({ fecha: piscar(t, 0.5), abre: janela(t, M.pagar, A7, 0.3) * 0.2 });
    [["C", -1.55, 0.75], ["S", -2.75, 1.4], ["L", -4.0, 2.1]].forEach(([q, x, z], i) => { const a = parado(q, x, z, 1.0, t), recebe = corte(t, M.pagar + 0.15 + i * 0.5, M.pagar + 0.55 + i * 0.5); bracos(a, 0.35, 1.0, 0.75, 0.4 + 0.45 * recebe); a.face({ fecha: piscar(t, i), abre: recebe * 0.25 }); });
    const D = parado("D", 1.65, -0.3, -0.2, t); D.face({ fecha: piscar(t, 1) });
  } else { // 3.4: cofre de vidro com 200 de verdade, caderneta com 360
    cofre(-1.6, 1.15, { vidro: corte(t, A7, A7 + 0.6), n: 200 });
    const cheio = t >= M.trezentas - 0.05;
    abrirCad(1.65, 1.3, 1.45, -0.08, 1.2, { soTotal: true, total: cheio ? 360 : "?", rotulo: "anotadas", cor: cheio ? "#c2301f" : "#2b1c12", deitar: -0.12 });
    caderneta.position.y += Math.sin(t * 2.2) * 0.035;
  }
}
function poseFecho(t) {
  const Lh = parado("L", -1.55, 1.35, 0.2, t), b = bocaEm(t), olha = janela(t, M.adivinha - 0.1, M.segue - 0.2, 0.3), publico = corte(t, M.segue - 0.2, M.segue + 0.1);
  apontar(Lh, "arm-right", frente(Lh, -0.36 + Math.sin(t * 13) * 0.05, 2.0, 0.1), 1 - Math.max(olha, publico));
  apontar(Lh, "arm-left", V(1.9, 0.3, 2.6), olha * 0.9); apontar(Lh, "arm-left", V(-1.1, 1.9, 6.5), publico * 0.95);
  Lh.osso.head.rotation.y += 0.5 * olha; Lh.osso.head.rotation.x += 0.22 * olha; Lh.osso.head.rotation.z += 0.1 * (1 - olha - publico);
  Lh.face({ abre: b, duvida: 1, surpreso: olha * 0.6, fecha: piscar(t, 2) });
  abrirCad(0.75, 1.3, 1.45, -0.28, 0.82, { soTotal: true, total: 360, rotulo: "anotadas", cor: "#c2301f" });
  cofre(-3.35, -0.1, { r: 0.35 });
  porPedra(V(2.3, 0.24, 0.9), olha + publico, t, 0.7); pedra.visible = olha + publico > 0.04;
}
function enquadrar(t) {
  if (t >= SF) { const k = corte(t, SF, T.dur), olha = janela(t, M.adivinha - 0.1, M.segue - 0.2, 0.5); camera(mist(mist([-0.35, 2.3, 7.9], [-0.35, 2.2, 7.4], k), [0.4, 2.35, 8.0], olha), mist([-0.3, 1.2, 1.4], [0.35, 0.95, 1.6], olha)); }
  else if (t < A1) { const k = corte(t, 0, A1); camera(mist([-0.9, 2.25, 7.8], [-0.95, 2.1, 7.0], k), [-0.55, 1.15, 0.8]); }
  else if (t < A2) { const k = corte(t, A1, A2); camera(mist([0.3, 4.5, 14.0], [0.3, 4.0, 12.8], k), [0.3, 1.1, 0.9]); }
  else if (t < A3) { const k = corte(t, A2, A3); camera(mist([2.1, 2.4, 7.0], [1.4, 2.0, 5.9], k), [0.55, 0.95, 0.4]); }
  else if (t < A4) { const k = corte(t, A3, A4); camera(mist([0.35, 2.55, 6.1], [0.3, 2.35, 5.6], k), [0.35, 1.95, 2.3]); }
  else if (t < A5) { const k = corte(t, A4, A5); camera(mist([0.3, 3.1, 10.8], [0.3, 2.8, 9.6], k), [0.3, 1.2, 0.9]); }
  else if (t < A6) { const k = corte(t, A5, A6); camera(mist([0.6, 2.4, 6.0], [0.55, 2.15, 5.3], k), [0.55, 1.9, 2.3]); }
  else if (t < A7) { const k = corte(t, A6, A7); camera(mist([-0.3, 4.0, 13.0], [0.1, 3.6, 12.0], k), [-0.2, 1.15, 1.2]); }
  else { const k = corte(t, A7, SF); camera(mist([0, 2.2, 9.4], [0, 2.05, 8.7], k), [0, 1.2, 1.3]); }
}
function enfeites(t) {
  if (t >= SF) { if (t >= M.papelF) pilulas([["CONCHAS", 200, "concha", "no cofre"], ["ANOTADAS", 360, "caderneta", "no papel"]]); return; }
  if (t < A1) { pilulas([["CONCHAS", 200, "concha"]]); if (t >= M.emprestou) textoGrande("?", 1030, 300, 150, 0.12, k1(t, M.emprestou, 0.3)); }
  else if (t < A2) { pilulas([["CONCHAS", noCofre(t), "concha", "no cofre"]]); ["P", "L", "S", "C", "K"].forEach((q, k) => { const [x, y] = acima(ELENCO[q], 0.4); badge([x, Math.max(120, y)], COTAS[k][1], k1(t, A1 + 0.25, 0.3) * (1 - k1(t, saiEm(k) + 0.1, 0.2))); }); }
  else if (t < A3) { pilulas([["CONCHAS", noCofre(t), "concha", "no cofre"]]); if (t >= M.tranca + 0.35) textoGrande("TRANCADO", L / 2, 175, 66, -0.04, k1(t, M.tranca + 0.35, 0.3)); }
  else if (t < A4) { pilulas([["CONCHAS", 200, "concha"], ["ANOTADAS", totalLinhas(linhasEscritas(t)), "caderneta"]]); }
  else if (t < A5) {
    pilulas([["CONCHAS", 200, "concha"], ["ANOTADAS", 200, "caderneta"]]);
    if (t >= M.pede) { const [x, y] = acima(ELENCO.K, 0.15); balao([x - 20, y], "concha", k1(t, M.pede, 0.3), 74, "160"); }
    if (t >= M.nao + 0.15) { const [x, y] = tela(V(-1.75, 1.0, 0.5)); xis([x, y], k1(t, M.nao + 0.15, 0.3), 52); }
  } else if (t < A6) {
    const v = total160(t); pilulas([["CONCHAS", 200, "concha"], ["ANOTADAS", v, "caderneta", v > 200 ? "só no papel" : "", pulso(t, M.anota2 + 1.0)]]);
    if (t >= M.anota2 + 0.75) textoGrande("+160", 1095, 195, 96, 0.08, k1(t, M.anota2 + 0.75, 0.3));
  } else if (t < A7) {
    pilulas([["CONCHAS", 200, "concha"], ["ANOTADAS", 360, "caderneta"]]);
    const [x0, y0] = tela(meio(ELENCO.K));
    ["C", "S", "L"].forEach((q, i) => { const u = (t - (M.pagar + 0.1 + i * 0.5)) / 0.75; if (u <= 0) return; const [x1, y1] = tela(meio(ELENCO[q])), k = suave(u); bilhete([lerp(x0, x1, k), lerp(y0, y1, k) - Math.sin(Math.PI * k) * 150 - 20], "anota", 1, Math.sin(k * 9) * 0.25 * (1 - k)); });
    if (t >= M.anotacoes) textoGrande("PAGOU SÓ NO PAPEL", L / 2, 175, 56, -0.03, k1(t, M.anotacoes, 0.3));
  } else {
    pilulas([["CONCHAS", 200, "concha", "de verdade", pulso(t, M.duzentas)], ["ANOTADAS", t >= M.trezentas ? 360 : 200, "caderneta", "", pulso(t, M.trezentas)]]);
    if (t >= M.duzentas) { const [x] = tela(V(-1.6, 1.8, 1.6)); textoGrande("200 DE VERDADE", x, 190, 50, -0.04, k1(t, M.duzentas, 0.3)); etiqueta([x, 236], "conchas no cofre", k1(t, M.duzentas + 0.2, 0.3), "#fffdf6", "#2b1c12", 21); }
    if (t >= M.trezentas) { const [x] = tela(V(1.65, 2.1, 1.45)); textoGrande("360 ANOTADAS", x, 180, 62, 0.04, k1(t, M.trezentas, 0.3)); }
    if (t >= M.extra) etiqueta([L / 2, 575], "+160 só existem no papel", k1(t, M.extra, 0.3), "#ffe27a", "#2b1c12", 30);
    else if (t >= M.enquanto) etiqueta([L / 2, 575], "enquanto ninguém sacar tudo junto", k1(t, M.enquanto, 0.3), "#fffdf6", "#2b1c12", 26);
  }
}
