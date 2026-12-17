import { criarObjetos, lugarNoPrato } from "./objetos.js";
export const FOTOS = async (e, THREE, scene) => {
  const o = await criarObjetos(); const g = new THREE.Group(); scene.add(g);
  g.add(o.mesa()); const cad = o.cadeira(); cad.position.set(0, 0, -0.75); g.add(cad);
  const por = (x, ...p) => { x.position.set(...p); g.add(x); return x; };
  const p1 = por(o.prato(), -0.2, 0.75, 0.05), p2 = por(o.prato(), 0.2, 0.75, 0.05);
  for (let i = 0; i < 12; i++) { const l = lugarNoPrato(i); const f = o.fatia(i); f.position.set(l.x, l.y, l.z); f.rotation.set(l.cai, l.giro, l.cai); p1.add(f); }
  for (let i = 0; i < 14; i++) { const l = lugarNoPrato(i); const f = o.barato(i); f.position.set(l.x, l.y + 0.008, l.z); f.rotation.set(0, l.giro, l.cai); p2.add(f); }
  const g1 = por(o.garfo(), -0.39, 0.755, -0.05), f1 = por(o.faca(), 0.39, 0.755, -0.05); void g1; void f1; por(o.guardanapo(), 0.45, 0.754, 0.08);
  const e1 = por(o.espetoNobre(), -0.35, 0.95, 0.28); e1.rotation.z = -Math.PI / 2; const e2 = por(o.espetoBarato(), -0.35, 0.83, 0.36); e2.rotation.z = -Math.PI / 2;
  por(o.garrafa(), 0.45, 0.75, -0.2); por(o.taca(), 0.33, 0.75, -0.22); por(o.pudim(), -0.43, 0.75, -0.22);
  const f = (cam, alvo, fov) => ({ quem: [], cam, alvo, fov, montar: () => {} });
  return [f([0, 1.5, 1.6], [0, 0.82, 0], 36), f([-0.15, 1.25, 0.55], [-0.2, 0.77, 0.05], 30), f([0.25, 1.25, 0.55], [0.2, 0.77, 0.05], 30), f([0, 1.05, 1.1], [0, 0.92, 0.3], 26), f([0.4, 1.05, 0.5], [0.4, 0.88, -0.2], 34), f([-0.43, 1.1, 0.35], [-0.43, 0.79, -0.22], 26)];
};
