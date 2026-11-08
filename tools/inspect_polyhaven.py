import bpy, sys, json
from pathlib import Path
sys.path.insert(0, r"D:\PROYECTOS\Games\Objetos3D\tools")
import polyhaven_assets as ph
out = {}
for n in sorted(ph.MAPPING):
    p = ph.gltf_path(n)
    if not p.exists(): continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(p))
    rows = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH": continue
        bb = [o.matrix_world @ __import__("mathutils").Vector(c) for c in o.bound_box]
        lo = [min(v[i] for v in bb) for i in range(3)]; hi = [max(v[i] for v in bb) for i in range(3)]
        rows.append((o.name, [round(hi[i]-lo[i],2) for i in range(3)], [round((hi[i]+lo[i])/2,2) for i in range(3)], [s.material.name for s in o.material_slots if s.material]))
    out[n] = rows
Path(r"D:\PROYECTOS\Games\Objetos3D\descargas\ph-objetos.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
