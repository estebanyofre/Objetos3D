"""Descarga texturas CC0 de ambientCG, registra SHA-256 y extrae solo imágenes.

Uso: python -I tools/download_textures.py <carpeta_descargas> <evidencia.json>
Las descargas quedan en <carpeta_descargas>/<ID>/; nunca se ejecuta nada de su contenido.
"""
import hashlib
import json
import argparse
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path, PurePosixPath

SELECTION = {
    "Wood049": "4K", "Plaster001": "4K", "Concrete034": "4K",
    "Wood048": "2K", "Wood095": "2K", "Wood060": "2K", "Wood061": "2K",
    "Fabric086": "2K", "Fabric066": "2K", "Metal028": "2K", "Metal009": "2K",
    "Metal037": "2K", "Metal034": "2K", "Rubber001": "2K", "Wood062": "2K",
    # Paso 8: superposiciones de suciedad y rayones para pinturas.
    "SurfaceImperfections015": "2K", "Scratches003": "2K",
    # Paso 16: lotes procedurales (ladrillo, piedras, cerámica, plástico, vialidad). Elección en evidencias/paso-16-modular/hoja-contacto-1.png.
    "Bricks051": "4K", "Bricks097": "4K", "Marble012": "2K", "Granite002A": "2K", "Terrazzo013": "2K",
    "Tiles107": "2K", "Plastic010": "2K", "Asphalt033": "4K", "Concrete049": "4K", "PavingStones138": "4K",
    # Paso 20: lote PR-D/E (cerámica sanitaria esmaltada blanca y esmalte negro brillante).
    "Porcelain001": "2K", "Porcelain003": "2K",
    # Paso 21: lote PR-F (alfombra de pelo y fieltro acústico).
    "Carpet012": "2K", "Fabric034": "2K",
    # Paso 23: lote PR-G2 (revestimiento de piedra).
    "Travertine009": "2K",
    # Paso 24: lote PR-H1 (hojas en atlas con opacidad, tierra de cantero, corteza y arcilla para tejas).
    "LeafSet022": "2K", "LeafSet024": "2K", "Ground048": "2K", "Bark012": "2K", "Clay005": "2K",
    # Paso 25: lote PR-H2 (venecitas de pileta).
    "Tiles067": "2K",
    # Paso 26: lote PR-K1 (césped, grava de sendero y soga).
    "Grass004": "2K", "Gravel041": "2K", "Rope001": "2K",
    # Paso 29: lote PR-K2 (sillares de piedra, roca y caña de bambú).
    "Bricks100": "2K", "Rock060": "2K", "Bamboo001B": "2K",
    # Paso 30: lote PR-K3 (arena del arenero).
    "Ground054": "2K",
}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--asset-4k", action="append")
    args = parser.parse_args()
    root, evidence = args.root, args.evidence
    records = []
    selection = dict.fromkeys(args.asset_4k, "4K") if args.asset_4k else SELECTION
    for asset_id, resolution in selection.items():
        url = f"https://ambientcg.com/get?file={asset_id}_{resolution}-JPG.zip"
        folder = root / asset_id
        folder.mkdir(parents=True, exist_ok=True)
        archive = folder / f"{asset_id}_{resolution}-JPG.zip"
        if not archive.exists():
            request = urllib.request.Request(url, headers={"User-Agent": "objetos3d-catalogo"})
            with urllib.request.urlopen(request, timeout=600) as response:
                archive.write_bytes(response.read())
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        extracted, skipped = [], []
        with zipfile.ZipFile(archive) as bundle:
            for info in bundle.infolist():
                name = PurePosixPath(info.filename)
                # Solo imágenes en la raíz del zip: sin rutas, sin ejecutables.
                if info.is_dir() or len(name.parts) != 1 or name.suffix.lower() not in IMAGE_SUFFIXES:
                    skipped.append(info.filename)
                    continue
                (folder / name.name).write_bytes(bundle.read(info))
                extracted.append(name.name)
        records.append({"id": asset_id, "resolucion": resolution, "url": url,
                        "pagina": f"https://ambientcg.com/a/{asset_id}", "licencia": "CC0 1.0",
                        "bytes": archive.stat().st_size, "sha256": digest,
                        "extraidos": sorted(extracted), "omitidos": skipped})
        print(asset_id, resolution, archive.stat().st_size, digest[:12], len(extracted), "imágenes", "omitidos:", skipped)
    evidence.parent.mkdir(parents=True, exist_ok=True)
    evidence.write_text(json.dumps({"fecha": datetime.now().isoformat(timespec="seconds"),
                                    "fuente": "ambientCG", "descargas": records}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
