# Ciudad FPS

El punto de entrada es `Catalogo/index.html`. El inventario conserva los IDs del listado original y suma 60 entradas. Los modelos que ya tienen archivos se pueden abrir desde su ficha. La lista para reanudar el trabajo está en `Catalogo/ESTADO.md`.

## Blender

El piloto contiene 20 assets de referencia y una escalera adicional para probar circulación vertical. Cada carpeta de `Catalogo/assets` incluye la fuente editable, el FBX con LOD0, LOD1 y LOD2, y una miniatura. Los FBX interactivos contienen un ciclo horneado de 60 fotogramas a 30 fps. Todo se modela a escala real: 1 unidad = 1 metro. Las medidas del manifiesto usan los ejes X, Y, Z de Blender.

Los materiales salen de una biblioteca PBR común (`tools/pbr.py`), armada con texturas fotoescaneadas CC0 de ambientCG y plantas de Poly Haven. Las descargas originales están en `descargas/` y los mapas procesados en `Catalogo/textures/<material>/`. Cada material tiene color base, normal OpenGL, rugosidad, metalicidad, oclusión, `MaskMap` para HDRP y `MetallicSmoothness` para URP.

Desde la raíz del proyecto:

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
python -I tools/download_textures.py descargas/ambientcg Catalogo/registro/evidencias/paso-04-descargas/descargas-ambientcg.json
python -I tools/download_models.py descargas/polyhaven Catalogo/registro/evidencias/paso-04-descargas/descargas-polyhaven.json
& $blender --background --factory-startup --python tools/build_library.py -- Catalogo/registro/evidencias/paso-05-biblioteca/biblioteca.json
& $blender --background --factory-startup --threads 6 --python-exit-code 1 --python tools/catalog.py -- --pilot --force
& $blender --background --factory-startup --threads 4 --python-exit-code 1 --python tools/profile_materials.py
& $blender --background --factory-startup --threads 4 --python-exit-code 1 --python tools/verify_fbx.py
```

Usá `--id 481 --force` en lugar de `--pilot` para reconstruir un asset específico. Toda nueva exportación deja la calidad del asset "Sin revisar". `tools/render_review.py` genera los renders de revisión: una vista general y un primer plano en primera persona.

## Registro y calidad

Cada paso del trabajo, con su evidencia (logs, checksums, renders y estadísticas), queda en [Catalogo/registro/REGISTRO.md](Catalogo/registro/REGISTRO.md). La calidad de cada item hecho, si fue revisado y si pasa o no pasa el estándar AAA, figura en `Catalogo/ESTADO.md`.

## Ver el catálogo

Ejecutar `ver-catalogo.cmd`. Abre el catálogo en un servidor local (puerto 8765 si está libre). La página carga las fichas de `Catalogo/manifest.json`. **Ver en 3D** abre el `web.glb` de la ficha y **Editar revisión** guarda en el manifiesto las decisiones de AAA y Realismo, el estado de verificación humana y el comentario. Si se marca **Requiere revisión**, el comentario es obligatorio. El filtro de revisión permite reunir los objetos que necesitan correcciones.

También podés abrir `Catalogo/index.html` directamente: las fichas se cargan solas y **Ver en 3D** abre el modelo indicado en el campo `web`. Esta vista de lectura usa los archivos locales generados a partir del manifiesto y carga cada modelo recién cuando lo abrís. Las exportaciones y el servidor los mantienen actualizados; después de una edición manual de `manifest.json`, ejecutá `python tools/prepare_catalog.py` para actualizar la vista local.

El dictamen técnico previo sigue en `quality`; las decisiones manuales se guardan en `approvals` y `humanReview`, y se conservan al exportar o regenerar el inventario. Para guardarlas desde el catálogo, usá `ver-catalogo.cmd`. El plan de producción está en [Catalogo/registro/PRODUCCION.md](Catalogo/registro/PRODUCCION.md).

## Unity

Los proyectos de referencia y los pasos para ejecutar la importación están en [unity/README.md