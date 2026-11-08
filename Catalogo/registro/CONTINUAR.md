# Continuar el catálogo 3D de Ciudad FPS

Este es el punto de entrada para una persona o un LLM que retoma el proyecto. El objetivo es entregar una ciudad contemporánea transitable con assets realistas de calidad AAA para primera persona. El inventario tiene 540 IDs de producción y 30 variantes de aberturas. Cada objeto publicado debe poder inspeccionarse en el catálogo local y probarse en Unity URP y HDRP.

## Qué leer según la tarea

| Tarea | Fuente |
|---|---|
| Confirmar qué está construido y dónde se interrumpió el trabajo | [Inventario verificado](INVENTARIO-VERIFICADO.md), [manifiesto](../manifest.json) y [estado por objeto](../ESTADO.md) |
| Elegir una familia o encontrar el generador de un lote previo | [Plan de producción](PRODUCCION.md) |
| Modelar, exportar, dar de alta o corregir un objeto | [Flujo de assets](FLUJO-DE-ASSETS.md) y [criterios AAA](CRITERIOS-AAA.md) |
| Importar, validar o capturar en motor | [Guía de Unity](../../unity/README.md) |
| Revisar evidencia o registrar lo que se hizo | [Registro de trabajo](REGISTRO.md) y [evidencias](evidencias/) |
| Revisar alcance y convenciones de colaboración | [Pedido original](../../prompt.md) y [AGENTS.md](../../AGENTS.md) |

## Primeros pasos al retomar

1. Desde la raíz, revisá `git status --short` y leé el estado de los IDs que vas a tocar en `Catalogo/manifest.json`. Contrastá las rutas con los archivos y los informes disponibles. Tratá cualquier render, FBX de previsualización o informe de un lote previo como evidencia de su etapa y versión.
2. Anotá en `REGISTRO.md` el alcance del lote, sus IDs y el objetivo de calidad. Reutilizá el generador de la familia si existe y coordiná el trabajo si otra sesión ya toca esos IDs. Conservá el manifiesto y los archivos de Unity como recursos compartidos. Las pruebas sobre un mismo ID escriben en la misma carpeta.
3. Completá las etapas del [flujo de assets](FLUJO-DE-ASSETS.md). Si una etapa falla, dejá el ID, el problema y la siguiente acción. Registrá los resultados de URP y HDRP por separado.

## Próximas tareas al corte del 8 de noviembre de 2026 (paso 31)

PR-H2 (paso 25), PR-K1 (paso 26), la importación URP completa (paso 27), PR-K2 (paso 29) y PR-K3 (paso 30) están hechos: la categoría Parque está completa. Los pasos 28, 29 y 31 atendieron todas las observaciones de la revisión humana; las fichas corregidas quedan en **Corregido · revisar de nuevo** (ver el [inventario verificado](INVENTARIO-VERIFICADO.md)).

- **Revisión humana.** Revisá en el catálogo local (filtro "Corregidos para revisar") las fichas corregidas y marcá "Sin observaciones" o "Requiere revisión". Cuando la producción atiende una observación, usá `tools/record_corrections.py`: `catalog.save` conserva la revisión humana del disco y no la cambia.
- **Observaciones abiertas:** ninguna al corte del paso 31. Hay 13 fichas en "corregido" esperando la revisión del usuario.
- **Próximo lote de producción:** PR-L (comercio y mobiliario urbano agregados; ver [PRODUCCION.md](PRODUCCION.md)). PR-I (edificios completos) y PR-J (vehículos) requieren generadores nuevos.
- **Después de cada lote:** importá en HDRP y URP (`Preparar.ps1` si cambió `unity/Shared`) y actualizá el estado con `tools/record_engine_status.py`. Agregá a `CityCatalogPhysics.cs` la masa de los objetos sueltos y la colisión por malla de las piezas transitables. Actualizá el inventario con `tools/inventory_report.py`.
- **Validación jugable U2** en ambos proyectos con un conjunto representativo. Sin U2 no hay aprobados.
- **city-193** (jacarandá): rehacer por debajo de 150.000 triángulos con `leaf_cloud()` y `branches()` de `tools/neighborhood.py`.

## Qué dejar al cerrar una sesión

Agregá una entrada a `REGISTRO.md` con fecha, IDs, cambios, resultados técnicos y visuales, evidencia por pipeline y próximo paso. Indicá por separado qué quedó publicado, qué quedó en previsualización y qué quedó bloqueado. Actualizá el corte del inventario cuando cambie la cobertura. Al preparar un commit, incluí el código y los registros del lote y dejá las salidas regenerables en el entorno local.
