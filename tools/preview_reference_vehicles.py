"""Construye y documenta el piloto en otro directorio, sin publicar el manifiesto."""

import argparse
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog
from export_web import export_glb
from profile_materials import profile_scene
from vehicle_finish_specs import FINISHES
from vehicle_road_specs import make_entry
from vehicles import BUILDERS


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=lambda path: Path(path).resolve())
    parser.add_argument("--id", action="append", type=int,
                        choices=sorted(set(FINISHES) | set(BUILDERS) | set(range(655, 659))))
    parser.add_argument("--profile-existing", action="store_true", help="No regenera la geometría ni el GLB")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    numbers = args.id or [226, 280]
    manifest = json.loads((catalog.CATALOG / "manifest.json").read_text(encoding="utf-8"))
    args.output.mkdir(parents=True, exist_ok=True)
    assets = []
    for number in numbers:
        asset_id = f"city-{number:03}"
        metadata = args.output / asset_id / "preview.json"
        if args.profile_existing:
            asset = json.loads(metadata.read_text(encoding="utf-8"))
            bpy.ops.wm.open_mainfile(filepath=str(args.output / asset["blend"]))
        else:
            asset = next((dict(entry) for entry in manifest["assets"] if entry["id"] == asset_id), None)
            if asset is None:
                asset = make_entry(number)
            catalog.build(asset, output_root=args.output)
        profile_scene(asset)
        asset["web"] = f"{asset_id}/web.glb"
        if not args.profile_existing:
            export_glb(asset, 1024, args.output / asset["blend"], args.output / asset["web"])
        metadata.write_text(json.dumps(asset, ensure_ascii=False, indent=2), encoding="utf-8")
        assets.append(asset)
        print("PREVIEW OK", asset_id, asset["dimensions"], flush=True)
    (args.output / "manifest.json").write_text(
        json.dumps({"assets": assets}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
