import * as T from "three";
import {
  C,
  group,
  box,
  cyl,
  ball,
  rod,
  print,
  sheet,
  bundle,
  chocolate,
  shelf,
  shop,
  bank,
  crate,
  truck,
  plinth,
  till,
  lamp,
} from "./objetos.js";

export const move = (o) => ((o.userData.mobile = true), o);
const hash = (n) => {
  let r = Math.sin(n * 78.233 + 4) * 43758;
  return r - Math.floor(r);
};
function tileLines(g, w, d) {
  for (let k = -2; k <= 2; k++)
    box(g, (k * w) / 5, 0.009, 0, 0.018, 0.01, d, C.stone);
  for (let k = -2; k <= 2; k++)
    box(g, 0, 0.01, (k * d) / 5, w, 0.01, 0.016, C.stone);
}
function money(g, x, y, z) {
  let b = group(g, x, y, z);
  box(b, 0, 0.1, 0, 1.06, 0.2, 0.52, C.green, 0.035);
  box(b, 0, 0.11, 0, 0.23, 0.225, 0.53, C.cream);
  print(b, 0.3, 0.207, 0, 0.34, 0.39, "$", null, "#eff6d8", true);
  return b;
}
function deck(g) {
  plinth(g, 7.4, 5.1, C.wood);
  for (let z = -2; z < 2.4; z += 0.48)
    box(g, 0, 0.009, z, 7.23, 0.008, 0.018, C.brass);
}
function file(g, x, y, z) {
  let b = group(g, x, y, z);
  box(b, 0, 0.04, 0, 2.6, 0.08, 1.62, C.red, 0.03);
  sheet(b, 0, 0.096, 0.02, 2.55, 1.5, "");
  return b;
}
function flame(g, x, y, z, i) {
  let points = [
    [0, 0.02],
    [0.24, 0.1],
    [0.32, 0.34],
    [0.23, 0.61],
    [0.13, 0.79],
    [0.045, 1.01],
    [0, 1.18],
  ];
  let geo = new T.LatheGeometry(
    points.map(([r, h]) => new T.Vector2(r, h)),
    9,
  );
  let a = geo.attributes.position;
  for (let j = 0; j < a.count; j++) {
    let yy = a.getY(j);
    a.setX(j, a.getX(j) + 0.2 * yy * yy);
  }
  geo.computeVertexNormals();
  let m = new T.Mesh(
    geo,
    new T.MeshBasicMaterial({
      color: [0xf27b2c, 0xffb944, 0xdf4b25, 0xffdd71][i % 4],
    }),
  );
  g.add(m);
  m.position.set(x, y, z);
  return move(m);
}
function fireSet(s) {
  let g = group(s);
  plinth(g, 8.4, 5.75);
  for (let x = -3.35; x < 4; x += 1.23)
    box(g, x, 0.01, -0.63, 0.052, 0.018, 2.7, C.cream);
  for (let k = 0; k < 6; k++)
    box(g, -3.32 + k * 1.34, 0.01, 2.16, 0.66, 0.02, 0.065, C.cream);
  let store = shop(g, -1.12, 0, -2.05, 0.78);
  store.rotation.y = -0.03;
  for (let k = 0; k < 22; k++) {
    let r = Math.sqrt(k / 22),
      a = k * 2.4;
    let b = bundle(
      g,
      0.48 + Math.cos(a) * r * 1.6,
      (1 - r) * 1.48,
      0.18 + Math.sin(a) * r * 1.05,
      1.15,
      0.4,
      0.78,
    );
    b.rotation.y = (hash(k) - 0.5) * 1.1;
  }
  let flames = [],
    smoke = [];
  for (let j = 0; j < 25; j++) {
    let a = j * 2.4,
      r = Math.sqrt(j / 25);
    flames.push(
      flame(
        g,
        0.42 + 1.37 * r * Math.cos(a),
        0.52 + 1.05 * (1 - r),
        0.2 + 0.76 * r * Math.sin(a),
        j,
      ),
    );
  }
  const cloud = document.createElement("canvas");
  cloud.width = cloud.height = 128;
  const cc = cloud.getContext("2d");
  for (let i = 0; i < 15; i++) {
    let px = 64 + (hash(i + 9) - 0.5) * 40,
      py = 64 + (hash(i + 77) - 0.5) * 40,
      r = 17 + hash(i + 21) * 25,
      grad = cc.createRadialGradient(px, py, 0, px, py, r);
    grad.addColorStop(0, "rgba(91,89,82,.44)");
    grad.addColorStop(0.55, "rgba(100,98,90,.29)");
    grad.addColorStop(1, "rgba(107,103,98,0)");
    cc.fillStyle = grad;
    cc.fillRect(0, 0, 128, 128);
  }
  let smokeMap = new T.CanvasTexture(cloud);
  smokeMap.colorSpace = T.SRGBColorSpace;
  for (let j = 0; j < 14; j++) {
    let m = new T.Sprite(
      new T.SpriteMaterial({
        map: smokeMap,
        transparent: true,
        depthWrite: false,
      }),
    );
    g.add(m);
    smoke.push(move(m));
  }
  for (let i = 0; i < 4; i++) {
    let b = bundle(
      g,
      1.9 - (i % 2) * 0.76,
      0.44 * Math.floor(i / 2),
      1.17,
      0.86,
      0.39,
      0.63,
    );
    b.rotation.y = 0.22 - i * 0.07;
  }

  let vehicle = move(truck(g, 0, 0, 1.87, true));
  vehicle.scale.setScalar(0.91);
  return { g, flames, smoke, vehicle };
}
function vaultSet(s) {
  let g = group(s);
  plinth(g, 6.4, 4.1, C.stone);
  bank(g, -1.65, 0, -0.62, 0.78);
  let vault = group(g, 0.92, 0, 0.24);
  box(vault, 0, 1.54, 0, 2.62, 3.08, 1.71, C.navy, 0.14);
  box(vault, 0, 1.54, 0.91, 2.29, 2.73, 0.17, C.steel, 0.09);
  box(vault, 0, 1.54, 1.02, 1.98, 2.4, 0.1, C.ink, 0.06);
  let wheel = move(group(vault, -0.17, 1.48, 1.12));
  let tor = new T.Mesh(
    new T.TorusGeometry(0.5, 0.07, 10, 36),
    new T.MeshStandardMaterial({ color: C.brass }),
  );
  wheel.add(tor);
  for (let j = 0; j < 3; j++) {
    let a = (j * Math.PI) / 3;
    rod(
      wheel,
      [-0.5 * Math.cos(a), -0.5 * Math.sin(a), 0],
      [0.5 * Math.cos(a), 0.5 * Math.sin(a), 0],
      0.044,
      C.gold,
    );
  }
  let lamp = move(ball(vault, 0.73, 2.36, 1.11, 0.11, 0.11, 0.055, 0x8bca95));
  print(vault, 0, 0.59, 1.09, 1.5, 0.31, "CONTRATOS", "#caa06b", "#322e29");
  return { g, wheel, lamp };
}
function logistics(s) {
  let g = group(s);
  plinth(g, 9.7, 5, C.stone);
  for (let k = 0; k < 8; k++)
    box(g, -4.1 + k * 1.17, 0.014, 1.88, 0.58, 0.02, 0.06, C.paper);
  let store = shop(g, 3.02, 0, -0.46, 0.82),
    hauler = move(truck(g, -3.08, 0, 0.5));
  hauler.scale.setScalar(0.78);
  hauler.rotation.y = 0.12;
  const receive = move(print(hauler, 0, 3.02, 0, 2.5, 0.72, "RECEBE HOJE", "#477966", "#fff7e6"));
  const coin = move(cyl(hauler, -1.1, 3.62, 0.02, 0.2, 0.05, C.gold));
  coin.rotation.x = Math.PI / 2;
  const pay = move(print(store, -0.6, 3.55, 0.3, 2.2, 0.9, "PAGA DEPOIS\n90 DIAS", "#7d878a", "#fff7e6"));
  let bankModel = move(bank(g, 0, 0, -0.66, 0.79)),
    boxes = [],
    notes = [];
  for (let i = 0; i < 4; i++) boxes.push(move(crate(g, 0, 0, 0)));
  for (let k = 0; k < 3; k++) notes.push(move(money(g, 0, 0, 0)));
  let bill = move(sheet(g, 0, 0, 0, 1.5, 0.8, "BANCO + JUROS")),
    paid = move(print(g, -3.04, 2.2, 0.67, 1.72, 0.6, "PAGO", "#3b6858"));
  return { g, store, hauler, bankModel, boxes, notes, bill, paid, receive, pay, coin };
}
function basement(s) {
  let g = group(s);
  plinth(g, 6.4, 4.1, C.navy);
  box(g, 0, 1.35, -1.9, 6.26, 2.7, 0.2, C.asphalt);
  box(g, -3.02, 1.35, 0, 0.22, 2.7, 3.84, C.steel);
  for (let j = 1; j <= 5; j++) {
    box(g, 0, j * 0.44, -1.787, 6.06, 0.024, 0.019, C.steel);
    for (let k = 0; k < 8; k++) {
      let x = -2.93 + k * 0.88 + (j % 2) * 0.44;
      if (x < 3)
        box(g, x, j * 0.44 - 0.22, -1.787, 0.018, 0.44, 0.019, C.steel);
    }
  }
  for (let x of [-2.68, -0.9, 0.9, 2.68]) {
    box(g, x, 2.5, -1.54, 0.13, 0.14, 0.52, C.ink);
    box(g, x, 2.47, -1.46, 0.53, 0.06, 0.22, C.cream);
  }
  let fy = 2.82;
  box(g, -2.1, fy, 0, 2.1, 0.24, 4.03, C.cream, 0.035);
  box(g, 2.1, fy, 0, 2.1, 0.24, 4.03, C.cream, 0.035);
  for (let z of [-1.56, 1.56])
    box(g, 0, fy, z, 2.12, 0.24, 0.92, C.cream, 0.03);
  let lid = move(group(g, 0, fy + 0.11, -1.09));
  box(lid, 0, 0, 1.09, 2.08, 0.14, 2.18, C.navy, 0.045);
  for (let x of [-0.81, 0.81])
    box(lid, x, 0.078, 1.09, 0.095, 0.038, 2, C.steel);
  rod(lid, [-0.29, 0.17, 1.79], [0.29, 0.17, 1.79], 0.047, C.brass);
  for (let x of [-0.29, 0.29])
    rod(lid, [x, 0.07, 1.79], [x, 0.17, 1.79], 0.04, C.brass);
  let piles = [];
  for (let k = 0; k < 9; k++) {
    let xx = ((k % 3) - 1) * 1.92,
      zz = (Math.floor(k / 3) - 1) * 1.19;
    let p = move(group(g, xx, 0, zz));
    let n = 4 + ((k * 7) % 3);
    if (k === 4 || k === 2) n = 6;
    for (let j = 0; j < n; j++) {
      let b = bundle(
        p,
        (hash(k * 21 + j) - 0.5) * 0.2,
        j * 0.45,
        0,
        1.62,
        0.43,
        0.99,
      );
      b.rotation.y = (hash(k * 17 + j + 1) - 0.5) * 0.26;
    }
    piles.push(p);
  }
  // Maleta com crachá NOVO CEO: pousa no piso à direita do alçapão.
  let shoe = move(group(g, 1.75, 2.96, 0.4));
  shoe.scale.setScalar(1.35);
  box(shoe, 0, 0.19, 0, 0.82, 0.38, 0.5, C.navy, 0.05);
  box(shoe, -0.3, 0.39, 0.255, 0.08, 0.07, 0.02, C.gold);
  box(shoe, 0.3, 0.39, 0.255, 0.08, 0.07, 0.02, C.gold);
  for (let x of [-0.14, 0.14]) rod(shoe, [x, 0.38, 0], [x, 0.56, 0], 0.03, C.ink);
  rod(shoe, [-0.14, 0.56, 0], [0.14, 0.56, 0], 0.03, C.ink);
  print(shoe, 0, 0.2, 0.27, 0.62, 0.26, "NOVO CEO", "#fbf3df", "#26394b");
  // A fissura e suas ramificações são superfícies rasas, afiladas sobre a laje.
  // A rachadura sai do ponto de apoio para a frente, por fora da maleta.
  // Boletos que transbordam quando o alçapão abre.
  const spill = [];
  for (let k = 0; k < 7; k++) {
    const b = move(bundle(g, 0, 0, 0, 1.62, 0.43, 0.99));
    b.visible = false;
    spill.push(b);
  }
  let crack = move(group(g, 1.75, 2.952, 0.6));
  crack.rotation.y = Math.PI;
  const cavity = new T.MeshBasicMaterial({ color: 0xb3262c, side: T.DoubleSide });
  function fissure(points0) {
    const points = points0.map(([x, z, w]) => [x * 1.5, z * 1.5, w * 2.6 * 1.5]);
    const shape = new T.Shape();
    const contour = points.map(([x, z, width]) => [x - width / 2, -z]);
    for (const [x, z, width] of [...points].reverse()) contour.push([x + width / 2, -z]);
    contour.forEach(([x, y], i) => i ? shape.lineTo(x, y) : shape.moveTo(x, y));
    shape.closePath();
    const mesh = new T.Mesh(new T.ShapeGeometry(shape), cavity);
    mesh.rotation.x = -Math.PI / 2;
    crack.add(mesh);
  }
  fissure([[0,0,0.006],[-0.06,-0.12,0.026],[0.05,-0.24,0.035],
    [0.02,-0.31,0.025],[-0.08,-0.39,0.04],[-0.02,-0.44,0.03],
    [-0.06,-0.50,0.028],[0.07,-0.59,0.037],[0.02,-0.66,0.021],
    [0.08,-0.79,0.011],[0.03,-0.96,0.001]]);
  fissure([[-0.065,-0.39,0.02],[-0.17,-0.43,0.014],[-0.20,-0.49,0.012],[-0.32,-0.51,0.001]]);
  fissure([[0.05,-0.24,0.016],[0.13,-0.26,0.012],[0.17,-0.31,0.009],[0.24,-0.33,0.001]]);
  let panels = [];
  for (let i = 0; i < 5; i++) {
    let panel = move(group(g, -0.88 + i * 0.43, 2.92, 1.27));
    box(panel, 0, 0, 0, 0.4, 0.1, 0.31, C.stone, 0.025);
    panels.push(panel);
  }
  let debris = [];
  for (let j = 0; j < 7; j++) {
    let b = move(
      box(
        g,
        0,
        0,
        0,
        0.21 + hash(j) * 0.28,
        0.11,
        0.16 + hash(j + 2) * 0.21,
        C.cream,
      ),
    );
    debris.push(b);
  }
  let gauge = move(group(g, -2.43, 2.95, -0.15));
  box(gauge, 0, 1.19, 0, 0.62, 2.38, 0.17, C.ink, 0.07);
  box(gauge, -0.1, 1.22, 0.09, 0.18, 1.79, 0.04, C.steel, 0.03);
  for (let k = 0; k < 8; k++)
    box(
      gauge,
      0.132,
      0.46 + k * 0.22,
      0.092,
      k % 2 ? 0.12 : 0.19,
      0.026,
      0.032,
      C.paper,
    );
  ball(gauge, -0.1, 0.29, 0.11, 0.17, 0.17, 0.08, C.scarlet);
  let mercury = move(group(gauge, -0.1, 0.36, 0.12));
  box(mercury, 0, 0.84, 0, 0.116, 1.68, 0.06, C.scarlet, 0.025);
  print(gauge, 0, 2.14, 0.095, 0.53, 0.24, "SELIC", null);
  return { g, lid, piles, shoe, crack, debris, panels, gauge, mercury, spill };
}
function relabel(s) {
  let g = group(s);
  let room = basement(g);
  room.gauge.visible = room.shoe.visible = room.crack.visible = false;
  room.piles.forEach((p, i) => (p.scale.y = 0.19 + i * 0.036));
  let doc = move(group(g, 0, 3.22, 0.29));
  let b = file(doc, 0, 0, 0);
  b.rotation.x = 0.8;
  print(
    b,
    0,
    0.178,
    0,
    2.25,
    0.67,
    "BANCO + JUROS",
    "#a63831",
    "#fff3dc",
    true,
  );
  let sticker = move(group(b, 0, 0.185, 0));
  print(sticker, 0, 0, 0, 2.36, 0.7, "FORNECEDOR", "#fbefd6", "#283d45", true);
  let arm = move(group(g, 0, 0, 0));
  box(arm, 0, 1.13, 0, 0.32, 1.65, 0.32, C.steel, 0.04);
  cyl(arm, 0, 0.36, 0, 0.35, 0.25, C.gold);
  for (let sign of [-1, 1]) {
    rod(arm, [sign * 0.21, 0.3, 0], [sign * 0.44, -0.015, 0], 0.077, C.navy);
    rod(
      arm,
      [sign * 0.44, -0.015, 0],
      [sign * 0.3, -0.16, 0.05],
      0.057,
      C.brass,
    );
  }
  return { g, room, doc, sticker, arm };
}
function stampSet(s) {
  let g = group(s);
  deck(g);
  let store = shop(g, -1.67, 0, -1.1, 0.72);
  let docs = [],
    marks = [];
  for (let i = 0; i < 4; i++) {
    let doc = group(g, -2.7 + i * 1.8, 0.07 + i * 0.012, 0.95);
    doc.rotation.y = -0.08 + i * 0.05;
    sheet(doc, 0, 0, 0, 1.86, 1.04, "");
    docs.push(doc);
    marks.push(
      move(
        print(
          doc,
          0,
          0.084,
          0,
          1.66,
          0.71,
          "VERBA DE\nPROPAGANDA",
          "#e8dbbc",
          "#a73031",
          true,
        ),
      ),
    );
  }
  let stamp = move(group(g, 0, 0, 0));
  box(stamp, 0, 0.1, 0, 1.46, 0.2, 0.64, C.red, 0.06);
  box(stamp, 0, 0.24, 0, 1.34, 0.11, 0.58, C.wood, 0.045);
  cyl(stamp, 0, 0.48, 0, 0.12, 0.42, C.brass);
  ball(stamp, 0, 0.76, 0, 0.38, 0.21, 0.24, C.dark);
  let balloon = move(group(g, -1.72, 2.16, -1.1));
  rod(balloon, [0, 0, 0], [0.26, 0.65, 0], 0.019, C.ink);
  ball(balloon, 0.28, 1.26, 0, 0.94, 0.77, 0.55, C.red);
  print(balloon, 0.28, 1.26, 0.555, 1.35, 0.46, "LUCRO", null);
  let reg = group(g, 2.18, 0.05, -0.48);
  till(reg, 0, 0, 0);
  let coin = move(cyl(g, 0, 0.27, 0, 0.27, 0.068, C.gold));
  return { g, store, docs, marks, stamp, balloon, coin };
}
function audit(s) {
  let g = group(s);
  let room = basement(g);
  room.shoe.visible = room.gauge.visible = room.crack.visible = false;
  room.lid.rotation.x = -0.9;
  room.piles.forEach((p) => (p.scale.y = 0.35));
  let tray = group(g, 1.88, 2.96, -0.3);
  box(tray, 0, 0.13, 0, 1.82, 0.15, 2.19, C.navy, 0.045);
  for (let x of [-0.87, 0.87]) box(tray, x, 0.23, 0, 0.09, 0.18, 2.1, C.brass);
  print(tray, 0, 0.18, 1.108, 1.66, 0.27, "AUDITORIA", "#293f4a");
  // A resposta do banco chega em branco: só o cabeçalho, sem linhas de dívida.
  let letter = move(group(g, 0, 3.15, 0.36));
  box(letter, 0, 0, 0, 2.17, 0.065, 1.72, C.paper, 0.03);
  print(letter, 0, 0.037, -0.53, 1.86, 0.43, "RESPOSTA DO BANCO", null, "#323d46", true);
  let okStamp = move(
    print(letter, 0.3, 0.04, 0.3, 1.1, 0.42, "TUDO OK", "#2f7a4f", "#f2fbef", true),
  );
  okStamp.visible = false;
  let strip = move(group(g, 0, 0, 0));
  print(strip, 0, 0, 0, 1.94, 0.52, "RISCO SACADO", "#af3a34", "#fff2d9", true);
  // Envelope com "?" que sai da mesa para o banco.
  let env = move(group(g, 0, 0, 0));
  box(env, 0, 0.03, 0, 0.92, 0.06, 0.6, C.paper, 0.02);
  print(env, 0, 0.068, 0, 0.8, 0.5, "?", "#fffbec", "#26394b", true);
  env.visible = false;
  // Lupa da auditoria: anel de aço, lente e cabo.
  let lens = move(group(g, 0, 0, 0));
  let ring = new T.Mesh(
    new T.TorusGeometry(0.34, 0.05, 12, 40),
    new T.MeshStandardMaterial({ color: C.steel }),
  );
  ring.rotation.x = -Math.PI / 2;
  lens.add(ring);
  cyl(lens, 0, 0, 0, 0.31, 0.02, C.blue);
  rod(lens, [0.24, 0, 0.24], [0.62, 0, 0.62], 0.05, C.brass);
  lens.visible = false;
  // O banco é o mesmo prédio da cena de 00:21, em escala menor, sobre o piso esquerdo.
  let bankModel = bank(g, -2.1, 2.94, -0.5, 0.5);
  return { g, room, letter, strip, env, lens, okStamp, bankModel, tray };
}
function market(s) {
  let g = group(s);
  plinth(g, 6.9, 4, C.stone);
  shop(g, -1.8, 0, -0.66, 0.7);
  let sign = group(g, 1.05, 0, 0.22);
  for (let x of [-1.18, 1.18]) box(sign, x, 0.67, 0, 0.16, 1.34, 0.22, C.navy);
  box(sign, 0, 1.89, 0, 3.38, 2.16, 0.3, C.ink, 0.09);
  for (let j = 0; j < 4; j++)
    box(sign, 0, 1.2 + j * 0.39, 0.157, 3.08, 0.012, 0.016, C.steel);
  let graph = group(sign, 0, 0, 0.2);
  let pieces = [],
    path = [
      [-1.43, 2.61],
      [-0.9, 2.56],
      [-0.58, 2.69],
      [-0.3, 2.3],
      [0.06, 2.43],
      [0.49, 1.51],
      [0.83, 1.66],
      [1.39, 1.09],
    ];
  for (let j = 1; j < path.length; j++) {
    let [x, y] = path[j - 1],
      [X, Y] = path[j];
    let g = move(group(graph, x, y, 0));
    rod(g, [0, 0, 0], [X - x, Y - y, 0], 0.047, C.scarlet);
    pieces.push(g);
  }
  return { g, pieces };
}
function court(s) {
  let g = group(s);
  plinth(g, 6.8, 4.2, C.stone);
  let building = bank(g, -1.02, 0, -0.48, 1.07);
  print(building, 0, 2.19, 1.1, 2.7, 0.35, "JUSTIÇA", "#26394b");
  let petition = move(group(g, 1.5, 0.29, 0.1));
  let d = file(petition, 0, 0, 0);
  d.rotation.x = 0.38;
  print(
    d,
    0,
    0.175,
    0,
    2.25,
    0.9,
    "RECUPERAÇÃO\nJUDICIAL",
    "#f2e4c9",
    "#854039",
    true,
  );
  return { g, petition };
}
function closing(s) {
  let g = group(s);
  plinth(g, 6.2, 3.9, C.stone);
  tileLines(g, 6.1, 3.8);
  for (let x of [-1.3, 1.3]) shelf(g, x, 0, -1.34);
  box(g, 0.74, 0.54, 0.65, 2.86, 1.08, 1.14, C.red, 0.06);
  box(g, 0.74, 1.12, 0.65, 2.99, 0.13, 1.27, C.cream, 0.035);
  till(g, 0.99, 1.2, 0.62);
  chocolate(g, -0.27, 1.2, 0.8);
  let hatch = group(g, -1.56, 0.01, 1.05);
  box(hatch, 0, 0.018, 0, 1.67, 0.045, 1.28, C.red, 0.03);
  box(hatch, 0.023, 0.058, -0.025, 1.58, 0.07, 1.17, C.navy, 0.03);
  box(hatch, 0, 0.115, 0.26, 0.4, 0.035, 0.09, C.gold, 0.02);
  return { g };
}
export async function build(s) {
  let fire = fireSet(s),
    vault = vaultSet(s),
    logic = logistics(s),
    tag = relabel(s),
    stamp = stampSet(s),
    auditDesk = audit(s),
    room = basement(s),
    marketSet = market(s),
    courtSet = court(s),
    closingSet = closing(s);
  let list = move(group(room.g, 0, 0, 0.69));
  box(list, 0, 1.64, 0, 2.21, 3.28, 0.055, C.paper, 0.025);
  print(list, 0, 2.9, 0.035, 1.95, 0.4, "CREDORES", "#293e4c");
  for (let j = 0; j < 9; j++) {
    box(
      list,
      -0.26,
      2.46 - j * 0.241,
      0.04,
      1.18 - (j % 3) * 0.13,
      0.044,
      0.019,
      C.steel,
    );
    box(list, 0.71, 2.46 - j * 0.241, 0.04, 0.32, 0.044, 0.019, C.brass);
  }
  let roll = cyl(list, 0, 0.1, 0.06, 0.17, 2.28, C.paper);
  roll.rotation.z = Math.PI / 2;
  return {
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
  };
}
