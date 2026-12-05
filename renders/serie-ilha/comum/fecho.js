// ---------- fecho do longo (7.1): a ilha ao entardecer ----------
{ const c = ceu.getContext("2d"), g = c.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, "#35407f"); g.addColorStop(0.42, "#a4628f"); g.addColorStop(0.62, "#f08a55"); g.addColorStop(0.74, "#ffd08a"); c.fillStyle = g; c.fillRect(0, 0, 4, 256); cena.background.needsUpdate = true; }
cena.fog.color.set(0xd99a82); mar.material.color.set(0x2c6f8c); raso.material.color.set(0x7fb6b0);
sol.color.set(0xff9248); sol.intensity = 2.3; sol.position.set(-13, 6.5, 8); preencher.color.set(0xb9a6ff); preencher.intensity = 1.2;
cena.children.filter((o) => o.isHemisphereLight).forEach((o) => { o.color.set(0xd8b8e8); o.groundColor.set(0x9a6a45); o.intensity = 1.6; });
const RODA7 = { P: [-3.75, 1.9], S: [-2.5, 0.85], L: [-1.1, 0.3], D: [0.35, 0.1], C: [1.75, 0.35], K: [3.05, 1.0], G: [4.35, 2.0] };
function pose(t) {
  fogueira.visible = chama.visible = true; fogueira.position.set(-1.85, 0, 3.2); chama.children.forEach((m, i) => { m.scale.y = 1 + 0.16 * Math.sin(t * 17 + i * 2.3); });
  cofre(4.9, -0.6, { aberta: 1, n: 0, r: -0.55 });
  abrirCad(0.35, 0.95, 2.35, 0, 0.7, { soTotal: true, total: 160, rotulo: "sem conchas", cor: "#c2301f" });
  const olhaPublico = corte(t, M.conta - 0.2, M.conta + 0.4);
  Object.entries(RODA7).forEach(([q, [x, z]], i) => { const a = parado(q, x, z, olhar([x, z], [0.35, 3.4]) * (1 - 0.55 * olhaPublico), t); a.osso.head.rotation.x += 0.24 * (1 - olhaPublico); a.face({ duvida: 0.8 * (1 - olhaPublico), fecha: piscar(t, i * 0.8) }); });
}
function enquadrar(t) { const k = corte(t, 0.2, T.dur - 0.2); camera(mist([0.35, 2.7, 10.6], [0.35, 5.2, 15.4], k), mist([0.35, 1.15, 1.7], [0.35, 1.35, 0.4], k)); }
function enfeites(t) {
  if (t >= M.momento - 0.1) textoGrande("QUANDO VOCÊ DESCONFIARIA?", L / 2, 150, 62, -0.02, k1(t, M.momento - 0.1, 0.35));
  if (t >= M.escreve) etiqueta([L / 2, 215], "escreve nos comentários", k1(t, M.escreve, 0.3), "#fffdf6", "#2b1c12", 28);
  if (t >= M.inscreve) etiqueta([L / 2, 568], "INSCREVA-SE · Cena e Economia", k1(t, M.inscreve, 0.35), "#e0362c", "#ffffff", 32);
}
