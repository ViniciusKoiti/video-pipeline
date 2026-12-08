// ---------- peças comuns aos capítulos 3 a 6, abertura e fecho ----------
const I = T.ini, SF = T.durLongo;
const donoCofre = await boneco("male-e", 2.1, { rosto: "boca", limpar: "boca" });
const guardiao = await boneco("male-c", 2.15, {});
ATORES.push(donoCofre, guardiao); Object.assign(ELENCO, { D: donoCofre, G: guardiao });
const mao = (a, lado = "arm-right") => a.maos[lado].getWorldPosition(V(0, 0, 0));
const voo = (a, b, k, h) => a.clone().lerp(b, k).add(V(0, h * Math.sin(Math.PI * lim(k)), 0));
const FASE = { P: 0, S: 1.1, L: 2.0, C: 0.6, K: 1.7, D: 0.9, G: 2.4 };
const bocaEm = (t) => T.boca[Math.min(T.boca.length - 1, Math.round(t * FPS))] ?? 0;
const lugar = (q, x, z, r, y = 0) => { const a = ELENCO[q]; a.g.visible = true; a.g.position.set(x, y, z); a.g.rotation.set(0, r, 0); return a; };
const anima = (q, faixas, t) => { animar(ELENCO[q], faixas, t, FASE[q]); };
const parado = (q, x, z, r, t, y = 0) => { const a = lugar(q, x, z, r, y); anima(q, [[0, "idle"]], t); a.face({ fecha: piscar(t, FASE[q]) }); return a; };
function segurar(a, lado, inicio, n, s = 1) { const m = mao(a, lado); for (let j = 0; j < n; j++) colocar(moedas, inicio + j, m.clone().add(V((hash(inicio + j) - 0.5) * 0.22, 0.08 + (j % 4) * 0.045, (hash(inicio + j + 7) - 0.5) * 0.18)), (hash(j) - 0.5) * 0.9, j * 1.7, (hash(j + 3) - 0.5) * 0.9, s); }
function bracos(a, x, y, z, w = 0.95) { apontar(a, "arm-right", frente(a, -x, y, z), w); apontar(a, "arm-left", frente(a, x, y, z), w); }
const meio = (a) => mao(a, "arm-right").add(mao(a, "arm-left")).multiplyScalar(0.5);
// o Sapateiro tem barba: a boca é desenhada na frente dela
const bocaSap = new THREE.Group(); bocaSap.position.set(0, 0.4, 0.205); sapateiro.cabeca.add(bocaSap);
bocaSap.add(new THREE.Mesh(new THREE.CircleGeometry(0.03, 16), liso(0x2a0f14)));
const falaSap = (b) => { bocaSap.visible = b > 0.07; bocaSap.scale.set(1.15 - 0.3 * b, 0.25 + 0.75 * b, 1); };
const cesto = new THREE.Group(); cena.add(cesto);
malha(new THREE.CylinderGeometry(0.56, 0.42, 0.44, 16, 1, true), mat(0xc08a4a, { side: THREE.DoubleSide }), 0, 0.22, 0, cesto);
malha(cil(0.42, 0.42, 0.05, 16), mat(0x8a5f30), 0, 0.03, 0, cesto);
for (const [r, y] of [[0.565, 0.44], [0.5, 0.24]]) malha(new THREE.TorusGeometry(r, 0.04, 6, 22), mat(0x8a5f30), 0, y, 0, cesto).rotation.x = Math.PI / 2;
const dezPeixes = Array.from({ length: 10 }, () => peixe());
const vaga = (i) => { const j = i % 5, tras = i < 5; return { p: V((j - 2) * 0.19 + (tras ? 0.05 : -0.05), tras ? 0.66 : 0.52, tras ? -0.17 : 0.16), rz: Math.PI / 2 + (j - 2) * -0.13, ry: (j - 2) * 0.12 }; };
function encherCesto(quando, t, origem) { // peixes entram um a um; quando(i) é o instante em que o peixe i parte
  const k = cesto.scale.x; let n = 0;
  dezPeixes.forEach((g, i) => {
    const v = vaga(i), alvo = v.p.clone().multiplyScalar(k).add(cesto.position), u = (t - quando(i)) / 0.3;
    g.visible = u > 0; if (!g.visible) return; if (u >= 1) n++;
    g.position.copy(u < 1 && origem ? voo(origem, alvo, suave(u), 0.5) : alvo); g.rotation.set(0, v.ry, v.rz); g.scale.setScalar(0.62 * k);
  });
  return n;
}
// vara de pesca
const vara = new THREE.Group(); cena.add(vara);
const cabo = malha(cil(0.022, 0.035, 1, 7), mat(0x6b4426), 0, 0, 0, vara), linha = malha(cil(0.006, 0.006, 1, 4), liso(0xf4f4f4), 0, 0, 0, vara);
function esticarEntre(o, a, b) { const d = b.clone().sub(a); o.position.copy(a).addScaledVector(d, 0.5); o.scale.set(1, d.length(), 1); o.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); }
// placa do preço
const placaCv = document.createElement("canvas"); placaCv.width = 512; placaCv.height = 320;
const placaTx = new THREE.CanvasTexture(placaCv); placaTx.colorSpace = THREE.SRGBColorSpace;
const placa = new THREE.Group(); cena.add(placa);
malha(cil(0.07, 0.085, 2.7, 8), mat(0x6b4426), 0, 1.35, -0.09, placa);
const tabua = new THREE.Group(); tabua.position.y = 3.15; placa.add(tabua);
malha(caixa(1.75, 1.14, 0.1), mat(0x8a5a31), 0, 0, 0, tabua);
const frentePlaca = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.0), new THREE.MeshBasicMaterial({ map: placaTx, toneMapped: false })); frentePlaca.position.z = 0.056; tabua.add(frentePlaca);
let valorNaPlaca = null;
function desenharPlaca(v) {
  if (v === valorNaPlaca) return; valorNaPlaca = v;
  const c = placaCv.getContext("2d"); c.fillStyle = "#fff3da"; c.fillRect(0, 0, 512, 320); c.textAlign = "center"; c.fillStyle = "#2b1c12";
  c.font = "900 62px sans-serif"; c.fillText("PEIXE", 256, 72); c.fillStyle = v >= 20 ? "#c2301f" : "#2b1c12"; c.font = "900 170px sans-serif"; c.fillText(String(v), 256, 232);
  c.fillStyle = "#2b1c12"; c.font = "bold 44px sans-serif"; c.fillText("conchas", 256, 292); placaTx.needsUpdate = true;
}
function pilulas(lista) { // contadores do topo: [rótulo, valor, ícone, nota, destaque]
  const W = 300, vao = 22, total = lista.length * W + (lista.length - 1) * vao;
  lista.forEach(([nome, valor, figura, nota, brilho = 0], i) => {
    ctx.save(); ctx.translate((L - total) / 2 + i * (W + vao) + W / 2, 46); const e = 1 + 0.16 * brilho; ctx.scale(e, e);
    ctx.shadowColor = "rgba(0,0,0,0.3)"; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
    ctx.fillStyle = brilho > 0.05 ? "#ffe27a" : "#fffdf6"; ctx.beginPath(); ctx.roundRect(-W / 2, -26, W, 52, 26); ctx.fill(); ctx.shadowColor = "transparent"; ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke();
    ctx.save(); ctx.translate(-W / 2 + 36, figura === "concha" ? -6 : 0); iconePilula(figura); ctx.restore();
    ctx.fillStyle = "#2b1c12"; ctx.textBaseline = "middle"; ctx.textAlign = "left"; ctx.font = "800 22px sans-serif"; ctx.fillText(nome, -W / 2 + 70, 2);
    ctx.textAlign = "right"; ctx.font = "900 36px sans-serif"; ctx.fillText(String(valor), W / 2 - 22, 3);
    if (nota) { ctx.textAlign = "center"; ctx.font = "900 22px sans-serif"; ctx.lineWidth = 6; ctx.lineJoin = "round"; ctx.strokeStyle = "#2b1c12"; ctx.strokeText(nota, 0, 44); ctx.fillStyle = "#ffd23f"; ctx.fillText(nota, 0, 44); }
    ctx.restore();
  });
}
const pulso = (t, a) => (t < a ? 0 : Math.exp(-(t - a) * 4) * Math.min(1, (t - a) / 0.08));

function placaTexto(titulo, grande, pe, cor = "#2b1c12") {
  const chave = [titulo, grande, pe, cor].join("|"); if (chave === valorNaPlaca) return; valorNaPlaca = chave;
  const c = placaCv.getContext("2d"); c.fillStyle = "#fff3da"; c.fillRect(0, 0, 512, 320); c.textAlign = "center"; c.fillStyle = "#2b1c12";
  c.font = "900 62px sans-serif"; c.fillText(titulo, 256, 72); c.fillStyle = cor; c.font = "900 168px sans-serif"; c.fillText(grande, 256, 232);
  c.fillStyle = "#2b1c12"; c.font = "bold 40px sans-serif"; c.fillText(pe, 256, 292); placaTx.needsUpdate = true;
}
// cofre de madeira com porta; as 200 conchas ficam em cinco camadas dentro dele
const CW = 1.8, CH = 1.45, CD = 1.05;
const cofreG = new THREE.Group(); cena.add(cofreG);
const corpoCofre = new THREE.Group(); corpoCofre.position.y = 0.16 + CH / 2; cofreG.add(corpoCofre);
const madCofre = mat(0x9a6233), ferro = mat(0x5b5763, { roughness: 0.6 });
malha(caixa(CW, CH, 0.08), madCofre, 0, 0, -CD / 2, corpoCofre);
for (const x of [-CW / 2, CW / 2]) malha(caixa(0.1, CH, CD), madCofre, x, 0, 0, corpoCofre);
for (const y of [-CH / 2, CH / 2]) malha(caixa(CW + 0.14, 0.12, CD + 0.12), madCofre, 0, y, 0, corpoCofre);
for (const x of [-CW / 2 + 0.1, CW / 2 - 0.1]) for (const z of [-0.35, 0.35]) malha(caixa(0.2, 0.17, 0.2), ferro, x, -CH / 2 - 0.1, z, corpoCofre);
for (const x of [-CW / 2, CW / 2]) for (const y of [-CH / 2, CH / 2]) malha(caixa(0.2, 0.2, CD + 0.16), ferro, x, y, 0, corpoCofre);
const porta = new THREE.Group(); porta.position.set(-CW / 2, 0, CD / 2 + 0.05); corpoCofre.add(porta);
const madPorta = mat(0xb5773f);
malha(caixa(CW - 0.12, CH - 0.14, 0.09), madPorta, CW / 2, 0, 0, porta);
for (const y of [-0.42, 0.42]) malha(caixa(CW - 0.12, 0.11, 0.03), ferro, CW / 2, y, 0.06, porta);
malha(new THREE.CylinderGeometry(0.19, 0.19, 0.05, 20), mat(0xf2b705), CW * 0.72, 0, 0.07, porta).rotation.x = Math.PI / 2;
malha(new THREE.CircleGeometry(0.045, 12), liso(0x2b1c12), CW * 0.72, 0.025, 0.101, porta); malha(caixa(0.035, 0.09, 0.005), liso(0x2b1c12), CW * 0.72, -0.045, 0.1, porta);
const cofreConchas = new THREE.InstancedMesh(geoConcha, matConcha, 200); cofreConchas.castShadow = true; cofreConchas.frustumCulled = false; corpoCofre.add(cofreConchas);
for (let i = 0; i < 200; i++) cofreConchas.setColorAt(i, new THREE.Color([0xf8c9b4, 0xfbe0c8, 0xf3a98e, 0xfdd7a0][i % 4]));
function cofre(x, z, { aberta = 0, n = 200, vidro = 0, r = 0 } = {}) {
  cofreG.visible = true; cofreG.position.set(x, 0, z); cofreG.rotation.y = r; corpoCofre.rotation.set(0, 0, 0); corpoCofre.position.y = 0.16 + CH / 2;
  porta.rotation.y = -2.15 * aberta;
  for (const m of [madCofre, madPorta]) { const t = vidro > 0.01; if (m.transparent !== t) { m.transparent = t; m.needsUpdate = true; } m.opacity = 1 - 0.8 * vidro; m.depthWrite = !t; }
  for (let i = 0; i < 200; i++) {
    if (i >= n) { sumir(cofreConchas, i); continue; }
    const camada = Math.floor(i / 40), j = i % 40, col = j % 8, lin = Math.floor(j / 8);
    colocar(cofreConchas, i, V((col - 3.5) * 0.19 + (hash(i) - 0.5) * 0.05, -CH / 2 + 0.13 + camada * 0.14 + hash(i + 5) * 0.03, (lin - 2) * 0.17), (hash(i + 2) - 0.5) * 0.5, hash(i + 3) * 6.28, (hash(i + 4) - 0.5) * 0.5, 0.95);
  }
  cofreConchas.instanceMatrix.needsUpdate = true;
}
const bocaCofre = () => V(cofreG.position.x, 0.16 + CH * 0.55, cofreG.position.z + CD / 2 + 0.1);
// caderneta aberta, num púlpito ou na mão
const cadCv = document.createElement("canvas"); cadCv.width = 1024; cadCv.height = 680;
const cadTx = new THREE.CanvasTexture(cadCv); cadTx.colorSpace = THREE.SRGBColorSpace; cadTx.anisotropy = 8;
const caderneta = new THREE.Group(); cena.add(caderneta);
malha(caixa(1.74, 1.2, 0.07), mat(0x7a3b22), 0, 0, 0, caderneta);
const paginas = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 1.076), new THREE.MeshBasicMaterial({ map: cadTx, toneMapped: false })); paginas.position.z = 0.04; caderneta.add(paginas);
const pulpito = malha(cil(0.07, 0.11, 1, 8), mat(0x6b4426), 0, 0.5, 0, cena);
const NOMES = ["Pescador", "Sapateiro", "Lenhador", "Cozinheira", "Construtor"], SALDOS = [20, 40, 60, 40, 40];
let chaveCad = null;
/** linhas: quantas das cinco já estão escritas (fracionário revela a linha); extra: 0..1 do "+160"; total: número à direita. */
function desenharCad({ linhas = 5, extra = 0, total = 200, soTotal = false, rotulo = "ANOTADAS", cor = "#2b1c12" } = {}) {
  const chave = [linhas.toFixed(2), extra.toFixed(2), total, soTotal, rotulo, cor].join("|"); if (chave === chaveCad) return; chaveCad = chave;
  const c = cadCv.getContext("2d"); c.fillStyle = "#fff6e0"; c.fillRect(0, 0, 1024, 680);
  if (soTotal) {
    c.textAlign = "center"; c.fillStyle = "#2b1c12"; c.font = "900 84px sans-serif"; c.fillText("CADERNETA", 512, 130);
    c.fillStyle = cor; c.font = "900 340px sans-serif"; c.fillText(String(total), 512, 480);
    c.fillStyle = "#2b1c12"; c.font = "bold 76px sans-serif"; c.fillText(rotulo, 512, 610);
  } else {
    c.strokeStyle = "#c9b08a"; c.lineWidth = 6; c.beginPath(); c.moveTo(600, 30); c.lineTo(600, 650); c.stroke();
    c.textAlign = "left"; c.fillStyle = "#7a3b22"; c.font = "900 60px sans-serif"; c.fillText("CADERNETA", 44, 90);
    NOMES.forEach((nome, i) => {
      const k = lim(linhas - i); if (k <= 0) return; const y = 190 + i * 104;
      c.save(); c.beginPath(); c.rect(0, y - 70, 600 * k, 100); c.clip();
      c.textAlign = "left"; c.fillStyle = "#2b1c12"; c.font = "bold 52px sans-serif"; c.fillText(nome, 44, y);
      c.textAlign = "right"; c.font = "900 56px sans-serif"; c.fillText(String(SALDOS[i]), 440, y); c.restore();
      if (i === 4 && extra > 0) { c.save(); c.beginPath(); c.rect(448, y - 70, 152 * extra, 100); c.clip(); c.textAlign = "left"; c.fillStyle = "#c2301f"; c.font = "900 56px sans-serif"; c.fillText("+160", 452, y); c.restore(); }
    });
    c.textAlign = "center"; c.fillStyle = "#2b1c12"; c.font = "bold 46px sans-serif"; c.fillText("TOTAL", 812, 240);
    c.fillStyle = total > 200 ? "#c2301f" : "#2b1c12"; c.font = "900 170px sans-serif"; c.fillText(String(total), 812, 420);
    c.fillStyle = "#2b1c12"; c.font = "bold 40px sans-serif"; c.fillText(rotulo.toLowerCase(), 812, 500);
  }
  cadTx.needsUpdate = true;
}
function abrirCad(x, y, z, r = 0, s = 1, op = {}) {
  caderneta.visible = true; caderneta.position.set(x, y, z); caderneta.rotation.set(op.deitar ?? -0.18, r, 0, "YXZ"); caderneta.scale.setScalar(s);
  pulpito.visible = op.pe !== false; if (pulpito.visible) { const h = Math.max(0.05, y - 0.55 * s); pulpito.position.set(x, h / 2, z - 0.12); pulpito.scale.set(s, h, s); }
  desenharCad(op);
}
/** ponto do mundo para uma posição da página (u, v em pixels do desenho). */
const naPagina = (u, v) => { caderneta.updateMatrixWorld(true); return paginas.localToWorld(V((u / 1024 - 0.5) * 1.62, (0.5 - v / 680) * 1.076, 0.02)); };
const pena = new THREE.Group(); cena.add(pena);
malha(cil(0.012, 0.012, 0.62, 6), mat(0xf4efe2), 0, 0.31, 0, pena);
const pluma = malha(new THREE.ConeGeometry(0.085, 0.42, 8), mat(0xffffff), 0, 0.46, 0, pena); pluma.scale.z = 0.18;
malha(new THREE.ConeGeometry(0.016, 0.07, 6), liso(0x2b1c12), 0, -0.02, 0, pena).rotation.x = Math.PI;
function escrever(u, v, t) { pena.visible = true; pena.position.copy(naPagina(u, v)).add(V(Math.sin(t * 31) * 0.012, Math.cos(t * 23) * 0.012 + 0.03, 0.05)); pena.rotation.set(0.25, 0, -0.65 + Math.sin(t * 27) * 0.08); }
// a pedra roxa
const pedra = new THREE.Group(); cena.add(pedra);
const matPedra = new THREE.MeshStandardMaterial({ color: 0x9b4dff, emissive: 0x6a1fd0, emissiveIntensity: 0.6, roughness: 0.22, flatShading: true });
const gema = malha(new THREE.IcosahedronGeometry(0.25, 0), matPedra, 0, 0, 0, pedra); gema.scale.set(1, 1.18, 0.9);
const haloCv = document.createElement("canvas"); haloCv.width = haloCv.height = 128;
{ const c = haloCv.getContext("2d"), g = c.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, "rgba(235,200,255,0.95)"); g.addColorStop(0.35, "rgba(170,90,255,0.45)"); g.addColorStop(1, "rgba(140,60,255,0)"); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }
const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(haloCv), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); pedra.add(halo);
function porPedra(p, brilho = 1, t = 0, s = 1) {
  pedra.visible = true; pedra.position.copy(p); pedra.scale.setScalar(s); gema.rotation.set(0.25, t * 1.1, 0.2);
  matPedra.color.setHex(0x9b4dff).lerp(new THREE.Color(0x6d6878), 1 - lim(brilho)); matPedra.emissiveIntensity = 0.65 * brilho;
  halo.visible = brilho > 0.02; halo.scale.setScalar(1.35 * brilho * (1 + 0.12 * Math.sin(t * 5))); halo.material.opacity = lim(brilho);
}
const bolha = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), new THREE.MeshStandardMaterial({ color: 0xcfe9ff, transparent: true, opacity: 0.3, roughness: 0.05, metalness: 0.3, depthWrite: false, emissive: 0x7a5cc0, emissiveIntensity: 0.25 })); cena.add(bolha);
const sino = new THREE.Group(); cena.add(sino);
{ const ouro = mat(0xf2b705, { roughness: 0.35, metalness: 0.35 }); malha(cil(0.07, 0.17, 0.24, 16), ouro, 0, -0.12, 0, sino); malha(new THREE.TorusGeometry(0.05, 0.016, 6, 12), ouro, 0, 0.04, 0, sino); malha(new THREE.SphereGeometry(0.045, 8, 6), mat(0x6b4426), 0, -0.26, 0, sino); }
function porSino(a, balanco) { sino.visible = true; sino.position.copy(mao(a, "arm-right")).add(V(0, 0.12, 0.14)); sino.rotation.set(0, 0, balanco); sino.scale.setScalar(1.15); }
// anotação solta de 160 na mão do Construtor
const notaCv = document.createElement("canvas"); notaCv.width = 256; notaCv.height = 180;
{ const c = notaCv.getContext("2d"); c.fillStyle = "#fff6e0"; c.fillRect(0, 0, 256, 180); c.strokeStyle = "#7a3b22"; c.lineWidth = 10; c.strokeRect(5, 5, 246, 170); c.textAlign = "center"; c.fillStyle = "#c2301f"; c.font = "900 88px sans-serif"; c.fillText("160", 128, 112); c.fillStyle = "#2b1c12"; c.font = "bold 30px sans-serif"; c.fillText("a pagar", 128, 155); }
const nota = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.44), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(notaCv), side: THREE.DoubleSide, toneMapped: false })); nota.material.map.colorSpace = THREE.SRGBColorSpace; cena.add(nota);
const filaDaAbertura = (t, comPedra = true) => { // o cofre aberto e vazio, a fila e o Pescador por último
  cofre(-2.6, 0.2, { aberta: 1, n: 0, r: 0.42 });
  const D = parado("D", -0.65, -1.1, 0.25, t); D.face({ triste: 1, abre: 0, fecha: piscar(t, 1) });
  const S = parado("S", -0.75, 1.15, -1.05, t), L = parado("L", 0.7, 1.45, -1.12, t), C = parado("C", 2.1, 1.75, -1.15, t), P = parado("P", 3.55, 2.05, -0.72, t);
  [S, L, C].forEach((a, i) => { a.osso.head.rotation.y += Math.sin(t * 1.9 + i * 2.2) * 0.22; a.osso.torso.rotation.z += Math.sin(t * 3.1 + i) * 0.025; });
  L.face({ triste: 0.8, fecha: piscar(t, 2) }); P.face({ triste: 1, fecha: piscar(t, 1.4) });
  bracos(P, 0.34, 0.98, 0.78, 0.92);
  const m = meio(P).add(V(-0.1, 0.12, 0.3));
  abrirCad(m.x, m.y, m.z, -0.3, 0.62, { pe: false, soTotal: true, total: 360, rotulo: "anotadas", cor: "#c2301f", deitar: -0.1 });
  if (comPedra) { const K = lugar("K", -4.25, 3.05, 0.75); anima("K", [[0, "sit"]], t); K.g.updateMatrixWorld(true); K.face({ triste: 1, fecha: piscar(t, 0.5) }); K.osso.head.rotation.x += 0.08; porPedra(V(-3.25, 0.2, 3.5), 0.0, 0, 0.85); }
};
// ---------- estado limpo e fecho de cada quadro ----------
function limpar() {
  for (let i = 0; i < NP; i++) sumir(pilha, i);
  for (let i = 0; i < NM; i++) sumir(moedas, i);
  for (const a of ATORES) { a.g.visible = false; a.g.position.set(0, 0, 0); a.g.rotation.set(0, 0, 0); }
  for (const o of [mesa, chama, fogueira, crateSandalias, parSand, oPeixe, cesto, vara, placa, detalhe, cofreG, caderneta, pulpito, pena, pedra, bolha, sino, nota, ...dezPeixes, ...toras]) o.visible = false;
  peE.visible = false; novoE.visible = novoD.visible = true; oPeixe.scale.setScalar(1); tabua.scale.set(1, 1, 1); bocaSap.visible = false;
  panela.visible = true; panela.position.set(7.4, 0, -0.4);
}
function fechar(t) {
  vapor.forEach((m, i) => { const u = (t * 0.45 + i / vapor.length) % 1; m.position.set(Math.sin(u * 7 + i) * 0.14, 0.75 + u * 1.2, Math.cos(i * 3) * 0.14); m.scale.setScalar(0.5 + u * 1.3); m.material.opacity = 0.5 * (1 - u) * suave(u * 6); });
  pilha.instanceMatrix.needsUpdate = true; moedas.instanceMatrix.needsUpdate = true;
}
// ---------- desenho por cima ----------
function iconePilula(figura) {
  if (figura === "concha") return iconeConcha(0.42);
  if (figura === "caderneta") { ctx.fillStyle = "#7a3b22"; ctx.beginPath(); ctx.roundRect(-20, -15, 40, 30, 4); ctx.fill(); ctx.fillStyle = "#fff6e0"; ctx.fillRect(-16, -11, 15, 22); ctx.fillRect(1, -11, 15, 22); ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 2; ctx.beginPath(); for (const y of [-5, 0, 5]) { ctx.moveTo(-13, y); ctx.lineTo(-4, y); ctx.moveTo(4, y); ctx.lineTo(13, y); } ctx.stroke(); return; }
  if (figura === "pedra") { ctx.beginPath(); ctx.moveTo(0, -19); ctx.lineTo(17, -5); ctx.lineTo(10, 17); ctx.lineTo(-10, 17); ctx.lineTo(-17, -5); ctx.closePath(); ctx.fillStyle = "#9b4dff"; ctx.fill(); ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke(); return; }
  if (figura === "juros") { ctx.beginPath(); ctx.moveTo(0, -19); ctx.lineTo(17, 0); ctx.lineTo(7, 0); ctx.lineTo(7, 18); ctx.lineTo(-7, 18); ctx.lineTo(-7, 0); ctx.lineTo(-17, 0); ctx.closePath(); ctx.fillStyle = "#e0542f"; ctx.fill(); ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke(); return; }
  icone(figura, 0.42);
}
function etiqueta([x, y], txt, k = 1, cor = "#fffdf6", letra = "#2b1c12", px = 28) {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, y); const e = mola(k); ctx.scale(e, e); ctx.font = `900 ${px}px sans-serif`;
  const w = ctx.measureText(txt).width + px * 1.3;
  ctx.shadowColor = "rgba(0,0,0,0.3)"; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4; ctx.fillStyle = cor; ctx.beginPath(); ctx.roundRect(-w / 2, -px * 0.85, w, px * 1.7, px * 0.85); ctx.fill(); ctx.shadowColor = "transparent";
  ctx.strokeStyle = "#2b1c12"; ctx.lineWidth = 3; ctx.stroke(); ctx.fillStyle = letra; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(txt, 0, 2); ctx.restore();
}
function gota([x, y], t, k) { if (k <= 0) return; const u = (t * 1.3) % 1; ctx.save(); ctx.globalAlpha = k * (1 - u * u); ctx.translate(x, y + u * 46); ctx.beginPath(); ctx.moveTo(0, -17); ctx.quadraticCurveTo(13, 3, 0, 10); ctx.quadraticCurveTo(-13, 3, 0, -17); ctx.fillStyle = "#7fd4ff"; ctx.fill(); ctx.strokeStyle = "#1d5f87"; ctx.lineWidth = 2.5; ctx.stroke(); ctx.restore(); }
function bilhete([x, y], txt, k = 1, giro = 0) { if (k <= 0) return; ctx.save(); ctx.translate(x, y); ctx.rotate(giro); const e = mola(k); ctx.scale(e, e); ctx.shadowColor = "rgba(0,0,0,0.3)"; ctx.shadowBlur = 8; ctx.fillStyle = "#fff6e0"; ctx.fillRect(-38, -25, 76, 50); ctx.shadowColor = "transparent"; ctx.strokeStyle = "#7a3b22"; ctx.lineWidth = 3; ctx.strokeRect(-38, -25, 76, 50); ctx.fillStyle = "#c2301f"; ctx.font = "900 26px sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(txt, 0, 2); ctx.restore(); }
const corte = (t, a, b) => suave((t - a) / (b - a));
const varre = (t, a, k = 0.28) => { const u = 1 - Math.abs(t - a) / k; if (u <= 0) return; ctx.fillStyle = `rgba(255,248,225,${suave(u)})`; ctx.fillRect(0, 0, L, A); };
