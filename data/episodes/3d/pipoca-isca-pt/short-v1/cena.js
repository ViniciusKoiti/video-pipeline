// "Pipoca média: é isca?" 9:16 com o elenco adulto do rodizio-adulto-pt. window.frameBlob(f) não usa relógio: tudo sai de t e
// das palavras de tempos-final.json. Partes: motor.js (luz e lente), cenario.js, objetos.js, atuacao.js, planos.js (o que
// acontece e por onde a câmera vê) e, aqui, montagem, texto na tela e sons.
import * as THREE from "three";
import { prepararMotor } from "./motor.js";
import { montarCenario, TAMPO } from "./cenario.js";
import * as O from "./objetos.js";
import { carregar } from "./elenco.js";
import { emprestarClipe } from "./ator.js";
import { ESTILOS } from "./estilos.js";
import { criarElenco } from "./atuacao.js";
import { criarPlanos } from "./planos.js";
import { L, A, FPS, rad, lim, lerp, hash, norm, pulso, entre, voltar, suave, chave } from "./util.js";

async function iniciar() {
  const q = new URLSearchParams(location.search), ESC = Number(q.get("escala") || 1), AM = Number(q.get("amostras") || 24);
  document.fonts.add(await new FontFace("Cena", "url(./fonte.woff2)", { weight: "100 900" }).load());
  const tempos = await (await fetch("./tempos-final.json")).json(), DUR = tempos.total_ms / 1000;
  const IN = (n) => tempos.cenas[n - 1].inicio / 1000;
  const T = (n, palavra, k = 0) => { const a = tempos.cenas[n - 1].palavras.filter((p) => norm(p.text) === norm(palavra)); if (!a[k]) throw new Error(`palavra ${palavra} (${k}) não existe na fala ${n}`); return a[k].start_ms / 1000; };

  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(50, L / A, 0.02, 60);
  const motor = await prepararMotor(scene, ESC, AM), { renderer } = motor;
  const cenario = montarCenario(scene);
  const [atendente, cliente] = await Promise.all(["garcom", "cliente"].map((n) => carregar(n, ESTILOS[n], motor.envOlho)));
  emprestarClipe(atendente, cliente, "Idle_Loop");
  for (const m of atendente.malhas) if (/avental/.test(m.name)) { m.visible = false; m.material.visible = false; }
  scene.add(atendente.obj, cliente.obj);
  const extras = O.vestirAtendente(atendente);
  const P = O.balde("P"), M = O.balde("M"), G = O.balde("G"); M.userData.meiaVolta = new THREE.Quaternion(); scene.add(P, M, G);

  // coisas que só aparecem num plano
  const coisas = { anzol: O.anzol(), ingresso: O.ingresso(), maquina: O.maquininha(), gaveta: O.gaveta() };
  const tMedia = T(2, "média"), tDentro = IN(4);
  coisas.salto = O.chuva(34, (i) => { const lado = i % 2, a = hash(i) * 6.3; return { t: tMedia + 0.02 * hash(i + 4), p: [lado ? 0.36 : -0.30, TAMPO + (lado ? 0.50 : 0.2), 0], v: [Math.cos(a) * (0.3 + 0.5 * hash(i + 1)), 1.6 + 1.3 * hash(i + 2), Math.sin(a) * (0.3 + 0.5 * hash(i + 6))], s: 0.0150 }; });
  coisas.pulo = O.chuva(90, (i) => { const a = i * 2.4, r = 0.03 + 0.13 * hash(i), k = i < 26 ? 0 : 1, fz = Math.sin(a) * (Math.sin(a) > 0 ? 0.25 : 1); /* pula para longe do rosto */ return { t: tDentro - 0.45 + (k ? 0.45 + 1.25 * hash(i + 9) : 0.35 * hash(i + 8)), p: [0.36 + Math.cos(a) * r, 1.19, fz * r], v: [Math.cos(a) * 0.10, 1.9 + 1.3 * hash(i + 2), fz * 0.10], g: 5.5, s: 0.0125 }; });
  const NM = 150, mo = O.moedas(NM), notas = Array.from({ length: 9 }, O.nota), m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), ee = new THREE.Euler(), um = new THREE.Vector3(1, 1, 1);
  scene.add(coisas.anzol, coisas.ingresso, coisas.maquina, coisas.gaveta, coisas.salto, coisas.pulo, mo, ...notas);
  // moedas nas quatro casas do fundo da gaveta e notas caindo; o piso da gaveta fica em GAV_Y
  const GX = -0.0, GY = 0.79, GZ = -0.555;
  coisas.dinheiro = (t, t0) => {
    mo.visible = true; const fim = T(5, "cinema") - 0.1, casa = O.GAV.w / O.GAV.col;
    for (let i = 0; i < NM; i++) {
      const antes = i < 96, cai = antes ? -9 : t0 + ((fim - t0) * (i - 96)) / (NM - 96) - 0.2, c4 = antes ? i % 4 : i % 2 ? 0 : 3; // as que caem vão para as casas de fora, longe do rosto
      const a = i * 2.39996, r = 0.92 * Math.sqrt(antes ? (Math.floor(i / 4) + 0.5) / 24 : hash(i)), x = GX - O.GAV.w / 2 + casa * (c4 + 0.5) + Math.cos(a) * r * 0.034, z = GZ - 0.152 + Math.sin(a) * r * 0.078;
      const k = t - cai, base = GY + O.GAV.monte * Math.sqrt(1 - r * r * 0.9) + (antes ? 0.002 : 0.007), y = Math.max(base, 1.75 - 0.4 * k - 4.9 * k * k), voa = y > base;
      m4.compose(new THREE.Vector3(x, k < 0 ? -9 : y, z), qq.setFromEuler(voa ? ee.set(k * 11 + i, k * 5, k * 8) : ee.set((hash(i + 2) - 0.5) * 0.8, i, (hash(i + 3) - 0.5) * 0.8)), um); mo.setMatrixAt(i, m4);
    }
    mo.instanceMatrix.needsUpdate = true;
    notas.forEach((n, i) => { const k = t - (t0 + 0.05 + (fim - t0) * (i / 9)), c4 = i % 2 ? 0 : 3; const y = 1.62 - 0.60 * k, pousa = GY + 0.085; n.visible = k > 0 && y > pousa; n.position.set(GX - O.GAV.w / 2 + casa * (c4 + 0.5) + 0.03 * Math.sin(k * 6 + i), Math.max(pousa, y), GZ + 0.02 + 0.05 * (hash(i + 4) - 0.5)); n.rotation.set(-1.3 + 0.5 * Math.sin(k * 7 + i), 0.3 * Math.sin(k * 5), 1.57 + 0.5 * Math.sin(k * 4 + i)); });
  };

  const el = criarElenco({ cliente, atendente, extras, DUR });
  const { lista: PLANOS, m: MK } = criarPlanos({ T, IN, DUR, el, cliente, atendente, P, M, G, coisas, cenario });
  const doPlano = (t) => { let i = 0; while (i + 1 < PLANOS.length && t >= PLANOS[i + 1].t0 - 1e-6) i++; return i; };
  const encenar = (t) => {
    const i = doPlano(t), pl = PLANOS[i], de = pl.t0, ate = PLANOS[i + 1]?.t0 ?? DUR;
    for (const b of [P, M, G, mo, ...notas, ...["anzol", "ingresso", "maquina", "gaveta", "salto", "pulo"].map((n) => coisas[n]), cenario.tela]) b.visible = false;
    G.monte.visible = true; cenario.letreiro.visible = true; cenario.balcao.visible = true; el.esconder(cliente); el.esconder(atendente);
    pl.cena(t, entre(t, de, ate));
    const poseDe = (dq) => { const tt = Math.min(Math.max(t + dq / FPS, de), ate - 1e-4); return { cima: pl.cima, ...pl.cam(entre(tt, de, ate), tt) }; };
    motor.ceu.rotation.y = rad(pl.ceu === "tela" ? Number(q.get("ceu2") ?? 0) : Number(q.get("ceu") ?? 180));
    motor.mirar(new THREE.Vector3(...poseDe(0).alvo), pl.luz, pl.raio);
    motor.aplicar(camera, poseDe(0)); return { pl, i, poseDe };
  };

  // -------------------------------------------------------------------------------------------- texto na tela
  const tela = document.createElement("canvas"); tela.width = Math.round(L * ESC); tela.height = Math.round(A * ESC); document.body.appendChild(tela);
  const c = tela.getContext("2d"), TINTA = "#2a0d0a";
  const em = (x, y, k, giro, f) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(Math.max(0.001, k), Math.max(0.001, k)); f(); c.restore(); };
  const ret = (w, h, r, cor, borda, lw) => { c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, r); c.fillStyle = cor; c.fill(); if (lw) { c.lineWidth = lw; c.strokeStyle = borda; c.stroke(); } };
  const escrever = (txt, x, y, px, cor, contorno = TINTA, lw = 0, peso = 900) => { c.font = `${peso} ${px}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round"; if (lw) { c.lineWidth = lw; c.strokeStyle = contorno; c.strokeText(txt, x, y); } c.fillStyle = cor; c.fillText(txt, x, y); };
  const surge = (t, t0, d = 0.22) => voltar(lim((t - t0) / d));
  // etiqueta de preço: placa creme com o número vermelho; "claro" inverte
  const preco = (t, t0, x, y, txt, px = 130, giro = -4, claro = false) => { if (t < t0) return; em(x, y, surge(t, t0), giro, () => { c.font = `900 ${px}px Cena`; const w = c.measureText(txt).width + px * 0.62; c.shadowColor = "rgba(0,0,0,.45)"; c.shadowBlur = 26; c.shadowOffsetY = 10; ret(w, px * 1.36, px * 0.26, claro ? "#ffd60a" : "#fff6e2", TINTA, px * 0.075); c.shadowColor = "transparent"; escrever(txt, 0, px * 0.05, px, claro ? TINTA : "#c3161c"); }); };
  const grito = (t, t0, x, y, txt, px, cor = "#ffffff", giro = 0) => { if (t >= t0) em(x, y, surge(t, t0), giro, () => escrever(txt, 0, 0, px, cor, TINTA, px * 0.2)); };

  // legenda: preço falado vira algarismo e conta como uma palavra só
  const ALG = [[["vinte", "e", "dois", "reais"], "R$ 22"], [["trinta", "e", "oito"], "R$ 38"], [["trinta", "e", "seis"], "R$ 36"], [["dezesseis", "reais"], "R$ 16"], [["dois", "reais"], "R$ 2"]];
  const blocos = [];
  for (const s of tempos.cenas) {
    const ps = [], w = s.palavras;
    for (let i = 0; i < w.length;) { const a = ALG.find(([seq]) => seq.every((x, j) => w[i + j] && norm(w[i + j].text) === norm(x))); const n = a ? a[0].length : 1, u = w[i + n - 1]; ps.push({ txt: a ? a[1] : w[i].text.replace(/[.,:;!]+$/g, "").toUpperCase(), a: w[i].start_ms / 1000, b: u.end_ms / 1000, pausa: /[.,:;?!]$/.test(u.text) }); i += n; }
    let atual = []; ps.forEach((p, i) => { atual.push(p); if (atual.length === 3 || p.pausa || i === ps.length - 1) { blocos.push(atual); atual = []; } });
  }
  const legenda = (t, y) => {
    let i = -1; while (i + 1 < blocos.length && t >= blocos[i + 1][0].a - 0.02) i++;
    if (i < 0) i = 0; const b = blocos[i]; if (b[0].txt === "ISCA") return; // já está no texto grande
    if (t > b.at(-1).b + 0.30 || PLANOS.some((p) => p.t0 >= b.at(-1).b - 0.12 && t >= p.t0)) return; // não passa para o plano seguinte
    let px = 98; const medir = () => { c.font = `900 ${px}px Cena`; const e = c.measureText(" ").width; return b.map((p) => c.measureText(p.txt).width).reduce((s, w) => s + w + e, -e); };
    let total = medir(); if (total > 820) { px = Math.floor((px * 820) / total); total = medir(); }
    const atual = Math.max(0, b.filter((p) => t >= p.a - 0.02).length - 1);
    em(500, y, 0.92 + 0.08 * surge(t, b[0].a - 0.02, 0.12), 0, () => { let x = -total / 2; medir(); const e = c.measureText(" ").width; c.textAlign = "left"; c.textBaseline = "middle"; c.lineJoin = "round"; b.forEach((p, k) => { c.lineWidth = px * 0.24; c.strokeStyle = TINTA; c.strokeText(p.txt, x, 0); c.fillStyle = k === atual ? "#ffd60a" : "#ffffff"; c.fillText(p.txt, x, 0); x += c.measureText(p.txt).width + e; }); });
  };
  const rodape = () => em(742, 320, 1, 0, () => { c.font = "800 34px Cena"; const w = c.measureText("PREÇOS DE EXEMPLO").width + 44; ret(w, 52, 14, "rgba(30,8,6,.78)", "", 0); escrever("PREÇOS DE EXEMPLO", 0, 2, 34, "#ffe9c2", TINTA, 0, 800); });

  // medidor sem número: entra com "Do ingresso", quase não anda com o filme e enche com o balcão
  const NIVEL = [[MK.no, 0.06], [MK.no + 0.25, 0.10], [MK.maior, 0.30], [MK.cinema, 0.80], [MK.cinema + 0.3, 0.88], [DUR, 0.88]];
  const medidor = (t) => {
    const t0 = MK.no - 0.07, t1 = IN(6) - 0.10; // só na gaveta: sai no corte, com o fim de "fica com o cinema"
    if (t < t0 || t >= t1) return;
    const v = chave(t, NIVEL), bate = pulso(t, MK.cinema, 0.35);
    em(500, 446, surge(t, t0, 0.18) * (1 + 0.05 * bate), 0, () => { ret(820, 150, 30, "#7d1013", TINTA, 10); ret(790, 122, 20, "#4a090b", "#e2ab45", 5); escrever("CAIXA DO BALCÃO", 0, -28, 46, "#ffe4a8"); c.save(); c.translate(0, 26); ret(730, 44, 14, "#240505", "#e2ab45", 3); c.beginPath(); c.roundRect(-361, -18, 722, 36, 11); c.clip(); const g = c.createLinearGradient(-361, 0, 361, 0); g.addColorStop(0, "#e89a1c"); g.addColorStop(1, "#ffdf4d"); c.fillStyle = g; c.fillRect(-361, -18, 722 * v, 36); c.fillStyle = "rgba(255,255,255,.35)"; c.fillRect(-361, -18, 722 * v, 11); c.restore(); });
  };
  const hud = (t, { id, leg = 1350 }) => {
    if (id === "balcao") preco(t, T(1, "vinte") - 0.02, 270, 840, "R$ 22", 140, -6);
    if (id === "predio") preco(t, MK.trinta1 - 0.02, 735, 640, "R$ 38", 150, 4);
    if (id === "olhosCliente") { grito(t, MK.qual, 500, 450, "QUAL VOCÊ", 112, "#ffffff", -2); grito(t, MK.leva, 500, 570, "LEVA?", 128, "#ffd60a", -2); }
    if (id === "olhosMedia") preco(t, T(2, "trinta") - 0.02, 500, 470, "R$ 36", 150, -3);
    if (id === "lateral") preco(t, T(2, "dois") - 0.02, 330, 480, "+ R$ 2", 140, 3, true);
    if (id === "anzol") grito(t, MK.isca - 0.02, 690, 480, "ISCA", 180, "#ffd60a", -5);
    if (id === "ingresso") grito(t, MK.filme, 500, 480, "FILME", 150, "#ffffff", 0);
    if (id === "maquininha") preco(t, MK.dez + 0.02, 300, 930, "+ R$ 16", 112, -5, true);
    medidor(t); if (id !== "olhosCliente") legenda(t, leg); rodape(); // ali a pergunta grande já é a legenda
  };
  const vinheta = () => { const v = c.createRadialGradient(L / 2, A / 2, 620, L / 2, A / 2, 1260); v.addColorStop(0, "rgba(40,6,2,0)"); v.addColorStop(1, "rgba(34,5,2,.34)"); c.fillStyle = v; c.fillRect(0, 0, L, A); };

  window.frameBlob = async (f) => {
    const t = f / FPS, { pl, poseDe } = encenar(t);
    motor.desenhar(camera, poseDe);
    c.setTransform(ESC, 0, 0, ESC, 0, 0); c.drawImage(renderer.domElement, 0, 0, L, A);
    vinheta(); if (q.get("hud") !== "0") hud(t, pl);
    return new Promise((r) => tela.toBlob(r, "image/jpeg", 0.95));
  };

  // -------------------------------------------------------------------------------------------- medidas sem desenhar
  const g1 = (x) => +((x * 180) / Math.PI).toFixed(2), v3 = (o) => o.toArray().map((x) => +x.toFixed(4));
  window.medir = (f) => {
    const { i } = encenar(f / FPS), r = { plano: i, camera: v3(camera.position) };
    for (const [n, a] of [["atendente", atendente], ["cliente", cliente]]) if (a.obj.visible) {
      for (const o of ["Head", "LeftHand", "RightHand", "LeftForeArm", "RightForeArm", "LeftHandMiddle3", "RightHandMiddle3", "Spine2"]) r[`${n}.${o}`] = v3(a.ponto(o));
      const qh = a.ossos.Head.getWorldQuaternion(new THREE.Quaternion()), fr = a.frenteCab.clone().applyQuaternion(qh); r[`${n}.cabeca`] = [g1(Math.atan2(fr.x, fr.z)), g1(Math.asin(lim(fr.y, -1, 1)))];
    }
    return r;
  };

  // -------------------------------------------------------------------------------------------- sons: [instante do impacto, arquivo, dB]
  const ev = [], som = (t, nome, db) => ev.push([+t.toFixed(3), nome, db]);
  const corte = (id) => PLANOS.find((p) => p.id === id).t0;
  som(0.03, "impacts/impact-heavy-firm", -11); som(T(1, "vinte"), "pops/pop-large-in", -11);
  som(MK.gig + 0.12, "whooshes/whoosh-medium-hard", -13); som(MK.gig + 0.42, "impacts/impact-deep-firm", -13); som(MK.trinta1, "pops/pop-large-in", -11);
  som(corte("olhosCliente"), "swishes-and-zips/swish-medium", -15); som(MK.qual + 0.45, "impacts/impact-medium-soft", -17); som(MK.leva, "pops/pop-medium-in", -13);
  som(corte("pino") + 0.12, "whooshes/whoosh-slow-medium", -13); som(MK.media2 + 0.02, "impacts/impact-heavy-firm", -10); for (let i = 0; i < 5; i++) som(MK.media2 + 0.12 + i * 0.07, "pops/pop-small-bubble", -19);
  som(T(2, "trinta"), "pops/pop-large-in", -12); som(MK.seis - 0.14, "whooshes/whoosh-fast-hard", -14);
  som(corte("lateral"), "swishes-and-zips/swish-soft", -16); som(T(2, "dois"), "pops/pop-medium-in", -13); som(corte("tentado") + 0.02, "swishes-and-zips/swish-soft", -15);
  som(MK.tent - 0.05, "reverse-whooshes/reverse-whoosh-medium-soft", -14); som(MK.uma + 0.30, "foley/foley-fabric-slide", -14);
  som(MK.como + 0.02, "swishes-and-zips/swish-hard", -14); som(MK.isca, "tones/tone-ding-low", -13);
  som(corte("dentroDoBalde") + 0.05, "whooshes/whoosh-fast-soft", -15); for (let i = 0; i < 11; i++) som(corte("dentroDoBalde") + 0.10 + i * 0.13, "pops/pop-small-bubble", -17);
  som(MK.doo, "foley/foley-paper-touch", -14); som(MK.metade + 0.03, "everyday-props/props-tape", -11); som(MK.metade + 0.45, "whooshes/whoosh-slow-medium", -15); som(MK.filme + 0.12, "shimmers/shimmer-short-soft", -16);
  som(corte("gaveta") + 0.05, "money/money-register", -12); som(MK.no + 0.35, "money/money-coins-pour", -14); som(MK.maior + 0.25, "money/money-coins-pour", -14); som(MK.cinema, "money/money-coin-stack", -15);
  som(MK.media5 + 0.05, "foley/foley-wood-slide", -13); som(MK.media5 + 0.68, "impacts/impact-medium-soft", -14); som(MK.peq5, "pops/pop-small-in", -16); som(MK.gig5, "pops/pop-small-in", -16);
  som(corte("maquininha") + 0.03, "swishes-and-zips/swish-medium", -15); som(MK.dez - 0.02, "money/money-card-tap", -10); som(MK.dez + 0.08, "impacts/impact-deep-soft", -14);
  som(corte("giro") + 0.02, "whooshes/whoosh-fast-medium", -14); som(MK.escolhe + 0.1, "whooshes/whoosh-slow-soft", -15); som(MK.antes + 0.25, "whooshes/whoosh-medium-soft", -16);
  const gl = renderer.getContext(), dbg = gl.getExtension("WEBGL_debug_renderer_info");
  window.placa = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : "?"; window.eventos = ev; window.cortes = PLANOS.map((p) => [p.id, +p.t0.toFixed(3)]); window.total = Math.ceil(DUR * FPS);
  window.pronto = true;
}
iniciar().catch((e) => { console.error(e); window.erro = String(e.stack || e); });
