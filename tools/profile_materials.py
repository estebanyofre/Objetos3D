"""Registra en el manifiesto los materiales PBR, triángulos por LOD y texturas de cada asset exportado."""
import argparse
from pathlib import Path
import sys
import struct

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import CATALOG, json, save
import pbr
import nautical
import vegetation_materials


def profile_scene(asset):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    triangles = {"LOD0": 0, "LOD1": 0, "LOD2": 0}
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            evaluated = obj.evaluated_get(depsgraph)
            mesh = evaluated.to_mesh()
            mesh.calc_loop_triangles()
            level = obj.name[-4:] if obj.name[-4:] in triangles else "LOD0"
            triangles[level] += len(mesh.loop_triangles)
            evaluated.to_mesh_clear()
    profiles = []
    finishes = {finish["slug"] for finish in asset.get("vehicleFinishes", [])}
    for material in bpy.data.materials:
        slug = material.get("pbr_slug", "")
        if material.name not in asset["materials"] and slug not in finishes:
            continue
        profile = {"name": material.name, "slug": slug}
        if slug in pbr.LIBRARY:
            entry = pbr.LIBRARY[slug]
            profile.update(color=[1, 1, 1, 1], roughness=-1, metallic=-1, textured=True,
                           doubleSided=bool(entry.get("double_sided")),
                           transparent=bool(entry.get("transmission", 0) > .3 or entry.get("alpha_blend")), alphaClip=bool(entry.get("alpha_clip")),
                           textures={key[0].lower() + key[1:]: f"textures/{slug}/{slug}_{key}.png" for key in pbr.MAPS},
                           texelDensity=round(entry["res"] / entry["size"][0]), resolution=entry["res"])
        elif slug in pbr.PLAIN:
            entry = pbr.PLAIN[slug]
            profile.update(color=[*entry["color"], entry.get("alpha", 1.0)], roughness=entry["roughness"], metallic=0.0,
                           textured=False, transparent=bool(entry.get("transmission")),
                           emission=list(entry["color"]) if entry.get("emission") else [0, 0, 0],
                           emissionStrength=entry.get("emission", 0.0))
        profiles.append(profile)
        if profile.get("textured"):
            with (CATALOG / profile["textures"]["baseColor"]).open("rb") as stream:
                profile["textureDimensions"] = list(struct.unpack(">II", stream.read(24)[16:24]))
    asset.update(materialProfiles=profiles, triangleCount=triangles["LOD0"], triangleCountByLod=triangles)


def main():
    nautical.register_materials()
    vegetation_materials.register()
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", type=int, action="append")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    selected = {f"city-{number:03}" for number in args.id or []}
    manifest = json.loads((CATALOG / "manifest.json").read_text(encoding="utf-8"))
    for asset in manifest["assets"]:
        if not asset["blend"] or (selected and asset["id"] not in selected):
            continue
        bpy.ops.wm.open_mainfile(filepath=str(CATALOG / asset["blend"]))
        profile_scene(asset)
    save(manifest)
    print("Perfiles actualizados")


if __name__ == "__main__":
    main()
