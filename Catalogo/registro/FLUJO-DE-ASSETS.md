# Flujo de producción e integración por objeto

Seguí este proceso para un ID existente del manifiesto. Para un lote, repetí los argumentos `--id` en las herramientas que los admiten. Usá Blender 5.2 y Unity `6000.6.9f1`, las versiones registradas para el proyecto. Abrí Unity Hub o verificá la instalación local antes de asumir que una herramienta, licencia o conexión MCP está disponible.

## 1. Identificar el objeto y preparar el modelo

- Localizá el `city-###` en `Catalogo/manifest.json`. Conservá ID, categoría y trazabilidad del inventario. Para dar de alta un ID nuevo, acordá primero el alcance y registralo en el manifiesto con el patrón de su familia. Reservá las variantes dentro de su familia.
- Buscá referencias visuales y medidas reales. Registrá procedencia y licencia. Para un fotoescaneo que coincide con el objeto, reutilizá el flujo de `tools/polyhaven_assets.py`. Para modelado procedural, usá el generador de la familia y `tools/pbr.py`. Si agregás una familia, registrá sus `BUILDERS` y `DESCRIPTIONS` en el módulo correspondiente y conectala en `catalog.build`.
- Prepará los materiales de producción antes de construir. Para fuentes, biblioteca PBR y atlas, usá los comandos de [README.md](../../README.md) y los ejemplos del lote en [REGISTRO.md](REGISTRO.md). Registrá la referencia, la licencia y la evidencia de las descargas del lote.
- Para probar un ID pendiente, `tools/build_preview.py -- 200` bajo Blender genera `.blend`, FBX y miniatura en la carpeta del ID sin darlo de alta en el manifiesto. Esta prueba escribe los archivos finales de ese ID. Usala sobre IDs asignados al lote y revisá `PREVIEW OK` o `PREVIEW ERROR` en la salida.

## 2. Construir, perfilar y verificar en Blender

Desde la raíz, usá el ejecutable de Blender instalado. El ejemplo usa `200`, un ID de PR-H2, y una carpeta de evidencia separada. Usá `--force` solo cuando corresponda rehacer un exportado.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
$evidence = 'Catalogo/registro/evidencias/lote-en-revision'
New-Item -ItemType Directory -Force $evidence | Out-Null
& $blender -b --factory-startup --python-exit-code 1 --python tools/catalog.py -- --id 200
& $blender -b --factory-startup --python-exit-code 1 --python tools/profile_materials.py -- --id 200
& $blender -b --factory-startup --python-exit-code 1 --python tools/verify_fbx.py -- --id 200 --output "$evidence/validacion-blender.json"
& $blender -b --factory-startup --python-exit-code 1 --python tools/render_review.py -- "$evidence/revision" city-200
```

Comprobá el código de salida de cada proceso antes de avanzar. El generador crea `assets/<id>/model.blend`, `model.fbx` y `thumbnail.png`, y actualiza medidas, descripción, animaciones y rutas. El perfil registra `materialProfiles`, `triangleCount` y `triangleCountByLod`. La verificación vuelve a importar el FBX en Blender, compara medidas y comprueba el movimiento de los objetos interactivos. Contrastá los renders con referencias y registrá cada resultado según [CRITERIOS-AAA.md](CRITERIOS-AAA.md). Los scripts de dictamen usan listas de lotes y resultados. Revisá sus IDs y notas antes de ejecutarlos, porque pueden reescribir dictámenes de otros lotes registrados.

## 3. Publicar en el catálogo local

```powershell
& $blender -b --factory-startup --python-exit-code 1 --python tools/export_web.py -- --id 200
```

- Confirmá la ruta relativa `web: assets/city-200/web.glb` en el manifiesto, el GLB en disco y la salida local en `Catalogo/modelos-locales/city-200/`. Revisá el log por `ERROR WEB`, porque el exportador puede continuar después de fallar un objeto. El GLB usa LOD0 y mapas WebP reducidos para inspección. La calidad para el juego se valida con FBX, mapas de producción y prefabs.
- `Catalogo/index.html` arma las fichas desde el manifiesto servido o desde `catalogo-local.js` cuando se abre como archivo. Buscá el ID y comprobá miniatura, ficha técnica y **Ver en 3D**. El catálogo es local. `ver-catalogo.cmd` abre el servidor de edición en loopback, y **Editar revisión** lleva al formulario del objeto. `python tools/prepare_catalog.py` reconstruye la vista directa después de un cambio manual de rutas o archivos.
- Usá `catalog.save` para escrituras de producción del manifiesto. Regenera `ESTADO.md` y la vista local, y conserva las revisiones manuales: toma `approvals` y `humanReview` del archivo en disco, así que un script no puede cambiarlas por esa vía. Para responder a una observación de revisión humana, corregí el objeto y marcá la ficha con `python -I tools/record_corrections.py <evidencia.json>`. El script la pasa a **corregido** con el detalle en `humanReview.correction`, sin tocar el comentario del usuario, y escribe como el servidor del catálogo (reemplazo atómico si el archivo no cambió). `quality` guarda el dictamen técnico y visual, `urp` y `hdrp` documentan el resultado en motor, y `approvals` guarda AAA y Realismo. En `humanReview`, **Requiere revisión** exige un comentario con el problema. Una nueva exportación reinicia el dictamen técnico y exige comprobar de nuevo la evidencia vigente antes de aprobar.

## 4. Integrar el mismo asset en URP y HDRP

1. Cambiá código de importación o runtime en `unity/Shared/Assets/City/` y sincronizá con `./unity/Preparar.ps1`. Usá **Ciudad > Importar prefabs del catálogo** o `CityCatalog.Editor.CityCatalogTools.ImportPrefabs` en cada proyecto. Para limitar una corrida CLI al lote, poné `$env:CITY_ASSET_IDS = 'city-200'` y definí `$env:CITY_EVIDENCIA` para guardar el informe en la carpeta del lote. Cerrá el proyecto antes de abrirlo por CLI y quitá las variables al terminar.
2. Mientras haya previsualizaciones en carpetas pendientes, seleccioná solo IDs con FBX registrado en el manifiesto. La importación general detecta el FBX por existencia física, así que una previsualización podría entrar por error. Volvé a sincronizar la copia del manifiesto de Unity mediante la importación.
3. En ambos proyectos, abrí **Ciudad > Buscar catálogo** y localizá el prefab. Verificá LOD, materiales, escala, colisión y animación con **Validar prefabs** y la prueba jugable. **Validar física del catálogo** revisa la cobertura completa y puede contar FBX de previsualización. Interpretá su informe junto con el manifiesto. Los objetos portátiles configurados llevan `Rigidbody` dinámico y masa aproximada en kg en `CityCatalogPhysics.cs`. Probá empuje y gravedad en juego. Los objetos fijos requieren colliders que respeten huecos, rampas y recorridos.
4. Actualizá la sala de exhibición cuando el conjunto importado esté listo. Pasá U1 y U2 en ambos pipelines y registrá rutas a informes y capturas. Para comandos, menús y controles, seguí [unity/README.md](../../unity/README.md).
5. Llevá el resultado U1 al manifiesto con `python -I tools/record_engine_status.py <validacion-URP.json> <paso> <validacion-HDRP.json> <paso> <evidencia.json>`. Si un FBX se reconstruyó después de la validación, queda como pendiente de reimportar.

## 5. Cerrar el lote

Guardá en `REGISTRO.md` los IDs, las correcciones, la procedencia, las rutas de evidencia y el resultado separado de Blender, web, URP y HDRP. Usá **No demostrado** si falta evidencia para resolver un dictamen y **No pasa** cuando hay una falla comprobada. Una captura, un GLB navegable o un prefab existente solo acreditan la etapa que se comprobó.

Actualizá el [inventario verificado](INVENTARIO-VERIFICADO.md) con `python -I tools/inventory_report.py`.

`tools/audit_catalog.py` aún busca fichas estáticas `<article>` en el HTML fuente. La página actual las genera con JavaScript. Verificá las fichas en el navegador y corroborá las rutas con el manifiesto hasta actualizar esa auditoría.
