"""Procesa solo los materiales indicados de la biblioteca (pbr.process) y guarda la evidencia.

Uso: blender -b --factory-startup --python tools/process_materials.py -- <evidencia.json> slug1 slug2 ...
"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbr

args = sys.argv[sys.argv.index("--") + 1:]
stats = []
for slug in args[1:]:
    s = pbr.process(slug)
    s["sha256"] = {Path(r).name: hashlib.sha256((pbr.ROOT / "Catalogo" / r).read_bytes()).hexdigest() for r in s["archivos"].values()}
    stats.append(s)
    print("MATERIAL", slug, s["resolucion"], s["color_medio_srgb"], s["pct_pixeles_fuera_30_240"], flush=True)
Path(args[0]).write_text(json.dumps({"materiales": stats}, ensure_ascii=False, indent=2), encoding="utf-8")
