// ---------- Short "Choveram 10 mil conchas" (9:16) ----------
// Cena própria sobre a ilha da série (base.js + pecas.js). Toda ação presa a uma palavra de tempo.json (M, I).
const mi = (n) => n.toLocaleString("pt-BR");
const S2 = I.f2 - 0.12, S3 = I.f3 - 0.12, S4 = I.f4 - 0.12, S5 = I.f5 - 0.12, S6 = I.f6 - 0.12;
const C1 = M.ate - 0.1, C2 = M.correu - 0.3, C3 = M.jogadas - 0.15, C4b = M.aLenha - 0.1, C4c = M.peixe4 - 0.75, C5 = M.eOs - 0.1;
const CHEGA = M.sapato + 0.2;

// conchas da chuva: metade cai na praça, onde a história acontece
const NCH = 1400, CAI = 0.85;
const chuva = new THREE.InstancedMesh(geoConcha, matConcha, NCH); chuva.castShadow = true; chuva.frustumCulled = false; cena.add(chuva);
for (let i = 0; i < NCH; i++) chuva.setColorAt(i, new THREE.Color([0xf8c9b4, 0xfbe0c8, 0xf3a98e, 0xfdd7a0][i % 4]));
const POUSO = Array.from({ length: NCH }, (_, i) => {
  const praca = i % 2 === 0, r = 10.8 * Math.sqrt(hash(i + 1)), a = hash(i + 2) * 6.283;
  return { x: praca ? -6 + hash(i + 3) * 14 : Math.cos(a) * r, z: praca ? -1.2 + hash(i + 4) * 6.4 : Math.sin(a) * r, dx: (hash(i + 5) - 0.5) * 1.2, h: hash(i + 6) * 4, ry: hash(i + 7) * 6.283, rx: (hash(i + 8) - 0.5) * 0.5, rz: (hash(i + 9) - 0.5) * 0.5, t0: hash(i + 41) };
});
/** t: instante; ate: quando a última concha parte. Depois disso, todas ficam no chão. */
function chover(t, ate) {
  for (let i = 0; i < NCH; i++) {
    const f = POUSO[i], tau = t - (-0.8 + f.t0 * (ate + 0.8));
    if (tau < 0) { sumir(chuva, i); continue; }
    if (tau < CAI) { const k = tau / CAI; colocar(chuva, i, V(f.x + f.dx * (1 - k), lerp(9 + f.h, 0.07, k * k), f.z), tau * 7, f.ry, tau * 5, 1.0); }
    else { const u = tau - CAI; colocar(chuva, i, V(f.x, 0.07 + 0.22 * Math.abs(Math.sin(Math.PI * u / 0.3)) * Math.exp(-u * 6), f.z), f.rx, f.ry, f.rz, 0.92); }
  }
}
const caidas = (t, ate) => POUSO.reduce((n, f) => n + (t - (-0.8 + f.t0 * (ate + 0.8)) >= CAI ? 1 : 0), 0);

// baldes: um por morador, com o monte de conchas por cima
const CORES_CONCHA = [0xf8c9b4, 0xfbe0c8, 0xf3a98e, 0xfdd7a0].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, flatShading: true }));
function fazerBalde() {
  const g = new THREE.Group(), metal = mat(0x8094a6, { roughness: 0.5, metalness: 0.25, side: THREE.DoubleSide });
  malha(new THREE.CylinderGeometry(0.3, 0.22, 0.38, 14, 1, true), metal, 0, 0.19, 0, g);
  malha(cil(0.22, 0.22, 0.03, 14), metal, 0, 0.015, 0, g);
  malha(new THREE.TorusGeometry(0.3, 0.024, 6, 18), mat(0x5d6e7d), 0, 0.38, 0, g).rotation.x = Math.PI / 2;
  malha(new THREE.TorusGeometry(0.29, 0.015, 5, 14, Math.PI), mat(0x4a5560), 0, 0.38, 0, g);
  const monte = new THREE.Group(); g.add(monte);
  for (let i = 0; i < 16; i++) { const a = i * 2.4, r = 0.2 * Math.sqrt((i + 0.5) / 16); const c = malha(geoConcha, CORES_CONCHA[i % 4], Math.cos(a) * r, 0.38 + 0.14 * (1 - r / 0.2) + hash(i) * 0.03, Math.sin(a) * r, monte); c.rotation.set((hash(i + 5) - 0.5) * 1.2, a, (hash(i + 9) - 0.5) * 1.2); c.scale.setScalar(0.72); }
  g.userData.monte = monte; cena.add(g); return g;
}
const BALDES = Object.fromEntries(ORDEM.map((q) => [q, fazerBalde()]));
function levar(q, lado, t, s = 1) { // o balde pendurado na mão
  const b = BALDES[q], m = mao(ELENCO[q], lado); b.visible = true; b.scale.setScalar(s);
  b.position.set(m.x, Math.max(0, m.y - 0.66 * s), m.z + 0.04); b.rotation.set(0, 0, Math.sin(t * 9 + FASE[q]) * 0.07);
}
function noChao(q, x, z, s = 1, cheio = 1) { const b = BALDES[q]; b.visible = true; b.scale.setScalar(s); b.position.set(x, 0, z); b.userData.monte.visible = cheio > 0.03; b.userData.monte.scale.set(1, Math.max(0.05, cheio), 1); b.userData.monte.position.y = -0.3 * (1 - cheio); }

const FORM = { P: [3.7, 4.0], S: [1.8, 2.3], C: [5.6, 2.3], L: [2.75, -0.2], K: [4.65, -0.2] };
const PLACAS = [{ x: 1.1, cx: 1.75, titulo: "SAPATO", para: 500, em: M.quinhentas }, { x: -3.6, cx: -3.4, titulo: "LENHA", para: 800, em: M.oitocentas }, { x: 6.2, cx: 6.2, titulo: "PEIXE", para: 1000, em: M.mil4 }];

function pose(t) {
  peE.visible = true; novoE.visible = novoD.visible = false; crateSandalias.visible = true; parSand.visible = true; panela.visible = false;
  sobrSap.forEach((s) => { s.rotation.z = 0; });
  for (const b of Object.values(BALDES)) { b.visible = false; b.rotation.set(0, 0, 0); b.userData.monte.visible = true; b.userData.monte.scale.set(1, 1, 1); b.userData.monte.position.y = 0; }
  const tarde = t >= S5 ? 1 : 0; sol.color.setHex(tarde ? 0xffb777 : 0xffe4b8); sol.intensity = tarde ? 2.1 : 2.4;
  if (t < C1) cenaChuva(t); else { chover(999, 1); if (t < S2) cenaManha(t); else if (t < C2) cenaEnche(t); else if (t < S3) cenaCorre(t); else if (t < C3) cenaSapateiro(t); else if (t < S4) cenaAreia(t); else if (t < C4b) cenaPlaca(t, 0); else if (t < C4c) cenaPlaca(t, 1); else if (t < S5) cenaPlaca(t, 2); else if (t < C5) cenaFimDoDia(t); else if (t < S6) cenaPeixes(t); else cenaPergunta(t); }
  chuva.instanceMatrix.needsUpdate = true;
}
function cenaChuva(t) { // chovem conchas; os cinco olham para cima e pulam
  chover(t, C1 - 0.95);
  ORDEM.forEach((q, k) => {
    const [x, z] = FORM[q], pulo = M.todo + k * 0.09, festa = suave((t - pulo) / 0.2), a = lugar(q, x, z, 0);
    anima(q, [[-5, "idle"], [pulo, "jump"]], t);
    a.g.position.y = festa * Math.abs(Math.sin((t - pulo) * 6.2)) * 0.4; a.g.updateMatrixWorld(true);
    a.osso.head.rotation.x -= 0.32 * (1 - 0.6 * festa);
    for (const [lado, sx] of [["arm-right", -1], ["arm-left", 1]]) apontar(a, lado, frente(a, sx * 0.9, 2.5, 0.4), 0.5 + 0.45 * festa);
  });
  ELENCO.P.face({ surpreso: 0.8, abre: 0.5 + 0.2 * suave((t - M.todo) / 0.3) });
  ELENCO.L.face({ surpreso: 0.7, abre: 0.5 }); ELENCO.C.face({ abre: 0.6 }); ELENCO.K.face({ abre: 0.6 });
}
function cenaManha(t) { // manhã clara: o Pescador olha uma concha na mão, a ilha coberta delas
  const P = lugar("P", 0.4, 1.6, 0.1); anima("P", [[0, "idle"]], t); P.g.updateMatrixWorld(true);
  const k = suave((t - C1) / 0.5);
  apontar(P, "arm-right", frente(P, -0.3, 1.2, 0.75), 0.9);
  P.osso.head.rotation.x += 0.22; P.osso.head.rotation.y -= 0.18; P.osso.head.rotation.z += 0.1 * k;
  P.face({ duvida: k, triste: 0.35 * k, fecha: piscar(t, 0.4) });
  segurar(P, "arm-right", 0, 1, 1.0);
}
function cenaEnche(t) { // o Pescador enche o balde
  const P = lugar("P", -3.7, 1.3, 0.75); anima("P", Array.from({ length: 6 }, (_, j) => [S2 - 0.2 + j * 0.62, "pick-up"]), t); P.g.updateMatrixWorld(true);
  P.face({ abre: 0.35, surpreso: 0.3 });
  const enche = lim((t - S2) / (C2 - S2 - 0.15)); noChao("P", -2.7, 2.15, 1.1, enche);
  const boca = V(-2.7, 0.62, 2.15);
  for (let j = 0; j < 16; j++) {
    const t0 = S2 + j * (C2 - S2 - 0.35) / 16, u = (t - t0) / 0.3; if (u <= 0 || u >= 1) continue;
    const a = j * 2.1, de = V(-2.7 + Math.cos(a) * 1.15, 0.1, 2.15 + Math.sin(a) * 0.8);
    colocar(moedas, j, voo(de, boca, suave(u), 0.7), u * 6, a, u * 4, 1.0);
  }
}
function cenaCorre(t) { // corre até a banca do Sapateiro
  const u = lim((t - C2) / (CHEGA - C2)), x = lerp(-3.9, 0.45, 1 - (1 - u) ** 2), chegou = u >= 1;
  const P = lugar("P", x, 0.9, chegou ? 1.25 : Math.PI / 2); anima("P", [[C2 - 5, "sprint"], [CHEGA, "idle"]], t); P.g.updateMatrixWorld(true);
  const oferece = suave((t - CHEGA) / 0.3);
  apontar(P, "arm-right", frente(P, -0.3, 1.15, 0.8), 0.85 * oferece);
  P.face({ abre: 0.45, surpreso: 0.2, fecha: piscar(t, 0.4) });
  levar("P", "arm-right", t, 1.1);
  parado("S", 3.0, 0.3, -1.0, t); noChao("S", 3.75, 1.0, 1.1);
}
function cenaSapateiro(t) { // o Sapateiro aponta o próprio balde e nega
  const P = lugar("P", 0.45, 0.9, 1.25); anima("P", [[0, "idle"]], t); P.g.updateMatrixWorld(true); P.face({ surpreso: 0.5, fecha: piscar(t, 0.4) }); levar("P", "arm-right", t, 1.1);
  const Sp = lugar("S", 3.0, 0.3, -0.35); anima("S", [[S3 - 5, "idle"], [M.porque - 0.1, "emote-no"]], t); Sp.g.updateMatrixWorld(true);
  noChao("S", 2.2, 1.0, 1.15);
  const aponta = janela(t, M.tambem - 0.15, M.porque - 0.2, 0.3);
  apontar(Sp, "arm-right", V(2.2, 0.6, 1.0), 0.9 * aponta);
  Sp.osso.head.rotation.y += -0.3 * aponta;
  const bravo = suave((t - M.porque + 0.2) / 0.3); sobrSap.forEach((s, i) => { s.rotation.z = (i ? 1 : -1) * 0.42 * bravo; });
}
function cenaAreia(t) { // dez conchas jogadas na areia
  const P = lugar("P", 0.45, 0.9, 1.25); anima("P", [[0, "idle"]], t); levar("P", "arm-right", t, 1.1);
  parado("S", 3.0, 0.3, -0.35, t); noChao("S", 2.2, 1.0, 1.15);
}
function cenaPlaca(t, n) { // a placa do preço dispara
  const { x, titulo, para, em } = PLACAS[n], k = lim((t - (em - 0.12)) / 0.32);
  placa.visible = true; placa.position.set(x, 0, n === 0 ? 0.3 : -0.9);
  placaTexto(titulo, mi(k <= 0 ? 10 : Math.round(lerp(10, para, k * k))), "conchas", k > 0 ? "#c2301f" : "#2b1c12");
  const d = t - em, e = d > 0 ? 1 + 0.22 * Math.exp(-d * 5) : 1, treme = k > 0 && k < 1 ? Math.sin(t * 70) * 0.04 : 0;
  tabua.scale.set(e, e, 1); tabua.rotation.z = treme;
  if (n === 0) {
    const Sp = parado("S", 2.75, 0.7, -0.25, t); bracos(Sp, 0.28, 1.05, 0.5, 0.75); noChao("S", 1.0, 1.4, 1.1);
  } else if (n === 1) {
    const Le = parado("L", -2.95, 0.55, -0.15, t); bracos(Le, 0.28, 1.05, 0.5, 0.75); Le.face({ bravo: 0.7, fecha: piscar(t, 2) }); noChao("L", -4.3, 1.0, 1.1);
    toras.forEach((o, i) => { o.visible = true; o.position.set(-4.25 + (i === 2 ? 0 : (i - 0.5) * 0.12), 0.05 + (i === 2 ? 0.08 : 0), 0.1); o.rotation.set(0, 0.3, Math.PI / 2); o.scale.setScalar(1.6); });
  } else {
    mesa.visible = true; mesa.position.set(6.2, 0, 1.0); cesto.visible = true; cesto.position.set(6.2, 0.92, 1.0); cesto.scale.setScalar(0.9); encherCesto(() => -9, t, null);
    [4.75, 7.65].forEach((px, j) => { // conchas jogadas para o alto, de fora do quadro
      for (let i = 0; i < 10; i++) { const u = (t * 1.3 + i * 0.37 + j * 0.2) % 1; colocar(moedas, j * 10 + i, V(px + (j ? -1 : 1) * hash(i + j * 20) * 1.3 * u, 0.6 + 6.4 * u - 6.8 * u * u, 2.2 + (hash(i + 50) - 0.5) * 0.8 * u), u * 9, i, u * 7, 1.1); }
    });
  }
}
function cenaFimDoDia(t) { // todos com um balde cheio, cabisbaixos
  ORDEM.forEach((q) => {
    const [x, z] = FORM[q], a = lugar(q, x, z, 0); anima(q, [[0, "idle"]], t); a.g.updateMatrixWorld(true);
    a.osso.head.rotation.x += 0.08; levar(q, q === "S" || q === "L" ? "arm-left" : "arm-right", t, 1.05);
  });
  ELENCO.P.face({ triste: 1, fecha: piscar(t, 0.4) }); ELENCO.L.face({ triste: 0.9, fecha: piscar(t, 2) }); ELENCO.C.face({}); ELENCO.K.face({});
}
function cenaPeixes(t) { // os mesmos dez peixes, cercados de conchas
  mesa.visible = true; mesa.position.set(6.2, 0, 1.0); cesto.visible = true; cesto.position.set(6.2, 0.92, 1.0); cesto.scale.setScalar(0.9); encherCesto(() => -9, t, null);
  for (let i = 0; i < 100; i++) { const v = alvoPilha[i % 50], lado = i < 50 ? -1 : 1; colocar(pilha, i, V(6.2 + lado * 0.8 + v.p.x * 1.15, 0.06 + (v.p.y - 0.93) * 2.2, 2.5 + v.p.z * 1.2), v.rx, v.ry + lado, v.rz, 1.5); }
  noChao("P", 5.0, 1.0, 1.1); noChao("C", 7.4, 1.0, 1.1); BALDES.P.position.y = BALDES.C.position.y = 0.92;
}
function cenaPergunta(t) { // a pergunta: o Pescador entre a concha e o balde
  const P = lugar("P", 0.4, 1.6, 0.1); anima("P", [[0, "idle"]], t); P.g.updateMatrixWorld(true);
  const sobe = suave((t - M.voce + 0.2) / 0.35), ou = suave((t - M.ou + 0.1) / 0.3);
  apontar(P, "arm-left", frente(P, 0.75, 1.25 + 0.1 * ou, 0.6), 0.85 * sobe);
  P.osso.head.rotation.z += 0.12 * ou - 0.06 * sobe; P.osso.torso.rotation.z += Math.sin(t * 2.4) * 0.02;
  P.face({ duvida: Math.max(sobe, ou), abre: 0.15 * ou, fecha: piscar(t, 0.4) });
  segurar(P, "arm-left", 0, 1, 1.0); levar("P", "arm-right", t, 1.15);
}

function enquadrar(t) {
  const q = (a, b) => suave((t - a) / (b - a)), vai = (a, b, k) => mist(a, b, k);
  if (t < C1) camera(vai([3.7, 12.0, 17.6], [3.7, 11.0, 15.8], q(0, C1)), [3.7, 1.6, 2.7], 40);
  else if (t < S2) camera(vai([1.0, 2.2, 10.8], [0.9, 2.05, 9.6], q(C1, S2)), [0.4, 1.2, 1.6]);
  else if (t < C2) camera(vai([-3.2, 2.5, 10.8], [-3.3, 2.2, 9.8], q(S2, C2)), [-3.35, 1.0, 1.7]);
  else if (t < S3) { const k = suave((t - C2) / (CHEGA - C2)), px = lerp(-3.9, 0.45, 1 - (1 - lim((t - C2) / (CHEGA - C2))) ** 2), cx = lerp(px + 0.7, 1.75, k); camera([cx, 2.5, lerp(11.5, 15.4, k)], [cx, 1.3, 0.6]); }
  else if (t < C3) { const k = q(M.tambem - 0.2, M.tambem + 0.25); camera(vai([2.6, 2.3, 10.6], [2.62, 2.05, 8.6], k), [2.62, 1.15, 0.6]); }
  else if (t < S4) camera(vai([-1.5, 3.6, 6.6], [-1.5, 3.0, 6.0], q(C3, S4)), [-1.5, 0, 3.2], 38);
  else if (t < S5) { const n = t < C4b ? 0 : t < C4c ? 1 : 2, x = PLACAS[n].cx, a = [S4, C4b, C4c][n], b = [C4b, C4c, S5][n]; camera(vai([x, 2.6, 11.2], [x, 2.5, 10.2], q(a, b)), [x, 2.0, 0]); }
  else if (t < C5) camera(vai([3.7, 11.4, 16.6], [3.7, 10.8, 15.6], q(S5, C5)), [3.7, 1.2, 2.7], 40);
  else if (t < S6) camera(vai([6.2, 2.9, 10.8], [6.2, 2.3, 9.0], q(C5, S6)), [6.2, 0.95, 1.4]);
  else camera(vai([1.0, 2.2, 10.8], [0.85, 2.1, 9.8], q(S6, T.dur)), [0.4, 1.2, 1.6]);
}

function enfeites(t) {
  if (t < C1) {
    const n = Math.round(caidas(t, C1 - 0.95) / NCH * 100) * 100;
    pilulas([["", "+" + mi(n), "concha", "", pulso(t, M.mil)]]);
    textoGrande("TODO MUNDO RICO?", SX, 350, 54, -0.04, k1(t, M.todo, 0.35));
    return;
  }
  if (t < S2) { etiqueta([SX, 345], "NA MANHÃ SEGUINTE", k1(t, C1 + 0.05), "#ffd23f"); return; }
  if (t < C2) { pilulas([["", "+10.000", "concha"]]); return; }
  if (t < S3) { balao(acima(ELENCO.P, 0.5), "sandalia", k1(t, M.sapato), 105, "10 CONCHAS"); return; }
  if (t < C3) { textoGrande("POR 10 CONCHAS?", SX, 400, 56, -0.04, k1(t, M.dez3 - 0.25, 0.35)); return; }
  if (t < S4) {
    ctx.save(); ctx.translate(SX, 440); ctx.scale(2.3, 2.3); badgeLargo([0, 0], 10, k1(t, C3, 0.25)); ctx.restore();
    { // risco fino sobre o 10, que continua legível
      const k = lim((t - (M.areia - 0.25)) / 0.22);
      if (k > 0) { ctx.save(); ctx.lineCap = "round"; for (const [cor, w] of [["#fff", 15], ["#d9261c", 8]]) { ctx.strokeStyle = cor; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(SX - 128, 478); ctx.lineTo(SX - 128 + 256 * k, 478 - 76 * k); ctx.stroke(); } ctx.restore(); }
      etiqueta([SX, 560], "NÃO VALE MAIS NADA", k1(t, M.areia + 0.05), "#ffd23f");
    }
    return;
  }
  if (t < S5) { const p = PLACAS[t < C4b ? 0 : t < C4c ? 1 : 2]; if (t >= p.em) textoGrande("×" + p.para / 10, 540, 515, 60, 0.06, k1(t, p.em + 0.1, 0.3)); return; }
  if (t < C5) { pilulas([["", "+10.000", "concha", "sobrando"]]); return; }
  if (t < S6) {
    pilulas([["", "+10.000", "concha", "subiu"], ["PEIXES", 10, "peixe", "os mesmos", pulso(t, M.dezp)]]);
    etiqueta([SX, 715], "mais concha, a mesma comida", k1(t, M.imprimir));
    return;
  }
  etiqueta([SX, 335], "SALÁRIO DE TODO MUNDO ×2", k1(t, M.dobrasse - 0.1), "#ffd23f");
  textoGrande("MAIS RICO?", SX, 440, 64, -0.03, k1(t, M.rico6 - 0.3, 0.35));
  textoGrande("OU TUDO MAIS CARO?", SX, 530, 48, 0.02, k1(t, M.ou, 0.35));
}

// eventos de som, nos tempos da imagem: [t, efeito do SFX Kit, ganho em dB, corte opcional]
{
  const ev = [], som = (t, nome, db = -14, fim = null) => ev.push([+Math.max(0, t).toFixed(3), nome, db, fim]);
  for (let i = 0; i < 4; i++) som(0.03 + i * (C1 - 0.6) / 4, "money-coins-pour", -11 - i);
  som(M.todo, "pop-large-in", -15); som(C1 - 0.3, "whoosh-fast-soft", -12); som(C1, "impact-deep-soft", -10);
  for (let j = 0; j < 5; j++) som(S2 + 0.1 + j * (C2 - S2 - 0.4) / 5, "money-coin-drop", -15);
  som(C2 - 0.15, "whoosh-medium-soft", -14); som(M.sapato, "pop-medium-in", -14);
  som(S3 - 0.1, "notification-error-soft", -12); som(M.tambem, "money-coin-stack", -14); som(M.porque, "impact-medium-soft", -14);
  som(C3 - 0.1, "whoosh-fast-soft", -14); som(M.areia - 0.25, "notification-failure-knock", -13);
  PLACAS.forEach((p, n) => { som(p.em - 0.5, "whoosh-fast-soft", -15); som(p.em - 0.12, "data-countup-short", -14); som(p.em + 0.2, "money-register", -13 + n); som(p.em + 0.2, `tone-step-${n + 2}`, -15); });
  som(S5 - 0.2, "reverse-whoosh-medium-soft", -15); som(C5, "impact-deep-soft", -11); som(M.dezp, "pop-medium-in", -15); som(M.comida, "impact-medium-soft", -14);
  som(S6 - 0.1, "whoosh-medium-soft", -15); som(M.rico6 - 0.3, "pop-medium-in", -14); som(M.ou, "pop-medium-in", -14);
  window.eventos = ev;
}
