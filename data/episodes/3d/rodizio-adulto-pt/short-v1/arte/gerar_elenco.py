"""Gera o elenco adulto do rodízio no MPFB (MakeHuman, só peças CC0) e exporta um GLB por personagem, com os
clipes da Quaternius UAL (CC0) levados para o esqueleto de nomes Mixamo.

Uso, na raiz:
  export BLENDER_USER_RESOURCES=$PWD/data/cache/blender-mpfb
  ~/.local/opt/blender-4.5.17-linux-x64/blender -b --python-exit-code 1 \
    --python <esta pasta>/gerar_elenco.py -- garcom cliente [moca senhor morena]

Saída: data/cache/arte-3d/rodizio-adulto/<nome>.glb e <nome>.json. O corpo sai em duas malhas: a da
cabeça, com as formas do rosto (ARKit e visemas), e o resto, sem formas, que é mais leve de desenhar.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import avental  # noqa: E402
import retarget  # noqa: E402
from bl_ext.user_default.mpfb.services import (  # noqa: E402
    ClothesService,
    ExportService,
    FaceService,
    HumanService,
    TargetService,
)

RAIZ = Path(__file__).resolve().parents[6]
CACHE = RAIZ / "data/cache/arte-3d"
DADOS = RAIZ / "data/cache/blender-mpfb/mpfb/data"
SAIDA = CACHE / "rodizio-adulto"

ELENCO = {
    # garçom: ~42 anos, forte, pele morena, barba curta, cabelo preto penteado para trás
    "garcom": {
        "macro": {
            "gender": 1.0,
            "age": 0.64,
            "muscle": 0.62,
            "weight": 0.64,
            "proportions": 0.55,
            "height": 0.52,
        },
        "raca": {"caucasian": 0.55, "african": 0.35, "asian": 0.10},
        "alvos": {
            "head-square": 0.45,
            "nose-scale-horiz-incr": 0.35,
            "nose-hump-incr": 0.3,
            "chin-width-incr": 0.35,
            "eyebrows-trans-down": 0.2,
            "l-eye-scale-incr": 0.25,
            "r-eye-scale-incr": 0.25,
            "mouth-scale-horiz-incr": 0.25,
        },
        "pele": "garcom.png",
        "olhos": "brown",
        "cabelo": "short04/short04",
        "sobrancelha": "eyebrow012",
        "roupas": ["male_casualsuit01", "shoes03"],
        "avental": True,
        "rosto": True,
        "clipes": ["Idle_Loop", "Walk_Loop", "Walk_Formal_Loop", "Idle_Talking_Loop"],
    },
    # cliente: ~29 anos, rosto oval, pele clara bronzeada, sem barba, cabelo castanho, camisa azul
    "cliente": {
        "macro": {
            "gender": 1.0,
            "age": 0.53,
            "muscle": 0.5,
            "weight": 0.5,
            "proportions": 0.6,
            "height": 0.5,
        },
        "raca": {"caucasian": 0.85, "african": 0.10, "asian": 0.05},
        "alvos": {
            "head-oval": 0.6,
            "nose-scale-vert-decr": 0.3,
            "nose-point-up": 0.3,
            "l-eye-scale-incr": 0.45,
            "r-eye-scale-incr": 0.45,
            "mouth-scale-horiz-incr": 0.35,
            "eyebrows-trans-up": 0.25,
            "chin-height-decr": 0.2,
        },
        "pele": "cliente.png",
        "olhos": "brownlight",
        "cabelo": "short02/short02",
        "sobrancelha": "eyebrow001",
        "encolhe": 0.965,
        "roupas": ["male_casualsuit03", "shoes01"],
        "rosto": True,
        "clipes": ["Sitting_Idle_Loop", "Sitting_Talking_Loop"],
    },
    # figurantes da vista de cima: malha leve, sem formas do rosto
    "moca": {
        "macro": {
            "gender": 0.0,
            "age": 0.52,
            "muscle": 0.45,
            "weight": 0.5,
            "proportions": 0.6,
            "height": 0.45,
        },
        "raca": {"caucasian": 0.6, "african": 0.2, "asian": 0.2},
        "alvos": {},
        "skin": "young_caucasian_female2",
        "olhos": "brown",
        "cabelo": "long01/long01",
        "sobrancelha": "eyebrow008",
        "roupas": ["female_elegantsuit01", "shoes01"],
        "leve": 0.3,
        "clipes": ["Sitting_Talking_Loop"],
    },
    "senhor": {
        "macro": {
            "gender": 1.0,
            "age": 0.82,
            "muscle": 0.4,
            "weight": 0.68,
            "proportions": 0.4,
            "height": 0.45,
        },
        "raca": {"caucasian": 0.9, "african": 0.05, "asian": 0.05},
        "alvos": {"head-round": 0.5},
        "skin": "old_caucasian_male",
        "olhos": "blue",
        "cabelo": "short04/short04",
        "sobrancelha": "eyebrow006",
        "roupas": ["male_casualsuit05", "shoes01"],
        "leve": 0.3,
        "clipes": ["Sitting_Idle_Loop"],
    },
    "morena": {
        "macro": {
            "gender": 0.0,
            "age": 0.6,
            "muscle": 0.45,
            "weight": 0.6,
            "proportions": 0.5,
            "height": 0.45,
        },
        "raca": {"caucasian": 0.2, "african": 0.75, "asian": 0.05},
        "alvos": {},
        "skin": "middleage_african_female",
        "olhos": "brown",
        "cabelo": "afro01/afro01",
        "sobrancelha": "eyebrow008",
        "roupas": ["female_casualsuit01", "shoes01"],
        "leve": 0.3,
        "clipes": ["Sitting_Talking_Loop"],
    },
}
INFLAR = 0.0035  # m, roupa para fora da pele


def achar(pasta: str, nome: str, ext: str) -> str:
    achados = sorted((DADOS / pasta).rglob(f"{nome}{ext}"))
    if not achados:
        raise SystemExit(f"não achei {pasta}/{nome}{ext}")
    return str(achados[0])


def criar(nome: str, d: dict):
    macro = {"cupsize": 0.45, "firmness": 0.5, **d["macro"], "race": d["raca"]}
    corpo = HumanService.create_human(macro_detail_dict=macro)
    corpo.name = nome
    for alvo, peso in d["alvos"].items():
        TargetService.load_target(corpo, TargetService.target_full_path(alvo), weight=peso)
    arm = HumanService.add_builtin_rig(corpo, "mixamo")
    skin = d.get("skin", "middleage_caucasian_male")
    HumanService.set_character_skin(achar(f"skins/{skin}", "*", ".mhmat"), corpo, skin_type="GAMEENGINE")

    def peca(arq: str, tipo: str, material: str | None = None):
        ob = HumanService.add_mhclo_asset(
            arq, corpo, asset_type=tipo, subdiv_levels=0, material_type="GAMEENGINE"
        )
        if material:
            trocar_material(ob, material)
        return ob

    pecas = {
        "olhos": peca(
            achar("eyes", "high-poly", ".mhclo"), "Eyes", achar("eyes/materials", d["olhos"], ".mhmat")
        )
    }
    pecas["sobrancelha"] = peca(achar("eyebrows", d["sobrancelha"], ".mhclo"), "Eyebrows")
    if d.get("rosto"):
        pecas["cilios"] = peca(achar("eyelashes", "eyelashes01", ".mhclo"), "Eyelashes")
        pecas["dentes"] = peca(achar("teeth", "teeth_base", ".mhclo"), "Teeth")
        pecas["lingua"] = peca(achar("tongue", "tongue01", ".mhclo"), "Tongue")
    base, mat = d["cabelo"].split("/")
    d.setdefault("encolhe", 1.0)
    pecas["cabelo"] = peca(
        achar(f"hair/{base}", base, ".mhclo"), "Hair", achar(f"hair/{base}", mat, ".mhmat")
    )
    for r in d["roupas"]:
        mat = d.get("materiais", {}).get(r)
        pecas[r] = peca(
            achar(f"clothes/{r}", r, ".mhclo"),
            "Clothes",
            achar(f"clothes/{mat}", mat.split("/")[1], ".mhmat") if mat else None,
        )
    return corpo, arm, pecas


def trocar_material(ob, mhmat: str) -> None:
    from bl_ext.user_default.mpfb.entities.material.mhmaterial import MhMaterial
    from bl_ext.user_default.mpfb.entities.nodemodel.v2.materials.nodewrappergameengine import (
        NodeWrapperGameEngine,
    )

    ob.data.materials.clear()
    m = bpy.data.materials.new(ob.name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    ob.data.materials.append(m)
    mh = MhMaterial()
    mh.populate_from_mhmat(mhmat)
    NodeWrapperGameEngine.create_instance(m.node_tree, mhmat=mh)


def imagem_base(ob):
    for n in ob.data.materials[0].node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED" and n.inputs["Base Color"].is_linked:
            no = n.inputs["Base Color"].links[0].from_node
            while no.type != "TEX_IMAGE":
                no = next(i for i in no.inputs if i.is_linked).links[0].from_node
            return no
    return None


def assar(corpo) -> None:
    TargetService.bake_targets(corpo)
    FaceService.load_targets(
        corpo, load_microsoft_visemes=False, load_meta_visemes=True, load_arkit_faceunits=True
    )
    FaceService.interpolate_targets(corpo)
    ExportService.bake_modifiers_remove_helpers(corpo, bake_masks=True, bake_subdiv=True, remove_helpers=True)


def inflar(ob, d: float) -> None:
    normais = [v.normal.copy() for v in ob.data.vertices]
    blocos = ob.data.shape_keys.key_blocks if ob.data.shape_keys else []
    for k in blocos:
        for i, n in enumerate(normais):
            k.data[i].co += n * d
    for v, n in zip(ob.data.vertices, normais, strict=True):
        v.co += n * d


def costurar_e_alisar(ob, z_min: float, alisar: bool = True) -> None:
    """Solda vértices repetidos (a roupa inflada abria fresta na costura) e arredonda gola e ombros, que
    aparecem de perto."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
    bmesh.ops.holes_fill(
        bm, edges=[e for e in bm.edges if e.is_boundary], sides=5
    )  # furinho na gola da malha original
    perto = [e for e in bm.edges if all(v.co.z > z_min and abs(v.co.x) < 0.34 for v in e.verts)]
    if alisar:
        bmesh.ops.subdivide_edges(bm, edges=perto, cuts=1, smooth=1.0, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True


def levantar_gola(ob) -> None:
    """A gola branca e o colete são peças coladas: 4 mm de distância evitam que um fure o outro."""
    uv = ob.data.uv_layers.active.data
    gola = {
        ob.data.loops[li].vertex_index
        for p in ob.data.polygons
        if 0.71 < sum(uv[li].uv.x for li in p.loop_indices) / len(p.loop_indices) < 0.80
        and 0.28 < sum(uv[li].uv.y for li in p.loop_indices) / len(p.loop_indices) < 0.49
        for li in p.loop_indices
    }
    normais = {i: ob.data.vertices[i].normal.copy() for i in gola}
    for i, n in normais.items():
        ob.data.vertices[i].co += n * 0.004
    # a gola ajustada ao corpo traz um triângulo dobrado, que aparecia como um furo bege: alisa só ela
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    dentro = [v for v in bm.verts if v.index in gola]
    for _ in range(6):
        bmesh.ops.smooth_vert(bm, verts=dentro, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(ob.data)
    bm.free()


def guardar_normais(ob) -> None:
    a = ob.data.attributes.new("nrm", "FLOAT_VECTOR", "POINT")
    n = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("normal", n)
    a.data.foreach_set("vector", n)


def devolver_normais(ob) -> None:
    """Normais de antes dos cortes: sem isso aparece uma costura onde a cabeça se separa do pescoço."""
    n = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.attributes["nrm"].data.foreach_get("vector", n)
    ob.data.normals_split_custom_set_from_vertices(n.reshape(-1, 3))
    ob.data.attributes.remove(ob.data.attributes["nrm"])


def esconder_pele_coberta(corpo, roupas: list) -> int:
    """Tira do corpo as faces cobertas pela roupa, com folga de um anel de vizinhos: pele que não existe não
    fura."""
    bm = bmesh.new()
    for r in roupas:
        bm.from_mesh(r.data)
    arvore = BVHTree.FromBMesh(bm)
    coberto = []
    for v in corpo.data.vertices:
        acerto = arvore.ray_cast(v.co + v.normal * -0.004, v.normal, 0.06)
        volta = arvore.ray_cast(v.co, (v.normal + Vector((0, 0, -0.5))).normalized(), 0.09)
        coberto.append(acerto[0] is not None and volta[0] is not None)
    bm.free()
    bc = bmesh.new()
    bc.from_mesh(corpo.data)
    bc.verts.ensure_lookup_table()
    nucleo = {v.index for v in bc.verts if coberto[v.index]}
    for _ in range(3):  # três anéis de folga: o punho e a gola são abertos e mostram um pouco para dentro
        nucleo = {
            v.index
            for v in bc.verts
            if v.index in nucleo and all(e.other_vert(v).index in nucleo for e in v.link_edges)
        }
    # ombro e clavícula: ali o pano é fechado, então a pele sai toda (um fio dela aparecia numa dobra da gola)
    nucleo |= {v.index for v in bc.verts if coberto[v.index] and 0.075 < abs(v.co.x) < 0.30}
    fora = [f for f in bc.faces if all(v.index in nucleo for v in f.verts)]
    n = len(fora)
    # a borda que sobra por baixo do pano afunda 6 mm: era ela que furava a gola quando o ombro mexia
    fundo = {v.index: v.normal.copy() * -0.006 for v in bc.verts if coberto[v.index]}
    bc.free()
    for bloco in corpo.data.shape_keys.key_blocks if corpo.data.shape_keys else []:
        for i, d in fundo.items():
            bloco.data[i].co += d
    for i, d in fundo.items():
        corpo.data.vertices[i].co += d
    bc = bmesh.new()
    bc.from_mesh(corpo.data)
    bc.verts.ensure_lookup_table()
    fora = [f for f in bc.faces if all(v.index in nucleo for v in f.verts)]
    bmesh.ops.delete(bc, geom=fora, context="FACES")
    bc.to_mesh(corpo.data)
    bc.free()
    return n


def limpar_formas(ob, manter: bool, minimo: float = 0.0004) -> int:
    if not ob.data.shape_keys:
        return 0
    chaves = ob.data.shape_keys.key_blocks
    n = len(ob.data.vertices)
    base = np.empty(n * 3)
    chaves[0].data.foreach_get("co", base)
    for k in list(chaves)[1:]:
        co = np.empty(n * 3)
        k.data.foreach_get("co", co)
        if not manter or np.abs(co - base).max() < minimo:
            ob.shape_key_remove(k)
    if len(ob.data.shape_keys.key_blocks) == 1:
        ob.shape_key_remove(ob.data.shape_keys.key_blocks[0])
        return 0
    return len(ob.data.shape_keys.key_blocks) - 1


def separar_cabeca(corpo):
    """Corta o corpo em cabeça (faces que alguma forma do rosto mexe) e resto."""
    chaves = corpo.data.shape_keys.key_blocks
    n = len(corpo.data.vertices)
    base = np.empty(n * 3)
    chaves[0].data.foreach_get("co", base)
    mexe = np.zeros(n, bool)
    for k in list(chaves)[1:]:
        co = np.empty(n * 3)
        k.data.foreach_get("co", co)
        mexe |= np.abs(co - base).reshape(-1, 3).max(axis=1) > 1e-5
    # pescoço para cima fica junto, para o corte cair atrás da gola
    z = base.reshape(-1, 3)[:, 2]
    corte = min(z[mexe].min(), z.max() - 0.30)
    x = np.abs(base.reshape(-1, 3)[:, 0])
    bpy.ops.object.select_all(action="DESELECT")
    corpo.select_set(True)
    bpy.context.view_layer.objects.active = corpo
    for p in corpo.data.polygons:
        p.select = all(mexe[i] or (z[i] > corte and x[i] < 0.12) for i in p.vertices)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    cabeca = next(o for o in bpy.context.selected_objects if o is not corpo)
    cabeca.name = corpo.name + ".cabeca"
    return cabeca


def preparar_rosto(nome: str, d: dict, corpo, pecas: dict, r: dict) -> list:
    """Pele própria do personagem (mistura de peles.py); o corpo perde as formas e a cabeça fica com elas."""
    if "pele" in d:
        no = imagem_base(corpo)
        no.image = bpy.data.images.load(str(SAIDA / "peles" / d["pele"]))
    partes = []
    if d.get("rosto"):
        cabeca = separar_cabeca(corpo)
        r["formas_cabeca"] = limpar_formas(cabeca, True, 1e-5)
        partes.append(cabeca)
    limpar_formas(corpo, False)
    for k, ob in pecas.items():
        rosto = d.get("rosto") and k in ("olhos", "sobrancelha", "cilios", "dentes", "lingua")
        r[f"formas_{k}"] = limpar_formas(ob, bool(rosto), 0.0002)
    return partes


def reduzir_texturas(maximo: int) -> None:
    for img in bpy.data.images:
        lado = maximo * 2 if "pele" in img.filepath else maximo
        if max(img.size) > lado:
            img.scale(min(lado, img.size[0]), min(lado, img.size[1]))


def montar(nome: str) -> None:
    t0 = time.time()
    d = ELENCO[nome]
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.context.scene.render.fps = 30
    corpo, arm, pecas = criar(nome, d)
    assar(corpo)
    r: dict = {"nome": nome}
    if d["encolhe"] != 1.0:  # cabelo menos volumoso dos lados e no topo, sem mexer na linha da testa
        co = [v.co for v in pecas["cabelo"].data.vertices]
        cz, cy = min(c.z for c in co) * 0.35 + max(c.z for c in co) * 0.65, sum(c.y for c in co) / len(co)
        for c in co:
            c.x *= d["encolhe"]
            c.z = cz + (c.z - cz) * d["encolhe"] if c.z > cz else c.z
            c.y = cy + (c.y - cy) * (d["encolhe"] if c.y > cy else 1.0)
    roupas = [pecas[k] for k in d["roupas"]]
    guardar_normais(corpo)
    z_peito = arm.data.bones["mixamorig:Spine2"].head_local.z + 0.02
    for ob in roupas:
        if "leve" not in d and "casualsuit" in ob.name:
            costurar_e_alisar(ob, z_peito, alisar=not d.get("avental"))  # no garçom, alisar inchava a gola
        inflar(ob, INFLAR)
        if d.get("avental") and "casualsuit" in ob.name:
            levantar_gola(ob)
    r["faces_escondidas"] = esconder_pele_coberta(corpo, roupas)
    partes = preparar_rosto(nome, d, corpo, pecas, r)
    if d.get("avental"):
        pecas_avental = avental.criar(corpo, roupas, arm)
        partes += pecas_avental
        r["faces_sob_avental"] = avental.cortar_sob(roupas[0], arm)
    for ob in (corpo, *partes[:1]) if d.get("rosto") else (corpo,):
        devolver_normais(ob)
    objs = [corpo, *partes, *pecas.values()]
    if "leve" in d:
        for ob in objs:
            if len(ob.data.polygons) > 400:
                bpy.context.view_layer.objects.active = ob
                m = ob.modifiers.new("leve", "DECIMATE")
                m.ratio = d["leve"]
                bpy.ops.object.modifier_move_to_index(modifier="leve", index=0)
                bpy.ops.object.modifier_apply(modifier="leve")
    for b in arm.data.bones:
        b.name = b.name.replace("mixamorig:", "")
    r["altura"] = round(max((corpo.matrix_world @ v.co).z for o in objs for v in o.data.vertices), 3)
    r["clipes"], r["passada"] = retarget.clipes(arm, d["clipes"], CACHE)
    r["triangulos"] = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
    r["total_triangulos"] = sum(r["triangulos"].values())
    reduzir_texturas(1024 if "leve" not in d else 512)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [arm, *objs]:
        o.select_set(True)
        if o is not arm:
            o.data.name = o.name
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=str(SAIDA / f"{nome}.glb"),
        export_format="GLB",
        use_selection=True,
        export_animation_mode="ACTIONS",
        export_morph=True,
        export_morph_normal=False,
        export_morph_tangent=False,
        export_image_format="AUTO",
        export_yup=True,
    )
    r["segundos"] = round(time.time() - t0, 1)
    (SAIDA / f"{nome}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print("RESULTADO", json.dumps(r, ensure_ascii=False))


_ = ClothesService
for quem in sys.argv[sys.argv.index("--") + 1 :]:
    montar(quem)
