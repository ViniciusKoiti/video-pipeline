// Palco: mesa do cliente, vista de cima com quatro mesas, espetos, pratos e o que cai na mesa. Só posições por t.
import * as THREE from "three";
import { criarObjetos, lugarNoPrato } from "./objetos.js";
import { chaoDeSombra } from "./luz.js";
import { entre, lerp, lim, pulso, voltar, hash } from "./util.js";

export const TOPO = 0.75, PRATO = new THREE.Vector3(0, TOPO, -0.10), MESA_Z = 0.10;
export const BEBIDA = new THREE.Vector3(0.285, TOPO, 0.03), DOCE = new THREE.Vector3(-0.295, TOPO, 0.05);
export const COLS = [-0.72, 0.72], LINHAS = [-0.80, 0.80];
export const MESAS_ALTO = COLS.flatMap((x) => LINHAS.map((z) => [x, z])); // ordem de servir: cima e baixo de cada coluna

export async function montarPalco(scene, M) {
  const o = await criarObjetos();
  const perto = new THREE.Group(), alto = new THREE.Group(); scene.add(perto, alto);
  perto.add(chaoDeSombra());
  const mesa = o.mesa(); mesa.position.z = MESA_Z; perto.add(mesa);
  const cad = o.cadeira(); cad.position.set(0, 0, -0.70); perto.add(cad);
  const prato = o.prato(); prato.position.copy(PRATO); perto.add(prato);
  const guard = o.guardanapo(); guard.position.set(-0.50, TOPO + 0.004, 0.14); guard.rotation.y = 0.25; perto.add(guard);
  const garfo = o.garfo(), faca = o.faca(); scene.add(garfo, faca); // ficam na mesa ou na mão do cliente

  const nobres = Array.from({ length: 16 }, (_, i) => { const m = o.fatia(i); prato.add(m); return m; });
  const baratos = Array.from({ length: 16 }, (_, i) => { const m = o.barato(i); prato.add(m); return m; });
  const solta = o.fatia(1); scene.add(solta); // a fatia de picanha que cai na f4
  const garrafa = o.garrafa(), taca = o.taca(), pudim = o.pudim(); perto.add(garrafa, taca, pudim);
  garrafa.position.copy(BEBIDA); pudim.position.copy(DOCE); taca.position.set(0.25, TOPO, 0.06);
  garrafa.rotation.y = 0.15;

  const espetos = { nobre: o.espetoNobre(), barato: o.espetoBarato() }; scene.add(espetos.nobre, espetos.barato);

  // vista de cima
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), new THREE.MeshStandardMaterial({ roughness: 0.6 }));
  const t = await new THREE.TextureLoader().loadAsync("./pacotes/rodizio-adulto/comida/piso.jpg"); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(5, 5); t.anisotropy = 4;
  piso.material.map = t; piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; alto.add(piso);
  const lugares = MESAS_ALTO.map(([x, z], i) => {
    const lado = z < 0 ? -1 : 1, g = new THREE.Group(); g.position.set(x, 0, z); alto.add(g);
    g.add(o.mesa());
    const c = o.cadeira(); c.position.set(0, 0, lado * 0.74); c.rotation.y = lado < 0 ? 0 : Math.PI; g.add(c);
    const p = o.prato(); p.position.set(0, TOPO, lado * 0.02); g.add(p);
    const gf = o.garfo(), fc = o.faca(); gf.position.set(-0.2, TOPO + 0.004, lado * 0.02 + 0.09 * lado); fc.position.set(0.2, TOPO + 0.004, lado * 0.02 + 0.09 * lado);
    if (lado > 0) { gf.rotation.y = fc.rotation.y = Math.PI; } g.add(gf, fc);
    const comida = new THREE.Group(); p.add(comida);
    for (let k = 0; k < 5; k++) { const l = lugarNoPrato(k * 3 % 12, 0.85), m = o.barato(k + i); m.position.set(l.x, 0.026 + 0.012 * k * 0.4, l.z); m.rotation.y = l.giro; comida.add(m); }
    return { x, z, lado, comida, assento: new THREE.Vector3(x, 0, z + lado * 0.57) };
  });

  const por = (lista, i, t, t0) => { // pedaço i pousa no prato em t0, vindo de 12 cm acima
    const m = lista[i], l = lugarNoPrato(i), k = entre(t, t0 - 0.10, t0 + 0.02); m.visible = t >= t0 - 0.10;
    m.position.set(l.x, l.y + 0.13 * (1 - k * k), l.z); m.rotation.set(l.cai, l.giro, l.cai);
  };
  const sumir = (lista) => lista.forEach((m) => { m.visible = false; });

  const queda = (obj, t0, t) => { // cai do alto e achata no impacto
    const k = entre(t, t0 - 0.28, t0), s = 1 - 0.16 * pulso(t, t0, 0.20);
    obj.visible = t >= t0 - 0.28; obj.position.y = TOPO + 1.35 * (1 - k * k); obj.scale.set(1 + (1 - s) * 0.5, s, 1 + (1 - s) * 0.5);
  };

  function atualizar(t) {
    const cima = t >= M.w0 && t < M.w1; perto.visible = !cima; alto.visible = cima;
    garfo.visible = faca.visible = !cima;
    sumir(nobres); sumir(baratos);
    if (t >= M.IN2 - 0.05 && t < M.IN3) for (let i = 0; i < 13; i++) por(nobres, i, t, M.tLiberasse + ((i + 1) * (M.tMinutos + 0.3 - M.tLiberasse)) / 13);
    if (t >= M.w1) for (let i = 0; i < 16; i++) por(baratos, i, t, M.w1 + ((i + 1) * (M.tPrato + 0.25 - M.w1)) / 17);
    // f4: uma fatia só de picanha sai do espeto e pousa em cima do monte
    const t0 = M.tChega - 0.2, t1 = M.tChega + 0.4; solta.visible = t >= t0 && t < M.fim;
    if (t >= t0) {
      // começa deitada em cima da carne, desde o corte; faz um arco curto acima da legenda e cai: dá para ver a fatia antes de ela sumir atrás do texto
      const solto = t1 - 0.28, k = entre(t, solto, t1), de = espetos.nobre.localToWorld(new THREE.Vector3(0.02, 0.52, -0.065)), ate = new THREE.Vector3(0.012, TOPO + 0.088, PRATO.z + 0.02);
      if (t < t1) {
        const s = k * (t1 - solto), vy = (ate.y - de.y) / (t1 - solto) + 4.9 * (t1 - solto);
        solta.position.lerpVectors(de, ate, k); solta.position.y = de.y + vy * s - 4.9 * s * s;
        solta.rotation.set(lerp(1.2, 0.12, k), lerp(0.4, 2.7, k), lerp(0.8, 0.05, k));
      } else { solta.position.copy(ate); solta.rotation.set(0.12, 2.7, 0.05); }
    }
    queda(garrafa, M.tBebida, t); queda(pudim, M.tSobremesa, t); taca.visible = false;
    lugares.forEach((l, i) => { l.comida.visible = t >= M.SERVE[i]; l.comida.scale.setScalar(Math.max(0.001, voltar(entre(t, M.SERVE[i], M.SERVE[i] + 0.3)))); });
  }
  return { perto, alto, prato, garfo, faca, espetos, garrafa, pudim, lugares, atualizar, hash, lim };
}
