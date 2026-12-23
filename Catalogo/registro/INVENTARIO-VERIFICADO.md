# Inventario verificado al 22 de diciembre de 2026 (paso 63)

Este corte cruza el [manifiesto](../manifest.json), los archivos locales de cada objeto y los prefabs de los dos proyectos de Unity. Se genera con `python -I tools/inventory_report.py`. [ESTADO.md](../ESTADO.md) enumera los objetos construidos por nombre, con su dictamen y sus observaciones. Para fichas pendientes y revisiones humanas, usá el [catálogo](../index.html) o el manifiesto.

El corte incorpora al inventario anterior la ambientación urbana 595–654 y la familia Náutica y costa 655–670.

## Cobertura por categoría

SHA-256 del manifiesto en este corte: `53d64600125a99e1f559eb6205f0097ae50aa779b65509e1d2c8dbb207da9d6d`.

| Categoría | Fichas | Construidos | Con GLB | Pendientes | Prefab HDRP | Prefab URP | IDs construidos |
|---|---:|---:|---:|---:|---:|---:|---|
| Arquitectura modular | 21 | 21 | 21 | 0 | 21 | 21 | 481–495, 641–646 |
| Avenida | 80 | 80 | 80 | 0 | 80 | 80 | 321–400 |
| Barrio | 80 | 80 | 80 | 0 | 80 | 80 | 161–240 |
| Casa | 92 | 92 | 92 | 0 | 92 | 92 | 001–080, 571–576, 583–588 |
| Ciudad | 108 | 108 | 108 | 0 | 108 | 108 | 241–320, 595–614, 625–632 |
| Comercio | 23 | 23 | 23 | 0 | 23 | 23 | 496–510, 647–654 |
| Edificio | 80 | 80 | 80 | 0 | 80 | 80 | 081–160 |
| Interiores públicos | 15 | 15 | 15 | 0 | 15 | 15 | 511–525 |
| Mobiliario urbano | 15 | 15 | 15 | 0 | 15 | 15 | 526–540 |
| Náutica y costa | 16 | 16 | 16 | 0 | 16 | 16 | 655–670 |
| Parque | 110 | 110 | 110 | 0 | 110 | 110 | 401–480, 577–582, 589–594, 615–624, 633–640 |
| Puertas | 10 | 10 | 10 | 0 | 10 | 10 | 541–550 |
| Ventanales | 10 | 10 | 10 | 0 | 10 | 10 | 561–570 |
| Ventanas | 10 | 10 | 10 | 0 | 10 | 10 | 551–560 |
| **Total** | **670** | **670** | **670** | **0** | **670** | **670** | |

Los IDs de la tabla usan el prefijo `city-`. **Construido** significa que hay .blend, FBX y miniatura registrados y no vacíos. **Con GLB** añade la vista web registrada (y su copia en `modelos-locales/`). **Prefab** indica presencia del archivo generado en `unity/<pipeline>/Assets/City/Generated/Prefabs/`. Las comprobaciones en motor y la aprobación se registran aparte.

## Qué está validado

- **Blender y calidad.** 476 **Pasa**, 93 **No demostrado** y 101 **Sin revisar**. El jacarandá 193 se rehízo en el paso 38.
- **City-269.** El FBX y el GLB ya contienen las rampas corregidas. Los prefabs de URP y HDRP están pendientes de reimportación y validación. [Paso 56](REGISTRO.md#paso-56-estacionamiento-multinivel-city-269--2026-11-21)
- **Vehículos.** El paso 57 reconstruyó y verificó en Blender los 33 vehículos de PR-J y las cuatro embarcaciones 655–658. El paso 62 reemplazó city-226 por el Streetfox S5 con U1 sin problemas en [URP](evidencias/referencias-city-226/unity/validacion-URP.json) y [HDRP](evidencias/referencias-city-226/unity/validacion-HDRP.json). U2 parcial. El paso 63 reemplazó city-227 por la pickup rústica, con U1 sin problemas en [URP](evidencias/referencias-city-227/unity/validacion-URP.json) y [HDRP](evidencias/referencias-city-227/unity/validacion-HDRP.json). Pasaron el recorrido individual y las transiciones de LOD. Falta el perfilado de manzana. El resto del lote del paso 57 sigue pendiente de reimportación. [Paso 57](REGISTRO.md#paso-57-realismo-de-vehículos-y-embarcaciones---2026-11-21)
- **Náutica y costa.** El paso 53 validó los 16 modelos 655-670 en URP y HDRP. Las cuatro embarcaciones del paso 57 y las revisiones de city-669 y city-670 del paso 55 están pendientes de reimportación. [Paso 53](REGISTRO.md#paso-53-náutica-y-costa-city-655670--2026-11-16)
- **Medidas.** `catalog.build` y `verify_fbx` miden sobre los vértices reales (`tools/measure_dimensions.py`).
- **HDRP.** [Validación del paso 39](evidencias/paso-39-unity/validacion-HDRP.json): 570 prefabs, 0 con problemas.
- **URP.** [Validación del paso 39](evidencias/paso-39-unity/validacion-URP.json): 570 prefabs, 0 con problemas.
- **Vegetación.** Los 24 prefabs del paso 49 pasaron U1 y el recorrido automatizado U2 en ambos pipelines. Las fichas registran el resultado técnico y quedan pendientes de dictamen artístico y aprobación. [URP](evidencias/vegetacion-571-594/validacion-URP.json) · [HDRP](evidencias/vegetacion-571-594/validacion-HDRP.json)
- **Estado por asset.** Los campos `urp` y `hdrp` del manifiesto guardan la validación de cada ficha.
- **Física.** `CityCatalogPhysics.cs` asigna masa a los objetos sueltos y colisión por malla a los que tienen arcos, rampas o pasos. En los pasos 32 a 37 se agregaron 19 masas y 25 piezas con colisión por malla.
- **Archivos .blend.** Guardan las texturas por ruta relativa a `Catalogo/textures` y `descargas/`, sin empaquetarlas. Los nuevos lo hacen desde el paso 32 y los anteriores se convirtieron en el paso 40 con `tools/unpack_blends.py`: los 570 suman 0,4 GB.
- **Aprobaciones.** 0 aprobaciones manuales de AAA y de Realismo. Para cerrar un objeto, comprobá U1 y el recorrido U2 en ambos pipelines.

## Brechas por ID

- **Construidos sin GLB (0).** ninguno.
- **Construidos sin prefab HDRP (0).** ninguno.
- **Construidos sin prefab URP (0).** ninguno.
- **FBX en fichas pendientes (0).** ninguno.

Calidad: {'No demostrado': 93, 'Sin revisar': 101, 'Pasa': 476}
Revisión humana: {'pendiente': 635, 'sin_observaciones': 17, 'corregido': 18}

## Revisión humana

La revisión humana es del usuario: `catalog.save` conserva siempre la versión del disco para que ningún generador la pise. Cuando la producción atiende una observación, `tools/record_corrections.py` cambia el estado a **corregido** ("Corregido · revisar de nuevo" en el catálogo). El comentario del usuario queda intacto y lo que se corrigió va en `humanReview.correction`. El usuario vuelve a revisar y elige "Sin observaciones" o "Requiere revisión".

| ID | Objeto | Estado |
|---|---|---|
| city-140 | Carrito de limpieza | corregido |
| city-169 | Alambrado tejido | corregido |
| city-173 | Medidor de gas domiciliario | corregido |
| city-269 | Estacionamiento multinivel | corregido |
| city-286 | Retroexcavadora | corregido |
| city-299 | Food truck | corregido |
| city-374 | Bicicleta de carga | corregido |
| city-384 | Rejilla pluvial urbana | corregido |
| city-385 | Boca de tormenta | corregido |
| city-429 | Macizo de flores | corregido |
| city-441 | Hotel de insectos | corregido |
| city-509 | Cortadora de fiambre | corregido |
| city-534 | Contenedor soterrado de residuos | corregido |
| city-536 | Fuente pública para mascotas | corregido |
| city-626 | Cartones acumulados | corregido |
| city-657 | Lancha semirrígida | corregido |
| city-669 | Pala simple de canoa | corregido |
| city-670 | Pala doble de kayak | corregido |

## Cómo actualizar este corte

1. Al cerrar un lote, correr `python -I tools/inventory_report.py`. El script cruza IDs, archivos y prefabs, y lista brechas y revisiones abiertas.
2. Copiar la tabla y las brechas, y actualizar la fecha, el paso y las rutas de validación.
3. El manifiesto y la evidencia de cada corrida prevalecen sobre este corte.
