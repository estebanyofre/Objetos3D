import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parent.parent / "Catalogo"
sys.path.insert(0, str(root.parent / "tools"))
from nautical_specs import REFERENCE_AXES, SPECS as NAUTICAL
from vehicles import BUILDERS as VEHICLES
from vehicle_road_specs import NEW_ROAD
from vegetation_specs import PLANTS, TREES

parser = argparse.ArgumentParser()
parser.add_argument("--id", type=int, action="append")
parser.add_argument("--output", type=Path, default=root/"validacion-blender.json")
parser.add_argument("--preview-root", type=Path, help="Verifica los preview.json en vez del manifiesto publicado")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
selected = {f"city-{number:03}" for number in args.id or []}
output = args.output.resolve()
manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
assets = manifest["assets"]
assert len(assets) >= 540 and len(assets) == len({a["id"] for a in assets})
if args.preview_root:
    root = args.preview_root.resolve()
    assets = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(root.glob("city-*/preview.json"))]
    assert assets, f"No hay fichas de previsualización en {root}"


def dimensions(meshes):
    # Vértices reales en mundo (misma medida que catalog.build desde el paso 26).
    from measure_dimensions import world_bounds
    lo, hi = world_bounds(meshes, bpy.context.evaluated_depsgraph_get())
    return [float(v) for v in hi - lo]


def changed(a, b):
    return any(abs(a[r][c]-b[r][c]) > 1e-4 for r in range(4) for c in range(4))


def vegetation_lods(meshes, number):
    from measure_dimensions import world_bounds
    triangle_counts = {}
    limits = (30_000, 15_000, 6_000) if number in PLANTS else (60_000, 30_000, 12_000)
    support = "Maceta" if number in PLANTS else "Tronco"
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for level, limit in enumerate(limits):
        suffix = f"LOD{level}"
        subset = [obj for obj in meshes if obj.name.endswith("_" + suffix)]
        base, = [obj for obj in subset if obj.name == f"{support}_{suffix}"]
        lo, hi = world_bounds([base], depsgraph)
        assert abs(lo[2]) < .025 and lo[0] <= 0 <= hi[0] and lo[1] <= 0 <= hi[1], (number, suffix, lo, hi)
        for obj in subset:
            obj.data.calc_loop_triangles()
        count = sum(len(obj.data.loop_triangles) for obj in subset)
        assert 0 < count <= limit, (number, suffix, count)
        triangle_counts[suffix] = count
    assert triangle_counts["LOD0"] > triangle_counts["LOD1"] > triangle_counts["LOD2"], (number, triangle_counts)
    return triangle_counts


report = []
for asset in assets:
    if not asset["fbx"] or (selected and asset["id"] not in selected):
        continue
    for field in ("blend","fbx","thumbnail"):
        assert (root / asset[field]).stat().st_size > 0, (asset["id"],field)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.fbx(filepath=str(root / asset["fbx"]))
    scene = bpy.context.scene
    actions = [action.frame_range for action in bpy.data.actions]
    first = round(min((span[0] for span in actions), default=1))
    last = round(max((span[1] for span in actions), default=1))
    scene.frame_set(first)
    meshes = [o for o in scene.objects if o.type=="MESH"]
    assert meshes, asset["id"]
    size = [round(value,3) for value in dimensions(meshes)]
    assert max(abs(a-b) for a,b in zip(size,asset["dimensions"])) < .025, (asset["id"],size,asset["dimensions"])
    row = {"id":asset["id"],"meshes":len(meshes),"sizeMeters":size,"animatedNodes":0}
    number = int(asset["id"].split("-")[1])
    if number in NAUTICAL:
        reference = REFERENCE_AXES.get(number, ())
        assert all(abs(actual - expected) < .025 for actual, expected in zip(size, reference)), (
            asset["id"], "medidas de referencia", size, reference)
        row["referenceMeters"] = reference
    if number in NAUTICAL or number in VEHICLES or number in NEW_ROAD:
        row["trianglesByLod"] = {}
        row["meshesByLod"] = {}
        for level in range(3):
            parts = [obj for obj in meshes if obj.name.endswith(f"_LOD{level}")]
            assert parts, (asset["id"], f"Falta LOD{level}")
            row["meshesByLod"][f"LOD{level}"] = len(parts)
            row["trianglesByLod"][f"LOD{level}"] = sum(
                len(poly.vertices)-2 for obj in parts for poly in obj.data.polygons)
    if number in VEHICLES or number in NEW_ROAD:
        from measure_dimensions import world_bounds
        lo, _ = world_bounds([obj for obj in meshes if obj.name.endswith("_LOD0")],
                             bpy.context.evaluated_depsgraph_get())
        row["minimumHeightMeters"] = round(float(lo[2]), 4)
        counts = row["trianglesByLod"]
        reference = asset.get("triangleCountByLod", {})
        if reference:
            # La triangulación del FBX puede eliminar caras degeneradas de los cortes de carrocería.
            assert all(abs(count-reference[level]) <= max(12, reference[level]*.005)
                       for level,count in counts.items()), (asset["id"], counts, reference)
        assert counts["LOD0"] > counts["LOD1"] > counts["LOD2"], (asset["id"], counts)
        assert -.05 < lo[2] < .035, (asset["id"], "apoyo de LOD0", lo[2])
        if number == 280 and any(
            obj.name.startswith("Parabrisas panorámico") and
            any(slot.material and slot.material.name.startswith("Vidrio de control solar") for slot in obj.material_slots)
            for obj in meshes
        ):
            # El parabrisas transparente exige un vano frontal, no vidrio sobre chapa maciza.
            body = next(obj for obj in meshes if obj.name == "Chapa estampada del furgón_LOD0")
            local = body.matrix_world.inverted()
            hit, point, _, _ = body.ray_cast(local @ Vector((0, -4, 1.65)), local.to_3x3() @ Vector((0, 1, 0)))
            assert hit and (body.matrix_world @ point).y > -.8, (asset["id"], "parabrisas sin vano real")
            row["cabWindshieldOpening"] = True
    if number in PLANTS or number in TREES:
        row["trianglesByLod"] = vegetation_lods(meshes, number)
    expected = asset.get("variant", {}).get("leafWidths", [])
    leaves = sorted((o for o in scene.objects if o.get("city_leaf")), key=lambda obj: obj.name)
    if expected:
        assert len(leaves) == len(expected), (asset["id"], "faltan hojas marcadas en FBX")
        widths = []
        for leaf, design in zip(leaves, expected):
            parts = [o for o in leaf.children_recursive if o.type=="MESH"
                     and o.name.endswith("_LOD0") and o.get("city_leaf_structure")]
            assert parts, (asset["id"], leaf.name, "faltan mallas estructurales")
            width = dimensions(parts)[0]
            assert width >= .8 - 1e-5 and abs(width-design) < .002, (asset["id"], leaf.name, width)
            widths.append(round(width, 4))
        row["measuredLeafWidthsMeters"] = widths
    moving = []
    if asset.get("interaction") == "aether":
        from measure_dimensions import world_bounds
        for corner in ("FrontLeft", "FrontRight", "RearLeft", "RearRight"):
            door = scene.objects["AetherDoor" + corner]
            wheel = scene.objects["AetherWheel" + corner]
            assert abs(wheel.matrix_world.translation.z - .333) < .005, (corner, "eje fuera de la rueda")
            if corner.startswith("Front"):
                assert wheel.parent.name == "AetherSteer" + corner
            for level in range(3):
                skin = scene.objects[f"AetherDoorSkin{corner}_LOD{level}"]
                assert skin.parent == door
                assert scene.objects[f"Rueda {corner}_LOD{level}"].parent == wheel
                assert any(obj.name.startswith("Ventanilla") and obj.name.endswith(f"_LOD{level}")
                           for obj in door.children)
            skin = scene.objects[f"AetherDoorSkin{corner}_LOD0"]
            before = world_bounds([skin], bpy.context.evaluated_depsgraph_get())
            rest = door.matrix_world.copy()
            axis = Vector((0, 0, 1))
            direction = 1 if corner.endswith("Left") else -1
            origin = rest.translation
            door.matrix_world = (Matrix.Translation(origin) @ Matrix.Rotation(direction*1.1, 4, axis)
                                 @ Matrix.Translation(-origin) @ rest)
            bpy.context.view_layer.update()
            after = world_bounds([skin], bpy.context.evaluated_depsgraph_get())
            assert direction*(after[0][0]-before[0][0] + after[1][0]-before[1][0]) < -.32, (
                corner, "la hoja no abre hacia afuera")
            door.matrix_world = rest
            bpy.context.view_layer.update()
        for side in ("Left", "Right"):
            for channel in ("Head", "Tail", "Brake", "Reverse", "TurnFront", "TurnRear"):
                for level in range(3):
                    assert scene.objects.get(f"Aether{channel}{side}_LOD{level}"), (side, channel, level)
        row["runtimeRig"] = {"doors": 4, "wheels": 4, "steering": 2, "lensMeshes": 36}
    elif asset["interactive"] and asset.get("interaction") != "linterna":
        assert last > first, (asset["id"], "sin ciclo de animación")
        initial = {o.name:o.matrix_world.copy() for o in scene.objects}
        scene.frame_set(round((first + last)/2))
        moving = [o.name for o in scene.objects if changed(o.matrix_world, initial[o.name])]
        if not moving:
            scene.frame_set(round(first + (last-first)/4))
            moving = [o.name for o in scene.objects if changed(o.matrix_world, initial[o.name])]
        assert moving, asset["id"]
        if number == 299:
            cover, = [obj for obj in meshes if obj.name == "Tapa de servicio_LOD0"]
            hinge = cover.parent.matrix_world.translation
            closed = initial[cover.name].translation-hinge
            opened = cover.matrix_world.translation-hinge
            assert abs(closed.x) < .06 and closed.z < -.40, (asset["id"], "tapa cerrada", closed)
            assert opened.x > .40 and abs(opened.z) < .10, (asset["id"], "tapa abierta", opened)
        if number in (280, 373, 675):
            leaves_0 = [obj for obj in meshes if obj.name.startswith("Hoja posterior") and obj.name.endswith("_LOD0")]
            assert len(leaves_0) == 2, (asset["id"], "faltan hojas de ambulancia")
            assert all(obj.name in moving and obj.matrix_world.translation.y-initial[obj.name].translation.y > .35
                       for obj in leaves_0), (asset["id"], "apertura de hojas traseras")
        assert all(leaf.name in moving for leaf in leaves), (asset["id"], "alguna hoja no se mueve")
        if asset.get("variant") or asset.get("interaction") == "apertura":
            scene.frame_set(last)
            assert all(not changed(o.matrix_world, initial[o.name]) for o in scene.objects), (asset["id"], "no vuelve al cierre")
            row["cycleFrames"] = [first, last]
    row["animatedNodes"] = len(moving)
    report.append(row)
if selected:
    assert selected == {row["id"] for row in report}, "Faltan exportaciones del lote solicitado"
output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(f"Validación FBX en Blender: {len(report)} assets")
