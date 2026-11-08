"""Mide la densidad de texel por superficie en las mallas LOD0 editables."""
from collections import defaultdict
import json
import math
from pathlib import Path
import sys

import bpy


def measure(asset, catalog):
    bpy.ops.wm.open_mainfile(filepath=str(catalog / asset["blend"]))
    sizes = {profile["name"]: profile["textureDimensions"] for profile in asset["materialProfiles"]
             if profile.get("textureDimensions")}
    totals = defaultdict(lambda: [0., 0., 0.])
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH" or not obj.name.endswith("_LOD0"):
            continue
        mesh = obj.data
        mesh.calc_loop_triangles()
        uv = mesh.uv_layers.active
        if uv is None:
            raise ValueError(f"Malla sin UV: {obj.name}")
        for tri in mesh.loop_triangles:
            name = obj.material_slots[tri.material_index].material.name
            if name not in sizes:
                continue  # materiales físicos sin mapa
            width, height = sizes[name]
            a, b, c = (obj.matrix_world @ mesh.vertices[i].co for i in tri.vertices)
            area = (b-a).cross(c-a).length / 2
            if area < 1e-10:
                continue
            u, v, w = (uv.data[i].uv for i in tri.loops)
            uv_area = abs((v.x-u.x)*(w.y-u.y) - (v.y-u.y)*(w.x-u.x)) / 2
            totals[name][0] += area
            if math.sqrt(uv_area * width * height / area) >= 1024:
                totals[name][1] += area
            if uv_area < 1e-12:
                totals[name][2] += area
    return {"id":asset["id"], "materials":[
        {"name":name, "surfaceM2":round(total, 4), "surfaceAt1024PxPerM":round(covered / total * 100, 3),
         "degenerateUvPercent":round(degenerate / total * 100, 3)}
        for name, (total, covered, degenerate) in totals.items()]}


if __name__ == "__main__":
    output, *ids = sys.argv[sys.argv.index("--") + 1:]
    catalog = Path(__file__).resolve().parent.parent / "Catalogo"
    manifest = json.loads((catalog / "manifest.json").read_text(encoding="utf-8"))
    assets = {asset["id"]: asset for asset in manifest["assets"]}
    rows = [measure(assets[asset_id], catalog) for asset_id in ids]
    Path(output).resolve().write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
