"""Crea un visor local solo para el piloto, sin tocar las fichas publicadas."""

import argparse
import json
from pathlib import Path
from shutil import copy2

from prepare_catalog import CATALOG, prepare_model, write_snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    args = parser.parse_args()
    root = args.preview.resolve()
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
