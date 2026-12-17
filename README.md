# Ciudad FPS

Biblioteca de objetos 3D para construir y recorrer una ciudad contemporánea en primera persona. Incluye arquitectura modular, mobiliario, vegetación, vehículos y elementos de ambientación. Los modelos se producen en Blender a escala real (1 unidad = 1 metro), con materiales PBR y tres niveles de detalle (LOD0–LOD2). El proyecto incluye un catálogo web y flujos de importación para Unity URP y HDRP.

Ciudad FPS se desarrolló con asistencia de inteligencia artificial usando **Claude (Anthropic), Codex (OpenAI) y Gemini (Google)**. Gemini también se usó para generar láminas de referencia para el diseño de vehículos. [Referencias de vehículos](Catalogo/registro/VEHICULOS-REFERENCIAS.md)

## Primeros pasos

1. **Explorá el catálogo.** Abrí `Catalogo/index.html` para navegar las fichas. **Ver en 3D** abre el GLB indicado en el campo `web` cuando está disponible localmente.
2. **Registrá una revisión.** En Windows, ejecutá `ver-catalogo.cmd`, abrí **Editar revisión** en la ficha y guardá en `manifest.json`. El formulario permite marcar **Requiere revisión** y registrar las decisiones de AAA y Realismo.
3. **Probá los prefabs.** Abrí el proyecto URP o HDRP en Unity y ejecutá **Ciudad > Importar catálogo y crear escena**. Para actualizar prefabs conservando la escena, usá **Ciudad > Importar prefabs del catálogo**. [Guía de Unity](unity/README.md)

El [manifiesto](Catalogo/manifest.json) conserva los IDs `city-###`, las rutas y las revisiones. `quality` guarda el dictamen técnico y `approvals` y `humanReview` registran las decisiones manuales. Si editás el manifiesto a mano, ejecutá `python tools/prepare_catalog.py` para actualizar la vista local.

## Origen de las texturas

| Fuente | Uso en el proyecto | Licencia |
| --- | --- | --- |
| ambientCG | Mapas PBR de la biblioteca común, variantes de materiales, hojas y capas de desgaste. | [CC0 1.0](https://docs.ambientcg.com/license/) |
| Poly Haven | Texturas de vegetación y ambientación, además de mapas procedentes de modelos fotoescaneados. | [CC0 1.0](https://polyhaven.com/license) |
| Producción propia | Atlas de señalética, paneles e impresos, grafitis y mapas procedurales de vegetación o polvo. Algunos atlas combinan gráfica propia con mapas CC0 o renders del catálogo. | [CC0 1.0](LICENSE) |

El **[índice de procedencia por material](Catalogo/registro/TEXTURAS.md)** identifica la fuente original o el generador de cada carpeta. Las descargas originales se guardan localmente en `descargas/` y los mapas procesados en `Catalogo/textures/<material>/`. La biblioteca prepara color base, normal OpenGL, rugosidad, metalicidad y oclusión, además de `MaskMap` para HDRP y `MetallicSmoothness` para URP. [Biblioteca PBR](tools/pbr.py)

## Reconstruir en Blender

Los objetos exportados pueden incluir la fuente editable, un FBX con los tres LOD, una miniatura y un GLB para el visor. Usá `blender` desde la terminal o reemplazalo por la ruta al ejecutable. Este ejemplo reconstruye `city-481` desde la raíz del repositorio.

```powershell
python -I tools/download_textures.py descargas/ambientcg Catalogo/registro/evidencias/paso-04-descargas/descargas-ambientcg.json
python -I tools/download_models.py descargas/polyhaven Catalogo/registro/evidencias/paso-04-descargas/descargas-polyhaven.json
blender -b --factory-startup --python-exit-code 1 --python tools/build_library.py -- Catalogo/registro/evidencias/paso-05-biblioteca/biblioteca.json
blender -b --factory-startup --python-exit-code 1 --python tools/catalog.py -- --id 481 --force
blender -b --factory-startup --python-exit-code 1 --python tools/export_web.py -- --id 481
```

Usá `--pilot --force` en el comando de `catalog.py` para reconstruir el piloto. Cada reconstrucción deja el dictamen técnico del objeto pendiente de revisión. Ejecutá `tools/profile_materials.py` y `tools/verify_fbx.py` desde Blender para medir materiales y comprobar los FBX. `tools/render_review.py` genera una vista general y un primer plano para inspección. [Fuentes y pasos por familia](Catalogo/registro/PRODUCCION.md)

## Usar la biblioteca en otro proyecto de Unity

- **URP** · Ejecutá `crear-paquete-urp.cmd [versión]` para generar `dist/upm/com.objetos3d.ciudad.urp`.
- **HDRP** · Ejecutá `python tools/export_unity_package.py HDRP` para generar `dist/upm/com.objetos3d.ciudad.hdrp`.

En el proyecto de destino, abrí **Window > Package Manager > + > Add package from disk** y seleccioná el `package.json` generado. El paquete incluye prefabs, materiales PBR, la ventana **Ciudad > Biblioteca de objetos**, el constructor de casas y la sala de exhibición como muestra. Instalalo en un proyecto distinto de `unity/URP` y `unity/HDRP` para evitar GUID duplicados con `Assets/City/Generated`.

Regenerá el paquete después de reimportar los prefabs. Para publicar una versión nueva, actualizá la versión y el CHANGELOG en [el exportador](tools/export_unity_package.py).

## Producción y validación

- Retomá el trabajo con la [guía de traspaso](Catalogo/registro/CONTINUAR.md), consultá la [cobertura verificada](Catalogo/registro/INVENTARIO-VERIFICADO.md) y buscá el [estado por objeto](Catalogo/ESTADO.md).
- Aplicá el [flujo de producción](Catalogo/registro/FLUJO-DE-ASSETS.md) y los [criterios AAA](Catalogo/registro/CRITERIOS-AAA.md). La validación de un objeto requiere U1 y U2 en ambos pipelines, URP y HDRP. [Guía de Unity](unity/README.md)
- Consultá los resultados de revisión, las capturas y los informes técnicos en el [registro de producción](Catalogo/registro/REGISTRO.md).

## Licencia

El código, la documentación y los recursos originales de Ciudad FPS se dedican al dominio público bajo **CC0 1.0 Universal**, en la medida permitida por la ley. Podés copiarlos, modificarlos y redistribuirlos, incluso para uso comercial, sin atribución obligatoria. [Texto legal](LICENSE) · [Resumen de Creative Commons](https://creativecommons.org/publicdomain/zero/1.0/deed.es)

Los recursos de terceros conservan sus términos. ambientCG y Poly Haven publican sus recursos bajo CC0. El visor web incluye `<model-viewer>` y dependencias con avisos Apache 2.0, BSD de 3 cláusulas y MIT. Los paquetes de Unity se rigen por sus propias licencias. [Procedencia de las texturas](Catalogo/registro/TEXTURAS.md) · [Licencia del visor](Catalogo/vendor/model-viewer-LICENSE.txt) · [Avisos del código distribuido](Catalogo/vendor/model-viewer.min.js)
