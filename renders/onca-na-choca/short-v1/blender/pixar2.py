"""Folhas de personagem no estilo Pixar com proporções realistas (peão e onça): Blender 4.2 Cycles.
Uso: blender -b -P pixar2.py -- <pasta_saida> <amostras> <escala_resolucao> <tiros|todos>
O peão é um boneco articulado (juntas = empties) em proporção de adulto (~7,5 cabeças); a onça é feita com
metaballs (corpo orgânico) e pelo. Coordenadas: Z para cima, os personagens olham para -Y, o lado esquerdo
do peão é +X. Escrito em 2026-12-03.
"""

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector

ARGS = sys.argv[sys.argv.index("--") + 1 :]
SAIDA = Path(ARGS[0])
SAIDA.mkdir(parents=True, exist_ok=True)
AMOSTRAS, ESCALA = int(ARGS[1]), float(ARGS[2])
QUERO = None if ARGS[3] == "todos" else set(ARGS[3].split(","))


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], 1.0)


def tenta(f):
    try:
        f()
    except Exception as e:
        print("aviso:", e)


bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
pf = bpy.context.preferences.addons["cycles"].preferences
for tipo in ("OPTIX", "CUDA"):
    try:
        pf.compute_device_type = tipo
        pf.get_devices()
        if any(d.type == tipo for d in pf.devices):
            break
    except TypeError:
        continue
for d in pf.devices:
    d.use = d.type != "CPU"
S.cycles.device = "GPU"
S.cycles.samples = AMOSTRAS
S.cycles.use_denoising = True
S.cycles.max_bounces = 8
S.cycles.volume_bounces = 1
tenta(lambda: setattr(S.cycles, "denoiser", "OPENIMAGEDENOISE"))
S.view_settings.view_transform = "Filmic"
S.view_settings.look = "Medium High Contrast"
S.render.image_settings.file_format = "PNG"


# ---------- materiais ----------
def no(nt, tipo, **v):
    n = nt.nodes.new(tipo)
    for k, x in v.items():
        n.inputs[k].default_value = x
    return n


def pr(nome, cor, rough=0.5, **extra):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(cor)
    b.inputs["Roughness"].default_value = rough
    for k, x in extra.items():
        tenta(lambda k=k, x=x: b.inputs[k].__setattr__("default_value", x))
    return m


def bump(m, escala, forca, tipo="noise", dist=2.0, det=8.0):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if tipo == "noise":
        t = no(nt, "ShaderNodeTexNoise", Scale=escala, Detail=det)
        h = t.outputs["Fac"]
    else:
        t = no(nt, "ShaderNodeTexWave", Scale=escala, Distortion=dist, Detail=4.0)
        t.wave_type = "BANDS"
        h = t.outputs["Color"]
    nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
    bp = no(nt, "ShaderNodeBump", Strength=forca, Distance=0.01)
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])


PELE = pr(
    "pele",
    "#dba274",
    0.42,
    **{
        "Subsurface Weight": 0.5,
        "Subsurface Scale": 0.04,
        "Subsurface Radius": (1.0, 0.35, 0.2),
        "Coat Weight": 0.1,
        "Coat Roughness": 0.35,
    },
)
bump(PELE, 500.0, 0.04)
COURO = pr("couro", "#6d4426", 0.55, **{"Coat Weight": 0.15, "Coat Roughness": 0.4})
bump(COURO, 90.0, 0.6)
COURO2 = pr("couro-escuro", "#4a2c18", 0.6)
bump(COURO2, 120.0, 0.5)
LINHO = pr("linho", "#d8ccb0", 0.9, **{"Sheen Weight": 0.5})
bump(LINHO, 300.0, 0.3, "wave", 0.4)
CALCA = pr("calca", "#5a4a38", 0.85)
bump(CALCA, 200.0, 0.25, "wave", 0.4)
BOTA = pr("bota", "#2e1c10", 0.4)
bump(BOTA, 80.0, 0.3)
ESCLERA = pr(
    "esclera", "#f4f0e8", 0.1, **{"Coat Weight": 1.0, "Coat Roughness": 0.0, "Subsurface Weight": 0.15}
)
IRIS = pr("iris", "#7a4a1c", 0.2, **{"Coat Weight": 1.0, "Coat Roughness": 0.0})
PUPILA = pr("pupila", "#030201", 0.1)
BOCA = pr("boca", "#5a1c14", 0.35)
LABIO = pr("labio", "#b8685c", 0.4, **{"Subsurface Weight": 0.4})
BRILHO = pr("brilho", "#ffffff", 1.0, **{"Emission Color": lin("#ffffff"), "Emission Strength": 30.0})
SOBRA = pr("sobrancelha", "#2c1a0e", 0.5)
FERRO = pr("ferro", "#222226", 0.45, Metallic=0.9)
CHAMA = pr("chama", "#ffb050", 1.0, **{"Emission Color": lin("#ffa040"), "Emission Strength": 80.0})
BARBA = pr("barba", "#3a2a20", 0.7)
bump(BARBA, 900.0, 0.8, det=2.0)
AMBAR = pr(
    "ambar",
    "#e8a000",
    0.12,
    **{"Emission Color": lin("#ffb000"), "Emission Strength": 2.0, "Coat Weight": 1.0, "Coat Roughness": 0.0},
)
NARIZ = pr("nariz", "#1b0e0c", 0.3)
# barba por fazer: pontinhos escuros sobre a pele
BARBA.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin("#4a352a")


def padrao_onca(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 0.8, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    vo = no(nt, "ShaderNodeTexVoronoi", Scale=11.0, Randomness=1.0)
    nt.links.new(mp.outputs["Vector"], vo.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.0, 0.15
    rp.color_ramp.elements[0].color = rp.color_ramp.elements[1].color = (0, 0, 0, 1)
    for pos, v in ((0.21, 1.0), (0.33, 1.0), (0.39, 0.0)):
        e = rp.color_ramp.elements.new(pos)
        e.color = (v, v, v, 1)
    nt.links.new(vo.outputs["Distance"], rp.inputs["Fac"])
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vo.outputs["Color"], sp.inputs["Color"])
    mantem = nt.nodes.new("ShaderNodeMath")
    mantem.operation, mantem.inputs[1].default_value = "GREATER_THAN", 0.33
    nt.links.new(sp.outputs["Red"], mantem.inputs[0])
    mask = nt.nodes.new("ShaderNodeMath")
    mask.operation = "MULTIPLY"
    nt.links.new(rp.outputs["Color"], mask.inputs[0])
    nt.links.new(mantem.outputs["Value"], mask.inputs[1])
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type = "RGBA"
    base.inputs["A"].default_value = lin("#c8801e")
    base.inputs["B"].default_value = lin("#100803")
    nt.links.new(mask.outputs["Value"], base.inputs["Factor"])
    sz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sz.inputs["Vector"])
    bar = nt.nodes.new("ShaderNodeMapRange")
    bar.inputs["From Min"].default_value, bar.inputs["From Max"].default_value = 5.0, 6.0
    bar.clamp = True
    nt.links.new(sz.outputs["Z"], bar.inputs["Value"])
    cm = nt.nodes.new("ShaderNodeMix")
    cm.data_type = "RGBA"
    cm.inputs["B"].default_value = lin("#eddaa4")
    nt.links.new(bar.outputs["Result"], cm.inputs["Factor"])
    nt.links.new(base.outputs["Result"], cm.inputs["A"])
    return cm.outputs["Result"]


PELO_BASE = bpy.data.materials.new("pele-onca")
PELO_BASE.use_nodes = True
pb = PELO_BASE.node_tree.nodes["Principled BSDF"]
pb.inputs["Roughness"].default_value = 0.8
PELO_BASE.node_tree.links.new(padrao_onca(PELO_BASE.node_tree), pb.inputs["Base Color"])
PELO = bpy.data.materials.new("pelo-onca")
PELO.use_nodes = True
nt = PELO.node_tree
nt.nodes.clear()
hb = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
hb.parametrization = "COLOR"
hb.inputs["Roughness"].default_value = 0.4
nt.links.new(padrao_onca(nt), hb.inputs["Color"])
so = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(hb.outputs["BSDF"], so.inputs["Surface"])


# ---------- primitivas ----------
def atualiza():
    bpy.context.view_layer.update()


def junta(o, pai):
    atualiza()
    o.parent = pai
    o.matrix_parent_inverse = pai.matrix_world.inverted()


def suave(o, m):
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    o.select_set(False)
    return o


def esf(nome, c, semi, m, pai=None, rot=(0, 0, 0), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=seg, ring_count=seg // 2, radius=1, location=c, rotation=rot
    )
    o = bpy.context.object
    o.name = nome
    o.scale = semi
    suave(o, m)
    if pai:
        junta(o, pai)
    return o


def seg(nome, a, b, r0, r1, m, pai=None, v=40):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r0, radius2=r1, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = nome
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    suave(o, m)
    if pai:
        junta(o, pai)
    return o


def membro(nome, pts, raios, m, pai):
    for i in range(len(pts) - 1):
        seg(f"{nome}-s{i}", pts[i], pts[i + 1], raios[i], raios[i + 1], m, pai)
    for i, (p, r) in enumerate(zip(pts, raios, strict=False)):
        esf(f"{nome}-j{i}", p, (r, r, r), m, pai, seg=24)


def semi(nome, c, r, m, pai, esc=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS")
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nome, me)
    o.location = c
    o.scale = tuple(r * s for s in esc)
    S.collection.objects.link(o)
    suave(o, m)
    junta(o, pai)
    return o


def junta_vazia(nome, loc, pai=None):
    e = bpy.data.objects.new(nome, None)
    e.location = loc
    S.collection.objects.link(e)
    if pai:
        junta(e, pai)
    atualiza()
    return e


def apaga_tudo(prefixo):
    for o in list(bpy.data.objects):
        if o.name.startswith(prefixo):
            bpy.data.objects.remove(o, do_unlink=True)


# ---------- peão (proporção realista, ~1,75 m) ----------
J = {}


def peao():
    apaga_tudo("pe:")
    apaga_tudo("on:")
    for ob in list(bpy.data.objects):
        if ob.name.startswith("onca"):
            bpy.data.objects.remove(ob, do_unlink=True)
    raiz = junta_vazia("pe:raiz", (0, 0, 0))
    J["raiz"] = raiz
    pel = junta_vazia("pe:pelve", (0, 0, 0.95), raiz)
    J["pelve"] = pel
    cin = junta_vazia("pe:cintura", (0, 0, 1.08), pel)
    J["cintura"] = cin
    pei = junta_vazia("pe:peito", (0, 0, 1.25), cin)
    J["peito"] = pei
    pes = junta_vazia("pe:pescoco", (0, 0, 1.50), pei)
    J["pescoco"] = pes
    cab = junta_vazia("pe:cabeca", (0, 0, 1.54), pes)
    J["cabeca"] = cab
    jaw = junta_vazia("pe:mandibula", (0, -0.005, 1.625), cab)
    J["mandibula"] = jaw
    # tronco, couro e camisa
    esf("pe:bacia", (0, 0, 0.95), (0.165, 0.10, 0.115), CALCA, pel)
    esf("pe:barriga", (0, 0, 1.09), (0.145, 0.095, 0.12), LINHO, cin)
    esf("pe:peitoral", (0, 0.002, 1.31), (0.185, 0.108, 0.165), LINHO, pei)
    esf("pe:gibao-peito", (0, 0, 1.31), (0.195, 0.118, 0.168), COURO, pei)
    esf("pe:gibao-cintura", (0, 0, 1.09), (0.153, 0.104, 0.115), COURO, cin)
    for s in (-1, 1):
        seg(f"pe:tira{s}", (s * 0.10, -0.115, 1.42), (-s * 0.07, -0.11, 1.12), 0.011, 0.011, COURO2, pei)
    seg("pe:cinto", (-0.15, -0.10, 0.99), (0.15, -0.10, 0.99), 0.017, 0.017, COURO2, cin)
    esf("pe:fivela", (0, -0.113, 0.99), (0.022, 0.006, 0.018), FERRO, cin, seg=16)
    seg("pe:pescoco-g", (0, 0, 1.47), (0, 0, 1.58), 0.052, 0.046, PELE, pes)
    seg("pe:gola", (0, 0, 1.455), (0, 0, 1.49), 0.075, 0.062, LINHO, pei)
    # cabeça
    esf("pe:cranio", (0, 0.006, 1.665), (0.078, 0.095, 0.099), PELE, cab)
    esf("pe:rosto", (0, -0.015, 1.623), (0.07, 0.077, 0.082), PELE, cab)
    esf("pe:maxilar", (0, -0.014, 1.585), (0.064, 0.07, 0.058), PELE, jaw)
    esf("pe:queixo", (0, -0.062, 1.563), (0.034, 0.03, 0.027), PELE, jaw, seg=24)
    for s_ in (-1, 1):
        esf(f"pe:barba-lado{s_}", (s_ * 0.046, -0.012, 1.572), (0.023, 0.052, 0.042), BARBA, jaw, seg=24)
    esf("pe:bigode", (0, -0.086, 1.606), (0.022, 0.006, 0.004), SOBRA, cab, seg=16)
    esf("pe:barba-queixo", (0, -0.061, 1.558), (0.0365, 0.0325, 0.0275), BARBA, jaw, seg=24)
    esf("pe:nariz-ponte", (0, -0.08, 1.645), (0.0095, 0.018, 0.028), PELE, cab, rot=(0.25, 0, 0), seg=24)
    esf("pe:nariz-ponta", (0, -0.098, 1.617), (0.0145, 0.0145, 0.0125), PELE, cab, seg=24)
    for s in (-1, 1):
        esf(f"pe:nariz-asa{s}", (s * 0.014, -0.092, 1.612), (0.011, 0.012, 0.01), PELE, cab, seg=16)
        esf(f"pe:sobrancelha-osso{s}", (s * 0.034, -0.074, 1.677), (0.031, 0.014, 0.01), PELE, cab, seg=24)
        esf(f"pe:maca{s}", (s * 0.048, -0.05, 1.622), (0.017, 0.014, 0.013), PELE, cab, seg=24)
        esf(
            f"pe:orelha{s}",
            (s * 0.078, 0.004, 1.64),
            (0.008, 0.019, 0.029),
            PELE,
            cab,
            rot=(0, 0, s * 0.15),
            seg=24,
        )
        olho = junta_vazia(f"pe:olho{s}", (s * 0.033, -0.073, 1.655), cab)
        J[f"olho{s}"] = olho
        esf(f"pe:esclera{s}", (s * 0.033, -0.073, 1.655), (0.0125, 0.0125, 0.0125), ESCLERA, olho, seg=32)
        esf(f"pe:iris{s}", (s * 0.033, -0.0855, 1.655), (0.0082, 0.004, 0.0082), IRIS, olho, seg=24)
        esf(f"pe:pupila{s}", (s * 0.033, -0.0888, 1.655), (0.0042, 0.002, 0.0042), PUPILA, olho, seg=16)
        esf(
            f"pe:brilho{s}",
            (s * 0.033 + 0.003, -0.089, 1.659),
            (0.0022, 0.0015, 0.0022),
            BRILHO,
            olho,
            seg=12,
        )
        J[f"palpebra{s}"] = semi(f"pe:palpebra{s}", (s * 0.033, -0.073, 1.655), 0.0138, PELE, olho)
        J[f"palpebra{s}"].rotation_euler = (-0.35, 0, 0)
        sb = junta_vazia(f"pe:sobr{s}", (s * 0.034, -0.082, 1.69), cab)
        J[f"sobr{s}"] = sb
        seg(
            f"pe:sobr-pelo{s}",
            (s * 0.012, -0.085, 1.69),
            (s * 0.056, -0.075, 1.693),
            0.0055,
            0.0045,
            SOBRA,
            sb,
            v=16,
        )
        esf(f"pe:sobr-ponta{s}", (s * 0.056, -0.075, 1.693), (0.0045, 0.0045, 0.0045), SOBRA, sb, seg=12)
    esf("pe:labio-sup", (0, -0.0835, 1.598), (0.018, 0.008, 0.0045), LABIO, cab, seg=24)
    esf("pe:cavidade", (0, -0.075, 1.59), (0.017, 0.012, 0.01), BOCA, cab, seg=24)
    esf("pe:labio-inf", (0, -0.081, 1.583), (0.016, 0.008, 0.0045), LABIO, jaw, seg=24)
    # chapéu de couro (meia-lua) com barbicacho
    esf("pe:chapeu-copa", (0, 0.008, 1.74), (0.108, 0.126, 0.082), COURO, cab)
    cb = junta_vazia("pe:chapeu-aba-j", (0, 0, 1.705), cab)
    J["aba"] = cb
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.2, depth=0.006, location=(0, 0.01, 1.705))
    o = bpy.context.object
    o.name = "pe:chapeu-aba"
    o.scale = (1.0, 1.08, 1.0)
    bv = o.modifiers.new("b", "BEVEL")
    bv.width, bv.segments = 0.003, 3
    suave(o, COURO2)
    junta(o, cb)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.108,
        minor_radius=0.0035,
        major_segments=64,
        minor_segments=8,
        location=(0, 0.008, 1.71),
    )
    o = bpy.context.object
    o.name = "pe:chapeu-costura"
    o.scale = (1.0, 1.15, 1.0)
    suave(o, COURO2)
    junta(o, cab)
    for s in (-1, 1):
        seg(
            f"pe:barbicacho{s}",
            (s * 0.095, -0.01, 1.675),
            (s * 0.04, -0.06, 1.556),
            0.0035,
            0.0035,
            COURO2,
            cab,
            v=12,
        )
    # braços (posição de repouso em A)
    for s, nm in ((1, "E"), (-1, "D")):
        om = junta_vazia(f"pe:ombro{nm}", (s * 0.195, 0, 1.43), pei)
        J[f"ombro{s}"] = om
        co = junta_vazia(f"pe:cotovelo{nm}", (s * 0.245, 0, 1.13), om)
        J[f"cotovelo{s}"] = co
        pu = junta_vazia(f"pe:punho{nm}", (s * 0.275, -0.01, 0.89), co)
        J[f"punho{s}"] = pu
        esf(f"pe:deltoide{nm}", (s * 0.2, 0, 1.415), (0.05, 0.048, 0.06), COURO, om)
        seg(f"pe:braco{nm}", (s * 0.195, 0, 1.43), (s * 0.245, 0, 1.13), 0.046, 0.04, COURO, om)
        esf(f"pe:cot{nm}", (s * 0.245, 0, 1.13), (0.037, 0.037, 0.037), COURO, om, seg=24)
        seg(f"pe:antebraco{nm}", (s * 0.245, 0, 1.13), (s * 0.275, -0.01, 0.92), 0.039, 0.03, LINHO, co)
        seg(f"pe:punho-g{nm}", (s * 0.275, -0.01, 0.93), (s * 0.277, -0.01, 0.90), 0.036, 0.034, COURO2, co)
        esf(f"pe:palma{nm}", (s * 0.28, -0.012, 0.855), (0.035, 0.018, 0.05), PELE, pu, seg=24)
        for k, off in enumerate((-0.021, -0.007, 0.007, 0.021)):
            f0 = Vector((s * (0.28 + off * 0.6), -0.016, 0.81))
            f1 = f0 + Vector((0, -0.014, -0.035))
            f2 = f1 + Vector((0, -0.016, -0.025))
            membro(f"pe:dedo{nm}{k}", [f0, f1, f2], [0.0075, 0.0068, 0.0058], PELE, pu)
        t0 = Vector((s * 0.253, -0.02, 0.86))
        membro(
            f"pe:polegar{nm}",
            [t0, t0 + Vector((s * 0.006, -0.03, -0.025)), t0 + Vector((s * 0.002, -0.05, -0.04))],
            [0.0095, 0.0085, 0.0075],
            PELE,
            pu,
        )
    # pernas (perneiras de couro e botas)
    for s, nm in ((1, "E"), (-1, "D")):
        qu = junta_vazia(f"pe:quadril{nm}", (s * 0.09, 0, 0.92), pel)
        J[f"quadril{s}"] = qu
        jo = junta_vazia(f"pe:joelho{nm}", (s * 0.095, -0.005, 0.50), qu)
        J[f"joelho{s}"] = jo
        to = junta_vazia(f"pe:tornozelo{nm}", (s * 0.095, 0, 0.085), jo)
        J[f"tornozelo{s}"] = to
        seg(f"pe:coxa{nm}", (s * 0.09, 0, 0.92), (s * 0.095, -0.005, 0.50), 0.083, 0.062, COURO, qu)
        esf(f"pe:jo{nm}", (s * 0.095, -0.005, 0.50), (0.06, 0.06, 0.06), COURO, qu, seg=24)
        seg(f"pe:canela{nm}", (s * 0.095, -0.005, 0.50), (s * 0.095, 0, 0.12), 0.06, 0.047, COURO, jo)
        seg(f"pe:cano{nm}", (s * 0.095, 0, 0.17), (s * 0.095, 0, 0.075), 0.056, 0.058, BOTA, to)
        esf(f"pe:peD{nm}", (s * 0.095, -0.05, 0.045), (0.043, 0.098, 0.04), BOTA, to, seg=32)
        esf(f"pe:calcanhar{nm}", (s * 0.095, 0.03, 0.05), (0.043, 0.05, 0.05), BOTA, to, seg=24)
    atualiza()


def lanterna(visivel=True, acesa=False):
    apaga_tudo("la:")
    if not visivel:
        return
    p = J["punho-1"]
    g = junta_vazia("la:g", (-0.27, -0.045, 0.80), p)
    seg("la:corpo", (-0.27, -0.045, 0.78), (-0.27, -0.045, 0.66), 0.032, 0.036, FERRO, g, v=8)
    esf(
        "la:vidro",
        (-0.27, -0.045, 0.715),
        (0.028, 0.028, 0.05),
        CHAMA if acesa else pr("vidro-apagado", "#3a3a30", 0.1, **{"Coat Weight": 1.0}),
        g,
        seg=24,
    )
    seg("la:topo", (-0.27, -0.045, 0.775), (-0.27, -0.045, 0.80), 0.036, 0.016, FERRO, g, v=8)
    if acesa:
        dados = bpy.data.lights.new("la:luz", "POINT")
        dados.energy, dados.color, dados.shadow_soft_size = 90, lin("#ffa84c")[:3], 0.03
        o = bpy.data.objects.new("la:luz", dados)
        o.location = (-0.27, -0.12, 0.74)
        S.collection.objects.link(o)


def zera():
    for _k, o in J.items():
        o.rotation_euler = (0, 0, 0)
    J["raiz"].location = (0, 0, 0)
    J["raiz"].rotation_euler = (0, 0, 0)
    for s in (-1, 1):
        J[f"palpebra{s}"].rotation_euler = (-0.35, 0, 0)
        J[f"sobr{s}"].rotation_euler = (0, 0, 0)
        J[f"sobr{s}"].location = J[f"sobr{s}"].location
    J["mandibula"].rotation_euler = (0, 0, 0)


def R(j, x=0.0, y=0.0, z=0.0):
    J[j].rotation_euler = (x, y, z)


def agacha(d):
    h = 0.84 - d
    a = math.acos(min(1, h / 0.84))
    for s in (-1, 1):
        R(f"quadril{s}", -a, 0, 0)
        R(f"joelho{s}", 2 * a, 0, 0)
        R(f"tornozelo{s}", -a, 0, 0)
    J["raiz"].location = (0, 0, -d)


def rosto(sobr_in=0.0, sobr_alt=0.0, palp=-0.35, boca=0.0, olhar=(0, 0)):
    for s in (-1, 1):
        J[f"sobr{s}"].rotation_euler = (0, 0, s * sobr_in)
        J[f"palpebra{s}"].rotation_euler = (palp, 0, 0)
        J[f"olho{s}"].rotation_euler = (olhar[1], 0, olhar[0])
    J["mandibula"].rotation_euler = (boca, 0, 0)
    for s in (-1, 1):
        J[f"sobr{s}"].location = (0, 0, sobr_alt)


def pose(nome):
    zera()
    rosto()
    if nome == "neutro":
        for s in (-1, 1):
            R(f"ombro{s}", 0, 0, s * 0.0)
    elif nome == "tenso":
        for s in (-1, 1):
            R(f"ombro{s}", -0.25, 0, s * -0.1)
            R(f"cotovelo{s}", -0.5, 0, 0)
            R(f"punho{s}", -0.1, 0, 0)
        R("cabeca", 0.04, 0, 0)
        R("peito", 0.04, 0, 0)
        rosto(sobr_in=0.35, sobr_alt=0.004, palp=-0.55, boca=0.08)
    elif nome == "ouve":
        R("pescoco", 0.02, 0, 0.55)
        R("cabeca", 0.03, 0, 0.4)
        R("peito", 0, 0, 0.12)
        for s in (-1, 1):
            R(f"ombro{s}", -0.1, 0, s * -0.05)
            R(f"cotovelo{s}", -0.3, 0, 0)
        rosto(sobr_in=0.3, sobr_alt=0.004, palp=-0.6, boca=0.05, olhar=(-0.35 * 1, 0))
    elif nome == "agacha":
        agacha(0.30)
        R("cintura", -0.30, 0, 0)
        R("peito", -0.18, 0, 0)
        R("cabeca", 0.25, 0, 0)
        for s in (-1, 1):
            R(f"ombro{s}", -0.55, 0, s * -0.1)
            R(f"cotovelo{s}", -1.4, 0, 0)
            R(f"punho{s}", -0.2, 0, 0)
        rosto(sobr_in=0.4, sobr_alt=0.005, palp=-0.65, boca=0.1)
    elif nome == "lanterna":
        agacha(0.18)
        R("cintura", -0.18, 0, 0)
        R("cabeca", 0.12, 0, 0)
        R("ombro-1", -1.15, 0, -0.05)
        R("cotovelo-1", -1.05, 0, 0)
        R("punho-1", -0.3, 0, 0)
        R("ombro1", -0.45, 0, 0.1)
        R("cotovelo1", -1.3, 0, 0)
        rosto(sobr_in=0.4, sobr_alt=0.005, palp=-0.7, boca=0.08)
    elif nome == "congela":
        agacha(0.22)
        R("cintura", -0.2, 0, 0)
        R("cabeca", 0.1, 0, 0.0)
        R("ombro-1", -1.35, 0, -0.1)
        R("cotovelo-1", -0.9, 0, 0)
        R("punho-1", -0.25, 0, 0)
        R("ombro1", -0.5, 0, 0.1)
        R("cotovelo1", -1.4, 0, 0)
        rosto(sobr_in=0.45, sobr_alt=0.006, palp=-0.85, boca=0.04, olhar=(0.3, 0))
    atualiza()


# expressões: (sobrancelha inclinada, altura, pálpebra, boca)
EXPR = {
    "ex_neutro": (0.0, 0.0, -0.35, 0.0),
    "ex_preocupado": (0.32, 0.004, -0.55, 0.05),
    "ex_medo": (0.5, 0.008, -0.95, 0.22),
    "ex_susto": (0.2, 0.012, -1.1, 0.45),
}


# ---------- onça (metaball, realista) ----------
def onca(escala=1.0, cabeca=1.0, pernas_k=1.0, pose_nome="em_pe", filhote=False, reduz=1.0):
    apaga_tudo("on:")
    apaga_tudo("pe:")
    apaga_tudo("la:")
    for ob in list(bpy.data.objects):
        if ob.type == "MESH" and ob.name.startswith("onca"):
            bpy.data.objects.remove(ob, do_unlink=True)
    mb = bpy.data.metaballs.new("onca:mb")
    mb.resolution, mb.render_resolution, mb.threshold = 0.03, 0.014 * escala, 0.6
    ob = bpy.data.objects.new("onca:mb", mb)
    S.collection.objects.link(ob)
    K = 1.74

    def el(c, sz, rot=None):
        e = mb.elements.new(type="ELLIPSOID")
        e.co, e.radius, e.stiffness = Vector(c) * escala, K * escala, 2.0
        e.size_x, e.size_y, e.size_z = (sz[0] * escala, sz[1] * escala, sz[2] * escala)
        if rot:
            e.rotation = Euler(rot).to_quaternion()
        return e

    def cap(a, b, r):
        a, b = Vector(a) * escala, Vector(b) * escala
        d = b - a
        e = mb.elements.new(type="CAPSULE")
        e.co, e.radius, e.stiffness = (a + b) / 2, K * r * escala, 2.0
        e.size_x, e.size_y, e.size_z = d.length / 2, 1.0, 1.0
        e.rotation = Vector((1, 0, 0)).rotation_difference(d)

    P = {  # pose: altura do corpo, inclinação do pescoço/cabeça (graus), giro da cabeça, distância dos pés
        "em_pe": dict(z=0.0, pesc=18, giro=0, pe=[(-0.08, 0), (0.0, 0), (0.0, 0), (0.0, 0)]),
        "espreita": dict(z=-0.14, pesc=-8, giro=0, pe=[(-0.17, 0.06), (0.06, 0), (0.07, 0), (-0.12, 0.0)]),
        "andando": dict(z=-0.02, pesc=10, giro=0, pe=[(-0.2, 0.09), (-0.02, 0.05), (0.1, 0.0), (0.04, 0.13)]),
        "agachada": dict(z=-0.2, pesc=-12, giro=0, pe=[(-0.06, 0), (0.0, 0), (0.09, 0), (0.09, 0)]),
        "olha": dict(z=-0.05, pesc=-2, giro=60, pe=[(-0.06, 0), (0.0, 0), (0.05, 0), (0.0, 0)]),
    }[pose_nome]
    z0 = P["z"]
    # corpo
    el((0, -0.34, 0.66 + z0 + (0.04 if pose_nome == "espreita" else 0)), (0.21, 0.27, 0.27))
    el((0, 0.0, 0.62 + z0), (0.17, 0.30, 0.2))
    el((0, 0.37, 0.64 + z0), (0.19, 0.25, 0.23))
    # pescoço e cabeça, girando em torno da base do pescoço
    base = Vector((0, -0.55, 0.7 + z0))
    pit = math.radians(P["pesc"])
    gi = math.radians(P["giro"])

    def na_cabeca(p):  # p é relativo à base do pescoço, com a cabeça olhando para -Y
        v = Vector(p)
        v = Euler((-pit * 0.0 + math.radians(-P["pesc"]) * 0.0, 0, 0)).to_matrix() @ v
        from mathutils import Matrix

        v = Matrix.Rotation(-pit * 0.0, 3, "X") @ v
        v = Matrix.Rotation(gi, 3, "Z") @ v
        v = Matrix.Rotation(math.radians(-P["pesc"] * 0.5), 3, "X") @ v
        return base + v

    el(na_cabeca((0, -0.06, 0.0)), (0.15 * cabeca, 0.2, 0.17 * cabeca))
    cc = na_cabeca((0, -0.30, -0.03))
    el(cc, (0.145 * cabeca, 0.17 * cabeca, 0.125 * cabeca))
    el(na_cabeca((0, -0.45, -0.065)), (0.085 * cabeca, 0.09 * cabeca, 0.06 * cabeca))
    el(na_cabeca((0, -0.38, -0.1)), (0.07 * cabeca, 0.1 * cabeca, 0.045 * cabeca))

    # pernas por IK plano simples: ombro/quadril -> pé
    def perna(x, quadril, pe_off, L1, L2, joelho_pra_tras):
        hip = Vector((x, quadril[0], quadril[1] + z0))
        foot = Vector((x + (0.03 if x > 0 else -0.03), quadril[0] + pe_off[0], 0.04 + pe_off[1]))
        d = foot - hip
        dist = min(d.length, (L1 + L2) * 0.995)
        dn = d.normalized()
        a = math.acos(max(-1, min(1, (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist))))
        lateral = Vector((0, 1, 0)) if joelho_pra_tras else Vector((0, -1, 0))
        perp = (lateral - dn * lateral.dot(dn)).normalized()
        knee = hip + dn * (L1 * math.cos(a)) + perp * (L1 * math.sin(a))
        cap(hip, knee, 0.075 if not joelho_pra_tras else 0.07)
        cap(knee, foot + Vector((0, 0, 0.02)), 0.045 if not joelho_pra_tras else 0.045)
        el(foot + Vector((0, -0.04, 0.0)), (0.058, 0.085, 0.04))
        return foot

    pes = []
    for i, (x, q, L1, L2, tras) in enumerate(
        [
            (0.12, (-0.33, 0.58), 0.30 * pernas_k, 0.28 * pernas_k, False),
            (-0.12, (-0.33, 0.58), 0.30 * pernas_k, 0.28 * pernas_k, False),
            (0.12, (0.38, 0.60), 0.33 * pernas_k, 0.33 * pernas_k, True),
            (-0.12, (0.38, 0.60), 0.33 * pernas_k, 0.33 * pernas_k, True),
        ]
    ):
        pes.append(perna(x, q, P["pe"][i], L1, L2, tras))
    # cauda
    for i in range(9):
        t = i / 8
        el(
            (0, 0.52 + 0.1 * i, 0.64 + z0 + 0.03 * math.sin(t * 2.2) * 3 - 0.0 * t),
            (0.045 - 0.006 * t, 0.07, 0.045 - 0.006 * t),
        )
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.object
    ob.name = "onca:corpo"
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(PELO_BASE)
    ob.data.materials.append(PELO)
    bpy.ops.object.particle_system_add()
    ps = ob.particle_systems[0].settings
    ps.type, ps.count, ps.hair_length = "HAIR", 14000, 0.03 * escala
    ps.child_type, ps.rendered_child_count = "INTERPOLATED", 12
    tenta(lambda: setattr(ps, "material_slot", PELO.name))
    tenta(lambda: setattr(ps, "radius_scale", 0.0012))
    tenta(lambda: setattr(ps, "child_radius", 0.01))
    # rosto: olhos âmbar, nariz, orelhas
    from mathutils import Matrix

    M = Matrix.Rotation(gi, 3, "Z") @ Matrix.Rotation(math.radians(-P["pesc"] * 0.5), 3, "X")
    for s in (-1, 1):
        o = esf(
            f"on:olho{s}",
            base + M @ Vector((s * 0.085 * cabeca, -0.435 * cabeca, 0.0)),
            (0.021 * cabeca, 0.012 * cabeca, 0.018 * cabeca),
            AMBAR,
            rot=(0, 0, s * 0.25),
            seg=24,
        )
        o.scale = Vector(o.scale) * escala
        esf(
            f"on:pupila{s}",
            base + M @ Vector((s * 0.085 * cabeca, -0.452 * cabeca, 0.0)),
            (0.004 * cabeca * escala, 0.006 * escala, 0.014 * cabeca * escala),
            PUPILA,
            seg=16,
        )
        esf(
            f"on:orelha{s}",
            base + M @ Vector((s * 0.115 * cabeca, -0.22 * cabeca, 0.125 * cabeca)),
            (0.04 * cabeca * escala, 0.018 * escala, 0.045 * cabeca * escala),
            PELO_BASE,
            rot=(0.2, 0, s * 0.3),
            seg=24,
        )
    esf(
        "on:nariz",
        base + M @ Vector((0, -0.535 * cabeca, -0.065 * cabeca)),
        (0.026 * cabeca * escala, 0.016 * escala, 0.02 * cabeca * escala),
        NARIZ,
        seg=24,
    )
    atualiza()
    if reduz != 1.0:  # filhote: o grupo inteiro encolhe junto (o pelo e as manchas acompanham)
        g = junta_vazia("on:grupo", (0, 0, 0))
        for o_ in [
            x for x in bpy.data.objects if x.name.startswith("on:") and x.parent is None and x is not g
        ] + [bpy.data.objects["onca:corpo"]]:
            junta(o_, g)
        g.scale = (reduz, reduz, reduz)
        atualiza()


# ---------- cenário, luz e câmeras ----------
def cena_base():
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    ch = bpy.context.object
    ch.name = "chao"
    ch.scale = (30, 30, 1)
    ch.data.materials.append(pr("chao", "#8a8d94", 0.95))
    return ch


CHAO = cena_base()
MUNDO = bpy.data.worlds.new("mundo")
MUNDO.use_nodes = True
S.world = MUNDO
LUZES = {"estudio": [], "noite": []}


def luz(grupo, nome, tipo, loc, alvo, energia, cor="#ffffff", tam=2.0):
    dados = bpy.data.lights.new(nome, tipo)
    dados.energy, dados.color = energia, lin(cor)[:3]
    if tipo == "AREA":
        dados.size = tam
    elif tipo == "SUN":
        dados.angle = math.radians(tam)
    o = bpy.data.objects.new(nome, dados)
    o.location = loc
    o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(o)
    LUZES[grupo].append(o)


luz("estudio", "key", "AREA", (-2.2, -3.2, 3.0), (0, 0, 1.0), 380, "#fff2e0", 2.5)
luz("estudio", "fill", "AREA", (3.0, -2.5, 1.6), (0, 0, 1.0), 140, "#dce8ff", 3.0)
luz("estudio", "rim", "AREA", (0.5, 3.2, 2.6), (0, 0, 1.0), 260, "#ffffff", 2.0)
luz("noite", "lua", "SUN", (0, 0, 0), (0, 0, 0), 6.0, "#9bb8ff", 3)
LUZES["noite"][0].rotation_euler = Vector((0.45, -0.7, -0.55)).to_track_quat("-Z", "Y").to_euler()
luz("noite", "enche-azul", "AREA", (-3, -4, 3), (0, 0, 1), 420, "#7d9be8", 4)
luz("noite", "enche-quente", "AREA", (2.5, -4, 1.6), (0, 0, 1.2), 60, "#ffcfa0", 2)


def ambiente(modo):
    nt = MUNDO.node_tree
    bg = nt.nodes["Background"]
    if modo == "estudio":
        bg.inputs["Color"].default_value = lin("#9a9ca4")
        bg.inputs["Strength"].default_value = 0.9
        CHAO.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin(
            "#a6a8ae"
        )
    else:
        bg.inputs["Color"].default_value = lin("#0c1a3a")
        bg.inputs["Strength"].default_value = 1.0
        CHAO.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin(
            "#17301f"
        )
    for g, ls in LUZES.items():
        for o in ls:
            o.hide_render = g != modo


def camera(loc, alvo, lente, fstop, foco):
    for o in list(bpy.data.objects):
        if o.name.startswith("cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("cam")
    cd.lens = lente
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.focus_distance = (Vector(foco) - Vector(loc)).length
    o = bpy.data.objects.new("cam", cd)
    o.location = loc
    o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(o)
    S.camera = o


def orbita(alvo, dist, az_graus, alt, lente=85, fstop=9.0, foco=None):
    az = math.radians(az_graus)
    loc = (alvo[0] + dist * math.sin(az), alvo[1] - dist * math.cos(az), alvo[2] + alt)
    camera(loc, alvo, lente, fstop, foco or alvo)


def render(nome, w, h):
    if QUERO is not None and nome not in QUERO:
        return
    S.render.resolution_x, S.render.resolution_y = int(w * ESCALA), int(h * ESCALA)
    S.render.filepath = str(SAIDA / f"{nome}.png")
    bpy.ops.render.render(write_still=True)
    print("ok", nome, flush=True)


def precisa(nome):
    return QUERO is None or nome in QUERO


# ===================== tiros =====================
ambiente("estudio")
if any(precisa(n) for n in ["pe_frente", "pe_34", "pe_perfil", "pe_costas"]):
    peao()
    lanterna(False)
    pose("neutro")
    for nome, az in (("pe_frente", 0), ("pe_34", 40), ("pe_perfil", 90), ("pe_costas", 180)):
        orbita((0, 0, 0.9), 5.6, az, 0.1, 85, 9.0)
        render(nome, 560, 900)
if any(precisa(n) for n in EXPR):
    if "pe:raiz" not in bpy.data.objects:
        peao()
    lanterna(False)
    pose("neutro")
    for nome, (si, sa, pa, bo) in EXPR.items():
        rosto(si, sa, pa, bo)
        orbita((0, 0.0, 1.63), 1.0, 18, 0.03, 85, 5.6, (0, -0.07, 1.65))
        render(nome, 640, 640)
AN = [
    ("an1_ouve", "ouve", False, False),
    ("an2_tenso", "tenso", False, False),
    ("an3_agacha", "agacha", False, False),
    ("an4_lanterna", "lanterna", True, False),
    ("an5_acende", "lanterna", True, True),
    ("an6_congela", "congela", True, True),
]
if any(precisa(n[0]) for n in AN) or precisa("clima_peao"):
    ambiente("noite")
    for nome, ps_, la, ac in AN:
        if not precisa(nome):
            continue
        peao()
        lanterna(la, ac)
        pose(ps_)
        # luz de baixo da lanterna: já é a PointLight; enquadra o corpo todo
        orbita((0, 0, 0.78), 5.2, 28, 0.2, 70, 3.5, (0, -0.08, 1.3))
        render(nome, 560, 900)
    if precisa("clima_peao"):
        peao()
        lanterna(True, True)
        pose("congela")
        orbita((-0.1, 0, 1.0), 2.7, 20, 0.2, 60, 2.8, (0, -0.08, 1.45))
        render("clima_peao", 720, 900)
ambiente("estudio")
ON = [("on_perfil", 90), ("on_34", 35), ("on_frente", 0), ("on_costas", 180)]
if any(precisa(n[0]) for n in ON):
    onca(pose_nome="em_pe")
    for nome, az in ON:
        orbita((0, 0, 0.55), 4.2, az, 0.1, 70, 9.0)
        render(nome, 900, 600)
for nome, pn, az in (
    ("on_espreita", "espreita", 55),
    ("on_andando", "andando", 80),
    ("on_agachada", "agachada", 18),
    ("on_olha", "olha", 12),
):
    if precisa(nome):
        onca(pose_nome=pn)
        orbita((0, 0, 0.5), 4.0, az, 0.1, 70, 9.0)
        render(nome, 900, 600)
for nome, az in (("fi_perfil", 90), ("fi_34", 35)):
    if precisa(nome):
        onca(escala=1.0, cabeca=1.3, pernas_k=0.8, pose_nome="em_pe", reduz=0.48)
        orbita((0, 0, 0.3), 2.6, az, 0.05, 70, 9.0)
        render(nome, 900, 600)
if precisa("clima_onca"):
    ambiente("noite")
    onca(pose_nome="olha")
    orbita((0, -0.7, 0.62), 2.6, 12, 0.0, 70, 2.8, (0, -0.95, 0.62))
    render("clima_onca", 900, 600)
