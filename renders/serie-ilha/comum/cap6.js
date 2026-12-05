// ---------- capítulo 6: a corrida ao cofre ----------
const A1 = I.b - 0.25, A2 = I.c - 0.25, A3 = I.d - 0.55, A4 = I.e - 0.35;
const SACA = ["S", "L", "C", "P"], PEGA = [60, 60, 80, 0];
const t0 = M.primeiro - 0.1, t1 = A3 - 0.25;
const turno = (k) => t0 + (t1 - t0 - 0.6) * (1 - (1 - k / 3) ** 1.5);
const semNada = () => turno(2) + 0.75;
const noCofre = (t) => Math.max(0, Math.round(200 - PEGA.reduce((s, n, k) => s + n * lim((t - turno(k)) / 0.6), 0)));
function pose(t) {
  if (t >= SF) return poseFecho(t);
  if (t < A1) { // 6.1: o dono do cofre suando, a fila crescendo atrás
    cofre(-2.95, 0.05, { r: 0.4 });
    const D = parado("D", -1.15, 1.75, 0.08, t), b = bocaEm(t); D.face({ abre: b, surpreso: 0.8, fecha: piscar(t, 1) }); D.osso.head.rotation.y -= 0.6 * janela(t, 0.0, 0.55, 0.2); bracos(D, 0.55, 1.0, 0.65, janela(t, M.todo, A1, 0.3) * 0.7);
    [["S", 0.2, 0.2], ["L", 1.25, 0.45], ["C", 2.3, 0.75], ["P", 3.35, 1.1]].forEach(([q, x, z], i) => { const ini = 0.15 + i * 0.55, u = corte(t, ini, ini + 0.8); if (t < ini) return; const a = lugar(q, lerp(x + 3.2, x, u), z, u < 0.9 ? -Math.PI / 2 : -0.75); anima(q, [[-5, "walk"], [ini + 0.75, "idle"]], t); a.face({ bravo: 0.3, fecha: piscar(t, i) }); });
  } else if (t < A2) { // 6.2: o construtor não paga; cochichos
    const K = lugar("K", -2.15, 2.9, 0.45); anima("K", [[A1 - 5, "sit"]], t); K.g.updateMatrixWorld(true); K.face({ triste: 1, fecha: piscar(t, 0.5) }); K.osso.head.rotation.x += 0.06; porPedra(V(-1.0, 0.2, 3.5), 0, 0, 0.9);
    [["S", 0.2, 1.55], ["L", 1.45, 2.15], ["C", 2.85, 1.5], ["P", 4.05, 2.2]].forEach(([q, x, z], i) => {
      const par = i % 2 ? -1 : 1, fofoca = corte(t, M.noticia - 0.2 + i * 0.25, M.noticia + 0.3 + i * 0.25), eu = corte(t, M.cada, M.cada + 0.4), a = parado(q, x, z, lerp(-0.5, par * 0.9, fofoca) * (1 - eu) - 0.15 * eu, t);
      a.osso.torso.rotation.z += par * 0.12 * fofoca * (1 - eu); a.osso.head.rotation.y += Math.sin(t * 3 + i * 2) * 0.2 * fofoca * (1 - eu);
      a.face({ abre: (1 - eu) * fofoca * 0.35 * Math.abs(Math.sin(t * 11 + i * 1.7)), surpreso: eu * 0.8, triste: eu * 0.5, fecha: piscar(t, i) });
      apontar(a, "arm-right", frente(a, -0.12, 1.35, 0.55), eu * 0.75);
    });
  } else if (t < A3) { // 6.3: quem chega primeiro leva
    const abre = corte(t, M.primeiro - 0.35, M.primeiro);
    cofre(-2.7, 0.2, { aberta: abre, n: noCofre(t), r: 0.42 });
    const D = parado("D", -4.45, 0.75, 0.95, t); D.face({ surpreso: 1, abre: 0.3 }); bracos(D, 0.8, 1.7, 0.4, janela(t, M.pilha, A3, 0.3) * 0.8);
    SACA.forEach((q, k) => {
      const vez = PEGA[k] ? turno(k) : 1e6, chegaEm = A2 + 0.2 + k * 0.16, lugarNaFila = [-0.75 + k * 1.3, 1.1 + k * 0.28];
      const anda = Math.max(0, SACA.slice(0, k).filter((_, j) => t >= turno(j) + 0.55).length);
      const alvo = [-0.75 + (k - anda) * 1.3, 1.1 + (k - anda) * 0.28], sai = corte(t, vez + 0.55, vez + 1.3);
      const u = lim((t - chegaEm) / 1.2), x = lerp(lerp(lugarNaFila[0] + 7.5, alvo[0], 1 - (1 - u) ** 2), 1.4 + k * 1.15, sai), z = lerp(alvo[1], 3.7 - (k % 2) * 0.5, sai);
      const a = lugar(q, x, z, sai > 0 && sai < 0.95 ? Math.PI / 2 * 0.8 : sai >= 0.95 ? -0.3 : -1.0); anima(q, [[A2 - 5, "sprint"], [chegaEm + 1.1, "idle"], [vez + 0.55, "sprint"], [vez + 1.25, "idle"]], t);
      const pegando = t >= vez - 0.1, vazio = !PEGA[k] && t >= semNada();
      bracos(a, 0.34, 1.0, 0.8, pegando ? 0.9 : 0); a.face({ surpreso: 0.8, abre: 0.3, triste: vazio ? 1 : 0, fecha: piscar(t, k) });
      if (vazio) a.osso.head.rotation.x += 0.2 * corte(t, semNada(), semNada() + 0.3);
      if (pegando) { const m = meio(a); for (let j = 0; j < 8; j++) { const f = (t - vez - j * 0.05) / 0.5; if (f <= 0) continue; const p1 = m.clone().add(V((hash(k * 9 + j) - 0.5) * 0.3, 0.1 + (j % 3) * 0.05, (hash(k * 7 + j) - 0.5) * 0.2)); colocar(moedas, k * 8 + j, f >= 1 ? p1 : voo(bocaCofre(), p1, suave(f), 0.9), f < 1 ? f * 7 : 0, j, f < 1 ? f * 4 : 0, 1.05); } }
    });
    const K = lugar("K", 4.25, 3.0, -0.7); anima("K", [[A2 - 5, "sit"]], t); K.face({ triste: 1, fecha: piscar(t, 0.5) }); porPedra(V(3.25, 0.2, 3.45), 0, 0, 0.9);
  } else if (t < A4) { // 6.4: zero no cofre, 160 na caderneta
    cofre(-1.6, 1.15, { aberta: 1, n: 0, r: 0.12 });
    const falta = t >= M.faltam - 0.05;
    abrirCad(1.65, 1.3, 1.45, -0.1, 1.2, { soTotal: true, total: falta ? 160 : 360, rotulo: falta ? "faltam" : "prometidas", cor: "#c2301f", deitar: -0.12 });
  } else { // 6.5: o quadro da abertura
    filaDaAbertura(t); desenharCad({ soTotal: true, total: 160, rotulo: "sem conchas", cor: "#c2301f" });
    ELENCO.P.osso.head.rotation.x += 0.22 * corte(t, M.caderneta - 0.3, M.caderneta + 0.3);
  }
}
function poseFecho(t) {
  const b = bocaEm(t), publico = corte(t, M.quer - 0.2, M.quer + 0.15);
  const D = parado("D", -1.95, 1.45, 0.45, t);
  const k = corte(t, SF + 0.4, SF + 1.15);
  cofre(0.25, 1.35, { aberta: 1, n: 0, r: -0.12 }); corpoCofre.rotation.z = Math.PI * k; corpoCofre.position.y += 0.85 * Math.sin(Math.PI * k);
  porta.rotation.y = -2.15 + Math.sin(t * 6) * 0.18 * Math.exp(-Math.max(0, t - SF - 1.15) * 2.5);
  apontar(D, "arm-left", V(-0.75, 1.0 + 0.8 * Math.sin(Math.PI * k), 1.5), 1 - publico);
  apontar(D, "arm-left", V(-1.3, 1.9, 6.5), publico * 0.85); bracos(D, 0.8, 1.35, 0.45, janela(t, M.junto - 0.3, M.quer - 0.3, 0.3) * 0.7);
  D.face({ abre: b, triste: 1 - publico, fecha: piscar(t, 1) });
}
function enquadrar(t) {
  if (t >= SF) { const k = corte(t, SF, T.dur); camera(mist([-0.5, 2.55, 8.8], [-0.7, 2.35, 7.9], k), [-0.7, 1.2, 1.4]); }
  else if (t < A1) { const k = corte(t, 0, A1); camera(mist([-0.9, 2.05, 6.8], [-0.4, 2.5, 8.8], k), mist([-1.0, 1.35, 1.5], [-0.35, 1.3, 1.1], k)); }
  else if (t < A2) { const k = corte(t, A1, A2); camera(mist([-0.3, 2.4, 10.4], [0.9, 3.2, 12.2], k), mist([-0.9, 0.9, 2.7], [0.95, 1.05, 2.1], k)); }
  else if (t < A3) { const k = corte(t, A2, A3), perto = corte(t, M.pilha - 0.3, M.pilha + 0.4) * (1 - corte(t, M.fila - 0.35, M.fila + 0.35)); camera(mist(mist([0.4, 3.9, 13.4], [0.2, 3.5, 12.4], k), [-1.2, 2.5, 7.2], perto), mist([-0.2, 1.1, 1.2], [-2.4, 0.9, 0.5], perto)); }
  else if (t < A4) { const k = corte(t, A3, A4); camera(mist([0.0, 2.3, 9.2], [0.0, 2.1, 8.5], k), [0.0, 1.2, 1.35]); }
  else { const k = corte(t, M.pescador - 0.2, SF); camera(mist([0.1, 3.6, 13.8], [2.55, 2.3, 8.2], k), mist([-0.45, 1.05, 1.3], [2.8, 1.15, 2.0], k)); }
}
function enfeites(t) {
  if (t >= SF) { pilulas([["CONCHAS", 0, "concha", "no cofre"], ["ANOTADAS", 160, "caderneta"]]); return; }
  if (t < A1) { pilulas([["CONCHAS", 200, "concha", "no cofre"], ["ANOTADAS", 360, "caderneta"]]); gota(((p) => [p[0] + 72, p[1] + 45])(acima(ELENCO.D, -0.2)), t, 1); gota(((p) => [p[0] - 75, p[1] + 70])(acima(ELENCO.D, -0.2)), t + 0.4, k1(t, 1.0, 0.3)); }
  else if (t < A2) {
    pilulas([["CONCHAS", 200, "concha", "no cofre"], ["ANOTADAS", 360, "caderneta"]]);
    if (t >= M.consegue && t < M.cada) { const [x, y] = acima(ELENCO.K, -0.55); etiqueta([x, y], "deve 160 e não paga", k1(t, M.consegue, 0.3), "#ffd9d2", "#8e1f12", 26); }
    ["S", "L", "C", "P"].forEach((q, i) => { const [x, y] = acima(ELENCO[q], 0.2); balao([x + 20, y], "concha", k1(t, M.minha - 0.2 + i * 0.18, 0.3), 52, "?"); });
  } else if (t < A3) { pilulas([["CONCHAS", noCofre(t), "concha", "no cofre", t > t0 ? 0.25 * Math.abs(Math.sin(t * 8)) * (noCofre(t) > 0 ? 1 : 0) : 0], ["ANOTADAS", 360, "caderneta"]]); SACA.forEach((q, k) => { if (!PEGA[k]) { if (t >= semNada()) { const [x, y] = acima(ELENCO[q], 0.38); etiqueta([x, Math.max(120, y)], "nada", k1(t, semNada(), 0.25), "#ffd9d2", "#8e1f12", 28); } } else if (t >= turno(k) + 0.5) { const [x, y] = acima(ELENCO[q], 0.38); badge([x, Math.max(120, y)], PEGA[k], k1(t, turno(k) + 0.5, 0.3)); } }); }
  else if (t < A4) {
    pilulas([["CONCHAS", 0, "concha", "no cofre"], ["ANOTADAS", t >= M.faltam ? 160 : 360, "caderneta", "", pulso(t, M.faltam)]]);
    if (t >= M.trezentas) { const [x] = tela(V(1.65, 2.1, 1.45)); textoGrande(t >= M.faltam ? "FALTAM 160" : "PROMETIA 360", x, 180, 56, 0.04, k1(t, t >= M.faltam ? M.faltam : M.trezentas, 0.3)); }
    if (t >= M.duzentas) { const [x] = tela(V(-1.6, 1.9, 1.5)); textoGrande("HAVIA 200", x, 190, 56, -0.04, k1(t, M.duzentas, 0.3)); etiqueta([x, 238], "agora: zero", k1(t, M.duzentas + 0.5, 0.3), "#fffdf6", "#2b1c12", 22); }
    if (t >= M.divida) etiqueta([L / 2, 575], "360 − 200 = 160: a dívida da pedra", k1(t, M.divida, 0.3), "#ffe27a", "#2b1c12", 30);
  } else { pilulas([["CONCHAS", 0, "concha", "no cofre"], ["ANOTADAS", 160, "caderneta"]]); }
  varre(t, A4, 0.35);
}
