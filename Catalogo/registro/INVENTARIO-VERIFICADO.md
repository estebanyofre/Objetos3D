# Inventario verificado al 8 de noviembre de 2026 (paso 31)

Este corte cruza el [manifiesto](../manifest.json), los archivos locales de cada objeto y los prefabs de los dos proyectos de Unity. Se genera con `python -I tools/inventory_report.py`. [ESTADO.md](../ESTADO.md) enumera los objetos construidos por nombre, con su dictamen y sus observaciones. Para fichas pendientes y revisiones humanas, usá el [catálogo](../index.html) o el manifiesto.

El corte anterior, de la mañana del mismo día, contaba 345 construidos y 178 prefabs URP. Desde entonces se hicieron los pasos 25 a 30: PR-H2, PR-K1, la importación URP completa, dos vueltas de revisión humana, PR-K2, PR-K3 y una tercera vuelta de revisión humana (paso 31). Con PR-K3 la categoría Parque quedó completa.

## Cobertura por categoría

| Categoría | Fichas | Construidos | Con GLB | Pendientes | Prefab HDRP | Prefab URP | IDs construidos |
|---|---:|---:|---:|---:|---:|---:|---|
| Arquitectura modular | 15 | 15 | 15 | 0 | 15 | 15 | 481–495 |
| Avenida | 80 | 40 | 40 | 40 | 40 | 40 | 321–339, 345–354, 361, 383–390, 399–400 |
| Barrio | 80 | 68 | 68 | 12 | 68 | 67 | 166–221, 229–240 |
| Casa | 80 | 79 | 79 | 1 | 79 | 79 | 001–012, 014–080 |
| Ciudad | 80 | 5 | 5 | 75 | 5 | 5 | 273, 297–298, 306–307 |
| Comercio | 15 | 1 | 1 | 14 | 1 | 1 | 502 |
| Edificio | 80 | 80 | 80 | 0 | 80 | 80 | 081–160 |
| Interiores públicos | 15 | 14 | 14 | 1 | 14 | 14 | 511–524 |
| Mobiliario urbano | 15 | 0 | 0 | 15 | 0 | 0 | ninguno |
| Parque | 80 | 80 | 80 | 0 | 80 | 80 | 401–480 |
| Puertas | 10 | 10 | 10 | 0 | 10 | 10 | 541–550 |
| Ventanales | 10 | 10 | 10 | 0 | 10 | 10 | 561–570 |
| Ventanas | 10 | 10 | 10 | 0 | 10 | 10 | 551–560 |
| **Total** | **570** | **412** | **412** | **158** | **412** | **411** | |

Los IDs de la tabla usan el prefijo `city-`. **Construido** significa que hay .blend, FBX y miniatura registrados y no vacíos. **Con GLB** añade la vista web registrada (y su copia en `modelos-locales/`). **Prefab** indica presencia del archivo generado en `unity/<pipeline>/Assets/City/Generated/Prefabs/`. Las comprobaciones en motor y la aprobación se registran aparte.

## Qué está validado

- **Blender y calidad.** 354 **Pasa**, 21 **No demostrado** (piloto), 36 **Sin revisar** (002–007 y 541–570) y 1 **No pasa** (`city-193`, el jacarandá de 3,86 millones de triángulos).
- **Medidas.** Desde el paso 26, `catalog.build` y `verify_fbx` miden sobre los vértices reales (`tools/measure_dimensions.py`). Antes, los objetos girados inflaban las medidas; se corrigieron 27.
- **HDRP.** [Validación del paso 31](evidencias/paso-31-revision-humana/validacion-HDRP.json): 412 prefabs, 0 con problemas.
- **URP.** [Validación del paso 31](evidencias/paso-31-revision-humana/validacion-URP.json): 411 prefabs, 0 con problemas. El 193 no se importa en URP. La importación completa y sus 363 capturas están en el [paso 27](evidencias/paso-27-urp/).
- **Estado por asset.** Los campos `urp` y `hdrp` del manifiesto los actualiza `tools/record_engine_status.py` con la validación más reciente: 411 y 412 "importado y validado (U1, paso 31)".
- **Física.** `CityCatalogPhysics.cs` asigna masa a los objetos sueltos y colisión por malla a los que tienen arcos, rampas o pasos. En el paso 28 se agregaron 14 objetos sueltos y 6 piezas transitables de los lotes H y K; en el paso 30, 7 herramientas y luminarias sueltas y 5 juegos y piezas transitables del parque.
- **Visor web.** Los 40 assets interactivos tienen una sola animación con todas sus piezas móviles (`export_web.py` con `ACTIVE_ACTIONS`). Antes, las puertas dobles abrían solo una hoja en el visor.
- **Aprobaciones.** 0 aprobaciones manuales de AAA y de Realismo. Para cerrar un objeto, comprobá U1 y el recorrido U2 en ambos pipelines.

## Brechas por ID

- **Construidos sin GLB (0).** ninguno.
- **Construidos sin prefab HDRP (0).** ninguno.
- **Construidos sin prefab URP (1).** 193.
- **FBX de previsualización en fichas pendientes (0).** ninguno.

## Revisión humana

La revisión humana es del usuario: `catalog.save` conserva siempre la versión del disco para que ningún generador la pise. Cuando la producción atiende una observación, `tools/record_corrections.py` cambia el estado a **corregido** ("Corregido · revisar de nuevo" en el catálogo). El comentario del usuario queda intacto y lo que se corrigió va en `humanReview.correction`. El usuario vuelve a revisar y elige "Sin observaciones" o "Requiere revisión".

| ID | Objeto | Estado |
|---|---|---|
| city-022 | Reja de ventana | corregido |
| city-094 | Plataforma salvaescaleras | corregido |
| city-098 | Gabinete de hidrante | corregido |
| city-110 | Transformador seco | corregido |
| city-122 | Tragaluz | corregido |
| city-139 | Compactadora de basura | corregido |
| city-140 | Carrito de limpieza | corregido |
| city-141 | Máquina lustradora de pisos | sin observaciones |
| city-169 | Alambrado tejido | corregido |
| city-173 | Medidor de gas domiciliario | corregido |
| city-204 | Horno de barro | sin observaciones |
| city-231 | Garita de vigilancia | sin observaciones |
| city-384 | Rejilla pluvial urbana | corregido |
| city-385 | Boca de tormenta | corregido |
| city-422 | Torre de avistamiento | sin observaciones |
| city-423 | Telescopio público | sin observaciones |
| city-429 | Macizo de flores | corregido |
| city-441 | Hotel de insectos | corregido |
| city-522 | Atril de sala de conferencias | sin observaciones |
| city-523 | Torno de acceso a biblioteca | sin observaciones |
| city-542 | Puerta moderna de nogal | sin observaciones |
| city-544 | Puerta doble francesa | sin observaciones |
| city-545 | Puerta doble de madera | sin observaciones |
| city-548 | Puerta de servicio metálica | sin observaciones |

## Cómo actualizar este corte

1. Al cerrar un lote, correr `python -I tools/inventory_report.py`. El script cruza IDs, archivos y prefabs, y lista brechas y revisiones abiertas.
2. Copiar la tabla y las brechas, y actualizar la fecha, el paso y las rutas de validación.
3. El manifiesto y la evidencia de cada corrida prevalecen sobre este corte.
