# Ciudad FPS

## Documentación para continuar el proyecto

- [Guía de traspaso](Catalogo/registro/CONTINUAR.md) para retomar una sesión y elegir la próxima tarea.
- [Inventario verificado](Catalogo/registro/INVENTARIO-VERIFICADO.md) y [estado por objeto](Catalogo/ESTADO.md) para consultar qué está construido y qué falta por ID.
- [Flujo de producción](Catalogo/registro/FLUJO-DE-ASSETS.md) para modelar, exportar y dar de alta un objeto en el catálogo.
- [Criterios AAA](Catalogo/registro/CRITERIOS-AAA.md) para revisar realismo, escala, materiales PBR, LOD y calidad en primera persona.
- [Guía de Unity](unity/README.md) para importar y validar prefabs en URP y HDRP.
- [Plan por lotes](Catalogo/registro/PRODUCCION.md) y [registro de trabajo](Catalogo/registro/REGISTRO.md) para consultar avances y evidencias.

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

Ejecutá `ver-catalogo.cmd` para abrir el catálogo editable en tu PC. **Editar revisión** abre el formulario de cada objeto. Elegí **Requiere revisión**, describí el problema y pulsá **Guardar en manifest.json**. En el mismo formulario podés registrar las decisiones de AAA y Realismo. El filtro de revisión permite reunir los objetos que necesitan correcciones.

También podés abrir `Catalogo/index.html` directamente. Las fichas se cargan solas y **Ver en 3D** abre el modelo indicado en el campo `web`. Desde esa vista, **Editar revisión** lleva a la ficha editable cuando el servidor local está iniciado. Las exportaciones y el servidor actualizan la vista de lectura. Después de una edición manual de `manifest.json`, ejecutá `python tools/prepare_catalog.py` para actualizarla.

El dictamen técnico previo sigue en `quality`; las decisiones manuales se guardan en `approvals` y `humanReview`, y se conservan al exportar o regenerar el inventario. Para guardarlas desde el catálogo, usá `ver-catalogo.cmd`. El plan de producción está en [Catalogo/registro/PRODUCCION.md](Catalogo/registro/PRODUCCION.md).

## Unity

Los proyectos de referencia y los pasos para ejecutar la importación están en [unity/README.md](unity/README.md). El importador crea un material por cada material de la biblioteca, con sus mapas, y lo comparte entre assets. También crea un `LODGroup` con los tres niveles, colisiones simples solo en LOD0 y UV2 para lightmaps.

## Llevar la biblioteca a otro proyecto

Ejecutá `crear-paquete-urp.cmd` (acepta versión opcional: `crear-paquete-urp.cmd 1.4.0`) y se genera `dist/upm/com.objetos3d.ciudad.urp`, el paquete UPM con toda la biblioteca lista para un proyecto URP distinto. En el otro proyecto: **Window > Package Manager > + > Add package from disk**, eligiendo el `package.json` de esa carpeta. Incluye los prefabs con LOD, colisiones, masas y animaciones, los materiales PBR, la ventana **Ciudad > Biblioteca de objetos**, el constructor de casas y la sala de exhibición como muestra opcional. Regenerá el paquete después de reimportar prefabs y, para una versión nueva, ajustá el número y el texto del CHANGELOG en `tools/export_unity_package.py`. No lo instales en `unity/URP` ni `unity/HDRP`: comparten GUID con `Assets/City/Generated`. La versión HDRP se exporta con `python tools/export_unity_package.py HDRP`.
