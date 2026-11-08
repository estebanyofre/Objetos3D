"""Renderiza una muestra de cada material sobre un bloque biselado de 0,5 m (evidencia del paso 5).

Uso: blender -b --factory-startup --python tools/render_materials.py -- <salida.png>
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbr

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
slugs = list(pbr.LIBRARY) + list(pbr.PLAIN)
cols = 6
for i, slug in enumerate(slugs):
    x, y = (i % cols) * .8, -(i // cols) * .8
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, .25))
    obj = bpy.context.object
    obj.name = slug
    obj.dimensions = (.5, .5, .5)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(pbr.get(slug))
    bevel = obj.modifiers.new("Bisel", "BEVEL")
    bevel.width, bevel.segments = .03, 4
pbr.finalize_scene(lods=False)
rows = math.ceil(len(slugs) / cols)
bpy.ops.mesh.primitive_plane_add(size=1, location=((cols - 1) * .4, -(rows - 1) * .4, 0))
floor = bpy.context.object
floor.dimensions = (cols * .8 + 2, rows * .8 + 2, 1)
floor.data.materials.append(pbr.get("hormigon"))
pbr.finalize_scene(seed=7, lods=False)

scene.world = bpy.data.worlds.new("Cielo")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.new("ShaderNodeTexSky")
sky.sun_elevation, sky.sun_rotation = math.radians(38), math.radians(130)
scene.world.node_tree.links.new(sky.outputs["Color"], scene.world.node_tree.nodes["Background"].inputs["Color"])
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .045
center = Vector(((cols - 1) * .4, -(rows - 1) * .4, .2))
bpy.ops.object.camera_add(location=center + Vector((0, -4.6, 3.6)))
cam = bpy.context.object
cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 40
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "AgX"
scene.render.resolution_x, scene.render.resolution_y = 1800, 1350
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("Orden de las muestras (izquierda a derecha, arriba a abajo):", ", ".join(slugs))
