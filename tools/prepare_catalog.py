"""Genera los archivos que permiten abrir index.html sin servidor ni selector de archivos."""

import argparse
import base64
import json
from pathlib import Path
import re
import tempfile
import zlib


CATALOG = Path(__file__).resolve().parent.parent / "Catalogo"
MODEL_PATH = re.compile(r"assets/(city-\d{3,})/[\w.-]+\.glb", re.IGNORECASE)
PART_SIZE = 3 * 1024 * 1024


def write_text(path, text):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(text)
        except OSError:
            output.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def write_snapshot(catalog, manifest):
    data = json.dumps(manifest, ensure_ascii=True, separators=(",", ":"))
    write_text(catalog / "catalogo-local.js", "document.currentScript.catalogData = " + data + ";\n")


def compressed_parts(source):
    compressor = zlib.compressobj(level=3, wbits=31)
    pending = bytearray()
    with source.open("rb") as model:
        for block in iter(lambda: model.read(1024 * 1024), b""):
            pending.extend(compressor.compress(block))
            while len(pending) > PART_SIZE:
                yield bytes(pending[:PART_SIZE]), False
                del pending[:PART_SIZE]
    pending.extend(compressor.flush())
    yield bytes(pending), True


def prepare_model(catalog, relative, force=False):
    match = MODEL_PATH.fullmatch(relative)
    if not match:
        raise ValueError(f"Ruta de modelo web no válida: {relative}")
    source = catalog / relative
    stat = source.stat()
    folder = catalog / "modelos-locales" / match[1]
    folder.mkdir(parents=True, exist_ok=True)
    receipt = folder / "origen.json"
    version = {"size": stat.st_size, "mtime": stat.st_mtime_ns}
    if receipt.is_file() and not force:
        try:
            previous = json.loads(receipt.read_text(encoding="utf-8"))
            if previous.get("source") == version and all((folder / f"{i}.js").is_file() for i in range(previous["parts"])):
                return False
        except (ValueError, KeyError, TypeError):
            pass
    for i, (block, final) in enumerate(compressed_parts(source)):
        encoded = base64.b64encode(block).decode("ascii")
        write_text(folder / f"{i}.js", f'document.currentScript.catalogData = [{str(final).lower()},"{encoded}"];\n')
    write_text(receipt, json.dumps({"source": version, "parts": i + 1}) + "\n")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Volver a empaquetar los modelos locales")
    args = parser.parse_args()
    manifest = json.loads((CATALOG / "manifest.json").read_text(encoding="utf-8-sig"))
    prepared = sum(prepare_model(CATALOG, a["web"], args.force) for a in manifest["assets"] if a.get("web"))
    write_snapshot(CATALOG, manifest)
    print(f"Catálogo local: {len(manifest['assets'])} fichas, {prepared} modelos empaquetados.")


if __name__ == "__main__":
    main()
