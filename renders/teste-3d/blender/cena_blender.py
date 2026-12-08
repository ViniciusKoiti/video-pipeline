"""Monta no Blender a mesma cena de ../cena.json e renderiza com Cycles na GPU.

Uso: blender -b -P cena_blender.py -- <cena.json> <pasta_assets> <pasta_saida> [quadros: "todos" | "1,91,201"]
Coordenadas: o JSON está em Y para cima (glTF/three); no Blender (Z para cima) vira (x, -z, y), e a rotação em
torno de Y vira rotação em torno de Z com o mesmo sinal. Escrito na sessão de 2026-11-26.
"""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1 :]
CENA = json.loads(Path(ARGS[0]).read_text())
ASSETS = Path(ARGS[1])
SAIDA = Path(ARGS[2])
QUADROS = ARGS[3] if len(ARGS) > 3 else "todos"


def b(v):  # glTF (x, y, z) -> Blender (x, -z, y)
    return Vector((v[0], -v[2], v[1]))


def cor(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


def hash_(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def lerp(a, c, k):
    return a + (c - a) * k


def importar(rel):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ASSETS / rel))
    novos = [o for o in bpy.data.objects if o not in antes]
    raiz = bpy.data.objects.new(f"raiz-{Path(rel).stem}", None)
    bpy.context.scene.collection.objects.link(raiz)
    for o in novos:
        if o.parent is None:
            o.parent = raiz
    return raiz, novos


def material_cor(nome, hexa, emissao=0.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = cor(hexa)
    bsdf.inputs["Roughness"].default_value = 1.0
    return m


def cena_base():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    v = CENA["video"]
    s.render.resolution_x, s.render.resolution_y = v["largura"], v["altura"]
    s.render.fps = v["fps"]
    s.frame_start, s.frame_end = 1, v["fps"] * v["duracao"]
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for tipo in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = tipo
            prefs.get_devices()
            if any(d.type == tipo for d in prefs.devices):
                break
        except TypeError:
            continue
    for d in prefs.devices:
        d.use = d.type != "CPU"
    s.cycles.device = "GPU"
    s.cycles.samples = 32
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 4
    # Standard: fiel às cores chapadas dos modelos low-poly (o AgX dessatura claros e estoura o fogo
    # em branco)
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.render.image_settings.file_format = "PNG"
    # Céu visível (raio da câmera) separado da luz do céu: fundo azul cheio, iluminação ambiente fraca
    w = bpy.data.worlds.new("mundo")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    visto = nt.nodes.new("ShaderNodeBackground")
    visto.inputs["Color"].default_value = cor(CENA["ceu"])
    visto.inputs["Strength"].default_value = 1.0
    luz_ceu = nt.nodes.new("ShaderNodeBackground")
    luz_ceu.inputs["Color"].default_value = cor(CENA["luz"]["ambiente"]["ceu"])
    luz_ceu.inputs["Strength"].default_value = 0.45
    caminho = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    saida_w = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(caminho.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(luz_ceu.outputs["Background"], mix.inputs[1])
    nt.links.new(visto.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], saida_w.inputs["Surface"])
    s.world = w
    sol_cfg = CENA["luz"]["sol"]
    sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
    sol.data.energy = sol_cfg["intensidade"] * 1.9
    sol.data.color = cor(sol_cfg["cor"])[:3]
    sol.data.angle = math.radians(8)
    sol.rotation_euler = (-b(sol_cfg["direcao"])).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(sol)
    ch = CENA["chao"]
    bpy.ops.mesh.primitive_plane_add(size=ch["tamanho"])
    bpy.context.object.data.materials.append(material_cor("chao", ch["cor"]))
    for i, m in enumerate(ch["manchas"]):
        bpy.ops.mesh.primitive_circle_add(
            vertices=48, radius=m["raio"], fill_type="NGON", location=(m["centro"][0], -m["centro"][1], 0.003)
        )
        bpy.context.object.data.materials.append(material_cor(f"mancha{i}", m["cor"]))


def props():
    for p in CENA["props"]:
        raiz, _ = importar(p["modelo"])
        raiz.location = b(p["pos"])
        raiz.rotation_euler = (0, 0, math.radians(p.get("rot", 0)))
        raiz.scale = (p.get("escala", 1),) * 3


def achar_acao(acoes, nome):
    """O importador do glTF pode renomear a ação (ex.: 'walk_armature', 'character|walk'); casa pelo
    nome contido."""
    cands = sorted(
        (
            k
            for k in acoes
            if nome == k.split("|")[-1].split(".")[0]
            or k.startswith(nome + "_")
            or k.endswith("|" + nome)
            or k.startswith(nome)
        ),
        key=len,
    )
    if not cands:
        raise SystemExit(f"ação {nome!r} não encontrada entre {sorted(acoes)}")
    return acoes[cands[0]]


def personagens():
    fps = CENA["video"]["fps"]
    for c in CENA["personagens"]:
        acoes_antes = set(bpy.data.actions)
        raiz, novos = importar(c["modelo"])
        acoes = {a.name: a for a in bpy.data.actions if a not in acoes_antes}
        print("ACOES:", sorted(acoes))
        arm = next(o for o in novos if o.type == "ARMATURE")
        ad = arm.animation_data or arm.animation_data_create()
        ad.action = None
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
        trilha = ad.nla_tracks.new()
        for i, a in enumerate(c["acoes"]):
            act = acoes.get(a["anim"]) or achar_acao(acoes, a["anim"])
            ini = a["de"] * fps + 1
            strip = trilha.strips.new(f"{a['anim']}-{i}", int(ini), act)
            dur_act = act.frame_range[1] - act.frame_range[0]
            strip.repeat = max((a["ate"] - a["de"]) * fps / max(dur_act, 1), 0.01)
        for f in range(1, CENA["video"]["fps"] * CENA["video"]["duracao"] + 1):
            t = (f - 1) / fps
            a = next((x for x in c["acoes"] if x["de"] <= t < x["ate"]), c["acoes"][-1])
            if "caminho" in a:
                k = min(1, (t - a["de"]) / (a["ate"] - a["de"]))
                p0, p1 = a["caminho"]
                pos = [lerp(p0[i], p1[i], k) for i in range(3)]
                ang = math.atan2(p1[0] - p0[0], p1[2] - p0[2])
            else:
                pos, ang = a["pos"], math.radians(a.get("olhar", 0))
            raiz.location = b(pos)
            raiz.rotation_euler = (0, 0, ang)
            raiz.keyframe_insert("location", frame=f)
            raiz.keyframe_insert("rotation_euler", frame=f)


def fogo():
    fps = CENA["video"]["fps"]
    total = fps * CENA["video"]["duracao"]
    for e in (x for x in CENA["efeitos"] if x["tipo"] == "fogo"):
        mat = bpy.data.materials.new("fogo")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        info = nt.nodes.new("ShaderNodeObjectInfo")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 1.6
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(info.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        cores = [cor(h) for h in e["cores"]]
        luz = bpy.data.objects.new("luz-fogo", bpy.data.lights.new("luz-fogo", "POINT"))
        luz.data.color = cor(e["luz"]["cor"])[:3]
        luz.location = b([e["centro"][0], e["centro"][1] + 0.3, e["centro"][2]])
        bpy.context.scene.collection.objects.link(luz)
        parts = []
        for _i in range(e["particulas"]):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
            o = bpy.context.object
            o.data.materials.append(mat)
            parts.append(o)
        for f in range(1, total + 1):
            t = (f - 1) / fps
            ativo = t >= e["de"]
            luz.data.energy = (
                (e["luz"]["intensidade"] * 40 * (0.8 + 0.2 * math.sin(t * 23) * math.sin(t * 7.3)))
                if ativo
                else 0
            )
            luz.data.keyframe_insert("energy", frame=f)
            for i, o in enumerate(parts):
                fase = ((t - e["de"]) / e["vida"] + hash_(i)) % 1
                vis = ativo and (t - e["de"] >= hash_(i) * e["vida"])
                x = e["centro"][0] + (hash_(i + 10) * 2 - 1) * e["espalhar"][0] * (1 - fase * 0.6)
                z = e["centro"][2] + (hash_(i + 20) * 2 - 1) * e["espalhar"][1]
                o.location = b([x, e["centro"][1] + fase * e["subida"], z])
                o.scale = (lerp(e["tamanho"][0], e["tamanho"][1], fase) if vis else 0.0001,) * 3
                o.rotation_euler = (hash_(i + 30) * 6 + fase * 3, hash_(i + 40) * 6 + fase * 2, 0)
                o.color = cores[min(len(cores) - 1, int(fase * len(cores)))]
                for prop in ("location", "scale", "rotation_euler", "color"):
                    o.keyframe_insert(prop, frame=f)


def camera():
    fps = CENA["video"]["fps"]
    dur = CENA["video"]["duracao"]
    c = CENA["camera"]
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(c["fov"])
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    alvo = bpy.data.objects.new("alvo", None)
    alvo.location = b(c["alvo"])
    bpy.context.scene.collection.objects.link(alvo)
    tr = cam.constraints.new("TRACK_TO")
    tr.target, tr.track_axis, tr.up_axis = alvo, "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(1, fps * dur + 1):
        t = (f - 1) / fps
        az = math.radians(lerp(c["azimute"][0], c["azimute"][1], t / dur))
        cam.location = b(
            [c["alvo"][0] + c["raio"] * math.sin(az), c["altura"], c["alvo"][2] + c["raio"] * math.cos(az)]
        )
        cam.keyframe_insert("location", frame=f)


def main():
    cena_base()
    props()
    personagens()
    fogo()
    camera()
    s = bpy.context.scene
    SAIDA.mkdir(parents=True, exist_ok=True)
    lista = (
        range(s.frame_start, s.frame_end + 1) if QUADROS == "todos" else [int(x) for x in QUADROS.split(",")]
    )
    for f in lista:
        s.frame_set(f)
        s.render.filepath = str(SAIDA / f"{f:05d}.png")
        bpy.ops.render.render(write_still=True)


try:
    main()
except BaseException as err:  # o blender -b sai com 0 mesmo com erro no script
    import traceback

    traceback.print_exc()
    print("FALHOU:", err)
    sys.exit(1)
