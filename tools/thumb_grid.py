"""Hoja de miniaturas para revisar un lote (evidencia de revisión visual).

Uso: blender -b --factory-startup --python tools/thumb_grid.py -- <salida.png> <columnas> id1 id2 ... (o rutas .png)
Cada celda es la miniatura del asset (256 px) con su cartel de Catalogo/labels/ debajo (256 × 64 px).
El orden de las celdas es el de los IDs (de izquierda a derecha, de arriba abajo).
"""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import CATALOG

CELL, LABEL, GAP = 256, 64, 6


def load(path, w, h):
    image = bpy.data.images.load(str(path))
    image.scale(w, h)
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    bpy.data.images.remove(image)
    return px.reshape(h, w, 4)


args = sys.argv[sys.argv.index("--") + 1:]
out, cols, ids = Path(args[0]).resolve(), int(args[1]), args[2:]
rows = (len(ids) + cols - 1) // cols
H = CELL + LABEL
sheet = np.ones(((H + GAP) * rows + GAP, (CELL + GAP) * cols + GAP, 4), dtype=np.float32) * .08
sheet[..., 3] = 1
for i, asset_id in enumerate(ids):
    r, c = divmod(i, cols)
    y = sheet.shape[0] - (r + 1) * (H + GAP)  # fila 0 de píxeles abajo en Blender
    x = GAP + c * (CELL + GAP)
    # También acepta rutas a imágenes (por ejemplo vistas cercanas de revisión): el cartel sale del ID del nombre.
    thumb = Path(asset_id) if asset_id.endswith(".png") else CATALOG / "assets" / asset_id / "thumbnail.png"
    label = CATALOG / "labels" / f"{Path(asset_id).stem[:8]}.png"
    if thumb.exists():
        sheet[y + LABEL:y + H, x:x + CELL] = load(thumb, CELL, CELL)
    if label.exists():
        sheet[y:y + LABEL, x:x + CELL] = load(label, CELL, LABEL)
image = bpy.data.images.new("hoja", sheet.shape[1], sheet.shape[0], alpha=True)
image.pixels.foreach_set(sheet.ravel())
image.filepath_raw = str(out)
image.file_format = "PNG"
image.save()
print("HOJA", out, len(ids))
