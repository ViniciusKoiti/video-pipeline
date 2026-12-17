// "Por que o garçom NUNCA traz a picanha primeiro no rodízio?" com elenco adulto no lugar do boneco Kenney. A voz, os
// tempos, os cortes, a legenda, os selos, o medidor e os efeitos são os do rodizio-loop-pt (v2); mudam elenco, objetos,
// cenário, luz, câmera e atuação. window.renderFrame(f) não usa relógio. Base: ../../rodizio-loop-pt/short-v1/cena.js.
import * as THREE from "three";
import { prepararLuz, pintarFundo } from "./luz.js";
import { carregar } from "./elenco.js";
import { ESTILOS } from "./estilos.js";
import { montarPalco, TOPO, BEBIDA, DOCE, MESAS_ALTO } from "./palco.js";
import { criarAtuacao } from "./atuacao.js";
import { L, A, FPS, rad, lim, lerp, hash, norm, pulso, entre, voltar, suave3 as suave } from "./util.js";

async function iniciar() {
  const ESC = Number(new URLSearchParams(location.search).get("escala") || 1);
  const fonte = new FontFace("Cena", "url(./fonte.woff2)", { weight: "100 900" });
  document.fonts.add(await fonte.load());
  const tempos = await (await fetch("./tempos-final.json")).json();
  const DUR = tempos.total_ms / 1000;
  const IN = (n) => tempos.cenas[n - 1].inicio / 1000;
  const T = (n, palavra, k = 0) => {
    const achadas = tempos.cenas[n - 1].palavras.filter((p) => norm(p.text) === norm(palavra));
    if (!achadas[k]) throw new Error(`palavra ${palavra} (${k}) não existe na cena ${n}`);
    return achadas[k].start_ms / 1000;
  };

  // marcos do roteiro
  const tNunca = T(1, "NUNCA"), tPicanha1 = T(1, "picanha"), tPrimeiro1 = T(1, "primeiro");
  const tLiberasse = T(2, "liberasse"), tNobre2 = T(2, "nobre"), tLucro2 = T(2, "lucro"), tZerava = T(2, "zerava"), tMinutos = T(2, "minutos");
  const tEng = T(3, "engenharia"), tPrimeiro3 = T(3, "primeiro"), tBaratos = T(3, "baratos"), tEncher = T(3, "encher"), tPrato = T(3, "prato");
  const tPicanha4 = T(4, "picanha"), tChega = T(4, "chega"), tEspaco = T(4, "espaço"), tMenos = T(4, "menos");
  const tFora = T(5, "fora"), tBebida = T(5, "bebida"), tSobremesa = T(5, "sobremesa"), tFecham = T(5, "fecham"), tFolga = T(5, "folga");
  const tPreco6 = T(6, "preço"), tApetite = T(6, "apetite");

  const w0 = tPrimeiro3 - 0.1, w1 = tEncher - 0.1; // janela da vista de cima
  const PARADAS = [lerp(w0, w1, 0.36), lerp(w0, w1, 0.76)];
  const SERVE = PARADAS.flatMap((x) => [x, x + 0.15]);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, L / A, 0.05, 80);
  const luz = await prepararLuz(scene, ESC), { renderer } = luz;
  const M = { IN2: IN(2), IN3: IN(3), IN4: IN(4), IN5: IN(5), IN6: IN(6), w0, w1, SERVE, fim: DUR + 1, sai4: tChega + 1.5, tVolta: IN(6),
    tNunca, tPicanha1, tLiberasse, tNobre2, tLucro2, tZerava, tMinutos, tEng, tPrato, tChega, tEspaco, tMenos, tFora, tBebida, tSobremesa, tFecham, tFolga, tApetite, tFixo6: T(6, "fixo") };
  const palco = await montarPalco(scene, M);
  const [garcom, cliente, moca, senhor, morena] = await Promise.all(["garcom", "cliente", "moca", "senhor", "morena"].map((n) => carregar(n, ESTILOS[n], luz.envOlho)));
  for (const a of [garcom, cliente, moca, senhor, morena]) scene.add(a.obj);
  const ato = criarAtuacao({ cliente, garcom, palco, M, DUR });
  const figurantes = [[moca, "Sitting_Talking_Loop", 0], [senhor, "Sitting_Idle_Loop", 1], [morena, "Sitting_Talking_Loop", 2]].map(([a, clipe, i]) => { a.base({ [clipe]: [1, 0] }); return { a, clipe, l: palco.lugares[i + 1], q: a.ossos.Hips.getWorldPosition(new THREE.Vector3()), i }; });
  const clienteAlto = palco.lugares[0];

  const tela = document.createElement("canvas"); tela.width = Math.round(L * ESC); tela.height = Math.round(A * ESC); document.body.appendChild(tela);
  const c = tela.getContext("2d");

  // medidor "LUCRO": cheio no quadro 0 (igual ao fim, para o loop), cai no gancho, vazio na f2, sobe até encher na f5
  const NIVEIS = [[0, 0.96], [tNunca, 0.96], [tPrimeiro1 + 0.2, 0.14], [tNobre2, 0.1], [tZerava + 0.2, 0.03], [IN(3), 0.05],
    [tBaratos, 0.25], [tPrato, 0.5], [tChega, 0.6], [tMenos, 0.78], [tBebida, 0.86], [tSobremesa, 0.93], [tFolga, 1.0], [DUR, 1.0]];
  const nivel = (t) => { let i = 0; while (i + 1 < NIVEIS.length - 1 && t >= NIVEIS[i + 1][0]) i++; const [t0, v0] = NIVEIS[i], [t1, v1] = NIVEIS[i + 1]; return lerp(v0, v1, suave(entre(t, t0, t1))); };

  // câmera: cada plano começa num corte; dentro dele, interpola entre duas poses
  const P = (az, el, d, alvo, fov = 30) => ({ az, el, d, alvo, fov });
  const mix = (a, b, k) => P(lerp(a.az, b.az, k), lerp(a.el, b.el, k), lerp(a.d, b.d, k), a.alvo.map((v, n) => lerp(v, b.alvo[n], k)), lerp(a.fov, b.fov, k));
  const segue = (quem, az0, az1, el, d0, d1, y, ox, oz = 0, fov = 30) => (k) => { const p = quem.obj.position; return P(lerp(az0, az1, k), el, lerp(d0, d1, k), [p.x + ox, y, p.z + oz], fov); };
  // os mesmos 16 cortes do v2, nos mesmos tempos
  const PLANOS = [
    [0, P(4, 4, 3.60, [0.21, 1.03, -0.30]), P(1, 4, 3.25, [0.27, 1.05, -0.30])],
    [tPicanha1 - 0.08, segue(garcom, 51, 49, 9, 2.55, 2.32, 1.46, -0.02, 0.02, 37)],
    [IN(2), P(-3, 5, 3.25, [0.25, 1.07, -0.30]), P(2, 6, 2.95, [0.25, 1.08, -0.30])],
    [tLucro2 - 0.1, P(-4, 25, 2.20, [0.04, 1.03, -0.28]), P(0, 28, 2.02, [0.04, 1.02, -0.26])],
    [IN(3), P(-9, 5, 2.7, [0.02, 1.19, -0.45]), P(-3, 5, 2.35, [0.02, 1.17, -0.45])],
    [w0, P(0, 86, 9.9, [0, 0.6, 0.02]), P(0, 84, 9.4, [0, 0.6, 0.02])],
    [w1, P(3, 18, 2.75, [0, 1.15, -0.32]), P(0, 16, 2.60, [0, 1.15, -0.32])],
    [IN(4), P(-6, 4, 3.75, [0.42, 1.20, -0.30]), P(-2, 4, 3.35, [0.31, 1.13, -0.32])],
    [tChega - 0.2, P(6, 21, 2.20, [0.04, 1.05, -0.28]), P(0, 24, 2.05, [0.03, 1.06, -0.27])],
    [tEspaco - 0.25, P(5, 2, 2.15, [0.115, 1.20, -0.45]), P(1, 1, 1.90, [0.135, 1.17, -0.45])],
    [IN(5), P(10, 8, 2.5, [0, 1.13, -0.35]), P(4, 8, 2.25, [0, 1.12, -0.35])],
    [tBebida - 0.32, P(-8, 10, 2.45, [0.09, 1.03, -0.28]), P(-3, 10, 2.32, [0.09, 1.03, -0.28])],
    [tSobremesa - 0.32, P(8, 12, 2.45, [-0.09, 1.02, -0.28]), P(3, 12, 2.32, [-0.09, 1.02, -0.28])],
    [tFecham - 0.1, P(0, 8, 2.80, [0, 1.05, -0.30]), P(0, 8, 2.58, [0, 1.06, -0.30])],
    [IN(6), P(-6, 3, 4.0, [0.31, 1.385, -0.35]), P(-2, 3, 3.85, [0.31, 1.375, -0.35])],
    // abre espaço à direita para o espeto em pé e só volta ao quadro do fim do v1 quando ele desce
    [tApetite - 0.1, (k) => { const p = mix(P(6, 3, 3.95, [0.31, 1.375, -0.35]), P(4, 3, 3.82, [0.31, 1.36, -0.35]), k); p.alvo[0] -= 0.06 * k ** 6; return p; }],
  ];
  const pose = (t) => {
    let i = 0; while (i + 1 < PLANOS.length && t >= PLANOS[i + 1][0]) i++;
    const [de, a, b] = PLANOS[i], ate = PLANOS[i + 1] ? PLANOS[i + 1][0] : DUR, k = suave(entre(t, de, ate));
    return { ...(typeof a === "function" ? a(k) : mix(a, b, k)), i };
  };
  const enquadrar = (p, tremor = 0) => {
    const az = rad(p.az), el = rad(p.el), alvo = new THREE.Vector3(...p.alvo);
    camera.fov = p.fov; camera.updateProjectionMatrix();
    camera.position.set(alvo.x + p.d * Math.cos(el) * Math.sin(az), alvo.y + p.d * Math.sin(el) + tremor, alvo.z + p.d * Math.cos(el) * Math.cos(az));
    camera.lookAt(alvo.x, alvo.y + tremor, alvo.z); camera.updateMatrixWorld(true);
    luz.ceu.rotation.y = rad([3, 6, 8].includes(p.i) ? 0 : luz.giro); // visto de cima, o outro lado do salão tem o chão livre
    luz.mirar(alvo, p.i === 5 ? 3.2 : 1.7);
  };

  // HUD
  const retangulo = (x, y, w, h, r, cor, borda, lw = 8) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, r); c.fillStyle = cor; c.fill(); if (lw > 0) { c.lineWidth = lw; c.strokeStyle = borda; c.stroke(); } };
  const escrever = (txt, x, y, px, cor, contorno = "#2a1404", grossura = 12) => {
    c.font = `900 ${px}px Cena`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
    c.lineWidth = grossura; c.strokeStyle = contorno; if (grossura > 0) c.strokeText(txt, x, y); c.fillStyle = cor; c.fillText(txt, x, y);
  };
  const em = (x, y, k, giro, desenhar) => { c.save(); c.translate(x, y); c.rotate(rad(giro)); c.scale(Math.max(0.001, k), Math.max(0.001, k)); desenhar(); c.restore(); };
  const surge = (t, t0, d = 0.26) => voltar(lim((t - t0) / d));
  const projetar = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x * 0.5 + 0.5) * L, (-p.y * 0.5 + 0.5) * A]; };
  const selo = (x, y, txt, px, cor, corTexto, k, giro = 0) => em(x, y, k, giro, () => {
    c.font = `900 ${px}px Cena`; const w = c.measureText(txt).width + px * 1.0;
    retangulo(0, 0, w, px * 1.55, px * 0.4, cor, "#2a1404", Math.max(6, px * 0.1)); escrever(txt, 0, px * 0.05, px, corTexto, "#000", 0);
  });
  const brilho = (x, y, r, a) => { c.save(); c.translate(x, y); c.fillStyle = `rgba(255,248,200,${a})`; c.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.18 : r, g = (i / 8) * Math.PI * 2; c.lineTo(Math.cos(g) * q, Math.sin(g) * q); } c.closePath(); c.fill(); c.restore(); };

  // legenda em blocos de até 3 palavras, palavra falada em amarelo, dentro da área segura (termina acima de y=1420)
  const blocos = [];
  for (const s of tempos.cenas) {
    let atual = [];
    s.palavras.forEach((p, i) => {
      atual.push(p);
      if (atual.length === 3 || /[.,:;?!]$/.test(p.text) || i === s.palavras.length - 1) { blocos.push({ palavras: atual, fimCena: s.fim }); atual = []; }
    });
  }
  const limpar = (s) => s.replace(/[.,:;!]+$/g, "").toUpperCase();
  const legenda = (t) => {
    let b = null; for (const x of blocos) if (t * 1000 >= x.palavras[0].start_ms) b = x;
    if (!b || t * 1000 >= Math.max(b.palavras[b.palavras.length - 1].end_ms + 250, 0) || t * 1000 >= b.fimCena + 250) return;
    let px = 104; c.font = `900 ${px}px Cena`;
    const textos = b.palavras.map((p) => limpar(p.text)), espaco = c.measureText(" ").width;
    let total = textos.reduce((s, w) => s + c.measureText(w).width, 0) + espaco * (textos.length - 1);
    if (total > 860) { px = Math.floor(px * 860 / total); c.font = `900 ${px}px Cena`; total = textos.reduce((s, w) => s + c.measureText(w).width, 0) + c.measureText(" ").width * (textos.length - 1); }
    const atual = b.palavras.filter((p) => t * 1000 >= p.start_ms).length - 1, pop = 0.9 + 0.1 * surge(t, b.palavras[0].start_ms / 1000, 0.14);
    em(500, 1330, pop, 0, () => {
      let x = -total / 2; c.font = `900 ${px}px Cena`; c.textAlign = "left"; c.textBaseline = "middle"; c.lineJoin = "round";
      textos.forEach((w, i) => { c.lineWidth = px * 0.2; c.strokeStyle = "#2a1404"; c.strokeText(w, x, 0); c.fillStyle = i === atual ? "#ffd60a" : "#ffffff"; c.fillText(w, x, 0); x += c.measureText(w).width + c.measureText(" ").width; });
    });
  };

  // medidor "LUCRO" no alto, sem número e sem faixa de ressalva (a ressalva fica na descrição)
  const medidor = (t) => {
    const v = nivel(t), pisca = t >= tNobre2 && t < IN(3) && Math.floor(t * 7) % 2 === 0;
    const cor = `hsl(${Math.round(6 + 114 * v)}, 82%, ${pisca ? 62 : 46}%)`;
    em(L / 2, 245, 1 + 0.07 * Math.max(pulso(t, tPrimeiro1 + 0.2, 0.4), pulso(t, tZerava, 0.4), pulso(t, tFolga, 0.45)), 0, () => {
      retangulo(0, 0, 990, 170, 30, "#7a4318", pisca ? "#ff3b30" : "#2a1404", 12); retangulo(0, 0, 950, 134, 18, "#3a1c08", "#f3cf92", 5);
      escrever("LUCRO", -352, 0, 60, "#ffe4a8", "#2a1404", 8);
      retangulo(110, 0, 620, 70, 14, "#241006", pisca ? "#ff3b30" : "#f3cf92", 4); if (v > 0.02) retangulo(110 - 310 + (620 * v) / 2, 0, 620 * v - 10, 58, 10, cor, "#000", 0);
      for (let i = 1; i < 5; i++) retangulo(110 - 310 + (620 * i) / 5, 0, 3, 60, 1, "#00000055", "#000", 0);
    });
    if (t >= tFolga && t < IN(6)) for (let i = 0; i < 6; i++) brilho(L / 2 + 110 + (hash(i) - 0.5) * 640, 245 + (hash(i + 4) - 0.5) * 150, 22 + 28 * hash(i + 9), pulso(t, tFolga + hash(i + 2) * 0.5, 0.5));
  };
  const noEspeto = (pivo, alt = 0.30) => { const [x, y] = projetar(...pivo.localToWorld(new THREE.Vector3(0, alt, 0)).toArray()); return [Math.min(750, Math.max(330, x)), Math.min(1150, Math.max(560, y))]; };
  const em3d = (x, y, z, minY = 560) => { const [px, py] = projetar(x, y, z); return [Math.min(770, Math.max(310, px)), Math.min(1150, Math.max(minY, py))]; };

  const hud = (t) => {
    if (t >= tPicanha1 && t < IN(2)) { const [x, y] = noEspeto(palco.espetos.nobre, 0.02); selo(x, y, "PICANHA", 78, "#d6352c", "#ffffff", surge(t, tPicanha1), -4); }
    if (t >= tNobre2 && t < tLucro2 - 0.1) { const [x, y] = noEspeto(palco.espetos.nobre); selo(x, y, "CARNE NOBRE", 72, "#d6352c", "#ffffff", surge(t, tNobre2), 3); }
    if (t >= tEng && t < w0) em(L / 2, 640, surge(t, tEng), -3, () => { retangulo(0, 0, 900, 240, 30, "#1f5a3a", "#f3d27a", 12); escrever("ENGENHARIA", 0, -52, 98, "#ffe9a8", "#000", 0); escrever("DE CARDÁPIO", 0, 54, 98, "#ffffff", "#000", 0); });
    if (t >= w0 && t < w1) {
      if (t < tBaratos) selo(L / 2, 535, "ENGENHARIA DE CARDÁPIO", 50, "#1f5a3a", "#ffe9a8", 1, -2);
      else selo(L / 2, 535, "BARATO PRIMEIRO", 66, "#f0b86a", "#2a1404", surge(t, tBaratos), -2);
      MESAS_ALTO.forEach(([x, z], i) => {
        if (t < SERVE[i]) return;
        const [px, py] = projetar(x - 0.36, TOPO + 0.05, z);
        em(px, py, surge(t, SERVE[i], 0.22), 0, () => { c.beginPath(); c.arc(0, 0, 42, 0, Math.PI * 2); c.fillStyle = "#f0b86a"; c.fill(); c.lineWidth = 6; c.strokeStyle = "#2a1404"; c.stroke(); escrever(String(i + 1), 0, 3, 56, "#2a1404", "#000", 0); });
      });
    }
    if (t >= tPrato && t < IN(4)) selo(L / 2, 620, "CHEIO!", 110, "#ffffff", "#d6352c", surge(t, tPrato), 5);
    if (t >= tPicanha4 && t < tChega - 0.2) { const [x0, y] = noEspeto(palco.espetos.nobre, 0.0), x = Math.max(560, x0); selo(x, y, "PICANHA", 78, "#d6352c", "#ffffff", surge(t, tPicanha4), -4); }
    if (t >= tEspaco && t < IN(5)) selo(L / 2, 600, "SEM ESPAÇO", 96, "#ffffff", "#d6352c", surge(t, tEspaco), -4);
    if (t >= tFora && t < tBebida - 0.32) selo(L / 2, 560, "FORA DO PREÇO FIXO", 72, "#2f9e44", "#ffffff", surge(t, tFora), -3);
    if (t >= tBebida && t < tSobremesa - 0.32) { const [x, y] = em3d(BEBIDA.x, TOPO + 0.42, BEBIDA.z, 520); selo(x, y, "BEBIDA", 80, "#d9b24a", "#2a1404", surge(t, tBebida), -3); }
    if (t >= tSobremesa && t < tFecham - 0.1) { const [x, y] = em3d(DOCE.x, TOPO + 0.18, DOCE.z, 520); selo(x, y, "SOBREMESA", 80, "#f2c9d2", "#2a1404", surge(t, tSobremesa), 3); }
    if (t >= tPreco6) em(L / 2, 600, surge(t, tPreco6), -2, () => escrever("PREÇO FIXO.", 0, 0, 118, "#ffd60a", "#2a1404", 22));
    if (t >= tApetite) em(L / 2, 740, surge(t, tApetite), 2, () => escrever("APETITE NÃO.", 0, 0, 118, "#ffffff", "#2a1404", 22));
    medidor(t); legenda(t);
  };

  const vinheta = (forca) => { const v = c.createRadialGradient(L / 2, A / 2, 560, L / 2, A / 2, 1250); v.addColorStop(0, "rgba(60,20,0,0)"); v.addColorStop(1, `rgba(50,16,0,${forca})`); c.fillStyle = v; c.fillRect(0, 0, L, A); };

  const encenar = (t) => {
    // a câmera que segue o garçom precisa dele no lugar; o olhar precisa da câmera: duas passadas baratas
    ato.atuarGarcom(t, camera);
    const tremor = [[tPrimeiro1 + 0.15, 0.1], [tZerava, 0.1], [tPrato, 0.08], [tBebida, 0.06], [tSobremesa, 0.06]].reduce((s, [q, a]) => s + (t >= q && t < q + 0.3 ? a * (1 - (t - q) / 0.3) : 0), 0) * Math.sin(t * 95) * 0.28;
    const p = pose(t); p.fov *= 1 - 0.1 * (pulso(t, tBebida, 0.3) + pulso(t, tSobremesa, 0.3)); // zoom curto na queda
    enquadrar(p, tremor);
    const cima = p.i === 5;
    ato.atuarCliente(t, camera); ato.atuarGarcom(t, camera); ato.atuarCliente(t, camera);
    palco.atualizar(t);
    for (const { a, clipe, l, q, i } of figurantes) {
      a.obj.visible = cima; if (!cima) continue;
      a.base({ [clipe]: [1, t + i] }); const gira = l.lado < 0 ? 0 : Math.PI; a.obj.rotation.y = gira;
      a.obj.position.set(l.assento.x - (gira ? -q.x : q.x), 0.555 - q.y, l.assento.z - (gira ? -q.z : q.z)); a.tronco({ inclina: 10 + 3 * Math.sin(t * 2 + i) });
    }
    if (cima) { const a = cliente; a.obj.visible = true; a.base({ Sitting_Idle_Loop: [1, t] }); a.obj.position.set(clienteAlto.assento.x, a.obj.position.y, clienteAlto.assento.z); a.tronco({ inclina: 11 }); }
    return cima;
  };
  window.renderFrame = (f) => {
    const t = f / FPS, cima = encenar(t);
    c.setTransform(ESC, 0, 0, ESC, 0, 0);
    if (cima) { c.fillStyle = "#2a1408"; c.fillRect(0, 0, L, A); } else pintarFundo(renderer, luz.fundo, camera, c, 11, ESC);
    renderer.clear(); renderer.render(scene, camera);
    c.setTransform(ESC, 0, 0, ESC, 0, 0); c.drawImage(renderer.domElement, 0, 0, L, A);
    if (new URLSearchParams(location.search).get("hud") !== "0") { vinheta(0.22); hud(t); }
    return tela.toDataURL("image/jpeg", 0.95);
  };
  // medidas para a conferência, sem desenhar: pontos do corpo e do espeto, rotação da cabeça e do olhar e folga entre a
  // carne (ou a ponta do espeto) e os rostos. A folga sai dos vértices já deformados, no espaço (m) e na tela (px).
  const pecasCarne = []; palco.espetos.nobre.traverse((n) => { if (n.isMesh && n.geometry.attributes.position.count > 1000) pecasCarne.push(n); });
  const carasDe = new Map([garcom, cliente].map((a) => {
    const m = a.malhas.find((n) => /cabeca/.test(n.name)), p = m.geometry.attributes.position; let topo = -9; for (let i = 0; i < p.count; i++) topo = Math.max(topo, p.getY(i));
    const ids = []; for (let i = 0; i < p.count; i += 3) if (p.getY(i) > topo - 0.24) ids.push(i); // do queixo para cima, sem o pescoço
    return [a, { m, ids }];
  }));
  const pontosRosto = (a) => { const { m, ids } = carasDe.get(a); m.skeleton.update(); return ids.map((i) => m.getVertexPosition(i, new THREE.Vector3()).applyMatrix4(m.matrixWorld)); };
  const naTela = (p) => { const q = p.clone().project(camera); return [(q.x * 0.5 + 0.5) * L, (-q.y * 0.5 + 0.5) * A]; };
  const folga = (xs, ys) => {
    const a = xs.map(naTela), b = ys.map(naTela); let d3 = 1e9, d2 = 1e9;
    for (let i = 0; i < xs.length; i++) for (let j = 0; j < ys.length; j++) { const q = xs[i].distanceToSquared(ys[j]), x = a[i][0] - b[j][0], y = a[i][1] - b[j][1], w = x * x + y * y; if (q < d3) d3 = q; if (w < d2) d2 = w; }
    return [+Math.sqrt(d3).toFixed(4), Math.round(Math.sqrt(d2))];
  };
  const graus = (x) => +((x * 180) / Math.PI).toFixed(2);
  window.medir = (f, completo = false) => {
    encenar(f / FPS); const v = (o) => o.toArray().map((x) => +x.toFixed(4)), r = { camera: v(camera.position) };
    for (const [n, a] of [["garcom", garcom], ["cliente", cliente]]) if (a.obj.visible) {
      for (const o of ["LeftHandIndex3", "LeftHandMiddle3", "LeftHandPinky3", "LeftHandThumb3", "RightHandIndex3", "RightHandMiddle3", "RightHandPinky3", "RightHandThumb3", "Head", "LeftHand", "RightHand", "LeftForeArm", "RightForeArm", "LeftFoot", "RightFoot", "Hips"]) r[`${n}.${o}`] = v(a.ponto(o));
      // cabeça: [giro, sobe/desce, tomba] no mundo; olhar: o mesmo, somando o que os olhos levam (32° e 26° por peso 1)
      const q = a.ossos.Head.getWorldQuaternion(new THREE.Quaternion()), fr = a.frenteCab.clone().applyQuaternion(q), ci = a.cimaCab.clone().applyQuaternion(q);
      const lado = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), fr).normalize(), giro = Math.atan2(fr.x, fr.z), sobe = Math.asin(fr.y), tomba = Math.asin(Math.max(-1, Math.min(1, ci.dot(lado))));
      const m = carasDe.get(a).m, w = (k) => m.morphTargetInfluences[m.morphTargetDictionary[k]] || 0;
      r[`${n}.cabeca`] = [graus(giro), graus(sobe), graus(tomba)];
      r[`${n}.olhar`] = [graus(giro) + +(32 * (w("eyeLookOutLeft") - w("eyeLookInLeft"))).toFixed(2), graus(sobe) + +(26 * (w("eyeLookUpLeft") - w("eyeLookDownLeft"))).toFixed(2)];
    }
    const e = palco.espetos.nobre;
    if (e.visible) {
      r.cabo = v(e.position); const ponta = e.localToWorld(new THREE.Vector3(0, 0.72, 0)); r.ponta = v(ponta); r.carne = v(e.localToWorld(new THREE.Vector3(0, 0.41, 0)));
      if (completo) {
        const carne = []; for (const m of pecasCarne) { m.updateMatrixWorld(true); const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i += 5) carne.push(new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld)); }
        for (const [n, a] of [["garcom", garcom], ["cliente", cliente]]) if (a.obj.visible) { const cara = pontosRosto(a); r[`folga.${n}.carne`] = folga(carne, cara); r[`folga.${n}.ponta`] = folga([ponta], cara); }
      }
    }
    return r;
  };

  // eventos de som, nos mesmos tempos da imagem: [t, arquivo do SFX Kit, ganho em dB, corte opcional]; nada depois da
  // última palavra: o vídeo corta seco para o quadro 0 (loop)
  const ev = []; const som = (t, nome, db = -12, fim = null) => ev.push([+t.toFixed(3), nome, db, fim === null ? null : +fim.toFixed(3)]);
  som(0.02, "swishes-and-zips/swish-soft", -14); som(tNunca, "pops/pop-medium-in", -14);
  som(tPicanha1, "whooshes/whoosh-medium-soft", -14); som(tPrimeiro1 + 0.15, "shape-changes/transform-deflate", -13);
  som(IN(2) - 0.03, "swipes/swipe-fast-firm", -14);
  for (let i = 0; i < 12; i++) som(tLiberasse + (i * (tMinutos + 0.3 - tLiberasse)) / 12, "foley/foley-wood-touch", -17);
  som(tZerava, "booms-and-bass/boom-hit-soft", -10);
  som(IN(3) - 0.03, "swipes/swipe-fast-firm", -14); som(tEng, "pops/pop-medium-in", -12); som(tEng + 0.05, "shimmers/shimmer-short-soft", -17);
  som(w0, "swishes-and-zips/swish-soft", -14); SERVE.forEach((x) => som(x, "pops/pop-small-bubble", -15));
  for (let i = 0; i < 8; i++) som(w1 + (i * (tPrato + 0.2 - w1)) / 8, "pops/pop-small-bubble", -17);
  som(tPrato, "tones/tone-ding-low", -13); som(tPrato + 0.05, "impacts/impact-heavy-firm", -15);
  som(IN(4) - 0.03, "whooshes/whoosh-medium-soft", -13); som(tChega + 0.4, "pops/pop-small-bubble", -14); som(tEspaco, "tones/tone-ding-low", -14);
  som(tFora, "swipes/swipe-fast-firm", -13);
  som(tBebida, "foley/foley-glass-touch", -11); som(tBebida + 0.02, "impacts/impact-heavy-firm", -16);
  som(tSobremesa, "pops/pop-medium-in", -12); som(tSobremesa + 0.02, "impacts/impact-heavy-firm", -17);
  som(tFecham, "money/money-register", -13); som(tFolga, "notifications/notification-success-warm", -14);
  som(tPreco6, "impacts/impact-heavy-firm", -14); som(tApetite, "impacts/impact-heavy-firm", -13);
  window.eventos = ev; window.total = Math.ceil(DUR * FPS);
  window.oficina = { renderer, scene, camera, luz, garcom, cliente, palco, figurantes, THREE }; // só para medir e conferir
  window.pronto = true;
}

iniciar().catch((err) => { console.error(err); window.erro = String(err.stack || err); });
