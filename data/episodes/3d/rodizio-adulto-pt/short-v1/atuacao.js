// Atuação: o que o garçom e o cliente fazem em cada fala. Tudo por t, preso às palavras de tempos-final.json.
import * as THREE from "three";
import { piscadas, piscar, sacadas } from "./ator.js";
import { EXP } from "./expressoes.js";
import { TOPO, PRATO, BEBIDA, DOCE } from "./palco.js";
import { VISEMAS } from "./visemas-f6.js";
import { chave, entre, lerp, lim, rad, ruido, suave, pulso } from "./util.js";

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const deLista = (a) => V(a[0], a[1], a[2]);
const ATRAS = 0.0865, FUNDO = 0.030; // do punho ao centro do que a mão fechada segura

// mão fechada em torno de um eixo: "polegar" = para onde aponta o lado do polegar; "dedos" = direção do antebraço
export function segurar(ator, lado, centro, polegar, dedos, polo, pose = "punho", peso = 1) {
  const s = polegar.clone().normalize(), f = dedos.clone().addScaledVector(s, -dedos.dot(s)).normalize();
  const palma = V().crossVectors(f, s).multiplyScalar(lado === "Left" ? 1 : -1);
  ator.alcancar(lado, { pos: centro.clone().addScaledVector(f, -ATRAS).addScaledVector(palma, -FUNDO), dedos: f, palma, polo, peso });
  ator.mao(lado, pose);
  // onde a mão ficou de fato (o braço pode não alcançar): o objeto segue a mão, nunca o contrário
  const b = ator.braco[lado], q = b.mao.getWorldQuaternion(new THREE.Quaternion());
  return b.mao.getWorldPosition(V()).add(b.f.clone().multiplyScalar(ATRAS).applyQuaternion(q)).add(b.palma.clone().multiplyScalar(FUNDO).applyQuaternion(q));
}
// objeto comprido (+Y é a ponta) alinhado ao eixo, com a face larga virada para "frente"
export function alinhar(obj, centro, eixo, frente = V(0, 0, 1)) {
  const y = eixo.clone().normalize(), x = frente.clone().addScaledVector(y, -frente.dot(y)).normalize(), z = V().crossVectors(x, y);
  obj.position.copy(centro); obj.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); obj.updateMatrixWorld(true);
}

const espia = (t, lista) => Object.fromEntries(Object.entries(chave(t, lista.map(([q, e]) => [q, typeof e === "string" ? EXP[e] : e]))));
const soma = (...ps) => { const r = {}; for (const p of ps) for (const [k, w] of Object.entries(p)) r[k] = (r[k] || 0) + w; return r; };

// boca do garçom falando para a câmera na f6; só entra com ?fala=1 (o resultado do teste está no RESULTADO.md)
const FALA = typeof location !== "undefined" && new URLSearchParams(location.search).get("fala") === "1";
function bocaFala(t) {
  const w = {}; let abre = 0;
  for (const [v, a, b, d, p] of VISEMAS) {
    if (t <= a || t >= d) continue;
    const x = p * (t < b ? suave((t - a) / (b - a)) : 1 - suave((t - b) / (d - b)));
    w[v] = Math.max(w[v] || 0, x); if (/aa|_O|_E/.test(v)) abre = Math.max(abre, x * (/aa/.test(v) ? 1 : 0.6));
  }
  w.jawOpen = 0.18 * abre; w.mouthUpperUpLeft = w.mouthUpperUpRight = 0.10 * abre; return w;
}

export function criarAtuacao({ cliente, garcom, palco, M, DUR }) {
  const piscaC = piscadas(DUR, 17, 0.45), piscaG = piscadas(DUR, 91, 0.9), sacC = sacadas(DUR, 5), sacG = sacadas(DUR, 41);
  cliente.base({ Sitting_Idle_Loop: [1, 0] }); const quadril = cliente.ossos.Hips.getWorldPosition(V());
  const PASSADA = 1.3552, CICLO = 1.3333, VEL = PASSADA / CICLO;
  const { nobre, barato } = palco.espetos;
  const carne = () => nobre.localToWorld(V(0, 0.43, 0));
  const rosto = (ator, olhos, expr, pisca, t) => {
    const b = piscar(t, pisca), r = soma(olhos, expr);
    for (const l of ["Left", "Right"]) { r[`eyeBlink${l}`] = Math.max(r[`eyeBlink${l}`] || 0, b); r[`eyeWide${l}`] = (r[`eyeWide${l}`] || 0) * (1 - b); }
    ator.rosto(r);
  };

  // ---------------------------------------------------------------- garçom
  // rota no chão: pontos [x, z]; o tempo do clipe segue a distância, então o pé não desliza
  // acelera na fração "a" do tempo e freia na fração "b": quem anda não parte nem para de uma vez
  const embalo = (k, a, b) => { const v = 1 / (1 - a / 2 - b / 2); return k < a ? (v * k * k) / (2 * a) : k < 1 - b ? v * (k - a / 2) : 1 - (v * (1 - k) * (1 - k)) / (2 * b); };
  const rota = (pts, de, ate, a = 0, b = 0) => {
    const p = pts.map(([x, z]) => new THREE.Vector2(x, z)), c = new THREE.SplineCurve(p), comp = c.getLength();
    const dur = ate - de;
    return (t) => { const k = lim((t - de) / dur), u = a || b ? embalo(k, Math.max(a, 1e-4), Math.max(b, 1e-4)) : k, q = c.getPointAt(u), g = c.getTangentAt(u); return { x: q.x, z: q.y, yaw: Math.atan2(g.x, g.y), dist: comp * u }; };
  };
  const POSTO = { x: 0.60, z: -0.50, yaw: rad(-30) };
  const sai = rota([[0.60, -0.50], [1.15, -0.16], [2.30, 0.60]], M.tNunca + 0.24, M.IN2, 0.28, 0);
  const cruza = rota([[-2.1, 0.02], [2.1, 0.02]], M.w0 - 0.12, M.w1 + 0.1);
  const chega = rota([[1.42, -0.18], [1.09, -0.36], [0.74, -0.47]], M.IN4 - 0.10, M.tChega - 0.22, 0, 0.55);

  function moverGarcom(t) {
    const g = garcom;
    const planoTopo = t >= M.w0 && t < M.w1;
    let onde = { ...POSTO, dist: 0 }, andar = 0;
    if (t >= M.tNunca + 0.24 && t < M.IN2) { onde = sai(t); andar = suave(entre(t, M.tNunca + 0.24, M.tNunca + 0.6)); onde.yaw = lerp(POSTO.yaw, onde.yaw, suave(entre(t, M.tNunca + 0.24, M.tPicanha1 - 0.1))); }
    else if (planoTopo) { onde = cruza(t); andar = 1; }
    else if (t >= M.IN4 - 0.05 && t < M.tChega - 0.2) { onde = chega(t); andar = 1 - suave(entre(t, M.tChega - 0.62, M.tChega - 0.28)); onde.yaw = lerp(onde.yaw, rad(-70), 1 - andar); } // fica de lado para a câmera: de frente, o espeto passava rente ao rosto dele
    else if (t >= M.tChega - 0.2 && t < M.IN5) onde = { x: 0.92, z: -0.42, yaw: POSTO.yaw, dist: 0 }; // plano do prato: ele fica fora do quadro e só o espeto entra
    g.obj.position.set(onde.x, 0, onde.z); g.obj.rotation.y = onde.yaw;
    g.base({ Walk_Formal_Loop: [andar, (onde.dist / PASSADA) * CICLO + 0.1], Idle_Loop: [1 - andar, t] });
    return { onde, andar };
  }

  function atuarGarcom(t, camera) {
    const g = garcom, visivel = t < M.IN3 - 0.02 || (t >= M.w0 && t < M.w1) || (t >= M.IN4 - 0.05 && t < M.sai4) || t >= M.tVolta;
    g.obj.visible = visivel; nobre.visible = visivel && !(t >= M.w0 && t < M.w1); barato.visible = visivel && t >= M.w0 && t < M.w1;
    if (!visivel) return;
    const { andar } = moverGarcom(t);
    const olhoCliente = cliente.ponto("Head", 0, 0.08, 0.06), cam = camera.position.clone();
    const respira = ruido(t, 3);
    const { frente, esq } = g.eixos();
    let baixa = 0, vira = 0, alvo, expr, tr = { inclina: 3 + respira * 0.8, torce: 0, pende: 0 }, opc = { parte: 0.8 };
    // mão esquerda = espeto. Pose de servir: cabo alto, ponta para o prato; pose de levar: espeto em pé
    const SERVE_POS = V(0.47, 1.08, t >= M.IN2 && t < M.IN3 ? 0.05 : -0.115), SERVE_EIXO = V(-0.90, -0.36, 0.04);
    let pos, eixo;
    const levar = () => { const b = g.obj.position; return b.clone().addScaledVector(esq, 0.225).addScaledVector(frente, 0.33).setY(1.17 + 0.012 * Math.sin(andar * t * 9)); };

    if (t < M.IN2) { // f1: meio sorriso, puxa o espeto e vai embora olhando para trás
      const k = suave(entre(t, M.tNunca - 0.04, M.tNunca + 0.50));
      if (t < M.tPicanha1 - 0.08) {
        const perto = SERVE_POS.clone().add(V(0, 0.008 * Math.sin(t * 5), 0));
        // primeiro puxa de lado, baixo, e só depois ergue: assim a carne não passa na frente do rosto do cliente
        pos = perto.clone().lerp(V(0.86, 1.02, 0.10), suave(entre(t, M.tNunca - 0.06, M.tNunca + 0.24))).lerp(levar(), suave(entre(t, M.tNunca + 0.14, M.tNunca + 0.50)));
        eixo = deLista(chave(t, [[M.tNunca - 0.06, SERVE_EIXO.toArray()], [M.tNunca + 0.16, [-0.88, -0.28, 0.30]], [M.tNunca + 0.38, [-0.72, 0.48, 0.42]], [M.tNunca + 0.62, [0.05, 0.97, 0.2]]]));
        tr = { inclina: lerp(21, 2, k), torce: lerp(6, 4, k), pende: lerp(-6, 0, k) }; baixa = 0.085 * (1 - k);
      } else { pos = levar(); eixo = V(0.06, 0.97, 0.0).addScaledVector(frente, 0.10); tr = { inclina: 2, torce: -6, pende: 0 }; }
      alvo = olhoCliente; // a partir do corte ele vira para a câmera (abaixo, depois de inclinar o tronco)
      expr = espia(t, [[0, "alegre"], [M.tNunca - 0.1, "alegre"], [M.tNunca + 0.25, "esperto"], [M.IN2, "esperto"]]);
      opc = { parte: 0.85, maxY: 70, tomba: 4 * k };
    } else if (t < M.IN3) { // f2: serve sem parar e se preocupa, olhando o medidor e o prato
      const passo = (M.tMinutos + 0.3 - M.tLiberasse) / 13, f = ((t - M.tLiberasse) / passo) % 1, corte = t > M.tLiberasse ? Math.sin(Math.PI * lim(f)) : 0;
      const abre = t >= M.tLucro2 - 0.1 ? 1 : 0; pos = SERVE_POS.clone().add(V(0.006 * corte + 0.20 * abre, 0.020 * corte + 0.10 * abre, -0.02 * abre)); eixo = SERVE_EIXO.clone(); baixa = 0.085;
      tr = { inclina: 20 + 1.2 * corte, torce: 6, pende: -6, ombros: 5 * suave(entre(t, M.tNobre2, M.tLucro2)) };
      const alto = V(0.25, 2.25, 1.2), noPrato = V(PRATO.x + 0.05, TOPO, PRATO.z);
      alvo = deLista(chave(t, [[M.IN2, noPrato.toArray()], [M.tNobre2 - 0.1, noPrato.toArray()], [M.tNobre2 + 0.2, alto.toArray()], [M.tNobre2 + 0.85, alto.toArray()], [M.tNobre2 + 1.1, noPrato.toArray()], [M.IN3, noPrato.toArray()]]));
      expr = espia(t, [[M.IN2, "neutro"], [M.tNobre2 - 0.3, "neutro"], [M.tNobre2 + 0.1, "preocupado"], [M.IN3, "preocupado"]]);
    } else if (t < M.w1) { // f3: cruza o salão com o espeto barato
      pos = g.obj.position.clone().addScaledVector(esq, 0.30).addScaledVector(frente, 0.32).setY(1.14); eixo = V(0, 0.30, 0).addScaledVector(frente, 0.75).addScaledVector(esq, 0.55);
      // olha para as mesas de um lado e do outro, no ritmo em que serve; 44° é quanto o alvo sai da frente dele
      const giro = Math.atan2(frente.x, frente.z) - rad(44) * Math.sin((t - M.w0) * 7), cab = g.ponto("Head"); expr = EXP.alegre;
      alvo = V(cab.x + 1.25 * Math.sin(giro), TOPO, cab.z + 1.25 * Math.cos(giro));
    } else if (t < M.IN5) { // f4: volta com a picanha quando já é tarde
      const desce = entre(t, M.tChega - 0.95, M.tChega - 0.24), vai = suave(entre(t, M.tChega + 0.45, M.tChega + 0.95));
      if (t < M.tChega - 0.2) { // chega com o espeto em pé e o inclina para o cliente; o corte seguinte já mostra servindo
        pos = levar().addScaledVector(frente, 0.10).add(V(-0.20 * suave(desce), 0, 0.10 * suave(desce))); eixo = V(0.04, 0.97, 0.16).lerp(V(-0.16, 0.95, 0.24), suave(desce)); tr = { inclina: lerp(3, 10, suave(desce)), torce: 5 * desce, pende: -4 * desce };
      } else { pos = SERVE_POS.clone().add(V(0.17, 0.14, 0.06)).lerp(V(1.05, 1.24, -0.02), vai); eixo = SERVE_EIXO.clone().lerp(V(-0.92, -0.22, 0.22), vai); // sai de lado: erguido, passava rente ao rosto
        tr = { inclina: lerp(20, 6, vai), torce: 5, pende: -5 }; baixa = 0.085 * (1 - vai); }
      alvo = olhoCliente; expr = espia(t, [[M.IN4, "alegre"], [M.tChega, "alegre"], [M.tChega + 0.4, "esperto"]]);
    } else { // f6: de volta com a picanha, na pose do quadro 0
      // durante a fala o espeto fica em pé do lado de fora, acima da legenda; no "isso" desce pelo caminho da f1 ao
      // contrário e termina na pose do quadro 0
      const antes = t < M.tApetite - 0.1, bal = 0.006 * Math.sin((t - DUR) * 5); // cada plano tem a sua folga entre o rosto e a borda
      pos = deLista(chave(t, [[DUR - 0.80, antes ? [0.65, 1.12, -0.02] : [0.72, 1.11, -0.04]], [DUR - 0.34, [0.77, 1.13, 0.05]], [DUR - 0.03, SERVE_POS.toArray()]])).add(V(0, bal, 0));
      eixo = deLista(chave(t, [[DUR - 0.80, antes ? [0.02, 0.70, 0.70] : [0.08, 0.68, 0.72]], [DUR - 0.52, [-0.10, 0.40, 0.90]], [DUR - 0.30, [-0.65, 0.06, 0.75]], [DUR - 0.03, SERVE_EIXO.toArray()]]));
      tr = { inclina: 21, torce: 6, pende: -6 }; baixa = 0.085;
      alvo = cam; vira = suave(entre(t, DUR - 1.05, DUR - 0.15)); // fala para a câmera e vira para o cliente de uma vez só
      expr = espia(t, [[M.IN6, "esperto"], [DUR - 0.7, "esperto"], [DUR - 0.1, "alegre"]]);
      if (FALA) { for (const k2 of Object.keys(expr)) if (/mouth|jaw/.test(k2)) expr[k2] *= 0.35; expr = soma(expr, bocaFala(t)); alvo = cam; }
    }
    if (baixa > 0) { // dobra os joelhos para ficar na altura de quem está sentado, com os pés no lugar
      const pes = ["LeftFoot", "RightFoot"].map((n) => g.ponto(n)); g.obj.position.y = -baixa; g.obj.updateMatrixWorld(true);
      g.pisar("Left", pes[0]); g.pisar("Right", pes[1]);
    }
    g.tronco(tr);
    if (vira > 0) { // com os dois alvos à mesma distância da cabeça já inclinada, a virada tem passo parelho
      const cab = g.ponto("Head", 0, 0.07, 0), longe = olhoCliente.distanceTo(cab);
      alvo = cam.clone().sub(cab).setLength(longe).add(cab).lerp(olhoCliente, vira);
    }
    if (t >= M.tPicanha1 - 0.08 && t < M.IN2) { // entra no plano já virando; em ângulo, porque o cliente ficou quase às costas dele
      const cab = g.ponto("Head", 0, 0.07, 0), giro = Math.atan2(frente.x, frente.z), w = suave(entre(t, M.tPicanha1 - 0.21, M.tPicanha1 + 0.15));
      const ang = (p) => { const v = p.clone().sub(cab), y = Math.atan2(v.x, v.z) - giro; return [Math.atan2(Math.sin(y), Math.cos(y)), Math.atan2(v.y, Math.hypot(v.x, v.z))]; };
      const [yc, pc] = ang(olhoCliente), [yk, pk] = ang(cam), y = giro + lerp(lim(yc, -rad(82), rad(82)), yk, w), p = lerp(pc, pk, w);
      alvo = cab.clone().add(V(Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p)).multiplyScalar(1.5)); opc.olho = cam;
    }
    const olhos = g.olhar(alvo, { ...opc, desvio: sacG(t) });
    eixo.normalize();
    let antebraco = frente.clone().addScaledVector(Yz, 0.12);
    // na descida do fim o espeto passa quase alinhado com o antebraço, e o punho daria meia-volta em 3 quadros; o braço
    // abre para fora nesse trecho
    if (t >= DUR - 0.80) antebraco = deLista(chave(t, [[DUR - 0.80, antebraco.toArray()], [DUR - 0.52, [0.05, -0.7, 0.7]], [DUR - 0.30, [0.45, -0.2, 0.8]], [DUR - 0.03, antebraco.toArray()]]));
    const centro = segurar(g, "Left", pos, eixo, antebraco, esq.clone().multiplyScalar(0.8).addScaledVector(Yz, -0.75));
    const esp = barato.visible ? barato : nobre;
    // a direção final sai da mão (o eixo do punho), para o cabo nunca sair dela
    const b = g.braco.Left, s = V().crossVectors(b.palma, b.f).applyQuaternion(b.mao.getWorldQuaternion(new THREE.Quaternion()));
    alinhar(esp, centro, s, barato.visible ? V(0, 1, 0) : V(0.15, 0.1, 1));
    // mão direita: solta ao lado do corpo, longe do peito
    g.mao("Right", "relaxada");
    rosto(g, olhos, expr, piscaG, t);
  }

  // ---------------------------------------------------------------- cliente
  const MESA_E = V(0.285, TOPO + 0.047, -0.19), MESA_D = V(-0.285, TOPO + 0.047, -0.19);
  const pousar = (lado, pos, k = 1) => { // palma na mesa, dedos para a frente e um pouco para dentro
    const s = lado === "Left" ? 1 : -1;
    cliente.alcancar(lado, { pos, dedos: V(-0.35 * s, 0.0, 0.9), palma: V(-0.1 * s, -1, -0.05), polo: V(0.55 * s, -0.7, -0.35), peso: k });
    cliente.mao(lado, "mesa");
  };
  const talheres = (t, sobe = 0, bate = 0) => { // garfo na esquerda e faca na direita, em pé nos punhos apoiados
    for (const [lado, s, obj] of [["Left", 1, palco.garfo], ["Right", -1, palco.faca]]) {
      const c = V(0.215 * s, TOPO + 0.052 + 0.10 * sobe + 0.02 * bate, -0.165 + 0.02 * sobe), eixo = V(-0.16 * s, 0.95, 0.28);
      const onde = segurar(cliente, lado, c, eixo, V(-0.45 * s, 0.05, 0.85), V(0.5 * s, -0.8, -0.25));
      porTalher(obj, onde, eixo, s);
    }
  };
  const porTalher = (obj, onde, eixo, s) => { alinharTalher(obj, onde, eixo, V(0, 0.2, 1).addScaledVector(V(1, 0, 0), 0.25 * s)); };
  const talherNaMesa = () => {
    palco.garfo.position.set(-0.19, TOPO + 0.003, -0.19); palco.garfo.rotation.set(0, 0, 0);
    palco.faca.position.set(0.19, TOPO + 0.003, -0.19); palco.faca.rotation.set(0, 0, 0);
  };

  function atuarCliente(t, camera) {
    const a = cliente; a.obj.visible = !(t >= M.w0 && t < M.w1);
    if (!a.obj.visible) return;
    a.base({ Sitting_Idle_Loop: [1, t * 0.8] });
    a.obj.rotation.y = 0; a.obj.position.set(-quadril.x, 0.555 - quadril.y, -0.60 - quadril.z); a.obj.updateMatrixWorld(true);
    const r = ruido(t, 1), cam = camera.position.clone(), prato = V(PRATO.x, TOPO + 0.04, PRATO.z);
    const picanha = nobre.visible ? carne() : prato, olhoG = garcom.obj.visible ? garcom.ponto("Head", 0, 0.08, 0.05) : cam;
    let alvo = prato, expr = EXP.neutro, tr = { inclina: 6 + r, torce: 0, pende: 0, ombros: 0 }, opc = {}, maos = "mesa";
    talherNaMesa();
    if (t < M.IN2) { // f1: olhos na picanha; ela vai embora e ele murcha
      const k = suave(entre(t, M.tNunca + 0.1, M.tPicanha1 + 0.1));
      alvo = picanha.clone().add(V(0, 0.13 * (1 - k), 0.12 * (1 - k))); expr = espia(t, [[0, "encantado"], [M.tNunca - 0.05, "encantado"], [M.tNunca + 0.35, "susto"], [M.tPicanha1 + 0.1, "murcho"], [M.IN2, "murcho"]]);
      tr = { inclina: lerp(9, 2, k) + r, torce: lerp(5, 12, k), pende: lerp(2, 5, k), ombros: lerp(2, -7, suave(entre(t, M.tPicanha1 - 0.1, M.tPicanha1 + 0.5))) }; opc = { parte: 0.8, tomba: 8 * k };
    } else if (t < M.tLucro2 - 0.1) { // f2: encantado com o prato enchendo
      alvo = deLista(chave(t, [[M.IN2, picanha.toArray()], [M.IN2 + 0.45, picanha.toArray()], [M.IN2 + 0.75, prato.toArray()], [M.tNobre2, prato.toArray()], [M.tNobre2 + 0.25, olhoG.toArray()], [M.tNobre2 + 0.8, olhoG.toArray()], [M.tNobre2 + 1.0, prato.toArray()]]));
      expr = espia(t, [[M.IN2, "desejo"], [M.IN2 + 0.3, "encantado"], [M.tLucro2, "encantado"]]);
      tr = { inclina: 11 + r, torce: 4 * Math.sin(t * 3.1), pende: 2 * Math.sin(t * 2.3), ombros: 4 }; maos = "talheres"; opc = { parte: 0.75, bate: pulso(t, M.tNobre2, 0.25) };
    } else if (t < M.IN3) { // de cima: o prato transborda de carne nobre
      alvo = t < M.tZerava + 0.35 ? prato : deLista(chave(t, [[M.tZerava + 0.35, prato.toArray()], [M.tZerava + 0.6, cam.toArray()]]));
      expr = espia(t, [[M.tLucro2 - 0.1, "encantado"], [M.tZerava, "surpresa"], [M.tZerava + 0.5, "encantado"], [M.IN3, "encantado"]]);
      tr = { inclina: 12 + r, torce: 3 * Math.sin(t * 2.7), pende: 0, ombros: 4 }; maos = "talheres"; opc = { parte: 0.7 };
    } else if (t < M.w0) { // f3: prato vazio e muita fome
      alvo = deLista(chave(t, [[M.IN3, prato.toArray()], [M.IN3 + 0.28, prato.toArray()], [M.IN3 + 0.55, [1.3, 1.45, 0.9]], [M.tEng + 0.35, [1.3, 1.45, 0.9]], [M.tEng + 0.65, cam.toArray()], [M.w0, cam.toArray()]]));
      expr = espia(t, [[M.IN3, "alegre"], [M.IN3 + 0.8, "desejo"], [M.tEng + 0.6, "encantado"], [M.w0, "encantado"]]);
      tr = { inclina: 9 + r, torce: 0, pende: 2.5 * Math.sin(t * 5.2), ombros: 5 }; maos = "talheres"; opc = { parte: 0.75, bate: Math.abs(Math.sin((t - M.IN3) * 5.2)) * 0.9, aceno: 0 };
    } else if (t < M.IN4) { // o prato enche de barato: mastiga animado e vai pesando
      const cheio = suave(entre(t, M.tPrato - 0.25, M.tPrato + 0.35)), masc = 0.5 + 0.5 * Math.sin(t * 15);
      alvo = deLista(chave(t, [[M.w1, prato.toArray()], [M.w1 + 0.14, prato.toArray()], [M.w1 + 0.34, cam.toArray()], [M.tPrato - 0.2, cam.toArray()], [M.tPrato, prato.toArray()], [M.tPrato + 0.2, prato.toArray()], [M.tPrato + 0.4, cam.toArray()], [M.IN4, cam.toArray()]]));
      expr = soma(espia(t, [[M.w1, "alegre"], [M.tPrato - 0.3, "alegre"], [M.tPrato + 0.25, "cheio"], [M.IN4, "cheio"]]), { cheekPuff: 0.9 * (1 - cheio), jawOpen: 0.07 * masc * (1 - 0.6 * cheio), mouthLeft: 0.18 * masc });
      tr = { inclina: lerp(13, 1, cheio) + r, torce: 0, pende: 0, ombros: lerp(3, 8, cheio) }; maos = "talheres"; opc = { parte: 0.7, bate: (1 - cheio) * masc * 0.4 };
    } else if (t < M.tChega - 0.2) { // f4: a picanha chega e ele quer
      alvo = picanha; expr = espia(t, [[M.IN4, "cheio"], [M.IN4 + 0.35, "cheio"], [M.IN4 + 0.65, { ...EXP.desejo, cheekPuff: 1.25, jawOpen: 0.0 }], [M.tChega, { ...EXP.desejo, cheekPuff: 1.25, jawOpen: 0 }]]);
      tr = { inclina: lerp(-3, 5, suave(entre(t, M.IN4 + 0.3, M.IN4 + 0.8))) + r, torce: 9, pende: 0, ombros: 4 };
    } else if (t < M.tEspaco - 0.25) { // a fatia cai no monte: ele olha para ela, olha para a barriga cheia
      alvo = deLista(chave(t, [[M.tChega - 0.2, [0.15, 1.0, -0.05]], [M.tChega + 0.4, prato.toArray()], [M.tChega + 1.1, prato.toArray()], [M.tChega + 1.35, cam.toArray()]]));
      expr = espia(t, [[M.tChega - 0.2, { ...EXP.desejo, cheekPuff: 1.2 }], [M.tChega + 0.4, { ...EXP.desejo, cheekPuff: 1.2 }], [M.tChega + 0.95, "sofrido"], [M.tChega + 1.35, "cheio"]]);
      tr = { inclina: chave(t, [[M.tChega, 9], [M.tChega + 0.6, 9], [M.tChega + 1.3, -2]]) + r, torce: 0, pende: 0, ombros: 4 }; opc = { parte: 0.7 };
    } else if (t < M.IN5) { // close: bochecha cheia, não com a cabeça e com a mão, suspiro
      const neg = suave(entre(t, M.tEspaco + 0.1, M.tEspaco + 0.4)) * (1 - suave(entre(t, M.tMenos - 0.1, M.tMenos + 0.15)));
      alvo = deLista(chave(t, [[M.tEspaco - 0.25, cam.toArray()], [M.tEspaco + 0.1, cam.toArray()], [M.tEspaco + 0.35, [1.0, 1.4, 0.6]], [M.tMenos - 0.25, [1.0, 1.4, 0.6]], [M.tMenos, cam.toArray()]]));
      expr = espia(t, [[M.tEspaco - 0.25, "cheio"], [M.tEspaco + 0.2, "cheio"], [M.tEspaco + 0.5, "sofrido"], [M.tMenos - 0.15, "cheio"], [M.tMenos + 0.2, "suspiro"], [M.IN5, "murcho"]]);
      tr = { inclina: lerp(-4, 4, suave(entre(t, M.tMenos, M.tMenos + 0.5))) + r, torce: 0, pende: 0, ombros: chave(t, [[M.tEspaco, 8], [M.tMenos, 9], [M.tMenos + 0.45, -6]]) };
      opc = { parte: 0.6, nega: 15 * neg * Math.sin((t - M.tEspaco) * 13) }; maos = "recusa"; opc.k = neg;
    } else if (t < M.tBebida - 0.32) { // f5: recostado, estufado
      alvo = deLista(chave(t, [[M.IN5, prato.toArray()], [M.tFora - 0.1, prato.toArray()], [M.tFora + 0.2, [0.3, 1.9, 1.2]], [M.tBebida - 0.3, [0.3, 1.9, 1.2]]]));
      expr = espia(t, [[M.IN5, "sofrido"], [M.tFora - 0.15, "suspiro"], [M.tFora + 0.25, { ...EXP.preocupado, cheekPuff: 0.8 }], [M.tBebida, { ...EXP.preocupado, cheekPuff: 0.8 }]]);
      tr = { inclina: -5 + 2 * r, torce: 0, pende: 2, ombros: -3 }; opc = { parte: 0.75 };
    } else if (t < M.tFecham - 0.1) { // bebida e sobremesa caem: dois sustos
      const s1 = t < M.tSobremesa - 0.32, t0 = s1 ? M.tBebida : M.tSobremesa, alvoQ = s1 ? V(BEBIDA.x, 0, BEBIDA.z) : V(DOCE.x, 0, DOCE.z);
      const susto = suave(entre(t, t0 - 0.06, t0 + 0.10)), calma = suave(entre(t, t0 + 0.45, t0 + 0.95));
      const segue = suave(entre(t, t0 - 0.28, t0 + 0.16)); // a cabeça vai atrás do objeto em 0,4 s; colada nele, ela dava um tranco
      alvo = alvoQ.setY(lerp(1.5, TOPO + (s1 ? 0.17 : 0.05), segue));
      expr = espia(t, [[t0 - 0.32, s1 ? "preocupado" : "susto"], [t0 - 0.05, "desejo"], [t0 + 0.08, "susto"], [t0 + 0.5, "susto"], [t0 + 0.95, "encantado"]]);
      tr = { inclina: -6 * susto + 5 * calma + r, torce: (s1 ? 8 : -8) * susto, pende: (s1 ? -4 : 4) * susto, ombros: 12 * susto * (1 - calma) }; opc = { parte: 0.8, k: susto * (1 - 0.7 * calma), baixo: lerp(1, 0.42, segue) }; maos = "susto";
    } else if (t < M.IN6) { // olha um, olha o outro, e já sabe quem paga
      alvo = deLista(chave(t, [[M.tFecham - 0.1, [DOCE.x, 0.82, DOCE.z]], [M.tFecham + 0.25, [DOCE.x, 0.82, DOCE.z]], [M.tFecham + 0.5, [BEBIDA.x, 0.92, BEBIDA.z]], [M.tFolga - 0.1, [BEBIDA.x, 0.92, BEBIDA.z]], [M.tFolga + 0.15, cam.toArray()]]));
      expr = espia(t, [[M.tFecham - 0.1, "desejo"], [M.tFolga - 0.1, "desejo"], [M.tFolga + 0.2, "resignado"], [M.IN6, "resignado"]]);
      tr = { inclina: 3 + r, torce: 0, pende: 0, ombros: chave(t, [[M.tFolga - 0.1, 2], [M.tFolga + 0.2, 9], [M.IN6, 0]]) }; opc = { parte: 0.75 };
    } else { // f6: cheio, mas a picanha voltou: termina com a cara e a pose do quadro 0
      const k = suave(entre(t, M.tApetite + 0.45, DUR - 0.25));
      alvo = t < M.tVolta ? cam : deLista(chave(t, [[M.IN6, cam.toArray()], [M.tFixo6, cam.toArray()], [M.tFixo6 + 0.3, picanha.toArray()], [M.tApetite, picanha.toArray()], [M.tApetite + 0.25, cam.toArray()], [M.tApetite + 0.65, cam.toArray()], [M.tApetite + 0.95, picanha.toArray()], [DUR, picanha.clone().add(V(0, 0.13, 0.12)).toArray()]]));
      expr = espia(t, [[M.IN6, "cheio"], [M.tFixo6 + 0.1, "cheio"], [M.tFixo6 + 0.4, { ...EXP.desejo, cheekPuff: 0.65 }], [M.tApetite + 0.02, { ...EXP.desejo, cheekPuff: 0.65 }], [M.tApetite + 0.3, "sofrido"], [M.tApetite + 0.65, "sofrido"], [DUR - 0.35, "encantado"], [DUR, "encantado"]]);
      tr = { inclina: lerp(0, 9, k) + r, torce: lerp(0, 5, k), pende: lerp(0, 2, k), ombros: lerp(5, 2, k) }; opc = { parte: 0.8, nega: 9 * pulso(t, M.tApetite + 0.05, 0.7) * Math.sin((t - M.tApetite) * 14) };
    }
    a.tronco(tr);
    const baixoDemais = opc.baixo ?? (alvo.y < 0.98 ? 0.42 : 1); // olhando o prato, quem desce é o olho: o rosto continua visível
    const olhos = a.olhar(alvo, { parte: 0.75, ...opc, parteP: (opc.parte ?? 0.75) * baixoDemais, desvio: sacC(t) });
    if (maos === "talheres") talheres(t, 0.15, opc.bate || 0);
    else if (maos === "recusa") {
      pousar("Right", MESA_D);
      const k = suave(entre(t, M.tEspaco - 0.25, M.tEspaco + 0.15)) * (1 - suave(entre(t, M.tMenos + 0.15, M.tMenos + 0.55)));
      const on = 0.035 * opc.k * Math.sin((t - M.tEspaco) * 13);
      const p = MESA_E.clone().lerp(V(0.275 + on, 1.06, -0.23), k);
      a.alcancar("Left", { pos: p, dedos: V(lerp(-0.35, 0.10 + on * 4, k), lerp(0.0, 1, k), lerp(0.9, 0.12, k)), palma: V(lerp(-0.1, 0.42, k), lerp(-1, -0.05, k), lerp(-0.05, 0.9, k)), polo: V(0.8, -0.7, -0.2) });
      a.mao("Left", "mesa", "aberta", k);
    } else if (maos === "susto") {
      for (const [lado, s, base] of [["Left", 1, MESA_E], ["Right", -1, MESA_D]]) {
        const k = opc.k, p = base.clone().lerp(V(0.305 * s, 0.985, -0.20), k);
        a.alcancar(lado, { pos: p, dedos: V(lerp(-0.35, 0.25, k) * s, lerp(0.0, 1, k), lerp(0.9, 0.25, k)), palma: V(lerp(-0.1, -0.15, k) * s, lerp(-1, 0, k), lerp(-0.05, 1, k)), polo: V(0.8 * s, -0.7, -0.2) });
        a.mao(lado, "mesa", "aberta", k);
      }
    } else { pousar("Left", MESA_E); pousar("Right", MESA_D); }
    rosto(a, olhos, expr, piscaC, t);
  }

  return { atuarGarcom, atuarCliente, carne };
}
const Yz = V(0, 1, 0);

// talher: o cabo começa em z=0 e a ponta vai para +Z; a mão segura a 4,5 cm do fim do cabo
function alinharTalher(obj, centro, eixo, cima) {
  const z = eixo.clone().normalize(), y = cima.clone().addScaledVector(z, -cima.dot(z)).normalize(), x = V().crossVectors(y, z);
  obj.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); obj.position.copy(centro).addScaledVector(z, -0.045); obj.updateMatrixWorld(true);
}
