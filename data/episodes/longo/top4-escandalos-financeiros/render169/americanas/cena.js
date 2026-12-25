import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { build } from "./cenarios.js";

const W = 1920,
  H = 1080,
  FPS = 24;
// 16:9: a câmera ortográfica abre MW vezes mais largura (a altura visível cai); o resto dos planos fica igual
const MW = Number(new URLSearchParams(location.search).get("mw") || 1.9);
const clamp = (x) => Math.min(1, Math.max(0, x)),
  lerp = (a, b, k) => a + (b - a) * k;
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const ease = (t, a, b) => {
  let k = ramp(t, a, b);
  return k * k * (3 - 2 * k);
};
const blend = (a, b, t) => a.map((x, i) => lerp(x, b[i], t));
const norm = (s) =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");
const worldMat = new T.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.72,
  metalness: 0.045,
});

function batch(root) {
  root.updateWorldMatrix(true, true);
  const inverse = root.matrixWorld.clone().invert(),
    sets = new Map(),
    drop = [];
  function visit(n) {
    if (!n.visible) return;
    if (n.userData.mobile) {
      if (!n.getObjectByProperty("isSkinnedMesh", true)) batch(n);
      return;
    }
    if (n.isMesh && !n.isSkinnedMesh && !Array.isArray(n.material)) {
      let original = n.material,
        colored = original.isMeshStandardMaterial && !original.map;
      let key = colored ? worldMat : original;
      let geom = n.geometry.index
        ? n.geometry.toNonIndexed()
        : n.geometry.clone();
      geom.applyMatrix4(inverse.clone().multiply(n.matrixWorld));
      geom.clearGroups();
      if (colored) {
        let cols = new Float32Array(geom.attributes.position.count * 3);
        for (let k = 0; k < cols.length; k += 3)
          original.color.toArray(cols, k);
        geom.setAttribute("color", new T.BufferAttribute(cols, 3));
        geom.deleteAttribute("uv");
      }
      if (!sets.has(key)) sets.set(key, []);
      sets.get(key).push(geom);
      drop.push(n);
    }
    n.children.forEach(visit);
  }
  root.children.forEach(visit);
  drop.forEach((n) => n.removeFromParent());
  for (let [mat, geos] of sets) {
    let geo = mergeGeometries(geos);
    if (!geo) throw Error("Falha ao agrupar malhas");
    let m = new T.Mesh(geo, mat);
    m.castShadow = mat === worldMat;
    m.receiveShadow = true;
    root.add(m);
    geos.forEach((a) => a.dispose());
  }
}
// Preserve animated descendants when their solid mesh parent is replaced by a batch.
// All such descendants live in groups in this episode.
async function init() {
  await Promise.all(
    [
      ["Lato", "Lato-Black.ttf", "900"],
      ["Roboto Condensed", "RobotoCondensed-Bold.ttf", "700"],
    ].map(async ([n, p, w]) =>
      document.fonts.add(
        await new FontFace(n, "url(fontes/" + p + ")", { weight: w }).load(),
      ),
    ),
  );
  const phrases = await (await fetch("legenda.json")).json();
  const ritmo = await (await fetch("ritmo.json")).json();
  const NOS = ritmo.nos;
  const tempoLogico = (tau) => {
    if (tau <= NOS[0][1]) return NOS[0][0];
    for (let i = 1; i < NOS.length; i++) {
      if (tau <= NOS[i][1]) {
        const [l0, o0] = NOS[i - 1],
          [l1, o1] = NOS[i];
        return l0 + ((tau - o0) / (o1 - o0)) * (l1 - l0);
      }
    }
    return NOS[NOS.length - 1][0];
  };
  const scenes = Array.from({ length: 8 }, (_, i) =>
    phrases.filter((p) => p.scene === i + 1),
  );
  const A = (s, j) => scenes[s - 1][j].start;
  const word = (s, j, w) => {
    let p = scenes[s - 1][j],
      item = p.words.find((x) => norm(x.text) === norm(w));
    return item ? p.start + item.start_ms / 1000 : p.start;
  };
  const q = new URLSearchParams(location.search),
    scale = +(q.get("scale") || 1);
  const renderer = new T.WebGLRenderer({
    antialias: true,
    alpha: true,
    preserveDrawingBuffer: true,
    powerPreference: "high-performance",
  });
  renderer.setSize(W * scale, H * scale, false);
  renderer.setClearColor(0, 0);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  const canvas = document.createElement("canvas");
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext("2d", { alpha: false });
  ctx.imageSmoothingQuality = "high";
  let scene = new T.Scene(),
    camera = new T.OrthographicCamera(-4, 4, 8, -8, 0.1, 100);
  scene.add(new T.HemisphereLight(0xfff3d8, 0xa4b2b8, 1.47));
  let key = new T.DirectionalLight(0xffecd3, 2.28);
  key.position.set(-5, 10, 6);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  Object.assign(key.shadow.camera, {
    left: -8,
    right: 8,
    top: 9,
    bottom: -8,
    near: 0.1,
    far: 35,
  });
  key.shadow.bias = -0.00055;
  key.shadow.normalBias = 0.021;
  scene.add(key);
  let rim = new T.DirectionalLight(0xb6d4ec, 1.05);
  rim.position.set(4, 5, -7);
  scene.add(rim);
  let floor = new T.Mesh(
    new T.PlaneGeometry(200, 200),
    new T.ShadowMaterial({ opacity: 0.19 }),
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.565;
  floor.receiveShadow = true;
  scene.add(floor);
  let sets = await build(scene);
  let {
    fire,
    vault,
    logic,
    tag,
    stamp,
    auditDesk,
    room,
    marketSet,
    courtSet,
    closingSet,
    list,
  } = sets;
  let stages = [
    fire,
    vault,
    logic,
    tag,
    stamp,
    auditDesk,
    room,
    marketSet,
    courtSet,
    closingSet,
  ];
  stages.forEach((s) => batch(s.g));
  const bg = ctx.createRadialGradient(560, 240, 90, 960, 560, 1500);
  bg.addColorStop(0, "#fff9e9");
  bg.addColorStop(0.62, "#e9e4d9");
  bg.addColorStop(1, "#cbc9c0");
  function view(v) {
    let [x, y, z, width, yaw, pitch] = v;
    width *= MW;
    camera.left = -width / 2;
    camera.right = width / 2;
    camera.top = ((width / 2) * H) / W;
    camera.bottom = -camera.top;
    camera.updateProjectionMatrix();
    let a = (yaw * Math.PI) / 180,
      b = (pitch * Math.PI) / 180;
    camera.position.set(
      x + 23 * Math.sin(a) * Math.cos(b),
      y + 23 * Math.sin(b),
      z + 23 * Math.cos(a) * Math.cos(b),
    );
    camera.lookAt(x, y, z);
    camera.updateMatrixWorld();
  }
  function title(small, lines, t, appear, largeColor = "#263845", painel = false) {
    const k = ease(t, appear, appear + 0.24);
    ctx.save();
    ctx.globalAlpha = k;
    ctx.translate(0, 13 * (1 - k));
    let xx = 90,
      yy = 96;
    if (painel) {
      // versão 16:9: fundo de papel atrás do título, para ele não se perder no telhado vermelho
      ctx.save();
      ctx.shadowColor = "rgba(40,30,20,0.28)";
      ctx.shadowBlur = 22;
      ctx.shadowOffsetY = 6;
      ctx.fillStyle = "rgba(255,247,232,0.92)";
      ctx.beginPath();
      ctx.roundRect(xx - 34, yy - 12, 900, lines.length * 88 + 154, 18);
      ctx.fill();
      ctx.restore();
    }
    ctx.fillStyle = "#ba4038";
    ctx.fillRect(xx, yy, 74, 9);
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.font = 'bold 46px "Roboto Condensed",sans-serif';
    ctx.fillStyle = "#7c372e";
    ctx.lineJoin = "round";
    ctx.lineWidth = 12;
    ctx.strokeStyle = "#fff7e8";
    ctx.strokeText(small, xx, yy + 35, 853);
    ctx.fillText(small, xx, yy + 35, 853);
    let fs = lines.length > 1 ? 91 : 103;
    ctx.fillStyle = largeColor;
    lines.forEach((line, i) => {
      ctx.font = "900 " + fs + 'px "Lato",sans-serif';
      let width = ctx.measureText(line).width;
      ctx.font =
        "900 " + Math.min(fs, (fs * 850) / width) + 'px "Lato",sans-serif';
      ctx.strokeText(line, xx, yy + 91 + i * (fs * 0.97));
      ctx.fillText(line, xx, yy + 91 + i * (fs * 0.97));
    });
    ctx.restore();
  }
  function agrupar(itens) {
    ctx.font = "900 52px Lato,sans-serif";
    const largura = (a, b) => {
      const ws = itens.slice(a, b).map((w) => w.text.toLocaleUpperCase("pt-BR"));
      return ws.reduce((s, w) => s + ctx.measureText(w).width, 0) + 15 * (ws.length - 1);
    };
    const grupos = [];
    let ini = 0;
    for (let j = 0; j < itens.length; j++) {
      if (j > ini && (j - ini === 3 || largura(ini, j + 1) > 1500)) {
        grupos.push({ ini, fim: j });
        ini = j;
      }
    }
    if (itens.length) grupos.push({ ini, fim: itens.length });
    return grupos;
  }
  function caption(t) {
    let p = phrases.find((p) => t >= p.start && t < p.end + 0.08);
    if (!p) return;
    let ms = (t - p.start) * 1000,
      idx = 0;
    const itens = p.exibe || p.words;
    itens.forEach((w, i) => {
      if (w.start_ms <= ms) idx = i;
    });
    const grupo = agrupar(itens).find((g) => idx >= g.ini && idx < g.fim) || { ini: 0, fim: 3 };
    let first = grupo.ini,
      words = itens
        .slice(grupo.ini, grupo.fim)
        .map((w) => w.text.toLocaleUpperCase("pt-BR"));
    if (p.start === A(7, 0)) {
      words = ["JANEIRO", "DE", "2023."];
      first = 0;
      idx = Math.min(idx, 2);
    }
    let size = 52;
    ctx.font = "900 " + size + "px Lato,sans-serif";
    let gap = 15,
      total =
        words.reduce((sum, w) => sum + ctx.measureText(w).width, 0) +
        gap * (words.length - 1);
    if (total > 1500) {
      size = Math.floor((size * 1500) / total);
      ctx.font = "900 " + size + "px Lato,sans-serif";
      total =
        words.reduce((sum, w) => sum + ctx.measureText(w).width, 0) +
        gap * (words.length - 1);
    }
    let cx = 960,
      y = 1010;
    ctx.fillStyle = "rgba(26,41,49,.94)";
    ctx.beginPath();
    ctx.roundRect(
      cx - total / 2 - 26,
      y - size - 10,
      total + 52,
      size + 34,
      13,
    );
    ctx.fill();
    let x = cx - total / 2;
    ctx.textAlign = "left";
    ctx.textBaseline = "alphabetic";
    words.forEach((w, i) => {
      ctx.fillStyle = first + i === idx ? "#ffce79" : "#fff7e8";
      ctx.fillText(w, x, y);
      x += ctx.measureText(w).width + gap;
    });
  }
  function callout(text, pos, right) {
    let ndc = new T.Vector3(...pos).project(camera),
      x = ((ndc.x + 1) * W) / 2,
      y = ((1 - ndc.y) * H) / 2;
    let bx = right ? Math.min(x + 50, 1700) : Math.max(82, x - 240),
      by = Math.max(110, y - 130);
    let width = 200;
    ctx.strokeStyle = "#a33c35";
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(bx + width * 0.5, by + 52);
    ctx.stroke();
    ctx.fillStyle = "#a33c35";
    ctx.fillRect(bx, by, width, 58);
    ctx.fillStyle = "#fff5dc";
    ctx.font = 'bold 42px "Roboto Condensed",sans-serif';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(text, bx + width / 2, by + 29);
  }
  function selo() {
    ctx.save();
    ctx.fillStyle = "#a33c35";
    ctx.beginPath();
    ctx.roundRect(90, 28, 230, 48, 10);
    ctx.fill();
    ctx.fillStyle = "#fff5dc";
    ctx.font = 'bold 30px "Roboto Condensed",sans-serif';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("CASO REAL", 205, 53);
    ctx.restore();
  }
  function frame(t) {
    let stage,
      v,
      heading = null,
      leader = null;
    if (t < A(1, 3)) {
      stage = fire;
      v = blend(
        [0.15, 0.94, 0.32, 9.3, 25, 31],
        [0.34, 1.15, 0.44, 8.4, 18, 26],
        ease(t, 0, 7),
      );
      fire.vehicle.position.x = lerp(
        -8,
        8,
        ease(t, A(1, 2) - 0.7, A(1, 3) + 0.45),
      );
      fire.flames.forEach((m, i) => {
        let f = 0.8 + 0.22 * Math.sin(t * 7 + i * 1.72);
        m.scale.set(1.28, f * (1.09 + (i % 4) * 0.23), 1.25);
        m.rotation.y = t * 1.1 + i;
      });
      fire.smoke.forEach((m, i) => {
        let f = (t * 0.31 + i / fire.smoke.length) % 1,
          r = 0.87 + f * 1.55;
        m.position.set(
          0.49 + f * 0.96 + 0.16 * Math.sin(i + 3 * f),
          1.95 + 2.32 * f,
          0.04 + 0.19 * Math.sin(i * 3),
        );
        m.scale.set(r, r, 1);
        m.material.rotation = 0.4 * Math.sin(i + t * 0.7);
        m.material.opacity = 0.85 * Math.sin(Math.PI * f) ** 0.65;
      });
      heading = ["COMO SUMIR COM", ["R$ 20 BILHÕES?"], -1];
    } else if (t < 14) {
      stage = vault;
      v = blend(
        [0.1, 1.22, 0.0, 7.75, 27, 27],
        [0.75, 1.36, 0.36, 6.1, 18, 18],
        ease(t, A(1, 3), 14),
      );
      vault.wheel.rotation.z = -0.85 * ease(t, A(1, 3), A(1, 4));
      vault.lamp.visible = t >= A(1, 4);
      if (t >= A(1, 4)) heading = ["CONTRATO", ["SALVO ✓"], A(1, 4)];
      else heading = ["E O", ["BANCO?"], A(1, 3)];
    } else if (t < A(3, 2)) {
      stage = logic;
      let wide = ease(t, 14, A(2, 3) + 0.9);
      v = blend(
        [-2.65, 0.9, 0.42, 5.7, 18, 25],
        [0.0, 1.03, 0.22, 10.75, 15, 26],
        wide,
      );
      v = blend(v, [1.2, 1.2, 0.0, 6.4, 14, 22], ease(t, 30.8, 33.2));
      let departure = ease(t, A(3, 0), A(3, 0) + 1.7);
      logic.hauler.position.x =
        -3.28 - 3.8 * (1 - ease(t, 13.7, 15.9)) + 11.3 * departure;
      const lane = ease(t, A(3, 0), A(3, 0) + 0.66);
      const travelX = 11.3 * departure, travelZ = 2.19 * lane;
      logic.hauler.position.z = 0.5 + travelZ;
      logic.hauler.rotation.y = 0.12 - 0.55 * Math.sin(lane * Math.PI);
      logic.paid.position.set(-3.04 + travelX, 2.20, 0.67 + travelZ);
      logic.bankModel.visible = t >= A(2, 3);
      logic.bankModel.position.z = lerp(
        -4,
        -0.49,
        ease(t, A(2, 3), A(2, 3) + 0.82),
      );
      logic.boxes.forEach((b, j) => {
        let k = ease(t, 15.15 + j * 0.67, 16.38 + j * 0.67);
        b.visible = t > 15.15 + j * 0.67;
        b.position.set(
          lerp(logic.hauler.position.x - 0.65, -1.6 + (j % 2) * 0.64, k),
          0.07 + 0.65 * (1 - k) + 0.84 * Math.sin(k * Math.PI) + Math.floor(j / 2) * 0.53 * k,
          lerp(1.16, 1.33, k),
        );
        b.scale.setScalar(0.8);
      });
      logic.notes.forEach((b, j) => {
        let a = A(2, 4) + j * 0.19,
          k = ease(t, a, a + 0.98);
        b.visible = t >= a;
        b.position.set(
          lerp(-0.05, -3.65, k) + travelX,
          0.61 + 0.97 * k + Math.sin(k * Math.PI) * 1.04 + j * 0.14,
          lerp(-0.27, 0.78, k) + travelZ,
        );
        b.rotation.y = -0.1 + k * 0.25;
      });
      logic.bill.visible = t >= word(2, 4, "cobra");
      let k = ease(t, word(2, 4, "cobra"), word(2, 4, "cobra") + 1.4);
      logic.bill.position.set(
        0.12 + 2.65 * k,
        0.71 + Math.sin(k * Math.PI) * 1.4,
        0.44 + k * 0.55,
      );
      logic.bill.rotation.set(0.54, -0.28 + 0.42 * k, 0);
      logic.paid.visible = t >= A(2, 4) + 0.95;
      logic.receive.visible = t >= A(2, 1) && t < A(2, 4);
      logic.coin.visible = logic.receive.visible;
      logic.pay.visible = t >= A(2, 2);
      heading =
        t < A(2, 3)
          ? ["CHOCOLATE", ["A PRAZO"], 14]
          : t < A(2, 5)
            ? ["PAGA AGORA", ["COBRA DEPOIS"], A(2, 3)]
            : ["RISCO", ["SACADO"], A(2, 5)];
    } else if (t < 42) {
      stage = tag;
      v = blend(
        [0.03, 3.19, 0.36, 5.13 - 0.6 * ease(t, 33.3, 39.4), 21, 22],
        [0, 1.77, 0.12, 7.5, 24, 19],
        ease(t, 39.48, 41.48),
      );
      let put = ease(t, word(3, 3, "etiqueta") - 0.35, A(3, 4) + 0.23),
        fall = ease(t, A(3, 5) + 0.28, A(3, 5) + 1.34);
      tag.room.lid.rotation.x =
        -1.48 * ease(t, 39.34, 39.9) * (1 - ease(t, 41.18, 41.59));
      tag.doc.position.y = 3.53 - fall * 2.55;
      tag.doc.position.z = 0.49 - 0.38 * fall;
      tag.doc.rotation.z = -0.1 - fall * 0.57;
      tag.doc.rotation.x = -0.3 + fall * 0.9;
      tag.arm.rotation.z = -0.18 * (1 - ease(t, 33.5, 36.7));
      tag.sticker.visible = t > word(3, 3, "etiqueta") - 0.38;
      tag.sticker.position.y = 0.213 + 1.02 * (1 - put);
      tag.arm.visible = t < 39.4;
      tag.arm.position.set(
        lerp(1.42, -0.09, ease(t, A(3, 2), 35.2)),
        3.93 + 0.5 * (1 - ease(t, 33.3, 35.4)) + 1.06 * (1 - put) + 1.65 * ease(t, 38.69, 39.64),
        0.51,
      );
      heading = null;
    } else if (t < 57) {
      stage = stamp;
      let tillCut = t >= A(4, 4);
      v = tillCut
        ? blend(
            [2.03, 0.62, 0.08, 3.49, 22, 22],
            [2.12, 0.55, 0.21, 3.1, 15, 20],
            ease(t, A(4, 4), 57),
          )
        : t < A(4, 3)
          ? blend(
              [-0.28, 1.02, -0.18, 9.4, 29, 30],
              [0.01, 0.7, 0.32, 8.8, 15, 41],
              ease(t, 43.6, 47.4),
            )
          : blend(
              [-1.52, 1.59, -0.59, 5.8, 16, 20],
              [-1.7, 2.02, -0.8, 5.43, 20, 24],
              ease(t, A(4, 3), A(4, 4)),
            );
      let impacts = [0, 0.78, 1.56, 2.34].map((k) => A(4, 2) + 0.28 + k);
      let index = Math.min(3, impacts.filter((a) => t > a + 0.2).length);
      let cur = impacts[index],
        next = clamp((t - (cur - 0.35)) / 0.35),
        down = Math.max(0, 1 - Math.abs(t - cur) / 0.31);
      let prev = stamp.docs[Math.max(0, index - 1)].position,
        goal = stamp.docs[index].position;
      stamp.stamp.position.set(
        lerp(prev.x, goal.x, next),
        0.17 + 0.84 * (1 - down) + 0.9 * ease(t, 49.85, 50.3),
        lerp(prev.z, goal.z, next),
      );
      stamp.stamp.visible = t < 50.4;
      stamp.marks.forEach((o, j) => (o.visible = t >= impacts[j]));
      let b = ease(t, A(4, 2), A(4, 3) + 0.75);
      stamp.balloon.scale.setScalar(0.02 + 0.95 * b);
      let k = ease(t, A(4, 4), A(4, 5) + 0.75);
      stamp.coin.position.set(
        1.06 + 1.2 * k,
        0.3 - 0.22 * ease(t, 55.25, 55.82),
        0.78 + Math.sin(k * Math.PI) * 0.16,
      );
      stamp.coin.rotation.set(
        0.05 + 0.07 * Math.sin(t * 28) * (1 - k),
        2.15 * k,
        (Math.PI / 2) * (1 - ease(t, 55.25, 55.82)),
      );
      heading =
        t < A(4, 2)
          ? ["E O", ["LUCRO?"], 42]
          : t < A(4, 4)
            ? null
            : ["NO CAIXA?", ["NEM UMA MOEDA", "A MAIS."], A(4, 4), true];
    } else if (t < 72) {
      stage = auditDesk;
      const pull = ease(t, word(5, 2, "tirar") - 0.1, word(5, 2, "tirar") + 1.08),
        drop = ease(t, 67.36, 68.54),
        arrive = ease(t, 68.2, 69.6),
        flight = ease(t, A(5, 0) + 0.75, A(5, 0) + 3.55),
        lupa = ease(t, 69.2, 71.3);
      v = blend(
        [-0.1, 3.3, 0.0, 6.1, 18, 42],
        [0.6, 3.25, 0.1, 5.4, 14, 46],
        ease(t, 57, 70),
      );
      auditDesk.room.piles.forEach((p) => (p.scale.y = 0.45 + 0.55 * ease(t, 57, 70)));
      auditDesk.env.visible = t >= A(5, 0) + 0.75 && t < A(5, 0) + 3.7;
      auditDesk.env.position.set(
        lerp(1.5, -1.95, flight),
        3.25 + 0.9 * Math.sin(Math.PI * flight) + 0.2 * flight,
        0.4 + 0.1 * flight,
      );
      auditDesk.strip.visible = drop < 0.99;
      auditDesk.strip.position.set(
        1.55 - 1.0 * pull,
        3.36 + 0.2 * pull - 2.45 * drop,
        -0.25 + 0.3 * pull,
      );
      auditDesk.strip.rotation.z = 0.5 * drop;
      auditDesk.letter.visible = t >= 68.2;
      auditDesk.letter.position.set(
        lerp(-2.1, 1.85, arrive),
        lerp(3.5, 3.22, arrive) + 1.3 * Math.sin(Math.PI * arrive),
        lerp(0.45, -0.3, arrive) + 1.7 * Math.sin(Math.PI * arrive),
      );
      auditDesk.letter.rotation.set(0.0, 0.0, 0.0);
      auditDesk.okStamp.visible = t >= A(5, 4) - 0.1;
      auditDesk.okStamp.scale.setScalar(0.6 + 0.4 * ease(t, A(5, 4) - 0.1, A(5, 4) + 0.2));
      auditDesk.lens.visible = true;
      const passagem = clamp((t - 69.5) / 0.7);
      auditDesk.lens.position.set(2.2 - 0.6 * Math.sin(Math.PI * passagem), 3.5, -0.9 + 0.6 * Math.sin(Math.PI * passagem));
      heading =
        t < A(5, 1)
          ? ["AUDITORIA", ["PERGUNTA AOS BANCOS"], A(5, 0)]
          : t < A(5, 2)
            ? ["SEGUNDO A INVESTIGAÇÃO DA", ["POLÍCIA FEDERAL"], A(5, 1)]
            : t < A(5, 3)
              ? ["MENSAGENS PARA TIRAR", ["O RISCO SACADO"], A(5, 2)]
              : ["A CARTA CHEGA.", ["CADÊ A DÍVIDA?"], A(5, 3)];
    } else if (t < A(7, 3) || (t >= 103 && t < A(8, 3))) {
      stage = room;
      let start7 = A(7, 0),
        pull = ease(t, word(7, 1, "alçapão") - 0.35, A(7, 2)),
        close = ease(t, A(8, 2) + 0.18, A(8, 2) + 0.71);
      room.gauge.visible = t < A(6, 1);
      room.mercury.scale.y =
        0.09 + 0.91 * ease(t, word(6, 0, "dois") - 0.2, word(6, 0, "ano"));
      room.shoe.visible = t >= 80.5 && t < A(8, 3);
      room.shoe.position.y = 3.5 - 0.54 * ease(t, 80.5, 81.65);
      room.crack.visible = t >= 81.38;
      room.crack.scale.z = 0.03 + 0.97 * ease(t, 81.38, 83.42);
      room.lid.rotation.x = -1.57 * pull * (1 - close);
      room.lid.updateWorldMatrix(true, true);
      room.panels.forEach((o, i) => {
        let k = ease(t, 88.4 + i * 0.09, 89.53 + i * 0.09);
        o.position.y = 2.92 - k * 1.72;
        o.rotation.x = -k * (0.83 + i * 0.25);
      });
      let unfold = ease(t, 103.17, 105.44);
      list.visible = t >= 103 && t < A(8, 2) + 0.43;
      list.scale.y = 0.03 + 0.62 * unfold * (1 - close);
      list.position.y = 2.95;
      room.piles.forEach((p, i) => {
        p.scale.y =
          (0.57 + 0.43 * ease(t, 74.85 + i * 0.13, 79.65 + i * 0.08)) *
          (1 - 0.5 * unfold);
      });
      room.spill.forEach((b, i) => {
        const k = ease(t, 88.3 + i * 0.08, 90.1 + i * 0.08);
        b.visible = t >= 88.3 + i * 0.08 && t < A(8, 3);
        const lado = i % 2 ? 1 : -1;
        b.position.set(
          lerp(0, lado * (1.9 + 0.3 * ((i >> 1) % 2)), k),
          lerp(2.9, 3.16, k) + 1.3 * Math.sin(Math.PI * k),
          lerp(0, 1.05 + 0.25 * ((i >> 1) % 2), k),
        );
        b.rotation.set(0, lado * 0.4 * k, lado * 0.5 * k);
      });
      room.debris.forEach((o, i) => {
        let k = ease(t, 88.57 + i * 0.04, 89.84 + i * 0.055);
        o.visible = k > 0 && k < 1;
        o.position.set(-0.9 + 0.28 * i, 2.96 - 2.53 * k, 1.22 - 0.88 * k);
        o.rotation.set(k * 2, k * 4, i);
      });
      if (t < A(6, 1)) {
        v = blend(
          [-1.25, 2.88, -0.01, 6.25, 18, 22],
          [-1.55, 3.32, -0.03, 5.4, 14, 18],
          ease(t, 72, 77),
        );
        heading = ["SELIC AO ANO", ["2% → 13,75%"], 72];
      } else if (t < 80.95) {
        v = blend(
          [0, 1.55, 0, 7.6, 19, 16],
          [0.2, 1.64, 0.35, 6.65, 12, 12],
          ease(t, 77.24, 80.9),
        );
        heading = ["NO PORÃO", ["BOLETOS ATÉ O TETO"], A(6, 1)];
      } else if (t < start7 + 0.91) {
        v = blend(
          [1.75, 2.9, 0.4, 3.4, 18, 22],
          [1.75, 3.0, 0.4, 2.2, 12, 15],
          ease(t, 80.98, 83.65),
        );
        heading = null;
      } else if (t < A(7, 2)) {
        v = blend(
          [0.38, 3.69, 0.28, 4.48, 20, 20],
          [0.29, 3.51, 0.12, 5.26, 15, 23],
          ease(t, 85.1, 89.6),
        );
        heading = ["JANEIRO", ["2023"], start7 + 0.9];
      } else if (t < 103) {
        v = blend(
          [0, 3.38, 0, 7.8, 18, 20],
          [0, 3.19, 0, 8.09, 27, 22],
          ease(t, 89.7, 94.6),
        );
        heading = [
          "11 JAN · 2023",
          ["CERCA DE R$ 20 BI", "EM INCONSISTÊNCIAS"],
          A(7, 2),
        ];
      } else {
        v = blend(
          [0, 2.99, 0.15, 7.1, 24, 17],
          [0, 3.23, 0.26, 6.6, 13, 19],
          ease(t, 103, 106.85),
        );
        if (t < A(8, 1)) heading = ["LISTA INICIAL DE", ["CREDORES"], 103];
        else if (t < A(8, 2))
          heading = ["NA LISTA INICIAL DE CREDORES", ["R$ 41,2 BI"], A(8, 1)];
        else heading = ["AGORA FECHA", ["O ALÇAPÃO."], A(8, 2)];
      }
    } else if (t < A(7, 4)) {
      stage = marketSet;
      v = blend(
        [0.11, 1.21, 0.04, 7.75, 21, 23],
        [0.83, 1.55, 0.16, 5.85, 13, 17],
        ease(t, A(7, 3), A(7, 4)),
      );
      marketSet.pieces.forEach((p, j) =>
        p.scale.setScalar(
          Math.max(
            0.001,
            ease(t, A(7, 3) + j * 0.23, A(7, 3) + 0.31 + j * 0.23),
          ),
        ),
      );
      heading = ["12 JAN · 2023", ["AÇÃO CAI 77%"], A(7, 3)];
    } else if (t < 103) {
      stage = courtSet;
      v = blend(
        [0.06, 1.23, 0.08, 7.5, 23, 27],
        [0.11, 1.09, 0.2, 6.9, 16, 28],
        ease(t, A(7, 4), 103),
      );
      let k = ease(t, A(7, 4), A(7, 4) + 1.04);
      courtSet.petition.position.z = 0.1 + 2 * (1 - k);
      heading = [
        "19 JAN · 2023",
        ["PEDIDO DE RECUPERAÇÃO", "JUDICIAL"],
        A(7, 4),
      ];
    } else {
      stage = closingSet;
      let look = ease(t, A(8, 3) + 0.7, A(8, 4) + 1.55),
        choice = ease(t, A(8, 5), A(8, 6) + 0.36),
        basement = ease(t, A(8, 7), A(8, 8) + 0.55);
      v = blend(
        [-0.73, 1.18, -0.74, 4.4, 5, 5],
        [0.03, 1.1, -0.12, 6.69, 17, 17],
        look,
      );
      v = blend(v, [0.63, 1.37, 0.58, 4.12, 12, 19], choice);
      v = blend(v, [-0.71, 0.69, 0.88, 5.6, 18, 31], basement);
      if (t >= A(8, 4) && t < A(8, 5))
        heading = ["CASO", ["AMERICANAS"], A(8, 4)];

      if (t >= A(8, 6) && t < A(8, 7))
        leader = ["CAIXA", [0.99, 1.35, 1.25], true];
      if (t >= A(8, 8)) leader = ["PORÃO", [-1.58, 0.14, 1.34], false];
    }
    stages.forEach((a) => (a.g.visible = a === stage));
    v[1] += 0.21;
    if (heading && [stamp, auditDesk, courtSet].includes(stage)) v[1] += 0.87;
    if (stage === room && t >= 80.95 && t < A(7, 0) + 0.91) v[1] -= 0.2;
    view(v);

    renderer.render(scene, camera);
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);
    ctx.drawImage(renderer.domElement, 0, 0, W, H);
    if (heading) title(...heading.slice(0, 2), t, heading[2], undefined, heading[3]);
    if (leader) callout(...leader);
    caption(t);
    selo();
  }
  window.renderFrame = (f) => {
    frame(tempoLogico(f / FPS));
    return canvas.toDataURL("image/jpeg", 0.94);
  };
  window.frameBlob = async (f) => {
    frame(tempoLogico(f / FPS));
    return new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.95));
  };
  window.pronto = true;
}
init().catch((e) => {
  console.error(e);
  window.erro = String(e.stack || e);
});
