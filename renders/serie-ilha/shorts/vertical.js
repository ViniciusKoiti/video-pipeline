// ---------- versão vertical (Short 9:16), acrescentada por fazer.py ----------
// Quadro de desenho 720x1280 (saída 1080x1920). Área segura da ADR 014: x 40..627, y 192..947.
let TQ = 0;
const SX = 333;
const CORTES = Object.values(F).map((f) => f.ini - 0.15).sort((a, b) => a - b);
/** Câmera 16:9 pedida pela cena, refeita para 9:16: k = fração da largura original; x = alvo horizontal. */
function vcamera(p, a, fov) {
  const o = Object.assign({ k: 0.62, dy: -0.3, d: 1 }, VC(TQ));
  const dx = o.x === undefined ? 0 : o.x - a[0];
  const alvo = V(a[0] + dx, a[1] + o.dy, a[2]);
  const pos = V(p[0] + dx, p[1] + o.dy, p[2]).sub(alvo).multiplyScalar(o.d).add(alvo);
  let c = -9; for (const x of CORTES) if (x <= TQ) c = x;
  const soco = TQ > 0.3 ? 0.07 * Math.exp(-(TQ - c) * 7) : 0; // soco de zoom a cada frase
  const meia = Math.atan(o.k * Math.tan((fov * Math.PI) / 360) * (1280 / 720) * (1280 / 720));
  cam.fov = ((meia * 360) / Math.PI) * (1 - soco); cam.updateProjectionMatrix();
  pos.x += Math.sin(TQ * 1.2) * 0.07; pos.y += Math.sin(TQ * 1.9) * 0.035;
  cam.position.copy(pos); cam.lookAt(alvo);
}
const dentro = (v, a, b) => (a > b ? (a + b) / 2 : Math.max(a, Math.min(b, v)));
function largura(txt, fonte) { ctx.save(); ctx.font = fonte; const w = ctx.measureText(txt).width; ctx.restore(); return w; }
function textoGrande(txt, x, y, px, rot, k) {
  const w = largura(txt, `900 ${px}px sans-serif`), s = Math.min(1, 560 / w), m = (w * s) / 2 + 8;
  textoGrandeLargo(txt, dentro(x, 40 + m, 627 - m), Math.max(320, y), px * s, rot, k);
}
function badge([x, y], n, k = 1) { if (x < 5 || x > 715) return; badgeLargo([dentro(x, 92, 575), dentro(y, 310, 760)], n, k); }
function balao([x, y], nome, k, r = 70, rotulo = "") { const q = r * 0.86; balaoLargo([dentro(x, 40 + q * 1.12, 627 - q * 1.12), dentro(y, 300 + 2 * q, 760)], nome, k, q, rotulo); }
// legenda em blocos de até 3 palavras, com a palavra falada em amarelo
const PEDACOS = (() => {
  const saida = [];
  for (const f of Object.entries(F).map(([id, v]) => ({ id, ...v })).sort((a, b) => a.ini - b.ini)) {
    let g = []; const solta = () => { if (g.length) saida.push({ id: f.id, quem: f.quem, palavras: g }); g = []; };
    for (const p of f.palavras) { if (g.length && (g.length === 3 || g.map((x) => x.p).join(" ").length + p.p.length > 16)) solta(); g.push(p); if (/[.?!:]$/.test(p.p) || (p.p.endsWith(",") && g.map((x) => x.p).join("").length > 3)) solta(); }
    solta();
  }
  return saida;
})();
function rodapeFiccao() {
  ctx.save(); ctx.font = "800 21px sans-serif"; ctx.textAlign = "center"; ctx.lineJoin = "round"; ctx.lineWidth = 5; ctx.strokeStyle = "rgba(20,12,6,0.85)"; ctx.fillStyle = "#fff";
  ctx.strokeText("história de ficção · ilha imaginária", SX, 932); ctx.fillText("história de ficção · ilha imaginária", SX, 932); ctx.restore();
}
function legenda(t) {
  rodapeFiccao();
  let i = -1; PEDACOS.forEach((c, n) => { if (t >= c.palavras[0].ini - 0.06) i = n; });
  if (i < 0) return; const c = PEDACOS[i]; if (t > c.palavras.at(-1).fim + 0.5 || PULAR.includes(c.id)) return;
  ctx.save(); ctx.font = "900 56px sans-serif"; ctx.textAlign = "left"; ctx.lineJoin = "round";
  const txt = c.palavras.map((p) => p.p.toUpperCase()), esp = ctx.measureText(" ").width, ws = txt.map((x) => ctx.measureText(x).width), w = ws.reduce((a, b) => a + b, 0) + esp * (txt.length - 1);
  const s = Math.min(1, 540 / w), pop = 1 + 0.09 * Math.exp(-Math.max(0, t - c.palavras[0].ini + 0.06) * 16);
  ctx.translate(SX, 868); ctx.scale(s * pop, s * pop);
  let atual = 0; c.palavras.forEach((p, n) => { if (t >= p.ini) atual = n; });
  let x = -w / 2;
  txt.forEach((p, n) => { ctx.lineWidth = 13; ctx.strokeStyle = "#140c06"; ctx.strokeText(p, x, 0); ctx.fillStyle = n === atual ? "#ffd23f" : "#fff"; ctx.fillText(p, x, 0); x += ws[n] + esp; });
  ctx.restore();
  if (c.quem) { ctx.save(); ctx.font = "900 23px sans-serif"; const q = ctx.measureText(c.quem).width + 30; ctx.fillStyle = "#c2452d"; ctx.beginPath(); ctx.roundRect(SX - q / 2, 776, q, 34, 9); ctx.fill(); ctx.fillStyle = "#fff"; ctx.textAlign = "center"; ctx.fillText(c.quem, SX, 801); ctx.restore(); }
}
