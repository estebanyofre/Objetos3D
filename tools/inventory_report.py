"""Corte del inventario verificado: cruza manifest.json con los archivos de cada objeto y los prefabs de Unity.

Uso: python -I tools/inventory_report.py  → imprime en Markdown la tabla por categoría, las brechas por ID y las
fichas con revisión humana abierta, para actualizar Catalogo/registro/INVENTARIO-VERIFICADO.md.
"""
import hashlib
import json
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "Catalogo"


def ranges(ids):
    nums = sorted(int(i.split("-")[1]) for i in ids)
    out, start = [], None
    for k, n in enumerate(nums):
        if start is None:
            start = n
        if k + 1 == len(nums) or nums[k + 1] != n + 1:
            out.append(f"{start:03d}" if start == n else f"{start:03d}–{n:03d}")
            start = None
    return ", ".join(out) if out else "ninguno"


def exists(rel):
    return bool(rel) and (CATALOG / rel).is_file() and (CATALOG / rel).stat().st_size > 0


def main():
    raw = (CATALOG / "manifest.json").read_bytes()
    assets = json.loads(raw.decode("utf-8-sig"))["assets"]
    prefabs = {p: {f.stem for f in (ROOT / "unity" / p / "Assets/City/Generated/Prefabs").glob("city-*.prefab")} for p in ("HDRP", "URP")}
    cats = OrderedDict()
    for a in assets:
        cats.setdefault(a["category"], []).append(a)
    built = lambda a: all(exists(a.get(k)) for k in ("blend", "fbx", "thumbnail"))
    rows, total = [], [0] * 6
    for cat, items in sorted(cats.items()):
        b = [a for a in items if built(a)]
        cells = [len(items), len(b), sum(exists(a.get("web")) for a in b), len(items) - len(b),
                 sum(a["id"] in prefabs["HDRP"] for a in b), sum(a["id"] in prefabs["URP"] for a in b)]
        total = [t + c for t, c in zip(total, cells)]
        rows.append(f"| {cat} | " + " | ".join(str(c) for c in cells) + f" | {ranges([a['id'] for a in b])} |")
    print(f"SHA-256 del manifiesto en este corte: `{hashlib.sha256(raw).hexdigest()}`.\n")
    print("| Categoría | Fichas | Construidos | Con GLB | Pendientes | Prefab HDRP | Prefab URP | IDs construidos |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    print("\n".join(rows))
    print("| **Total** | " + " | ".join(f"**{t}**" for t in total) + " | |\n")
    b = [a for a in assets if built(a)]
    gaps = {
        "Construidos sin GLB": [a["id"] for a in b if not exists(a.get("web"))],
        "Construidos sin prefab HDRP": [a["id"] for a in b if a["id"] not in prefabs["HDRP"]],
        "Construidos sin prefab URP": [a["id"] for a in b if a["id"] not in prefabs["URP"]],
        "FBX en fichas pendientes": [a["id"] for a in assets if a["status"] != "exportado" and exists(f"assets/{a['id']}/model.fbx")],
    }
    for k, v in gaps.items():
        print(f"- **{k} ({len(v)}).** {ranges(v)}.")
    print()
    from collections import Counter
    print("Calidad:", dict(Counter(a.get("quality", {}).get("result") for a in b)))
    print("Revisión humana:", dict(Counter(a.get("humanReview", {}).get("status", "pendiente") for a in assets)))
    for a in assets:
        hr = a.get("humanReview", {})
        if hr.get("status") in ("requiere_revision", "corregido"):
            print(f"| {a['id']} | {a['name']} | {hr['status']} |")


if __name__ == "__main__":
    main()
