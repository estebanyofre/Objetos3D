# Plan de producción del catálogo (documento de traspaso)

Este archivo conserva el plan por familias y los hitos de producción. Para retomar el trabajo, empezá por [CONTINUAR.md](CONTINUAR.md) y contrastá el [inventario verificado](INVENTARIO-VERIFICADO.md) con el manifiesto. El detalle con evidencia de cada paso está en [REGISTRO.md](REGISTRO.md).

Los cortes fechados de este archivo documentan el estado histórico de cada lote.

## Pedido vigente del usuario (2026-11-07)

> "se tiene que armar el catalogo en el archivo index.html para poder ver los objetos. gpt-6.1 sol dijo que no
> tenian la calidad suficiente los objetos. armar los 520 objetos y agregarlos al catalogo y a una escena para poder
> verlos. usar el plugin de blender y de unity y unity cli. recordar que tiene que tener calidad AAA y realistas con
> texturas 2k y 4k" — y: "dejar registro en los archivos md para poder continuar y revisar con otro modelo".

- El inventario real tiene **540 entradas** (`prompt.md`), más **30 variantes** de puertas y ventanas (city-541 a city-570) agregadas por otra sesión en `tools/door_variants.py`, `window_variants.py` y `picture_window_variants.py`.
- El dictamen crítico mencionado por el usuario es [DICTAMEN-AAA.md](evidencias/paso-13-auditoria/DICTAMEN-AAA.md) (pasos 13 y 14).
- El lote de vegetación del 10 de noviembre agrega 24 ejemplares, del 571 al 594. El generador `tools/vegetation.py` usa las especies y escalas de `tools/vegetation_specs.py` y crea los atlas propios con `tools/vegetation_materials.py`. [Registro del paso 49](REGISTRO.md#paso-49-vegetación-para-primera-persona--2026-11-10)

## Ambientación urbana, city-595–654

El lote agrega bolsas y acumulaciones, papeles sueltos, hojarasca, residuos, musgo, muros con grafitis y accesorios para patios cerveceros. La lista de IDs y las descripciones se mantienen en `tools/environment_specs.py`. El filtro **Suciedad** reúne las 60 fichas en el catálogo.

Para reconstruirlo en Windows, con la biblioteca PBR del proyecto preparada, ejecutá `./tools/download_environment.ps1` para obtener los fotoescaneos y mapas CC0 y `./tools/environment_prints.ps1` para los impresos. `./tools/produce_environment.ps1` genera los modelos, prepara el visor, guarda los renders y ejecuta la validación de ambos proyectos de Unity. Usá `-Stage Build`, `Prepare`, `Review`, `URP` o `HDRP` para repetir una etapa. `-ChangedIds` limita las reconstrucciones y exportaciones a los IDs corregidos. El ensayo de Unity genera `PatioCervecero.unity` en cada proyecto.

## Náutica y costa, city-655–670

Cuatro embarcaciones, dos boyas laterales, una marina modular, tramos de costa y accesorios. Las referencias, la línea de agua, la reconstrucción y el uso en Unity están en [NÁUTICA Y COSTA](NAUTICA-Y-COSTA.md). El generador `tools/nautical.py` usa la biblioteca PBR compartida y fuentes CC0 nativas 4K para superficies principales.

## Herramientas: plugins y CLI

| Herramienta | Estado comprobado el 2026-11-07 | Uso |
|---|---|---|
| Blender 5.2 CLI (`blender -b --factory-startup --python ...`) | Funciona | Todo el modelado, la conversión de texturas, las exportaciones y las miniaturas |
| Plugin MCP de Blender (`blender_mcp.py` en el perfil de usuario de Blender 5.2) | Instalado; el servidor `blender-mcp.exe` está corriendo | Esta sesión de Claude Code no tiene herramientas MCP conectadas, así que no se pudo usar. Para usarlo, agregar el servidor MCP a la configuración de Claude Code |
| Unity 6000.6.9f1 CLI (`Unity.exe -batchmode -projectPath ... -executeMethod ...`) | Funciona | Importación, prefabs, validación U1, escenas y capturas |
| Plugin MCP de Unity (skill `unity-mcp-skill`) | El paquete MCP **no está instalado** en `unity/URP` ni en `unity/HDRP` (no figura en `Packages/manifest.json`), y no hay herramientas MCP conectadas | Para usarlo, instalar el paquete MCP for Unity en los proyectos y conectar el servidor |
| Editor de Unity abierto por el usuario | El proyecto URP estaba abierto (existe `unity/URP/Temp/UnityLockfile`) | Mientras esté abierto, la CLI solo puede trabajar sobre HDRP. Hay que cerrar el editor para validar URP por CLI |

## Estrategia de calidad (AAA, texturas realistas 2K/4K)

1. **Fotoescaneos CC0 de Poly Haven** cuando existe un modelo que es exactamente el objeto pedido: el modelo, sus mapas y su escala son fotográficos y reales. Se convierten al estándar del proyecto (`tools/polyhaven_assets.py`). Resolución: 4K para módulos arquitectónicos y piezas grandes, 2K para props.
2. **Modelado procedural por familias** en Blender con la biblioteca de materiales fotoescaneados (`tools/pbr.py`: ambientCG 2K/4K, desgaste, UV a escala real ≥1024 px/m, bisel, normales ponderadas y LOD). Es el método del piloto.
3. **Revisión obligatoria por asset**: miniatura, vista general y cercana a 1,65 m, y comparación con el estándar. El resultado (Pasa / No pasa / No demostrado) se registra en el manifiesto y en `ESTADO.md`. **Nada se aprueba sin revisión**, y una exportación nueva deja el asset sin revisar.
4. **Límite honesto:** los vehículos, los edificios completos y los equipos con mucho detalle mecánico difícilmente lleguen a AAA con generación procedural. Quedan marcados para modelado dedicado y no se rebaja el estándar para completar la cantidad.

## Lotes

| Lote | IDs | Fuente / método | Estado |
|---|---|---|---|
| Piloto | 001, 017, 029, 041, 042, 064, 066, 067, 176, 177, 273, 297, 298, 474, 477, 481–486 (21) | Procedural + CC0 | Exportado; dictamen en el paso 13/14; falta U2 |
| Variantes de aberturas | 541–570 (30) | Procedural (otra sesión) | Ver código en `tools/*_variants.py`; sin registro en REGISTRO.md al 2026-11-07 |
| **PH-1** | 011, 012, 018, 023, 030, 031, 032, 035, 037, 038, 039, 040, 043, 044, 059, 065, 068, 071, 106, 107, 108, 111, 115, 138, 147, 157, 169, 179, 182, 183, 189, 193, 197, 198, 199, 205, 338, 361, 383, 388, 390, 406, 411, 437, 438, 439, 450, 456, 502 (49) | Poly Haven, mapeo en `tools/polyhaven_assets.py` | **Exportado y revisado (paso 15).** Se descartaron 11 coincidencias, que volvieron a pendiente: 049, 055, 086, 090, 097, 102, 180, 195, 233, 410 y 461 (motivos en REGISTRO, paso 15) |
| PR-A Arquitectura modular | 487–495 (9) | Procedural (`tools/modular.py`) | **Exportado y revisado (paso 16)** |
| PR-B Señalética | 095, 135, 175, 230, 238, 239, 306, 307, 345–354, 402, 403, 424, 425 (22) | Procedural + atlas propios (`tools/signs.py`, `tools/signs_atlas.py`) | **Exportado y revisado (paso 17)** |
| PR-C Vialidad y pavimentos | 235, 236, 240, 321–337 (sin 338), 339, 384–387, 389, 399, 400 (28) | Procedural (`tools/roads.py`) con asfalto y hormigón 4K y pintura vial | **Exportado y revisado (paso 19)** |
| **PR-D/E** Electrodomésticos, electrónica, baño y cocina | 014–016, 024, 033, 034, 046–058, 060–063, 070, 072–080, 150–156 (40) | Procedural (`tools/household.py`) con atlas de paneles impresos (`tools/appliance_atlas.py`) | **Exportado y revisado (paso 20)**. 049 y 055 (descartados de PH-1) se hicieron aquí |
| **PR-F** Mobiliario interior | 008–010, 019–022, 025–028, 036, 045, 069, 146, 158, 159, 511–524 (31; 007 lo hizo otra sesión) | Procedural (`tools/furniture.py`) | **Exportado y revisado (paso 21)** |
| **PR-G1** Acceso, circulación e incendio | 081–094, 096–103 (22) | Procedural (`tools/building.py`) | **Exportado y revisado (paso 22)** |
| **PR-G2** Servicios, envolvente y equipamiento de edificio | 104, 105, 109, 110, 112–114, 116–134, 136, 137, 139–145, 148, 149, 160 (38) | Procedural (`tools/building_services.py`) | **Exportado y revisado (paso 23)** |
| **PR-H1** Cercos, servicios domiciliarios, techos y plantas | 166–168, 170–174, 178, 180, 181, 184–188, 190–192, 194–196 (22) | Procedural (`tools/neighborhood.py`) con hojas en atlas LeafSet y recorte alfa | **Exportado y revisado (paso 24)**. 180 y 195 (descartados de PH-1) se hicieron aquí |
| **PR-H2** Patio, pileta, mascotas, residuos y seguridad | 200–204, 206–221, 229, 231–234, 237 (27) | Procedural (`tools/neighborhood.py`) | **Exportado y revisado (paso 25)**. 233 (descartado de PH-1) se hizo aquí |
| **PR-I** Edificios completos | 161–165, 241–269 (34) | Procedural (`tools/buildings.py` + `tools/facade.py`) | **Exportado y revisado (paso 37); fachadas con vanos reales (paso 44)** |
| **PR-J** Vehículos | 222–228, 275–288, 299, 313, 314, 371–379 (33) | Procedural (`tools/vehicles.py`) | **Exportado y revisado (paso 36)** |
| **PR-K1** Parque: portal, senderos, puentes, servicios y miradores | 401, 404, 405, 407–410, 412–423 (19) | Procedural (`tools/park.py`) | **Exportado y revisado (paso 26)**. 410 (descartado de PH-1) se hizo aquí |
| **PR-K2** Parque: arte, jardín, agua, fauna y casetas | 426–436, 440–449 (21) | Procedural (`tools/park.py`) | **Exportado y revisado (paso 29)** |
| **PR-K3** Parque: herramientas, riego, iluminación, gimnasio y juegos | 451–455, 457–473, 475, 476, 478–480 (27) | Procedural (`tools/park.py`) | **Exportado y revisado (paso 30)**. 461 (descartado de PH-1) se hizo procedural |
| **PR-L** Comercio, mobiliario urbano, avenida y ciudad | 013, 270–274, 289–320, 340–398, 496–540 (91) | Procedural (`commerce.py`, `street.py`, `avenue.py`, `cityworks.py`) | **Exportado y revisado (pasos 32 a 35)** |

Los rangos de los lotes pendientes son una propuesta de agrupación por familia. Antes de producir un lote, verificar que sus IDs sigan pendientes en `manifest.json`. Algunos rangos incluyen IDs que ya resolvió PH-1; la lista exacta de pendientes está en la sección "Pendientes" de `ESTADO.md`.

## Cómo continuar (procedimiento por lote)

1. **Descargar las fuentes CC0** con evidencia SHA-256:
   - Modelos: `python -I tools/polyhaven_assets.py descargar <evidencia.json> [ids]`.
   - Texturas: `python -I tools/download_textures.py ...`.
2. **Construir los assets:** `blender -b --factory-startup --python tools/catalog.py -- --id N [--id M ...]`. Genera `.blend`, FBX con LOD0/1/2, miniatura y la entrada del manifiesto.
3. **Perfilar materiales y triángulos:** `blender -b --factory-startup --python tools/profile_materials.py`.
4. **Verificar los FBX:** `blender -b --factory-startup --python tools/verify_fbx.py -- <evidencia.json>`.
5. **Revisar visualmente:** `tools/render_review.py` (vista general y cercana a 1,65 m). Después registrar el dictamen por asset en `tools/record_quality.py` (VERDICTS) o en un registro por lote.
6. **Validar en Unity:**
   - Comando: `Unity.exe -batchmode -projectPath unity/HDRP -executeMethod CityCatalog.Editor.CityCatalogTools.ImportAndValidate`. Repetir con URP cuando el editor esté cerrado.
   - Variables de entorno: `CITY_ASSET_IDS` (lista de IDs) y `CITY_EVIDENCIA` (carpeta de evidencia).
7. **Ver el resultado:**
   - En la web: `Catalogo/index.html`, servido con `ver-catalogo.cmd`, con un visor 3D por ficha.
   - En Unity: escena de exhibición (menú `Ciudad > Crear sala de exhibición`).
8. **Registrar:** un paso nuevo en REGISTRO.md con las evidencias, este archivo actualizado y `ESTADO.md` regenerado (lo hace `catalog.save`).

## Puntos para revisar con otro modelo

- Que cada modelo de Poly Haven corresponda al objeto pedido y a una ciudad contemporánea neutra. Algunos tienen estética vintage o rótulos en coreano; cada caso queda anotado en su dictamen.
- Que las medidas reales del manifiesto coincidan con el objeto (`dimensions`).
- Que en Unity los materiales con recorte alfa (hojas) se vean bien en URP y HDRP.

## Estado al cierre del paso 39 (2026-11-08)

- **Inventario completo:** 570 de 570 fichas construidas; 0 pendientes. city-193 se rehízo procedural (paso 38).
- **Calidad:** 513 Pasa, 0 No pasa, 21 No demostrado y 36 sin revisar. **Aprobados: 0** (falta U2).
- **Unity:** HDRP 570 y URP 570 prefabs (0 y 0 con problemas).
- **Disco:** ningún `.blend` empaqueta texturas. Lo hace `catalog.py` desde el paso 32, y en el paso 40 se convirtieron los anteriores (32 GB liberados). Ver REGISTRO, pasos 32 a 40.
- **Siguiente:**
  1. Revisión humana de las 159 fichas nuevas y de las 13 corregidas.
  2. Recorrido jugable U2.

## Estado al cierre del paso 31 (2026-11-08)

- **Revisión humana:** se atendieron las tres observaciones abiertas (122, 384 y 385). Quedan 11 sin observaciones y 13 corregidas para volver a revisar; ninguna observación abierta.
- **Unity:** HDRP 412 y URP 411 prefabs, 0 con problemas. Exportados, calidad y pendientes sin cambios desde el paso 30.
- **Siguiente:** PR-L.

## Estado al cierre del paso 30 (2026-11-08)

- **Exportados:** 382 de los 540 IDs del inventario, más las 30 variantes (412 en total). La categoría **Parque** está completa (401–480).
- **Calidad:** 354 Pasa, 1 No pasa (193), 21 No demostrado y 36 sin revisar. **Aprobados: 0** (falta U2).
- **Unity:** HDRP 412 y URP 411 prefabs, 0 con problemas.
- **Revisión humana:** sin cambios desde el paso 29: 11 sin observaciones, 10 corregidas para volver a revisar y 3 observaciones abiertas (122, 384 y 385).
- **Pendientes:** 158 IDs: 013, 161, 162, 163, 164, 165, 222, 223, 224, 225, 226, 227, 228, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 295, 296, 299, 300, 301, 302, 303, 304, 305, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 340, 341, 342, 343, 344, 355, 356, 357, 358, 359, 360, 362, 363, 364, 365, 366, 367, 368, 369, 370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 391, 392, 393, 394, 395, 396, 397, 398, 496, 497, 498, 499, 500, 501, 503, 504, 505, 506, 507, 508, 509, 510, 525, 526, 527, 528, 529, 530, 531, 532, 533, 534, 535, 536, 537, 538, 539, 540.
- **Siguiente:** las observaciones abiertas (122, 384 y 385) y después PR-L.

## Estado al cierre del paso 29 (2026-11-08)

- **Exportados:** 355 de los 540 IDs del inventario, más las 30 variantes (385 en total).
- **Calidad:** 327 Pasa, 1 No pasa (193), 21 No demostrado y 36 sin revisar. **Aprobados: 0** (falta U2).
- **Unity:** HDRP 385 y URP 384 prefabs, 0 con problemas.
- **Revisión humana:** 11 sin observaciones, 10 corregidas para volver a revisar y 3 observaciones abiertas (122, 384 y 385).
- **Poly Haven:** `polyhaven_assets.py` usa la opacidad real cuando el glTF marca alfa sobre un JPG sin canal alfa. Afectaba a 035, 107, 169 y 193.
- **Pendientes:** 185 IDs: 013, 161, 162, 163, 164, 165, 222, 223, 224, 225, 226, 227, 228, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 295, 296, 299, 300, 301, 302, 303, 304, 305, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 340, 341, 342, 343, 344, 355, 356, 357, 358, 359, 360, 362, 363, 364, 365, 366, 367, 368, 369, 370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 391, 392, 393, 394, 395, 396, 397, 398, 451, 452, 453, 454, 455, 457, 458, 459, 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471, 472, 473, 475, 476, 478, 479, 480, 496, 497, 498, 499, 500, 501, 503, 504, 505, 506, 507, 508, 509, 510, 525, 526, 527, 528, 529, 530, 531, 532, 533, 534, 535, 536, 537, 538, 539, 540.
- **Siguiente:** las observaciones abiertas y después PR-K3.

## Estado al cierre del paso 28 (2026-11-08)

- **Exportados:** 334 de los 540 IDs del inventario, más las 30 variantes 541–570 (364 en total). **Pendientes:** 206 (lista en el cierre del paso 26; no cambió).
- **Unity:** HDRP 364 y URP 363 prefabs, 0 con problemas. El estado U1 de cada asset está en el manifiesto (`tools/record_engine_status.py`).
- **Revisión humana:** se atendieron 17 observaciones del usuario. 16 fichas están en **corregido** (revisar de nuevo) y el torno 523 quedó "Sin observaciones". Ver REGISTRO, paso 28.
- **Documentación de traspaso:** el punto de entrada es [CONTINUAR.md](CONTINUAR.md). La cobertura por ID está en [INVENTARIO-VERIFICADO.md](INVENTARIO-VERIFICADO.md), que se regenera con `tools/inventory_report.py`, y el procedimiento en [FLUJO-DE-ASSETS.md](FLUJO-DE-ASSETS.md).
- **Siguiente:** que el usuario revise las fichas corregidas; después, PR-K2.

## Estado al cierre del paso 26 (2026-11-08)

- **Exportados:** 334 de los 540 IDs del inventario, más las 30 variantes 541–570.
- **Calidad:** 306 **Pasa**, 1 **No pasa** (193), 21 **No demostrado** y 36 **sin revisar**. **Aprobados: 0** (falta U2 y URP).
- **Unity HDRP:** 364 prefabs, 0 con problemas. **URP (paso 27):** 363 prefabs, 0 con problemas (todos los exportados menos 193). El estado de cada asset en el manifiesto lo actualiza `tools/record_engine_status.py` con las validaciones.
- **Medidas:** `catalog.build` y `verify_fbx` miden sobre los vértices reales (`tools/measure_dimensions.py`). Antes, la caja local de los objetos girados inflaba las medidas; se corrigieron 27 assets del manifiesto.
- **Pendientes:** 206 IDs: 013, 161, 162, 163, 164, 165, 222, 223, 224, 225, 226, 227, 228, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 295, 296, 299, 300, 301, 302, 303, 304, 305, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 340, 341, 342, 343, 344, 355, 356, 357, 358, 359, 360, 362, 363, 364, 365, 366, 367, 368, 369, 370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 391, 392, 393, 394, 395, 396, 397, 398, 426, 427, 428, 429, 430, 431, 432, 433, 434, 435, 436, 440, 441, 442, 443, 444, 445, 446, 447, 448, 449, 451, 452, 453, 454, 455, 457, 458, 459, 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471, 472, 473, 475, 476, 478, 479, 480, 496, 497, 498, 499, 500, 501, 503, 504, 505, 506, 507, 508, 509, 510, 525, 526, 527, 528, 529, 530, 531, 532, 533, 534, 535, 536, 537, 538, 539, 540.

### Siguiente lote recomendado (desde el paso 26)

1. **PR-K2** y **PR-K3** en `tools/park.py`. Después de cada lote, importar en HDRP y en URP (correr `Preparar.ps1` si cambió `unity/Shared`) y actualizar el estado con `tools/record_engine_status.py`.
2. **Recorrido jugable U2** en URP y HDRP con un conjunto representativo: es lo que falta para aprobar assets.
3. **Rehacer city-193** con `leaf_cloud()` y `branches()`, por debajo de 150.000 triángulos.
4. **PR-L**; por último **PR-I** y **PR-J**.

## Estado al cierre del paso 25 (2026-11-08)

- **Exportados:** 315 de los 540 IDs del inventario, más las 30 variantes 541–570. PR-H (barrio y exteriores) está completo.
- **Calidad:** 287 **Pasa**, 1 **No pasa** (193), 21 **No demostrado** y 36 **sin revisar**. **Aprobados: 0** (falta U2 y URP).
- **Unity HDRP:** 345 prefabs, 0 con problemas. **URP:** pendiente.
- **Herramientas nuevas en `tools/neighborhood.py`:** `fabric()` (telas), `joined_cutter()`, `shrub()` (arbusto parametrizado), `leaf_cloud()`, `branches()`, `sweep()` y `torus()`.
- **Pendientes:** 225 IDs: 013, 161, 162, 163, 164, 165, 222, 223, 224, 225, 226, 227, 228, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 295, 296, 299, 300, 301, 302, 303, 304, 305, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 340, 341, 342, 343, 344, 355, 356, 357, 358, 359, 360, 362, 363, 364, 365, 366, 367, 368, 369, 370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 391, 392, 393, 394, 395, 396, 397, 398, 401, 404, 405, 407, 408, 409, 410, 412, 413, 414, 415, 416, 417, 418, 419, 420, 421, 422, 423, 426, 427, 428, 429, 430, 431, 432, 433, 434, 435, 436, 440, 441, 442, 443, 444, 445, 446, 447, 448, 449, 451, 452, 453, 454, 455, 457, 458, 459, 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471, 472, 473, 475, 476, 478, 479, 480, 496, 497, 498, 499, 500, 501, 503, 504, 505, 506, 507, 508, 509, 510, 525, 526, 527, 528, 529, 530, 531, 532, 533, 534, 535, 536, 537, 538, 539, 540.

### Siguiente lote recomendado (desde el paso 25)

1. **Unity URP:** correr `Preparar.ps1` y después `ImportAndShowroom` con los exportados menos 193.
2. **Rehacer city-193** con `leaf_cloud()` y `branches()`, por debajo de 150.000 triángulos.
3. **PR-K (parque)** y **PR-L (comercio y mobiliario urbano)**; por último **PR-I** (edificios) y **PR-J** (vehículos).

## Estado al cierre del paso 24 (2026-11-08)

- **Exportados:** 288 de los 540 IDs del inventario (los 266 de los pasos 15 a 23 más los 22 de PR-H1), más las 30 variantes 541–570.
- **Calidad** (ESTADO.md): 260 **Pasa**, 1 **No pasa** (193), 21 **No demostrado** (piloto) y 36 **sin revisar** (002–007 y 541–570). **Aprobados: 0** (falta U2 y URP).
- **Unity HDRP:** 318 prefabs, 0 con problemas.
- **Unity URP:** el editor ya no está abierto. `unity/Shared` tiene cambios de otra sesión más nuevos que `unity/URP` (`CityCatalogTools.cs`, `CityPlayer.cs`), así que hay que correr `Preparar.ps1` antes de `ImportAndShowroom`.
- **Hojas con recorte alfa:** materiales `hoja_*` con `alpha_clip` en `pbr.LIBRARY`. Los objetos de hojas llevan `keep_uv` (UV del atlas) y `foliage` (LOD por raleo, no por decimado). Para plantas nuevas, usar `leaf_cloud()` y `branches()` de `tools/neighborhood.py`.
- **Aros:** no usar `geo.ring()` para piezas repetidas. Su `tube_path` subdivide cada punto, y 19 aros daban 124.000 triángulos; usar `neighborhood.torus()`.
- **Pendientes:** 252 IDs: 013, 161, 162, 163, 164, 165, 200, 201, 202, 203, 204, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228, 229, 231, 232, 233, 234, 237, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 295, 296, 299, 300, 301, 302, 303, 304, 305, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 340, 341, 342, 343, 344, 355, 356, 357, 358, 359, 360, 362, 363, 364, 365, 366, 367, 368, 369, 370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 391, 392, 393, 394, 395, 396, 397, 398, 401, 404, 405, 407, 408, 409, 410, 412, 413, 414, 415, 416, 417, 418, 419, 420, 421, 422, 423, 426, 427, 428, 429, 430, 431, 432, 433, 434, 435, 436, 440, 441, 442, 443, 444, 445, 446, 447, 448, 449, 451, 452, 453, 454, 455, 457, 458, 459, 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471, 472, 473, 475, 476, 478, 479, 480, 496, 497, 498, 499, 500, 501, 503, 504, 505, 506, 507, 508, 509, 510, 525, 526, 527, 528, 529, 530, 531, 532, 533, 534, 535, 536, 537, 538, 539, 540.

### Siguiente lote recomendado (desde el paso 24)

1. **PR-H2** (27 IDs de patio, pileta, mascotas, residuos y seguridad), en `tools/neighborhood.py` con las mismas primitivas.
2. **Unity URP:** correr `Preparar.ps1` y después `ImportAndShowroom` con los exportados menos 193.
3. **Rehacer city-193:** el árbol ahora se puede hacer con `leaf_cloud()` y `branches()`, por debajo de 150.000 triángulos.
4. **PR-K (parque)**, después **PR-L**, y por último **PR-I** y **PR-J**, que necesitan modelado dedicado.

## Estado al cierre de la sesión del 2026-11-07 (pasos 15 a 23)

- **Exportados:** 266 de los 540 IDs del inventario, más las 30 variantes 541–570:
  - 21 del piloto, 49 de PH-1, 9 de PR-A, 22 de PR-B, 28 de PR-C, 40 de PR-D/E, 31 de PR-F, 22 de PR-G1 y 38 de PR-G2.
  - 6 piezas de entrada (002–007, de otra sesión).
- **Calidad** (ESTADO.md):
  - 238 **Pasa**, 1 **No pasa** (city-193) y 21 del piloto en "No demostrado".
  - 36 **sin revisar** (002–007 y 541–570).
  - **Aprobados: 0** (falta U2 y URP).
- **Unity HDRP:** sala de exhibición con cielo; validación U1 y capturas por lote (`paso-18-sala`, `paso-20` a `paso-23`). La regla de materiales sin textura exceptúa los físicos de `pbr.PLAIN`; si se agrega uno nuevo, sumarlo en `CityCatalogValidation.cs`.
- **Unity URP:** pendiente mientras el editor URP del usuario siga abierto. Pasos:
  1. Cerrar el editor.
  2. Correr `unity/Preparar.ps1`.
  3. Correr `ImportAndShowroom` con `CITY_ASSET_IDS` = exportados menos 193.
- **Git:** un commit por lote, **solo código y registro** (decisión del usuario del 2026-11-07).
  - `.gitignore` excluye la caché de Unity, `Catalogo/assets/**/*.blend|*.fbx|*.glb`, `Catalogo/textures/`, `descargas/` (salvo `ph-api`), `unity/*/Assets/City/Generated/` y los `.log`.
  - Esos binarios se regeneran con los scripts. El commit `Iniciar` del usuario los conserva en el historial.
  - Antes de commitear, no incluir archivos en curso de otra sesión que trabaje en el mismo repositorio.
- **Pendientes:** 274 IDs: 013, 161, 162, 163, 164, 165, 166, 167, 168, 170, 171, 172, 173, 174, 178, 180, 181, 184, 185, 186, 187, 188, 190, 191, 192, 194, 195, 196, 200, 201, 202, 203, 204, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228, 229, 231, 232, 233, 234, 237, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 295, 296, 299, 300, 301, 302, 303, 304, 305, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 340, 341, 342, 343, 344, 355, 356, 357, 358, 359, 360, 362, 363, 364, 365, 366, 367, 368, 369, 370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 391, 392, 393, 394, 395, 396, 397, 398, 401, 404, 405, 407, 408, 409, 410, 412, 413, 414, 415, 416, 417, 418, 419, 420, 421, 422, 423, 426, 427, 428, 429, 430, 431, 432, 433, 434, 435, 436, 440, 441, 442, 443, 444, 445, 446, 447, 448, 449, 451, 452, 453, 454, 455, 457, 458, 459, 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471, 472, 473, 475, 476, 478, 479, 480, 496, 497, 498, 499, 500, 501, 503, 504, 505, 506, 507, 508, 509, 510, 525, 526, 527, 528, 529, 530, 531, 532, 533, 534, 535, 536, 537, 538, 539, 540.

### Siguiente lote recomendado

1. **Rehacer city-193:** otro árbol de Poly Haven más liviano, o reducción a ≤150.000 triángulos con tarjetas de hojas.
2. **PR-H (barrio y exteriores)** o **PR-K (parque)**: usar Poly Haven para plantas y rocas cuando el modelo corresponda; si no, generadores nuevos. Hay primitivas en `household.py` (`lathe`, `loft`, `decal`, `merge`, `cut`, `slots`), `furniture.py` (`caster`, `text_mesh`, `frame_rect`, `pleated`) y `building.py` (`arc_wall`, `railing`).
3. **Revisar con dictamen los 36 sin revisar** (002–007 y 541–570) e importarlos en HDRP.
4. **PR-I (edificios) y PR-J (vehículos):** son los de mayor riesgo para AAA procedural; evaluar modelado dedicado.

### Comandos para continuar un lote procedural nuevo

1. Escribir el generador `tools/<familia>.py` con `BUILDERS`/`DESCRIPTIONS` y conectarlo en `catalog.build`, igual que `roads.py`.
2. Probar sin tocar el manifiesto: `blender -b --factory-startup --python tools/build_preview.py -- <ids>`.
3. Revisar con la hoja `tools/thumb_grid.py` y las vistas cercanas `tools/render_review.py`.
4. Construir: `blender -b --factory-startup --python tools/catalog.py -- --id N ...`.
5. Después correr `profile_materials.py`, `verify_fbx.py`, `labels.py` y `export_web.py -- --id N ...`.
6. Registrar el dictamen en `tools/record_quality_lotes.py` (con Blender, porque importa los generadores) y seguir con Unity (pasos 6 a 8 del procedimiento de arriba).
7. Para rearmar la sala y capturar sin reimportar: `-executeMethod CityCatalog.Editor.CityCatalogShowroom.ShowroomOnly`, con `CITY_ASSET_IDS` limitado a los IDs que se quieren capturar.
8. `tools/render_review.py` necesita rutas absolutas en `thumb_grid.py` para armar hojas con PNG de revisión. Para objetos chicos, agregar la cámara en `CLOSE`.
