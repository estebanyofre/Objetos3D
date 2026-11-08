"""Descarga modelos CC0 de Poly Haven en glTF (solo datos), con MD5 oficial y SHA-256 propio.

Uso: python -I tools/download_models.py <carpeta_descargas> <evidencia.json>
"""
import hashlib
import json
import sys
import urllib.request
from datetime import datetime
from pathlib import Path, PurePosixPath

MODELS = ["flower_gazania", "flower_ursinia", "flower_stinkkruid", "periwinkle_plant", "potted_plant_04"]
HEADERS = {"User-Agent": "objetos3d-catalogo"}


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=600) as response:
        return response.read()


def main():
    root, evidence = Path(sys.argv[1]), Path(sys.argv[2])
    records = []
    for asset in MODELS:
        files = json.loads(fetch(f"https://api.polyhaven.com/files/{asset}"))
        gltf = files["gltf"]["2k"]["gltf"]
        entries = {f"{asset}_2k.gltf": gltf, **gltf.get("include", {})}
        saved = []
        for relative, meta in entries.items():
            path = PurePosixPath(relative)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Ruta insegura en {asset}: {relative}")
            target = root / asset / Path(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                target.write_bytes(fetch(meta["url"]))
            data = target.read_bytes()
            md5 = hashlib.md5(data).hexdigest()
            if meta.get("md5") and md5 != meta["md5"]:
                raise ValueError(f"MD5 distinto en {relative}")
            saved.append({"archivo": relative, "url": meta["url"], "bytes": len(data),
                          "md5_oficial_ok": md5 == meta.get("md5"), "sha256": hashlib.sha256(data).hexdigest()})
        records.append({"id": asset, "pagina": f"https://polyhaven.com/a/{asset}", "licencia": "CC0 1.0",
                        "formato": "glTF 2K", "archivos": saved})
        print(asset, len(saved), "archivos", sum(s["bytes"] for s in saved), "bytes")
    evidence.parent.mkdir(parents=True, exist_ok=True)
    evidence.write_text(json.dumps({"fecha": datetime.now().isoformat(timespec="seconds"), "fuente": "Poly Haven",
                                    "descargas": records}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
