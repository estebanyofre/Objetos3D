# Continuar el catálogo 3D de Ciudad FPS

Este es el punto de entrada para una persona o un LLM que retoma el proyecto. El objetivo es entregar una ciudad contemporánea transitable con assets realistas de calidad AAA para primera persona. El inventario tiene 540 IDs de producción, 30 variantes de aberturas y 24 modelos de vegetación. Cada objeto publicado debe poder inspeccionarse en el catálogo local y probarse en Unity URP y HDRP.

## Qué leer según la tarea

| Tarea | Fuente |
|---|---|
| Confirmar qué está construido y dónde se interrumpió el trabajo | [Inventario verificado](INVENTARIO-VERIFICADO.md), [manifiesto](../manifest.json) y [estado por objeto](../ESTADO.md) |
| Elegir una familia o encontrar el generador de un lote previo | [Plan de producción](PRODUCCION.md) |
| Modelar, exportar, dar de alta o corregir un objeto | [Flujo de assets](FLUJO-DE-ASSETS.md) y [criterios AAA](CRITERIOS-AAA.md) |
| Importar, validar o capturar en motor | [Guía de Unity](../../unity/README.md) |
| Construir en la Scene view, editar el plano o generar el recorrido jugable | [Constructor de casas](CONSTRUCTOR-DE-CASAS.md) |
| Revisar evidencia o registrar lo que se hizo | [Registro de trabajo](REGISTRO.md) y [evidencias](evidencias/) |
| Revisar alcance y convenciones de colaboración | [Pedido original](../../prompt.md) y [AGENTS.md](../../AGENTS.md) |

## Primeros pasos al retomar

1. Desde la raíz, revisá `git status --short` y leé el estado de los IDs que vas a tocar en `Catalogo/manifest.json`. Contrastá las rutas con los archivos y los informes disponibles. Tratá cualquier render, FBX de previsualización o informe de un lote previo como evidencia de su etapa y versión.
2. Anotá en `REGISTRO.md` el alcance del lote, sus IDs y el objetivo de calidad. Reutilizá el generador de la familia si existe y coordiná el trabajo si otra sesión ya toca esos IDs. Conservá el manifiesto y los archivos de Unity como recursos compartidos. Las pruebas sobre un mismo ID escriben en la misma carpeta.
3. Completá las etapas del [flujo de assets](FLUJO-DE-ASSETS.md). Si una etapa falla, dejá el ID, el problema y la siguiente acción. Registrá los resultados de URP y HDRP por separado.

## Ampliación náutica del 16 de noviembre de 2026

El lote 655–670 incorpora kayak, canoa, semirrígida, velero, boyas, muelle flotante, costa modular y accesorios. Los modelos y la escena de prueba se reconstruyen con el flujo de [Náutica y costa](NAUTICA-Y-COSTA.md). Para conocer la cobertura actual de Blender, web y Unity, consultá el [inventario verificado](INVENTARIO-VERIFICADO.md) y la entrada del lote en [REGISTRO.md](REGISTRO.md).

## Revisión de vehículos del 21 de noviembre de 2026

El paso 57 cubre los 33 vehículos del lote PR-J y las cuatro embarcaciones 655–658. El registro enlaza los renders y la validación FBX de la versión actual. Quedan pendientes la importación y U1/U2 de Unity en ambos pipelines y los refinamientos visuales de cerca indicados por familia. [Paso 57](REGISTRO.md#paso-57-realismo-de-vehículos-y-embarcaciones---2026-11-21)

La renovación basada en `referencias/autos` tiene un [inventario de 30 diseños y un piloto aislado](VEHICULOS-REFERENCIAS.md). Consultá esa página antes de reemplazar una ficha de producción.

## Próximas tareas al corte del 10 de noviembre de 2026 (paso 50)

El inventario tiene 594 fichas construidas con GLB y prefabs en HDRP y URP. Los pasos 32 a 39 completaron el inventario original y rehicieron el jacarandá (193). El paso 49 amplió el catálogo con 12 plantas de interior y 12 árboles (571–594). Ver el [inventario verificado](INVENTARIO-VERIFICADO.md) y el [registro de producción](REGISTRO.md#paso-49-vegetación-para-primera-persona--2026-11-10).

- **Revisión humana.**
  - Las 24 fichas de vegetación quedan pendientes de revisión artística y aprobación.
  - Cuando la producción atiende una observación, usá `tools/record_corrections.py` (ajustá `DATE`, `STEP` y `FIXES`).
- **Validación jugable U2** en ambos proyectos con un conjunto representativo. Sin U2 no hay aprobados.
- **Constructor de casas:** los pasos 42 y 43 agregaron el modo construcción en escena y cerraron las uniones de muros, cubierta y losas. Retomá por la protección de borradores y publicación y la prueba manual de la Scene view. [Estado y mejoras pendientes](CONSTRUCTOR-DE-CASAS.md#estado-y-mejoras-pendientes).
- **Disco:**
  - Desde el paso 40, todos los `.blend` guardan las texturas por ruta relativa (`Catalogo/textures` y `descargas/`). Los 570 suman 0,4 GB.
  - `tools/unpack_blends.py` vuelve a aplicarlo si algún `.blend` queda empaquetado.
  - Antes de lotes grandes, revisá el espacio libre en D:.
- **Biblioteca exportable:**
  - Para regenerar el paquete URP después de reimportar en Unity, ejecutá `crear-paquete-urp.cmd [versión]` desde la raíz (equivale a `python tools/export_unity_package.py URP`; la HDRP con `… HDRP`). Se escriben en `dist/upm/`. Antes de exportar una versión nueva, ajustá el número y el texto del CHANGELOG en `tools/export_unity_package.py`. La 1.2.0 de URP (594 prefabs, con vegetación) se generó el 10 de noviembre; la HDRP quedó en 1.1.0.
  - Se instalan con *Add package from disk*.
  - Desde la versión 1.1.0 (paso 47) incluyen el constructor de casas en `Editor/Casas`. Las casas se publican en `Assets/Ciudad/Casas` del proyecto que instala el paquete.
  - Antes de publicar una versión, ajustá `--version` y el CHANGELOG.
- **Mejoras posibles:** interiores de edificios, interiores de vehículos y luces reales en guirnaldas y faroles.
- **Generadores por familia:**
  - `commerce.py`, `street.py`, `avenue.py`, `cityworks.py`.
  - `vehicles.py`, `buildings.py`, `trees.py`, `vegetation.py`.
  - `park.py`, `neighborhood.py`, `building*.py`, `furniture.py`, `household.py`.

## Qué dejar al cerrar una sesión

Agregá una entrada a `REGISTRO.md` con fecha, IDs, cambios, resultados técnicos y visuales, evidencia por pipeline y próximo paso. Indicá por separado qué quedó publicado, qué quedó en previsualización y qué quedó bloqueado. Actualizá el corte del inventario cuando cambie la cobertura. Al preparar un commit, incluí el código y los registros del lote y dejá las salidas regenerables en el entorno local.
