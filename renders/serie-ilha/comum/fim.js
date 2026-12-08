// ---------- quadro ----------
function mundo(t) {
  const p = gm.attributes.position.array;
  for (let i = 0; i < p.length; i += 3) p[i + 2] = Math.sin(marBase[i] * 0.55 + t * 1.6) * 0.09 + Math.cos(marBase[i + 1] * 0.7 + t * 1.2) * 0.08;
  gm.attributes.position.needsUpdate = true; gm.computeVertexNormals();
  espuma.scale.setScalar(1 + Math.sin(t * 1.5) * 0.012);
  palmas.forEach((g, i) => { g.rotation.z = Math.sin(t * 1.3 + i * 1.7) * 0.025; });
}
window.total = Math.round(T.dur * FPS);
window.renderFrame = (f) => {
  const t = f / FPS;
  limpar(t); pose(t); fechar(t); mundo(t); enquadrar(t);
  gl.render(cena, cam);
  ctx.drawImage(gl.domElement, 0, 0);
  ctx.save(); ctx.scale(PX, PX); enfeites(t); if (typeof semLegenda === "undefined" || !semLegenda(t)) legenda(t); ctx.restore();
  return out.toDataURL("image/jpeg", 0.92);
};
window.pronto = true;
