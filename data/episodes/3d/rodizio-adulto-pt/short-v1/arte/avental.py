"""Avental de garçom modelado por código sobre a roupa: saia da cintura até acima do joelho e a tira que dá a
volta. (O modelo com peitilho foi descartado: as alças torciam com o ombro.) Cada ponto nasce de um raio
lançado contra a roupa na pose de repouso, então assenta no corpo gerado.
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MEIA = 1.62  # meia abertura do avental em volta do corpo, em radianos


def _arvore(objs: list) -> BVHTree:
    verts, polis = [], []
    for o in objs:
        base = len(verts)
        verts += [v.co.copy() for v in o.data.vertices]
        polis += [[base + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, polis)


def _raio(arv: BVHTree, eixo: Vector, ang: float, z: float) -> float | None:
    """Distância do eixo do tronco até a roupa no ângulo dado (0 = frente, -Y). O raio sai de dentro para
    fora: de fora ele bateria no braço, que está aberto na pose de repouso."""
    direc = Vector((math.sin(ang), -math.cos(ang), 0))
    origem, r = Vector((eixo.x, eixo.y, z)), None
    for _ in range(4):  # camadas da roupa a menos de 3 cm uma da outra: vale a de fora
        ponto, *_resto = arv.ray_cast(origem, direc, 0.30 if r is None else 0.03)
        if ponto is None:
            break
        r = (Vector((ponto.x, ponto.y, 0)) - Vector((eixo.x, eixo.y, 0))).dot(direc)
        origem = ponto + direc * 0.001
    return r


def _suavizar(g: list[list[float]], vezes: int) -> list[list[float]]:
    for _ in range(vezes):
        n = [linha[:] for linha in g]
        for i in range(len(g)):
            for j in range(len(g[0])):
                viz = [
                    g[a][b]
                    for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))
                    if 0 <= a < len(g) and 0 <= b < len(g[0])
                ]
                n[i][j] = max(0.5 * g[i][j] + 0.5 * sum(viz) / len(viz), g[i][j] - 0.004)
        g = n
    return g


def _malha(nome: str, verts: list, faces: list, uvs: list, cor: tuple, espessura: float):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(verts, [], faces)
    camada = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices:
            camada.data[li].uv = uvs[me.loops[li].vertex_index]
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = cor
    me.materials.append(mat)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if espessura:
        m = ob.modifiers.new("esp", "SOLIDIFY")
        m.thickness, m.offset = espessura, 0.0
        bpy.ops.object.modifier_apply(modifier="esp")
    return ob


def _pesos(
    ob, arm, ossos: dict[str, Vector], z_quadril: float, z_fim: float, arv_peso, pesos_roupa: list
) -> None:
    grupos = {}

    def por(i: int, osso: str, w: float) -> None:
        if w > 0.001:
            g = grupos.get(osso) or grupos.setdefault(osso, ob.vertex_groups.new(name=osso))
            g.add([i], w, "ADD")

    for v in ob.data.vertices:
        if v.co.z >= z_quadril:
            vizinhos = arv_peso.find_nearest_range(v.co, 0.05) or [arv_peso.find_nearest(v.co)]
            for _, _, f, _ in vizinhos:  # média da vizinhança: o couro não segue dobra por dobra da camisa
                for osso, w in pesos_roupa[f].items():
                    por(v.index, osso, w / len(vizinhos))
            continue
        desce = min(1.0, (z_quadril - v.co.z) / (z_quadril - z_fim))
        perna = 0.88 * desce**0.7
        lado = min(1.0, max(0.0, 0.5 + v.co.x / 0.22))  # +x = esquerda do personagem
        por(v.index, "mixamorig:Hips", 1 - perna)
        por(v.index, "mixamorig:LeftUpLeg", perna * lado)
        por(v.index, "mixamorig:RightUpLeg", perna * (1 - lado))
    ob.parent = arm
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = arm


def _medidas(roupa, arm) -> tuple:
    b = {x.name.replace("mixamorig:", ""): x.head_local.copy() for x in arm.data.bones}
    eixo = Vector((0, (b["Hips"].y + b["Spine2"].y) / 2, 0))
    return b, eixo, b["Spine"].z - 0.01, b["Hips"].z - 0.06, b["LeftLeg"].z + 0.10


def cortar_sob(roupa, arm) -> int:
    """Tira da camisa e da calça o que o avental já esconde: pano que não existe não fura."""
    _, eixo, z_cint, _, z_fim = _medidas(roupa, arm)
    bm = bmesh.new()
    bm.from_mesh(roupa.data)
    dentro = {
        v.index
        for v in bm.verts
        if z_fim + 0.03 < v.co.z < z_cint - 0.004
        and abs(math.atan2(v.co.x, -(v.co.y - eixo.y))) < MEIA - 0.16
    }
    fora = [f for f in bm.faces if all(v.index in dentro for v in f.verts)]
    n = len(fora)
    bmesh.ops.delete(bm, geom=fora, context="FACES")
    # perto da barra a coxa recua até 2,5 cm: ao dar o passo, o joelho encostava no avental e aparecia
    for v in bm.verts:
        perto = max(0.0, 1 - abs(v.co.z - (z_fim + 0.06)) / 0.16)
        if perto > 0 and v.co.y < eixo.y + 0.03:
            v.co.y += 0.025 * perto * perto * (3 - 2 * perto)
    bm.to_mesh(roupa.data)
    bm.free()
    return n


def criar(corpo, roupas: list, arm) -> list:
    """Avental de cintura: saia do cós até acima do joelho e a tira que dá a volta no corpo."""
    camisa = roupas[0]
    arv = _arvore([camisa])
    b, eixo, z_cint, z_quad, z_fim = _medidas(camisa, arm)
    linhas, colunas = 26, 33
    raios, zs = [], []
    angs = [MEIA * (2 * j / (colunas - 1) - 1) for j in range(colunas)]
    for i in range(linhas):
        z = z_cint + (z_fim - z_cint) * i / (linhas - 1)
        raios.append(
            [
                (_raio(arv, eixo, a, max(z, z_quad - 0.02)) or 0.14)
                + 0.013
                + 0.009 * min(1, (z_cint - z) / 0.10)
                for a in angs
            ]
        )
        zs.append(z)
    raios = _suavizar(raios, 10)
    for i, z in enumerate(zs):  # saia: cai reta do quadril, abrindo pouco
        if z < z_quad:
            raios[i] = [r + 0.05 * (z_quad - z) / (z_quad - z_fim) for r in raios[i]]
    verts, uvs = [], []
    for i in range(linhas):
        for j in range(colunas):
            a, r = angs[j], raios[i][j]
            verts.append((eixo.x + math.sin(a) * r, eixo.y - math.cos(a) * r, zs[i]))
            uvs.append((a * 0.4, (zs[i] - z_fim) * 2.2))
    faces = [
        (i * colunas + j, (i + 1) * colunas + j, (i + 1) * colunas + j + 1, i * colunas + j + 1)
        for i in range(linhas - 1)
        for j in range(colunas - 1)
    ]
    pecas = [_malha("avental", verts, faces, uvs, (0.1, 0.01, 0.01, 1), 0.003)]

    n, vs, fs, us = 56, [], [], []
    anel = [(_raio(arv, eixo, 2 * math.pi * j / n, z_cint) or 0.15) + 0.0165 for j in range(n)]
    for _ in range(3):
        anel = [max(anel[j], (anel[j - 1] + anel[(j + 1) % n]) / 2) for j in range(n)]
    for j in range(n):
        a, k = 2 * math.pi * j / n, (j + 1) % n
        for dz in (0.014, -0.014):
            vs.append((eixo.x + math.sin(a) * anel[j], eixo.y - math.cos(a) * anel[j], z_cint + dz))
            us.append((j / n * 4, 0.5 + dz * 3))
        fs.append((2 * j, 2 * j + 1, 2 * k + 1, 2 * k))
    pecas.append(_malha("avental.cinto", vs, fs, us, (0.1, 0.01, 0.01, 1), 0.003))

    nomes = [g.name for g in camisa.vertex_groups]
    pesos = []
    for p in camisa.data.polygons:
        soma: dict[str, float] = {}
        for i in p.vertices:
            for g in camisa.data.vertices[i].groups:
                if nomes[g.group].startswith("mixamorig:"):
                    soma[nomes[g.group]] = soma.get(nomes[g.group], 0) + g.weight / len(p.vertices)
        total = sum(soma.values()) or 1
        pesos.append({k: w / total for k, w in soma.items()})
    for o in pecas:
        _pesos(o, arm, b, z_quad, z_fim, arv, pesos)
    return pecas
