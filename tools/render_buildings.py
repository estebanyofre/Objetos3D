"""Renders de revisión de fachadas de edificios (paso 44).

Uso:
  blender -b --factory-startup --python tools/render_buildings.py -- <salida_dir> <id> [<id> ...] [--fresh] [--samples N]

Por cada edificio genera tres vistas con cielo físico y sol a 35°:
  city-XXX-general.png  vista 3/4 desde el frente izquierdo (35 mm)
  city-XXX-calle.png    peatón a 1,7 m de altura mirando la fachada en diagonal (24 mm)
  city-XXX-cerca.png    primer plano de las ventanas del frente a 4 m (35 mm)
Sin --fresh abre Catalogo/assets/city-XXX/model.blend (solo LOD0). Con --fresh arma el edificio en memoria con
tools/buildings.py sin tocar el catálogo (para iterar).
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbr

ROOT = Path(__file__).resolve().parent.parent / "Catalogo"


def bounds(meshes):
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector(tuple(min(p[i] for p in pts) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in pts) for i in range(3)))
    return lo, hi


def front_extent(meshes):
    """Ancho y altura del muro principal (objeto "Muro" más grande)."""
    walls = [o for o in meshes if o.name.startswith("Muro")]
    if not walls:
        return None
    return bounds(walls)


def setup(samples):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    pbr.enable_gpu(scene)
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = -1.1
    world = bpy.data.worlds.new("Cielo")
    nodes = world.node_tree.nodes
    sky = nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "NISHITA"
    except TypeError:
        pass
    sky.sun_elevation = math.radians(35)
    sky.sun_rotation = math.radians(215)
    world.node_tree.links.new(sky.outputs["Color"], nodes["Background"].inputs["Color"])
    nodes["Background"].inputs["Strength"].default_value = .25
    scene.world = world
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(-35)))
    sun = bpy.context.object
    sun.data.energy = 3.5
    sun.data.angle = math.radians(1.0)
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -.005))
    ground = bpy.context.object
    ground.data.materials.append(pbr.get("asfalto"))
    pbr.real_scale_uv(ground, (0, 0))
    scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
    scene.render.image_settings.file_format = "PNG"


def shoot(path, location, target, lens):
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("Cámara")
    cam_data.lens = lens
    cam_data.clip_start = .05
    cam_data.clip_end = 2000
    cam = bpy.data.objects.new("Cámara", cam_data)
    scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("Render:", path)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    fresh = "--fresh" in argv
    samples = 96
    if "--samples" in argv:
        samples = int(argv[argv.index("--samples") + 1])
        argv = [a for k, a in enumerate(argv) if a != "--samples" and argv[k - 1] != "--samples"]
    argv = [a for a in argv if a != "--fresh"]
    out = Path(argv[0]).resolve()  # absoluta: al abrir un .blend, Blender cambia la carpeta de trabajo
    out.mkdir(parents=True, exist_ok=True)
    for raw in argv[1:]:
        number = int(raw.split("-")[-1])
        asset_id = f"city-{number:03}"
        if fresh:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            import buildings
            buildings.build(number)
            pbr.finalize_scene(seed=number, lods=False)
        else:
            bpy.ops.wm.open_mainfile(filepath=str(ROOT / "assets" / asset_id / "model.blend"))
        meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        for o in meshes:
            o.hide_render = o.name.endswith(("_LOD1", "_LOD2"))
        meshes = [o for o in meshes if not o.hide_render]
        for o in [o for o in bpy.context.scene.objects if o.type in ("LIGHT", "CAMERA")]:
            bpy.data.objects.remove(o)
        setup(samples)
        lo, hi = bounds(meshes)
        wall = front_extent(meshes) or (lo, hi)
        wlo, whi = wall
        size = hi - lo
        c = (lo + hi) / 2
        extent = max(size.x, size.y, size.z)
        shoot(out / f"{asset_id}-general.png", c + Vector((-.95, -1.55, .75)) * extent * .95, c + Vector((0, 0, -size.z * .1)), 35)
        W = whi.x - wlo.x
        fy = wlo.y
        shoot(out / f"{asset_id}-calle.png", Vector((wlo.x - W * .15, fy - max(9.0, W * .55), 1.7)),
              Vector((c.x + W * .1, fy, min(whi.z * .45, 6.0))), 24)
        # Primer plano: la ventana del frente más cercana a un punto a la izquierda del eje, entre 1,5 y 9 m de altura.
        glass = [o.matrix_world @ v.co for o in meshes if o.name.startswith("Vidrio") for v in o.data.vertices]
        glass = [p for p in glass if p.y < fy + .45 and 1.5 < p.z < 9.0] or [Vector((c.x - W * .18, fy, 3.5))]
        # Se descartan las ventanas tapadas (columnas, marquesinas, carteleras): un rayo desde la cámara debe llegar
        # al vidrio o a su carpintería.
        depsgraph = bpy.context.evaluated_depsgraph_get()
        offset = Vector((-1.8, -3.6, -1.0))
        target = None
        for aim in sorted(glass, key=lambda p: abs(p.x - (c.x - W * .2)) + abs(p.z - 4.0) * .5)[::7][:80]:
            eye = aim + offset
            hit, loc, _, _, obj, _ = bpy.context.scene.ray_cast(depsgraph, eye, (aim - eye).normalized(), distance=(aim - eye).length + .2)
            if hit and obj.name.startswith(("Vidrio", "Carpinter", "Interior", "Mueble")) and (loc - aim).length < .6:
                target = Vector((aim.x, fy, aim.z))
                break
        target = target or Vector((glass[0].x, fy, glass[0].z))
        shoot(out / f"{asset_id}-cerca.png", target + offset, target, 35)


main()
