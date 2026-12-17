"""Crea un visor local solo para el piloto, sin tocar las fichas publicadas."""

import argparse
import json
from pathlib import Path
from shutil import copy2, copytree, ignore_patterns
import struct

from prepare_catalog import CATALOG, prepare_model, write_snapshot
from test_vehicle_glb import check_glb


def combine_verified(source, root):
    """Reúne pilotos individuales con verificación FBX vigente, sin mover sus originales."""
    assets = []
    rows = ["# Revisión individual", "", "Pruebas de exportación. No implican aprobación visual o jugable.", "",
            "| Modelo | Metros (X × Y × Z) | LOD0 | LOD1 | LOD2 | Archivos |",
            "|---|---|---:|---:|---:|---|"]
    for folder in sorted(source.iterdir()):
        if not folder.is_dir() or not folder.name.isdecimal():
            continue
        number = int(folder.name)
        key = f"city-{number:03}"
        report = source / f"{number}.json"
        asset, = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))["assets"]
        record, = json.loads(report.read_text(encoding="utf-8"))
        if record["id"] != key or asset["id"] != key or report.stat().st_mtime_ns < (folder / asset["fbx"]).stat().st_mtime_ns:
            raise ValueError(f"Verificación incorrecta o caducada en {key}")
        web = folder / asset["web"]
        with web.open("rb") as glb:
            magic, version, total, length, kind = struct.unpack("<4sIII4s", glb.read(20))
            model = json.loads(glb.read(length))
        if (magic, version, total, kind) != (b"glTF", 2, web.stat().st_size, b"JSON") or not model.get("meshes"):
            raise ValueError(f"GLB incompleto en {key}")
        if asset.get("vehicleFinishes"):
            check_glb(web, number)
        counts = record["trianglesByLod"]
        size = " × ".join(map(str, record["sizeMeters"]))
        links = " · ".join(f"[{field}]({asset[field]})" for field in ("blend", "fbx", "web", "thumbnail"))
        rows.append(f"| {key} {asset['name']} | {size} | {counts['LOD0']} | {counts['LOD1']} | {counts['LOD2']} | {links} |")
        copytree(folder / key, root / key, dirs_exist_ok=True, ignore=ignore_patterns("*.blend1"))
        assets.append(asset)
    if not assets:
        raise ValueError("No se encontraron pilotos individuales")
    (root / "manifest.json").write_text(json.dumps({"assets": assets}, ensure_ascii=False, indent=2), encoding="utf-8")
    (root / "REVISION.md").write_text("\n".join(rows)+"\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("--combine", type=Path, help="Directorio con subcarpetas numéricas e informes FBX por ID")
    args = parser.parse_args()
    root = args.preview.resolve()
    if args.combine:
        combine_verified(args.combine.resolve(), root)
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    viewer = root / "visor"
    (viewer / "vendor").mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "catalogo.js", "catalogo.css", "vendor/model-viewer.min.js"):
        copy2(CATALOG / name, viewer / name)
    for asset in manifest["assets"]:
        # El .blend se abre desde el directorio original para conservar sus rutas a las texturas.
        asset.pop("blend", None)
        for field in ("thumbnail", "web", "fbx"):
            source = root / asset[field]
            dest = "assets/" + asset[field]
            output = viewer / dest
            output.parent.mkdir(parents=True, exist_ok=True)
            copy2(source, output)
            asset[field] = dest
        prepare_model(viewer, asset["web"])
    write_snapshot(viewer, manifest)
    print(f"Visor aislado: {viewer / 'index.html'} ({len(manifest['assets'])} fichas)")


if __name__ == "__main__":
    main()
