// Bombonière: balcão, parede do fundo com letreiro, prateleiras e pipoqueira acesa, piso e tela do cinema.
import * as THREE from "three";
import { mat, caixa, pintura, pipocas, TAM, CREME, OURO } from "./objetos.js";
import { hash } from "./util.js";

export const TAMPO = 1.02, FUNDO_Z = -2.35;
const luzinha = (cor, f) => new THREE.MeshBasicMaterial({ color: new THREE.Color(cor).multiplyScalar(f) });

export function montarCenario(scene) {
  const g = new THREE.Group(); scene.add(g);
  const balcao = new THREE.Group(); g.add(balcao);
  const sem = (m) => { m.castShadow = false; return m; };
  // balcão
  const pedra = pintura(1024, 512, (c, w, h) => { c.fillStyle = "#3a1a16"; c.fillRect(0, 0, w, h); for (let i = 0; i < 5200; i++) { const q = hash(i); c.fillStyle = q > 0.8 ? "rgba(226,171,110,.30)" : q > 0.4 ? "rgba(20,6,5,.35)" : "rgba(130,60,46,.35)"; c.fillRect(hash(i + 0.3) * w, hash(i + 0.7) * h, 1 + 3 * hash(i + 2), 1 + 3 * hash(i + 3)); } });
  pedra.wrapS = pedra.wrapT = THREE.RepeatWrapping; pedra.repeat.set(3, 1);
  const tampo = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.05, 0.70), mat("#ffffff", { map: pedra, roughness: 0.38 })); tampo.position.set(0, TAMPO - 0.025, 0); tampo.receiveShadow = tampo.castShadow = true; balcao.add(tampo);
  const friso = caixa(3.42, 0.022, 0.72, mat(OURO, { metalness: 0.8, roughness: 0.3 }), 0.004); friso.position.set(0, TAMPO - 0.062, 0); balcao.add(friso);
  const corpo = caixa(3.3, 0.94, 0.58, mat("#7d1013", { roughness: 0.55 }), 0.01); corpo.position.set(0, 0.47, 0); balcao.add(corpo);
  for (let i = -8; i <= 8; i++) { const r = caixa(0.02, 0.8, 0.60, mat(OURO, { metalness: 0.7, roughness: 0.35 }), 0.003); r.position.set(i * 0.2, 0.48, 0); balcao.add(r); }

  // parede do fundo
  const parede = sem(caixa(6.4, 3.3, 0.1, mat("#5a0d10", { roughness: 0.8 }), 0)); parede.position.set(0, 1.65, FUNDO_Z - 0.05); g.add(parede);
  for (let i = -15; i <= 15; i++) { const r = sem(caixa(0.05, 3.3, 0.05, mat(i % 5 ? "#741317" : "#a8742c", { roughness: 0.6, metalness: i % 5 ? 0 : 0.5 }), 0)); r.position.set(i * 0.21, 1.65, FUNDO_Z + 0.02); g.add(r); }
  const movel = sem(caixa(5.4, 0.92, 0.5, mat("#2a1210", { roughness: 0.5 }), 0.01)); movel.position.set(0, 0.46, FUNDO_Z + 0.28); g.add(movel);
  // letreiro com lâmpadas
  const letreiro = new THREE.Group(); g.add(letreiro);
  const placa = sem(caixa(1.75, 0.46, 0.08, mat("#fff0d2", { emissive: "#ffdfa8", emissiveIntensity: 0.75, map: pintura(1400, 368, (c, w, h) => { c.fillStyle = "#fff1d6"; c.fillRect(0, 0, w, h); c.fillStyle = "#a80f15"; c.font = "900 262px Cena"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("PIPOCA", w / 2, h / 2 + 12); }) }), 0));
  placa.material.emissiveMap = placa.material.map; placa.position.set(0, 2.42, FUNDO_Z + 0.16); letreiro.add(placa);
  const lamp = new THREE.SphereGeometry(0.021, 12, 8), acesa = luzinha("#ffd58a", 4.2);
  const por = (x, y, z) => { const m = new THREE.Mesh(lamp, acesa); m.position.set(x, y, z); letreiro.add(m); };
  for (let i = 0; i <= 14; i++) { const x = -0.93 + (1.86 * i) / 14; por(x, 2.70, FUNDO_Z + 0.2); por(x, 2.14, FUNDO_Z + 0.2); } for (let i = 1; i < 4; i++) { por(-0.93, 2.14 + 0.14 * i, FUNDO_Z + 0.2); por(0.93, 2.14 + 0.14 * i, FUNDO_Z + 0.2); }
  // prateleiras com copos listrados
  for (const [cx, ys] of [[-1.55, [1.28, 1.68, 2.08]], [1.9, [1.68, 2.08]]]) for (const y of ys) {
    const p = sem(caixa(1.1, 0.03, 0.26, mat("#c98a35", { metalness: 0.6, roughness: 0.35 }), 0.004)); p.position.set(cx, y, FUNDO_Z + 0.2); g.add(p);
    for (let i = 0; i < 6; i++) { const alto = 0.13 + 0.10 * hash(i + cx + y), m = sem(new THREE.Mesh(new THREE.CylinderGeometry(0.060, 0.045, alto, 24), mat(["#d3262b", CREME, "#e7b33f"][Math.floor(hash(i * 3 + y * 7) * 3)], { roughness: 0.5 }))); m.position.set(cx - 0.44 + i * 0.176, y + 0.015 + alto / 2, FUNDO_Z + 0.2); g.add(m); }
    const fita = sem(new THREE.Mesh(new THREE.BoxGeometry(1.08, 0.008, 0.01), luzinha("#ffc77a", 2.6))); fita.position.set(cx, y - 0.02, FUNDO_Z + 0.32); g.add(fita);
  }
  // pipoqueira
  const q = new THREE.Group(); q.position.set(0.93, 0.92, FUNDO_Z + 0.36); g.add(q);
  const rub = mat("#c4151b", { roughness: 0.35 }), our = mat(OURO, { metalness: 0.8, roughness: 0.3 });
  const bloco = (w, h, d, m, x, y, z) => { const c = sem(caixa(w, h, d, m, 0.008)); c.position.set(x, y, z); q.add(c); };
  bloco(0.82, 0.16, 0.52, rub, 0, 0.08, 0); bloco(0.86, 0.17, 0.56, rub, 0, 0.99, 0); bloco(0.88, 0.02, 0.58, our, 0, 0.90, 0); bloco(0.84, 0.02, 0.54, our, 0, 0.165, 0);
  for (const x of [-0.39, 0.39]) for (const z of [-0.24, 0.24]) bloco(0.028, 0.74, 0.028, our, x, 0.53, z);
  const fundo = sem(new THREE.Mesh(new THREE.PlaneGeometry(0.78, 0.74), new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffc56e").multiplyScalar(1.5) }))); fundo.position.set(0, 0.53, -0.22); q.add(fundo);
  const panela = sem(new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.10, 0.14, 32), mat("#d8d9dc", { metalness: 0.9, roughness: 0.25 }))); panela.position.set(0, 0.70, 0); q.add(panela);
  const lista = []; for (let i = 0; i < 420; i++) { const x = (hash(i) - 0.5) * 0.74, z = (hash(i + 0.5) - 0.5) * 0.44; lista.push({ p: [x, 0.18 + (0.24 - 0.55 * x * x) * hash(i + 7) ** 0.35, z], s: 0.017 * (0.9 + 0.4 * hash(i + 3)), r: [hash(i) * 6, hash(i + 1) * 6, 0] }); } q.add(pipocas(lista));
  const lum = new THREE.PointLight("#ffb765", 3.2, 4.5, 1.8); lum.position.set(0, 0.6, 0.55); q.add(lum);
  const faro = new THREE.PointLight("#ffd9a0", 2.2, 4, 1.8); faro.position.set(-0.4, 2.3, FUNDO_Z + 0.7); g.add(faro);

  // piso: carpete vinho do lado do público, some na foto da sala; ladrilho escuro do lado do atendente
  const tapete = new THREE.Mesh(new THREE.CircleGeometry(4.2, 64), mat("#ffffff", { transparent: true, roughness: 0.95, map: pintura(1024, 1024, (c, w, h) => {
    c.fillStyle = "#7a1418"; c.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) { c.save(); c.translate((i + 0.5) * 64, (j + 0.5) * 64); c.rotate(Math.PI / 4); c.fillStyle = (i + j) % 2 ? "#8f1b1e" : "#64100f"; c.fillRect(-16, -16, 32, 32); c.restore(); }
    c.globalCompositeOperation = "destination-in"; const r = c.createRadialGradient(w / 2, h / 2, w * 0.30, w / 2, h / 2, w * 0.5); r.addColorStop(0, "#000"); r.addColorStop(1, "transparent"); c.fillStyle = r; c.fillRect(0, 0, w, h);
  }) })); tapete.rotation.x = -Math.PI / 2; tapete.position.set(0, 0.006, 0.6); tapete.receiveShadow = true; g.add(tapete);
  const ladrilho = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 2.1), mat("#2b1c1a", { roughness: 0.45 })); ladrilho.rotation.x = -Math.PI / 2; ladrilho.position.set(0, 0.010, -1.32); ladrilho.receiveShadow = true; g.add(ladrilho);

  // tela do cinema: só no plano do ingresso
  const tela = new THREE.Group(); scene.add(tela);
  const quadro = pintura(1600, 860, (c, w, h) => {
    const f = c.createRadialGradient(w / 2, h / 2, 60, w / 2, h / 2, w * 0.62); f.addColorStop(0, "#fffdf4"); f.addColorStop(1, "#f0d7a4"); c.fillStyle = f; c.fillRect(0, 0, w, h);
    c.strokeStyle = "#54301f"; c.lineWidth = 10; c.beginPath(); c.moveTo(0, h / 2); c.lineTo(w, h / 2); c.moveTo(w / 2, 0); c.lineTo(w / 2, h); c.stroke(); c.lineWidth = 16; for (const r of [250, 330]) { c.beginPath(); c.arc(w / 2, h / 2, r, 0, 7); c.stroke(); }
    c.fillStyle = "#54301f"; c.beginPath(); c.moveTo(w / 2 - 80, h / 2 - 125); c.lineTo(w / 2 + 145, h / 2); c.lineTo(w / 2 - 80, h / 2 + 125); c.closePath(); c.fill();
  });
  const lona = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 2.47), new THREE.MeshBasicMaterial({ map: quadro, color: new THREE.Color("#ffffff").multiplyScalar(1.5) })); lona.rotation.y = Math.PI; tela.add(lona);
  const moldura = sem(caixa(4.9, 2.75, 0.1, mat("#120a0a", { roughness: 0.9 }), 0)); moldura.position.z = 0.06; tela.add(moldura);
  tela.position.set(0, 2.35, 7.2); tela.visible = false;
  return { g, balcao, letreiro, tela, tampo, TAM };
}
