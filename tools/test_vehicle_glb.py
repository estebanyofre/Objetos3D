"""Comprueba que un GLB del piloto contiene todos los acabados y comparte la geometría."""

import argparse
import json
from pathlib import Path
import struct

from vehicle_finish_specs import FINISHES

EXTENSION = "KHR_materials_variants"


def check_glb(path, number):
    with path.open("rb") as glb:
        magic, version, size, json_len, kind = struct.unpack("<4sIII4s", glb.read(20))
        assert (magic, version, size, kind) == (b"glTF", 2, path.stat().st_size, b"JSON"), path
        model = json.loads(glb.read(json_len))
    names = [entry["name"] for entry in model["extensions"][EXTENSION]["variants"]]
    expected = {entry[1] for entry in FINISHES[number]}
    assert len(names) == len(expected) and set(names) == expected, (names, expected)
    assert EXTENSION in model["extensionsUsed"]
    mapped = 0
    for mesh in model["meshes"]:
        for primitive in mesh["primitives"]:
            mapping = primitive.get("extensions", {}).get(EXTENSION)
            if not mapping:
                continue
            variants = {variant: item["material"] for item in mapping["mappings"] for variant in item["variants"]}
            assert set(variants) == set(range(len(names)))
            images = {
                model["materials"][index]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
                for index in variants.values()
            }
            assert len(images) == len(expected)
            mapped += 1
    assert mapped > 0
    assert not any(node.get("name", "").endswith(("_LOD1", "_LOD2")) for node in model["nodes"])
    return {"id": number, "acabados": names, "primitivasConAcabados": mapped}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--id", action="append", type=int, choices=FINISHES)
    args = parser.parse_args()
    for number in args.id or [226, 280]:
        print(json.dumps(check_glb(args.root / f"city-{number:03}" / "web.glb", number), ensure_ascii=False))
