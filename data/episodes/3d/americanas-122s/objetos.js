import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
export const C = {
  navy: 0x26394b,
  ink: 0x172c38,
  red: 0xbf3439,
  scarlet: 0xe35143,
  cream: 0xf7ebd0,
  paper: 0xfffbec,
  stone: 0xb7b7aa,
  steel: 0x6f8791,
  asphalt: 0x525c61,
  gold: 0xcb934b,
  brass: 0x9a6934,
  green: 0x477966,
  wood: 0x965f40,
  dark: 0x49382f,
  white: 0xfff7e6,
  blue: 0x91b6bc,
};
const mats = new Map(),
  geos = new Map();
const geom = (key, build) => {
  if (!geos.has(key)) geos.set(key, build());
  return geos.get(key);
};
export function mat(c) {
  if (!mats.has(c))
    mats.set(
      c,
      new T.MeshStandardMaterial({
        color: c,
        roughness: 0.74,
        metalness: [C.steel, C.brass].includes(c) ? 0.28 : 0.03,
      }),
    );
  return mats.get(c);
}
export function group(p, x = 0, y = 0, z = 0) {
  let g = new T.Group();
  p.add(g);
  g.position.set(x, y, z);
  return g;
}
function mesh(p, geo, c, x, y, z) {
  let m = new T.Mesh(geo, typeof c === "number" ? mat(c) : c);
  p.add(m);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}
export function box(p, x, y, z, w, h, d, c, b = 0) {
  let m = mesh(
    p,
    b
      ? geom(
          [w, h, d, b].join(":"),
          () =>
            new RoundedBoxGeometry(
              w,
              h,
              d,
              1,
              Math.min(b, w / 2, h / 2, d / 2),
            ),
        )
      : geom("cube", () => new T.BoxGeometry(1, 1, 1)),
    c,
    x,
    y,
    z,
  );
  if (!b) m.scale.set(w, h, d);
  return m;
}
export function cyl(p, x, y, z, r, h, c, r2 = r, n = 24) {
  return mesh(
    p,
    geom([r, r2, h, n].join(":"), () => new T.CylinderGeometry(r, r2, h, n)),
    c,
    x,
    y,
    z,
  );
}
export function ball(p, x, y, z, w, h, d, c) {
  let m = mesh(
    p,
    geom("ball", () => new T.SphereGeometry(1, 20, 14)),
    c,
    x,
    y,
    z,
  );
  m.scale.set(w, h, d);
  return m;
}
export function rod(p, a, b, r, c) {
  let v = new T.Vector3(...a),
    u = new T.Vector3(...b),
    m = cyl(p, 0, 0, 0, r, u.distanceTo(v), c);
  m.position.addVectors(v, u).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), u.sub(v).normalize());
  return m;
}
const labels = new Map();
function tex(w, h, paint) {
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  paint(cv.getContext("2d"), w, h);
  let t = new T.CanvasTexture(cv);
  t.colorSpace = T.SRGBColorSpace;
  t.anisotropy = 4;
  return new T.MeshBasicMaterial({
    map: t,
    side: T.DoubleSide,
    transparent: true,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -3,
  });
}
export function print(
  p,
  x,
  y,
  z,
  w,
  h,
  lines,
  bg = "#23394a",
  ink = "#fff3d9",
  flat = false,
) {
  let key = [w / h, lines, bg, ink].join("|");
  if (!labels.has(key))
    labels.set(
      key,
      tex(768, Math.max(64, Math.round((768 * h) / w)), (c, W, H) => {
        if (bg) {
          c.fillStyle = bg;
          c.fillRect(0, 0, W, H);
        }
        let words = lines.split("\n"),
          size = (H * 0.76) / words.length;
        c.font = "bold " + size + 'px "Roboto Condensed",sans-serif';
        size *= Math.min(
          1,
          (W * 0.91) / Math.max(...words.map((s) => c.measureText(s).width)),
        );
        c.fillStyle = ink;
        c.textAlign = "center";
        c.textBaseline = "middle";
        c.font = "bold " + size + 'px "Roboto Condensed",sans-serif';
        words.forEach((s, i) =>
          c.fillText(s, W / 2, (H * (i + 0.53)) / words.length),
        );
      }),
    );
  let material = labels.get(key);
  if (bg) {
    material.transparent = false;
    material.depthWrite = true;
  }
  let m = new T.Mesh(new T.PlaneGeometry(w, h), material);
  m.position.set(x, y, z);
  if (flat) m.rotation.x = -Math.PI / 2;
  p.add(m);
  return m;
}
export function sheet(
  p,
  x,
  y,
  z,
  w = 1.5,
  d = 0.92,
  tag = "BOLETO",
  color = C.paper,
) {
  let g = group(p, x, y, z);
  box(g, 0, 0.035, 0, w, 0.07, d, color, 0.02);
  box(g, -w * 0.43, 0.074, 0, 0.04, 0.008, d * 0.84, C.red);
  for (let i = 0; i < 8; i++)
    box(
      g,
      w * 0.13 + i * w * 0.036,
      0.075,
      d * 0.24,
      w * (i % 3 === 0 ? 0.026 : 0.011),
      0.009,
      d * 0.2,
      C.ink,
    );
  for (let i = 0; i < 3; i++)
    box(
      g,
      -w * 0.2,
      0.075,
      d * (-0.2 + i * 0.16),
      w * (0.3 - i * 0.05),
      0.008,
      0.018,
      C.steel,
    );
  if (tag)
    print(
      g,
      w * 0.17,
      0.078,
      -d * 0.25,
      w * 0.53,
      d * 0.25,
      tag,
      null,
      "#52473e",
      true,
    );
  return g;
}
export function bundle(p, x, y, z, w = 1.5, h = 0.45, d = 0.91) {
  let g = group(p, x, y, z);
  box(g, 0, h / 2, 0, w, h, d, C.cream, 0.035);
  for (let i = 1; i < 4; i++)
    box(
      g,
      0,
      (h * i) / 4,
      0,
      w + 0.015,
      0.014,
      d + 0.014,
      i % 2 ? C.stone : C.paper,
    );
  sheet(g, 0, h - 0.03, 0, w, d, "");
  box(g, -w * 0.21, h / 2 + 0.027, 0, w * 0.16, h + 0.075, d + 0.024, C.red);
  return g;
}
export function chocolate(p, x, y, z, variant = 0) {
  let g = group(p, x, y, z);
  box(g, 0, 0.21, 0, 0.62, 0.42, 0.21, variant % 2 ? C.cream : C.dark, 0.026);
  box(g, -0.18, 0.212, 0.005, 0.105, 0.425, 0.22, variant % 2 ? C.gold : C.red);
  print(
    g,
    0.085,
    0.22,
    0.109,
    0.33,
    0.24,
    "CACAU",
    null,
    variant % 2 ? "#5e382b" : "#ffda96",
  );
  return g;
}
export function shelf(p, x, y, z) {
  let g = group(p, x, y, z);
  box(g, 0, 1.17, -0.2, 2.35, 2.34, 0.16, C.wood, 0.035);
  for (let k = 0; k < 3; k++) {
    box(g, 0, k * 0.72 + 0.08, 0, 2.48, 0.13, 0.76, C.cream, 0.02);
    for (let j = 0; j < 3; j++)
      chocolate(g, (j - 1) * 0.7, 0.16 + k * 0.72, 0.1, j + k);
  }
  return g;
}
export function shop(p, x, y, z, k = 1) {
  let g = group(p, x, y, z);
  g.scale.setScalar(k);
  box(g, 0, 0.1, 0, 4.1, 0.2, 2.6, C.stone, 0.08);
  box(g, 0, 1.48, -1.01, 3.85, 2.64, 0.28, C.cream, 0.05);
  box(g, -1.82, 1.48, 0, 0.22, 2.65, 2.23, C.cream, 0.04);
  shelf(g, -0.32, 0.19, -0.49);
  box(g, 1.5, 1.05, -0.77, 0.54, 1.8, 0.1, C.blue);
  box(g, 0, 2.85, 0.12, 4.12, 0.28, 2.72, C.red, 0.06);
  box(g, 0, 2.58, 1.36, 4, 0.49, 0.2, C.red, 0.035);
  print(g, 0, 2.61, 1.47, 2, 0.37, "LOJA", null);
  for (let j = 0; j < 11; j++) {
    let a = box(
      g,
      (j - 5) * 0.354,
      2.27,
      1.58,
      0.35,
      0.09,
      0.63,
      j % 2 ? C.cream : C.scarlet,
    );
    a.rotation.x = 0.22;
  }
  for (let x of [-1.74, 1.74]) box(g, x, 1.25, 1.04, 0.105, 2.15, 0.1, C.red);
  return g;
}
export function bank(p, x, y, z, k = 1) {
  let g = group(p, x, y, z);
  g.scale.setScalar(k);
  box(g, 0, 0.1, 0, 3.05, 0.2, 2.35, C.navy, 0.06);
  box(g, 0, 0.27, 0.08, 2.83, 0.14, 2.14, C.stone, 0.025);
  box(g, 0, 1.18, -0.18, 2.56, 1.74, 1.52, C.cream, 0.04);
  for (let j = -1; j <= 1; j++)
    box(g, j * 0.74, 1.15, 0.61, 0.48, 1.32, 0.08, C.navy, 0.03);
  for (let j = 0; j < 4; j++) {
    let xx = -1.13 + j * 0.75;
    cyl(g, xx, 1.19, 0.92, 0.13, 1.68, C.paper, 0.16, 14);
    cyl(g, xx, 0.46, 0.92, 0.21, 0.13, C.stone);
    cyl(g, xx, 1.95, 0.92, 0.22, 0.13, C.stone);
  }
  box(g, 0, 2.19, 0, 2.98, 0.39, 2.15, C.navy, 0.035);
  print(g, 0, 2.19, 1.084, 2, 0.32, "BANCO", null);
  let tri = new T.Shape();
  tri.moveTo(-1.58, 0);
  tri.lineTo(0, 0.68);
  tri.lineTo(1.58, 0);
  tri.closePath();
  mesh(
    g,
    new T.ExtrudeGeometry(tri, { depth: 2.17, bevelEnabled: false }),
    C.stone,
    0,
    2.38,
    -1.08,
  );
  return g;
}
export function crate(p, x, y, z) {
  let g = group(p, x, y, z);
  box(g, 0, 0.31, 0, 0.86, 0.62, 0.69, C.gold, 0.035);
  box(g, 0, 0.315, 0, 0.13, 0.635, 0.7, C.cream);
  print(g, 0.21, 0.32, 0.351, 0.38, 0.18, "CACAU", "#68412d");
  return g;
}
export function truck(p, x, y, z, fire = false) {
  let g = group(p, x, y, z);
  box(g, 0, 0.49, 0, 3.82, 0.3, 1.35, C.navy, 0.07);
  box(g, 1.23, 1.07, 0, 1.17, 1.22, 1.39, fire ? C.scarlet : C.cream, 0.12);
  box(g, 1.26, 1.31, 0.702, 0.76, 0.47, 0.035, C.ink, 0.045);
  box(g, 1.8, 1.32, 0, 0.035, 0.44, 1.13, C.blue, 0.04);
  box(g, 1.88, 0.71, 0, 0.12, 0.18, 1.46, C.steel);
  for (let zz of [-0.46, 0.46])
    box(g, 1.875, 0.94, zz, 0.05, 0.19, 0.25, C.paper);
  box(g, -0.67, 1.24, 0, 2.48, 1.42, 1.44, fire ? C.red : C.wood, 0.075);
  for (let zz of [-0.73, 0.73]) {
    box(g, -0.68, 0.98, zz, 2.36, 0.09, 0.026, fire ? C.cream : C.gold);
    print(
      g,
      -0.68,
      1.43,
      zz + 0.013,
      2.15,
      0.47,
      fire ? "BOMBEIROS" : "CHOCOLATE",
      null,
    );
  }
  for (let xx of [-1.27, 1.16])
    for (let zz of [-0.7, 0.7]) {
      let w = cyl(g, xx, 0.45, zz, 0.44, 0.18, C.ink);
      w.rotation.x = Math.PI / 2;
      let hub = cyl(g, xx, 0.45, zz * 1.145, 0.21, 0.12, C.steel);
      hub.rotation.x = Math.PI / 2;
    }
  if (fire) {
    for (let zz of [-0.39, 0.39])
      box(g, -0.56, 2.08, zz, 2.47, 0.11, 0.09, C.steel);
    for (let j = 0; j < 9; j++)
      box(g, -1.63 + j * 0.27, 2.09, 0, 0.07, 0.08, 0.8, C.steel);
    for (let zz of [-0.48, 0.48]) cyl(g, 1.26, 1.79, zz, 0.16, 0.22, C.blue);
  }
  return g;
}
export function plinth(p, w, d, col = C.asphalt) {
  box(p, 0, -0.34, 0, w, 0.44, d, C.ink, 0.12);
  box(p, 0, -0.08, 0, w + 0.02, 0.17, d + 0.02, col, 0.06);
}
export function till(p, x, y, z) {
  let g = group(p, x, y, z);
  box(g, 0, 0.21, 0, 1.48, 0.41, 1.08, C.navy, 0.09);
  box(g, 0, 0.26, 0.55, 1.15, 0.17, 0.03, C.steel, 0.02);
  box(g, 0, 0.27, 0.61, 0.47, 0.07, 0.1, C.ink, 0.02);
  box(g, 0, 0.57, -0.1, 1.28, 0.42, 0.74, C.stone, 0.1);
  box(g, 0, 0.92, -0.33, 1.38, 0.45, 0.16, C.ink, 0.05);
  print(g, 0, 0.94, -0.237, 1.05, 0.27, "CAIXA", "#233e3b", "#cde8b2");
  for (let j = 0; j < 5; j++)
    for (let k = 0; k < 3; k++)
      box(
        g,
        -0.4 + j * 0.19,
        0.79,
        0.03 + k * 0.14,
        0.13,
        0.035,
        0.095,
        j === 4 ? C.red : C.cream,
        0.012,
      );
  return g;
}
export function lamp(p, x, y, z) {
  let g = group(p, x, y, z);
  cyl(g, 0, 0.08, 0, 0.42, 0.16, C.brass);
  rod(g, [0, 0.16, 0], [0, 1.37, -0.18], 0.055, C.brass);
  rod(g, [0, 1.37, -0.18], [0, 1.5, 0.19], 0.06, C.brass);
  ball(g, 0, 1.42, 0.26, 0.64, 0.23, 0.32, C.green);
  box(g, 0, 1.34, 0.25, 0.98, 0.06, 0.49, C.cream, 0.03);
  return g;
}
