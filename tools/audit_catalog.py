"""Check inventory, local catalogue links, maps and Unity copies without opening editors."""
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import struct
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "Catalogo"


class CatalogPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.references = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article":
            self.ids.append(attrs.get("id"))
        for key in ("href", "src", "data-src"):
            if key in attrs:
                self.references.append(attrs[key])


def digest(path):
    with path.open("rb") as stream:
        return sha256(stream.read()).hexdigest()


def png_size(path):
    with path.open("rb") as stream:
        header = stream.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"PNG inválido: {path}")
    return list(struct.unpack(">II", header[16:24]))


def audit(selected=(), pipelines=("URP", "HDRP"), require_web=False):
    assets = json.loads((CATALOG / "manifest.json").read_text(encoding="utf-8"))["assets"]
    errors = []
    ids = [a["id"] for a in assets]
    if len(ids) < 540 or ids != [f"city-{i:03}" for i in range(1, len(ids)+1)]:
        errors.append("El inventario debe conservar IDs consecutivos, incluidos los 540 originales.")
    names = Counter(a["name"].casefold() for a in assets)
    duplicates = [name for name, count in names.items() if count > 1]
    if duplicates:
        errors.append(f"Nombres repetidos: {duplicates}")
    page = CatalogPage()
    page.feed((CATALOG / "index.html").read_text(encoding="utf-8"))
    if page.ids != ids:
        errors.append("Las fichas HTML y el manifiesto no coinciden.")
    for reference in page.references:
        url = urlsplit(reference)
        if not url.scheme and url.path:
            target = (CATALOG / unquote(url.path)).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                errors.append(f"Enlace local inválido: {reference}")
    texture_sizes = {}
    rows = []
    for asset in assets:
        if not asset["fbx"] or (selected and asset["id"] not in selected):
            continue
        row = {"id": asset["id"], "triangles": asset.get("triangleCountByLod", {}), "pipelines": {}}
        for key in ("blend", "fbx", "thumbnail"):
            path = CATALOG / asset[key]
            if not path.is_file() or path.stat().st_size == 0:
                errors.append(f'{asset["id"]}: falta {key}')
        if not asset.get("description"):
            errors.append(f'{asset["id"]}: falta descripción')
        if require_web:
            path = CATALOG / asset.get("web", "")
            if not path.is_file():
                errors.append(f'{asset["id"]}: falta la vista 3D')
            else:
                with path.open("rb") as stream:
                    header = stream.read(20)
                    if len(header) != 20 or header[:4] != b"glTF":
                        errors.append(f'{asset["id"]}: GLB inválido')
                    elif asset["interactive"]:
                        json_length = struct.unpack_from("<I", header, 12)[0]
                        data = json.loads(stream.read(json_length))
                        if not data.get("animations"):
                            errors.append(f'{asset["id"]}: falta animación en el GLB')
        for profile in asset.get("materialProfiles", []):
            for relative in profile.get("textures", {}).values():
                if relative in texture_sizes:
                    continue
                path = CATALOG / relative
                if not path.is_file():
                    errors.append(f'{asset["id"]}: falta mapa {relative}')
                else:
                    texture_sizes[relative] = png_size(path)
            resolution = profile.get("resolution")
            for relative in profile.get("textures", {}).values():
                if relative in texture_sizes and resolution and max(texture_sizes[relative]) != resolution:
                    errors.append(f'{asset["id"]}: resolución declarada incorrecta para {relative}')
        for pipeline in pipelines:
            generated = ROOT / "unity" / pipeline / "Assets/City/Generated"
            model = generated / "Models" / f'{asset["id"]}.fbx'
            prefab = generated / "Prefabs" / f'{asset["id"]}.prefab'
            same = model.is_file() and digest(model) == digest(CATALOG / asset["fbx"])
            row["pipelines"][pipeline] = {"prefabExists": prefab.is_file(), "sameFbx": same}
            if not prefab.is_file() or not same:
                errors.append(f'{asset["id"]}: prefab ausente o FBX desactualizado en {pipeline}')
        rows.append(row)
    if selected and set(selected) != {row["id"] for row in rows}:
        errors.append("Faltan exportaciones del lote solicitado.")
    exported = sum(bool(asset["fbx"]) for asset in assets)
    return {"total": len(assets), "exported": exported, "pending": len(assets)-exported, "checked": len(rows),
            "htmlCards": len(page.ids), "localReferences": len(page.references),
            "textureFiles": len(texture_sizes), "textureDimensions": dict(Counter(f"{w}x{h}" for w, h in texture_sizes.values())),
            "assets": rows, "errors": errors,
            "limitations": ["Revisión estática de rutas, archivos y copias. No sustituye una prueba jugable ni un perfil de rendimiento.",
                            "La resolución se lee del encabezado PNG. El contenido visual se evalúa por separado."]}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--id", type=int, action="append")
    parser.add_argument("--pipeline", choices=("URP", "HDRP"), action="append")
    parser.add_argument("--require-web", action="store_true")
    args = parser.parse_args()
    result = audit({f"city-{number:03}" for number in args.id or []}, args.pipeline or ("URP", "HDRP"), args.require_web)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key not in ("assets", "limitations")}, ensure_ascii=False))
    raise SystemExit(bool(result["errors"]))
