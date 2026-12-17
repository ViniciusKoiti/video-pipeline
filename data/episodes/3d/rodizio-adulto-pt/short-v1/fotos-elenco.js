// Fotos para conferir rosto, corpo e roupa de cada personagem na pose de repouso do clipe.
export const FOTOS = (e) => {
  const clipe = { garcom: "Idle_Loop", cliente: "Sitting_Idle_Loop" }, r = [];
  for (const quem of Object.keys(e)) {
    const a = e[quem], k = clipe[quem] || Object.keys(a.acoes)[0];
    a.base({ [k]: [1, 0.3] }); const h = a.ponto("Head").y + 0.08;
    const montar = (rosto) => () => { a.base({ [k]: [1, 0.3] }); a.rosto(rosto); };
    r.push({ quem, cam: [0.18, h, 1.25], alvo: [0, h, 0], fov: 22, montar: montar({}) });
    r.push({ quem, cam: [0.5, h, 1.15], alvo: [0, h, 0], fov: 22, montar: montar({ mouthSmileLeft: 0.8, mouthSmileRight: 0.8, cheekSquintLeft: 0.5, cheekSquintRight: 0.5, browInnerUp: 0.5, jawOpen: 0.15 }) });
    r.push({ quem, cam: [0.9, 1.2, 4.2], alvo: [0, 0.9, 0], fov: 30, montar: montar({}) });
  }
  return r;
};
