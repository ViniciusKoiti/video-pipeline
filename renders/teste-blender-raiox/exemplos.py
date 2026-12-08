"""Cinco conceitos de plano como quadro parado, para o dono escolher o que vale animar.

Uso: blender -b --python exemplos.py -- --exemplo quarto|relogio|celular|barras|respiracao [--escala PCT]
Geometria toda feita aqui (Original). Rótulos só nomeiam; números do gráfico são de exemplo e estão marcados.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
import cena_raiox as base  # noqa: E402

AZUL, AMBAR, BRANCO = (0.16, 0.5, 1.0), (1.0, 0.55, 0.12), (1, 1, 1)


def cena(com_luz, escala):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 96 if com_luz else 16
    sc.cycles.use_denoising = com_luz
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.max_bounces = 4 if com_luz else 0
    sc.cycles.transparent_max_bounces = 24
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 10
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = escala
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("mundo")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.008, 0.02, 1)
    sc.world = w
    return sc


def camera(sc, pos, alvo, cima=(0, 0, 1), lente=50):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    bpy.context.collection.objects.link(cam)
    cam.data.lens = lente
    pos, alvo = Vector(pos), Vector(alvo)
    frente = (alvo - pos).normalized()
    lado = frente.cross(Vector(cima)).normalized()
    cam.location = pos
    cam.rotation_euler = Matrix((lado, lado.cross(frente), -frente)).transposed().to_euler()
    sc.camera = cam
    return cam, lado


def caixa(nome, pos, dim, mat, chanfro=0.0, suave=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    o = bpy.context.object
    o.name = nome
    o.scale = dim
    if chanfro:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = chanfro, 4
    if suave:
        o.modifiers.new("s", "SUBSURF").levels = 2
        for p in o.data.polygons:
            p.use_smooth = True
    o.data.materials.append(mat)
    return o


def fosco(nome, cor, rug=0.85):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1)
    b.inputs["Roughness"].default_value = rug
    return m


def texto(t, pos, tam, mat, cam, alinhar="CENTER"):
    return base.rotulo(t, pos, tam, mat, cam, entra=-30, alinhar=alinhar)


def linha(a, b, mat):
    base.linha(a, b, mat, entra=-30)


def luz(tipo, pos, energia, cor, tam=0.5, alvo=None):
    bpy.ops.object.light_add(type=tipo, location=pos)
    o = bpy.context.object
    o.data.energy = energia
    o.data.color = cor
    if tipo == "AREA":
        o.data.size = tam
    if alvo:
        o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


# ---------- 1. quarto à noite, com luz de verdade ----------
def quarto(sc):
    cam, _ = camera(sc, (1.45, -2.9, 2.6), (0.05, 1.05, 0.55), lente=30)
    caixa("chao", (0, 1, -0.01), (8, 8, 0.02), fosco("chao", (0.06, 0.045, 0.035)))
    caixa("parede", (0, 2.3, 1.5), (8, 0.04, 3), fosco("parede", (0.16, 0.17, 0.24)))
    caixa("parede2", (-1.7, 1, 1.5), (0.04, 8, 3), fosco("parede2", (0.14, 0.15, 0.22)))
    caixa("janela", (-0.75, 2.27, 1.65), (0.95, 0.02, 1.15), base.mat_luz("janela", (0.45, 0.62, 1.0), 0.9))
    moldura = fosco("moldura", (0.03, 0.03, 0.04))
    caixa("travessa", (-0.75, 2.25, 1.65), (0.95, 0.03, 0.04), moldura)
    caixa("montante", (-0.75, 2.25, 1.65), (0.04, 0.03, 1.15), moldura)
    luz("AREA", (-0.75, 2.15, 1.7), 110, (0.5, 0.66, 1.0), tam=1.0, alvo=(0.2, 0.9, 0.5))
    caixa("estrado", (0, 1.0, 0.16), (1.12, 2.12, 0.32), fosco("madeira", (0.09, 0.05, 0.03)), chanfro=0.02)
    caixa("colchao", (0, 1.0, 0.41), (1.02, 2.02, 0.2), fosco("colchao", (0.75, 0.75, 0.78)), chanfro=0.05)
    caixa(
        "travesseiro",
        (0, 1.74, 0.56),
        (0.62, 0.36, 0.12),
        fosco("fronha", (0.85, 0.85, 0.88)),
        chanfro=0.05,
        suave=True,
    )
    base.corpo(fosco("massinha", (0.78, 0.5, 0.38), 0.75))
    for nome in ("corpo", "cabeca"):
        bpy.data.objects[nome].location += Vector((0, 0.95, 0.44))
    caixa(
        "coberta",
        (0, 0.5, 0.6),
        (1.04, 1.1, 0.26),
        fosco("coberta", (0.10, 0.17, 0.33), 0.95),
        chanfro=0.09,
        suave=True,
    )
    caixa("criado", (0.86, 1.78, 0.26), (0.46, 0.4, 0.52), fosco("criado", (0.1, 0.06, 0.035)), chanfro=0.015)
    caixa(
        "relogio",
        (0.84, 1.72, 0.57),
        (0.24, 0.07, 0.1),
        fosco("relogio", (0.02, 0.02, 0.02), 0.4),
        chanfro=0.01,
    )
    texto("03:00", (0.84, 1.68, 0.57), 0.07, base.mat_luz("digitos", AMBAR, 6), cam)
    luz("POINT", (0.7, 1.55, 0.75), 9, (1.0, 0.55, 0.15))
    caixa("celular", (0.33, 1.0, 0.74), (0.075, 0.15, 0.008), base.mat_luz("tela", (0.6, 0.78, 1.0), 5))
    luz("AREA", (0.33, 1.0, 0.76), 5, (0.6, 0.78, 1.0), tam=0.12, alvo=(0.1, 1.5, 1.2))


# ---------- 2. relógio de 24 horas ----------
def angulo(h):
    return math.radians(90 - (h - 12) * 15)  # meio-dia em cima


def relogio(sc):
    cam, _ = camera(sc, (0, -0.6, 3.7), (0, 0.0, 0), cima=(0, 1, 0))
    vidro = base.mat_raiox("vidro", AZUL, 2.2, base=0.03)
    branco = base.mat_luz("branco", BRANCO, 2.0)
    noite = base.mat_luz("noite", (0.3, 0.25, 1.0), 2.5)
    r = 0.5
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.008, major_segments=96)
    base.liso(bpy.context.object, branco)
    for h in range(24):
        a = angulo(h)
        d = Vector((math.cos(a), math.sin(a), 0))
        base.cilindro("marca", d * (r - (0.07 if h % 6 == 0 else 0.035)), d * r, 0.004, branco)
    passos = 64
    for i in range(passos):  # arco da noite, das 22h às 6h
        a0, a1 = (angulo(22 + 8 * k / passos) for k in (i, i + 1))
        base.cilindro(
            "arco",
            (r * math.cos(a0), r * math.sin(a0), 0),
            (r * math.cos(a1), r * math.sin(a1), 0),
            0.022,
            noite,
        )
    for h, t in ((0, "0h"), (6, "6h"), (12, "12h"), (18, "18h")):
        a = angulo(h)
        texto(t, (0.63 * math.cos(a), 0.63 * math.sin(a), 0), 0.05, branco, cam)
    a = angulo(3)
    p = Vector((r * math.cos(a), r * math.sin(a), 0.02))
    base.esfera("agora", p, 0.035, base.mat_luz("agora", AMBAR, 9), seg=24)
    texto("03:00", (p.x * 0.52, p.y * 0.52 - 0.02, 0.05), 0.075, base.mat_luz("hora", AMBAR, 4), cam)
    base.esfera("sol", (0, 0.78, 0), 0.05, base.mat_luz("sol", (1.0, 0.8, 0.2), 6), seg=24)
    base.esfera("lua", (0, -0.78, 0), 0.05, base.mat_luz("lua", (0.8, 0.85, 1.0), 3), seg=24)
    base.esfera(
        "sombra", (0.028, -0.765, 0.03), 0.045, base.mat_luz("sombra", (0.004, 0.008, 0.02), 1), seg=24
    )
    base.corpo(vidro)  # quem dorme, no centro do mostrador
    for nome in ("corpo", "cabeca"):
        o = bpy.data.objects[nome]
        o.location = o.location * 0.4
        o.scale = o.scale * 0.4


# ---------- 3. celular em vista explodida ----------
def celular(sc):
    cam, lado = camera(sc, (3.9, -3.9, 3.05), (0.4, 0.2, 0.72))
    branco = base.mat_luz("branco", BRANCO, 2.0)
    camadas = (
        ("TAMPA", 0.0, base.mat_raiox("tampa", (0.2, 0.35, 0.8), 1.6, base=0.12, expo=1.5)),
        ("PLACA", 0.36, base.mat_raiox("placa", (0.15, 1.0, 0.45), 1.6, base=0.12, expo=1.5)),
        ("BATERIA", 0.72, None),
        ("TELA", 1.08, base.mat_luz("painel", (0.35, 0.6, 1.0), 1.1)),
        ("VIDRO", 1.44, base.mat_raiox("vidro", (0.7, 0.9, 1.0), 2.0, base=0.03, expo=2.0)),
    )
    for nome, z, mat in camadas:
        if mat:
            caixa(nome, (0, 0, z), (0.75, 1.6, 0.03), mat, chanfro=0.06)
        else:
            caixa(
                nome,
                (0, -0.1, z),
                (0.5, 0.95, 0.07),
                base.mat_raiox("bateria", AMBAR, 1.8, base=0.3, expo=1.4),
                chanfro=0.02,
            )
        p = Vector((0.375, 0.8, z)) if mat else Vector((0.25, 0.375, z))
        q = p + lado * 0.2
        linha(p, q, branco)
        texto(nome, q + lado * 0.03, 0.08, branco, cam, alinhar="LEFT")
    chip = base.mat_luz("chip", (0.4, 1.0, 0.6), 2.5)
    for x, y, dx, dy in (
        (0.1, 0.5, 0.2, 0.2),
        (-0.15, 0.2, 0.12, 0.25),
        (0.15, -0.3, 0.25, 0.12),
        (-0.1, -0.55, 0.15, 0.15),
    ):
        caixa("chip", (x, y, 0.39), (dx, dy, 0.025), chip)


# ---------- 4. gráfico de barras em 3D ----------
def barras(sc):
    cam, _ = camera(sc, (2.3, -3.9, 2.1), (0.1, 0, 0.85))
    branco = base.mat_luz("branco", BRANCO, 2.0)
    grade = base.mat_luz("grade", (0.1, 0.2, 0.45), 1.0)
    for i in range(-4, 5):
        base.cilindro("gx", (i * 0.25, -0.6, 0), (i * 0.25, 0.6, 0), 0.003, grade)
    for j in range(-2, 3):
        base.cilindro("gy", (-1.0, j * 0.3, 0), (1.0, j * 0.3, 0), 0.003, grade)
    alturas = (0.45, 0.75, 0.6, 1.0, 1.45)
    for i, h in enumerate(alturas):
        x = -0.72 + i * 0.36
        cor = AMBAR if i == len(alturas) - 1 else AZUL
        caixa("barra", (x, 0, h / 2), (0.24, 0.24, h), base.mat_raiox(f"b{i}", cor, 2.0, base=0.1, expo=1.6))
        caixa("topo", (x, 0, h), (0.24, 0.24, 0.012), base.mat_luz(f"t{i}", cor, 4))
        texto("ABCDE"[i], (x, 0, h + 0.13), 0.1, branco, cam)
    texto("DADO DE EXEMPLO", (0, 0, 1.95), 0.1, base.mat_luz("aviso", AMBAR, 3), cam)


# ---------- 5. respiração, de lado ----------
def respiracao(sc):
    cam, _ = camera(sc, (3.0, 0.35, 0.8), (0, 0.35, 0.5))
    vidro = base.mat_raiox("vidro", AZUL, 2.3, base=0.03)
    branco = base.mat_luz("branco", BRANCO, 2.2)
    ciano = base.mat_luz("ciano", (0.4, 0.9, 1.0), 4)
    pts = base.corpo(vidro)
    base.esqueleto(
        pts,
        base.mat_raiox("osso", (0.75, 0.9, 1.0), 0.6, base=0.06, expo=1.3),
        base.mat_raiox("cranio", (0.75, 0.9, 1.0), 0.6, expo=2.6),
    )
    caixa(
        "cama",
        (0, 0, -0.06),
        (1.0, 2.1, 0.1),
        base.mat_raiox("cama", (0.1, 0.2, 0.45), 0.6, base=0.25, expo=1.5),
        chanfro=0.03,
    )
    for dz, forca in ((0.34, 5), (0.44, 3), (0.54, 1.6)):  # o ar subindo da barriga
        base.cilindro(
            "ar", (0, 0.1, dz), (0, 0.3, dz), 0.006, base.mat_luz(f"ar{dz}", (0.4, 0.9, 1.0), forca)
        )
    for y0, y1, z, t in ((-0.12, 0.2, 1.3, "INSPIRA"), (-0.12, 0.68, 0.98, "SOLTA MAIS LONGO")):
        base.cilindro("barra", (0, y0, z), (0, y1, z), 0.022, ciano if z > 1.2 else branco)
        texto(t, (0, y0, z + 0.1), 0.085, branco, cam, alinhar="LEFT")


# ---------- 6. pilha de moedas repartida (economia) ----------
def moedas(sc):
    cam, lado = camera(sc, (3.3, -3.8, 2.9), (0.3, 0.1, 1.0))
    branco = base.mat_luz("branco", BRANCO, 2.0)
    grupos = (
        ("INSUMOS", 8, (0.16, 0.5, 1.0)),
        ("SALÁRIOS", 6, (0.2, 0.85, 0.9)),
        ("ALUGUEL", 4, (0.55, 0.45, 1.0)),
        ("LUCRO", 2, AMBAR),
    )
    z, alt, vao = 0.0, 0.07, 0.16
    for nome, n, cor in grupos:
        mat = base.mat_raiox(nome, cor, 1.5, base=0.05, expo=2.2)
        for _ in range(n):
            bpy.ops.mesh.primitive_cylinder_add(
                radius=0.3, depth=alt * 0.55, vertices=64, location=(0, 0, z + alt / 2)
            )
            base.liso(bpy.context.object, mat)
            z += alt
        meio = z - n * alt / 2
        pto = Vector((0.212, 0.212, meio))
        fim = pto + lado * 0.28
        linha(pto, fim, branco)
        texto(nome, fim + lado * 0.03, 0.085, branco, cam, alinhar="LEFT")
        z += vao
    texto("DE CADA R$ 100", (0, 0, z + 0.2), 0.11, branco, cam)
    texto("DADO DE EXEMPLO", (0, 0, z + 0.05), 0.07, base.mat_luz("aviso", AMBAR, 3), cam)


EXEMPLOS = {
    "moedas": (moedas, False),
    "quarto": (quarto, True),
    "relogio": (relogio, False),
    "celular": (celular, False),
    "barras": (barras, False),
    "respiracao": (respiracao, False),
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--exemplo", required=True, choices=sorted(EXEMPLOS))
    p.add_argument("--escala", type=int, default=100)
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    fn, com_luz = EXEMPLOS[a.exemplo]
    sc = cena(com_luz, a.escala)
    fn(sc)
    base.brilho(sc)
    saida = AQUI / "exemplos"
    saida.mkdir(exist_ok=True)
    sc.frame_set(1)
    sc.render.filepath = str(saida / f"{a.exemplo}.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
