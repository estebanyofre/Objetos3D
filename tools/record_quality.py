"""Registra en el manifiesto la revisión de calidad AAA del paso 9 y regenera ESTADO.md e index.html.

Uso: python -I tools/record_quality.py <evidencia.json>
Revisión propia con los criterios de Catalogo/registro/CRITERIOS-AAA.md (T1–T7 técnicos, V1–V4 visuales).
U1 y U2 (Unity) se registran aparte y son condición para el estado aprobado, no para el resultado de calidad.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog

DATE = "2026-11-06"  # revisión del paso 11 (rehechos) en la misma fecha
REVIEW = "técnica y visual en Blender + importación validada en URP y HDRP (U1); falta recorrido jugable (U2)"
PASS = "AAA en Blender"
FAIL = "Alta, por debajo de AAA"
VERDICTS = {
    "city-001": (True, "Roble 4K con relieve de barniz, bastidor y tableros, tres bisagras, manija y bocallave. Medidas de hoja 0,90 × 2,10 m."),
    "city-017": (True, "Aluminio lacado con desgaste leve, burletes de caucho, rieles, vidrio físico."),
    "city-029": (True, "Vivos de tapicería que siguen el contorno real de asiento, respaldo, apoyabrazos y bastidor; tela con trama, patas cónicas."),
    "city-041": (True, "Tablero de roble con veta real, fajas, patas cónicas de nogal y regatones."),
    "city-042": (True, "Silla de nogal y roble con asiento tapizado; construcción de travesaños creíble."),
    "city-064": (True, "Acolchado que cae por costados, pies y esquinas, con arrugas; sábana doblada; almohadas con forma real; madera con relieve de barniz."),
    "city-066": (True, "Roble claro con veta vertical, tiradores con separadores, bisagras de cazoleta y barral."),
    "city-067": (True, "Frentes con veta distinta por cajón, guías telescópicas y tiradores reales."),
    "city-176": (True, "Chapa esmaltada con texto en relieve, poste galvanizado y abrazaderas con tuercas."),
    "city-177": (True, "Luminaria LED vial con aletas de disipación, módulo de 40 lentes, vidrio templado y fotocélula; brazo curvado; base con registro y anclajes."),
    "city-273": (True, "Listones de madera exterior, vidrio laminado con fijaciones puntuales, columnas con desgaste."),
    "city-297": (True, "Exhibidor de 24 revistas con tapas impresas y pilas de diarios con portada (atlas propio de 2048 px); paneles con desgaste."),
    "city-298": (True, "Plantas fotoescaneadas a tamaño real en baldes galvanizados abiertos con tierra; madera exterior."),
    "city-474": (True, "Cadenas de eslabones reales, asientos de caucho, caño pintado con suciedad y rayones, anclajes."),
    "city-477": (True, "Pasamanos de caño curvado con radio real, bancos de tres listones atornillados sobre bastidor tubular, piso galvanizado."),
    "city-481": (True, "Tablas de roble 4K de largo variable con juntas desfasadas y veta propia por tabla; losa de hormigón 4K."),
    "city-482": (True, "Revoque 4K con relieve fino y zócalo de roble con moldura."),
    "city-483": (True, "Losa de hormigón 4K, terminación de revoque inferior, babeta y gotero galvanizados."),
    "city-484": (True, "Revoque 4K, vano de 1,00 × 2,25 m que encaja la puerta, zócalo de roble."),
    "city-485": (True, "Revoque 4K con vano de 1,50 × 1,25 m a 0,875 m del piso; zócalo de roble."),
    "city-486": (True, "Peldaños de hormigón 4K de 18 × 28 cm, narices antideslizantes y baranda a 0,90 m."),
}


def main():
    path = catalog.CATALOG / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    evidence = []
    for asset in manifest["assets"]:
        if asset["id"] not in VERDICTS:
            continue
        ok, notes = VERDICTS[asset["id"]]
        asset["quality"] = {"level": PASS if ok else FAIL, "reviewed": True, "review": REVIEW, "date": DATE,
                            "result": "Pasa" if ok else "No pasa", "notes": notes,
                            "evidence": [f"registro/evidencias/paso-07-revision/{asset['id']}-general.png",
                                         f"registro/evidencias/paso-07-revision/{asset['id']}-cerca.png"]}
        # U1: validación automática en Unity 6000.6.7f1, 0 problemas en ambos pipelines (paso 10).
        asset["urp"] = asset["hdrp"] = "importado y validado (U1); falta recorrido jugable"
        evidence.append({"id": asset["id"], "name": asset["name"], **asset["quality"]})
    catalog.save(manifest)
    Path(sys.argv[1]).write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    print(sum(e["result"] == "Pasa" for e in evidence), "pasan de", len(evidence))


if __name__ == "__main__":
    main()
