"""Teste de plano "raio-x vivo" no Blender (Cycles em CPU), 9:16, 5 s.

Uso: blender -b --python cena_raiox.py -- [--quadro N] [--escala PCT] [--amostras N] [--saida DIR]
Sem --quadro, renderiza a animação inteira em PNG. Tudo é geometria feita aqui (Original);
nenhum modelo de terceiros. Os rótulos não afirmam nada: é só teste de visual.
"""

import argparse
import contextlib
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

FPS = 24
QUADROS = 120
FONTE = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--quadro", type=int)
    p.add_argument("--escala", type=int, default=100)
    p.add_argument("--amostras", type=int, default=12)
    p.add_argument("--threads", type=int, default=10)
    p.add_argument("--saida", default=str(Path(__file__).parent / "quadros"))
    extra = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    return p.parse_args(extra)


# ---------- materiais ----------
def mat_raiox(nome, cor, forca, base=0.0, expo=2.0):
    """Vidro de raio-x: brilha nas bordas (ângulo rasante), some de frente."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    n, ln = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    mix = n.new("ShaderNodeMixShader")
    transp = n.new("ShaderNodeBsdfTransparent")
    emi = n.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = (*cor, 1)
    emi.inputs["Strength"].default_value = forca
    lw = n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    pot = n.new("ShaderNodeMath")
    pot.operation = "POWER"
    pot.inputs[1].default_value = expo
    soma = n.new("ShaderNodeMath")
    soma.operation = "ADD"
    soma.use_clamp = True
    soma.inputs[1].default_value = base
    ln.new(lw.outputs["Facing"], pot.inputs[0])
    ln.new(pot.outputs[0], soma.inputs[0])
    ln.new(soma.outputs[0], mix.inputs["Fac"])
    ln.new(transp.outputs[0], mix.inputs[1])
    ln.new(emi.outputs[0], mix.inputs[2])
    ln.new(mix.outputs[0], out.inputs["Surface"])
    return m


def mat_luz(nome, cor, forca):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    n, ln = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    emi = n.new("ShaderNodeEmission")
    emi.name = "luz"
    emi.inputs["Color"].default_value = (*cor, 1)
    emi.inputs["Strength"].default_value = forca
    ln.new(emi.outputs[0], out.inputs["Surface"])
    return m


def mat_sulcos(nome, escura, clara, forca):
    """Luz com desenho de sulcos (Voronoi, distância à borda) para o cérebro."""
    m = mat_luz(nome, clara, forca)
    n, ln = m.node_tree.nodes, m.node_tree.links
    vor = n.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 26
    rampa = n.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].position = 0.02
    rampa.color_ramp.elements[0].color = (*escura, 1)
    rampa.color_ramp.elements[1].position = 0.22
    rampa.color_ramp.elements[1].color = (*clara, 1)
    ln.new(vor.outputs["Distance"], rampa.inputs["Fac"])
    ln.new(rampa.outputs["Color"], n["luz"].inputs["Color"])
    return m


# ---------- geometria ----------
def liso(o, mat):
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def esfera(nome, pos, raio, mat, escala=(1, 1, 1), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=raio, location=pos, segments=seg, ring_count=seg // 2)
    o = bpy.context.object
    o.name = nome
    o.scale = escala
    return liso(o, mat)


def cilindro(nome, a, b, raio, mat, pela_base=False):
    """Cilindro de a até b. Com pela_base, a origem fica em a e a escala Z é o comprimento."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=raio, depth=1, vertices=16)
    o = bpy.context.object
    o.name = nome
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    if pela_base:
        for v in o.data.vertices:
            v.co.z += 0.5
        o.location = a
    else:
        o.location = (a + b) / 2
    o.scale = (1, 1, d.length)
    return liso(o, mat)


def corpo(mat):
    """Manequim deitado de costas, cabeça em +Y, feito com o modificador Skin."""
    pts = [  # (x, y, z, raio)
        (0, 0.00, 0.12, 0.125),  # 0 bacia
        (0, 0.20, 0.12, 0.120),  # 1 barriga
        (0, 0.42, 0.13, 0.150),  # 2 peito
        (0, 0.61, 0.12, 0.055),  # 3 pescoço
    ]
    arestas = [(0, 1), (1, 2), (2, 3)]
    for s in (1, -1):
        i = len(pts)
        pts += [
            (s * 0.20, 0.47, 0.12, 0.065),  # ombro
            (s * 0.28, 0.20, 0.10, 0.048),  # cotovelo
            (s * 0.31, -0.06, 0.09, 0.038),  # mão
            (s * 0.10, -0.06, 0.11, 0.090),  # quadril
            (s * 0.12, -0.46, 0.10, 0.062),  # joelho
            (s * 0.13, -0.86, 0.09, 0.042),  # tornozelo
            (s * 0.13, -0.90, 0.20, 0.038),  # ponta do pé
        ]
        arestas += [
            (2, i),
            (i, i + 1),
            (i + 1, i + 2),
            (0, i + 3),
            (i + 3, i + 4),
            (i + 4, i + 5),
            (i + 5, i + 6),
        ]
    me = bpy.data.meshes.new("corpo")
    me.from_pydata([p[:3] for p in pts], arestas, [])
    o = bpy.data.objects.new("corpo", me)
    bpy.context.collection.objects.link(o)
    o.modifiers.new("skin", "SKIN")
    for v, p in zip(me.skin_vertices[0].data, pts, strict=True):
        v.radius = (p[3], p[3])
    me.skin_vertices[0].data[0].use_root = True
    sub = o.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 3
    o.modifiers["skin"].use_smooth_shade = True
    o.data.materials.append(mat)
    esfera("cabeca", (0, 0.76, 0.14), 0.105, mat, escala=(0.9, 1.12, 0.95))
    return pts


def esqueleto(pts, mat, cranio):
    for i in range(20):  # coluna
        y = 0.02 + i * 0.03
        bpy.ops.mesh.primitive_cylinder_add(radius=0.017, depth=0.02, vertices=12, location=(0, y, 0.085))
        o = bpy.context.object
        o.rotation_euler = (math.pi / 2, 0, 0)
        liso(o, mat)
    for i in range(9):  # costelas
        y = 0.27 + i * 0.028
        r = 0.105 + 0.03 * math.sin(math.pi * (i + 1) / 10)
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r, minor_radius=0.006, location=(0, y, 0.125), major_segments=40, minor_segments=8
        )
        o = bpy.context.object
        o.rotation_euler = (math.pi / 2 + 0.25, 0, 0)
        o.scale = (1, 0.72, 1)
        liso(o, mat)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.095, minor_radius=0.016, location=(0, 0.0, 0.11), major_segments=40, minor_segments=10
    )
    o = bpy.context.object
    o.rotation_euler = (math.pi / 2 - 0.5, 0, 0)
    o.scale = (1, 0.7, 1)
    liso(o, mat)
    esfera("cranio", (0, 0.765, 0.14), 0.09, cranio, escala=(0.88, 1.1, 0.93))
    for base in (4, 11):  # ossos longos dos dois lados
        o, c, m, q, j, t = (pts[base + k][:3] for k in range(6))
        cilindro("umero", o, c, 0.011, mat)
        cilindro("radio", c, m, 0.009, mat)
        cilindro("femur", q, j, 0.015, mat)
        cilindro("tibia", j, t, 0.012, mat)
    cilindro("clavicula", pts[4][:3], pts[11][:3], 0.008, mat)


def cerebro(mat):
    o = esfera("cerebro", (0, 0.775, 0.15), 0.066, mat, escala=(0.95, 1.15, 0.8), seg=96)
    tex = bpy.data.textures.new("sulcos", "VORONOI")
    tex.noise_scale = 0.022
    d = o.modifiers.new("sulcos", "DISPLACE")
    d.texture = tex
    d.strength = 0.016
    d.mid_level = 0.5
    return o


def coracao(mat):
    o = esfera("coracao", (0.03, 0.40, 0.15), 0.04, mat, escala=(1, 1.2, 0.9))
    batida = 20  # quadros por batida (~72 bpm a 24 fps)
    for f in range(1, QUADROS + 1 + batida, batida):
        for df, s in ((0, 1.0), (3, 1.28), (7, 1.0), (10, 1.12), (14, 1.0)):
            o.scale = (s, 1.2 * s, 0.9 * s)
            o.keyframe_insert("scale", frame=f + df)
    return o


def sinais(mat):
    """Pontos de luz que descem do cérebro ao coração."""
    rota = [
        Vector(p)
        for p in ((0, 0.74, 0.13), (0, 0.66, 0.10), (0, 0.56, 0.09), (0, 0.46, 0.10), (0.03, 0.41, 0.14))
    ]
    passo, ciclo = 5, 30
    for k in range(6):
        o = esfera(f"sinal{k}", rota[0], 0.011, mat, seg=16)
        for f in range(1, QUADROS + 1):
            t = ((f - k * passo) % ciclo) / ciclo * (len(rota) - 1)
            i = min(int(t), len(rota) - 2)
            o.location = rota[i].lerp(rota[i + 1], t - i)
            o.keyframe_insert("location", frame=f)


def pulso(mat, lo, hi, periodo):
    s = mat.node_tree.nodes["luz"].inputs["Strength"]
    for f in range(1, QUADROS + 1, 2):
        s.default_value = lo + (hi - lo) * (0.5 - 0.5 * math.cos(2 * math.pi * f / periodo))
        s.keyframe_insert("default_value", frame=f)


def rotulo(texto, pos, tam, mat, cam, entra, alinhar="LEFT"):
    bpy.ops.object.text_add(location=pos)
    o = bpy.context.object
    o.data.body = texto
    o.data.size = tam
    o.data.align_x = alinhar
    o.data.align_y = "CENTER"
    with contextlib.suppress(RuntimeError):  # sem a fonte, fica a padrão do Blender
        o.data.font = bpy.data.fonts.load(FONTE)
    o.data.materials.append(mat)
    c = o.constraints.new("COPY_ROTATION")
    c.target = cam
    for f, s in ((entra, 0.0), (entra + 6, 1.08), (entra + 9, 1.0)):
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=f)
    return o


def linha(a, b, mat, entra):
    o = cilindro("linha", a, b, 0.0022, mat, pela_base=True)
    comp = o.scale.z
    for f, s in ((entra, 0.0), (entra + 8, comp)):
        o.scale = (1, 1, s)
        o.keyframe_insert("scale", frame=f)
    esfera("ponto", a, 0.007, mat, seg=16)


# ---------- câmera ----------
def suave(t):
    return t * t * (3 - 2 * t)


def camera():
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    bpy.context.collection.objects.link(cam)
    cam.data.lens = 50
    cam.data.dof.use_dof = False
    p0, a0 = Vector((0.30, -0.25, 2.95)), Vector((0.0, 0.02, 0.10))
    p1, a1 = Vector((0.36, 0.30, 1.5)), Vector((0.02, 0.60, 0.12))
    for f in range(1, QUADROS + 1):
        t = suave((f - 1) / (QUADROS - 1))
        pos, alvo = p0.lerp(p1, t), a0.lerp(a1, t)
        frente = (alvo - pos).normalized()
        lado = frente.cross(Vector((0, 1, 0))).normalized()
        cima = lado.cross(frente)
        rot = Matrix((lado, cima, -frente)).transposed()
        cam.location = pos
        cam.rotation_euler = rot.to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    return cam


def brilho(sc):
    sc.use_nodes = True
    t = sc.node_tree
    rl, comp = t.nodes["Render Layers"], t.nodes["Composite"]
    g = t.nodes.new("CompositorNodeGlare")
    for tipo in ("BLOOM", "FOG_GLOW"):
        try:
            g.glare_type = tipo
            break
        except TypeError:
            continue
    for nome, v in (("Threshold", 1.6), ("Strength", 0.55), ("Size", 0.5)):
        if nome in g.inputs:
            g.inputs[nome].default_value = v
    t.links.new(rl.outputs["Image"], g.inputs["Image"])
    t.links.new(g.outputs["Image"], comp.inputs["Image"])


def main():
    a = args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, QUADROS
    sc.render.fps = FPS
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.amostras
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.use_adaptive_sampling = False
    sc.render.threads_mode = "FIXED"
    sc.render.threads = a.threads
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = a.escala
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"

    w = bpy.data.worlds.new("mundo")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.008, 0.02, 1)
    sc.world = w

    vidro = mat_raiox("vidro", (0.16, 0.5, 1.0), 2.4, base=0.02, expo=2.2)
    osso = mat_raiox("osso", (0.75, 0.9, 1.0), 1.1, base=0.10, expo=1.3)
    m_cerebro = mat_sulcos("m_cerebro", (0.22, 0.03, 0.0), (1.0, 0.5, 0.12), 2)
    m_coracao = mat_luz("m_coracao", (1.0, 0.08, 0.1), 6)
    m_sinal = mat_luz("m_sinal", (0.6, 0.95, 1.0), 9)
    branco = mat_luz("branco", (1, 1, 1), 2.2)
    ambar = mat_luz("ambar", (1.0, 0.62, 0.15), 3.5)

    pts = corpo(vidro)
    esqueleto(pts, osso, mat_raiox("cranio", (0.75, 0.9, 1.0), 1.3, base=0.0, expo=2.6))
    cerebro(m_cerebro)
    coracao(m_coracao)
    sinais(m_sinal)
    pulso(m_cerebro, 1.3, 2.6, 30)
    pulso(m_coracao, 2.5, 5, 20)

    # cama e travesseiro, quase no escuro
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    cama = bpy.context.object
    cama.scale = (1.3, 2.4, 1)
    cama.data.materials.append(mat_luz("cama", (0.012, 0.022, 0.05), 1))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.78, 0.02))
    trav = bpy.context.object
    trav.scale = (0.55, 0.32, 0.07)
    trav.modifiers.new("b", "BEVEL").width = 0.03
    trav.data.materials.append(mat_raiox("trav", (0.1, 0.2, 0.45), 0.5, base=0.25, expo=1.5))

    cam = camera()
    sc.camera = cam
    rotulo("03:00", (-0.19, 0.98, 0.26), 0.07, ambar, cam, entra=20)
    linha((0.04, 0.80, 0.21), (0.115, 0.86, 0.27), branco, entra=52)
    rotulo("CÉREBRO", (0.125, 0.86, 0.27), 0.03, branco, cam, entra=60)
    linha((0.01, 0.39, 0.19), (-0.035, 0.245, 0.27), branco, entra=78)
    rotulo("CORAÇÃO", (-0.045, 0.235, 0.27), 0.03, branco, cam, entra=86, alinhar="RIGHT")
    brilho(sc)

    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    if a.quadro:
        sc.frame_set(a.quadro)
        sc.render.filepath = str(saida / f"teste-{a.quadro:04d}.png")
        bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = str(saida / "q-")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
