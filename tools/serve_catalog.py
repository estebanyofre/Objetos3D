"""Servidor local del catálogo. La única escritura admitida es la revisión de una ficha."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock, Timer
from urllib.parse import urlsplit
from urllib.request import urlopen
import webbrowser

from prepare_catalog import write_snapshot


ROOT = Path(__file__).resolve().parent.parent
APPROVALS = {"pendiente", "aprobado", "rechazado"}
# "corregido": la producción atendió una observación y la ficha espera una nueva verificación humana.
HUMAN_STATES = {"pendiente", "sin_observaciones", "requiere_revision", "corregido"}
REVIEW_PATH = re.compile(r"/api/revisiones/(city-\d{3,})")
PREFAB_PATH = re.compile(r"/prefabs/(URP|HDRP)/(city-\d{3,}\.prefab)")


def catalog_id(directory):
    return sha256(os.path.normcase(str(directory.resolve())).encode("utf-8")).hexdigest()


def review(asset):
    approvals = asset.get("approvals", {})
    human = asset.get("humanReview", {})
    return {
        "approvals": {"aaa": approvals.get("aaa", "pendiente"), "realism": approvals.get("realism", "pendiente")},
        "humanReview": {"status": human.get("status", "pendiente"), "comment": human.get("comment", "")},
    }


def validated_review(value):
    if not isinstance(value, dict) or not isinstance(value.get("approvals"), dict) or not isinstance(value.get("humanReview"), dict):
        raise ValueError("Faltan los campos de aprobación y revisión humana.")
    approvals, human = value["approvals"], value["humanReview"]
    aaa, realism, status, comment = approvals.get("aaa"), approvals.get("realism"), human.get("status"), human.get("comment")
    if not all(isinstance(x, str) for x in (aaa, realism, status, comment)):
        raise ValueError("Los campos de revisión deben ser texto.")
    if aaa not in APPROVALS or realism not in APPROVALS or status not in HUMAN_STATES:
        raise ValueError("El estado de aprobación o revisión no es válido.")
    comment = comment.strip()
    if len(comment) > 2000:
        raise ValueError("El comentario admite hasta 2000 caracteres.")
    if status == "requiere_revision" and not comment:
        raise ValueError("Describí el problema si el objeto requiere revisión.")
    return review({"approvals": {"aaa": aaa, "realism": realism}, "humanReview": {"status": status, "comment": comment}})


def replace_manifest(path, original, manifest):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        except BaseException:
            stream.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        if path.read_bytes() != original:
            return False
        os.replace(temporary, path)
        return True
    finally:
        temporary.unlink(missing_ok=True)


class CatalogServer(ThreadingHTTPServer):
    def __init__(self, port, directory=ROOT / "Catalogo", unity=ROOT / "unity"):
        self.directory = Path(directory)
        self.unity = Path(unity)
        self.catalog_id = catalog_id(self.directory)
        self.write_lock = Lock()
        super().__init__(("127.0.0.1", port), CatalogHandler)

    def prefabs(self, pipeline):
        return self.unity / pipeline / "Assets/City/Generated/Prefabs"


class CatalogHandler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".glb": "model/gltf-binary"}

    def __init__(self, request, address, server):
        super().__init__(request, address, server, directory=str(server.directory))

    def reply(self, status, data, content_type="application/json; charset=utf-8"):
        body = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def local_host(self):
        host = self.headers.get("Host", "").lower()
        port = self.server.server_port
        return host if host in {f"127.0.0.1:{port}", f"localhost:{port}"} else None

    def do_HEAD(self):
        if not self.local_host():
            return self.reply(403, {"error": "Este catálogo solo se sirve en localhost."})
        super().do_HEAD()

    def do_GET(self):
        if not self.local_host():
            return self.reply(403, {"error": "Este catálogo solo se sirve en localhost."})
        path = urlsplit(self.path).path
        if path == "/api/catalogo":
            return self.reply(200, {"editable": True, "catalogId": self.server.catalog_id, "prefabs": {
                pipeline: sorted(p.stem for p in self.server.prefabs(pipeline).glob("city-*.prefab"))
                for pipeline in ("URP", "HDRP")
            }})
        if path == "/manifest.json":
            try:
                return self.reply(200, (self.server.directory / "manifest.json").read_bytes())
            except OSError:
                return self.reply(404, {"error": "No se pudo leer manifest.json."})
        match = PREFAB_PATH.fullmatch(path)
        if match:
            try:
                return self.reply(200, (self.server.prefabs(match[1]) / match[2]).read_bytes(), "text/plain; charset=utf-8")
            except OSError:
                return self.reply(404, {"error": "Ese prefab todavía no está disponible."})
        super().do_GET()

    def do_PATCH(self):
        match = REVIEW_PATH.fullmatch(urlsplit(self.path).path)
        if not match:
            return self.reply(404, {"error": "Ruta de revisión no encontrada."})
        host = self.local_host()
        if not host or self.headers.get("Origin") != f"http://{host}":
            return self.reply(403, {"error": "Abrí el catálogo desde su servidor local para guardar."})
        if self.headers.get_content_type() != "application/json":
            return self.reply(415, {"error": "La revisión debe enviarse en JSON."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 24_000:
                return self.reply(413, {"error": "El tamaño de la revisión no es válido."})
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict) or not isinstance(payload.get("previous"), dict):
                raise ValueError("Falta la revisión anterior.")
            next_review = validated_review(payload.get("next"))
        except ValueError as exc:
            return self.reply(400, {"error": str(exc)})

        target = self.server.directory / "manifest.json"
        try:
            with self.server.write_lock:
                original = target.read_bytes()
                manifest = json.loads(original.decode("utf-8-sig"))
                asset = next((a for a in manifest["assets"] if a["id"] == match[1]), None)
                if asset is None:
                    return self.reply(404, {"error": "La ficha no existe en manifest.json."})
                if review(asset) != payload["previous"]:
                    return self.reply(409, {"error": "La revisión cambió. Recargá el catálogo antes de volver a guardar."})
                for key, fields in next_review.items():
                    asset[key] = {**asset.get(key, {}), **fields}
                if not replace_manifest(target, original, manifest):
                    return self.reply(409, {"error": "El manifiesto cambió durante el guardado. Volvé a intentar."})
                try:
                    write_snapshot(self.server.directory, manifest)
                except OSError as exc:
                    self.log_error("El manifiesto se guardó, pero no se pudo refrescar la copia local: %s", exc)
        except (OSError, ValueError, KeyError, TypeError):
            return self.reply(500, {"error": "No se pudo actualizar manifest.json. Revisá el archivo y sus permisos."})
        return self.reply(200, next_review)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open-browser", action="store_true")
    args = parser.parse_args()
    directory = ROOT / "Catalogo"
    write_snapshot(directory, json.loads((directory / "manifest.json").read_text(encoding="utf-8-sig")))
    try:
        server = CatalogServer(args.port)
    except OSError:
        if not args.open_browser:
            raise
        origin = f"http://127.0.0.1:{args.port}"
        try:
            with urlopen(f"{origin}/api/catalogo", timeout=1) as response:
                running_catalog = json.load(response).get("catalogId")
        except (OSError, ValueError, AttributeError):
            running_catalog = None
        if running_catalog == catalog_id(directory):
            webbrowser.open(f"{origin}/index.html")
            return
        server = CatalogServer(0)
    with server:
        url = f"http://127.0.0.1:{server.server_port}/index.html"
        print(f"Catálogo editable: {url}  (Ctrl+C para cerrar)", flush=True)
        if args.open_browser:
            Timer(0.2, webbrowser.open, args=(url,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
