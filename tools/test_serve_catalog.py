from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import catalog
from serve_catalog import CatalogServer, review


class CatalogReviewTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.path = self.directory / "manifest.json"
        self.initial = {"schemaVersion": 1, "assets": [
            {"id": "city-001", "name": "Puerta", "status": "exportado", "quality": {"result": "Pasa"}},
            {"id": "city-002", "name": "Picaporte", "status": "pendiente"},
        ]}
        self.path.write_text(json.dumps(self.initial), encoding="utf-8")
        server = CatalogServer(0, self.directory, self.directory / "unity")
        self.addCleanup(server.server_close)
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}"
        self.route = "/api/revisiones/city-001"
        self.previous = review(self.initial["assets"][0])
        self.next = {"approvals": {"aaa": "aprobado", "realism": "rechazado"},
                     "humanReview": {"status": "requiere_revision", "comment": "La veta se repite en el marco."}}

    def request(self, path, payload=None, origin=None, host=None):
        headers = {"Origin": origin or self.base, "Content-Type": "application/json"}
        if host:
            headers["Host"] = host
        body = json.dumps(payload).encode() if payload is not None else None
        request = Request(self.base + path, body, headers, method="PATCH" if body else "GET")
        try:
            with urlopen(request, timeout=5) as response:
                return response.status, json.load(response)
        except HTTPError as response:
            with response:
                return response.code, json.load(response)

    def test_guardar_y_recargar_solo_la_ficha_elegida(self):
        self.assertEqual(self.request("/manifest.json"), (200, self.initial))
        self.assertEqual(self.request(self.route, {"previous": self.previous, "next": self.next}), (200, self.next))
        expected = deepcopy(self.initial)
        expected["assets"][0].update(self.next)
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), expected)
        self.assertEqual(self.request("/manifest.json"), (200, expected))
        snapshot = (self.directory / "catalogo-local.js").read_text(encoding="utf-8")
        self.assertEqual(json.loads(snapshot.removeprefix("document.currentScript.catalogData = ").removesuffix(";\n")), expected)

    def test_comentario_obligatorio_origen_local_y_cambios_concurrentes(self):
        payload = {"previous": self.previous, "next": self.next}
        self.assertEqual(self.request("/manifest.json", host="otro-host.local")[0], 403)
        self.assertEqual(self.request(self.route, payload, origin="https://otra-pagina.example")[0], 403)
        invalid = deepcopy(payload)
        invalid["next"]["humanReview"]["comment"] = "  "
        self.assertEqual(self.request(self.route, invalid)[0], 400)
        self.assertEqual(self.request("/manifest.json")[1], self.initial)
        self.assertEqual(self.request(self.route, payload)[0], 200)
        self.assertEqual(self.request(self.route, payload)[0], 409)

    def test_estado_corregido_conserva_el_detalle_de_la_correccion(self):
        manifest = deepcopy(self.initial)
        correction = {"date": "2026-11-08", "step": 28, "summary": "Manija hacia las bisagras.", "previousStatus": "requiere_revision"}
        manifest["assets"][0]["humanReview"] = {"status": "corregido", "comment": "Manija girada.", "correction": correction}
        self.path.write_text(json.dumps(manifest), encoding="utf-8")
        previous = review(manifest["assets"][0])
        self.assertEqual(previous["humanReview"]["status"], "corregido")
        checked = deepcopy(previous)
        checked["humanReview"] = {"status": "sin_observaciones", "comment": "Manija girada."}
        self.assertEqual(self.request(self.route, {"previous": previous, "next": checked})[0], 200)
        saved = json.loads(self.path.read_text(encoding="utf-8"))["assets"][0]["humanReview"]
        self.assertEqual(saved["status"], "sin_observaciones")
        self.assertEqual(saved["correction"], correction)

    def test_regenerar_inventario_preserva_revision_manual_y_html(self):
        self.assertEqual(self.request(self.route, {"previous": self.previous, "next": self.next})[0], 200)
        html = self.directory / "index.html"
        html.write_text("<main>Catálogo dinámico</main>", encoding="utf-8")
        before = html.read_bytes()
        old_catalog = catalog.CATALOG
        self.addCleanup(setattr, catalog, "CATALOG", old_catalog)
        catalog.CATALOG = self.directory
        self.initial["assets"][0]["description"] = "Modelo regenerado"
        catalog.save(self.initial)
        saved = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(review(saved["assets"][0]), self.next)
        self.assertEqual(saved["assets"][0]["description"], "Modelo regenerado")
        self.assertEqual(html.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
