// Elenco: carrega os GLB do gerar_elenco.py e acerta os materiais (pele, olhos, dentes, cabelo em duas passadas, roupa).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { Ator } from "./ator.js";

const PASTA = "./pacotes/rodizio-adulto/";
const texturas = new THREE.TextureLoader();
async function mapa(url, cor = false, repete = 1) {
  const t = await texturas.loadAsync(url); t.flipY = false; t.anisotropy = 4;
  if (cor) t.colorSpace = THREE.SRGBColorSpace;
  if (repete !== 1) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repete, repete); }
  return t;
}

// cor do fundo da boca: vermelho escuro, nunca preto chapado. FUNDO_BOCA com ela bem aberta; FUNDO_RASO no sorriso
const FUNDO_BOCA = "#define FUNDO_BOCA vec3(0.050, 0.0065, 0.0055)\n#define FUNDO_RASO vec3(0.095, 0.004, 0.002)\n";

let linho; // trama de linho do Poly Haven (CC0) para o avental não parecer plástico
const trama = async () => { if (!linho) { linho = await texturas.loadAsync("./pacotes/polyhaven/texturas/rough_linen/nor_gl.jpg"); linho.wrapS = linho.wrapT = THREE.RepeatWrapping; linho.repeat.set(5, 5); linho.anisotropy = 4; } return linho; };

// cabelo, cílio e sobrancelha: primeiro o miolo opaco com recorte, depois a franja translúcida. O recorte sozinho deixa
// a testa serrilhada; a transparência sozinha erra a ordem dos fios.
function doisPassos(malha, m, corte = 0.55) {
  const miolo = m.clone(); miolo.onBeforeCompile = m.onBeforeCompile; miolo.customProgramCacheKey = m.customProgramCacheKey; miolo.transparent = false; miolo.alphaTest = corte; miolo.depthWrite = true; miolo.side = THREE.DoubleSide;
  const franja = m.clone(); franja.onBeforeCompile = m.onBeforeCompile; franja.customProgramCacheKey = m.customProgramCacheKey; franja.transparent = true; franja.alphaTest = 0.02; franja.depthWrite = false; franja.side = THREE.DoubleSide;
  malha.material = miolo;
  const g = malha.clone(); g.material = franja; g.castShadow = false; g.renderOrder = 5;
  if (malha.isSkinnedMesh) g.bind(malha.skeleton, malha.bindMatrix);
  malha.parent.add(g);
  return g;
}

export async function carregar(nome, estilo0 = {}, envOlho = null) {
  const estilo = { ...estilo0, envOlho };
  const gltf = await new GLTFLoader().loadAsync(`${PASTA}${nome}.glb`);
  const franjas = [], malhas = []; gltf.scene.traverse((n) => { if (n.isMesh) malhas.push(n); });
  const temRelevo = estilo.relevo !== false;
  const nrm = temRelevo ? await mapa(`${PASTA}peles/garcom_nrm.jpg`) : null, rug = temRelevo ? await mapa(`${PASTA}peles/${nome}_rug.jpg`) : null;
  for (const n of malhas) {
    const nm = n.material.name, m0 = n.material; n.castShadow = true; n.receiveShadow = true;
    const p = { map: m0.map, normalMap: m0.normalMap, color: m0.color, roughness: 0.85, metalness: 0 };
    if (/body/.test(nm)) {
      const m = new THREE.MeshStandardMaterial({ map: m0.map, normalMap: nrm, roughnessMap: rug, roughness: temRelevo ? 1 : 0.6, metalness: 0 });
      if (nrm) m.normalScale.set(estilo.relevoPele ?? 0.7, estilo.relevoPele ?? 0.7);
      m.color.set(estilo.pele || "#ffffff"); n.material = pele(m, estilo.palpebra ? palpebra(n, estilo.palpebra) : null);
    } else if (/high-poly/.test(nm)) {
      const olho = await mapa(`${PASTA}peles/${estilo.olho || `${nome}_olho.png`}`, true).catch(() => m0.map);
      n.material = new THREE.MeshStandardMaterial({ map: olho, roughness: 0.32, metalness: 0, alphaTest: 0.5, envMapIntensity: 0.9 }); n.castShadow = false;
      cornea(n, olho, estilo.envOlho);
    } else if (/teeth/.test(nm)) {
      n.material = new THREE.MeshStandardMaterial({ map: m0.map, roughness: 0.5, envMapIntensity: 0.35, color: "#fffaf0", emissive: "#9c8d7a", emissiveIntensity: 0.38, emissiveMap: m0.map }); n.castShadow = false;
      const zs = n.geometry.attributes.position; let frente = -9; for (let i = 0; i < zs.count; i++) frente = Math.max(frente, zs.getZ(i));
      // arcada de cima = o que o morph de abrir a boca não move; com a boca aberta ela desce 4,5 mm (senão o lábio a cobre
      // quando ele olha para baixo) e a de baixo some no vermelho escuro, em vez de deixar um dente solto no canto
      const abre = n.geometry.morphAttributes.position[n.morphTargetDictionary.jawOpen], cima = new Float32Array(zs.count);
      for (let i = 0; i < zs.count; i++) cima[i] = Math.hypot(abre.getX(i), abre.getY(i), abre.getZ(i)) < 0.002 ? 1 : 0;
      n.geometry.setAttribute("cima", new THREE.BufferAttribute(cima, 1));
      n.material.onBeforeCompile = (sh) => { // os dentes do fundo somem no escuro da boca; só os da frente pegam luz
        sh.vertexShader = "attribute float cima; uniform float uAberta; varying float vFundo, vLado, vCima;\n" + sh.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>\ntransformed.y -= 0.0045 * cima * uAberta; vCima = cima; vLado = position.x; vFundo = smoothstep(${(frente - 0.026).toFixed(4)}, ${(frente - 0.009).toFixed(4)}, position.z);`);
        sh.fragmentShader = `varying float vFundo, vLado, vCima; uniform float uAberta;\n${FUNDO_BOCA}` + sh.fragmentShader.replace("#include <opaque_fragment>", `outgoingLight = mix(FUNDO_RASO + outgoingLight * vec3(0.05, 0.015, 0.012), outgoingLight, vFundo);
          { float frontal = vCima * vFundo * (1.0 - smoothstep(0.013, 0.021, abs(vLado))); // boca aberta: só os dentes de cima da frente, e o resto no vermelho escuro
            outgoingLight = mix(outgoingLight, mix(FUNDO_BOCA, outgoingLight, frontal), uAberta); }
          #include <opaque_fragment>`);
        sh.uniforms.uAberta = n.material.userData.aberta;
      };
      n.material.userData.aberta = { value: 0 };
      n.material.customProgramCacheKey = () => `dente-${frente.toFixed(4)}`;
    } else if (/tongue/.test(nm)) {
      n.material = new THREE.MeshStandardMaterial({ map: m0.map, roughness: 0.4, color: "#6e302c" }); n.castShadow = false; n.visible = estilo.lingua === true; // sem fala, a língua só atrapalha
    } else if (/eyebrow|eyelash/.test(nm)) {
      n.material = new THREE.MeshStandardMaterial({ map: m0.map, color: estilo.pelos || "#ffffff", transparent: true, depthWrite: false, roughness: 0.9, side: THREE.DoubleSide });
      n.castShadow = false; n.renderOrder = 3;
    } else if (/short0|long01|afro|bob/.test(nm)) {
      const m = new THREE.MeshStandardMaterial({ map: m0.map, normalMap: m0.normalMap, color: estilo.cabelo || "#ffffff", roughness: 0.62, metalness: 0, envMapIntensity: 0.6 });
      if (estilo.tintaCabelo) tingir(...estilo.tintaCabelo)(m);
      franjas.push(doisPassos(n, m, estilo.corteCabelo || 0.5));
    } else if (/avental/.test(nm)) {
      n.material = new THREE.MeshStandardMaterial({ color: estilo.avental || "#3a2016", roughness: 0.92, metalness: 0, envMapIntensity: 0.6, side: THREE.DoubleSide, normalMap: await trama() });
    } else {
      n.material = new THREE.MeshStandardMaterial({ ...p, color: estilo.corRoupa || p.color, side: THREE.DoubleSide }); // gola e punho mostram o avesso
      if (m0.normalMap) n.material.normalScale.set(0.9, 0.9);
      if (estilo.mapaRoupa && /casualsuit/.test(nm)) n.material.map = await mapa(`${PASTA}peles/${estilo.mapaRoupa}`, true);
      const troca = estilo.roupa?.find(([re]) => re.test(nm)); if (troca) troca[1](n.material);
    }
  }
  return new Ator(gltf);
}

// córnea: a mesma malha do olho, só brilho somado por cima (o reflexo da janela é o que dá vida ao olhar)
function cornea(malha, olho, env) {
  const m = new THREE.MeshStandardMaterial({ map: olho, roughness: 0.03, metalness: 0, envMap: env || null, envMapIntensity: 0.55, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1 });
  m.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace("#include <map_fragment>", "diffuseColor = vec4(0.0, 0.0, 0.0, 1.0);"); };
  m.customProgramCacheKey = () => "cornea";
  const g = malha.clone(); g.material = m; g.castShadow = g.receiveShadow = false; g.renderOrder = 4;
  if (malha.isSkinnedMesh) g.bind(malha.skeleton, malha.bindMatrix);
  malha.parent.add(g);
}

// pálpebra fechada: na foto da pele o olho está entreaberto, e ao piscar a íris pintada se esticava na pálpebra, marrom-escura.
// peso = quanto o ponto anda no piscar; a cor de pele entra só durante a piscada (uPisca), com o olho aberto nada muda
function palpebra(n, cor) {
  const g = n.geometry, d = n.morphTargetDictionary, ms = d && [g.morphAttributes.position[d.eyeBlinkLeft], g.morphAttributes.position[d.eyeBlinkRight]]; if (!ms || !ms[0]) return null;
  const w = new Float32Array(g.attributes.position.count);
  for (let i = 0; i < w.length; i++) { const x = Math.min(1, Math.max(0, (Math.max(...ms.map((a) => Math.hypot(a.getX(i), a.getY(i), a.getZ(i)))) - 0.0008) / 0.0032)); w[i] = x * x * (3 - 2 * x); }
  // o sulco entre a pálpebra e a sobrancelha também é marrom na foto: a cor se espalha 13 mm para cima da pálpebra, sumindo aos poucos
  const p = g.attributes.position, nucleo = []; for (let i = 0; i < w.length; i++) if (w[i] > 0.9 && p.getZ(i) > 0.1) nucleo.push(i);
  for (let i = 0; i < w.length; i++) { if (w[i] > 0.9 || p.getZ(i) < 0.1 || p.getY(i) < 1.64) continue; let d2 = 1; for (const k of nucleo) d2 = Math.min(d2, (p.getX(i) - p.getX(k)) ** 2 + (p.getY(i) - p.getY(k)) ** 2 + (p.getZ(i) - p.getZ(k)) ** 2); const x = Math.max(0, 1 - Math.max(0, Math.sqrt(d2) - 0.003) / 0.010); w[i] = Math.max(w[i], x * x * (3 - 2 * x)); }
  g.setAttribute("palp", new THREE.BufferAttribute(w, 1)); return cor;
}

// pele: meia-luz avermelhada na borda da sombra, no lugar do espalhamento de verdade, que a CPU não paga
function pele(m, palp = null) {
  m.userData.aberta = { value: 0 }; if (palp) m.userData.pisca = { value: 0 };
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uAberta = m.userData.aberta;
    if (palp) {
      sh.uniforms.uPisca = m.userData.pisca; sh.uniforms.cPalp = { value: new THREE.Color(palp) };
      sh.vertexShader = "attribute float palp; varying float vPalp;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvPalp = palp;");
      sh.fragmentShader = "varying float vPalp; uniform float uPisca; uniform vec3 cPalp;\n" + sh.fragmentShader.replace("#include <map_fragment>", "#include <map_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, cPalp, vPalp * uPisca);");
    }
    sh.fragmentShader = "uniform float uAberta;\n" + FUNDO_BOCA + sh.fragmentShader.replace("#include <lights_physical_pars_fragment>", `#include <lights_physical_pars_fragment>
      #undef RE_Direct
      void RE_Direct_Pele(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
        RE_Direct_Physical(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
        float nl = dot(geometryNormal, directLight.direction);
        vec3 volta = max(vec3(0.0), (vec3(nl) + vec3(0.42, 0.16, 0.10)) / (1.0 + vec3(0.42, 0.16, 0.10))) - max(0.0, nl);
        reflectedLight.directDiffuse += max(volta, vec3(0.0)) * directLight.color * BRDF_Lambert(material.diffuseColor) * 0.75;
      }
      #define RE_Direct RE_Direct_Pele`).replace("#include <opaque_fragment>", `
      if (diffuseColor.r < 0.12 && diffuseColor.r > diffuseColor.g * 2.6) outgoingLight = mix(FUNDO_RASO + outgoingLight * 0.10, FUNDO_BOCA + outgoingLight * 0.10, uAberta); // dentro da boca: sem brilho
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => (palp ? "pele-palpebra" : "pele");
  return m;
}

// troca a cor de um tecido mantendo a trama: a textura vira cinza e recebe a cor pedida
export const tingir = (cor, media = 0.3, regiao = "true") => (m) => {
  m.onBeforeCompile = (sh) => {
    sh.uniforms.cTecido = { value: new THREE.Color(cor) };
    sh.fragmentShader = "uniform vec3 cTecido;\n" + sh.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
      { vec2 px = vMapUv; if (${regiao}) { float lum = dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15)); diffuseColor.rgb = cTecido * clamp(lum / ${media.toFixed(3)}, 0.25, 1.9); } }`);
  };
  m.customProgramCacheKey = () => `tecido-${cor}-${media}-${regiao}`;
};
