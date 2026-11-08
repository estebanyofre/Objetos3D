"""Hojas de revisión: 6 renders por hoja (3 × 2), en el orden dado. Evidencia del paso 9.

Uso: blender -b --factory-startup --python tools/review_sheet.py -- <carpeta_renders> <sufijo> <salida_prefijo> <id> [<id> ...]
"""
import sys
from pathlib import Path

import bpy
import numpy as np

W, H, GAP = 800, 500, 6
args = sys.argv[sys.argv.index("--") + 1:]
folder, suffix, prefix, ids = Path(args[0]), args[1], args[2], args[3:]
for sheet, start in enumerate(range(0, len(ids), 6), start=1):
    chunk = ids[start:start + 6]
    width, height = 3 * W + 4 * GAP, 2 * H + 3 * GAP
    canvas = np.full((height, width, 4), .08, dtype=np.float32)
    canvas[..., 3] = 1
    for k, asset_id in enumerate(chunk):
        image = bpy.data.images.load(str(folder / f"{asset_id}-{suffix}.png"))
        image.scale(W, H)
        px = np.empty(W * H * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        bpy.data.images.remove(image)
        r, c = divmod(k, 3)
        y = height - GAP - (r + 1) * (H + GAP) + GAP
        x = GAP + c * (W + GAP)
        canvas[y:y + H, x:x + W] = px.reshape(H, W, 4)
    out = bpy.data.images.new(f"hoja{sheet}", width, height, alpha=False)
    out.pixels.foreach_set(canvas.ravel())
    out.filepath_raw = f"{prefix}-{sheet}.png"
    out.file_format = "PNG"
    out.save()
    print("HOJA", sheet, " ".join(chunk))
