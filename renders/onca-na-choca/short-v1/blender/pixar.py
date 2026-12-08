"""Teste "realista estilizado" (tipo animação de estúdio): peão e onça no Blender 4.2 Cycles.
Uso: blender -b -P pixar.py -- <pasta_saida> [amostras]. Escrito na sessão de 2026-12-03; só dois quadros
de teste.
Coordenadas Blender: Z para cima, os personagens olham para -Y, a câmera fica em -Y.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

ARGS = sys.argv[sys.argv.index("--") + 1 :]
SAIDA = Path(ARGS[0])
AMOSTRAS = int(ARGS[1]) if len(ARGS) > 1 else 128
SAIDA.mkdir(parents=True, exist_ok=True)


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], 1.0)


def tenta(f):
    try:
        f()
    except Exception as e:  # propriedade que muda entre versões: segue sem ela
        print("aviso:", e)


bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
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
S.cycles.device = "GPU"
S.cycles.samples = AMOSTRAS
S.cycles.use_denoising = True
S.cycles.max_bounces = 8
S.cycles.volume_bounces = 2
S.cycles.volume_step_rate = 2.0
tenta(lambda: setattr(S.cycles, "denoiser", "OPENIMAGEDENOISE"))
S.view_settings.view_transform = "Filmic"
S.view_settings.look = "Medium High Contrast"
S.view_settings.exposure = 0.3
S.render.image_settings.file_format = "PNG"


# ---------- materiais ----------
def no(nt, tipo, **v):
    n = nt.nodes.new(tipo)
    for k, x in v.items():
        n.inputs[k].default_value = x
    return n


def principled(nome, cor, rough=0.5, **extra):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(cor)
    b.inputs["Roughness"].default_value = rough
    for k, x in extra.items():
        tenta(lambda k=k, x=x: b.inputs[k].__setattr__("default_value", x))
    return m


def bump(m, escala, forca, tipo="noise", dist=2.0):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if tipo == "noise":
        t = no(nt, "ShaderNodeTexNoise", Scale=escala, Detail=8.0)
        nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
        h = t.outputs["Fac"]
    else:  # trançado de palha / fio de tecido
        t = no(nt, "ShaderNodeTexWave", Scale=escala, Distortion=dist, Detail=4.0)
        t.wave_type = "BANDS"
        nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
        h = t.outputs["Color"]
    bp = no(nt, "ShaderNodeBump", Strength=forca, Distance=0.02)
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])


pele = principled(
    "pele",
    "#e6a679",
    0.42,
    **{
        "Subsurface Weight": 0.45,
        "Subsurface Scale": 0.09,
        "Subsurface Radius": (1.0, 0.35, 0.2),
        "Coat Weight": 0.15,
        "Coat Roughness": 0.3,
    },
)
bump(pele, 260.0, 0.05)
camisa = principled("camisa", "#cdbf9d", 0.9, **{"Sheen Weight": 0.6, "Sheen Roughness": 0.5})
bump(camisa, 220.0, 0.35, "wave", 0.5)
palha = principled("palha", "#dcb45a", 0.55)
bump(palha, 70.0, 0.9, "wave", 5.0)
faixa = principled("faixa", "#5a3414", 0.7)
lenco = principled("lenco", "#c4281c", 0.8, **{"Sheen Weight": 0.5})
bump(lenco, 180.0, 0.25, "wave", 0.3)
calca = principled("calca", "#5a4630", 0.9)
bota = principled("bota", "#2e1c10", 0.35)
cabelo = principled("cabelo", "#4a2810", 0.45)
esclera = principled(
    "esclera", "#f4f1ea", 0.12, **{"Coat Weight": 1.0, "Coat Roughness": 0.0, "Subsurface Weight": 0.1}
)
iris = principled("iris", "#9a5018", 0.2, **{"Coat Weight": 1.0, "Coat Roughness": 0.0})
pupila = principled("pupila", "#050302", 0.1)
boca = principled("boca", "#6a1d14", 0.4)
bruxo = principled("brilho", "#ffffff", 1.0, **{"Emission Color": lin("#ffffff"), "Emission Strength": 25.0})
ferro = principled("ferro", "#1b1b1f", 0.5, Metallic=0.9)
chama = principled("chama", "#ffb050", 1.0, **{"Emission Color": lin("#ffa040"), "Emission Strength": 60.0})
amber = principled(
    "amber",
    "#e8a000",
    0.15,
    **{"Emission Color": lin("#ffb000"), "Emission Strength": 7.0, "Coat Weight": 1.0, "Coat Roughness": 0.0},
)
nariz = principled("nariz", "#1a0c0a", 0.3)


def padrao_onca(nt):
    """Rosetas pretas (Voronoi) sobre pelo alaranjado, barriga clara; devolve o socket de cor."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 0.8, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    vo = no(nt, "ShaderNodeTexVoronoi", Scale=9.0, Randomness=1.0)
    nt.links.new(mp.outputs["Vector"], vo.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.0, 0.16
    rp.color_ramp.elements[0].color = rp.color_ramp.elements[1].color = (0, 0, 0, 1)
    for pos, v in ((0.22, 1.0), (0.34, 1.0), (0.40, 0.0)):
        e = rp.color_ramp.elements.new(pos)
        e.color = (v, v, v, 1)
    nt.links.new(vo.outputs["Distance"], rp.inputs["Fac"])
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vo.outputs["Color"], sp.inputs["Color"])
    mantem = nt.nodes.new("ShaderNodeMath")
    mantem.operation, mantem.inputs[1].default_value = "GREATER_THAN", 0.35
    nt.links.new(sp.outputs["Red"], mantem.inputs[0])
    mask = nt.nodes.new("ShaderNodeMath")
    mask.operation = "MULTIPLY"
    nt.links.new(rp.outputs["Color"], mask.inputs[0])
    nt.links.new(mantem.outputs["Value"], mask.inputs[1])
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type = "RGBA"
    base.inputs["A"].default_value = lin("#c9791c")
    base.inputs["B"].default_value = lin("#120904")
    nt.links.new(mask.outputs["Value"], base.inputs["Factor"])
    sz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sz.inputs["Vector"])
    bar = nt.nodes.new("ShaderNodeMapRange")
    bar.inputs["From Min"].default_value, bar.inputs["From Max"].default_value = 0.62, 0.48
    nt.links.new(sz.outputs["Z"], bar.inputs["Value"])
    bar.clamp = True
    cm = nt.nodes.new("ShaderNodeMix")
    cm.data_type = "RGBA"
    cm.inputs["B"].default_value = lin("#ecd9a2")
    nt.links.new(bar.outputs["Result"], cm.inputs["Factor"])
    nt.links.new(base.outputs["Result"], cm.inputs["A"])
    return cm.outputs["Result"]


pelo_base = bpy.data.materials.new("pele-onca")
pelo_base.use_nodes = True
pb = pelo_base.node_tree.nodes["Principled BSDF"]
pb.inputs["Roughness"].default_value = 0.8
pelo_base.node_tree.links.new(padrao_onca(pelo_base.node_tree), pb.inputs["Base Color"])
pelo = bpy.data.materials.new("pelo-onca")
pelo.use_nodes = True
nt = pelo.node_tree
nt.nodes.clear()
hb = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
hb.parametrization = "COLOR"
hb.inputs["Roughness"].default_value = 0.4
nt.links.new(padrao_onca(nt), hb.inputs["Color"])
sd = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(hb.outputs["BSDF"], sd.inputs["Surface"])


# ---------- primitivas ----------
def aplica(o, m):
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def esfera(r, loc, esc=(1, 1, 1), m=None, rot=(0, 0, 0), seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=seg, ring_count=seg // 2, radius=r, location=loc, rotation=rot
    )
    o = bpy.context.object
    o.scale = esc
    return aplica(o, m)


def cilindro(r1, r2, h, loc, m, rot=(0, 0, 0), bisel=0.02, v=64):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    bv = o.modifiers.new("b", "BEVEL")
    bv.width, bv.segments = bisel, 4
    return aplica(o, m)


def caixa(esc, loc, m, rot=(0, 0, 0), bisel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = esc
    bv = o.modifiers.new("b", "BEVEL")
    bv.width, bv.segments = bisel, 4
    return aplica(o, m)


# ---------- peão ----------
def peao():
    esfera(0.42, (0, 0, 1.2), (1, 1, 1.02), pele)
    for lado in (-1, 1):
        esfera(0.09, (lado * 0.41, 0, 1.18), (0.55, 0.8, 1.1), pele, seg=24)
        esfera(0.125, (lado * 0.16, -0.345, 1.245), (1, 0.62, 1.15), esclera)
        esfera(0.078, (lado * 0.16, -0.402, 1.24), (1, 0.45, 1.12), iris)
        esfera(0.04, (lado * 0.16, -0.428, 1.24), (1, 0.4, 1.1), pupila, seg=32)
        esfera(0.02, (lado * 0.16 + 0.025, -0.44, 1.285), (1, 0.5, 1), bruxo, seg=16)
        esfera(
            0.2, (lado * 0.16, -0.335, 1.365), (0.58, 0.32, 0.1), pele, rot=(0, lado * 0.1, 0), seg=32
        )  # pálpebra superior
        cilindro(
            0.017,
            0.017,
            0.17,
            (lado * 0.16, -0.345, 1.415),
            cabelo,
            rot=(0, math.pi / 2 + lado * 0.14, 0),
            bisel=0.005,
            v=24,
        )
        cilindro(0.1, 0.085, 0.5, (lado * 0.44, 0, 0.62), camisa, rot=(0, lado * -0.25, 0))
        esfera(0.095, (lado * 0.51, 0, 0.36), (1, 1, 1), pele, seg=32)
        cilindro(0.105, 0.09, 0.45, (lado * 0.14, 0, 0.22), calca)
        caixa((0.2, 0.32, 0.12), (lado * 0.14, -0.05, 0.06), bota, bisel=0.04)
    esfera(0.06, (0, -0.405, 1.17), (1, 0.9, 0.95), pele, seg=32)
    esfera(0.05, (0, -0.352, 1.0), (1.3, 0.4, 0.75), boca, seg=24)
    cilindro(0.31, 0.34, 0.26, (0, 0, 1.64), palha, rot=(0.03, 0, 0), bisel=0.03)
    cilindro(0.335, 0.335, 0.07, (0, 0, 1.55), faixa, rot=(0.03, 0, 0), bisel=0.01)
    cilindro(0.6, 0.6, 0.05, (0, 0, 1.5), palha, rot=(0.05, 0, 0), bisel=0.02)
    cilindro(0.36, 0.30, 0.6, (0, 0, 0.64), camisa, bisel=0.05)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.3, minor_radius=0.075, major_segments=64, minor_segments=24, location=(0, 0, 0.94)
    )
    aplica(bpy.context.object, lenco)
    caixa((0.1, 0.045, 0.17), (0.1, -0.3, 0.83), lenco, rot=(0, 0.1, 0), bisel=0.02)
    # lampião na mão dele (esquerda da imagem)
    cilindro(0.075, 0.075, 0.18, (-0.56, -0.12, 0.45), ferro, bisel=0.01, v=12)
    esfera(0.055, (-0.56, -0.12, 0.45), (1, 1, 1), chama, seg=24)
    luz_pt("lampiao-peao", (-0.56, -0.2, 0.46), 220)


def luz_pt(nome, loc, w, cor="#ffa84c", raio=0.06):
    dados = bpy.data.lights.new(nome, "POINT")
    dados.energy, dados.color, dados.shadow_soft_size = w, lin(cor)[:3], raio
    o = bpy.data.objects.new(nome, dados)
    o.location = loc
    S.collection.objects.link(o)


# ---------- onça (metaball vira malha, ganha pelo) ----------
def onca(ox):
    mb = bpy.data.metaballs.new("onca")
    mb.resolution, mb.render_resolution, mb.threshold = 0.035, 0.025, 0.6
    ob = bpy.data.objects.new("onca", mb)
    ob.location = (ox, 0, 0)
    S.collection.objects.link(ob)
    R = 1.74

    def el(co, sz, tipo="ELLIPSOID", rot=None):
        e = mb.elements.new(type=tipo)
        e.co, e.radius, e.stiffness = co, R, 2.0
        e.size_x, e.size_y, e.size_z = sz
        if rot:
            e.rotation = Euler(rot).to_quaternion()

    el((0, 0.0, 0.72), (0.27, 0.95, 0.27))
    el((0, -0.5, 0.8), (0.3, 0.45, 0.31))
    el((0, 0.58, 0.72), (0.27, 0.4, 0.27))
    el((0, -0.9, 0.82), (0.2, 0.3, 0.2))
    el((0, -1.12, 0.8), (0.27, 0.27, 0.21))
    el((0, -1.33, 0.72), (0.11, 0.11, 0.075))
    for lado in (-1, 1):
        for y in (-0.58, 0.58):
            e = mb.elements.new(type="CAPSULE")
            e.co, e.radius, e.stiffness = (lado * 0.2, y, 0.4), 0.17, 2.0
            e.size_x, e.size_y, e.size_z = 0.3, 1.0, 1.0
            e.rotation = Euler((0, math.pi / 2, 0)).to_quaternion()
            el((lado * 0.2, y - 0.04, 0.07), (0.11, 0.16, 0.07))
    for i in range(7):
        e = mb.elements.new(type="BALL")
        e.co, e.radius, e.stiffness = (0, 1.0 + 0.2 * i, 0.82 + 0.03 * i * i * 0.35), 0.15 - 0.008 * i, 2.0
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.object
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(pelo_base)
    ob.data.materials.append(pelo)
    bpy.ops.object.particle_system_add()
    ps = ob.particle_systems[0].settings
    ps.type, ps.count, ps.hair_length = "HAIR", 9000, 0.028
    ps.child_type, ps.rendered_child_count = "INTERPOLATED", 10
    tenta(lambda: setattr(ps, "material_slot", pelo.name))
    tenta(lambda: setattr(ps, "radius_scale", 0.0016))
    tenta(lambda: setattr(ps, "child_length", 0.9))
    tenta(lambda: setattr(ps, "child_radius", 0.01))
    # partes soltas
    for lado in (-1, 1):
        esfera(
            0.095,
            (ox + lado * 0.19, -1.08, 1.0),
            (1, 0.55, 1.15),
            pelo_base,
            rot=(0.25, 0, lado * 0.2),
            seg=32,
        )
        esfera(0.056, (ox + lado * 0.125, -1.325, 0.85), (1, 0.8, 1), amber, seg=32)
        esfera(0.026, (ox + lado * 0.125, -1.375, 0.85), (0.3, 0.3, 1.1), pupila, seg=16)
    esfera(0.04, (ox, -1.44, 0.74), (1.2, 0.8, 0.8), nariz, seg=24)
    luz_pt("lampiao-onca", (ox - 1.7, -1.9, 0.9), 70)
    luz_pt("brasa-olho", (ox, -1.6, 0.9), 3, "#ffc040", 0.05)


# ---------- chão, grama, luar, névoa ----------
def ambiente():
    bpy.ops.mesh.primitive_plane_add(size=1, location=(4, 0, 0))
    ch = bpy.context.object
    ch.scale = (22, 16, 1)
    ch.data.materials.append(principled("chao", "#14301c", 0.95))
    bump(ch.data.materials[0], 6.0, 0.6)
    bpy.ops.object.shade_smooth()
    # capim: pelos verdes
    bpy.ops.mesh.primitive_plane_add(size=1, location=(4, 0, 0.001))
    gr = bpy.context.object
    gr.scale = (13, 9, 1)
    gm = bpy.data.materials.new("capim")
    gm.use_nodes = True
    nt = gm.node_tree
    nt.nodes.clear()
    hb = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    hb.parametrization = "COLOR"
    hb.inputs["Color"].default_value = lin("#1c3a26")
    hb.inputs["Roughness"].default_value = 0.5
    so = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(hb.outputs["BSDF"], so.inputs["Surface"])
    gr.data.materials.append(gm)
    bpy.ops.object.particle_system_add()
    ps = gr.particle_systems[0].settings
    ps.type, ps.count, ps.hair_length = "HAIR", 7000, 0.34
    ps.child_type, ps.rendered_child_count = "INTERPOLATED", 8
    tenta(lambda: setattr(ps, "radius_scale", 0.0035))
    tenta(lambda: setattr(ps, "child_length", 0.8))
    tenta(lambda: setattr(ps, "child_radius", 0.35))
    tenta(lambda: setattr(ps, "clump_factor", 0.4))
    # mundo noturno
    w = bpy.data.worlds.new("noite")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = lin("#0a1430")
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    S.world = w
    # luar por trás, em contraluz
    sol = bpy.data.lights.new("lua", "SUN")
    sol.energy, sol.color, sol.angle = 3.2, lin("#9bb8ff")[:3], math.radians(3)
    so = bpy.data.objects.new("lua", sol)
    so.rotation_euler = Vector((0.45, -0.7, -0.55)).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(so)
    # enchimento azul suave pela frente
    ar = bpy.data.lights.new("enche", "AREA")
    ar.energy, ar.color, ar.size = 60, lin("#6d8de0")[:3], 4
    ao = bpy.data.objects.new("enche", ar)
    ao.location = (-3, -4, 3)
    ao.rotation_euler = Vector((3, 4, -2)).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(ao)
    # névoa volumétrica
    bpy.ops.mesh.primitive_cube_add(size=1, location=(4, 0, 1.6))
    vo = bpy.context.object
    vo.scale = (26, 18, 3.4)
    vm = bpy.data.materials.new("nevoa")
    vm.use_nodes = True
    n2 = vm.node_tree
    n2.nodes.clear()
    pv = n2.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = lin("#7f9cd8")
    pv.inputs["Density"].default_value = 0.018
    pv.inputs["Anisotropy"].default_value = 0.5
    so2 = n2.nodes.new("ShaderNodeOutputMaterial")
    n2.links.new(pv.outputs["Volume"], so2.inputs["Volume"])
    vo.data.materials.append(vm)
    vo.display_type = "WIRE"


def camera(nome, loc, alvo, lente, fstop, foco, largura, altura):
    cd = bpy.data.cameras.new(nome)
    cd.lens, cd.sensor_fit = lente, "VERTICAL" if altura > largura else "HORIZONTAL"
    cd.sensor_height = cd.sensor_width = 36
    cd.dof.use_dof, cd.dof.aperture_fstop = True, fstop
    cd.dof.focus_distance = (Vector(foco) - Vector(loc)).length
    o = bpy.data.objects.new(nome, cd)
    o.location = loc
    o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(o)
    return o


peao()
onca(8.0)
ambiente()
tiros = [
    ("peao", camera("c1", (0.3, -4.6, 1.05), (0, 0, 0.95), 70, 2.8, (0, -0.4, 1.24), 720, 1280), 720, 1280),
    (
        "onca",
        camera("c2", (11.2, -4.6, 1.0), (8.0, -0.2, 0.62), 42, 3.5, (8.0, -1.3, 0.85), 1280, 720),
        1280,
        720,
    ),
]
for nome, cam, w, h in tiros:
    S.camera = cam
    S.render.resolution_x, S.render.resolution_y = w, h
    S.render.filepath = str(SAIDA / f"{nome}.png")
    bpy.ops.render.render(write_still=True)
    print("ok", nome)
