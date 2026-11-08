"""Arma hojas de contacto de vistas previas para elegir texturas (evidencia del paso 3).

Uso: blender --background --factory-startup --python tools/contact_sheet.py -- <lista.txt> <carpeta_previews> <salida_dir>
Cada línea de la lista: <familia> <id1> <id2> ...  Cada fila de la hoja es una familia, en el mismo orden.
"""
import sys
import json
from pathlib import Path

import bpy
import numpy as np

CELL = 256
GAP = 6

args = sys.argv[sys.argv.index("--") + 1:]
shortlist, previews, out = Path(args[0]), Path(args[1]), Path(args[2])
out.mkdir(parents=True, exist_ok=True)
rows = [line.split() for line in shortlist.read_text(encoding="utf-8").splitlines() if line.strip()]
columns = max(len(r) - 1 for r in rows)


def load(path):
    image = bpy.data.images.load(str(path))
    image.scale(CELL, CELL)
    pixels = np.empty(CELL * CELL * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return pixels.reshape(CELL, CELL, 4)


for sheet, chunk in enumerate((rows[:7], rows[7:]), start=1):
    height = len(chunk) * (CELL + GAP) + GAP
    width = columns * (CELL + GAP) + GAP
    canvas = np.full((height, width, 4), 0.08, dtype=np.float32)
    canvas[..., 3] = 1
    legend = []
    for r, (family, *ids) in enumerate(chunk):
        legend.append({"fila": r + 1, "familia": family, "columnas": ids})
        for c, asset_id in enumerate(ids):
            path = previews / f"{asset_id}.jpg"
            if not path.exists():
                continue
            # Blender guarda las filas de abajo hacia arriba: la fila 1 queda arriba.
            y = height - GAP - (r + 1) * (CELL + GAP) + GAP
            x = GAP + c * (CELL + GAP)
            canvas[y:y + CELL, x:x + CELL] = load(path)
    image = bpy.data.images.new(f"hoja{sheet}", width, height, alpha=False)
    image.pixels.foreach_set(canvas.ravel())
    image.filepath_raw = str(out / f"hoja-contacto-{sheet}.png")
    image.file_format = "PNG"
    image.save()
    (out / f"hoja-contacto-{sheet}.json").write_text(json.dumps(legend, ensure_ascii=False, indent=2), encoding="utf-8")
    print("hoja", sheet, width, height)
