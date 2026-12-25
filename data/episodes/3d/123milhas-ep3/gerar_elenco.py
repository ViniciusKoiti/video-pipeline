"""Atores MakeHuman 2.0.18. Executar no Blender com a extensão MPFB habilitada."""

import os
from pathlib import Path

import bpy
import numpy as np
from bl_ext.user_default.mpfb.services import ExportService, HumanService, TargetService
from mathutils import Quaternion

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ["MPFB_SYSTEM"])
OUT = HERE / "arte"
# Rotação do braço (em torno de Y) a partir do rig MPFB, que vem em pose A: braço a ~41° da vertical (0,72 rad).  # noqa: E501
# 0,47 rad deixa o braço a ~14° da vertical, ao lado do corpo. Valores 1,01 e 1,32 (pensados para T-pose)
# cruzavam o braço pelo tronco.
ARM_REST = 0.47
# Antebraço: o rig já vem com ~46° de cotovelo dobrado; +0,38 rad estica para ~23° (braço relaxado, não de garçom).  # noqa: E501
FORE_REST = 0.38
# Expressões faciais: alvos de sobrancelha, olho e boca do MakeHuman (pasta targets/expression/units, por raça).  # noqa: E501
# Pesos de 0 a 1. O faceunits01 (ARKit) não está instalado neste ambiente, então não é usado.
EXPRESSIONS = {
    "preocupado": {
        "eyebrows-left-inner-up": 0.6,
        "eyebrows-right-inner-up": 0.6,
        "eyebrows-left-down": 0.2,
        "eyebrows-right-down": 0.2,
        "mouth-depression": 0.3,
        "mouth-compression": 0.2,
        "eye-left-closure": 0.12,
        "eye-right-closure": 0.12,
    },
    "triste": {
        "eyebrows-left-inner-up": 0.8,
        "eyebrows-right-inner-up": 0.8,
        "mouth-depression": 0.6,
        "eye-left-closure": 0.1,
        "eye-right-closure": 0.1,
    },
    "feliz": {"mouth-corner-puller": 0.8, "eye-left-closure": 0.15, "eye-right-closure": 0.15},
    "raiva": {
        "eyebrows-left-down": 0.8,
        "eyebrows-right-down": 0.8,
        "mouth-compression": 0.5,
        "eye-left-closure": 0.3,
        "eye-right-closure": 0.3,
    },
    "surpresa": {
        "eyebrows-left-up": 0.7,
        "eyebrows-right-up": 0.7,
        "eye-left-opened-up": 0.7,
        "eye-right-opened-up": 0.7,
        "mouth-open": 0.2,
    },
    "serio": {"eyebrows-left-down": 0.3, "eyebrows-right-down": 0.3, "mouth-compression": 0.3},
}


def apply_expression(body, race_dom, weights):
    import bl_ext.user_default.mpfb as mp

    root = Path(mp.__file__).resolve().parent / "data" / "targets" / "expression" / "units" / race_dom
    for fname, w in weights.items():
        # Cada alvo move ~4 mm em peso 1; o ganho de 1,6 torna a expressão legível em close.
        # Sobrancelha e olho: carregados três vezes (as deltas se somam; o alvo original é pequeno).
        # Boca: duas vezes, para não deformar o lábio.
        reps = ("a", "b", "c") if fname.startswith(("eyebrows", "eye-")) else ("a", "b")
        for rep in reps:
            TargetService.load_target(
                body, str(root / (fname + ".target.gz")), weight=min(1.0, w * 1.6), name=f"expr-{fname}-{rep}"
            )


def piece(body, where, name, typ):
    p = DATA / where / name / (name + ".mhclo")
    assert "released as CC0" in p.read_text()[:500]
    return HumanService.add_mhclo_asset(str(p), body, asset_type=typ, subdiv_levels=0, material_type="NONE")


def pose(arm, gait, reach):
    arm.data.pose_position = "POSE"

    def local(bone, delta, parent_total=None):
        """Aplica `delta` (rotação no espaço da armadura, em torno da cabeça do osso) por cima da rotação
        total do pai, e grava a rotação local equivalente. Sem isso o eixo do antebraço gira junto com o braço
        (o X da armadura vira torção do antebraço, não flexão do cotovelo)."""
        pb = arm.pose.bones["mixamorig:" + bone]
        pb.rotation_mode = "QUATERNION"
        basis = pb.bone.matrix_local.to_quaternion()
        dp = parent_total or Quaternion()
        pb.rotation_quaternion = basis.inverted() @ dp.inverted() @ delta @ dp @ basis
        return delta @ dp

    for i, side in [(1, "Left"), (-1, "Right")]:
        # Braço: o rig MPFB está em pose A (~41° da vertical); ARM_REST gira em torno de Y (para dentro)
        # e o balanço/alcance gira em torno de X depois disso.
        swing = gait * i * 0.43 - (0.98 * reach if i == -1 else 0)
        arm_total = local(side + "Arm", Quaternion((1, 0, 0), swing) @ Quaternion((0, 1, 0), i * ARM_REST))
        # Antebraço: flexão do cotovelo em torno do X da armadura, referenciada ao braço já girado.
        local(
            side + "ForeArm",
            Quaternion((1, 0, 0), FORE_REST - 0.62 * reach if i == -1 else FORE_REST),
            arm_total,
        )
        up_total = local(side + "UpLeg", Quaternion((1, 0, 0), i * gait * 0.46))
        local(side + "Leg", Quaternion((1, 0, 0), max(0, -i * gait) * 0.64 + 0.035), up_total)
    local("Head", Quaternion((0, 0, 1), reach * 0.18 + gait * 0.045))
    bpy.context.view_layer.update()


def raw(mesh, name, size, objects):
    a = np.empty(len(objects) * size, "f4")
    objects.foreach_get(name, a)
    return a.reshape(-1, size)


def add_hat(arm, body):
    top = max(v.co.z for v in body.data.vertices)
    made = []
    for name, r, depth, z, stretch in [
        ("Banda", 0.103, 0.071, top - 0.015, 1.03),
        ("Copa", 0.133, 0.136, top + 0.060, 1.08),
    ]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=depth, location=(0, 0, z))
        o = bpy.context.object
        o.name = "Toque." + name
        for v in o.data.vertices:
            v.co.y = v.co.y * stretch + 0.015
            v.co.z += z
        o.location = (0, 0, 0)
        o.parent = arm
        g = o.vertex_groups.new(name="mixamorig:Head")
        g.add(list(range(len(o.data.vertices))), 1, "REPLACE")
        m = o.modifiers.new("Cabeça", "ARMATURE")
        m.object = arm
        made.append((o, "hat", None))
    return made


def colorize(k, tex, centers):
    rgb = tex[:, :3].copy()
    lum = rgb.mean(1)[:, None]
    if k == "blazer":
        pants = centers[:, 2] < 0.91
        white = lum[:, 0] > 0.66
        rgb[:] = np.array([0.13, 0.36, 0.65]) * (0.66 + lum * 0.8)
        rgb[pants] = np.array([0.14, 0.19, 0.27]) * (0.78 + lum[pants] * 0.4)
        rgb[white & ~pants] = [0.88, 0.92, 0.91]
    elif k == "coat":
        rgb[:] = np.array([0.97, 0.94, 0.86]) * (0.85 + 0.15 * lum)
        rgb[centers[:, 2] < 0.91] = [0.17, 0.24, 0.27]
    elif k == "hat":
        rgb[:] = [1, 0.965, 0.87]
    elif k == "hair":
        rgb[:] = np.array([0.13, 0.082, 0.064]) * (0.75 + 0.55 * lum)
    elif k == "brow":
        rgb[:] = [0.15, 0.085, 0.056]
    return np.clip(rgb, 0, 1)


def asset(name, cfg, expr=None):
    asset_key = name if expr is None else f"{name}_{expr}"
    bpy.ops.wm.read_homefile(use_empty=True)
    gender, age, weight, race, suit, skin, hair = cfg
    body = HumanService.create_human(
        macro_detail_dict=dict(
            gender=gender,
            age=age,
            weight=weight,
            muscle=0.53,
            height=0.52,
            proportions=0.53,
            cupsize=0.45,
            firmness=0.5,
            race=dict(zip(["african", "caucasian", "asian"], race, strict=False)),
        )
    )
    body.name = name
    arm = HumanService.add_builtin_rig(body, "mixamo")
    arm.name = name + ".Rig"
    items = [(body, "skin", next((DATA / "skins" / skin).glob("*diffuse*png")))]
    for where, aid, typ, k, texture in [
        (
            "clothes",
            suit,
            "Clothes",
            {"vendedor": "blazer", "confeiteiro": "coat"}.get(name, "clothes"),
            None,
        ),
        ("clothes", "shoes03", "Clothes", "shoe", None),
        ("hair", hair, "Hair", "hair", None),
        ("eyes", "low-poly", "Eyes", "eyes", DATA / "eyes/materials/brown_eye.png"),
        ("eyebrows", "eyebrow001", "Eyebrows", "brow", None),
    ]:
        o = piece(body, where, aid, typ)
        items.append((o, k, texture or next((DATA / where / aid).glob("*diffuse*png"), None)))
    if expr is not None:
        race_dom = max(zip(["african", "caucasian", "asian"], race, strict=False), key=lambda z: z[1])[0]
        apply_expression(body, race_dom, EXPRESSIONS[expr])
        print("EXPR", asset_key, race_dom, sorted(EXPRESSIONS[expr]), flush=True)
    TargetService.bake_targets(body)
    ExportService.bake_modifiers_remove_helpers(body, bake_masks=True, bake_subdiv=False, remove_helpers=True)
    if name == "confeiteiro":
        items += add_hat(arm, body)
    base = []  # noqa: F841
    colors = []
    triangles = []
    flatidx = []  # noqa: F841
    offset = 0
    for ob, kind, texture in items:
        bpy.context.view_layer.objects.active = ob
        for modifier in list(ob.modifiers):
            if modifier.type in ("MASK", "SUBSURF", "TRIANGULATE"):
                if modifier.type == "SUBSURF" and modifier.levels == 0:
                    ob.modifiers.remove(modifier)
                else:
                    bpy.ops.object.modifier_apply(modifier=modifier.name)
        mesh = ob.data
        mesh.calc_loop_triangles()
        tris = np.array([list(t.vertices) for t in mesh.loop_triangles])
        loops = np.array([list(t.loops) for t in mesh.loop_triangles])
        coords = raw(mesh, "co", 3, mesh.vertices)
        col = np.ones((len(tris), 4), dtype="f4")
        if texture:
            bmp = bpy.data.images.load(str(texture))
            bmp.colorspace_settings.name = "Non-Color"
            bmp.scale(512, 512)
            pixels = np.empty(512 * 512 * 4, "f4")
            bmp.pixels.foreach_get(pixels)
            uv = raw(mesh, "uv", 2, mesh.uv_layers.active.data)[loops].mean(1) % 1
            col = pixels.reshape(512, 512, 4)[(uv[:, 1] * 511).astype(int), (uv[:, 0] * 511).astype(int)]
        facecol = colorize(kind, col, coords[tris].mean(1))
        # Color attribute keeps the rigged Blender source directly editable.
        ca = mesh.color_attributes.new(name="Estudio", type="BYTE_COLOR", domain="CORNER")
        face_rgba = np.column_stack((facecol, np.ones(len(facecol))))
        loopcol = np.ones((len(mesh.loops), 4), dtype="f4")
        loopcol[loops] = face_rgba[:, None, :]
        ca.data.foreach_set("color_srgb", loopcol.ravel())
        mat = bpy.data.materials.new(name + " " + kind)
        mat.use_nodes = True
        vn = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        vn.layer_name = "Estudio"
        mat.node_tree.links.new(
            vn.outputs["Color"], mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"]
        )
        mesh.materials.clear()
        mesh.materials.append(mat)
        keep = col[:, 3] > 0.4 if kind in ("hair", "brow") else np.ones(len(tris), bool)
        # Average each vertex's neighboring face colors, preserving a compact indexed mesh.
        cv = np.zeros((len(coords), 3))
        count = np.zeros(len(coords))
        for j in range(3):
            np.add.at(cv, tris[keep, j], facecol[keep])
            np.add.at(count, tris[keep, j], 1)
        colors.append(cv / np.maximum(count[:, None], 1))
        triangles.append(tris[keep] + offset)
        offset += len(coords)
    poses = {}
    for key, g, r in [("idle", 0, 0), ("left", 1, 0), ("right", -1, 0), ("reach", 0, 1)]:
        pose(arm, g, r)
        coords = []
        norms = []
        for ob, _, _ in items:
            ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            mesh = ev.to_mesh()
            m = np.array(ev.matrix_world)
            xyz = raw(mesh, "co", 3, mesh.vertices)
            coords.append(xyz @ m[:3, :3].T + m[:3, 3])
            norms.append(raw(mesh, "normal", 3, mesh.vertices) @ m[:3, :3].T)
            ev.to_mesh_clear()
        poses[key] = np.hstack((np.vstack(coords), np.vstack(norms))).astype("f4")
    assert poses["idle"].shape[0] == offset and np.max(np.abs(poses["left"] - poses["right"])) > 0.05, (
        offset,
        poses["idle"].shape,
        np.max(np.abs(poses["left"] - poses["right"])),
        [(o.name, len(o.data.vertices), [(m.name, m.type) for m in o.modifiers]) for o, _, _ in items],
    )
    np.savez_compressed(
        OUT / (asset_key + ".npz"),
        faces=np.vstack(triangles).astype("i4"),
        colors=np.vstack(colors).astype("f4"),
        **poses,
    )
    pose(arm, 0, 0)
    bpy.context.preferences.filepaths.save_version = 0
    if expr is None:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
    print(
        "CAST",
        asset_key,
        offset,
        len(np.vstack(triangles)),
        poses["idle"][:, :3].min(0),
        poses["idle"][:, :3].max(0),
        flush=True,
    )


if __name__ == "__main__":
    for name, cfg in {
        "vendedor": (
            1,
            0.59,
            0.56,
            [0.4, 0.48, 0.12],
            "male_elegantsuit01",
            "middleage_caucasian_male",
            "short04",
        ),
        "confeiteiro": (
            1,
            0.66,
            0.72,
            [0.7, 0.22, 0.08],
            "male_worksuit01",
            "middleage_african_male",
            "short03",
        ),
        "viajante": (
            0.05,
            0.48,
            0.49,
            [0.33, 0.46, 0.21],
            "female_casualsuit02",
            "young_caucasian_female",
            "bob01",
        ),
    }.items():
        asset(name, cfg)
        for expr in EXPRESSIONS:
            asset(name, cfg, expr)
