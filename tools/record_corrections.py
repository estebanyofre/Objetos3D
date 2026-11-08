"""Marca como "corregido" la revisión humana de las fichas cuyas observaciones atendió la producción.

Uso: python -I tools/record_corrections.py <evidencia.json>
Pedido del usuario (2026-11-08): usar el mismo campo humanReview.status con un estado nuevo, "corregido", para
volver a revisarlas. El comentario del usuario queda intacto; lo que se corrigió va en humanReview.correction.
Solo cambia las fichas que siguen en "requiere_revision" (si el usuario ya las revisó de nuevo, no se tocan).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog

DATE, STEP = "2026-11-08", 31
FIXES = {
    "city-022": "Las grapas de amure se soldaron al dorso del marco y entran al muro.",
    "city-094": "La plataforma quedó estacionada al pie de la escalera (antes la atravesaba); el riel baja en horizontal y las barras de seguridad pivotan desde el carro.",
    "city-098": "Manguera chata continua plegada en serpentina, conectada a una válvula angular con alimentación desde arriba; la lanza cuelga de su gancho.",
    "city-110": "El bastidor tiene parantes; las barras de cobre apoyan en aisladores sobre travesaños y el cartel cuelga del bastidor.",
    "city-139": "Rediseñada como compactadora vertical (enfardadora): cabezal de prensa con cilindro, puerta de carga con mirilla, puerta de expulsión con trabas, tablero y grupo hidráulico.",
    "city-140": "La bolsa de residuos entra por un aro abierto con el borde doblado; ya no atraviesa el bastidor.",
    "city-141": "Se quitó el cable naranja.",
    "city-204": "Boca en arco con portal de barro y la puerta de chapa colocada en la boca; chimenea con collarín y sombrerete.",
    "city-231": "El alféizar era una losa a media altura; ahora es un marco perimetral sobre el antepecho.",
    "city-422": "Los pasamanos de los tres tramos tienen parantes que los apoyan en las zancas.",
    "city-423": "La horquilla se une a la rótula con un travesaño y sostiene el cuerpo con pernos; ya no flota.",
    "city-169": "La malla usa la opacidad real de Poly Haven (wire_alpha): lo que se veía negro ahora es transparente.",
    "city-173": "La puerta abre hacia afuera (giraba hacia adentro del muro), está cerrada en reposo y tiene animación de apertura y cierre.",
    "city-429": "Ladrillos de borde macizos de terracota (la textura de pared ponía varios ladrillos en cada pieza).",
    "city-441": "Las cañas quedan dentro del compartimiento y los ladrillos huecos apoyan en el estante.",
    "city-522": "La tapa apoya en el cuerpo y baja hacia el orador, con el tope de papel de ese lado; el micrófono sale del lado alto y apunta al orador.",
    "city-542": "La palanca de la manija apunta hacia las bisagras (estaba girada 180°).",
    "city-544": "Manijas hacia las bisagras en las dos hojas; el visor 3D anima las dos hojas juntas.",
    "city-545": "Manijas hacia las bisagras en las dos hojas; el visor 3D anima las dos hojas juntas.",
    "city-548": "La palanca de la manija apunta hacia las bisagras (estaba girada 180°).",
    # Paso 31.
    "city-122": "El zócalo de hormigón es un brocal hueco de 10 cm alrededor del vano; el marco de aluminio también es un aro.",
    "city-384": "La calzada tiene el hueco del marco y debajo hay una cámara de hormigón: la rejilla ya no queda superpuesta al asfalto.",
    "city-385": "La boca del cordón está abierta hacia una cámara hueca bajo la vereda (antes era un bloque negro superpuesto); la rejilla de la cuneta va en su vano, 2 mm bajo el borde, sin caras coplanares que titilen.",
}


def main():
    # catalog.save conserva a propósito la revisión humana del disco (para que los generadores no la pisen), así que
    # acá se escribe como el servidor del catálogo: lectura, cambio y reemplazo atómico si el archivo no cambió.
    from serve_catalog import replace_manifest
    from prepare_catalog import write_snapshot
    path = catalog.CATALOG / "manifest.json"
    for attempt in range(5):
        original = path.read_bytes()
        manifest = json.loads(original.decode("utf-8-sig"))
        rows = mark(manifest)
        if replace_manifest(path, original, manifest):
            break
    else:
        raise RuntimeError("manifest.json cambió durante el guardado; volver a intentar.")
    write_snapshot(catalog.CATALOG, manifest)
    Path(sys.argv[1]).write_text(json.dumps({"fichas": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Fichas marcadas como corregidas:", len(rows))


def mark(manifest):
    rows = []
    for asset in manifest["assets"]:
        fix = FIXES.get(asset["id"])
        review = asset.setdefault("humanReview", {"status": "pendiente", "comment": ""})
        if not fix or review.get("status") != "requiere_revision":
            continue
        review["status"] = "corregido"
        review["correction"] = {"date": DATE, "step": STEP, "summary": fix, "previousStatus": "requiere_revision"}
        rows.append({"id": asset["id"], "observacion": review.get("comment", ""), "correccion": fix})
    return rows


if __name__ == "__main__":
    main()
