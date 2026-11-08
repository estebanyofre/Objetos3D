"""Quita las texturas empaquetadas de los model.blend y las referencia por ruta relativa (paso 40).

Uso: blender -b --factory-startup --python tools/unpack_blends.py -- <evidencia.json> [id ...]
Sin IDs recorre todos los assets. No reconstruye nada: la geometría, el FBX, el GLB y la miniatura no cambian.
Cada imagen empaquetada se reemplaza por su archivo original en disco (Catalogo/textures o descargas/); si el
original no existe, Blender lo escribe en esa ruta (método USE_ORIGINAL). Hasta el paso 31 catalog.py empaquetaba
las texturas y los .blend sumaban ~50 GB.
"""
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import CATALOG

args = sys.argv[sys.argv.index("--") + 1:]
out, ids = Path(args[0]), args[1:]
folders = [CATALOG / "assets" / (i if i.startswith("city-") else f"city-{int(i):03}") for i in ids] if ids else sorted((CATALOG / "assets").glob("city-*"))
bpy.context.preferences.filepaths.save_version = 0
report, total_before, total_after = [], 0, 0
for folder in folders:
    blend = folder / "model.blend"
    if not blend.exists():
        continue
    before = blend.stat().st_size
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    packed = [img for img in bpy.data.images if img.packed_file]
    if not packed:
        report.append({"id": folder.name, "antes": before, "despues": before, "imagenes": 0})
        total_before += before
        total_after += before
        continue
    missing = [img.name for img in packed if not Path(bpy.path.abspath(img.filepath)).exists()]
    bpy.ops.file.unpack_all(method="USE_ORIGINAL")
    bpy.ops.file.make_paths_relative()
    still = [img.name for img in bpy.data.images if img.packed_file]
    if still:
        print("SIN CAMBIOS", folder.name, "quedan empaquetadas:", still, flush=True)
        report.append({"id": folder.name, "antes": before, "despues": before, "imagenes": len(packed), "error": "quedan empaquetadas"})
        continue
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    after = blend.stat().st_size
    total_before += before
    total_after += after
    report.append({"id": folder.name, "antes": before, "despues": after, "imagenes": len(packed), "escritas": missing})
    print("DESEMPAQUETADO", folder.name, f"{before / 1e6:.1f} MB -> {after / 1e6:.1f} MB", flush=True)
out.write_text(json.dumps({"total_antes": total_before, "total_despues": total_after, "assets": report}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"TOTAL {total_before / 1e9:.2f} GB -> {total_after / 1e9:.2f} GB", flush=True)
