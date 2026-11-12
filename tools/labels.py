"""Carteles de identificación para la sala de exhibición de Unity (ID, nombre y medidas reales).

Uso: blender -b --factory-startup --python tools/labels.py
Genera Catalogo/labels/<id>.png (1024 × 256) para cada asset exportado. Se usa Workbench (render plano, rápido).
"""
import json
import argparse
import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import CATALOG

OUT = CATALOG / "labels"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", type=int, action="append")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    OUT.mkdir(exist_ok=True)
    manifest = json.loads((CATALOG / "manifest.json").read_text(encoding="utf-8"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "FLAT"
    scene.display.shading.color_type = "OBJECT"
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = 1024, 256
    scene.world = bpy.data.worlds.new("Fondo")
    scene.world.color = (0.035, 0.040, 0.048)
    scene.render.image_settings.file_format = "PNG"
    cam_data = bpy.data.cameras.new("Cámara")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 4.0
    cam = bpy.data.objects.new("Cámara", cam_data)
    scene.collection.objects.link(cam)
    cam.location = (2.0, -0.5, 5)
    scene.camera = cam
    font = bpy.data.fonts.load("C:/Windows/Fonts/segoeuib.ttf")
    regular = bpy.data.fonts.load("C:/Windows/Fonts/segoeui.ttf")

    def text(body, y, size, color, face):
        curve = bpy.data.curves.new("t", "FONT")
        curve.body, curve.size, curve.font = body, size, face
        obj = bpy.data.objects.new("t", curve)
        obj.location = (0.08, y, 0)
        obj.color = (*color, 1)
        scene.collection.objects.link(obj)
        return obj

    count = 0
    for asset in manifest["assets"]:
        if args.id and int(asset["id"].split("-")[1]) not in args.id:
            continue
        if not asset.get("fbx"):
            continue
        for obj in [o for o in scene.objects if o.type == "FONT"]:
            bpy.data.objects.remove(obj)
        name = asset["name"] if len(asset["name"]) <= 34 else asset["name"][:33] + "…"
        dims = asset.get("dimensions") or []
        measure = " × ".join(f"{v:.2f}".replace(".", ",") for v in dims) + " m (ancho × prof. × alto)" if dims else ""
        text(asset["id"], -0.30, 0.26, (0.55, 0.80, 1.0), font)
        text(name, -0.64, 0.30, (0.95, 0.95, 0.95), font)
        text(measure, -0.90, 0.17, (0.75, 0.78, 0.80), regular)
        scene.render.filepath = str(OUT / f"{asset['id']}.png")
        for attempt in range(5):  # en Windows otro proceso (visor, antivirus) puede tener el PNG abierto un instante
            try:
                bpy.ops.render.render(write_still=True)
                break
            except RuntimeError:
                if attempt == 4:
                    raise
                time.sleep(.5 * (attempt + 1))
        count += 1
    print("CARTELES", count)


main()
