import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent.parent / "Catalogo"
sys.path.insert(0, str(root.parent / "tools"))
from nautical_specs import REFERENCE_AXES, SPECS as NAUTICAL
from vegetation_specs import PLANTS, TREES

parser = argparse.ArgumentParser()
parser.add_argument("--id", type=int, action="append")
parser.add_argument("--output", type=Path, default=root/"validacion-blender.json")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
selected = {f"city-{number:03}" for number in args.id or []}
output = args.output.resolve()
manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
assets = manifest["assets"]
assert len(assets) >= 540 and len(assets) == len({a["id"] for a in assets})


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
        row["trianglesByLod"] = {}
        for level in range(3):
            parts = [obj for obj in meshes if obj.name.endswith(f"_LOD{level}")]
            assert parts, (asset["id"], f"Falta LOD{level}")
            row["trianglesByLod"][f"LOD{level}"] = sum(
                len(poly.vertices)-2 for obj in parts for poly in obj.data.polygons)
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
    if asset["interactive"] and asset.get("interaction") != "linterna":
        assert last > first, (asset["id"], "sin ciclo de animación")
        initial = {o.name:o.matrix_world.copy() for o in scene.objects}
        scene.frame_set(round((first + last)/2))
        moving = [o.name for o in scene.objects if changed(o.matrix_world, initial[o.name])]
        if not moving:
            scene.frame_set(round(first + (last-first)/4))
            moving = [o.name for o in scene.objects if changed(o.matrix_world, initial[o.name])]
        assert moving, asset["id"]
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
