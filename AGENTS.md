# Repository Guidelines

## Asset Documentation

- Resume a session with [CONTINUAR.md](Catalogo/registro/CONTINUAR.md).
- Check [verified coverage](Catalogo/registro/INVENTARIO-VERIFICADO.md) and [per-object status](Catalogo/ESTADO.md) before selecting IDs.
- Build or publish an asset using the [production workflow](Catalogo/registro/FLUJO-DE-ASSETS.md) and [AAA criteria](Catalogo/registro/CRITERIOS-AAA.md).
- Import and validate both pipelines using the [Unity guide](unity/README.md). Trace past work in the [production log](Catalogo/registro/REGISTRO.md).

## Asset Quality and Interactivity

- Target AAAA-grade realism for games on every asset: photoreal PBR, real-world scale (1 unit = 1 m), beveled geometry, and attached `LOD0`–`LOD2`. Treat the [AAA criteria](Catalogo/registro/CRITERIOS-AAA.md) thresholds as minimums, not the ceiling.
- An asset is not done until it imports and validates in **both** URP and HDRP (controls U1/U2). One pipeline passing is not approval.
- Animatable objects get a simple runtime script matched to the object type: doors and windows toggle open/close, fans toggle on/off, lights toggle on/off and change color. Add the behavior when the object supports it.
- Keep those behaviors wrappable: expose state changes as public methods (pattern: `Toggle()` in `unity/Shared/Assets/City/Runtime/CityInteraction.cs`) with no input or scene lookup inside the component. `CityPlayer` supplies the E-key; game-generated scripts can call the same methods. Wire new behavior types in the importer (`Editor/CityCatalogTools.cs`) so `CityCatalogValidation.cs` checks them like `CityInteraction`.

## Project Structure

- `Catalogo/` contains the local web catalog. `manifest.json` is the source of truth for stable `city-###` asset IDs, model paths, and reviews. Web models use the `web` field, for example `assets/city-001/web.glb`.
- `tools/` contains Python scripts for Blender production, asset validation, and the local catalog server. Catalog server tests live in `tools/test_serve_catalog.py`.
- Edit Unity code in `unity/Shared/Assets/City/`. `Editor/` contains import and validation tools, and `Runtime/` contains player and interaction code. `unity/URP/` and `unity/HDRP/` consume the shared source.

## Development Commands

- `ver-catalogo.cmd` opens the editable catalog on loopback. Directly opening `Catalogo/index.html` loads the generated view for browsing. After manually editing the manifest, run `python tools/prepare_catalog.py` to refresh that view.
- `blender -b --factory-startup --python-exit-code 1 --python tools/catalog.py -- --id 481 --force` rebuilds one asset. Run `tools/export_web.py` through Blender with `-- --id 481` to refresh its GLB and local viewer files.
- In PowerShell, run `./unity/Preparar.ps1` to sync shared code. Use **Ciudad > Importar prefabs del catálogo** to refresh prefabs while preserving the scene.
- `crear-paquete-urp.cmd [version]` exports the URP catalog package to `dist/upm/com.objetos3d.ciudad.urp` for use in other projects (`python tools/export_unity_package.py HDRP` does the same for HDRP). Update the version and the CHANGELOG text in that script before exporting a new release. Never install the package into `unity/URP` or `unity/HDRP`: they share GUIDs with `Assets/City/Generated`.

## Style and Asset Conventions

Match adjacent code. Use four spaces and `snake_case` for Python functions, four spaces and PascalCase for C# types and methods, and two spaces with `camelCase` for catalog JavaScript. Preserve existing asset IDs, meter scale, and `LOD0`–`LOD2` naming. Keep technical `quality` records separate from `approvals` and `humanReview`.

## Testing and Evidence

Run `python -B tools/test_serve_catalog.py` for the `unittest` suite. Name new tests `test_*` and use temporary manifests for write tests. Use the [batch plan](Catalogo/registro/PRODUCCION.md) to choose a family. Record validation evidence in `Catalogo/registro/REGISTRO.md`.

## GitHub Tickets

Every pending task is tracked as a GitHub issue in `estebanyofre/Objetos3D`. Create issues with the fixed labels (`tipo::asset`, `tipo::validacion`, `tipo::calidad`, `tipo::documentacion`, `tipo::paquete`, `tipo::constructor`, `tipo::revision-humana`, `area::referencias-autos`, `area::unity`, `area::blender`, `area::catalogo`, `area::constructor-casas`, `pipeline::urp`, `pipeline::hdrp`, `pipeline::ambos`, `prioridad::alta`, `prioridad::media`, `prioridad::baja`, `bloqueado`) and one milestone per epic ("Referencias autos", "Unity y U2", "Calidad AAA", "Revisión humana", "Constructor de casas", "Paquetes y documentación").

Granularity is atomic: one ticket per asset and per kind of work (model/build, quality verdict, Unity reimport), so an asset usually has linked tickets; implementing once may close several linked tickets only if each acceptance list is met. The only transversal exceptions are the U2 representative run plus block profiling, constructor improvements, package/documentation tasks, and the `595–654` engine-status investigation, which are grouped tickets. Grouped tickets must still list every affected ID.

Title format: `[Tipo][Área] city-### Nombre — acción` (for new reference designs without an assigned ID, state the sheet and reserve the next free ID from `676` onward when the ticket is implemented). Search existing titles by `city-###` before creating a ticket to avoid duplicates and to cross-link related tickets instead of repeating their numbers in the body.

Every ticket body must use this exact structure, filled with the ticket's own IDs, commands, and expected results — no section may be omitted:

````markdown
## Contexto
- Hallazgo y paso de `Catalogo/registro/REGISTRO.md` que lo origina.
- Estado en `Catalogo/manifest.json`: `status`, `quality.result`/`level`, `urp`, `hdrp`, `humanReview`, `approvals`.
- Evidencia actual (rutas en `Catalogo/registro/evidencias/`) y documentos que aplican (`FLUJO-DE-ASSETS.md`, `CRITERIOS-AAA.md`, `INVENTARIO-VERIFICADO.md`).

## Alcance
- IDs exactos y archivos/generadores a tocar.
- Fuera de alcance (explícito).

## Plan de trabajo
1. Pasos numerados en orden, con los comandos literales de `FLUJO-DE-ASSETS.md` para Blender, catálogo web y Unity en ambos pipelines.

## Criterios de aceptación
- [ ] Checklist mapeado a `CRITERIOS-AAA.md`: T1–T7 y V1–V4 según el tipo de ticket, U1 en URP y HDRP con 0 problemas, U2 jugable cuando aplique.
- [ ] `approvals` solo si `quality.result` es Pasa y U1+U2 pasaron en ambos pipelines; nunca pisar `humanReview` por script.

## Tests
- Comandos exactos de Blender (`verify_fbx.py`, `render_review.py`, perfil de materiales), web (`tools/test_serve_catalog.py`) y Unity (importación/validación y Play Mode) con el resultado esperado de cada uno (medidas ±2,5 cm, LOD decrecientes, texel ≥1024 px/m, 4 tests del servidor, informes U1 sin problemas).

## Evidencia y cierre
- Carpeta `Catalogo/registro/evidencias/<lote>/` con informes y capturas por pipeline.
- Paso nuevo en `REGISTRO.md` con IDs, resultado separado por pipeline y próximo paso; regenerar `ESTADO.md` y re-correr `tools/inventory_report.py`.
- Dependencias y bloqueos (`bloqueado`): un mismo ID no se trabaja en paralelo en dos sesiones.
````

Do not close a ticket without its evidence registered in the repo. If a rebuilt FBX invalidates a previous Unity validation, reopen or create the reimport ticket and mark the asset `pendiente de reimportar` in the manifest through the recording tools, not by hand-editing approvals.

## Commits and Pull Requests

Use one commit per production batch and a concise Spanish action subject, such as `Producir el lote PR-H1`. Stage only the batch’s code, catalog records, and evidence. Keep regenerable model binaries, local viewer bundles, and Unity caches out of commits. In a PR, list affected asset IDs or behavior, report validation by pipeline, and link relevant evidence and issues. Include captures for visual changes.
