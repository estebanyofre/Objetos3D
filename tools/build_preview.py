"""Construye assets sin escribir el manifiesto (prueba de generadores mientras otro proceso lo usa).

Uso: blender -b --factory-startup --python tools/build_preview.py -- id1 id2 ...
Escribe los archivos del asset (blend, FBX, miniatura) igual que catalog.build; el manifiesto se actualiza
después con la construcción normal (catalog.py --id ...).
"""
import json
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog

ids = [int(i) for i in sys.argv[sys.argv.index("--") + 1:]]
manifest = json.loads((catalog.CATALOG / "manifest.json").read_text(encoding="utf-8"))
for asset in manifest["assets"]:
    if int(asset["id"].split("-")[1]) in ids:
        try:
            catalog.build(dict(asset))
            print("PREVIEW OK", asset["id"], flush=True)
        except Exception:
            traceback.print_exc()
            print("PREVIEW ERROR", asset["id"], flush=True)
