"""Asigna etiquetas múltiples a las fichas del catálogo.

Conserva la categoría principal de cada asset (que usan las herramientas de
Unity) y agrega el campo "tags" con un vocabulario cerrado. La asignación
combina etiquetas base según la familia y palabras clave del nombre, y es
determinista: correr el script de nuevo produce el mismo resultado.

Uso:
    python -I tools/classify_assets.py --dry-run   # solo muestra el resumen
    python -I tools/classify_assets.py             # escribe manifest.json
"""

import argparse
import json
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prepare_catalog import write_snapshot, write_text
import vegetation_specs
import environment_specs

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "Catalogo"
MANIFEST = CATALOG / "manifest.json"

# Vocabulario cerrado; el orden define cómo se listan las etiquetas en cada ficha.
TAG_ORDER = [
    "Casa", "Barrio", "Edificio", "Ciudad", "Comercio", "Interiores",
    "Parque", "Plaza", "Calle", "Avenida", "Puertas", "Ventanas",
    "Ventanales", "Plantas", "Vegetación", "Jardinería", "Bancos", "Mobiliario urbano",
    "Iluminación", "Señalización", "Residuos", "Vehículos",
    "Juegos infantiles", "Modular", "Ambientación", "Suciedad",
]

# Etiquetas de contexto que recibe cada asset según su familia actual.
BASE_BY_CATEGORY = {
    "Casa": ["Casa"],
    "Barrio": ["Barrio"],
    "Edificio": ["Edificio"],
    "Ciudad": ["Ciudad"],
    "Avenida": ["Avenida", "Calle"],
    "Parque": ["Parque"],
    "Arquitectura modular": ["Modular"],
    "Comercio": ["Comercio", "Interiores"],
    "Interiores públicos": ["Interiores"],
    "Mobiliario urbano": ["Mobiliario urbano"],
    "Puertas": ["Puertas"],
    "Ventanas": ["Ventanas"],
    "Ventanales": ["Ventanales", "Ventanas"],
}

# Palabras clave sobre el nombre (sin acentos ni mayúsculas) que agregan etiquetas.
KEYWORD_RULES = [
    ("Puertas", ["puerta", "porton"]),
    ("Ventanas", ["ventana", "mosquitero", "tragaluz", "lucernario"]),
    ("Plantas", ["arbol", "arbusto", "planta", "flor", "maceta", "maceton",
                 "jardinera", "nenufar", "rosaleda", "rocalla", "ligustrina",
                 "botanic", "cantero", "jardin vertical"]),
    ("Jardinería", ["manguera", "aspersor", "regadera", "cortacesped", "rastrillo",
                    "azada", "podar", "sopladora", "carretilla", "compostera",
                    "riego", "fertilizante", "herramienta", "jardineria"]),
    ("Bancos", ["banco"]),
    ("Iluminación", ["lampara", "luminari", "alumbrado", "iluminacion", "baliza",
                     "guirnalda", "reflector", "aplique", "luz", "luces"]),
    ("Señalización", ["cartel", "senal", "totem", "placa", "plano", "mapa",
                      "nomenclador", "informativo", "informacion", "publicitari"]),
    ("Residuos", ["contenedor", "basura", "residuo", "papelera", "cesto", "compostera"]),
    ("Vehículos", ["automovil", "camion", "autobus", "colectivo", "taxi", "patrullero",
                   "ambulancia", "autobomba", "grua", "excavadora", "retroexcavadora",
                   "apisonadora", "tranvia", "locomotora", "vagon", "furgoneta",
                   "remolque", "motocicleta", "bicicleta", "patinete", "monopatin",
                   "triciclo", "food truck"]),
    ("Juegos infantiles", ["columpio", "tobogan", "subibaja", "calesita", "trepador",
                           "arenero", "tirolesa", "casita"]),
    ("Plaza", ["plaza", "monument", "estatua", "obelisco"]),
    ("Calle", ["calle", "calzada", "carril", "ciclovia", "ciclist", "vereda", "cordon",
               "cuneta", "cruce", "senda", "baden", "bolardo", "semafor", "alcantarilla",
               "guardarrail", "pavimento", "peatonal", "parquimetro", "subte", "parada",
               "vehicular", "tormenta", "reductor", "jersey", "isleta", "vial"]),
    ("Interiores", ["interior"]),
    ("Casa", ["casa"]),
]

# Si el nombre contiene estos términos, la etiqueta se descarta (falsos positivos).
EXCEPTIONS = {
    "Bancos": ["bateria", "abdominales"],
    "Jardinería": ["incendios"],
    "Señalización": ["placard"],
    "Vehículos": ["carril", "informacion", "fija", "estacion de", "soporte",
                  "contador", "catenaria", "riel", "parada", "terminal"],
}


def fold(text):
    """Minúsculas sin acentos, igual que el buscador del catálogo web."""
    decomposed = unicodedata.normalize("NFD", text.casefold())
    return unicodedata.normalize("NFC", "".join(c for c in decomposed if unicodedata.category(c) != "Mn"))


def tags_for(asset):
    suffix = asset.get("id", "").removeprefix("city-")
    if suffix.isdecimal() and int(suffix) in environment_specs.SPECS:
        return environment_specs.tags(int(suffix))
    if suffix.isdecimal() and int(suffix) in vegetation_specs.SPECS:
        return vegetation_specs.tags(int(suffix))
    name = fold(asset["name"])
    tags = list(BASE_BY_CATEGORY.get(asset.get("category", ""), []))
    for tag, stems in KEYWORD_RULES:
        if tag in tags:
            continue
        if not any(stem in name for stem in stems):
            continue
        if any(block in name for block in EXCEPTIONS.get(tag, [])):
            continue
        tags.append(tag)
    unique = set(tags)
    return [tag for tag in TAG_ORDER if tag in unique]


def classify(manifest):
    for asset in manifest["assets"]:
        asset["tags"] = tags_for(asset)
    return sum(bool(asset["tags"]) for asset in manifest["assets"])


def summary(manifest):
    counts = {}
    for asset in manifest["assets"]:
        for tag in asset["tags"]:
            counts[tag] = counts.get(tag, 0) + 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def write_manifest(path, manifest):
    # Conserva el fin de línea del archivo original para no reescribir todo el diff.
    newline = "\r\n" if b"\r\n" in path.read_bytes() else "\n"
    text = json.dumps(manifest, ensure_ascii=False, indent=2).replace("\n", newline) + newline
    write_text(path, text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="Muestra el resumen de etiquetas sin escribir manifest.json")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    tagged = classify(manifest)
    total = len(manifest["assets"])
    print(f"Etiquetadas: {tagged}/{total} fichas")
    for tag, count in summary(manifest):
        print(f"  {tag}: {count}")
    missing = [asset["id"] for asset in manifest["assets"] if not asset["tags"]]
    if missing:
        print(f"Sin etiquetas: {', '.join(missing)}")
    if args.dry_run:
        print("Simulación: no se escribió ningún archivo.")
        return
    write_manifest(MANIFEST, manifest)
    write_snapshot(CATALOG, manifest)
    print("manifest.json y catálogo local actualizados.")


if __name__ == "__main__":
    main()
