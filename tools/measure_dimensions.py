"""Medidas reales de un asset: caja envolvente de los vértices evaluados en coordenadas de mundo.

La caja de cada objeto (obj.bound_box) es local: si el objeto está girado, al llevar sus esquinas al mundo la
caja se agranda (una torre de 3,5 m con el techo girado 45° medía 6,5 m). Por eso catalog.py y verify_fbx.py
miden con world_bounds() desde el paso 26.

Uso para corregir el manifiesto sin reconstruir (abre cada model.blend en el cuadro 1):
  blender -b --factory-startup --python tools/measure_dimensions.py -- <evidencia.json> [--id N ...]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np


def world_bounds(objects, depsgraph):
    """(mínimo, máximo) en mundo de los vértices evaluados (modificadores aplicados) de los objetos de malla."""
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for obj in objects:
        ev = obj.evaluated_get(depsgraph)
        mesh = ev.to_mesh()
        n = len(mesh.vertices)
        if n:
            co = np.empty(n * 3, dtype=np.float64)
            mesh.vertices.foreach_get("co", co)
            co = co.reshape(n, 3)
            mw = np.array(obj.matrix_world, dtype=np.float64)
            world = co @ mw[:3, :3].T + mw[:3, 3]
            lo, hi = np.minimum(lo, world.min(0)), np.maximum(hi, world.max(0))
        ev.to_mesh_clear()
    return lo, hi


def main():
    import bpy
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import catalog
    parser = argparse.ArgumentParser()
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--id", type=int, action="append")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    path = catalog.CATALOG / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    selected = {f"city-{n:03}" for n in args.id or []}
    rows = []
    for asset in manifest["assets"]:
        if not asset.get("blend") or asset["status"] != "exportado" or (selected and asset["id"] not in selected):
            continue
        bpy.ops.wm.open_mainfile(filepath=str(catalog.CATALOG / asset["blend"]))
        scene = bpy.context.scene
        scene.frame_set(1)
        bpy.context.view_layer.update()
        meshes = [o for o in scene.objects if o.type == "MESH"]
        lo, hi = world_bounds(meshes, bpy.context.evaluated_depsgraph_get())
        new = [round(float(v), 3) for v in hi - lo]
        old = asset["dimensions"]
        if max(abs(a - b) for a, b in zip(new, old)) >= .0005:
            rows.append({"id": asset["id"], "antes": old, "despues": new})
            asset["dimensions"] = new
    catalog.save(manifest)
    args.evidence.write_text(json.dumps({"corregidos": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Medidas corregidas:", len(rows))


if __name__ == "__main__":
    main()
