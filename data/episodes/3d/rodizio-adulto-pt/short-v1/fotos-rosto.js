// Expressões do elenco, de frente e de lado, para conferir dentes e lábios (?pagina=estudio&lista=fotos-rosto).
import { EXP } from "./expressoes.js";
export const FOTOS = (e, THREE) => {
  const clipe = { garcom: "Idle_Loop", cliente: "Sitting_Idle_Loop" }, r = [];
  for (const [quem, nomes] of [["cliente", ["surpresa", "encantado", "desejo", "suspiro"]], ["garcom", ["preocupado", "alegre"]]]) {
    const a = e[quem]; if (!a) continue;
    a.base({ [clipe[quem]]: [1, 0.3] }); const h = a.ponto("Head").y + 0.06, z = a.ponto("Head").z;
    for (const n of nomes) for (const [x, y] of [[0.15, 0.05], [0.75, -0.1]]) r.push({ quem, cam: [x, h + y, z + 1.1], alvo: [0, h - 0.01, z], fov: 16, montar: () => {
      a.base({ [clipe[quem]]: [1, 0.3] }); const g = a.olhar(new THREE.Vector3(0.1, h + 0.02, z + 1.4)); a.rosto({ ...g, ...EXP[n] });
    } });
  }
  return r;
};
