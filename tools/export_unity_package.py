"""Exporta el catálogo importado en Unity como paquete UPM instalable (paso 41).

Uso: python tools/export_unity_package.py URP|HDRP [--out dist/upm] [--version 1.0.0]

Copia desde unity/<pipeline>/Assets/City/Generated el contenido que usan los prefabs (con sus .meta, para conservar
los GUID y por lo tanto las referencias), el código de juego (Runtime) con su ensamblado, la ventana de biblioteca
(unity/Shared/Package/Editor), el constructor de casas (Editor/Casas, desde unity/Shared/Assets/City/Editor) y la sala
de exhibición como ejemplo opcional. Antes de escribir comprueba que ningún
GUID referenciado apunte fuera del paquete, salvo los recursos internos de Unity y del pipeline.

Resultado: <out>/com.objetos3d.ciudad.<pipeline>/ con package.json. Se instala desde Package Manager con
"Add package from disk" (o "file:" en Packages/manifest.json). No instalarlo en los proyectos de origen
(unity/URP y unity/HDRP): tienen los mismos GUID en Assets/City/Generated.
"""
import argparse
import json
import re
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUID = re.compile(rb"guid: ([0-9a-f]{32})")
YAML = {".prefab", ".mat", ".controller", ".unity", ".asset", ".anim", ".overrideController"}
CONTENT = ["Prefabs", "Models", "Materials", "textures", "Controllers", "Thumbnails"]
NAMESPACE = uuid.UUID("6b1f3c2e-5a4d-4e7b-9c1a-0d2f3e4a5b6c")
# Herramientas internas del constructor que no viajan en el paquete (capturas de evidencia del registro).
HOUSE_SKIP = {"HouseJointCapture.cs"}
ASMDEF_META = "AssemblyDefinitionImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
SCRIPT_META = ("MonoImporter:\n  externalObjects: {}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n"
               "  icon: {instanceID: 0}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
PIPELINES = {
    "URP": dict(package="com.unity.render-pipelines.universal", version="17.6.0", label="URP (Universal Render Pipeline)"),
    "HDRP": dict(package="com.unity.render-pipelines.high-definition", version="17.6.0", label="HDRP (High Definition Render Pipeline)"),
}


def stable_guid(name):
    return uuid.uuid5(NAMESPACE, name).hex


def write_meta(path, guid, folder=False, extra=""):
    if folder:
        body = f"fileFormatVersion: 2\nguid: {guid}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
    else:
        body = f"fileFormatVersion: 2\nguid: {guid}\n{extra}"
    Path(str(path) + ".meta").write_text(body, encoding="utf-8", newline="\n")


def copy_tree(src, dst):
    shutil.copytree(src, dst, dirs_exist_ok=True)
    meta = Path(str(src) + ".meta")
    if meta.exists():
        shutil.copy2(meta, Path(str(dst) + ".meta"))


def guids_of(folder):
    """GUID declarados por los .meta de una carpeta."""
    out = {}
    for meta in folder.rglob("*.meta"):
        m = GUID.search(meta.read_bytes())
        if m:
            out[m.group(1).decode()] = meta
    return out


def references(folder):
    refs = {}
    for path in folder.rglob("*"):
        if path.suffix in YAML and path.is_file():
            for g in set(GUID.findall(path.read_bytes())):
                refs.setdefault(g.decode(), path)
    return refs


def package_guids(project, package):
    """GUID de los .meta de un paquete del proyecto (shaders y recursos del pipeline)."""
    cache = project / "Library" / "PackageCache"
    out = set()
    for d in cache.glob(package + "@*"):
        out |= set(guids_of(d))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pipeline", choices=sorted(PIPELINES))
    ap.add_argument("--out", default=str(ROOT / "dist" / "upm"))
    ap.add_argument("--version", default="1.3.0")
    a = ap.parse_args()
    info = PIPELINES[a.pipeline]
    project = ROOT / "unity" / a.pipeline
    src = project / "Assets" / "City"
    name = f"com.objetos3d.ciudad.{a.pipeline.lower()}"
    dst = Path(a.out) / name
    ignore = ROOT / "dist" / ".gitignore"
    if Path(a.out).resolve().is_relative_to(ROOT / "dist") and not ignore.exists():
        ignore.parent.mkdir(parents=True, exist_ok=True)
        ignore.write_text("# Paquetes exportados (tools/export_unity_package.py): binarios regenerables, fuera de git.\n*\n", encoding="utf-8")
    if dst.exists():
        shutil.rmtree(dst)
    (dst / "Content").mkdir(parents=True)

    # Contenido con sus .meta (los GUID no cambian: las referencias de los prefabs siguen valiendo).
    for folder in CONTENT:
        copy_tree(src / "Generated" / folder, dst / "Content" / folder)
    for f in ("manifest.json", "manifest.json.meta"):
        shutil.copy2(src / "Generated" / f, dst / "Content" / f)
    sample = dst / "Samples~" / "SalaExhibicion"
    sample.mkdir(parents=True)
    # SalaCielo.asset: volumen con cielo degradado de la sala en HDRP (sin él el cromo refleja negro).
    for f in ("SalaExhibicion.unity", "SalaExhibicion.unity.meta", "SalaCielo.asset", "SalaCielo.asset.meta"):
        if (src / "Generated" / f).exists():
            shutil.copy2(src / "Generated" / f, sample / f)
    copy_tree(src / "Generated" / "Labels", sample / "Labels")

    # Código de juego con sus .meta originales (los prefabs referencian esos GUID) y ensamblado propio.
    (dst / "Runtime").mkdir()
    for f in sorted((src / "Runtime").glob("*.cs")):
        shutil.copy2(f, dst / "Runtime" / f.name)
        shutil.copy2(Path(str(f) + ".meta"), dst / "Runtime" / (f.name + ".meta"))
    asm = {"name": "CityCatalog.Runtime", "rootNamespace": "CityCatalog", "references": [], "autoReferenced": True}
    (dst / "Runtime" / "CityCatalog.Runtime.asmdef").write_text(json.dumps(asm, indent=4), encoding="utf-8")
    write_meta(dst / "Runtime" / "CityCatalog.Runtime.asmdef", stable_guid(name + "/runtime.asmdef"), extra="AssemblyDefinitionImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")

    # Ventana de biblioteca y comprobación (solo editor).
    (dst / "Editor").mkdir()
    for f in sorted((ROOT / "unity" / "Shared" / "Package" / "Editor").glob("*.cs")):
        shutil.copy2(f, dst / "Editor" / f.name)
        write_meta(dst / "Editor" / f.name, stable_guid(name + "/editor/" + f.name), extra="MonoImporter:\n  externalObjects: {}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {instanceID: 0}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    asm = {"name": "CityCatalog.Library.Editor", "rootNamespace": "CityCatalog.Library.Editor", "references": ["CityCatalog.Runtime"], "includePlatforms": ["Editor"], "autoReferenced": False}
    (dst / "Editor" / "CityCatalog.Library.Editor.asmdef").write_text(json.dumps(asm, indent=4), encoding="utf-8")
    write_meta(dst / "Editor" / "CityCatalog.Library.Editor.asmdef", stable_guid(name + "/editor.asmdef"), extra="AssemblyDefinitionImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")

    # Constructor de casas: el mismo código de los proyectos de origen. HousePaths detecta que corre dentro de un
    # paquete, lee el catálogo de Content y publica las casas en Assets/Ciudad/Casas del proyecto.
    houses = dst / "Editor" / "Casas"
    houses.mkdir()
    shared = ROOT / "unity" / "Shared" / "Assets" / "City" / "Editor"
    for f in sorted(shared.glob("House*.cs")) + [shared / "CasaVacia.unity"]:
        if f.name in HOUSE_SKIP:
            continue
        shutil.copy2(f, houses / f.name)
        original = src / "Editor" / (f.name + ".meta")
        if original.exists():
            shutil.copy2(original, houses / (f.name + ".meta"))
        else:
            write_meta(houses / f.name, stable_guid(name + "/casas/" + f.name), extra=SCRIPT_META)
    asm = {"name": "CityCatalog.Houses.Editor", "rootNamespace": "CityCatalog.Editor", "references": ["CityCatalog.Runtime"], "includePlatforms": ["Editor"], "autoReferenced": False}
    (houses / "CityCatalog.Houses.Editor.asmdef").write_text(json.dumps(asm, indent=4), encoding="utf-8")
    write_meta(houses / "CityCatalog.Houses.Editor.asmdef", stable_guid(name + "/casas.asmdef"), extra=ASMDEF_META)

    # Comprobación de referencias: todo GUID usado debe estar en el paquete, en el pipeline o ser interno de Unity.
    own = guids_of(dst)
    pipeline = package_guids(project, info["package"]) | package_guids(project, "com.unity.render-pipelines.core")
    builtin = {"0000000000000000e000000000000000", "0000000000000000f000000000000000", "0000000000000000d000000000000000"}
    missing = {}
    for g, where in references(dst).items():
        if g in own or g in pipeline or g in builtin:
            continue
        missing.setdefault(g, str(where.relative_to(dst)))
    if missing:
        print("REFERENCIAS FUERA DEL PAQUETE:", len(missing))
        for g, w in list(missing.items())[:20]:
            print(" ", g, "en", w)
        raise SystemExit(1)

    # Metadatos del paquete.
    count = len(list((dst / "Content" / "Prefabs").glob("*.prefab")))
    package = {
        "name": name,
        "version": a.version,
        "displayName": f"Ciudad · objetos 3D ({a.pipeline})",
        "description": f"Biblioteca de {count} objetos urbanos y domésticos a escala real para {info['label']}: prefabs con LOD0–LOD2, "
                       "colisiones, masas y animaciones de apertura, materiales PBR y miniaturas. Ventana Ciudad > Biblioteca de objetos "
                       "para buscar y colocar, y constructor de casas (Ciudad > Constructor de casas y modo construcción en la escena). Texturas CC0 (ambientCG, Poly Haven) y modelado propio.",
        "unity": "6000.0",
        "keywords": ["city", "ciudad", "props", "urban", "pbr", a.pipeline.lower()],
        "author": {"name": "Objetos3D"},
        "dependencies": {info["package"]: info["version"], "com.unity.modules.animation": "1.0.0", "com.unity.modules.physics": "1.0.0"},
        "samples": [{"displayName": "Sala de exhibición", "description": "Todos los prefabs por categoría, a escala real, con carteles de ID, nombre y medidas.", "path": "Samples~/SalaExhibicion"}],
    }
    (dst / "package.json").write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
    write_meta(dst / "package.json", stable_guid(name + "/package.json"), extra="PackageManifestImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    readme = f"""# {package['displayName']}

{package['description']}

## Instalación

1. Abrí un proyecto de Unity 6 con {info['label']} configurado.
2. **Window > Package Manager > + > Add package from disk…** y elegí `package.json` de esta carpeta. También se puede agregar a `Packages/manifest.json`: `"{name}": "file:<ruta>/{name}"`.
3. Abrí **Ciudad > Biblioteca de objetos**. Clic selecciona el prefab, doble clic lo coloca en la escena y también se puede arrastrar.
4. Opcional: en el Package Manager, pestaña *Samples*, importá **Sala de exhibición**.

## Constructor de casas

- **Ciudad > Constructor de casas** abre el plano por ambientes sobre una grilla de 4 m.
- **Ciudad > Modo construcción en la escena** edita la casa en la Scene view, al estilo del modo construcción de los Sims:
  - herramientas con atajos de letra: ambiente (P), muro (B), abertura (H), escalera (K), mano (M), mazo, pintura (R), muebles y cuentagotas (I);
  - flechas en los lados del ambiente para agrandarlo o achicarlo, giro de 90°, Ctrl con muro para borrar, pintura arrastrando;
  - cámara con WASD, Q/E y Z/X, vista cenital (T), grilla (G) y plantas con RePág/AvPág.
- **Publicar casa** guarda `Casa.prefab`, `Recorrido.unity` (con jugador FPS) y `Plano.json` en `Assets/Ciudad/Casas/<nombre>`. Esa carpeta es del proyecto: el paquete no se modifica.
- Comprobación por CLI: `-executeMethod CityCatalog.Editor.HouseVerification.Run` (deja dos casas de prueba en `Assets/Ciudad/Casas`).

## Contenido

- `Content/Prefabs`: {count} prefabs (`city-###.prefab`) con LOD0–LOD2, colisión, masa (objetos sueltos) y animación (puertas, ventanas y tapas).
- `Content/Models`, `Materials`, `textures`, `Controllers`: modelos FBX, materiales del pipeline, texturas PBR y controladores de animación.
- `Content/Thumbnails` y `Content/manifest.json`: miniaturas y fichas (nombre, categoría, descripción, medidas, materiales).
- `Editor/Casas`: constructor de casas (ensamblado `CityCatalog.Houses.Editor`, solo editor).
- `Runtime`: `CityInteraction` (abrir y cerrar con E) y `CityPlayer` (jugador en primera persona de prueba). Usan el *Input Manager* clásico; con el *Input System* nuevo activá **Active Input Handling: Both**.

## Notas

- Unidades en metros, Y arriba; cada prefab apoya en y = 0.
- No instalar en los proyectos de origen del catálogo (`unity/URP`, `unity/HDRP`): comparten GUID con `Assets/City/Generated`.
- Texturas fotoescaneadas CC0 de ambientCG y Poly Haven; leyendas y cartelería genéricas, sin marcas reales.
"""
    (dst / "README.md").write_text(readme, encoding="utf-8")
    (dst / "CHANGELOG.md").write_text(f"# Cambios\n\n## {a.version}\n\n- {count} prefabs: se agregan los 60 objetos de ambientación urbana (595–654): "
        "bolsas y acumulaciones, impresos, hojarasca, residuos, musgos, muros con grafitis y accesorios de cervecería.\n\n"
        "## 1.2.0\n\n- 594 prefabs: se agregan los 24 modelos de vegetación (571–594) con colisión de tronco o maceta.\n\n"
        "## 1.1.0\n\n- Constructor de casas: ventana por ambientes y modo construcción en la escena al estilo de los Sims. "
        "Las casas se publican en Assets/Ciudad/Casas.\n- 570 prefabs con los edificios del lote PR-I rehechos.\n\n"
        "## 1.0.0\n\n- Primera versión: biblioteca de prefabs, ventana de biblioteca y sala de exhibición de ejemplo.\n", encoding="utf-8")
    (dst / "Third Party Notices.md").write_text("Texturas: ambientCG (CC0 1.0) y Poly Haven (CC0 1.0). Modelos de Poly Haven (CC0 1.0) en las fichas cuyo origen lo indica en Content/manifest.json. El resto es modelado procedural propio.\n", encoding="utf-8")
    for f in ("README.md", "CHANGELOG.md", "Third Party Notices.md"):
        write_meta(dst / f, stable_guid(name + "/" + f), extra="TextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    # Toda carpeta y archivo visible necesita .meta (los paquetes inmutables no los generan).
    for path in sorted(dst.rglob("*")):
        if "Samples~" in path.parts or path.suffix == ".meta":
            continue
        if not Path(str(path) + ".meta").exists():
            write_meta(path, stable_guid(name + "/" + path.relative_to(dst).as_posix()), folder=path.is_dir(),
                       extra="DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    size = sum(f.stat().st_size for f in dst.rglob("*") if f.is_file())
    print(f"PAQUETE {dst} · {count} prefabs · {size / 1e9:.2f} GB · {len(own)} GUID propios, 0 referencias externas")


if __name__ == "__main__":
    main()
