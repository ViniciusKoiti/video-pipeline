"""Corpo de vidro parametrizado: uma frente de relaxamento percorre as zonas na ordem do plano (JSON).

Uso: blender -b --python cena_corpo.py -- --plano plano-truque-militar.json [--quadro N] [--escala PCT]
     [--saida DIR]
Cada ponto do corpo ganha uma "ordem" (0 = testa ... 10 = pés); o que está antes da frente fica azul (solto),
o que está depois fica âmbar (tenso), e a frente é uma faixa clara. Geometria toda feita aqui (Original).
"""

import argparse
import contextlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
import cena_raiox as base  # noqa: E402

TENSO, SOLTO, FAIXA = (1.0, 0.42, 0.10), (0.16, 0.5, 1.0), (1.0, 1.0, 1.0)


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--plano", required=True)
    p.add_argument("--quadro", type=int)
    p.add_argument("--escala", type=int, default=75)
    p.add_argument("--amostras", type=int, default=12)
    p.add_argument("--threads", type=int, default=10)
    p.add_argument("--transparencia", type=int, default=24)
    p.add_argument("--saida", default=str(AQUI / "quadros-corpo"))
    return p.parse_args(sys.argv[sys.argv.index("--") + 1 :])


class Nos:
    """Atalhos para montar contas no material sem repetir a criação de nós."""

    def __init__(self, tree):
        self.n, self.ln = tree.nodes, tree.links

    def _liga(self, soquete, v):
        if isinstance(v, (int, float)):
            soquete.default_value = v
        else:
            self.ln.new(v, soquete)

    def conta(self, op, a, b=0.0):
        no = self.n.new("ShaderNodeMath")
        no.operation = op
        self._liga(no.inputs[0], a)
        self._liga(no.inputs[1], b)
        return no.outputs[0]

    def faixa(self, v, de0, de1, para0, para1):
        no = self.n.new("ShaderNodeMapRange")
        no.clamp = True
        self._liga(no.inputs["Value"], v)
        for nome, x in (("From Min", de0), ("From Max", de1), ("To Min", para0), ("To Max", para1)):
            no.inputs[nome].default_value = x
        return no.outputs["Result"]

    def escolhe(self, cond, sim, nao):
        """cond (0 ou 1) ? sim : nao"""
        return self.conta("ADD", nao, self.conta("MULTIPLY", cond, self.conta("SUBTRACT", sim, nao)))

    def cor(self, fac, a, b):
        no = self.n.new("ShaderNodeMix")
        no.data_type = "RGBA"
        self._liga(no.inputs["Factor"], fac)
        for nome, c in (("A", a), ("B", b)):
            alvo = no.inputs[nome]
            if isinstance(c, tuple):
                alvo.default_value = (*c, 1)
            else:
                self.ln.new(c, alvo)
        return no.outputs["Result"]


def ordem_do_ponto(k, x, y):
    """Ordem com folga entre as partes, para a faixa de uma não vazar na seguinte:
    0-2 cabeça (testa, rosto, mandíbula), 2,5-3 ombros, 3-5 braços e mãos, 5,5-6 peito, 6-7 barriga,
    7,3-8 perna direita, 8,4-9 perna esquerda, 9,4-10 pés."""
    ax = k.conta("ABSOLUTE", x)
    braco = k.conta(
        "MULTIPLY",
        k.conta("GREATER_THAN", ax, 0.2),
        k.conta("MULTIPLY", k.conta("GREATER_THAN", y, -0.12), k.conta("LESS_THAN", y, 0.52)),
    )
    perna = k.escolhe(
        k.conta("GREATER_THAN", x, 0.0), k.faixa(y, 0.0, -0.8, 8.4, 9), k.faixa(y, 0.0, -0.8, 7.3, 8)
    )
    tronco = k.faixa(y, -0.8, -0.92, 9.4, 10)
    for limite, valor in (
        (-0.8, perna),
        (0.0, k.faixa(y, 0.25, 0.0, 6, 7)),
        (0.25, k.faixa(y, 0.45, 0.25, 5.5, 6)),
        (0.45, k.faixa(y, 0.62, 0.45, 2.5, 3)),
        (0.62, k.faixa(y, 0.88, 0.64, 0, 2)),
    ):
        tronco = k.escolhe(k.conta("GREATER_THAN", y, limite), valor, tronco)
    return k.escolhe(braco, k.faixa(y, 0.5, -0.1, 3, 5), tronco)


def mat_corpo():
    m = base.mat_raiox("corpo_zonas", SOLTO, 2.2, base=0.03, expo=2.0)
    t = m.node_tree
    k = Nos(t)
    pos = t.nodes.new("ShaderNodeNewGeometry")
    xyz = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(pos.outputs["Position"], xyz.inputs[0])
    frente = t.nodes.new("ShaderNodeValue")
    frente.name = "frente"
    f = frente.outputs[0]
    ordem = ordem_do_ponto(k, xyz.outputs["X"], xyz.outputs["Y"])
    solto = k.faixa(k.conta("SUBTRACT", f, ordem), 0.0, 0.25, 0, 1)
    faixa = k.faixa(k.conta("ABSOLUTE", k.conta("SUBTRACT", f, ordem)), 0.0, 0.25, 1, 0)
    emi = next(n for n in t.nodes if n.type == "EMISSION")
    t.links.new(k.cor(faixa, k.cor(solto, TENSO, SOLTO), FAIXA), emi.inputs["Color"])
    t.links.new(
        k.conta("ADD", k.faixa(solto, 0, 1, 2.6, 1.9), k.conta("MULTIPLY", faixa, 2.0)),
        emi.inputs["Strength"],
    )
    # a faixa também aparece de frente, não só na borda
    soma = next(n for n in t.nodes if n.type == "MATH" and n.operation == "ADD" and n.use_clamp)
    t.links.new(k.conta("ADD", 0.03, k.conta("MULTIPLY", faixa, 0.15)), soma.inputs[1])
    return m, frente.outputs[0]


def chaves_da_frente(plano):
    """Lista [quadro, valor] da frente; planos antigos só têm zonas, e a frente sai delas."""
    if "frente" in plano:
        return plano["frente"]
    zonas = plano["zonas"]
    return [[1, -0.5], [zonas[0]["entra"], -0.5]] + [[z["sai"], z["ate"]] for z in zonas]


def anima_frente(soquete, chaves):
    for quadro, valor in chaves:
        soquete.default_value = valor
        soquete.keyframe_insert("default_value", frame=quadro)


def rotulos_na_tela(lista, mat, cam):
    """Rótulo preso à câmera, a 1 m dela: fica no mesmo lugar da tela com a câmera andando."""
    for r in lista:
        bpy.ops.object.text_add()
        o = bpy.context.object
        o.data.body = r["texto"]
        o.data.size = r.get("tamanho", 0.03)
        o.data.align_x, o.data.align_y = "CENTER", "CENTER"
        with contextlib.suppress(RuntimeError):  # sem a fonte, fica a padrão do Blender
            o.data.font = bpy.data.fonts.load(base.FONTE)
        o.data.materials.append(mat)
        o.parent = cam
        o.location = (0, r.get("altura", 0.25), -1)
        for f, e in (
            (r["entra"] - 1, 0.0),
            (r["entra"] + 5, 1.08),
            (r["entra"] + 8, 1.0),
            (r["sai"] - 3, 1.0),
            (r["sai"], 0.0),
        ):
            o.scale = (e, e, e)
            o.keyframe_insert("scale", frame=f)


def rotulos(zonas, cfg, mat, cam):
    for z in zonas:
        o = base.rotulo(z["rotulo"], cfg["pos"], cfg["tamanho"], mat, cam, entra=z["entra"], alinhar="CENTER")
        for f, s in ((z["sai"] - 3, 1.0), (z["sai"], 0.0)):
            o.scale = (s, s, s)
            o.keyframe_insert("scale", frame=f)


def forma(corpo, nome, desloca, chaves):
    """Chave de forma no esqueleto de pontos (o Skin acompanha): desloca = {indice: (dx, dy, dz)}."""
    if not corpo.data.shape_keys:
        corpo.shape_key_add(name="base")
    sk = corpo.shape_key_add(name=nome)
    for i, d in desloca.items():
        sk.data[i].co = corpo.data.vertices[i].co + Vector(d)
    for f, v in chaves:
        sk.value = v
        sk.keyframe_insert("value", frame=f)


def camera(cfg, quadros):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    bpy.context.collection.objects.link(cam)
    cam.data.lens = 50
    chaves = cfg.get("chaves") or [
        {"quadro": 1, "pos": cfg["de"], "alvo": cfg["alvo_de"]},
        {"quadro": quadros, "pos": cfg["ate"], "alvo": cfg["alvo_ate"]},
    ]
    for f in range(1, quadros + 1):
        antes = max((c for c in chaves if c["quadro"] <= f), key=lambda c: c["quadro"], default=chaves[0])
        depois = min((c for c in chaves if c["quadro"] > f), key=lambda c: c["quadro"], default=antes)
        vao = depois["quadro"] - antes["quadro"]
        t = base.suave((f - antes["quadro"]) / vao) if vao else 0.0
        pos = Vector(antes["pos"]).lerp(Vector(depois["pos"]), t)
        alvo = Vector(antes["alvo"]).lerp(Vector(depois["alvo"]), t)
        frente = (alvo - pos).normalized()
        lado = frente.cross(Vector((0, 1, 0))).normalized()
        cam.location = pos
        cam.rotation_euler = Matrix((lado, lado.cross(frente), -frente)).transposed().to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    return cam


def main():
    a = args()
    plano = json.loads(Path(a.plano).read_text())
    quadros = plano["quadros"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, quadros
    sc.render.fps = plano["fps"]
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.amostras
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = a.transparencia
    sc.render.threads_mode = "FIXED"
    sc.render.threads = a.threads
    sc.render.use_persistent_data = True
    sc.render.use_overwrite = False  # retomar um render parado sem refazer os quadros prontos
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = a.escala
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("mundo")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.008, 0.02, 1)
    sc.world = w

    vidro, frente = mat_corpo()
    pts = base.corpo(vidro)
    osso = base.mat_raiox("osso", (0.75, 0.9, 1.0), 0.55, base=0.06, expo=1.3)
    base.esqueleto(pts, osso, base.mat_raiox("cranio", (0.75, 0.9, 1.0), 0.6, base=0.0, expo=2.6))
    anima_frente(frente, chaves_da_frente(plano))

    corpo = bpy.data.objects["corpo"]
    if plano.get("respiracao_chaves"):  # lista [quadro, valor de 0 a 1] para a barriga subir e descer
        forma(corpo, "ar", {1: (0, 0, 0.035), 2: (0, 0, 0.018)}, plano["respiracao_chaves"])
    r = plano.get("respiracao")
    if r:
        meio = (r["entra"] + r["sai"]) // 2
        forma(
            corpo, "ar", {1: (0, 0, 0.035), 2: (0, 0, 0.018)}, ((r["entra"], 0), (meio - 4, 1), (r["sai"], 0))
        )
    p = plano.get("pes_caem")
    if p:
        forma(
            corpo,
            "pes",
            {10: (0.10, 0.01, -0.08), 17: (-0.10, 0.01, -0.08)},
            ((p["entra"], 0), (p["sai"], 1)),
        )

    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    cama = bpy.context.object
    cama.scale = (6, 8, 1)
    cama.data.materials.append(base.mat_luz("cama", (0.012, 0.022, 0.05), 1))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.78, 0.02))
    trav = bpy.context.object
    trav.scale = (0.55, 0.32, 0.07)
    trav.modifiers.new("b", "BEVEL").width = 0.03
    trav.data.materials.append(base.mat_raiox("trav", (0.1, 0.2, 0.45), 0.5, base=0.25, expo=1.5))

    cam = camera(plano["camera"], quadros)
    sc.camera = cam
    branco = base.mat_luz("branco", (1, 1, 1), 2.2)
    if "rotulos" in plano:
        rotulos_na_tela(plano["rotulos"], branco, cam)
    else:
        rotulos(plano["zonas"], plano["rotulo"], branco, cam)
    base.brilho(sc)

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
