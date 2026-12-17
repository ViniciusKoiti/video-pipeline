"""Cadeira do Poly Haven (dining_chair_02, CC0) com malha reduzida e textura de 512, para a CPU. Uso: blender
-b --python.
"""

from pathlib import Path

import bpy

CACHE = Path(__file__).resolve().parents[6] / "data/cache/arte-3d"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(CACHE / "polyhaven/modelos/dining_chair_02/dining_chair_02.gltf"))
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("leve", "DECIMATE")
    m.ratio = min(1.0, 5200 / len(o.data.polygons))
    bpy.ops.object.modifier_apply(modifier="leve")
    print("RESULTADO", o.name, len(o.data.polygons), tuple(round(x, 3) for x in o.dimensions))
for img in bpy.data.images:
    if img.size[0] > 512:
        img.scale(512, 512)
bpy.ops.export_scene.gltf(
    filepath=str(CACHE / "rodizio-adulto/cadeira.glb"), export_format="GLB", export_image_format="JPEG"
)
