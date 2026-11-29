"""Exporta una copia liviana de cada asset para el visor 3D del catálogo (Catalogo/index.html).

Uso: blender -b --factory-startup --python tools/export_web.py -- [--id N ...] [--res 1024]
Genera Catalogo/assets/<id>/web.glb con el LOD0 (sin LOD1/LOD2) y texturas WebP reducidas a --res px.
Es solo para inspección en el navegador: los entregables de calidad son el .blend, el FBX y los mapas 2K/4K.
"""
import argparse
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import CATALOG, save
from prepare_catalog import prepare_model


def export_glb(asset, res, blend, target):
    if asset.get("vehicleFinishes"):
        from vehicle_reference import enable_gltf_variants
        enable_gltf_variants()
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    for obj in list(bpy.context.scene.objects):
        if obj.name.endswith(("_LOD1", "_LOD2")) or obj.type in {"CAMERA", "LIGHT"}:
            bpy.data.objects.remove(obj)
    for image in bpy.data.images:
        if image.size[0] > res:
            image.scale(res, max(1, int(res * image.size[1] / image.size[0])))
    # Una sola animación con todas las piezas móviles: el visor reproduce la primera, y en Blender 5.2 el modo
    # "SCENE" todavía separa una animación por objeto (en las puertas dobles solo se abría una hoja). Paso 28.
    animated = asset["interactive"] and asset.get("interaction") != "linterna"
    animation = {"export_animation_mode": "ACTIVE_ACTIONS"} if animated else {}
    bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", export_image_format="WEBP",
                              export_image_quality=82, export_apply=True, export_animations=animated,
                              export_cameras=False, export_lights=False, **animation)
    print("WEB", asset["id"], round(target.stat().st_size / 1e6, 2), "MB", flush=True)


def export(asset, res):
    target = CATALOG / "assets" / asset["id"] / "web.glb"
    export_glb(asset, res, CATALOG / asset["blend"], target)
    relative = target.relative_to(CATALOG).as_posix()
    prepare_model(CATALOG, relative)
    asset["web"] = relative


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", type=int, action="append")
    parser.add_argument("--res", type=int, default=1024)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    path = CATALOG / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    for asset in manifest["assets"]:
        number = int(asset["id"].split("-")[1])
        if asset.get("blend") and (not args.id or number in args.id):
            try:
                export(asset, args.res)
            except Exception as error:  # se registra y se sigue con el resto
                print("ERROR WEB", asset["id"], error, flush=True)
    # Se relee el manifiesto para no pisar cambios hechos mientras tanto; solo se agrega el campo "web".
    fresh = json.loads(path.read_text(encoding="utf-8"))
    web = {a["id"]: a["web"] for a in manifest["assets"] if a.get("web")}
    for asset in fresh["assets"]:
        if asset["id"] in web:
            asset["web"] = web[asset["id"]]
    save(fresh)


if __name__ == "__main__":
    main()
