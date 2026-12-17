// Estúdio de teste: cada "quadro" é uma foto parada de um personagem (?fotos=nome da lista).
import * as THREE from "three";
import { prepararLuz, pintarFundo, chaoDeSombra } from "./luz.js";
import { carregar } from "./elenco.js";
import { ESTILOS } from "./estilos.js";
import { L, A } from "./util.js";

async function iniciar() {
  const q = new URLSearchParams(location.search);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, L / A, 0.05, 80);
  const luz = await prepararLuz(scene); scene.add(chaoDeSombra());
  const elenco = {};
  for (const nome of (q.get("quem") ?? "garcom,cliente").split(",").filter(Boolean)) {
    const a = elenco[nome] = await carregar(nome, ESTILOS[nome], luz.envOlho); scene.add(a.obj); a.obj.visible = false;
  }
  const { FOTOS } = await import(`./${q.get("lista") || "fotos-elenco"}.js`);
  const fotos = await FOTOS(elenco, THREE, scene);
  const tela = document.createElement("canvas"); tela.width = L; tela.height = A; document.body.appendChild(tela);
  const c = tela.getContext("2d");
  window.total = fotos.length; window.eventos = [];
  window.renderFrame = (f) => {
    const { quem, cam, alvo, fov = 30, montar } = fotos[f];
    for (const [n, a] of Object.entries(elenco)) a.obj.visible = [].concat(quem).includes(n);
    camera.fov = fov; camera.position.set(...cam); camera.lookAt(...alvo); camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
    montar(camera);
    luz.mirar(new THREE.Vector3(...alvo));
    pintarFundo(luz.renderer, luz.fundo, camera, c);
    luz.renderer.clear(); luz.renderer.render(scene, camera); c.drawImage(luz.renderer.domElement, 0, 0);
    return tela.toDataURL("image/jpeg", 0.92);
  };
  window.pronto = true;
}
iniciar().catch((e) => { console.error(e); window.erro = String(e.stack || e); });
