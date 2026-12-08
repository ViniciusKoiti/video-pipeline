// ---------- abertura (0.1 e 0.2) ----------
const S1 = I.b - 0.45, S2 = M.tudo - 0.15;
function pose(t) {
  if (t < S1) { filaDaAbertura(t); return; }
  // manhã calma: cada um no seu canto
  crateSandalias.visible = parSand.visible = true; crateSandalias.position.set(-2.35, 0, 1.55); parSand.position.set(-2.35, 0.76, 1.6); parSand.scale.setScalar(1.25);
  const P = parado("P", -4.5, 2.5, -0.9, t); apontar(P, "arm-left", frente(P, 0.45, 1.05, 1.0), 0.9); apontar(P, "arm-right", frente(P, 0.05, 0.9, 1.0), 0.75);
  vara.visible = true; { const m = mao(P, "arm-left"), ponta = m.clone().add(V(-1.45, 1.3 + Math.sin(t * 1.4) * 0.08, 0.7)); esticarEntre(cabo, m.clone().add(V(0.3, -0.25, -0.15)), ponta); esticarEntre(linha, ponta, V(ponta.x - 0.8, -0.2, ponta.z + 0.4)); }
  const S = parado("S", -2.35, 0.55, 0.05, t); bracos(S, 0.3, 0.8 + Math.abs(Math.sin(t * 5)) * 0.12, 0.8, 0.8); S.osso.head.rotation.x += 0.2;
  const L = lugar("L", 0.05, 1.25, -0.2); anima("L", [[S1 - 5, "attack-melee-right"]], t * 0.8); L.face({ fecha: piscar(t, 2) });
  panela.position.set(3.45, 0, 1.55); const C = parado("C", 2.4, 1.0, 0.75, t); apontar(C, "arm-left", V(3.45 + Math.cos(t * 4) * 0.12, 1.15, 1.55 + Math.sin(t * 4) * 0.12), 0.9);
  const K = lugar("K", 4.7, 1.7, -0.5); anima("K", [[S1 - 5, "interact-right"]], t); K.face({ fecha: piscar(t, 0.5) });
  mesa.visible = false;
}
function enquadrar(t) {
  if (t < S1) { const abre = suave((t - 0.5) / Math.max(1, M.caderneta - 0.3)), k = corte(t, M.como - 0.2, S1); camera(mist(mist([-1.9, 3.25, 4.9], [0.1, 3.6, 13.8], abre), [1.5, 3.0, 11.2], k), mist(mist([-2.75, 0.8, 0.2], [-0.45, 1.05, 1.3], abre), [0.1, 1.1, 1.6], k)); }
  else if (t < S2) { const k = corte(t, S1, S2); camera(mist([-0.9, 5.0, 15.0], [0.2, 4.2, 13.8], k), [0.0, 1.05, 1.4]); }
  else { const k = corte(t, S2, S2 + 1.4); camera(mist([0.2, 4.2, 13.8], [-2.3, 3.4, 6.0], k), mist([0.0, 1.05, 1.4], [-2.35, 0.95, 1.35], k)); }
}
function enfeites(t) {
  if (t < S1) {
    pilulas([["CONCHAS", 0, "concha", "no cofre", pulso(t, M.vazio)], ["ANOTADAS", 360, "caderneta", "", pulso(t, M.caderneta)]]);
    if (t >= M.vazio && t < M.caderneta) { const [x, y] = tela(V(-2.6, 2.15, 0.4)); textoGrande("VAZIO", x, Math.max(190, y), 76, -0.05, k1(t, M.vazio, 0.3)); }
    if (t >= M.quebrar) textoGrande("A ILHA QUEBROU O PRÓPRIO BANCO", L / 2, 170, 54, -0.02, k1(t, M.quebrar, 0.35));
  } else {
    for (const [q, nome] of [["P", "PESCADOR"], ["S", "SAPATEIRO"], ["L", "LENHADOR"], ["C", "COZINHEIRA"], ["K", "CONSTRUTOR"]]) if (t < S2 + 0.5) { const [x, y] = acima(ELENCO[q], 0.42); etiqueta([x, Math.max(110, y)], nome, k1(t, M[q] - 0.05, 0.3), "#fffdf6", "#2b1c12", 21); }
    if (t >= M.par) textoGrande("UM PAR DE SAPATOS", L / 2, 130, 58, -0.03, k1(t, M.par, 0.35));
  }
  varre(t, S1, 0.42);
}
