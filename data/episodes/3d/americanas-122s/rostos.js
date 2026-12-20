import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { Ator, piscar } from "./elenco/ator.js";
import { carregar } from "./elenco/elenco.js";
import { EXP } from "./elenco/expressoes.js";
import { chave, entre, suave } from "./elenco/util.js";
import { box, group, C, print } from "./objetos.js";

export const planos = [
  [16.7, 19.2, "fornecedor", "espera"],
  [30.84, 33.294, "fornecedor", "alivio"],
  [58.5, 61.375, "auditora", "consulta"],
  [69.47, 72.0, "auditora", "duvida"],
  [84.95, 87.56, "presidente", "racha"],
  [92.73, 94.756, "presidente", "revela"],
];
const V = (x, y, z) => new T.Vector3(x, y, z);
export async function retratos(scene) {
  const fornec = await carregar("cliente", {
    tintaCabelo: ["#432a18", 0.13],
    pelos: "#ab8876",
    mapaRoupa: "cliente_roupa.png",
  });
  const pres = await carregar("garcom", {
    cabelo: "#665c57",
    pelos: "#614637",
    avental: "#293b48",
    mapaRoupa: "garcom_roupa.png",
  });
  pres.malhas.forEach((m) => {
    if (/avental/i.test(m.name)) m.visible = false;
  });
  const gltf = await new GLTFLoader().loadAsync(
    "pacotes/piloto-riggado/ator.glb",
  );
  const audit = new Ator(gltf);
  const olhoCastanho = await new T.TextureLoader().loadAsync(
    "pacotes/rodizio-adulto/peles/garcom_olho.png",
  );
  olhoCastanho.colorSpace = T.SRGBColorSpace;
  olhoCastanho.flipY = false;
  olhoCastanho.anisotropy = 4;
  audit.malhas.forEach((m) => {
    m.castShadow = false;
    m.receiveShadow = false;
    if (/high-poly/.test(m.material.name)) {
      m.material.map = olhoCastanho;
      m.material.roughness = 0.32;
    }
    if (/casualsuit/.test(m.material.name)) {
      m.material = new T.MeshStandardMaterial({
        color: 0x384d59,
        roughness: 0.85,
      });
    }
    if (/eyebrow|eyelash|ponytail/.test(m.material.name)) {
      m.material.transparent = true;
      m.material.alphaTest = 0.19;
      m.material.side = T.DoubleSide;
    }
  });
  const people = { fornecedor: fornec, presidente: pres, auditora: audit };
  const decor = group(scene);
  let desk = box(decor, 0, 0, -0.9, 3, 2, 0.1, C.navy);
  let trims = [];
  for (let j = 0; j < 13; j++)
    trims.push(box(decor, (j - 6) * 0.18, 0, -0.83, 0.024, 2, 0.012, C.steel));
  let glow = box(decor, -0.52, 0, -0.8, 0.12, 2, 0.04, C.cream);
  let letter = group(scene);
  box(letter, 0, 0, 0, 0.255, 0.17, 0.002, C.paper);
  for (let j = 0; j < 4; j++)
    box(
      letter,
      0,
      0.046 - j * 0.022,
      0.0014,
      0.21 - j * 0.018,
      0.004,
      0.002,
      C.stone,
    );
  const stage = group(scene);
  stage.add(decor, letter, ...Object.values(people).map((a) => a.obj));
  function animate(t) {
    let p = planos.find(([a, b]) => a <= t && t < b);
    stage.visible = !!p;
    if (!p) return null;
    let [a, b, role, beat] = p,
      u = (t - a) / (b - a),
      k = suave(entre(u, 0.12, 0.8)),
      who = people[role];
    Object.values(people).forEach(
      (person) => (person.obj.visible = person === who),
    );
    who.obj.position.set(0, 0, 0);
    who.obj.rotation.set(0, 0, 0);
    who.obj.scale.setScalar(1);
    stage.add(who.obj);
    let cl =
      role === "fornecedor"
        ? "Sitting_Idle_Loop"
        : role === "presidente"
          ? "Idle_Loop"
          : "idle";
    who.base({ [cl]: [1, t * 0.69] });
    const h = who.ponto("Head", 0, 0.07, 0);
    let poses = {
      espera: [
        "neutro",
        "preocupado",
        [0.31, -0.07, 0.72],
        [-0.21, -0.25, 0.6],
        -3,
      ],
      alivio: [
        "preocupado",
        "alegre",
        [-0.28, -0.27, 0.58],
        [0.31, 0.07, 0.79],
        4,
      ],
      consulta: [
        "neutro",
        "desejo",
        [0.29, 0.03, 0.7],
        [-0.11, -0.2, 0.53],
        -3,
      ],
      duvida: [
        "neutro",
        "franzida",
        [-0.23, -0.18, 0.54],
        [0.3, -0.04, 0.73],
        -7,
      ],
      racha: [
        "neutro",
        "preocupado",
        [-0.24, 0.09, 0.79],
        [0.17, -0.85, 0.75],
        5,
      ],
      revela: [
        "preocupado",
        "susto",
        [-0.24, -0.48, 0.75],
        [0.22, -0.09, 0.8],
        -4,
      ],
    };
    let [from, to, v0, v1, tilt] = poses[beat];
    let expr = {
      ...EXP,
      franzida: {
        browDownLeft: 1.25,
        browDownRight: 1.45,
        eyeSquintLeft: 0.45,
        eyeSquintRight: 0.5,
        mouthPressLeft: 0.63,
        mouthPressRight: 0.78,
        browInnerUp: 0.15,
        mouthFrownRight: 0.6,
      },
    };
    let eye = V(...v0)
      .lerp(V(...v1), suave(entre(u, 0.1, 0.46)))
      .add(h);
    let gaze = V(...v0)
      .lerp(V(...v1), suave(entre(u, 0.19, 0.83)))
      .add(h);
    who.tronco({
      inclina: (role === "auditora" ? 5 : 1) * k,
      ombros: beat === "alivio" ? 3 - 4 * k : 1.0,
      pende: 1.8 * k,
    });
    let eyes = who.olhar(gaze, {
      olho: eye,
      parte: 0.65,
      parteP: beat === "racha" ? 0.41 : 0.63,
      tomba: tilt * k,
    });
    let face = chave(k, [
      [0, expr[from]],
      [1, expr[to]],
    ]);
    let blink = piscar(t, [a + 0.56]);
    who.rosto({ ...face, ...eyes, eyeBlinkLeft: blink, eyeBlinkRight: blink });
    let head = who.ponto("Head", 0, 0.065, 0);
    decor.position.set(0, head.y, 0);
    desk.material.color.set(
      role === "auditora"
        ? 0x536d6c
        : role === "presidente"
          ? 0x384958
          : 0x966f52,
    );
    glow.position.x = role === "fornecedor" ? -0.39 : 0.45;
    letter.visible = role === "auditora";
    letter.position.copy(head).add(V(-0.085, -0.225, 0.26));
    letter.rotation.set(-0.27 + 0.22 * k, -0.25, -0.06 + 0.1 * k);
    let yaw = role === "auditora" ? -9 : role === "fornecedor" ? 11 : 15;
    return [head.x, head.y - 0.005, head.z, 0.305 - 0.012 * k, yaw, 3];
  }
  function pullHatch(room, t, progress) {
    room.g.add(pres.obj);
    pres.obj.visible = true;
    let step = suave(entre(t, 80.86, 82.2));
    pres.obj.position.set(
      1.14 + 0.38 * (1 - step),
      2.95 + 0.16 * Math.sin(step * Math.PI),
      0.85,
    );
    pres.obj.rotation.set(0, -1.82, 0);
    pres.obj.scale.setScalar(1.13);
    pres.base({ Idle_Loop: [1, t * 0.55] });
    let lean = suave(entre(t, 86.85, 87.8)) * (1 - 0.66 * progress);
    pres.tronco({ inclina: 14 + 43 * lean, torce: -8, ombros: 2 });
    let grip = new T.Vector3(0.36, 0.16, 1.78).applyMatrix4(
      room.lid.matrixWorld,
    );
    const gaze = pres.olhar(grip, { parte: 0.8, parteP: 0.83, aceno: 5 });
    const w = suave(entre(t, 86.72, 87.76));
    pres.alcancar("Right", {
      pos: grip,
      dedos: V(-0.2, -0.5, 0.8),
      palma: V(0, -1, 0),
      polo: V(0.74, -0.3, 0.51),
      peso: w,
    });
    pres.mao("Right", "relaxada", "talher", w);
    pres.rosto({ ...EXP.preocupado, ...gaze });
  }
  return { stage, animate, pres, pullHatch };
}
