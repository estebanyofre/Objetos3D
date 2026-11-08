"""Actualiza los campos "urp" y "hdrp" del manifiesto con la validación U1 de Unity (paso 27).

Uso: python -I tools/record_engine_status.py <validacion-URP.json> <paso URP> <validacion-HDRP.json> <paso HDRP> <evidencia.json>
Cada validación es la que escribe CityCatalogValidation (prefab, materiales sin mapas, medidas, "correcto").
Un asset queda "importado y validado (U1, paso N)" solo si su prefab figura como correcto y el FBX no se
reconstruyó después (catalog.build vuelve a poner "pendiente de reimportar"); "con problemas" si falló;
los que no figuran no cambian. La validación U1 no es el recorrido jugable U2.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {p["prefab"]: p for p in data["prefabs"]}


def main():
    urp_file, urp_step, hdrp_file, hdrp_step, evidence = sys.argv[1:6]
    import catalog
    path = catalog.CATALOG / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for field, file, step in (("urp", urp_file, urp_step), ("hdrp", hdrp_file, hdrp_step)):
        prefabs = load(file)
        mtime = Path(file).stat().st_mtime
        for asset in manifest["assets"]:
            p = prefabs.get(asset["id"])
            if p is None or asset["status"] != "exportado":
                continue
            fbx = catalog.CATALOG / asset["fbx"]
            if fbx.exists() and fbx.stat().st_mtime > mtime:
                continue  # reconstruido después de la validación: sigue pendiente de reimportar
            if p.get("correcto"):
                value = f"importado y validado (U1, paso {step}); falta recorrido jugable"
            else:
                value = f"importado con problemas (U1, paso {step}): materiales sin mapas {p.get('materialesSinMapas')}"
            if asset[field] != value:
                rows.append({"id": asset["id"], "campo": field, "antes": asset[field], "despues": value})
                asset[field] = value
    catalog.save(manifest)
    Path(evidence).write_text(json.dumps({"cambios": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Campos actualizados:", len(rows))


if __name__ == "__main__":
    main()
