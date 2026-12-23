# Registro de trabajo — rehacer el piloto con calidad AAA

Cada paso tiene fecha, qué se hizo, cómo se hizo (script o comando), resultado y evidencia guardada en `evidencias/`. Los pasos no se reescriben: si algo se corrige, se agrega un paso nuevo que lo explica.

| Paso | Fecha | Tema | Resultado |
|---|---|---|---|
| 1 | 2026-11-06 | Auditoría técnica del piloto anterior | 21 de 21 **No pasa** |
| 2 | 2026-11-06 | Decisión de la fuente de texturas | Texturas CC0 descargadas (decisión del usuario) |
| 3 | 2026-11-06 | Búsqueda y selección de texturas | 17 materiales elegidos |
| 4 | 2026-11-06 | Descarga de texturas y modelos CC0 | 15 texturas y 5 plantas, con checksums |
| 5 | 2026-11-06 | Biblioteca PBR procesada | 21 materiales con textura y 3 físicos sin textura; 2 correcciones |
| 6 | 2026-11-06 | Reconstrucción de los 21 assets | Exportados y verificados; LOD0/1/2 y UV a escala real |
| 7 | 2026-11-06 | Primera revisión visual con cielo físico | 12 defectos encontrados; ninguno pasa todavía |
| 8 | 2026-11-06 | Correcciones de la primera revisión | Normales, desgaste, cama, sillón, baldes, calesita, encuadre |
| 9 | 2026-11-06 | Reconstrucción y revisión AAA final | 16 Pasa, 5 No pasa |
| 10 | 2026-11-06 | Importación y validación en Unity URP y HDRP | 21 de 21 sin problemas (U1); capturas en motor |
| 11 | 2026-11-06 | Rehacer los 5 que no pasaban | 21 de 21 Pasa; U1 de nuevo sin problemas en URP y HDRP |
| 12 | 2026-11-06 | Reubicar los muebles de la escena piloto | Casa de 2 ambientes; 0 superposiciones en URP y HDRP; control probado con fallas a propósito |
| 13–14 | 2026-11-07 | Auditoría crítica AAA y corrección de tapicería | Ver pasos 13 y 14 |
| 15–19 | 2026-11-07 | Lotes PH-1, PR-A, PR-B y PR-C, visor 3D y sala de exhibición HDRP | 128 assets en la sala; 107 Pasa, 1 No pasa |
| 20 | 2026-11-07 | Lote PR-D/E: cocina, baño, electrodomésticos y equipos de red (40 IDs) | 40 Pasa; HDRP 168 prefabs sin problemas; cielo en la sala |
| 21 | 2026-11-07 | Lote PR-F: mobiliario interior (31 IDs) | 31 Pasa; HDRP 199 prefabs sin problemas |
| 22 | 2026-11-07 | Lote PR-G1: acceso, circulación e incendio (22 IDs) | 22 Pasa; HDRP 221 prefabs sin problemas |
| 23 | 2026-11-07 | Lote PR-G2: servicios, envolvente, estructura y equipamiento (38 IDs) | 38 Pasa; HDRP 296 prefabs sin problemas |
| 24 | 2026-11-08 | Lote PR-H1: cercos, portones, servicios domiciliarios, techos y plantas (22 IDs) | 22 Pasa; HDRP 318 prefabs sin problemas; hojas con recorte alfa y LOD de follaje |
| 25 | 2026-11-08 | Lote PR-H2: patio, pileta, mascotas, residuos y seguridad (27 IDs) | 27 Pasa; HDRP 345 prefabs sin problemas; PR-H completo |
| 26 | 2026-11-08 | Lote PR-K1: portal, senderos, puentes, servicios y miradores del parque (19 IDs) | 19 Pasa; HDRP 364 prefabs sin problemas; medidas reales en todo el catálogo |
| 27 | 2026-11-08 | Unity URP: importación y validación U1 de todo el catálogo | URP 363 prefabs sin problemas; estado de motor en el manifiesto |
| 28 | 2026-11-08 | Revisión humana: 17 fichas atendidas, estado "corregido", física y documentación de traspaso | HDRP 364 y URP 363 sin problemas; 16 fichas para volver a revisar |
| 29 | 2026-11-08 | Lote PR-K2: arte, jardín, agua, fauna y casetas (21 IDs) y segunda vuelta de revisión humana | 21 Pasa; HDRP 385 y URP 384 sin problemas; alfa real de Poly Haven |
| 30 | 2026-11-08 | Lote PR-K3: herramientas, riego, iluminación, gimnasio y juegos (27 IDs); Parque completo | 27 Pasa; HDRP 412 y URP 411 sin problemas |
| 31 | 2026-11-08 | Revisión humana: huecos reales en el tragaluz, la rejilla pluvial y la boca de tormenta | 3 fichas en "corregido"; HDRP 412 y URP 411 sin problemas |
| 32 | 2026-11-08 | Lote PR-L1: comercio e interiores (16 IDs, incluye 013) | Blender sin problemas |
| 33 | 2026-11-08 | Lote PR-L2: mobiliario urbano (15 IDs) | Blender sin problemas |
| 34 | 2026-11-08 | Lote PR-L3: avenida (31 IDs) | Blender sin problemas |
| 35 | 2026-11-08 | Lote PR-L4: ciudad, obra, monumentos, ferrocarril y obras civiles (29 IDs) | Blender sin problemas |
| 36 | 2026-11-08 | Lote PR-J: vehículos (33 IDs, incluye el food truck 299) | Blender sin problemas |
| 37 | 2026-11-08 | Lote PR-I: edificios completos (34 IDs) | Blender sin problemas |
| 38 | 2026-11-08 | city-193 rehecho procedural (jacarandá de ≈70 000 triángulos) | Blender sin problemas |
| 39 | 2026-11-08 | Importación en Unity de los 159 IDs nuevos; inventario completo | HDRP 570 y URP 570 prefabs, 0 con problemas |
| 40 | 2026-11-08 | Texturas de los `.blend` por ruta relativa en todo el catálogo | 32,16 GB → 0,40 GB; D: de 16 a 45 GB libres |
| 41 | 2026-11-08 | Catálogo exportable como paquete UPM de Unity (URP y HDRP) | Instalado en un proyecto URP vacío: 570 prefabs cargados, 0 scripts faltantes, 0 materiales faltantes, 0 shaders con error y 0 mallas faltantes |
| 44 | 2026-11-08 | Fachadas con vanos reales en los 34 edificios del lote PR-I | Blender sin problemas; HDRP 570 prefabs, 0 con problemas y física OK; URP pendiente (editor abierto) |
| 45 | 2026-11-09 | Revisión AAAA de los 34 edificios: desgaste con calcos, tejas reales y correcciones | Blender sin problemas; URP y HDRP 570 prefabs, 0 con problemas, física 34/34 |
| 46 | 2026-11-09 | Modo construcción de casas al estilo de los Sims 4: flechas para empujar muros, giro de ambientes, cuentagotas, pintura arrastrando y atajos con letras | URP: 46 de 46 comprobaciones del modo construcción; la prueba con ratón queda pendiente |
| 47 | 2026-11-09 | Paquete UPM 1.1.0 (URP) con el constructor de casas | Instalado en un proyecto URP vacío: 570 prefabs sin faltantes; constructor 70 + 46 comprobaciones OK, casas publicadas en `Assets/Ciudad/Casas` |
| 48 | 2026-11-10 | Etiquetas múltiples y filtros por categoría en el catálogo web | 570/570 fichas etiquetadas con vocabulario cerrado; filtros combinables y búsqueda por etiqueta; 13 pruebas de filtrado OK; estructura del manifest documentada |
| 49 | 2026-11-10 | Vegetación para primera persona (571–594) | 24 modelos con tres LOD, GLB y prefabs. U1 y recorrido automatizado U2 en URP y HDRP. |

---

## Paso 1 — Auditoría técnica del piloto anterior

- **Qué:** medir la calidad de los 21 assets exportados antes de rehacerlos.
- **Cómo:** se leyeron `Catalogo/manifest.json` (triángulos, LOD, materiales, estado en URP y HDRP), las cabeceras PNG de `Catalogo/textures` y las referencias a texturas en `tools/wood.py` y `tools/architecture.py`.
- **Resultado:**
  - La única textura del proyecto es `textures/roble` (color, rugosidad y normal), de **512 × 512 px**, generada con fórmulas. La usan city-001, city-481, city-482, city-484 y city-485.
  - Los otros 16 assets usan solo colores planos.
  - La geometría va de 324 a 12.480 triángulos, solo hay LOD0 y nada se validó todavía en URP ni en HDRP.
  - Contra los criterios de `prompt.md`, los 21 quedan en **No pasa**.
- **Evidencia:**
  - [auditoria-tecnica.json](evidencias/paso-01-auditoria/auditoria-tecnica.json): datos medidos.
  - [ESTADO-antes.md](evidencias/paso-01-auditoria/ESTADO-antes.md): tabla de calidad en ese momento.
  - [miniaturas-antes/](evidencias/paso-01-auditoria/miniaturas-antes): las 21 miniaturas originales.
  - [assets-antes/](evidencias/paso-01-auditoria/assets-antes): copia completa de los `.blend`, FBX y miniaturas anteriores.
  - [tools-antes/](evidencias/paso-01-auditoria/tools-antes): copia de los generadores. `catalog.py` ya incluye el registro de calidad del paso previo; los demás scripts son los originales.

## Paso 2 — Decisión de la fuente de texturas

- **Qué:** elegir de dónde salen las texturas realistas.
- **Opciones presentadas:**
  1. Texturas fotoescaneadas CC0 de ambientCG y Poly Haven (requieren descarga).
  2. Texturas procedurales hechas localmente en Blender.
  3. Texturas que aporta el usuario.
- **Decisión del usuario (2026-11-06):** "Descargar CC0 (Recomendado)".
- **Reglas de manejo:**
  - Las descargas van a `descargas/`, separadas del código.
  - Se registra la URL y el SHA-256 de cada archivo.
  - Las texturas se procesan desde Blender, con rutas pasadas como argumento.
  - Al catálogo solo se copian los mapas procesados.

## Paso 3 — Búsqueda y selección de texturas

- **Qué:** buscar candidatos por familia de material y elegirlos viendo las texturas.
- **Cómo:**
  - Se consultó la API pública de ambientCG (`/api/v2/full_json`). Las respuestas están en [candidatos-ambientcg.json](evidencias/paso-03-busqueda-texturas/candidatos-ambientcg.json).
  - Se descargaron las vistas previas de color (`*_SQ_Color.jpg`, 2048 px) a `descargas/previews-ambientcg/`.
  - Con `tools/contact_sheet.py`, ejecutado en Blender 5.2.2, se armaron hojas de contacto con una fila por familia. El JSON de cada hoja indica qué ID va en cada celda.
- **Evidencia visual:**
  - [Hoja 1](evidencias/paso-03-busqueda-texturas/hoja-contacto-1.png) y su [leyenda](evidencias/paso-03-busqueda-texturas/hoja-contacto-1.json): maderas, telas y revoques.
  - [Hoja 2](evidencias/paso-03-busqueda-texturas/hoja-contacto-2.png) y su [leyenda](evidencias/paso-03-busqueda-texturas/hoja-contacto-2.json): hormigón, metales, caucho, madera exterior y hojas.
  - [Hoja 3](evidencias/paso-03-busqueda-texturas/hoja-contacto-3.png) y su [leyenda](evidencias/paso-03-busqueda-texturas/hoja-contacto-3.json): pinturas y aceros rayados.
- **Selección y motivo:**

| Material del modelo | Textura CC0 | Resolución | Motivo |
|---|---|---|---|
| Roble natural (puerta, piso, zócalo) | ambientCG Wood049 | 4K | Roble liso con veta natural, sin juntas pintadas en la textura: las tablas son geometría real. |
| Oak / warm satin (mesas, sillas, cama) | ambientCG Wood048 | 2K | Roble dorado con veta de catedral, típico de muebles macizos. |
| Oak / pale satin (placard, cómoda) | ambientCG Wood095 | 2K | Roble claro de veta suave, adecuado para frentes de muebles. |
| Walnut / dark satin (patas, marcos) | ambientCG Wood060 | 2K | Nogal marrón oscuro con veta fina. |
| Cabinet interior / pale wood | ambientCG Wood061 | 2K | Cara de contrachapado claro, como el interior de un mueble real. |
| Tapizados (slate blue, piping) | ambientCG Fabric086 | 2K | Tela de tapicería gris neutra que se recolorea sin perder la trama. |
| Linen (warm white, charcoal) | ambientCG Fabric066 | 2K | Trama de lino visible, adecuada para ropa de cama. |
| Revoque mineral | ambientCG Plaster001 | 4K | Revoque fino con variación suave; Plaster003 tiene demasiado relieve para interiores. |
| Hormigón claro | ambientCG Concrete034 | 4K | Hormigón liso claro sin manchas fuertes, para losas y escaleras. |
| Acero grafito (herrajes, marcos) | ambientCG Metal028 | 2K | Metal oscuro con microvariación. |
| Steel / brushed | ambientCG Metal009 | 2K | Cepillado direccional real. |
| Acero galvanizado | ambientCG Metal037 | 2K | Muestra las flores de zinc típicas del galvanizado en caliente. |
| Esmaltes, pintura en polvo y acero pintado (rojo, azul, amarillo, blanco, antracita) | ambientCG Metal034, recoloreado | 2K | Pintura limpia. Las PaintedMetal001 a 007 tienen óxido y rayones excesivos para mobiliario urbano en uso. Se conserva la variación de luminancia y se cambia el tono. |
| Caucho | ambientCG Rubber001 | 2K | Caucho negro con granulado fino. |
| Urban / treated timber | ambientCG Wood062 | 2K | Madera exterior algo envejecida y agrisada. |
| Follaje y flores (puesto de flores) | Poly Haven `flower_*` (modelos CC0) | 2K | Plantas fotoescaneadas reales en lugar de esferas. Se revisan en el paso de descarga. |
| Vidrio y difusor de luz | Sin textura | — | Vidrio y emisión se resuelven con parámetros físicos del shader. Queda registrado. |

## Paso 4 — Descarga de texturas y modelos CC0

- **Qué:** descargar las texturas elegidas y las plantas fotoescaneadas para el puesto de flores.
- **Cómo:**
  - `python -I tools/download_textures.py descargas/ambientcg <evidencia>` bajó los zip `*-JPG` de ambientCG.
    - Se calculó el SHA-256 de cada zip.
    - Solo se extrajeron imágenes que estaban en la raíz del zip.
    - Se omitieron sin abrir los `.blend`, `.usdc`, `.mtlx` y `.tres` que venían adentro.
  - `python -I tools/download_models.py descargas/polyhaven <evidencia>` bajó cinco modelos de Poly Haven en glTF 2K: `flower_gazania`, `flower_ursinia`, `flower_stinkkruid`, `periwinkle_plant` y `potted_plant_04`.
    - Se usó glTF porque es solo datos y no ejecuta scripts como podría un `.blend`.
    - Se verificó el MD5 oficial de cada archivo y se calculó su SHA-256.
    - Se rechazan las rutas absolutas o con `..`.
- **Resultado:**
  - ambientCG: 15 zip, 536,5 MB en total. Wood049, Plaster001 y Concrete034 se bajaron en 4K; los demás en 2K.
  - Poly Haven: 25 archivos, 31,8 MB, todos con el MD5 oficial correcto.
  - Las plantas son geometría real (no tarjetas con transparencia), con color, normal y un mapa combinado de oclusión, rugosidad y metalicidad.
  - Licencia: CC0 1.0 en todos los casos. La página de cada recurso queda registrada.
- **Evidencia:**
  - [descargas-ambientcg.json](evidencias/paso-04-descargas/descargas-ambientcg.json): URL, página, bytes, SHA-256, archivos extraídos y omitidos de cada zip.
  - [descargas-polyhaven.json](evidencias/paso-04-descargas/descargas-polyhaven.json): URL, bytes, MD5 verificado y SHA-256 de cada archivo.

## Paso 5 — Biblioteca PBR procesada

- **Qué:** convertir las descargas en mapas finales, con valores físicamente plausibles y empaquetados para URP y HDRP.
- **Cómo:**
  - `tools/pbr.py` define la biblioteca: textura de origen, medida real de la muestra y, cuando hace falta, recoloreado y rugosidad media.
  - `tools/build_library.py`, ejecutado en Blender 5.2.2 con numpy, genera por material 7 PNG en `Catalogo/textures/<slug>/`:
    - `BaseColor` en sRGB, `Normal` en convención OpenGL, `Roughness`, `Metallic` y `AO`.
    - `MaskMap` para HDRP: R metal, G oclusión, B detalle, A suavidad.
    - `MetallicSmoothness` para URP: R metal, A suavidad.
  - El recoloreado conserva la variación de luminancia de la foto y cambia solo el tono; los colores de referencia son RAL reales.
- **Controles aplicados a cada material:**
  - Densidad de texel en px/m, contra el mínimo de 1.024.
  - Color medio en sRGB.
  - Porcentaje de píxeles con luminancia fuera de 30–240 (rango PBR para materiales no metálicos).
  - Rugosidad y metalicidad medias.
  - SHA-256 de cada mapa generado.
- **Correcciones encontradas en el control:**
  1. **Error de medición propio.** La primera corrida promedió 16 millones de valores en float32 sobre un eje no contiguo, y numpy pierde precisión en ese caso: el revoque daba 238 de media cuando el valor real era 206. Se pasó a float64. Los mapas no estaban afectados, solo la estadística. La corrida queda en [biblioteca-intento-1.json](evidencias/paso-05-biblioteca/biblioteca-intento-1.json).
  2. **Valores no plausibles en esa misma corrida:**
     - Metales con color base de 29 a 145 sRGB, cuando un metal debe estar entre 180 y 250. El cepillado y el galvanizado se llevaron a 197 y 186. El "Acero grafito" (Metal028, de 29 sRGB) se reemplazó por **aluminio lacado grafito** no metálico, que es lo que usan los marcos de ventana y herrajes reales; Metal028 queda descargado y sin uso.
     - Lino blanco con 33 % de píxeles sobre 240: se bajó el tono y se limitó la variación.
     - Colores de esmalte inventados: se pasaron a RAL 7016, 3020, 5017, 1023 y 9016.
     - Caucho de 26 sRGB de media: se llevó a 37.
- **Resultado final:**
  - Los 21 materiales con textura están entre 2.048 y 6.827 px/m, todos sobre el mínimo de 1.024.
  - Tres materiales van en 4K: roble natural, revoque y hormigón.
  - Todos tienen 0–3,5 % de píxeles fuera de rango, salvo el caucho negro (41 % bajo 30 de luminancia, media 37). Se acepta como **excepción**: el caucho negro real está en 30–40 sRGB.
  - Vidrio, vidrio gris y difusor no llevan textura; se resuelven con transmisión y emisión físicas.
  - En total ocupa 723 MB en `Catalogo/textures`.
- **Observación para la revisión AAA:**
  - Maderas, revoque, hormigón, galvanizado, caucho y madera exterior se ven fotorrealistas.
  - Los esmaltes y pinturas se ven **demasiado limpios**: les falta polvo, desgaste en los bordes y suciedad. Queda como pendiente de calidad.
- **Evidencia:**
  - [biblioteca.json](evidencias/paso-05-biblioteca/biblioteca.json): estadísticas y SHA-256 de cada mapa.
  - [muestras-materiales.png](evidencias/paso-05-biblioteca/muestras-materiales.png): render Cycles de 96 muestras de los 24 materiales sobre bloques biselados de 0,5 m con UV a escala real. El orden está en la salida de `tools/render_materials.py`: roble natural, roble dorado, roble claro, nogal, contrachapado, tapizado pizarra / vivo, lino blanco, lino grafito, revoque, hormigón, aluminio grafito / acero cepillado, galvanizado, antracita, esmalte rojo, azul, amarillo / esmalte blanco, caucho, madera exterior, vidrio, vidrio gris, difusor.

## Paso 6 — Reconstrucción de los 21 assets

- **Qué:** rehacer la geometría y conectar los materiales PBR, con UV a escala real y tres niveles de detalle.
- **Cómo:**
  - **Módulos nuevos:**
    - `tools/geo.py`: primitivas biseladas, almohadones subdivididos, arrugas de tela, cadenas de eslabones reales, caños curvos, tuercas y afinado de patas.
    - `tools/pbr.py`, función `finalize_scene()`:
      - Normales ponderadas sobre biseles reales.
      - UV de caja en metros: 1 unidad UV equivale a la medida real de la textura.
      - La veta sigue el eje más largo de **cada pieza suelta**, y cada pieza recibe un desplazamiento estable para que las tablas repetidas no muestren la misma veta.
      - LOD1 con bisel de 1 segmento o 50 % de decimado; LOD2 sin bisel o con 22 % de decimado.
  - **Generadores reescritos:**
    - `tools/architecture.py`: puerta, ventana, hamaca y módulos.
    - `tools/interior.py`: muebles.
    - `tools/urban.py`: mobiliario urbano.
  - **Cambios de diseño:**
    - Puerta con hoja estándar de 0,90 × 2,10 m, en lugar de la hoja de 1,095 m de antes. El vano de city-484 pasó de 1,25 a 1,00 m de ancho para que encaje.
    - Puesto de flores con **plantas fotoescaneadas reales de Poly Haven, a tamaño real**, en lugar de esferas.
    - Hamaca con cadenas de eslabones reales.
    - Escalera con baranda a 0,90 m y narices antideslizantes.
    - Muebles con tiradores con separadores, bisagras de cazoleta y guías telescópicas.
  - **Comandos:**
    - `blender --background --factory-startup --python tools/catalog.py -- --pilot --force`: ver [blender-piloto.log](evidencias/paso-06-reconstruccion/blender-piloto.log). Código de salida 0, 21 miniaturas, sin errores.
    - `tools/profile_materials.py` registra en el manifiesto materiales, texturas y triángulos por LOD: ver [perfil-materiales.log](evidencias/paso-06-reconstruccion/perfil-materiales.log).
    - `tools/verify_fbx.py` importa cada FBX en un Blender limpio y verifica medidas (±2,5 cm) y movimiento de las piezas animadas: ver [verificacion-fbx.log](evidencias/paso-06-reconstruccion/verificacion-fbx.log) y [validacion-blender.json](evidencias/paso-06-reconstruccion/validacion-blender.json). **21 de 21 correctos.**
- **Resultado por asset:**

| ID | Asset | Triángulos antes | LOD0 / LOD1 / LOD2 ahora | Materiales con textura | Densidad mínima (px/m) | Medidas reales (m) |
|---|---|---|---|---|---|---|
| city-001 | Puerta principal | 1.296 | 7.108 / 2.908 / 1.200 | 2 de 2 | 2.048 | 1,0 × 0,187 × 2,25 |
| city-017 | Ventana corrediza | 1.428 | 6.416 / 1.508 / 412 | 3 de 4 | 2.048 | 1,495 × 0,1 × 1,25 |
| city-029 | Sillón individual | 2.256 | 14.556 / 4.120 / 1.914 | 4 de 4 | 2.048 | 0,896 × 0,839 × 0,98 |
| city-041 | Mesa de comedor | 1.692 | 3.496 / 1.112 / 408 | 3 de 3 | 2.048 | 1,65 × 0,9 × 0,77 |
| city-042 | Silla de comedor | 2.256 | 5.168 / 1.484 / 614 | 4 de 4 | 2.048 | 0,46 × 0,44 × 0,92 |
| city-064 | Cama doble | 2.256 | 15.240 / 3.792 / 1.836 | 4 de 4 | 2.560 | 1,68 × 2,15 × 1,2 |
| city-066 | Placard | 2.728 | 6.072 / 2.808 / 1.224 | 4 de 4 | 2.048 | 1,45 × 0,657 × 2,05 |
| city-067 | Cómoda | 7.724 | 8.940 / 2.860 / 1.036 | 5 de 5 | 2.048 | 1,16 × 0,538 × 1,0 |
| city-176 | Placa de nombre de calle | 1.736 | 4.992 / 2.666 / 1.203 | 6 de 6 | 2.048 | 0,8 × 0,28 × 3,05 |
| city-177 | Poste de alumbrado | 852 | 5.348 / 2.654 / 1.156 | 3 de 4 | 2.048 | 1,222 × 0,36 × 3,75 |
| city-273 | Parada de colectivo | 2.808 | 15.436 / 6.268 / 2.524 | 7 de 8 | 2.048 | 3,0 × 1,365 × 2,644 |
| city-297 | Quiosco de diarios | 4.704 | 10.152 / 2.456 / 696 | 8 de 8 | 2.048 | 2,65 × 2,05 × 2,74 |
| city-298 | Puesto de flores | 12.480 | 70.740 / 34.898 / 15.374 | 9 de 9 | 2.048 | 2,24 × 1,306 × 2,347 |
| city-474 | Columpio infantil | 1.620 | 61.220 / 29.740 / 13.200 | 3 de 3 | 2.048 | 2,6 × 1,8 × 2,275 |
| city-477 | Calesita | 3.048 | 15.216 / 8.592 / 3.884 | 6 de 6 | 2.048 | 2,4 × 2,4 × 1,295 |
| city-481 | Piso modular de madera | 1.836 | 11.844 / 2.772 / 756 | 2 de 2 | 3.724 | 4,0 × 4,0 × 0,248 |
| city-482 | Pared maciza de revoque | 324 | 940 / 220 / 60 | 2 de 2 | 2.048 | 4,0 × 0,274 × 3,0 |
| city-483 | Cubierta plana con remate | 432 | 1.128 / 264 / 72 | 3 de 3 | 2.048 | 4,0 × 4,02 × 0,265 |
| city-484 | Pared con vano de puerta | 756 | 2.068 / 484 / 132 | 2 de 2 | 2.048 | 4,0 × 0,274 × 3,0 |
| city-485 | Pared con vano de ventana | 1.080 | 3.008 / 704 / 192 | 2 de 2 | 2.048 | 4,0 × 0,274 × 3,0 |
| city-486 | Escalera modular interior | 1.512 | 8.756 / 3.464 / 1.411 | 2 de 2 | 3.413 | 1,25 × 3,92 × 3,44 |

  - Los materiales sin textura son vidrio, vidrio gris y difusor, que son físicos por diseño.
  - En el puesto de flores no se cuenta la densidad de las plantas, porque usan sus propias UV de Poly Haven.
- **Evidencia visual:**
  - [miniaturas-antes.png](evidencias/paso-06-reconstruccion/miniaturas-antes.png) y [miniaturas-despues.png](evidencias/paso-06-reconstruccion/miniaturas-despues.png), en el mismo orden ([orden-miniaturas.txt](evidencias/paso-06-reconstruccion/orden-miniaturas.txt)).
- **Problemas detectados en las miniaturas:**
  1. La iluminación de estudio de las miniaturas sobreexpone: el roble del piso y el revoque se ven casi blancos. Los materiales están bien, como muestra el render con cielo físico del paso 5.
  2. Los pasamanos de la calesita bajan desde el centro como patas de araña y no son creíbles.
  3. La hamaca tiene 61.220 triángulos en LOD0, casi todos de las cadenas: es alto para un prop de plaza.
  - Se corrigen en el paso 8.

## Paso 7 — Primera revisión visual con cielo físico

- **Qué:** revisar cada asset con los criterios de [CRITERIOS-AAA.md](CRITERIOS-AAA.md), mirando una vista general y un primer plano en primera persona.
- **Cómo:** `tools/render_review.py` renderiza en Cycles con cielo físico y sol a 40°.
- **Incidentes de ejecución, resueltos y registrados:**
  1. **Render en CPU demasiado lento.** En unos 10 minutos salió 1 imagen de 42, porque `--factory-startup` deja Cycles en CPU. Se detuvo el proceso y se agregó `pbr.enable_gpu()`.
  2. **OptiX no carga su kernel con el driver instalado** (`OPTIX_ERROR_INTERNAL_COMPILER_ERROR`): ver [blender-piloto-intento-optix-fallido.log](evidencias/paso-08-correcciones/blender-piloto-intento-optix-fallido.log). Se usa **CUDA** con la RTX 3050 Laptop; una prueba de render en CUDA dio correcta.
  3. **Archivo temporal `model.blend@`** que dejó un proceso cortado a mitad de un guardado (city-176). Hizo fallar la reconstrucción siguiente ("Cannot change old file"). Se borró el temporal.
  4. **Proceso de render huérfano** (PID 17820): se cerró. Había otro Blender abierto (PID 43804) **que no es de esta sesión**: era el Blender interactivo del usuario y no se tocó.
- **Defectos encontrados** (primeros planos de la primera corrida, reemplazados después por los del paso 9):
  1. **Relieve de madera exagerado.** Puerta, piso, patas de nogal y cama parecían madera aserrada en bruto y no lijada y barnizada.
  2. **Revoque de pared demasiado áspero**, de aspecto exterior.
  3. **Pinturas y esmaltes "de catálogo"**, sin suciedad ni desgaste (criterio V3).
  4. **Sillón:** los vivos del apoyabrazos parecían palitos pegados y había puntas en el borde del asiento.
  5. **Cama:** el acolchado era una losa sin caída ni arrugas, y el doblez parecía una tabla.
  6. **Puesto de flores:** el "borde del balde" era un disco macizo que tapaba cada balde, y las plantas lo atravesaban.
  7. **Calesita** (ya corregida en la reconstrucción del paso 8): pasamanos "de araña".
  8. **Hamaca:** 61.220 triángulos, sobre todo en las cadenas.
  9. **Quiosco:** las revistas son cajas de color liso, sin impresión. **No resuelto** en este ciclo.
  10. **Encuadre de los renders:** en objetos altos (cartel, poste, escalera) la vista general cortaba la parte superior y el primer plano mostraba solo un caño.
  11. **Miniaturas sobreexpuestas** por la luz de estudio.
  12. **Mallas creadas desde cero** (acolchado y cadenas) con la capa UV mal nombrada: el material no veía la textura. Se detectó en la prueba del paso 8.

## Paso 8 — Correcciones de la primera revisión

- **Materiales** (`tools/pbr.py`):
  - **Intensidad de normal horneada en el mapa**, así se ve igual en Blender, URP y HDRP:
    - roble natural 0,40, roble dorado 0,45, roble claro 0,60, nogal 0,35;
    - contrachapado 0,50, revoque 0,45, hormigón 0,80.
  - **Desgaste en pinturas y esmaltes** con dos texturas CC0 nuevas de ambientCG: SurfaceImperfections015 (suciedad) y Scratches003 (rayones). La suciedad oscurece el color y sube la rugosidad; los rayones dejan ver acero metálico.
    - Se aplica a: antracita (0,80 / 0,45), esmaltes rojo, azul y amarillo (0,60 / 0,45), blanco (0,65 / 0,40) y aluminio grafito (0,25 / 0,20).
    - Descarga con SHA-256 en [descargas-ambientcg-paso8.json](evidencias/paso-08-correcciones/descargas-ambientcg-paso8.json). Elección visual en [hoja-desgaste.png](evidencias/paso-08-correcciones/hoja-desgaste.png), con el orden de [shortlist-3.txt](evidencias/paso-08-correcciones/shortlist-3.txt).
  - Estadísticas antes del cambio en [biblioteca-antes-paso8.json](evidencias/paso-08-correcciones/biblioteca-antes-paso8.json); después, en [biblioteca.json](evidencias/paso-05-biblioteca/biblioteca.json). Todos siguen con 0 % de píxeles fuera de rango.
  - Las UV de mallas creadas con bmesh se renombran a `UVMap`.
- **Geometría:**
  - Sillón: sin vivos.
  - Cama: acolchado nuevo con `geo.drape()`, que cae por los costados y los pies con el canto redondeado y lleva arrugas en malla densa. Sin el doblez y con almohadas más mullidas.
  - Puesto de flores: baldes abiertos con chapa de 1,2 mm y aro enrollado (`geo.ring`), con la tierra visible.
  - Calesita: marcos en L invertida y bancos de madera entre marcos.
  - Hamaca: eslabones de 42 mm con menos polígonos, de 61.220 a 34.820 triángulos en LOD0.
- **Renders:**
  - Miniaturas con exposición −1.
  - Vista general ajustada a la esfera del objeto.
  - Primer plano con un punto de interés por asset, ojos a 1,65 m y 0,9 m de distancia.
- **Pruebas antes de la corrida completa:** cama, sillón y puesto de flores reconstruidos y renderizados sin errores.

## Paso 9 — Reconstrucción y revisión AAA final

- **Cómo:**
  - Se reconstruyeron los 21 assets con las correcciones del paso 8: ver [blender-piloto.log](evidencias/paso-08-correcciones/blender-piloto.log). Código de salida 0, render en CUDA.
  - Perfil de materiales: [perfil-materiales.log](evidencias/paso-08-correcciones/perfil-materiales.log).
  - Verificación de FBX: [verificacion-fbx.log](evidencias/paso-08-correcciones/verificacion-fbx.log) y [validacion-blender.json](evidencias/paso-08-correcciones/validacion-blender.json). **21 de 21 correctos.**
  - 42 renders de revisión en `evidencias/paso-07-revision/`, que reemplazan a los de la primera corrida. Se armaron hojas con `tools/review_sheet.py`:
    - primeros planos: [1](evidencias/paso-09-revision-final/cerca-1.png), [2](evidencias/paso-09-revision-final/cerca-2.png), [3](evidencias/paso-09-revision-final/cerca-3.png), [4](evidencias/paso-09-revision-final/cerca-4.png);
    - vistas generales: [1](evidencias/paso-09-revision-final/general-1.png), [2](evidencias/paso-09-revision-final/general-2.png), [3](evidencias/paso-09-revision-final/general-3.png), [4](evidencias/paso-09-revision-final/general-4.png);
    - el orden de cada hoja está en la salida del script y coincide con el orden de IDs de la tabla de abajo.
  - Miniaturas finales en [miniaturas-finales.png](evidencias/paso-09-revision-final/miniaturas-finales.png), con el orden de [orden-miniaturas.txt](evidencias/paso-06-reconstruccion/orden-miniaturas.txt).
- **Criterios:** [CRITERIOS-AAA.md](CRITERIOS-AAA.md). Los técnicos T1–T7 se cumplen en los 21 assets. El resultado se decide con los visuales V1–V4.
- **Aclaración:** la revisión la hizo el mismo agente que produjo los assets, con criterios escritos y evidencia para que el usuario la pueda auditar. **No reemplaza la revisión visual del usuario.**
- **Resultado** (registrado con `python -I tools/record_quality.py`; ver [resultado-calidad.json](evidencias/paso-09-revision-final/resultado-calidad.json) y [ESTADO-despues.md](evidencias/paso-09-revision-final/ESTADO-despues.md)):

| ID | Asset | Resultado | Motivo | Evidencia |
|---|---|---|---|---|
| city-001 | Puerta principal | **Pasa** | Roble 4K con relieve de barniz, bastidor y tableros, tres bisagras, manija y bocallave. Medidas de hoja 0,90 × 2,10 m. | [general](evidencias/paso-07-revision/city-001-general.png) · [cerca](evidencias/paso-07-revision/city-001-cerca.png) |
| city-017 | Ventana corrediza | **Pasa** | Aluminio lacado con desgaste leve, burletes de caucho, rieles, vidrio físico. | [general](evidencias/paso-07-revision/city-017-general.png) · [cerca](evidencias/paso-07-revision/city-017-cerca.png) |
| city-029 | Sillón individual | **No pasa** | Tapizado sin costuras ni pespuntes; volúmenes de bloque redondeado; la tela no se lee a distancia de juego. | [general](evidencias/paso-07-revision/city-029-general.png) · [cerca](evidencias/paso-07-revision/city-029-cerca.png) |
| city-041 | Mesa de comedor | **Pasa** | Tablero de roble con veta real, fajas, patas cónicas de nogal y regatones. | [general](evidencias/paso-07-revision/city-041-general.png) · [cerca](evidencias/paso-07-revision/city-041-cerca.png) |
| city-042 | Silla de comedor | **Pasa** | Silla de nogal y roble con asiento tapizado; construcción de travesaños creíble. | [general](evidencias/paso-07-revision/city-042-general.png) · [cerca](evidencias/paso-07-revision/city-042-cerca.png) |
| city-064 | Cama doble | **No pasa** | Almohadas cilíndricas; el acolchado cae pero casi no muestra arrugas; falta ropa de cama de detalle. | [general](evidencias/paso-07-revision/city-064-general.png) · [cerca](evidencias/paso-07-revision/city-064-cerca.png) |
| city-066 | Placard | **Pasa** | Roble claro con veta vertical, tiradores con separadores, bisagras de cazoleta y barral. | [general](evidencias/paso-07-revision/city-066-general.png) · [cerca](evidencias/paso-07-revision/city-066-cerca.png) |
| city-067 | Cómoda | **Pasa** | Frentes con veta distinta por cajón, guías telescópicas y tiradores reales. | [general](evidencias/paso-07-revision/city-067-general.png) · [cerca](evidencias/paso-07-revision/city-067-cerca.png) |
| city-176 | Placa de nombre de calle | **Pasa** | Chapa esmaltada con texto en relieve, poste galvanizado y abrazaderas con tuercas. | [general](evidencias/paso-07-revision/city-176-general.png) · [cerca](evidencias/paso-07-revision/city-176-cerca.png) |
| city-177 | Poste de alumbrado | **No pasa** | Base y columna correctas con desgaste, pero la luminaria es una caja simple sin óptica ni disipador. | [general](evidencias/paso-07-revision/city-177-general.png) · [cerca](evidencias/paso-07-revision/city-177-cerca.png) |
| city-273 | Parada de colectivo | **Pasa** | Listones de madera exterior, vidrio laminado con fijaciones puntuales, columnas con desgaste. | [general](evidencias/paso-07-revision/city-273-general.png) · [cerca](evidencias/paso-07-revision/city-273-cerca.png) |
| city-297 | Quiosco de diarios | **No pasa** | Las revistas son cajas de color liso sin impresión; los paneles y el mostrador están bien. | [general](evidencias/paso-07-revision/city-297-general.png) · [cerca](evidencias/paso-07-revision/city-297-cerca.png) |
| city-298 | Puesto de flores | **Pasa** | Plantas fotoescaneadas a tamaño real en baldes galvanizados abiertos con tierra; madera exterior. | [general](evidencias/paso-07-revision/city-298-general.png) · [cerca](evidencias/paso-07-revision/city-298-cerca.png) |
| city-474 | Columpio infantil | **Pasa** | Cadenas de eslabones reales, asientos de caucho, caño pintado con suciedad y rayones, anclajes. | [general](evidencias/paso-07-revision/city-474-general.png) · [cerca](evidencias/paso-07-revision/city-474-cerca.png) |
| city-477 | Calesita | **No pasa** | Los caños de los pasamanos tienen quiebres en las curvas (polilínea sin radio de curvado); bancos de bloque. | [general](evidencias/paso-07-revision/city-477-general.png) · [cerca](evidencias/paso-07-revision/city-477-cerca.png) |
| city-481 | Piso modular de madera | **Pasa** | Tablas de roble 4K de largo variable con juntas desfasadas y veta propia por tabla; losa de hormigón 4K. | [general](evidencias/paso-07-revision/city-481-general.png) · [cerca](evidencias/paso-07-revision/city-481-cerca.png) |
| city-482 | Pared maciza de revoque | **Pasa** | Revoque 4K con relieve fino y zócalo de roble con moldura. | [general](evidencias/paso-07-revision/city-482-general.png) · [cerca](evidencias/paso-07-revision/city-482-cerca.png) |
| city-483 | Cubierta plana con remate | **Pasa** | Losa de hormigón 4K, terminación de revoque inferior, babeta y gotero galvanizados. | [general](evidencias/paso-07-revision/city-483-general.png) · [cerca](evidencias/paso-07-revision/city-483-cerca.png) |
| city-484 | Pared con vano de puerta | **Pasa** | Revoque 4K, vano de 1,00 × 2,25 m que encaja la puerta, zócalo de roble. | [general](evidencias/paso-07-revision/city-484-general.png) · [cerca](evidencias/paso-07-revision/city-484-cerca.png) |
| city-485 | Pared con vano de ventana | **Pasa** | Revoque 4K con vano de 1,50 × 1,25 m a 0,875 m del piso; zócalo de roble. | [general](evidencias/paso-07-revision/city-485-general.png) · [cerca](evidencias/paso-07-revision/city-485-cerca.png) |
| city-486 | Escalera modular interior | **Pasa** | Peldaños de hormigón 4K de 18 × 28 cm, narices antideslizantes y baranda a 0,90 m. | [general](evidencias/paso-07-revision/city-486-general.png) · [cerca](evidencias/paso-07-revision/city-486-cerca.png) |

## Paso 10 — Importación y validación en Unity URP y HDRP

- **Cambios en el importador** (`unity/Shared/Assets/City/Editor/CityCatalogTools.cs`):
  - Un material por material de la biblioteca, compartido entre assets, con sus mapas conectados:
    - URP: `_BaseMap`, `_BumpMap`, `_MetallicGlossMap` y `_OcclusionMap`.
    - HDRP: `_BaseColorMap`, `_NormalMap` y `_MaskMap`.
  - Vidrio transparente y plantas con doble cara.
  - UV2 para lightmaps, escala de archivo 1:1 y normales importadas.
  - Colisiones solo en LOD0, sin plantas ni piezas menores a 3 cm.
  - `LODGroup` de tres niveles, que Unity ya crea a partir de los sufijos `_LODn`.
  - **Se corrigió un error previo:** `GetComponent<Animator>() ?? AddComponent<Animator>()` no funciona con objetos de Unity, porque Unity redefine la comparación con null. Era la causa de que la importación anterior a esta sesión fallara en HDRP con `MissingComponentException`.
- **Validación nueva:** `CityCatalogValidation.cs` (menú `Ciudad > Validar prefabs`) controla en cada prefab niveles de LOD, materiales sin mapas, colisionadores, Animator e interacción, y medidas.
- **Ejecución** en Unity 6000.6.7f1, modo batch:
  - Importación: [importacion-URP.log](evidencias/paso-10-unity/importacion-URP.log) e [importacion-HDRP.log](evidencias/paso-10-unity/importacion-HDRP.log). "21 modelos importados" en cada uno, sin errores.
  - Validación: [validacion-URP.json](evidencias/paso-10-unity/validacion-URP.json) y [validacion-HDRP.json](evidencias/paso-10-unity/validacion-HDRP.json). **0 prefabs con problemas en cada pipeline.**
    - La primera corrida de HDRP marcó 3 falsos positivos: vidrio y difusor no llevan textura por diseño, y el filtro comparaba mayúsculas. Se corrigió el filtro.
    - En URP, la primera ejecución de cada tanda falló por un bloqueo de `Library/ilpp.pid` que dejaba un proceso auxiliar de la corrida anterior ([validacion-URP-intento-1-ilpp-bloqueado.log](evidencias/paso-10-unity/validacion-URP-intento-1-ilpp-bloqueado.log), [capturas-URP-intento-1-ilpp-bloqueado.log](evidencias/paso-10-unity/capturas-URP-intento-1-ilpp-bloqueado.log)). No es un error de código; al reintentar funcionó.
- **Capturas en motor** (`CityCatalogCapture.cs`, ojos a 1,65 m) en `evidencias/paso-10-unity/capturas/`, cuatro vistas por pipeline:
  - HDRP: [dormitorio](evidencias/paso-10-unity/capturas/HDRP-interior-dormitorio.png), [puerta](evidencias/paso-10-unity/capturas/HDRP-interior-puerta.png), [mobiliario](evidencias/paso-10-unity/capturas/HDRP-calle-mobiliario.png), [plaza](evidencias/paso-10-unity/capturas/HDRP-calle-plaza.png).
  - URP: [dormitorio](evidencias/paso-10-unity/capturas/URP-interior-dormitorio.png), [puerta](evidencias/paso-10-unity/capturas/URP-interior-puerta.png), [mobiliario](evidencias/paso-10-unity/capturas/URP-calle-mobiliario.png), [plaza](evidencias/paso-10-unity/capturas/URP-calle-plaza.png).
  - Muestran texturas, desgaste, vidrio y plantas funcionando en ambos pipelines.
- **Problemas de la escena de prueba** (no de los assets):
  1. La escena piloto ubica los muebles en posiciones fijas pensadas para las medidas anteriores, y ahora se superponen: la cómoda y la mesa invaden la cama.
  2. El interior queda apagado porque solo entra luz por la ventana y el ambiente es plano y azulado.
  - Quedan pendientes junto con el recorrido.
- **Pendiente (U2):** el recorrido jugable en primera persona (entrar y salir, puertas, cajones, juegos) requiere una sesión interactiva de Unity. **Ningún asset pasa a "aprobado" hasta hacerlo.**

## Paso 11 — Rehacer los 5 que no pasaban

- **Pedido del usuario:** "Sí, rehacer los 5" (city-029, city-064, city-177, city-297, city-477).
- **Cambios por asset:**
  - **Calesita (city-477):** `geo.tube_path` dibujaba en realidad una polilínea con quiebres, aunque su descripción decía "curvas suaves". Ahora curva cada vértice con un radio de eje de 4 × el radio del caño (mínimo 3 cm). Los bancos macizos pasaron a ser bancos de tres listones atornillados sobre un bastidor de caño de 32 mm. El curvado nuevo también suaviza la manija de la puerta, la baranda de la escalera y el brazo del poste.
  - **Poste (city-177):** luminaria LED vial con carcasa de aluminio, 9 aletas de disipación, manguito al brazo, módulo de 4 × 10 lentes, vidrio templado, tornillos y fotocélula.
  - **Sillón (city-029):** vivos de tapicería con `geo.welt()`, que lee la malla ya subdividida y sigue su contorno real: asiento arriba y abajo, almohadón de respaldo, frentes de los apoyabrazos y bastidor.
    - *Error propio en la primera prueba:* se usaba el radio de soporte y se dibujaba la curva pedal, con lóbulos en forma de flor que agrandaban el sillón a 1,024 m de ancho. Se corrigió para usar el vértice más saliente; el ancho volvió a 0,896 m.
  - **Cama (city-064):**
    - Almohadas con `geo.pillow()`: dos caras cosidas en el perímetro, gruesas al centro y finas en las puntas, inclinadas contra la cabecera (el origen se pasó al centro para poder rotarlas).
    - Sábana doblada sobre el acolchado.
    - Arrugas que solo empujan hacia afuera: antes atravesaban el acolchado y asomaba el colchón.
    - Esquinas del acolchado que caen en cono: antes quedaba una ranura.
  - **Quiosco (city-297):** `tools/print_atlas.py` genera en Blender un atlas de impresos de 2048 px: 12 tapas de revista, 2 portadas de diario, cantos de pila y papel liso.
    - Títulos y textos inventados y genéricos.
    - Las fotos de tapa son renders propios del proyecto: con recortes de texturas no parecían fotos, así que se descartó ese primer intento.
    - El quiosco tiene un exhibidor de tres estantes con 24 revistas inclinadas 15° y pilas de diarios con portada, con UV asignadas a mano a cada celda.
    - Mapas: [impresos_BaseColor.png](../textures/impresos/impresos_BaseColor.png). SHA-256 en [atlas-impresos.json](evidencias/paso-11-rehechos/atlas-impresos.json).
- **Errores de infraestructura encontrados y corregidos:**
  1. **LOD:** las mallas simples sin bisel (vidrios, revistas, cilindros chicos) se decimaban siempre al 50 % y al 22 % y quedaban rotas en LOD1 y LOD2. Ahora solo se decima por encima de 500 triángulos.
  2. **Guardado bloqueado:** un `model.blend@` volvió a impedir el guardado (city-177) y la reconstrucción paró en el asset 10 ([blender-piloto-intento-1-blend-bloqueado.log](evidencias/paso-11-rehechos/blender-piloto-intento-1-blend-bloqueado.log)). `catalog.build` ahora borra el temporal y reintenta una vez. Los 12 restantes se reconstruyeron: [blender-piloto-resto.log](evidencias/paso-11-rehechos/blender-piloto-resto.log). En ese momento había un Blender del usuario abierto (PID 44464), que no se tocó.
  3. **Bloqueos de Windows en Unity HDRP** (error 1224 en archivos del sistema de build): el script de Unity ahora reintenta hasta 3 veces. Los intentos fallidos quedan guardados como `*-archivo-bloqueado.log`.
- **Verificación:**
  - Perfil: [perfil-materiales.log](evidencias/paso-11-rehechos/perfil-materiales.log).
  - FBX: [verificacion-fbx.log](evidencias/paso-11-rehechos/verificacion-fbx.log) y [validacion-blender.json](evidencias/paso-11-rehechos/validacion-blender.json). **21 de 21 correctos.**
  - Renders de revisión regenerados en `evidencias/paso-07-revision/`.
  - Hojas de los rehechos: [primeros planos](evidencias/paso-11-rehechos/cerca-rehechos-1.png) (orden: 029, 064, 177, 297, 477, 001) y [vistas generales](evidencias/paso-11-rehechos/general-rehechos-1.png) (orden: 029, 064, 177, 297, 477, 486).
  - Vista frontal del quiosco: [city-297-frente.png](evidencias/paso-11-rehechos/city-297-frente.png). Confirma las tres filas de revistas, que los renders en diagonal no mostraban completas.
- **Unity 6000.6.7f1:**
  - Reimportación: [importacion-URP.log](evidencias/paso-11-rehechos/unity/importacion-URP.log) e [importacion-HDRP.log](evidencias/paso-11-rehechos/unity/importacion-HDRP.log).
  - Validación: [validacion-URP.json](evidencias/paso-11-rehechos/unity/validacion-URP.json) y [validacion-HDRP.json](evidencias/paso-11-rehechos/unity/validacion-HDRP.json). **0 prefabs con problemas en cada pipeline.**
  - Capturas en motor en `evidencias/paso-11-rehechos/unity/capturas/`.
- **Triángulos de los rehechos** (LOD0 / LOD1 / LOD2):

| ID | Triángulos |
|---|---|
| city-029 | 22.740 / 8.364 / 3.938 |
| city-064 | 77.552 / 32.692 / 14.686 |
| city-177 | 16.680 / 9.382 / 4.570 |
| city-297 | 5.964 / 1.724 / 732 |
| city-477 | 30.096 / 17.860 / 9.776 |

- **Resultado de calidad** (revisión propia con [CRITERIOS-AAA.md](CRITERIOS-AAA.md); antes en [resultado-calidad-antes.json](evidencias/paso-11-rehechos/resultado-calidad-antes.json), ahora en [resultado-calidad.json](evidencias/paso-11-rehechos/resultado-calidad.json) y [ESTADO-despues.md](evidencias/paso-11-rehechos/ESTADO-despues.md)):

| ID | Asset | Resultado | Motivo |
|---|---|---|---|
| city-029 | Sillón individual | **Pasa** | Vivos de tapicería que siguen el contorno real de asiento, respaldo, apoyabrazos y bastidor; tela con trama, patas cónicas. |
| city-064 | Cama doble | **Pasa** | Acolchado que cae por costados, pies y esquinas, con arrugas; sábana doblada; almohadas con forma real; madera con relieve de barniz. |
| city-177 | Poste de alumbrado | **Pasa** | Luminaria LED vial con aletas de disipación, módulo de 40 lentes, vidrio templado y fotocélula; brazo curvado; base con registro y anclajes. |
| city-297 | Quiosco de diarios | **Pasa** | Exhibidor de 24 revistas con tapas impresas y pilas de diarios con portada (atlas propio de 2048 px); paneles con desgaste. |
| city-477 | Calesita | **Pasa** | Pasamanos de caño curvado con radio real, bancos de tres listones atornillados sobre bastidor tubular, piso galvanizado. |

  - En total: **21 de 21 Pasa**.
- **Sigue pendiente:**
  - El recorrido jugable en primera persona (U2), que requiere una sesión interactiva de Unity.
  - Reubicar los muebles de la escena piloto según las medidas nuevas.
  - **Ningún asset está "aprobado" todavía.**

## Paso 12 — Reubicar los muebles de la escena piloto

- **Pedido del usuario:** "Sí, reubicar".
- **Problema:** la escena ubicaba los muebles en posiciones fijas pensadas para las medidas anteriores. Con las medidas reales, la cómoda y la mesa invadían la cama, y en un solo ambiente de 3,75 × 3,75 m no entran cama, placard, cómoda, sillón, mesa y sillas sin bloquear las puertas.
- **Paso 1: medir los ejes, no suponerlos.**
  - Se compararon las cajas mínimo/máximo de piezas asimétricas en Blender (por ejemplo, el brazo del poste hacia +X y el frente del placard hacia −Y) con las mismas cajas en Unity. Para eso la validación ahora informa `min` y `max`: ver [validacion-URP.json](evidencias/paso-12-escena/validacion-URP.json).
  - **Resultado:** Unity X = −X de Blender, Unity Y = Z y Unity Z = −Y. Con rotación 0 el frente de un mueble mira a +Z en Unity y la cabecera de la cama a −Z.
- **Paso 2: diseñar la planta** (`unity/Shared/Assets/City/Editor/CityCatalogScene.cs`, con el motivo de cada pieza en el código):
  - **Estructura:** casa de dos ambientes con los módulos de 4 m: 2 pisos, 2 cubiertas, 5 muros exteriores y 1 tabique con vano. Entrada al sur del comedor, una ventana al sur del dormitorio y otra al norte del comedor.
  - **Dormitorio:**
    - cama con cabecera contra el muro oeste (x −1,86 a 0,29);
    - placard contra el muro norte, mirando al ambiente;
    - cómoda contra el muro norte, junto a la cabecera;
    - sillón en la esquina sureste, mirando a la cama.
  - **Comedor:** mesa con dos sillas enfrentadas, fuera del barrido de las dos puertas.
  - **Puertas:** abren hacia el comedor. Se reservan 1 × 1 m libres en el barrido de cada una.
  - **Otros cambios:**
    - Un plafón cálido por ambiente, porque el interior quedaba apagado.
    - Suelo de prueba con la cara superior a 0 m: antes estaba a −0,05 y la escalera flotaba.
    - Jugador frente a la entrada.
  - `CityCatalogTools.CreateScene()` ahora delega en esta escena.
- **Paso 3: control automático de distribución** (menú `Ciudad > Controlar distribución`). Usa las cajas LOD0 de cada mueble y detecta:
  - superposición entre muebles (con 1 cm de tolerancia),
  - mueble que atraviesa un muro,
  - mueble fuera de su ambiente,
  - mueble dentro del barrido de una puerta.
- **Resultado:**
  - [distribucion-URP.json](evidencias/paso-12-escena/distribucion-URP.json) y [distribucion-HDRP.json](evidencias/paso-12-escena/distribucion-HDRP.json): **7 muebles, 0 problemas** en cada pipeline.
  - Las cajas reales coinciden con las calculadas a mano; por ejemplo, la cama ocupa x −1,860 a 0,292 y z −0,503 a 1,203.
  - Logs: [escena-URP.log](evidencias/paso-12-escena/escena-URP.log) y [escena-HDRP.log](evidencias/paso-12-escena/escena-HDRP.log).
- **Prueba negativa del control** (para demostrar que no devuelve siempre 0), menú `Ciudad > Probar control de distribución`, sin guardar la escena:
  - El primer intento estaba mal diseñado: corrí la mesa a x = 3,0, lejos de las sillas, y solo se detectó la invasión del barrido de la puerta. Ver [distribucion-prueba-negativa-intento-1-URP.json](evidencias/paso-12-escena/distribucion-prueba-negativa-intento-1-URP.json).
  - El segundo intento pone la mesa encima de la silla sur y el sillón dentro del comedor, sobre el barrido de la puerta interior. Se detectaron **5 problemas que cubren los 4 tipos**: superposición, fuera de su ambiente, atraviesa el tabique (dos veces, una por cada paño) e invade el barrido. Ver [distribucion-prueba-negativa-URP.json](evidencias/paso-12-escena/distribucion-prueba-negativa-URP.json) y [distribucion-prueba-negativa-HDRP.json](evidencias/paso-12-escena/distribucion-prueba-negativa-HDRP.json).
- **Capturas en motor** (ojos a 1,65 m), con las vistas actualizadas a la casa nueva:
  - dormitorio-cama: [URP](evidencias/paso-12-escena/capturas/URP-dormitorio-cama.png) · [HDRP](evidencias/paso-12-escena/capturas/HDRP-dormitorio-cama.png)
  - dormitorio-placard: [URP](evidencias/paso-12-escena/capturas/URP-dormitorio-placard.png) · [HDRP](evidencias/paso-12-escena/capturas/HDRP-dormitorio-placard.png)
  - comedor: [URP](evidencias/paso-12-escena/capturas/URP-comedor.png) · [HDRP](evidencias/paso-12-escena/capturas/HDRP-comedor.png)
  - comedor-hacia-dormitorio: [URP](evidencias/paso-12-escena/capturas/URP-comedor-hacia-dormitorio.png) · [HDRP](evidencias/paso-12-escena/capturas/HDRP-comedor-hacia-dormitorio.png)
  - entrada: [URP](evidencias/paso-12-escena/capturas/URP-entrada.png) · [HDRP](evidencias/paso-12-escena/capturas/HDRP-entrada.png)
  - calle-mobiliario: [URP](evidencias/paso-12-escena/capturas/URP-calle-mobiliario.png) · [HDRP](evidencias/paso-12-escena/capturas/HDRP-calle-mobiliario.png)
  - calle-plaza: [URP](evidencias/paso-12-escena/capturas/URP-calle-plaza.png) · [HDRP](evidencias/paso-12-escena/capturas/HDRP-calle-plaza.png)
- **Observaciones:**
  - Los módulos de muro (482, 484 y 485) llevan zócalo de madera en ambas caras, así que también aparece en la fachada exterior. Es un detalle del módulo, no de la distribución, y queda como pendiente menor.
  - En HDRP el interior se ve azulado por el ambiente plano de la escena de prueba.
- **Pendiente:** el recorrido jugable en primera persona (U2) en el editor de Unity. Ningún asset pasa a "aprobado" hasta hacerlo.


## Paso 13. Auditoría crítica del catálogo y calidad AAA — 2026-11-07

Se revisó el trabajo existente y las versiones rehechas del piloto, con una revisión paralela de mobiliario, objetos urbanos y métricas. El dictamen actual sustituye la aprobación visual general anterior, conservada en el informe JSON y en los registros históricos.

- Inventario de 540 fichas, 21 modelos exportados y 519 pendientes.
- Dictamen visual del piloto. Dos modelos no pasan el objetivo visual AAA (sillón y cama). Diecinueve requieren evidencia adicional. Ninguno tiene aprobación AAA final.
- Reimportación actual de los 21 FBX en Blender con comprobación de archivos, dimensiones y movimiento de los seis modelos interactivos.
- Auditoría estática de referencias locales, mapas PNG y copias SHA-256 de FBX en ambos proyectos Unity, sin errores.
- Catálogo ampliado con selección de modelos disponibles o pendientes, contadores, fichas técnicas y enlaces a prefabs. Lógica de filtrado probada con un DOM simulado. El navegador integrado bloqueó file, por lo que no hubo revisión interactiva del HTML.
- Sin nuevos recorridos jugables U2 ni perfiles de rendimiento. Las observaciones de iluminación se basan en las capturas existentes.

Evidencias y hallazgos por modelo en [DICTAMEN-AAA.md](evidencias/paso-13-auditoria/DICTAMEN-AAA.md), [dictamen-aaa.json](evidencias/paso-13-auditoria/dictamen-aaa.json), [auditoria-catalogo.json](evidencias/paso-13-auditoria/auditoria-catalogo.json), [verificacion-fbx.log](evidencias/paso-13-auditoria/verificacion-fbx.log) y [prueba-filtros.json](evidencias/paso-13-auditoria/prueba-filtros.json).

## Paso 14. Corrección de tapicería y ropa de cama — 2026-11-07

Se corrigieron el sillón city-029 y la cama city-064 tras el dictamen visual del paso 13. Se guardaron renders de antes y después, la densidad de texel medida por área, la reimportación FBX y los informes de Unity. Las versiones finales tienen los mapas asignados y los tres LOD en ambos pipelines. La primera tanda de Unity tuvo bloqueos de archivos del compilador al relanzarse; la reimportación y la validación en una sola ejecución por proyecto terminaron correctamente.

El [veredicto vigente](evidencias/paso-13-auditoria/DICTAMEN-AAA.md) registra la corrección visual y U1 para ambos muebles. U2 jugable, la revisión de exposición en HDRP, las transiciones LOD y el rendimiento siguen pendientes. La evidencia de esta revisión está en [paso-14-tapiceria](evidencias/paso-14-tapiceria).

## Paso 15. Lote PH-1: fotoescaneos CC0 de Poly Haven, catálogo con visor 3D — 2026-11-07

- **Pedido del usuario:** "se tiene que armar el catalogo en el archivo index.html para poder ver los objetos. gpt-6.1 sol dijo que no tenian la calidad suficiente lso objetos. armar los 520 objetos y agregrlos al catalogo y a una escena para poder verlos. usar el pluging de blender y de unity y unity vli. recordar que tiene que tener calidad AAA y realistas con texturas 2k y 4k". Luego: "dejar registro en los archivos md para poder continuar y revisar con otro modelo".
- **Plan y traspaso:** [PRODUCCION.md](PRODUCCION.md) contiene:
  - el plan por lotes para los 540 IDs (el inventario real es de 540, no de 520);
  - el estado de las herramientas;
  - el procedimiento para retomar el trabajo y los puntos a revisar.
- **Plugins:**
  - El complemento MCP de Blender está instalado y su servidor corriendo, pero esta sesión no tiene herramientas MCP conectadas.
  - El paquete MCP de Unity no está instalado en los proyectos.
  - Por eso todo se hizo con las CLI: `blender -b` y `Unity.exe -batchmode`. El detalle está en PRODUCCION.md.
- **Fuente:** Poly Haven publica 521 modelos fotoescaneados CC0 a escala real, con mapas de 2K y 4K. Se cruzaron con el inventario y se eligieron 59 coincidencias directas.
  - Descarga de glTF 2K (props) y 4K (piezas grandes y arquitectónicas): 59 modelos, 1,2 GB, MD5 oficial verificado en todos.
  - Evidencia: [descargas.json](evidencias/paso-15-polyhaven/descargas.json) y [descargas.log](evidencias/paso-15-polyhaven/descargas.log).
- **Conversión** (`tools/polyhaven_assets.py`, integrada en `catalog.build`):
  - glTF importado sin jerarquía, apoyado en el piso y centrado en el origen.
  - Mapas convertidos al estándar del proyecto: color base, normal OpenGL, rugosidad, metal y oclusión, más MaskMap (HDRP) y MetallicSmoothness (URP), con `material.json` por material.
  - Vidrios con transmisión o alfa pasan al vidrio físico del proyecto; los opalinos conservan su textura.
  - Hojas con recorte alfa, también en Unity: se agregó `alphaClip` a `CityCatalogTools.cs`.
  - LOD1 y LOD2 por decimado; UV originales del escaneo.
- **Revisión y descartes** (hojas [a](evidencias/paso-15-polyhaven/hoja-a.png), [b](evidencias/paso-15-polyhaven/hoja-b.png), [c](evidencias/paso-15-polyhaven/hoja-c.png) y [d](evidencias/paso-15-polyhaven/hoja-d.png)). Se descartaron 11 coincidencias, que volvieron a pendiente y se borraron sus archivos (59 − 11 + city-183 = 49):
  - city-049 microondas y city-055 pava: estética vintage; la pava no es eléctrica.
  - city-086: cámara tipo bala, no domo.
  - city-090: escalera de emergencia que viene como kit desarmado.
  - city-097: matafuego con base con rótulos en coreano.
  - city-102: pulsador manual en inglés, no sirena.
  - city-180: cableado de muro, no aéreo.
  - city-195: mata silvestre de 0,4 m, no arbusto ornamental.
  - city-233: teléfono de pared sin cabina.
  - city-410: banco de interior con estante.
  - city-461: lámpara industrial vintage.
- **Correcciones durante el lote:**
  - Archivos con variantes o kits: se conserva solo la pieza pedida. Ejemplos: persianas sin grafiti, pachira de 1,65 m, tramo de conducto de 1,80 m, poste armado (preset 02) y el preset 01 con transformador, que resolvió además **city-183**.
  - Vidrio del cuadro (037): era opaco y tapaba la lámina; quedó como vidrio físico.
  - Lámpara (012): su globo es opalino, no transparente.
  - Canaleta (189): se quitó el soporte que flotaba.
- **Resultado:** **49 assets** exportados.
  - Mapeo final: `MAPPING` en `tools/polyhaven_assets.py`.
  - Vistas cercanas a 1,65 m en [revision](evidencias/paso-15-polyhaven/revision).
- **Catálogo con visor 3D:**
  - `index.html` ahora tiene un botón **Ver en 3D** en cada ficha con modelo. Abre un visor orbital ([model-viewer 4.4.0](https://modelviewer.dev), Apache-2.0, copiado en `Catalogo/vendor/`) con las medidas reales.
  - Cada asset tiene `web.glb` (LOD0 con texturas WebP de 1024 px, solo para inspección), generado por `tools/export_web.py`.
  - Como el navegador no carga modelos desde `file://`, se agregó `ver-catalogo.cmd`, que abre un servidor local en `http://localhost:8765`.
  - Probado en el navegador integrado: [visor-city-012.jpg](evidencias/paso-15-polyhaven/visor/visor-city-012.jpg).
- **Carteles** (`tools/labels.py`): ID, nombre y medidas de cada asset, para la sala de Unity y las hojas de revisión (`tools/thumb_grid.py`).

## Paso 16. Lote PR-A: arquitectura modular 487–495 — 2026-11-07

- **Texturas nuevas CC0 de ambientCG** (elegidas en [hoja-contacto-1.png](evidencias/paso-16-modular/hoja-contacto-1.png)), con evidencia en [descargas-texturas.json](evidencias/paso-16-modular/descargas-texturas.json):
  - Bricks051 4K, Bricks097 4K, Asphalt033 4K, Concrete049 4K y PavingStones138 4K;
  - Marble012, Granite002A, Terrazzo013, Tiles107 y Plastic010 en 2K.
  - Procesadas con `tools/process_materials.py`: [materiales-1.json](evidencias/paso-16-modular/materiales-1.json).
- **Calibración:**
  - El azulejo blanco medía 248 sRGB de media (fuera del rango PBR) y se llevó a 212.
  - El plástico blanco se llevó de 163 a 203.
  - Evidencia: [materiales-2.json](evidencias/paso-16-modular/materiales-2.json).
- **Generador:** `tools/modular.py`, con booleanos para vanos y conos de encofrado y bisel aplicado después del corte.
  - Piezas: descanso de escalera, columna, viga, muro con arco, esquina de ladrillo, divisor acristalado, umbral, rampa accesible y lucernario.
- **Defectos encontrados en la revisión cercana y corregidos:**
  - En tramos más altos que largos, el ladrillo quedaba con hiladas verticales. Se agregó el modo `upright` en `pbr.real_scale_uv` para ladrillo y azulejo.
  - Las dovelas salientes y el esquinero repetían varias piezas de textura dentro de cada ladrillo, y se eliminaron.
  - Evidencia: [revision](evidencias/paso-16-modular/revision) y [hoja-prueba-1.png](evidencias/paso-16-modular/hoja-prueba-1.png).
- **Resultado:** 9 assets exportados.

## Paso 17. Lote PR-B: señalética (22 IDs) — 2026-11-07

- **Atlas propios** (`tools/signs_atlas.py`, Workbench con colores planos exactos):
  - [senales_viales](../textures/senales_viales/senales_viales_BaseColor.png) y [senales_info](../textures/senales_info/senales_info_BaseColor.png), de 4096 px con celdas de 1024 px. Densidad de 1024 a 1365 px/m en todas las caras.
  - Contenido: colores RAL de señalización, pictogramas de Segoe UI Symbol y textos y mapas inventados.
  - Suciedad leve con la superposición CC0 del paso 8. En la placa de bronce el relieve es metálico y la pátina no.
  - Primera versión con defectos que se corrigieron: el triángulo de ceda el paso invadía otra celda, el camión era chico y los senderos se salían del plano.
  - Evidencia: [atlas.json](evidencias/paso-17-senales/atlas.json).
- **Material nuevo:** bronce (Metal034 teñido), en [material-bronce.json](evidencias/paso-17-senales/material-bronce.json).
- **Generador** (`tools/signs.py`):
  - Señales de poste: chapa con el contorno real y canto biselado, lámina con UV a mano, poste galvanizado de 60 mm con tapa y collar, y abrazaderas con riel y bulones.
  - Además: nomenclador doble en cruz, placas de pared con tornillos, tótem de mapa a doble faz con vidrio, cartel y atril sobre madera, estaca botánica y placa de bronce sobre granito.
- **Resultado:** 22 assets exportados: 095, 135, 175, 230, 238, 239, 306, 307, 345–354, 402, 403, 424 y 425.
  - Evidencia: [hoja-prueba-1.png](evidencias/paso-17-senales/hoja-prueba-1.png) y vistas cercanas de PARE, nomenclador, mapa y placa en [revision](evidencias/paso-17-senales/revision).
- **Verificación FBX en Blender:** 101 assets reimportados sin errores (dimensiones y animaciones), en [verificacion-fbx.log](evidencias/paso-17-senales/logs/verificacion-fbx.log).


## Paso 18. Sala de exhibición en Unity HDRP, validación y dictamen de los lotes — 2026-11-07

- **Código nuevo:** `unity/Shared/Assets/City/Editor/CityCatalogShowroom.cs`, copiado a HDRP.
  - Menú `Ciudad > Crear sala de exhibición`: arma una fila por categoría con todos los prefabs a escala real, apoyados en el piso. Cada asset lleva delante su cartel inclinado (`Catalogo/labels/<id>.png`, de `tools/labels.py`) y cada fila empieza con un maniquí de 1,80 m. Incluye jugador FPS.
  - Menú `Ciudad > Capturar sala de exhibición`: genera una captura 3/4 en motor de cada asset.
  - `ImportAndShowroom` para la CLI: importar, validar, crear la sala y capturar.
- **Intentos 1 y 2 colgados** (logs conservados: [unity-HDRP.log](evidencias/paso-18-sala/unity-HDRP.log) y [unity-HDRP-2.log](evidencias/paso-18-sala/unity-HDRP-2.log)):
  - La importación quedó detenida en **city-193 (jacarandá)**, sin uso de CPU, y se cerraron solo esos procesos batch; el editor URP abierto por el usuario no se tocó.
  - Causa: su LOD0 tiene **3,86 millones de triángulos**.
  - Se agregó `triangleCount` a la entrada del manifiesto en Unity. Las mallas de más de 150.000 triángulos ya no generan UV2 de lightmap.
  - city-193 queda **No pasa** por presupuesto de geometría y fuera de Unity hasta rehacerlo.
- **Intento 3** ([unity-HDRP-3.log](evidencias/paso-18-sala/unity-HDRP-3.log)), con `CITY_ASSET_IDS` = los 128 exportados sin 193:
  - 128 modelos importados.
  - [validacion-HDRP.json](evidencias/paso-18-sala/validacion-HDRP.json): **128 prefabs, 0 con problemas** (LOD, mapas, colisionadores y medidas).
  - Sala `Assets/City/Generated/SalaExhibicion.unity` con los 128 assets; posiciones en [sala-HDRP.csv](evidencias/paso-18-sala/sala-HDRP.csv).
  - **128 capturas en motor** en [sala-HDRP](evidencias/paso-18-sala/sala-HDRP), con una muestra en [hoja-sala-HDRP.png](evidencias/paso-18-sala/hoja-sala-HDRP.png).
  - Observación: el piso de la sala usa el material por defecto y se ve sobreexpuesto a 30.000 lux; no afecta a los assets.
- **URP:** no se pudo importar por CLI porque el proyecto URP estaba abierto en el editor del usuario (`unity/URP/Temp/UnityLockfile`). Queda como "pendiente de importar".
- **Dictamen de los lotes** (`tools/record_quality_lotes.py`, en [dictamen-lotes.json](evidencias/paso-18-sala/dictamen-lotes.json)):
  - **107 Pasa** (PH-1 menos 193, PR-A, PR-B y PR-C) y **1 No pasa** (193).
  - Revisión hecha: miniaturas, hojas de lote, vistas cercanas a 1,65 m (Blender) y captura en motor (HDRP).
  - Las observaciones por asset (estética retro o rústica, texto WATER en la tapa, letras de bronce sin relieve geométrico) figuran en cada ficha y en ESTADO.md.
  - Ninguno está "aprobado": falta U2 y URP.
- **Catálogo:** 540 fichas, **129 con "Ver en 3D"**. Evidencia: [visor-city-353.jpg](evidencias/paso-18-sala/visor-city-353.jpg).

## Paso 19. Lote PR-C: vialidad y pavimentos (28 IDs) — 2026-11-07

- **Materiales nuevos**, procesados con `tools/process_materials.py` ([materiales.json](evidencias/paso-19-vialidad/materiales.json)):
  - Pintura vial termoplástica: blanca, amarilla y verde de ciclovía.
  - Polietileno naranja RAL 2009.
  - Hierro fundido.
- **Corrección de la fundición:** el primer proceso la dejaba metálica con 118 sRGB, por debajo del rango de 180–250 para metales. Una tapa de fundición real está cubierta de óxido oscuro dieléctrico, así que quedó no metálica con 66 sRGB ([materiales-2.json](evidencias/paso-19-vialidad/materiales-2.json)).
- **Generador:** `tools/roads.py`. Módulos de 4 m con la superficie terminada en z = 0 y la demarcación como geometría de 3 mm, con leyendas y pictogramas convertidos a malla. Piezas:
  - **Pavimentos:** calzada, carril de colectivos, ciclovía, carril de giro, separador, cordón cuneta, vereda de baldosas, rampa de cordón, cruce peatonal, línea de detención, flecha y línea discontinua.
  - **Elementos:** tacha, delineador, cono, barril, guardarraíl, bolardo retráctil, loma, senda elevada, badén, rejilla, boca de tormenta, boca de inspección, toma de bomberos, válvula, reductor modular e isleta.
- **Revisión** ([hoja-prueba-1.png](evidencias/paso-19-vialidad/hoja-prueba-1.png)). Hubo tres correcciones, verificadas en [hoja-prueba-2.png](evidencias/paso-19-vialidad/hoja-prueba-2.png):
  - 328: la franja táctil quedaba bajo la pendiente; ahora se apoya sobre la rampa.
  - 385: la boca de tormenta mostraba la cámara enterrada; quedó solo la parte visible.
  - 387: el marco tapaba el gabinete y los aros estaban fuera de lugar.
  - Además, la flecha de giro se rehízo en tres piezas para evitar un polígono que se cortaba a sí mismo, y se quitaron los chevrones de la loma porque flotaban sobre la curva.
- **Resultado:** 28 assets exportados: 235, 236, 240, 321–337 (sin 338, que viene de PH-1), 339, 384–387, 389, 399 y 400.

## Paso 20. Lote PR-D/E: cocina, baño, electrodomésticos y equipos de red (40 IDs) — 2026-11-07

- **Fuentes:** se revisó el catálogo de modelos de Poly Haven (521 modelos, [listado](../../descargas/ph-api/models.json) fuera del catálogo) para estos 40 IDs. Solo había versiones vintage o de otro tipo:
  - Televisores CRT, pava y microondas vintage.
  - Una cocina eléctrica con marca impresa (la pedida es a gas).
  - La unidad exterior de aire, que ya es city-107.
  - Por eso el lote entero es procedural.
- **Texturas nuevas** ([texturas.json](evidencias/paso-20-cocina-bano/texturas.json), SHA-256): Porcelain001 (cerámica esmaltada blanca) y Porcelain003 (esmalte negro), ambientCG 2K CC0.
- **Materiales nuevos** (`tools/pbr.py`; [materiales.json](evidencias/paso-20-cocina-bano/materiales.json), [-2](evidencias/paso-20-cocina-bano/materiales-2.json), [-3](evidencias/paso-20-cocina-bano/materiales-3.json), [-4](evidencias/paso-20-cocina-bano/materiales-4.json)):
  - Texturados: cerámica sanitaria (sRGB 221), vidrio negro (33), plástico negro (41), plástico blanco liso (212), plástico azul de cable, cromo (metal, 206), laca blanca (209), esmalte de electrodoméstico (218), espejo (metal, 231), acero inoxidable satinado de electrodoméstico (metal, 203) y chapa negra de equipos (51).
  - Físicos sin textura: LED verde, ámbar y azul, difusor LED frío, café y agua.
  - Correcciones de calibración:
    - El vidrio negro daba 9 sRGB por los brillos de la muestra. Se agregó a `pbr.process` el límite inferior `ratio_min` y quedó en 33.
    - El acero cepillado general mostraba vetas oscuras en los electrodomésticos. Se reemplazó por el inoxidable satinado (`inox_electro`).
    - El espejo mostraba las vetas de la muestra. Se agregó `rough_flat`, que deja la rugosidad uniforme.
- **Atlas de paneles impresos** `paneles_electro` de 4096 px (`tools/appliance_atlas.py`, [atlas.json](evidencias/paso-20-cocina-bano/atlas.json)):
  - Paneles: termostato, control remoto, cocina, lavavajillas, lavarropas, secarropas, microondas, horno, kiosco, cafetera, split, switch, router, patch panel y leyendas de teclado latinoamericano.
  - Textos inventados, sin marcas. Los íconos que las fuentes de Windows no traen se dibujan como formas.
  - Los generadores ubican perillas y botones con las mismas coordenadas normalizadas del atlas.
- **Generador:** `tools/household.py`, con primitivas nuevas:
  - Torneado con control de normales, secciones superelípticas con tapas en anillos, láminas del atlas, booleanos con un solo cortador por equipo y unión de piezas.
  - Detalles: patas IRAM en el tomacorriente, parrillas de fundición, cavidad del horno con rejilla y resistencias, tambor visible en el lavarropas, puertos RJ45 con jaula, muesca y contactos, rack equipado con 24 cables de parcheo y teclado con 84 leyendas.
- **Revisión:**
  - Hojas de prueba [1a](evidencias/paso-20-cocina-bano/hoja-prueba-1a.png) y [1b](evidencias/paso-20-cocina-bano/hoja-prueba-1b.png). Se corrigieron estas fallas:
    - Inodoro y bidé: estrías en el borde por subdividir tapas n-gonales (ahora son anillos con abanico) y un bloque trasero pegado (se integró al pedestal).
    - Pico de la pava corto y macizo.
    - Barras de la parrilla con puntos de dos coordenadas.
    - Acabados del inoxidable y de la chapa de los equipos.
  - Hojas finales [lote-a](evidencias/paso-20-cocina-bano/hoja-lote-a.png) y [lote-b](evidencias/paso-20-cocina-bano/hoja-lote-b.png).
  - Vistas generales y primeros planos en [revision](evidencias/paso-20-cocina-bano/revision), con hojas [cerca-a](evidencias/paso-20-cocina-bano/hoja-cerca-a.png) y [cerca-b](evidencias/paso-20-cocina-bano/hoja-cerca-b.png).
  - `tools/render_review.py` tiene ahora `CLOSE`: cámaras a 0,3–0,9 m para objetos chicos o de pared.
- **Verificación:**
  - [validacion-blender.json](evidencias/paso-20-cocina-bano/validacion-blender.json): reimportación del FBX en Blender, 40 sin problemas.
  - Perfiles de materiales y triángulos en el manifiesto. El LOD0 más pesado es el rack (91.396 triángulos); el resto queda entre 1.000 y 30.000.
  - `web.glb` para el visor, de los 40.
- **Unity HDRP** (CLI, `CITY_ASSET_IDS` = los 40; el editor URP del usuario seguía abierto):
  - [unity-HDRP.log](evidencias/paso-20-cocina-bano/unity-HDRP.log): 40 importados y sala con 168 assets. La primera validación ([validacion-HDRP-1.json](evidencias/paso-20-cocina-bano/validacion-HDRP-1.json)) marcó 11 prefabs. La causa eran los materiales físicos sin textura (LED y café), que la regla solo exceptuaba para vidrio y difusor. Se amplió la excepción en `CityCatalogValidation.cs` y la revalidación ([validacion-HDRP.json](evidencias/paso-20-cocina-bano/validacion-HDRP.json)) dio **168 prefabs, 0 con problemas**.
  - Las capturas mostraban los metales pulidos casi negros ([hoja-sala-HDRP-sin-cielo.png](evidencias/paso-20-cocina-bano/hoja-sala-HDRP-sin-cielo.png)). La sala no tenía cielo y el inoxidable y el cromo reflejaban negro.
  - Se agregó a la sala un volumen con cielo degradado de HDRP (EV 13). Se arma por reflexión, para que el código compartido compile también en URP. Además se ocultan los carteles durante las capturas, porque tapaban las piezas chicas.
  - Nuevas capturas en [sala-HDRP](evidencias/paso-20-cocina-bano/sala-HDRP) ([hoja-sala-HDRP.png](evidencias/paso-20-cocina-bano/hoja-sala-HDRP.png), [log](evidencias/paso-20-cocina-bano/unity-HDRP-sala-cielo.log)).
  - Comando nuevo sin reimportar: `CityCatalog.Editor.CityCatalogShowroom.ShowroomOnly`.
  - Los archivos de `unity/Shared` se copiaron a HDRP. **URP no se tocó**; hay que copiarlos con `Preparar.ps1` antes de usarlo.
- **Dictamen** (`tools/record_quality_lotes.py`, lote PR-D/E; [dictamen-lotes.json](evidencias/paso-20-cocina-bano/dictamen-lotes.json)): **40 Pasa**, con observaciones por asset en ESTADO.md. Ninguno está aprobado: falta U2 y URP.
- **Total del catálogo:** 205 exportados con "Ver en 3D".
  - Calidad: 147 Pasa, 1 No pasa (193) y 21 No demostrado (piloto).
  - Hay además 36 sin revisar. No son de esta sesión: son las variantes de aberturas 541–570 y las piezas de entrada 002–007 de `tools/entryway_*.py`, exportadas por otra sesión.

## Paso 21. Lote PR-F: mobiliario interior (31 IDs) — 2026-11-07

- **Fuentes:** los muebles de Poly Haven que podían servir (sofás, consola, sillones, banco) son de estilo clásico, tallado o vintage ([hoja-muebles.png](../../descargas/ph-api/hoja-muebles.png), fuera del catálogo). Se descartaron y el lote es procedural (`tools/furniture.py`).
- **Texturas nuevas** ([texturas.json](evidencias/paso-21-mobiliario/texturas.json), SHA-256): Carpet012 (alfombra de pelo) y Fabric034 (fieltro), ambientCG 2K CC0.
- **Materiales nuevos** ([materiales.json](evidencias/paso-21-mobiliario/materiales.json), [-2](evidencias/paso-21-mobiliario/materiales-2.json)):
  - Texturados: alfombra (recalibrada; la muestra tenía 20 % de píxeles bajo 30 sRGB y quedó en 0 %), fieltro gris, fieltro azul petróleo y vinilo sanitario.
  - Físicos sin textura: malla de mosquitero y brasas.
- **Generador:** reutiliza las primitivas de `household.py` y el tapizado del sillón piloto (`interior.upholstered_pad`) para el sofá de tres cuerpos. Agrega ruedas giratorias, caño cuadrado, marcos, texto en relieve y un paño de cortina con pliegues irregulares.
- **Revisión:** hojas de prueba [1a](evidencias/paso-21-mobiliario/hoja-prueba-1a.png) y [1b](evidencias/paso-21-mobiliario/hoja-prueba-1b.png); primeros planos en [revision](evidencias/paso-21-mobiliario/revision) ([cerca-a](evidencias/paso-21-mobiliario/hoja-cerca-a.png), [cerca-b](evidencias/paso-21-mobiliario/hoja-cerca-b.png)). Correcciones:
  - **019 cortina:**
    - Los pliegues eran regulares, con crestas de 7 mm de radio que se marcaban como aristas.
    - Se pasó a un paso de 15 cm con anchos y profundidades al azar (crestas de unos 2 cm).
    - Se agregó la propiedad `soft` en `pbr._prepare_shading`, que evita marcar aristas vivas en telas.
    - Se quitó la cinta de cabecera, que se abría hacia afuera.
  - **021 mosquitero:** la malla se veía negra opaca y se aclaró.
  - **523 torno:** el rotor estaba dentro del gabinete. Quedó afuera, con el eje inclinado hacia quien llega y un brazo horizontal cruzando el paso.
  - **512 mesa de laboratorio:** la tapa del gabinete tapaba la bacha. Ahora también se recorta.
  - Error de código: `sphere` recibía la cantidad de segmentos en la posición de `parent`.
- **Verificación:** [validacion-blender.json](evidencias/paso-21-mobiliario/validacion-blender.json), 31 sin problemas; perfiles de materiales y `web.glb` de los 31.
- **Unity HDRP:**
  - El intento 1 ([unity-HDRP-intento1-ilpp.log](evidencias/paso-21-mobiliario/unity-HDRP-intento1-ilpp.log)) falló por un bloqueo transitorio de `Library/ilpp.pid` durante la compilación. No había ningún proceso HDRP abierto; los procesos activos eran del editor URP del usuario y no se tocaron.
  - El intento 2 ([unity-HDRP.log](evidencias/paso-21-mobiliario/unity-HDRP.log)) importó los 31 y armó la sala con 199 assets y 31 capturas ([hoja-sala-HDRP.png](evidencias/paso-21-mobiliario/hoja-sala-HDRP.png)).
  - La validación marcó 3 por materiales físicos sin textura (malla y brasas; [validacion-HDRP-1.json](evidencias/paso-21-mobiliario/validacion-HDRP-1.json)). Se agregaron a la excepción y la revalidación dio **199 prefabs, 0 con problemas** ([validacion-HDRP.json](evidencias/paso-21-mobiliario/validacion-HDRP.json)).
- **Dictamen:** 31 **Pasa** (registrado junto con el paso 22 en `tools/record_quality_lotes.py`). Observaciones: el ropero de vestuario está gastado a propósito (esmalte con rayones) y los asientos del banco de espera no tienen perforado.

## Paso 22. Lote PR-G1: acceso, circulación y seguridad contra incendios (22 IDs) — 2026-11-07

- **Alcance:** PR-G tiene 56 pendientes y se dividió en dos.
  - **G1:** 081–094 y 096–103.
  - **G2:** servicios, envolvente, estructura y equipamiento de edificio. Queda pendiente.
  - Incluye los descartados de PH-1: 086 (era bullet, no domo), 090 (kit desarmado), 097 (rótulos en coreano) y 102 (pulsador en inglés).
- **Generador:** `tools/building.py`. Primitivas nuevas: pared curva con espesor (tambor de la puerta giratoria) y baranda sobre polilínea. Reutiliza `household.py` y `furniture.py`.
- **Material nuevo:** esmalte rojo de equipo contra incendio con desgaste leve ([materiales.json](evidencias/paso-22-edificio-acceso/materiales.json)). El rojo general tenía rayones que no corresponden a equipos mantenidos.
- **Revisión:**
  - Hoja de prueba [1](evidencias/paso-22-edificio-acceso/hoja-prueba-1.png) y primeros planos ([hoja-cerca.png](evidencias/paso-22-edificio-acceso/hoja-cerca.png)).
  - Correcciones ([hoja-correcciones.png](evidencias/paso-22-edificio-acceso/hoja-correcciones.png)):
    - 093: el perfil de la rampa tenía un escalón vertical en lugar de la pendiente.
    - 086, 100 y 101: las cámaras de primer plano estaban bajo el piso y daban imagen negra.
  - Los objetos de techo (domo, rociador, detector) se modelan en su posición de montaje, con la base arriba.
- **Verificación:** [validacion-blender.json](evidencias/paso-22-edificio-acceso/validacion-blender.json), 22 sin problemas; perfiles de materiales y `web.glb` de los 22.
- **Unity HDRP** ([unity-HDRP.log](evidencias/paso-22-edificio-acceso/unity-HDRP.log)): 22 importados, **221 prefabs, 0 con problemas** ([validacion-HDRP.json](evidencias/paso-22-edificio-acceso/validacion-HDRP.json)), sala con 221 assets y 22 capturas ([hoja-sala-HDRP.png](evidencias/paso-22-edificio-acceso/hoja-sala-HDRP.png)).
- **Dictamen** ([dictamen-lotes.json](evidencias/paso-22-edificio-acceso/dictamen-lotes.json), incluye también PR-F): 22 **Pasa**. Observaciones:
  - Techo macizo de la puerta giratoria.
  - Nombres genéricos en el tótem y el portero.
  - Manguera arrollada como vueltas concéntricas.
- **Total del catálogo:** 258 exportados.
  - Calidad: 200 Pasa, 1 No pasa (193) y 21 No demostrado (piloto).
  - 36 sin revisar, de otra sesión.
  - **Pendientes del inventario: 312.**

## Paso 23. Lote PR-G2: servicios, envolvente, estructura y equipamiento de edificio (38 IDs) — 2026-11-07

- **Textura nueva:** Travertine009, ambientCG 2K CC0 ([texturas.json](evidencias/paso-23-edificio-servicios/texturas.json)).
  - Material `travertino` con UV en modo hiladas, sRGB medio 223/203/172 ([materiales.json](evidencias/paso-23-edificio-servicios/materiales.json)).
- **Generador:** `tools/building_services.py`, que reutiliza las primitivas de `household.py`, `furniture.py` y `building.py`. Piezas:
  - **Instalaciones:** rejilla, extractor axial, medidores de luz, agua y gas, transformador seco, banco de baterías, tanque, bomba, válvula, pluvial, desagües.
  - **Envolvente:** tragaluz, cúpula, muro cortina, paneles de aluminio compuesto, parasoles, travertino.
  - **Estructura:** columna circular, viga en T invertida, losa alveolar, junta de dilatación.
  - **Cerramientos:** tabique de vidrio, puerta cortafuego, cierrapuertas.
  - **Equipamiento:** buzones, casillero de paquetería, compactadora, carrito de limpieza, lustradora, dispensadores, secador, bebedero, máquina expendedora, dispensador de turnos y cartel corporativo.
- **Revisión:** hojas de prueba [1a](evidencias/paso-23-edificio-servicios/hoja-prueba-1a.png) y [1b](evidencias/paso-23-edificio-servicios/hoja-prueba-1b.png). Correcciones:
  - 148: el cortador no llegaba al frente y la máquina expendedora quedaba cerrada, sin productos visibles.
  - 122: un faldón del tragaluz estaba girado con el signo invertido.
  - Primeros planos: [cerca-a](evidencias/paso-23-edificio-servicios/hoja-cerca-a.png) y [cerca-b](evidencias/paso-23-edificio-servicios/hoja-cerca-b.png).
- **Verificación:** [validacion-blender.json](evidencias/paso-23-edificio-servicios/validacion-blender.json), 38 sin problemas; perfiles y `web.glb` de los 38.
- **Unity HDRP:**
  - El intento 1 ([unity-HDRP-intento1-ocupado.log](evidencias/paso-23-edificio-servicios/unity-HDRP-intento1-ocupado.log)) no arrancó: el proyecto HDRP estaba abierto por otro proceso ajeno a esta sesión (`CityCatalogPushProbe.Run`, lanzado desde PowerShell). No se tocó; se esperó a que terminara.
  - El intento 2 ([unity-HDRP.log](evidencias/paso-23-edificio-servicios/unity-HDRP.log)) importó los 38. Resultado: **296 prefabs, 0 con problemas**, sala con 296 assets y 38 capturas ([hoja-sala-HDRP.png](evidencias/paso-23-edificio-servicios/hoja-sala-HDRP.png)).
- **Dictamen** ([dictamen-lotes.json](evidencias/paso-23-edificio-servicios/dictamen-lotes.json)): 38 **Pasa**. Observaciones: transformador sin envolvente, productos genéricos sin marca y nombre de edificio inventado.
- **Total del catálogo:** 296 exportados (266 del inventario).
  - Calidad: 238 Pasa, 1 No pasa (193) y 21 No demostrado (piloto).
  - 36 sin revisar, de otra sesión.
  - **Pendientes del inventario: 274.**
- **Control de versiones** (pedido del usuario: "ir haciendo commits"; elección: ignorar la caché, sin LFS):
  - Se agregó `.gitignore` y se dejó de versionar `unity/*/Library`, `Temp`, `Logs`, `UserSettings` y los `.csproj`/`.sln`. Eran unos 39.000 archivos que Unity regenera; quedan en el disco.
  - Los binarios del catálogo siguen en git normal. A partir de aquí, un commit por lote.


## Paso 24. Lote PR-H1: cercos, portones, servicios domiciliarios, techos y plantas (22 IDs) — 2026-11-08

- **Alcance:** el lote PR-H (barrio y exteriores, 49 IDs pendientes) se dividió en dos. H1 son los 22 de 166–196: portones, cercos, muros, servicios de la casa, antenas, tanque, techos, pluviales, canteros y plantas. H2 (200–237: patio, pileta, mascotas, residuos y seguridad) queda pendiente. Los edificios 161–165 son de PR-I y los vehículos 222–228 de PR-J.
- **Plantas:** Poly Haven no tiene un arbusto ornamental ni un cerco podado; sus arbustos son matas silvestres o arbustos secos del Karoo (por eso se descartó 195 en el paso 15). Se hicieron procedurales con hojas reales:
  - Atlas de hojas CC0 de ambientCG con mapa de opacidad: LeafSet022 (lanceoladas, para la ligustrina) y LeafSet024 (redondeadas, para el pitosporo). Elección en `descargas/acg-prev/leaf/hoja.png` (no versionado).
  - Cada hoja es un cuadrilátero con la UV de su recorte del atlas, medida sobre el mapa de opacidad.
  - Ligustrina: unas 22.000 hojas sobre la superficie podada con aristas redondeadas, más ralas abajo para que se vean los tallos. Arbusto: unas 9000 hojas en ramitas y en una capa exterior ondulada, sobre ramas con corteza.
  - **LOD de follaje** (`pbr._thin_foliage`): el decimado deformaría las hojas sueltas, así que el LOD conserva el 50 % (LOD1) o el 22 % (LOD2) de las hojas y las agranda para mantener la cobertura. Se activa con la propiedad `foliage` del objeto.
- **Texturas nuevas** (ambientCG 2K CC0, [texturas.json](evidencias/paso-24-barrio-cercos/texturas.json)): LeafSet022, LeafSet024, Ground048 (tierra), Bark012 (corteza) y Clay005 (arcilla para tejas).
- **Materiales nuevos** ([materiales.json](evidencias/paso-24-barrio-cercos/materiales.json), valores finales):
  - `hoja_ligustrina` y `hoja_pitosporo`, con recorte alfa y doble cara.
  - `tierra`, `corteza`, `follaje_sombra` (masa interior oscura que evita ver a través del follaje) y `terracota`.
  - `herreria_negra`, `chapa_prepintada` y `plastico_beige`.
  - `pbr.py` ahora admite `alpha_clip`: la opacidad va al alfa del color base, el fondo del atlas se rellena con el color medio de la hoja para que los mipmaps no hagan halos, y las estadísticas se miden solo sobre la hoja. Unity lo recibe como `alphaClip` en el perfil de material.
- **Generador:** `tools/neighborhood.py`, que reutiliza las primitivas de los lotes anteriores (el pilar de luz y el medidor de gas reutilizan el medidor de luz y la llave de paso de `building_services.py`). Agrega:
  - `sweep()`: barrido con ingletes, para el caño rectangular y la zapata de la bajada pluvial.
  - `extrude_y()` (tablas con punta, revoque recortado), `angle_bar()` (perfiles L de la torre del tanque), `torus()`, `leaf_cloud()` y `branches()`.
- **Revisión** ([hoja-prueba-1](evidencias/paso-24-barrio-cercos/hoja-prueba-1.png), vistas [generales](evidencias/paso-24-barrio-cercos/hoja-general-1.png) y [de cerca](evidencias/paso-24-barrio-cercos/hoja-cerca-1.png), hojas 1 a 4). Correcciones:
  - 195: las hojas se concentraban arriba y la masa interior se veía como una maceta. Se repartieron las puntas por todo el volumen y se agregó una capa exterior ondulada.
  - 192: plantas chicas y ralas; pasaron de 6 a 20 en tresbolillo.
  - 188: terracota demasiado clara y rosada (sRGB 178/95/64 → 162/87/58). Además las cobijas no tapaban la junta entre canales: los canales pasaron a ir cada 0,32 m.
  - 195 y 196: brillos blancos en las hojas; se subió la rugosidad (0,40 → 0,52 y 0,45 → 0,58).
  - 184: las riostras del trípode quedaban por fuera de las patas.
  - 181: el cable troncal sobresalía hacia arriba como una antena; ahora baja por detrás del soporte.
  - 174: el portadiarios atravesaba el poste.
  - 178: la óptica de lentes quedaba tapada por el fondo de la carcasa. Ahora la carcasa queda abierta abajo, con un bisel y un vidrio de la misma forma superelíptica.
  - 191 y 185: los aros hechos con `ring()` daban 124.000 triángulos en la reja, porque el suavizado de esquinas de `tube_path` subdivide cada punto del aro. Se reemplazaron por toros torneados: la reja quedó en 18.196 y la antena satelital en 8.776.
- **Verificación:** [validacion-blender.json](evidencias/paso-24-barrio-cercos/validacion-blender.json), 22 sin problemas. Perfiles, `web.glb` y etiquetas de las 22. La pieza más pesada es la ligustrina: 46.304 triángulos en LOD0.
- **Unity HDRP** ([unity-HDRP.log](evidencias/paso-24-barrio-cercos/unity-HDRP.log)): **318 prefabs, 0 con problemas**, y 22 capturas de la sala ([hoja-sala-HDRP.png](evidencias/paso-24-barrio-cercos/hoja-sala-HDRP.png)). Las hojas con recorte alfa se ven bien en HDRP. En URP queda por comprobar.
- **Dictamen** ([dictamen-lotes.json](evidencias/paso-24-barrio-cercos/dictamen-lotes.json)): 22 **Pasa**. Observaciones:
  - Número de casa inventado (1450).
  - El cable de fibra está modelado a 0,5 m del piso, para ubicarlo entre postes.
  - El cantero usa las plantas de Poly Haven del puesto de flores.
- **Total del catálogo:** 318 exportados (288 del inventario).
  - Calidad: 260 Pasa, 1 No pasa (193), 21 No demostrado (piloto) y 36 sin revisar (de otra sesión).
  - **Pendientes del inventario: 252.**
- **Unity URP:** el editor URP que bloqueaba la CLI ya está cerrado. `unity/Shared` está más nuevo que `unity/URP` en `CityCatalogTools.cs` y `CityPlayer.cs` (cambios de otra sesión). Antes de importar en URP hay que correr `Preparar.ps1`.

## Paso 25. Lote PR-H2: patio, pileta, mascotas, residuos y seguridad (27 IDs) — 2026-11-08

- **Alcance:** los 27 IDs restantes de PR-H: 200–204, 206–221, 229, 231–234 y 237. Con esto queda cerrado el lote de barrio y exteriores. 233 (teléfono, descartado de Poly Haven en el paso 15) se hizo aquí.
- **Textura nueva:** Tiles067 (venecitas hexagonales celestes), ambientCG 2K CC0 ([texturas.json](evidencias/paso-25-barrio-patio/texturas.json)).
- **Materiales nuevos** ([materiales.json](evidencias/paso-25-barrio-patio/materiales.json)), todos en el rango PBR:
  - `venecita`, `barro`, `plastico_verde`, `alimento`, `ceniza` y `bolsa_residuos`.
  - Lonas (`lona_azul`, `lona_cruda`, `lona_verde`), tintes de la muestra de lino Fabric066.
- **Generador:** los constructores se agregaron a `tools/neighborhood.py`.
  - `fabric()`: tela como grilla con espesor, usada en la hamaca, la sombrilla, la reposera, el cobertor y la ropa tendida.
  - `joined_cutter()`: une varios cortadores en un solo booleano.
  - El arbusto de city-195 pasó a ser `shrub()`, parametrizado por escala y cota. El macetón (221) lo reutiliza a escala 0,52; city-195 no cambia (misma semilla y mismo orden de sorteo).
- **Revisión** ([hoja-prueba-1](evidencias/paso-25-barrio-patio/hoja-prueba-1.png), [generales](evidencias/paso-25-barrio-patio/hoja-general-1.png) y [de cerca](evidencias/paso-25-barrio-patio/hoja-cerca-1.png), hojas 1 a 5). Correcciones:
  - 229: faltaba importar `caster`, así que el carrito no se construía.
  - 200: el agua era un volumen de 1,30 m y su refracción dejaba el vaso casi negro. Ahora es una lámina de 3 cm y se ven las venecitas, la escalera romana y la luz.
  - 203: las brasas parecían piedras sueltas sobre la mesada. Se agregó un lecho de ceniza y tres montículos de carbón con brasas en el centro, uno de ellos en el brasero.
  - 218: la bolsa de residuos era una esfera lisa y brillante. Ahora tiene arrugas (desplazamiento Voronoi) y un polietileno mate propio.
  - 213: 140 croquetas biseladas daban 33.146 triángulos; sin bisel quedan 5706.
- **Verificación:** [validacion-blender.json](evidencias/paso-25-barrio-patio/validacion-blender.json), 27 sin problemas. Perfiles, `web.glb` y etiquetas de las 27. La pieza más pesada es la jaula para aves: 26.732 triángulos en LOD0.
- **Unity HDRP** ([unity-HDRP.log](evidencias/paso-25-barrio-patio/unity-HDRP.log)): **345 prefabs, 0 con problemas**, y 27 capturas de la sala ([hoja-sala-HDRP.png](evidencias/paso-25-barrio-patio/hoja-sala-HDRP.png)). El agua y los vidrios transparentes, las lonas y el pitosporo del macetón se ven bien.
- **Dictamen** ([dictamen-lotes.json](evidencias/paso-25-barrio-patio/dictamen-lotes.json)): 27 **Pasa**. Observaciones:
  - La pileta es un bloque de corte con el terreno a la vista, para encastrarla en el juego.
  - Nombre de la cucha inventado (TOBY).
  - Leyendas genéricas en la garita (SEGURIDAD) y en el teléfono, sin marcas.
- **Total del catálogo:** 345 exportados (315 del inventario).
  - Calidad: 287 Pasa, 1 No pasa (193), 21 No demostrado (piloto) y 36 sin revisar (de otra sesión).
  - **Pendientes del inventario: 225.**

## Paso 26. Lote PR-K1: portal, senderos, puentes, servicios y miradores del parque (19 IDs) y medidas reales — 2026-11-08

- **Alcance:** PR-K (parque) tiene 67 IDs pendientes y se dividió en tres. K1 son estos 19: 401, 404, 405, 407–410, 412–423. Quedan K2 (426–436 y 440–449: arte, jardín, agua, fauna y casetas) y K3 (451–455, 457–473, 475, 476 y 478–480: herramientas, riego, iluminación, gimnasio y juegos). 410 (banco, descartado de Poly Haven en el paso 15) se hizo aquí. 417 y 446 también figuran en PR-I; se modelan como módulos chicos dentro del parque.
- **Texturas nuevas** (ambientCG 2K CC0, [texturas.json](evidencias/paso-26-parque-senderos/texturas.json)): Grass004 (césped), Gravel041 (grava) y Rope001 (soga).
- **Materiales nuevos** ([materiales.json](evidencias/paso-26-parque-senderos/materiales.json)): `cesped`, `grava`, `soga` y `plastico_marron`.
- **Generador:** `tools/park.py`, que reutiliza las primitivas del barrio (`sweep`, `fabric`, `torus`, `leaf_cloud`, `branches`). Piezas:
  - Portal con faroles, arco con volutas y portones abiertos; senderos de grava (con piedras sueltas) y de madera; puente en arco; escalera de durmientes con taludes; baranda de soga; banco de fundición.
  - Parrillero, papelera de listones, contenedor de orgánicos de 240 L, fuente de agua potable con bebedero para perros, surtidor de botellas, módulo de baños con rampa y cambiador de bebés.
  - Pérgola botánica con enredadera (unas 17.000 hojas), mirador con atril, observatorio de aves con mirillas, torre de avistamiento de 6,8 m con tres tramos y telescopio público.
- **Revisión** ([hoja-prueba-1](evidencias/paso-26-parque-senderos/hoja-prueba-1.png), [generales](evidencias/paso-26-parque-senderos/hoja-general-1.png) y [de cerca](evidencias/paso-26-parque-senderos/hoja-cerca-1.png), hojas 1 a 4). Correcciones:
  - 401: las letras de bronce sobre la chapa oscura casi no se leían, y el arco inferior cruzaba el cartel. Las letras pasaron a blanco y el cartel se adelantó 3,5 cm.
  - 417: el pictograma de persona parecía una "i"; ahora tiene brazos y piernas.
  - 419: la enredadera quedaba rala; se duplicaron las hojas y se agrandaron un poco.
- **Medidas reales (corrección del pipeline).** La torre (422) figuraba con 6,5 × 6,5 × 7,7 m y mide 3,39 × 3,53 × 6,80 m. El motivo: `catalog.build` y `verify_fbx` medían con la caja local de cada objeto llevada al mundo, y si el objeto está girado esa caja se agranda.
  - Ahora ambos miden sobre los vértices evaluados, con `world_bounds()` del nuevo `tools/measure_dimensions.py`.
  - La misma herramienta recalculó las medidas de los 364 exportados sin reconstruirlos ([medidas-corregidas-catalogo.json](evidencias/paso-26-parque-senderos/medidas-corregidas-catalogo.json)). Cambiaron 27, 13 de ellos en 2,5 cm o más. Ejemplos: perchero (008) de 0,90 a 0,45 m de ancho, tanque elevado (186) de 2,90 a 1,21 m de profundidad, puerta giratoria (081) de 2,74 a 2,10 m.
  - Los 13 se verificaron con la medida nueva ([validacion-medidas-corregidas.json](evidencias/paso-26-parque-senderos/validacion-medidas-corregidas.json)), sin diferencias. Las etiquetas se regeneraron.
- **Verificación:** [validacion-blender.json](evidencias/paso-26-parque-senderos/validacion-blender.json), 19 sin problemas. Perfiles, `web.glb` y etiquetas de las 19. La pieza más pesada es la pérgola botánica: 49.296 triángulos en LOD0.
- **Unity HDRP** ([unity-HDRP.log](evidencias/paso-26-parque-senderos/unity-HDRP.log)): **364 prefabs, 0 con problemas**, y 19 capturas ([hoja-sala-HDRP.png](evidencias/paso-26-parque-senderos/hoja-sala-HDRP.png)). Las etiquetas de esa sala se generaron antes de corregir las medidas: 404 y 422 todavía muestran las medidas viejas. Se actualizan en la próxima importación.
- **Dictamen** ([dictamen-lotes.json](evidencias/paso-26-parque-senderos/dictamen-lotes.json)): 19 **Pasa**. Observaciones:
  - Leyendas genéricas en el portal.
  - Los baños se modelaron solo por fuera.
  - El panel del mirador usa el atlas de cartelería.
- **Total del catálogo:** 364 exportados (334 del inventario).
  - Calidad: 306 Pasa, 1 No pasa (193), 21 No demostrado (piloto) y 36 sin revisar (de otra sesión).
  - **Pendientes del inventario: 206.**

## Paso 27. Unity URP: importación y validación U1 de todo el catálogo — 2026-11-08

- **Contexto:** URP estaba pendiente desde el paso 18 porque el editor del usuario tenía el proyecto abierto. Ya estaba cerrado (no existía `unity/URP/Temp/UnityLockfile`) y tenía 178 prefabs viejos.
- **Sincronización:** se corrió `unity/Preparar.ps1`. URP recibió las versiones de `unity/Shared` de `CityCatalogTools.cs` y `CityPlayer.cs`, que la otra sesión había actualizado (catálogo paginado en el editor e impulso de empuje limitado). HDRP ya estaba al día.
- **Prueba** ([prueba/](evidencias/paso-27-urp/prueba/), [unity-URP-prueba.log](evidencias/paso-27-urp/unity-URP-prueba.log)): 8 assets elegidos por pipeline: puerta, cocina, portón, arbusto y ligustrina con recorte alfa, pileta con agua, pérgola con enredadera y torre.
  - Compiló sin errores y las 8 capturas se ven bien.
  - La validación marcó 23 prefabs con problemas, pero eran prefabs viejos que no se reimportaron en la prueba: sus materiales se habían creado antes de que existieran algunos mapas (por ejemplo `pintura_equipo`).
- **Importación completa** ([unity-URP.log](evidencias/paso-27-urp/unity-URP.log)): los 363 exportados menos city-193, que está rechazado por su peso.
  - Resultado: **363 prefabs, 0 con problemas** ([validacion-URP.json](evidencias/paso-27-urp/validacion-URP.json)).
  - Sala de exhibición con 363 capturas ([hojas 1 a 7](evidencias/paso-27-urp/hoja-sala-URP-1.png), [sala-URP/](evidencias/paso-27-urp/sala-URP/)). Se revisaron las siete hojas: maderas, metales, vidrios, hojas con recorte alfa, agua y lonas se ven bien en URP.
- **Estado de motor en el manifiesto:** el nuevo `tools/record_engine_status.py` toma el estado de cada asset de la validación más reciente de cada pipeline: URP la de este paso, HDRP la completa del paso 26 ([estado-motor.json](evidencias/paso-27-urp/estado-motor.json)).
  - Se actualizaron 727 campos. Los 235 que decían "pendiente de reimportar" en HDRP se habían validado en los pasos 20 a 26, pero nadie había actualizado el campo.
  - Si un FBX se reconstruye después de una validación, su estado sigue pendiente.
  - Resultado: **URP 363 y HDRP 364 "importado y validado (U1)"**; city-193 queda sin importar en URP.
- **Pendiente:** el recorrido jugable U2 en ambos pipelines, necesario para aprobar los assets. **Aprobados: 0.**

## Paso 28. Revisión humana, estado "corregido" y documentación de traspaso — 2026-11-08

- **Contexto:** el usuario pidió leer la documentación que armó la otra sesión (Codex/GPT), actualizar el catálogo y seguir con PR-K2. Se leyeron:
  - `AGENTS.md`, [CONTINUAR.md](CONTINUAR.md), [FLUJO-DE-ASSETS.md](FLUJO-DE-ASSETS.md) e [INVENTARIO-VERIFICADO.md](INVENTARIO-VERIFICADO.md).
  - [CRITERIOS-AAA.md](CRITERIOS-AAA.md) y los planes históricos.
  - El catálogo local editable (`ver-catalogo.cmd` / `tools/serve_catalog.py`).
- **Revisión humana atendida.** El usuario marcó 17 fichas como "Requiere revisión" (10 al empezar y 7 más mientras se trabajaba). Antes y después: [antes](evidencias/paso-28-revision-humana/antes-general-1.png), [después, general](evidencias/paso-28-revision-humana/despues-general-1.png) y [después, de cerca](evidencias/paso-28-revision-humana/despues-cerca-1.png).
  - **022 reja:** las grapas de amure se soldaron al marco.
  - **094 salvaescaleras:** la plataforma atravesaba la escalera; ahora está estacionada al pie, el riel baja en horizontal y las barras pivotan desde el carro.
  - **098 gabinete de hidrante:** manguera chata continua en serpentina, conectada a una válvula angular con alimentación.
  - **110 transformador seco:** parantes en el bastidor, barras de cobre sobre aisladores y cartel colgado del bastidor.
  - **139 compactadora:** rediseñada como enfardadora vertical (cabezal de prensa, cilindro, puertas de carga y expulsión, tablero y grupo hidráulico).
  - **140 carrito de limpieza:** la bolsa entra por un aro abierto.
  - **141 lustradora:** sin el cable naranja.
  - **204 horno de barro:** boca en arco con portal y la puerta colocada; chimenea con collarín y sombrerete.
  - **231 garita:** el alféizar era una losa a media altura; pasó a ser un marco.
  - **422 torre:** parantes en los pasamanos.
  - **423 telescopio:** la horquilla se une a la rótula y sostiene el cuerpo con pernos.
  - **522 atril:** tapa apoyada que baja hacia el orador y micrófono hacia el orador. La primera corrección dejó la pendiente al revés y el usuario lo volvió a observar.
  - **523 torno:** molinete trípode al costado, con eje y brazos a 45°. El usuario lo revisó y lo marcó "Sin observaciones".
  - **Puertas 542, 544, 545 y 548:** la palanca de las manijas apunta hacia las bisagras (en `door_variants.py` siempre apuntaba a −X).
  - **Puertas dobles en el visor web:** los `web.glb` de 544, 545 y 550 tenían una animación por hoja y el visor reproducía solo la primera. En Blender 5.2 el modo `SCENE` del exportador glTF sigue separando por objeto; `export_web.py` usa ahora `ACTIVE_ACTIONS` para todo asset interactivo. Se reexportaron los 40 interactivos y cada uno tiene una sola animación (las dobles, con 2 canales).
- **Estado "corregido"** (pedido del usuario: "con la misma variable pero en otro estado"). `humanReview.status` tiene un estado nuevo, "corregido", que se ve como "Corregido · revisar de nuevo".
  - El comentario del usuario queda intacto. Lo corregido va en `humanReview.correction` (fecha, paso, resumen y estado anterior).
  - Cambios: `serve_catalog.py` lo acepta; el catálogo lo muestra con su marca, el texto de la corrección, un filtro "Corregidos para revisar" y el contador. Se agregó un test que comprueba que el detalle se conserva al volver a revisar. 4 tests pasan.
  - El estado lo escribe `tools/record_corrections.py` ([correcciones.json](evidencias/paso-28-revision-humana/correcciones.json)): **16 fichas en "corregido"**.
  - Hallazgo: los dos primeros intentos no persistían porque `catalog.save` toma a propósito `humanReview` del disco (protege la revisión del usuario de los generadores). El script escribe ahora como el servidor del catálogo: reemplazo atómico si el archivo no cambió.
- **Física** (`CityCatalogPhysics.cs`):
  - Masa para 14 objetos sueltos de los lotes H y K: lustradora, enrollador, reposera, sombrilla, hamaca, cucha, comedero, bebedero, jaula, tendedero, contenedores de 1100 y 240 L, compostera y carrito.
  - Colisión por malla para 6 piezas transitables: pileta, portal, puente, pérgola botánica, mirador y torre.
  - Se sincronizó con `Preparar.ps1` y se reimportaron las 20 piezas en HDRP y URP ([fisica/](evidencias/paso-28-revision-humana/fisica/)). Se comprobó el Rigidbody del contenedor, la masa del carrito y los MeshCollider del puente.
- **Verificación:**
  - [validacion-blender.json](evidencias/paso-28-revision-humana/validacion-blender.json): 17 sin problemas.
  - Unity ([hoja HDRP](evidencias/paso-28-revision-humana/hoja-sala-HDRP.png), [hoja URP](evidencias/paso-28-revision-humana/hoja-sala-URP.png)): **HDRP 364 y URP 363 prefabs, 0 con problemas.**
  - `tools/record_engine_status.py` dejó el estado U1 del paso 28 en el manifiesto.
  - El dictamen de las 13 piezas mías corregidas apunta a la evidencia del paso 28 (`REVISED` en `record_quality_lotes.py`). Las 4 puertas son variantes de la otra sesión y siguen "Sin revisar" en calidad.
- **Documentación de traspaso:**
  - [INVENTARIO-VERIFICADO.md](INVENTARIO-VERIFICADO.md): corte nuevo, generado con el nuevo `tools/inventory_report.py` (364 construidos, 364 GLB, 364 prefabs HDRP, 363 URP, 206 pendientes).
  - [CONTINUAR.md](CONTINUAR.md): próximas tareas.
  - [FLUJO-DE-ASSETS.md](FLUJO-DE-ASSETS.md): estado "corregido", `record_engine_status.py` e `inventory_report.py`.
  - `.gitignore` deja fuera la vista local regenerable (`catalogo-local.js` y `modelos-locales/`), como pide `AGENTS.md`.
- **Pendiente:** el usuario vuelve a revisar las 16 fichas "corregido". Después sigue PR-K2.

## Paso 29. Lote PR-K2: arte, jardín, agua, fauna y casetas del parque (21 IDs) y segunda vuelta de revisión humana — 2026-11-08

- **Alcance:** 426–436 y 440–449. Queda PR-K3: 451–455, 457–473, 475, 476 y 478–480.
- **Texturas nuevas** (ambientCG 2K CC0, [texturas.json](evidencias/paso-29-parque-agua-fauna/texturas.json)): Bricks100 (sillares), Rock060 (roca) y Bamboo001B (caña).
- **Materiales nuevos** ([materiales.json](evidencias/paso-29-parque-agua-fauna/materiales.json)):
  - `sillar_piedra` (muestra 2:1 de 2,0 × 1,0 m, UV en hiladas), `roca` y `bambu`.
  - `petalo_rojo` y `petalo_blanco`. Al rojo se le puso un piso de luminancia porque tenía un 4 % de píxeles bajo 30 sRGB.
- **Generador:** se agregó a `tools/park.py`.
  - `rock()`: roca con ruido suave y base aplanada.
  - `water()`: lámina de agua.
  - `blob()`: contorno orgánico.
  - `_rose_bush()`: rosal con tallos, hojas en atlas y flores de pétalos modelados.
  - `_lily()`: nenúfar con hojas de alturas escalonadas y flor.
  - Se reutilizan `shrub()`, `leaf_cloud()`, `fabric()` y las plantas de Poly Haven del puesto de flores.
- **Revisión** ([prueba](evidencias/paso-29-parque-agua-fauna/hoja-prueba-1.png), [generales](evidencias/paso-29-parque-agua-fauna/hoja-general-1.png) y [de cerca](evidencias/paso-29-parque-agua-fauna/hoja-cerca-1.png)). Correcciones:
  - 441, 443 y 447: faldones del techo girados con el signo invertido (formaban una V).
  - 441: la malla del frente lo tapaba de negro.
  - 434: la lámina de agua eran paneles planos que flotaban delante de las rocas; ahora baja pegada a su cara. Se quitó la espuma de esferas.
  - 432: las hojas superpuestas a la misma altura se veían negras.
  - 449: el aro del borde no calzaba con la batea.
  - 428: el jardín vertical era ralo; ahora tiene unas 8000 hojas.
  - 433: los chorros quedaban demasiado finos.
- **Física:** masa para el bebedero, la tolva y la carretilla, y colisión por malla para el puente y la caseta. Se sincronizó con `Preparar.ps1`.
- **Segunda vuelta de revisión humana.**
  - El usuario marcó "Sin observaciones" en 9 de las 16 fichas corregidas en el paso 28: las 4 puertas, el atril, el horno, la torre, el telescopio y el torno.
  - Observó 4 fichas nuevas, todas corregidas ([antes y después](evidencias/paso-29-parque-agua-fauna/hoja-revision-humana-cerca-1.png)):
    - **169 alambrado:** la malla se veía negra. El glTF de Poly Haven marca alfa sobre un JPG sin canal alfa y publica la opacidad aparte. `polyhaven_assets.py` ahora usa el mapa real (`separate_map()` lo descarga si falta; se registra el SHA-256 en el log de construcción).
    - El mismo defecto afectaba a la rejilla de **035** (equipo de audio) y a **107** (aire acondicionado). En 107 el glTF usaba además la opacidad como color; ahora toma `02_diff`. Las hojas de 193 tienen el mismo problema, pero esa ficha ya está rechazada.
    - **173 medidor de gas:** la puerta giraba hacia adentro del muro. Ahora está cerrada en reposo y tiene animación de apertura de 105° hacia afuera (la ficha pasa a interactiva).
    - **429 macizo:** los ladrillos de borde mostraban la textura de pared, con varios ladrillos dentro de cada pieza. Ahora son ladrillos macizos de terracota.
    - **441 hotel de insectos:** las cañas atravesaban la pared y los ladrillos flotaban.
  - Las 4 quedaron en "corregido" (`record_corrections.py`).
- **Verificación:** [validacion-blender.json](evidencias/paso-29-parque-agua-fauna/validacion-blender.json), 27 sin problemas, incluida la animación del medidor de gas. Perfiles, `web.glb` y etiquetas.
- **Unity:** HDRP y URP con el lote completo y luego con las 6 piezas corregidas ([hoja HDRP](evidencias/paso-29-parque-agua-fauna/hoja-sala-HDRP.png), [hoja URP](evidencias/paso-29-parque-agua-fauna/hoja-sala-URP.png)). Resultado: **HDRP 385 y URP 384 prefabs, 0 con problemas.** El estado U1 del paso 29 está en el manifiesto.
- **Mapas descargados de Poly Haven** ([polyhaven-mapas-separados.json](evidencias/paso-29-parque-agua-fauna/polyhaven-mapas-separados.json), SHA-256): `boombox_speakers_opacity_2k`, `exterior_aircon_unit_02_diff_2k` y `modular_chainlink_fence_wire_alpha_4k`.
- **Dictamen** ([dictamen-lotes.json](evidencias/paso-29-parque-agua-fauna/dictamen-lotes.json)): 21 **Pasa**. Observaciones:
  - Obra de la escultura inventada.
  - La lámina de agua de la cascada es estática.
  - La colmena no tiene abejas.
- **Total del catálogo:** 385 exportados (355 del inventario). Calidad: 327 Pasa, 1 No pasa, 21 No demostrado y 36 sin revisar. **Pendientes del inventario: 185.**
- **Revisión humana al cierre:**
  - 11 fichas sin observaciones y 10 corregidas para volver a revisar.
  - Mientras se cerraba el paso entraron tres observaciones nuevas, que quedan para el paso siguiente:
    - 122 tragaluz: el zócalo de hormigón debería estar hueco.
    - 384 rejilla pluvial: la rejilla está superpuesta al hormigón sin hueco.
    - 385 boca de tormenta: la boca parece superpuesta y titila al mover la cámara.

## Paso 30. Lote PR-K3: herramientas, riego, iluminación, gimnasio y juegos del parque (27 IDs) — 2026-11-08

- **Alcance:** 451–455, 457–473, 475, 476 y 478–480. Con este lote la categoría Parque (401–480) queda completa.
- **Textura nueva** (ambientCG 2K CC0, [texturas.json](evidencias/paso-30-parque-juegos/texturas.json)): Ground054 (arena).
- **Materiales nuevos** ([materiales.json](evidencias/paso-30-parque-juegos/materiales.json)): `arena`, `pintura_verde` y `pintura_amarilla` (pintura en polvo de los equipos de gimnasio y juegos, no metálica). Los tres quedan dentro del rango PBR.
- **Generador:** se agregó a `tools/park.py`.
  - `_plate()`: cartel de instrucciones con texto en relieve.
  - `_gym_post()`: poste de equipamiento con base.
  - `_wrap_cylinder()`: curva un texto sobre la cara de un cilindro (rótulo del tanque de lluvia).
- **Diseño por grupos:**
  - **Herramientas apoyadas en el suelo:** rastrillo, azada, tijera de podar, cortacésped y sopladora.
  - **Riego y compost:** compostera de tres bateas, tanque de lluvia, programador con caja de válvulas y cinta de goteo.
  - **Iluminación y energía:** reflector, luminaria solar, baliza, guirnalda en catenaria, cámara de fototrampeo y panel fotovoltaico.
  - **Gimnasio:** siete equipos verdes y amarillos con cartel.
  - **Juegos:** tobogán, subibaja, trepador de cuerdas, arenero y tirolesa.
- **Revisión** ([prueba](evidencias/paso-30-parque-juegos/hoja-prueba-1.png), [generales](evidencias/paso-30-parque-juegos/hoja-general-1.png) y [de cerca](evidencias/paso-30-parque-juegos/hoja-cerca-1.png)). Correcciones antes de construir:
  - Tobogán: la escalera pasa a −X para que las barandas no crucen la entrada; las patas del canal no lo atraviesan.
  - Tirolesa: escalones al costado de la plataforma, con largueros; el carro queda estacionado cerca del tope.
  - Subibaja: los topes de caucho van en el suelo, no colgados de la viga.
  - Tanque de lluvia: se quitó la bajada que colgaba en el aire (ahora tiene embudo con filtro en la tapa) y el rótulo se curva sobre el tanque.
  - Programador: los controles quedaban dentro del gabinete; ahora están en su frente.
  - Reflector: aletas de disipación como anillos alrededor del cuerpo.
  - Baliza: las ranuras cortaban el cuerpo en rodajas; ahora quedan las esquinas.
  - Tijera: empuñaduras sobre los mangos.
  - Cámara de fototrampeo: carcasa plástica en vez de tela.
  - Arenero: la pala apoya sobre la arena.
- **Física:** masa para las herramientas, el reflector y la luminaria solar, y colisión por malla para la compostera, el tobogán, el trepador, el arenero y la tirolesa. Se sincronizó con `Preparar.ps1`.
- **Verificación:** [validacion-blender.json](evidencias/paso-30-parque-juegos/validacion-blender.json), 27 sin problemas. Perfiles, `web.glb` y etiquetas.
- **Unity:** **HDRP 412 y URP 411 prefabs, 0 con problemas** ([hoja HDRP](evidencias/paso-30-parque-juegos/hoja-sala-HDRP.png), [hoja URP](evidencias/paso-30-parque-juegos/hoja-sala-URP.png)). El estado U1 del paso 30 está en el manifiesto.
- **Dictamen** ([dictamen-lotes.json](evidencias/paso-30-parque-juegos/dictamen-lotes.json)): 27 **Pasa**. Observaciones:
  - Las lámparas de la guirnalda no emiten luz en el motor.
  - La tirolesa no tiene animación de recorrido.
- **Total del catálogo:** 412 exportados (382 del inventario). Calidad: 354 Pasa, 1 No pasa, 21 No demostrado y 36 sin revisar. **Pendientes del inventario: 158.**
- **Revisión humana:** sin cambios. Siguen abiertas 122 (tragaluz), 384 (rejilla pluvial) y 385 (boca de tormenta).

## Paso 31. Tercera vuelta de revisión humana: tragaluz, rejilla pluvial y boca de tormenta — 2026-11-08

- **Alcance:** las tres observaciones que quedaron abiertas en el paso 29. En los tres casos había piezas macizas superpuestas donde debía haber un hueco ([antes](evidencias/paso-31-revision-humana/hoja-antes-cerca-1.png), [después de cerca](evidencias/paso-31-revision-humana/hoja-despues-cerca-1.png) y [general](evidencias/paso-31-revision-humana/hoja-despues-general-1.png)).
  - **122 tragaluz** ("la parte de cemento tendría que estar hueca"): el zócalo era un bloque macizo. Ahora es un brocal de 10 cm alrededor del vano y el marco base es un aro (`tools/building_services.py`).
  - **384 rejilla pluvial** ("está superpuesta al cemento, debería tener un hueco"): la rejilla estaba apoyada sobre el asfalto macizo. Ahora la calzada tiene el hueco del marco y debajo hay una cámara de hormigón con fondo.
  - **385 boca de tormenta** ("parece superpuesta y hace un efecto raro al mover la cámara"): la garganta era un bloque negro, y las barras de la rejilla compartían plano con la cuneta, lo que producía el titileo. Ahora la boca del cordón abre a una cámara hueca bajo la vereda. La rejilla va en un vano con marco y pozo, 2 mm bajo el borde.
- **Código:**
  - `tools/roads.py` ahora usa los cortes de `household` (`cutter_box`, `cut`, `finish`).
  - `render_review.py` tiene vistas de cerca desde la calzada para 384 y 385.
  - `labels.py` reintenta la escritura de cada PNG: en Windows otro proceso puede tener el archivo abierto un instante, y dos corridas fallaron así.
- **Verificación:** [validacion-blender.json](evidencias/paso-31-revision-humana/validacion-blender.json), 3 sin problemas. Perfiles, `web.glb` y etiquetas.
- **Unity:** HDRP 412 y URP 411 prefabs, 0 con problemas. Capturas en `sala-HDRP` y `sala-URP` de la carpeta del paso.
- **Revisión humana:** `record_corrections.py` (paso 31) pasó las tres fichas a **corregido**. Quedan 13 fichas para volver a revisar y ninguna observación abierta.
- **Commits:** desde el paso 30, un `.gitignore` local (no commiteado) ignora `Catalogo/registro` y `Catalogo/labels`. Por pedido del usuario, la evidencia de los pasos 30 y 31 queda solo en disco; los documentos ya versionados se siguen commiteando.

## Constructor de casas jugables — 2026-11-08

- **Plano:** editor de Unity con propuesta reproducible, grilla de 4 m, edición de aberturas y reapertura del JSON con muebles ajustados. El segundo piso muestra el apoyo inferior y reserva el hueco y los desembarcos.
- **Ensamble:** reutiliza los módulos `city-481` a `city-485`, las aberturas `city-001` y `city-017` y el mobiliario residencial. La escalera de 3,25 m deriva de `city-486` y la animación de `city-167` se incorpora al prefab de cada casa. Se probaron una casa de revoque con cubierta plana y otra de ladrillo visto con planta alta retirada y cubierta a dos aguas.
- **Entrega:** cada generación guarda un prefab y una escena FPS propios. Las pruebas de editor verificaron mallas persistidas, materiales, casos inválidos, colisiones del portón y paso por aberturas. En Play Mode, el CharacterController del jugador atravesó las aberturas de ambas casas y subió y bajó la escalera. El portón se detuvo ante el jugador en ambos pipelines. [Informe URP](evidencias/constructor-de-casas/URP/URP.md) y [reporte HDRP](evidencias/constructor-de-casas/HDRP/HDRP.md).
- **Guía:** [Constructor de casas](CONSTRUCTOR-DE-CASAS.md). Los informes locales, planos y capturas quedan en [evidencias del constructor](evidencias/constructor-de-casas/).
- **Reapertura del plano:** el constructor podía mostrar un borrador vacío con un recorrido existente abierto. Cada nueva entrega guarda `Plano.json` y el botón **Editar plano del recorrido abierto** lo carga. Se adjuntaron los planos de ambos ejemplos en URP y HDRP. Se probó mover un dormitorio desde la ventana URP y se verificó en HDRP que las dos casas generadas conservan el plano completo.
- **Entrada principal:** se habilitó en muros exteriores de planta baja con acceso libre, incluidos los laterales. El modo Aberturas marca las ubicaciones posibles y **Completar aberturas** cubre la entrada y conexiones faltantes. Se reprodujo la restricción anterior en Unity y se comprobó en HDRP la entrada lateral, su reemplazo, el aviso único si falta y la generación de las dos casas de prueba.

## Pasos 32 a 39. Producción de los 158 IDs pendientes y del jacarandá; inventario completo — 2026-11-08

Pedido del usuario: "terminar de generar los modelos". Se produjeron todos los IDs pendientes en seis lotes y se rehízo city-193, el único que no pasaba.

### Lotes y generadores nuevos

| Paso | Lote | IDs | Generador | Evidencia |
|---|---|---|---|---|
| 32 | PR-L1 comercio e interiores | 013, 496–501, 503–510, 525 | `tools/commerce.py` | [paso-32-comercio](evidencias/paso-32-comercio/) |
| 33 | PR-L2 mobiliario urbano | 526–540 | `tools/street.py` | [paso-33-mobiliario-urbano](evidencias/paso-33-mobiliario-urbano/) |
| 34 | PR-L3 avenida | 340–344, 355–360, 362–370, 380–382, 391–398 | `tools/avenue.py` | [paso-34-avenida](evidencias/paso-34-avenida/) |
| 35 | PR-L4 ciudad | 270–272, 274, 289–296, 300–305, 308–312, 315–320 | `tools/cityworks.py` | [paso-35-ciudad](evidencias/paso-35-ciudad/) |
| 36 | PR-J vehículos | 222–228, 275–288, 299, 313, 314, 371–379 | `tools/vehicles.py` | [paso-36-vehiculos](evidencias/paso-36-vehiculos/) |
| 37 | PR-I edificios | 161–165, 241–269 | `tools/buildings.py` | [paso-37-edificios](evidencias/paso-37-edificios/) |
| 38 | Jacarandá | 193 | `tools/trees.py` | [paso-38-jacaranda](evidencias/paso-38-jacaranda/) |

- **Despacho:** `catalog.py` importa los siete módulos antes de `park`. El 193 lo construye ahora `trees.py`, ya no Poly Haven.
- **Materiales nuevos** (`pbr.py`, [materiales del paso 32](evidencias/paso-32-comercio/materiales.json) y [del paso 38](evidencias/paso-38-jacaranda/materiales.json)):
  - `fruta_roja`, `fruta_naranja`, `fruta_amarilla` y `fruta_verde`.
  - `pan`, `carton`, `plastico_rojo` y `fiambre`.
  - `flor_jacaranda`: atlas LeafSet022 teñido de lila, con recorte alfa.
  - Todos tienen 0 % de píxeles fuera de 30–240 sRGB.
  - Colores emisivos `led_rojo`, `led_blanco` y `lente_apagada` (semáforos y pantallas).
- **Piezas comunes nuevas:**
  - Cabezal de semáforo, pantallas de texto y gabinetes de vereda.
  - Celosía reticulada (torre grúa).
  - Carrocería por estaciones (`_hull`), ruedas con llanta y rayos, ruedas de bicicleta.
  - Cabina de camión, chasis, bogies.
  - Fachadas con ventanas por piso (`_facade_windows` y `_place_side`), parapetos y azotea.
- **Todo es genérico:** leyendas inventadas, sin marcas, operadores, instituciones ni escudos reales.

### Revisión visual y correcciones

- Cada lote tiene su hoja de prueba (miniaturas), hojas generales y hojas de primer plano.
- Correcciones antes de construir:
  - Productos de góndola orientados hacia el pasillo.
  - Canastos que encastran sin atravesarse.
  - Patas y manijas del armario refrigerado.
  - Perchas radiales.
  - Laterales escalonados del exhibidor de frutas.
  - Persianas laterales del puesto de diarios (quedaban separadas del cuerpo).
  - Texto invertido del cartel luminoso.
  - Pluma de la grúa móvil (tramos sueltos).
  - Faldones de la casa y techos curvos de terminal, polideportivo y natatorio (quedaban verticales).
- En los primeros planos de las piezas de fachada colgadas (cartel luminoso, marquesina, toldo), el piso de referencia del render quedaba por encima de la cámara. Se agregaron cámaras propias en `render_review.py`.
- `render_review.py` limita los rebotes de luz (6, 3 especulares) y apaga las cáusticas: con muchas botellas de vidrio un render tardaba unos 7 minutos.

### Disco lleno y `.blend` sin texturas empaquetadas

- A mitad del trabajo el disco D: quedó en 0 bytes. `catalog.py` empaquetaba las texturas en cada `model.blend`, y un edificio llegaba a 300–500 MB con un FBX de 3 MB.
- Ahora `catalog.py` guarda las texturas por ruta relativa a `Catalogo/textures` (`make_paths_relative`). El FBX y el GLB no cambian. El aplique 013 pasó de 13,6 MB a 0,6 MB.
- Los `.blend` de previsualización que llenaron el disco se movieron (no se borraron) a la carpeta temporal del sistema en C:. Se pueden borrar.
- Los `.blend` de los lotes anteriores siguen empaquetados (unos 50 GB en total). Reconstruirlos liberaría la mayor parte.
- No se dañó ningún archivo: el manifiesto quedó válido y el único lote cortado (PR-L2) se reconstruyó entero.

### Verificación

- **Blender:** las validaciones de cada lote (`validacion-blender.json` en cada carpeta) dan 0 problemas en los 159 IDs. También hay perfiles de materiales, `web.glb` y carteles (570).
- **Unity** ([validación HDRP](evidencias/paso-39-unity/validacion-HDRP.json), [validación URP](evidencias/paso-39-unity/validacion-URP.json)): HDRP 570 prefabs (0 con problemas) y URP 570 (0 con problemas). Las capturas de sala están en `paso-39-unity/sala-HDRP` y `sala-URP`.
- **Física:** masa para 19 objetos sueltos y vehículos livianos. Colisión por malla para 25 piezas transitables o con arcadas (rampas, puentes, túnel, marquesinas y edificios con pórticos).
- **Dictamen:** `record_quality_lotes.py` agrega PR-L1 a PR-L4, PR-J, PR-I y PR-T.
  - El 193 deja de figurar en `FAILS`.
  - Calidad del catálogo: 513 Pasa, 0 No pasa, 21 No demostrado y 36 sin revisar.

### Estado al cierre

- **Inventario completo:** 570 de 570 fichas construidas, con GLB y prefab en ambos pipelines; 0 pendientes.
- **Aprobados:** 0. Falta el recorrido jugable U2.
- **Revisión humana:** 13 fichas en "corregido" esperan la revisión del usuario. Las 159 fichas nuevas están en "pendiente".
- **Límites conocidos:**
  - Los edificios son envolventes exteriores sin interior.
  - Los vehículos son carrocerías genéricas sin interior detallado.
  - La guirnalda (464) no emite luz en el motor.
  - Las tribunas del estadio son una sola pieza torneada.

## Paso 40. Liberación de disco: `.blend` sin texturas empaquetadas — 2026-11-08

- **Pedido del usuario:** liberar el espacio de los `.blend` empaquetados de los lotes anteriores al paso 32.
- **Herramienta:** `tools/unpack_blends.py` abre cada `model.blend`, reemplaza las imágenes empaquetadas por su archivo original (`unpack_all(method="USE_ORIGINAL")`), aplica rutas relativas y guarda.
  - No reconstruye nada: la geometría, el FBX, el GLB, la miniatura y el manifiesto no cambian.
  - Con IDs como argumentos procesa solo esos.
- **Resultado** ([desempaquetado.json](evidencias/paso-40-blend/desempaquetado.json)):
  - 570 assets recorridos, 408 con texturas empaquetadas.
  - **32,16 GB → 0,40 GB.** El disco D: pasó de 16 GB a 45 GB libres.
  - No hizo falta reescribir ningún original: todos estaban en `Catalogo/textures` o en `descargas/`.
  - Sin errores.
- **Verificación:**
  - Prueba previa con 001, 192 y 406 ([hoja](evidencias/paso-40-blend/hoja-prueba-1.png)).
  - Muestra posterior de seis familias: 029, 035, 107 (Poly Haven), 321, 481 y 541 ([hoja](evidencias/paso-40-blend/hoja-muestra-1.png)).
  - Las texturas resuelven y los renders no cambian.
- **Consecuencia:** los `.blend` dependen ahora de `Catalogo/textures` y de `descargas/`. Para llevar un `.blend` suelto a otra máquina, empaquetalo antes (Archivo > Externo > Empaquetar recursos).

## Paso 41. Biblioteca exportable: paquetes UPM de Unity — 2026-11-08

- **Pedido del usuario:** que el catálogo se pueda exportar como librería. Eligió un paquete UPM de Unity.
- **Herramienta:** `python tools/export_unity_package.py URP|HDRP [--out dist/upm] [--version 1.0.0]` genera `dist/upm/com.objetos3d.ciudad.urp` y `…hdrp`.
  - `dist/` se ignora con su propio `.gitignore`.
  - **`Content/`:** prefabs, modelos, materiales, texturas, controladores de animación, miniaturas y `manifest.json`. Se copian con sus `.meta`, así se conservan los GUID y las referencias de los prefabs.
  - **`Runtime/`:** `CityInteraction` y `CityPlayer`, con sus `.meta` originales y el ensamblado `CityCatalog.Runtime`.
  - **`Editor/`:** ventana **Ciudad > Biblioteca de objetos** y comprobación por CLI (`CityCatalog.Library.Editor.CityLibraryCheck.Run`, informe en `CITY_LIBRARY_REPORT`). La fuente está en `unity/Shared/Package/Editor`.
  - **`Samples~/SalaExhibicion`:** la sala con sus carteles. En HDRP incluye además el volumen de cielo.
  - `package.json` con dependencias del pipeline 17.6.0, README, CHANGELOG y avisos de terceros (CC0).
- **Control de referencias:** el exportador falla si algún GUID usado por prefabs, materiales, controladores o escenas no está en el paquete, en el pipeline o en los recursos internos de Unity.
  - URP: 3899 GUID propios y 0 externos.
  - HDRP: 3752 GUID propios y 0 externos. Antes faltaba el volumen de cielo de la sala; ahora se copia.
- **Tamaño:** URP 5,31 GB y HDRP 5,24 GB (texturas 4K).
- **Prueba de instalación:**
  - Se creó un proyecto URP vacío con `Unity -createProject`.
  - Se agregó el paquete con `file:` en `Packages/manifest.json` y se corrió la comprobación.
  - Resultado: **570 prefabs cargados, 0 scripts faltantes, 0 materiales faltantes, 0 shaders con error y 0 mallas faltantes**.
- **Límites:**
  - No instalar el paquete en `unity/URP` ni en `unity/HDRP`: comparten GUID con `Assets/City/Generated`.
  - `CityPlayer` usa el Input Manager clásico. Con el Input System nuevo hay que activar *Active Input Handling: Both*.
  - Para distribuirlo por git conviene Git LFS, por el tamaño.

## Paso 42. Modo construcción en la escena, al estilo de los Sims — 2026-11-08

- **Pedido del usuario:** que el constructor de casas funcione como el modo construcción de los Sims, en modo Edit. Eligió:
  - editar en la Scene view de Unity;
  - mantener la grilla de 4 m;
  - priorizar muros y ambientes, mano y mazo, cámara y muros bajos, y muebles y pintura.
- **Herramienta:** `HouseSceneTool` es un `EditorTool` global con overlay propio. Se abre con **Ciudad > Modo construcción en la escena**.
  - Las herramientas son ambiente, muro, aberturas, escalera, mano, mazo, pintura y muebles.
  - La cámara se maneja con WASD, Q/E y Z/X, y las plantas con RePág/AvPág. Los muros se ven altos, recortados o bajos.
  - Los atajos son un contexto de `ShortcutManager` que solo está activo con la herramienta.
- **Escena:** la casa publicada (seleccionada o la primera de la escena) se oculta con `SceneVisibilityManager`. En su lugar se arma una casa en vivo con `HideFlags.DontSave`. **Publicar casa** genera una entrega nueva y reemplaza la instancia con Deshacer.
- **Plano compartido:** `HouseSession` une la ventana y la escena en un solo estado y un solo historial de Deshacer.
- **Esquema 3:**
  - Agrega `floorMaterial` por ambiente, `paints` por cara de muro y `props` con posición, giro y altura.
  - Las versiones 1 y 2 se siguen abriendo.
  - Las paletas están en `HouseDecor.cs`: 54 muebles del catálogo, 14 pisos y 13 paredes.
- **Operaciones nuevas del plano:** `SplitRooms` divide los ambientes rectangulares que cruza un muro, `MergeRooms` une dos ambientes al quitar el muro, y están además `MoveRoom`, `RemoveRoom` y `RoomProblem`.
- **Verificación:** `CityCatalog.Editor.HouseVerification.Run` en batchmode, que ahora incluye `HouseBuildModeVerification.Run`.
  - URP y HDRP: 68 comprobaciones previas y 26 nuevas, todas OK y sin errores de compilación.
  - Las nuevas cubren muro que divide y mazo que une, rechazos, muebles que acompañan al ambiente, esquema 3 y lectura de la versión 2, pintura de piso y pared, encaje y apilado de muebles, choques con muros y muebles, y entrada y salida del modo sobre una casa publicada rotada y desplazada.
- **Pendiente:** falta una prueba manual con ratón y teclado en el editor con gráficos, sobre todo de la prioridad de los atajos sobre W/E/Q de Unity y de la vista recortada. No hay capturas.

## Paso 43. Uniones de muros, techo y losas — 2026-11-08

- **Pedido del usuario (con captura):** las uniones entre paredes y techo y entre paredes no eran realistas.
- **Causas:**
  - Cada muro de 4 m terminaba en el eje del otro y dejaba vacío el cuadrante exterior de cada esquina en L.
  - La cubierta plana terminaba en el eje del muro, y el muro asomaba 12,5 cm (15 con ladrillo) bajo el borde del techo.
  - Lo mismo pasaba con el canto de la losa entre plantas y con el frontón, que era un plano sobre el eje.
  - El módulo de muro traía zócalo de madera también en la cara exterior.
  - Las secciones de muro se tocaban sin solaparse y en HDRP dejaban pasar luz en las juntas.
- **Cambios en `HouseBuild.cs`:**
  - Pieza de esquina por cada L, con la terminación de cada cara: revoque, pintura o ladrillo.
  - Parapeto de 45 cm con albardilla galvanizada.
  - Faja entre plantas.
  - Zócalo de hormigón exterior, y babeta de chapa donde la planta alta apoya sobre una azotea.
  - Frontón macizo hasta la cara del ladrillo.
  - Solape de 3 mm en las secciones de muro.
- **Modo construcción:** las esquinas bajan con los muros bajos o recortados. Si solo baja uno de los dos muros, la esquina queda como pilar.
- **Verificación:**
  - `HouseVerification.Run` en HDRP: 70 comprobaciones del constructor y 33 del modo construcción, todas OK. 7 de ellas son nuevas y miden con bounds el cierre de esquina, la albardilla, el zócalo, el parapeto sobre la cubierta, la faja y el frontón.
  - URP no se volvió a correr porque el proyecto está abierto en el editor. El código ya está sincronizado.
- **Evidencia:** `HouseJointCapture.Run` en HDRP generó 11 capturas en `evidencias/paso-43-uniones/`. Muestran la esquina de la azotea con pintura, el zócalo, la esquina cóncava, la faja, el frontón y el parapeto contra la planta alta.
  - Quedan algunos puntos de luz aislados en el borde superior del módulo `city-482`, que es una malla del catálogo.
  - `.gitignore` excluye `Catalogo/registro/*`, así que las capturas quedan solo en local.

## Revisión del constructor en escena — 2026-11-08

- **Alcance.** Pasos 42 y 43 desde `b8a279b`. Modo construcción en la Scene view, esquema 3, publicación y uniones de la casa. Las copias de los scripts del constructor coinciden entre Shared, URP y HDRP.
- **HDRP.** Se repitió `HouseBuildModeVerification.Run` en Unity 6000.6.7f1 con 33 comprobaciones correctas. Se revisaron las capturas de la esquina, la cubierta y la casa de dos plantas del paso 43.
- **URP.** Compilación correcta contra las referencias del proyecto. Pendiente repetir las comprobaciones en el editor y probar a mano los controles de la Scene view en ambos pipelines.
- **Prioridad.** Proteger los borradores al volver al modo construcción y bloquear la publicación si el plano de la casa elegida falta o es inválido. Luego, verificar Deshacer tras publicar, conservar la escala, validar el mobiliario manual y corregir la selección de marcos con muros bajos. [Manual y mejoras pendientes](CONSTRUCTOR-DE-CASAS.md#estado-y-mejoras-pendientes).

## Paso 44. Fachadas con vanos reales en los edificios del lote PR-I — 2026-11-08

- **Pedido del usuario:** las fachadas se veían falsas, las ventanas parecían puestas por arriba y los cristales no se veían bien. Pidió más realismo, con un nivel AAA o superior, y mantener los edificios como envolventes.
- **Causa:** `buildings.py` armaba cada edificio como una caja maciza y pegaba encima, a 5 mm del muro, una caja de vidrio con cuatro listones de marco. No había vano, mocheta ni profundidad, y a través del vidrio se veía el ladrillo (evidencia del paso 37, `city-163-cerca.png`).
- **Nuevo módulo `tools/facade.py`:**
  - `Shell`: muros como malla con huecos reales, sin booleanos. Mochetas del espesor del muro (0,20 a 0,50 m) con la terminación exterior hasta el marco y revoque interior detrás. Cambios de material por altura (basamentos), molduras y losas vistas que se interrumpen en los vanos, y pilastras en los paños ciegos.
  - Vanos: ventana (corrediza o de abrir, con banderola automática por encima de 2 m), puerta-balcón, vidriera con parantes y puertas vidriadas con barrales, puerta de madera con tableros, portón seccional (cerrado con visores o levantado), muro cortina con antepechos opacos por losa y banda de policarbonato.
  - Detalles: alféizar de piedra con pendiente y goterón, antepecho interior, dintel de hormigón, moldura clásica con cornisa, persiana de enrollar con guías y tablillas a alturas variadas, rejas, postigos de librillo, manijas y tiradores.
  - Detrás de cada vidrio hay un ambiente cerrado: piso, cielorraso, paredes, zócalo, luminaria encendida o apagada, y muebles y textiles según el uso. Hay diez tipos: vivienda, hotel, oficina, hospital, aula, local, hall, biblioteca, restaurante y depósito. Los ambientes se ajustan para no superponerse entre vanos vecinos ni en las esquinas.
  - `glass_pavilion`: hall vidriado con entrepisos, barandas de vidrio y puertas, para la universidad (245) y el cine (254).
  - Las piezas se acumulan por grupo y material, sin cientos de objetos. Los muros, el vidrio, los interiores y las persianas no se deciman (`lod_keep`). Las carpinterías y molduras pierden el chaflán desde LOD1 (`lod_flat`), y herrajes, muebles y equipos no pasan a LOD2 (`lod_drop`).
- **Materiales nuevos en `pbr.PLAIN`:** vidrio float de fachada y vidrio de control solar, transparentes y casi espejados. También pinturas interiores, cielorraso, luminaria apagada, estor y policarbonato. Se agregaron a la lista de materiales sin textura de `CityCatalogValidation.cs`.
- **`buildings.py` reescrito** sobre el módulo, con los mismos IDs, escala y elementos exteriores. Cada edificio tiene su lenguaje:
  - Casa (161): carpintería de madera con postigos verdes y zócalo de piedra.
  - Dúplex (162) y edificio de departamentos (163): persianas de PVC, balcones con baranda de herrería o vidrio, condensadoras de aire acondicionado y caños de lluvia.
  - Municipalidad (241), estación (249) y museo (252): molduras de travertino o revoque y ventanas de abrir con banderola.
  - Hospital (242): parasoles horizontales.
  - Clínica (243), banco (261), aeropuerto (251) y shopping (258): muro cortina.
  - Hotel (264): balcones vidriados y lobby.
  - Natatorio (257): la bóveda pasa a ser de policarbonato traslúcido, porque a través de un vidrio se habría visto la losa.
  - Carport (165), estadio (255), cajero (262) y estacionamiento (269) no tienen fachada con vanos: se reconstruyeron sin cambios de diseño.
- **Unity:** colisión por malla para los edificios que faltaban en `MeshCollision`. Con las piezas agrupadas, la caja de cada grupo tapaba la vereda bajo balcones y marquesinas.
- **Resultados:**
  - Blender: 34 de 34 exportados (`.blend`, FBX con LOD0–LOD2, miniatura) y GLB web. Ejemplos de triángulos LOD0/1/2: 163 → 119 876 / 42 924 / 37 235; 242 → 194 632 / 74 240 / 63 221; 264 → 245 732 / 93 554 / 75 167.
  - HDRP: `ImportPrefabs`, `Validate` y `ValidatePhysics` para los 34 IDs. 570 prefabs con 0 problemas; los 34 con LOD 3/3, mapas completos y colisión por malla.
  - URP: no se reimportó porque el proyecto estaba abierto en el editor de otra sesión. Queda en "pendiente de reimportar".
- **Evidencia:** `evidencias/paso-44-fachadas/`. Contiene 90 renders con cielo físico de los 30 edificios con fachada (vista general, peatón a 1,7 m y primer plano de una ventana, generados con `tools/render_buildings.py`), los logs y `validacion-HDRP.json` y `fisica-HDRP.csv`. No se versiona.
- **Calidad:** los 34 quedan en "Pasa" técnico (AAA en Blender y U1 en HDRP). La revisión humana y la aprobación siguen pendientes.
- **Próximo paso:**
  - Reimportar en URP con el editor cerrado: `CITY_ASSET_IDS` con los 34 IDs, `ImportPrefabs`, `Validate` y `ValidatePhysics`.
  - Hacer el recorrido U2.
  - Mejoras posibles: suciedad y chorreaduras bajo los alféizares (necesita un shader de detalle en Unity), techos de tejas con relieve en la casa y plantas en los halls.

## Paso 45. Revisión AAAA de los edificios del lote PR-I y correcciones — 2026-11-09

- **Pedido del usuario:**
  - No veía los cambios en URP, porque en el paso 44 el editor estaba abierto y no se pudo reimportar.
  - Pidió revisar todos los elementos y comprobar que sean realistas, con un nivel AAA o superior.
  - Eligió revisar los 34 edificios. Cerró el editor URP para que se pudiera importar en batch.
- **URP:** importación, validación y física de los 34 IDs con la versión del paso 44: 570 prefabs, 0 con problemas. Después se volvió a importar con las correcciones de este paso.
- **Revisión:** 90 renders (vista general, peatón y primer plano) de los 30 edificios con fachada, contra `CRITERIOS-AAA.md`. Hallazgos:
  1. **V3, en todos:** acabado "de catálogo", sin suciedad, chorreaduras ni manchas. En los paños grandes se notaba la repetición de la textura.
  2. **V4, natatorio (257):** el extremo de la bóveda se veía como un semicírculo negro. La tapa inferior del tubo coincidía con el plano del muro.
  3. **V1, casa (161):** el techo de tejas era una losa plana con textura. La galería tenía el mismo problema.
  4. **V1, teatro (253) y cine (254):** las carteleras eran tablas rojas lisas o cajas emisivas encandiladas.
  5. **V1, bomberos (248):** el portón abierto mostraba un local vacío y blanco.
  6. **V1, garaje (164):** el portón galvanizado se leía como piedra.
  7. **V1, correo (263):** el texto blanco sobre el cartel amarillo no se leía.
  8. **Evidencia:** en 164, 253 y 254 el primer plano apuntaba a algo tapado.
- **Correcciones:**
  - **Suciedad (`tools/grime_atlas.py`, material `suciedad_fachada`):**
    - Atlas propio de 2048 px en 4 × 2 celdas: cuatro chorreaduras, salpicado de base, chorreaduras bajo albardilla, hollín y verdín. La rotura del borde usa SurfaceImperfections015 (ambientCG, CC0).
    - Es transparente por alfa (`alpha_blend`). En Unity se importa como material transparente.
  - **Colocación automática (`facade.Shell._grime`):** calcos con UV propia a 6 mm del muro, delante de las molduras.
    - Chorreaduras bajo cada alféizar, hasta el vano o la moldura de abajo.
    - Salpicado de lluvia y verdín en la base, cortado en los vanos.
    - Chorreaduras bajo el remate.
    - Hollín en los paños ciegos.
    - Los calcos no llegan a LOD2. En Unity no proyectan sombra ni tienen colisión (`CityCatalogTools.ConfigureLods`, `CityCatalogPhysics`).
  - **Tejas y chapa (`buildings._corrugated`):**
    - Tejas de canal de 21 cm con hiladas de 36 cm y escalón de 2,8 cm, entablonado de alero, tabla de alero y cumbrera en la casa y su galería.
    - Chapa sinusoidal de 76 mm sobre correas en el dúplex.
  - **Otras correcciones:**
    - Natatorio: la bóveda se acorta 6 cm en cada extremo y se cierra con tímpanos de hormigón y paños de policarbonato.
    - Carteleras (`_poster`): marco, afiche impreso con título, subtítulo y renglones de créditos, vidrio y tubo de luz.
    - Bomberos: los tres portones cerrados.
    - Garaje: portón esmaltado.
    - Correo: texto antracita.
    - `render_buildings.py`: un rayo descarta las ventanas tapadas en el primer plano.
- **Resultados:**
  - Blender: 34 de 34 exportados y GLB web. Ejemplos de triángulos LOD0/1/2: 161 → 80 084 / 36 074 / 18 547 (tejas reales); 163 → 120 070 / 43 118 / 37 235; 254 → 51 822 / 24 390 / 12 031.
  - HDRP y URP: `ImportPrefabs`, `Validate` y `ValidatePhysics` para los 34 IDs. 570 prefabs con 0 problemas en cada pipeline; los 34 con LOD 3/3, mapas completos y física correcta.
  - Capturas en motor (`ShowroomOnly`) de 161, 163, 242, 248, 254 y 264 en los dos pipelines: los calcos se ven sin sombra doble ni parpadeo.
- **Evidencia:** `evidencias/paso-45-revision/` contiene los renders con cielo físico, `sala-HDRP/` y `sala-URP/`, los logs, `validacion-*.json`, `fisica-*.csv` y `atlas-suciedad.json`. No se versiona.
- **Calidad:** los 34 quedan en "Pasa" técnico, con V3 cumplido. La revisión humana y U2 siguen pendientes.
- **Ajustes posibles:**
  - En la municipalidad, las manchas de hollín sobre el travertino se ven marcadas. Se pueden suavizar con `weathering` por edificio.
  - Hormigón visto con juntas de encofrado (universidad).
  - Vegetación y mobiliario en los halls.

## Paso 46. Modo construcción al estilo de los Sims 4 — 2026-11-09

- **Pedido:** facilitar el modo construcción de la Scene view tomando como referencia el modo construcción de los Sims.
- **Referencia consultada:** guías del modo construcción de los Sims 4 ([SimsVIP](https://simsvip.com/the-sims-4-building-guide/), [TheGamer](https://www.thegamer.com/the-sims-4-building-shortcuts-explained/), [Magic Game World](https://www.magicgameworld.com/the-sims-4-build-mode-hotkeys-keyboard-shortcuts/)). Se tomó lo siguiente:
  - Los ambientes se ajustan empujando y tirando sus muros con flechas, en lugar de borrarlos y redibujarlos. Los objetos que siguen entrando se conservan.
  - Las flechas curvas giran el ambiente 90°.
  - El cuentagotas (E) copia objetos y materiales.
  - Mayús+clic pinta el ambiente entero.
  - Con la herramienta Muro, Ctrl borra muros y Ctrl+Mayús+clic borra el ambiente.
  - Atajos de herramientas: B muro, H mano, K mazo y R diseño.
- **Cambios (`unity/Shared/Assets/City/Editor`):**
  - `HousePlan`:
    - `PushWall` mueve un lado del ambiente. El vecino sigue al muro compartido salvo que la cochera tenga medida fija. Se rechazan los cambios que achican un ambiente por debajo de un módulo, salen del terreno, superponen ambientes o la escalera, o dejan sin apoyo la planta alta. Si se rechaza, el plano no cambia.
    - `RotateRoom` gira el ambiente con sus muebles colocados, sus aberturas y la pintura de sus caras.
    - `RemoveWalls` une los ambientes a lo largo de una línea.
    - `ChangeKind` cambia el uso del ambiente y respeta la forma de la cochera.
  - `HouseBuildMode*`:
    - Flechas dobles por lado en el ambiente elegido, con vista previa verde o roja y las medidas durante el arrastre.
    - Con la herramienta Ambiente, un clic elige un ambiente y arrastrarlo lo mueve.
    - Panel del ambiente con medidas, superficie, giro, uso y botón para quitarlo.
    - Herramienta Cuentagotas (9 o I).
    - Pintura por trazo, con un solo paso de Deshacer.
    - Ctrl con la herramienta Muro quita muros.
    - Letras P, B, H, K, R, M e I, T para la vista cenital y G para la grilla.
- **Resultados:** en URP, `HouseBuildModeVerification.Run` en batchmode pasó 46 de 46 comprobaciones: las 33 anteriores y 13 nuevas para empujar y tirar, el vecino, los límites, el giro con muebles, aberturas y pintura, la cochera, el cambio de uso y los muros en línea. El código se copió también al proyecto HDRP.
- **Pendiente:** probar con ratón y teclado en la Scene view de los dos pipelines las flechas, el cuentagotas, la pintura arrastrando y los atajos con letras.

## Paso 47. Paquete UPM con el constructor de casas — 2026-11-09

- **Pedido del usuario:** generar la exportación para llevarla a otro proyecto. Eligió la biblioteca más el constructor de casas, para URP.
- **Rutas del constructor:** `HousePaths` reemplaza las rutas fijas a `Assets/City/Generated` de `HouseBuild`, `HouseBuildMode`, `HouseBuildModeView`, `HouseSceneTool`, `HouseVisualEditor` y `HouseBuildModeVerification`.
  - Con `PackageInfo.FindForAssembly` detecta si el código corre dentro de un paquete.
  - En el paquete lee prefabs, materiales y miniaturas de `Packages/<paquete>/Content`, abre la plantilla `Editor/Casas/CasaVacia.unity` y publica en `Assets/Ciudad/Casas` (crea las carpetas que falten).
  - En `unity/URP` y `unity/HDRP` las rutas no cambian.
- **Exportador:** `tools/export_unity_package.py` copia el constructor a `Editor/Casas` con su ensamblado `CityCatalog.Houses.Editor` (referencia a `CityCatalog.Runtime`, solo editor). Deja afuera `HouseJointCapture`, que es una captura de evidencia del registro. La versión por defecto pasa a 1.1.0 y el README documenta el constructor.
- **Paquete:** `dist/upm/com.objetos3d.ciudad.urp` 1.1.0, 570 prefabs, 5,33 GB, 3934 GUID propios y 0 referencias externas. El paquete HDRP no se regeneró.
- **Verificación:**
  - Proyecto de origen URP: `HouseVerification.Run` con 70 comprobaciones del constructor y 46 del modo construcción OK, sin errores.
  - Proyecto URP vacío (`Unity -createProject`, URP 17.6.0 asignado, paquete con `file:`):
    - `CityLibraryCheck.Run`: 570 prefabs, 0 scripts, materiales y mallas faltantes, 0 shaders con error.
    - `HouseVerification.Run`: las mismas 70 + 46 comprobaciones OK, sin errores de compilación. Las dos casas de prueba quedaron en `Assets/Ciudad/Casas` y el paquete no se modificó.
- **Pendiente:** la prueba con ratón y teclado del modo construcción sigue pendiente, también dentro del paquete. El editor HDRP abierto recibe el código nuevo al tomar foco.

## Paso 48. Etiquetas múltiples y filtros por categoría — 2026-11-10

- **Pedido del usuario:** "necesito modificar el catalogo para que las piesas tengan clasificaciones como por ejemplo, casa, plaza, calles, ventanas , puertas , plantas, bancos, etc. Que cada objeto tenga mas de una clasificacion o categoria y que desde el index.html se pueda filtrar y buscar." Decisions: chips multiselección con lógica OR, etiquetas manejadas solo por script/manifest (sin cambios en el servidor), y lista plana de etiquetas.
- **Estructura registrada:** [ESTRUCTURA-MANIFEST.md](ESTRUCTURA-MANIFEST.md) documenta todos los campos de una ficha, sus subobjetos (`approvals`, `humanReview`, `quality`, `variant`, `materialProfiles`), el vocabulario de `tags` y un ejemplo mínimo para crear objetos nuevos.
- **Clasificación** (`tools/classify_assets.py`, nuevo):
  - Cada asset conserva su `category` (que usan las herramientas de Unity) y recibe `tags`: 1 a 4 etiquetas de un vocabulario cerrado de 23 (contexto: Casa, Barrio, Edificio, Ciudad, Comercio, Interiores, Parque, Plaza, Calle, Avenida; elemento: Puertas, Ventanas, Ventanales, Plantas, Jardinería, Bancos, Mobiliario urbano, Iluminación, Señalización, Residuos, Vehículos, Juegos infantiles, Modular).
  - Determinista: etiquetas base por familia + palabras clave del nombre sin acentos, con excepciones para falsos positivos (por ejemplo, "Banco de baterías" no es Banco; "Carril exclusivo para colectivos" no es Vehículos; "Manguera contra incendios" no es Jardinería).
  - `--dry-run` muestra el resumen sin escribir; la corrida real actualiza `manifest.json` y `catalogo-local.js`. Resumen: [resumen-etiquetas.txt](evidencias/paso-48-etiquetas/resumen-etiquetas.txt). 570/570 fichas etiquetadas; Calle 99, Casa 81, Vehículos 35, Señalización 34, Plantas 17, Bancos 2, Plaza 5, entre otras.
  - Al escribir el manifest conserva el fin de línea original (CRLF) para no reescribir el archivo entero.
- **Interfaz web** (`index.html`, `catalogo.js`, `catalogo.css`):
  - Cada ficha muestra sus etiquetas como chips clickeables que activan el filtro.
  - Nueva nube "Categorías" con contador por etiqueta y botón "Limpiar selección"; se puede combinar varias etiquetas (OR) con el buscador de texto y los filtros de modelos y revisión.
  - El buscador ahora matchea etiquetas; el placeholder pasa a "Nombre, ID, categoría o etiqueta".
  - `populate()` valida que `tags` sea un array de strings si existe (tolera manifiestos viejos).
- **Verificación:**
  - `python -B tools/test_serve_catalog.py`: 4 tests OK (el servidor no cambió).
  - Lógica de filtrado probada con un DOM simulado en Node 24: 13 pruebas OK (carga, conteo inicial, chips, filtro por una etiqueta, OR de dos, búsqueda por ID combinada con etiquetas, limpiar, deseleccionar, validación de etiquetas inválidas): [prueba-filtros-etiquetas.log](evidencias/paso-48-etiquetas/prueba-filtros-etiquetas.log) con el script en [prueba-etiquetas.js](evidencias/paso-48-etiquetas/prueba-etiquetas.js) (`node prueba-etiquetas.js <raíz del repo>`).
  - Unity no requiere cambios: `JsonUtility` ignora el campo nuevo y los lectores siguen usando `category`.
- **Pendiente:** revisión visual de los chips en el navegador (abrir `ver-catalogo.cmd`); ajustar a mano las etiquetas de fichas puntuales si la clasificación automática no convence.

## Paso 49. Vegetación para primera persona — 2026-11-10

- **Lote 571–594.** Doce plantas de interior en maceta y doce ejemplares de arbolado para plazas y veredas. Se usaron referencias botánicas para la forma de hojas, frondas, floración y porte. [Monstera](https://plants.ces.ncsu.edu/plants/monstera-deliciosa/) · [Helecho de Boston](https://plants.ces.ncsu.edu/plants/nephrolepis-exaltata/) · [Arbolado de Buenos Aires](https://buenosaires.gob.ar/gcaba_historico/gobierno/gestion-comunal/arbopedia/especies-mas-frecuentes) · [Árboles nativos](https://buenosaires.gob.ar/gcaba_historico/desarrollourbano/manualdedisenourbano/paisaje-urbano-verde/vegetacion/arboles-nativos)
- **Producción reproducible en Blender 5.2.2.** `tools/catalog.py -- --id 571` registra el lote y produce el ejemplar solicitado. El generador crea los tres LOD, las mallas de hojas y tallos y los atlas con semillas por ID. Las superficies reutilizadas de maceta, sustrato y corteza provienen de la biblioteca ambientCG. Los atlas de follaje y las cortezas específicas se generan localmente. Los mapas principales son de 2K o más. El follaje de la monstera y la corteza del palo borracho son de 4K. [Licencia ambientCG](https://docs.ambientcg.com/license/)
- **Blender y web.** Reimportación de 24 FBX con pivotes y bases comprobados. Máximos medidos por nivel de 14.140 / 2.788 / 1.088 triángulos en plantas y 38.370 / 5.946 / 3.050 en árboles. Toda la superficie LOD0 medida supera o iguala 1.024 px/m. Los 24 GLB del catálogo abrieron en Chrome con la vista directa de `index.html`. Las cuatro pruebas del servidor pasaron con loopback. [FBX](evidencias/vegetacion-571-594/validacion-blender.json) · [Densidad de texel](evidencias/vegetacion-571-594/texel-1024.json) · [Visor](evidencias/vegetacion-571-594/visor-local.json) · [Galería](evidencias/vegetacion-571-594/galeria-vegetacion.png)
- **Revisión de arte.** Se registraron 48 renders de Blender, con vista general y cercana por ejemplar. Los pilotos y la revisión del lote sirvieron para corregir las fenestraciones de la monstera, las bases de los troncos y el follaje del helecho, el ciprés y la palmera. Queda pendiente el dictamen artístico AAA y la aprobación humana. Las tarjetas de follaje y algunos patrones de corteza procedural siguen siendo perceptibles de cerca. [Renders de revisión](evidencias/vegetacion-571-594/revision/)
- **Unity 6000.6.7f1.** U1 pasó en los 24 prefabs por pipeline, con un colisionador fijo por ejemplar. El recorrido automatizado U2 comprobó el choque de la cápsula del jugador contra la maceta o el tronco, el desvío junto a la planta y el recorte alfa de doble cara. Hay tres capturas por modelo a distintas alturas de pantalla. El importador aplica una transición gradual entre LOD y preserva la cobertura alfa al reducir los mipmaps. [U1 URP](evidencias/vegetacion-571-594/validacion-URP.json) · [U1 HDRP](evidencias/vegetacion-571-594/validacion-HDRP.json) · [Recorrido URP](evidencias/vegetacion-571-594/recorrido-URP/) · [Recorrido HDRP](evidencias/vegetacion-571-594/recorrido-HDRP/)
- **Corrección del potus (576).** La revisión elevada detectó un patrón de manchas repetitivo. Se sustituyó por variegación irregular y se verificó otra vez el ejemplar en el visor, en URP y en HDRP. [Captura URP](evidencias/vegetacion-571-594/recorrido-URP/city-576-LOD0.png) · [Captura HDRP](evidencias/vegetacion-571-594/recorrido-HDRP/city-576-LOD0.png)
- **Rendimiento.** Escena con 96 instancias de vegetación y una cuadra de referencia, a 1920 × 1080 en Play Mode con Ryzen 7 4800H, RTX 3050 Laptop y Direct3D 11. Las medianas de CPU principal y GPU de cámara fueron 2,97 y 3,00 ms en URP, y 5,75 y 5,70 ms en HDRP. Se obtuvieron 90 muestras de CPU, triángulos y llamadas de dibujo por pipeline. La GPU de HDRP produjo 11 muestras válidas en el primer ensayo y quedó como medición parcial. [Resumen y contadores](evidencias/vegetacion-571-594/resumen-rendimiento.json) · [Muestras GPU HDRP](evidencias/vegetacion-571-594/gpu-hdrp-muestras-primer-ensayo.csv)

## Paso 50. Paquete UPM 1.2.0 (URP) con la vegetación — 2026-11-10

- **Pedido del usuario:** llevar el catálogo a otro proyecto URP. Regeneré el paquete exportable con `python tools/export_unity_package.py URP`.
- **Exportador:** la versión por defecto pasa a 1.2.0 y el CHANGELOG describe la incorporación de la vegetación (571–594).
- **Paquete:** `dist/upm/com.objetos3d.ciudad.urp` 1.2.0, 594 prefabs, 5,71 GB, 4174 GUID propios y 0 referencias externas (control del exportador). Incluye la ventana Ciudad > Biblioteca de objetos, el constructor de casas y la sala de exhibición como muestra opcional. El paquete HDRP sigue en 1.1.0 (570 prefabs).
- **Instalación:** Package Manager > + > Add package from disk, eligiendo el `package.json` de la carpeta del paquete. No instalarlo en `unity/URP` ni `unity/HDRP`: comparten GUID con `Assets/City/Generated`.
- **Pendiente:** repetir en un proyecto URP vacío la comprobación de referencias de la 1.1.0 (paso 47) con los 594 prefabs.

## Paso 51. Ambientación urbana y suciedad — 2026-11-10

- **Pedido:** producir al menos 50 objetos de suciedad y ambientación con objetivo de realismo AAAA: bolsas, impresos tirados, hojarasca, residuos, musgo, grafitis y patios cerveceros.
- **Alcance reservado:** 60 IDs nuevos, city-595–654. Ocho bolsas y acumulaciones (595–602), doce impresos (603–614), diez composiciones de hojarasca (615–624), ocho residuos (625–632), ocho musgos (633–640), seis muros con grafitis (641–646) y ocho accesorios de cervecería (647–654).
- **Producción en curso:** `tools/environment_specs.py`, `tools/environment.py`, `tools/download_environment.ps1` y `tools/environment_prints.ps1`. Fuentes fotoescaneadas CC0 de Poly Haven; impresos y grafismos ficticios originales. Descargas con MD5 y procedencia en `evidencias/ambiente-595-654/fuentes.json`.
- **Integración prevista:** los papeles, la hojarasca, el musgo y la microbasura son decoración sin colisión para no trabar al jugador. Las piezas voluminosas conservan colisión y los props sueltos llevan masa cuando corresponde. Debe verificarse esta política en ambos pipelines.
- **Estado:** construcción y revisión por familia en curso. Sin aprobación artística ni afirmación de calidad AAAA hasta contrastar las imágenes y completar las comprobaciones de Blender, web, URP y HDRP. Los cambios manuales previos en `manifest.json` se conservan.

## Paso 52. Paquete UPM 1.3.0 (URP) y script de exportación - 2026-11-12

- **Pedido del usuario:** un comando para generar directamente el paquete URP cuando haga falta una versión nueva.
- **Script:** `crear-paquete-urp.cmd [versión]` en la raíz, junto a `ver-catalogo.cmd`. Detecta Python igual que ese script, llama `tools/export_unity_package.py URP --version <versión>` (por defecto 1.3.0) y muestra la ruta del paquete, los pasos de instalación y la advertencia de GUID compartidos.
- **Exportador:** la versión por defecto pasa a 1.3.0 y el CHANGELOG generado describe el lote de ambientación urbana (595–654); la 1.2.0 (vegetación) queda como entrada histórica.
- **Paquete:** `dist/upm/com.objetos3d.ciudad.urp` 1.3.0, 654 prefabs, 6,56 GB, 4458 GUID propios y 0 referencias externas (control del exportador). El paquete HDRP sigue en 1.1.0 (570 prefabs).
- **Documentación:** el comando quedó mencionado en `AGENTS.md` (Development Commands), `README.md` (sección "Llevar la biblioteca a otro proyecto") y `CONTINUAR.md` (Biblioteca exportable).
- **Instalación:** Package Manager > + > Add package from disk, eligiendo el `package.json` de la carpeta del paquete. No instalarlo en `unity/URP` ni `unity/HDRP`: comparten GUID con `Assets/City/Generated`.
- **Pendiente:** repetir en un proyecto URP vacío la comprobación de referencias de la 1.1.0 (paso 47) con los 654 prefabs.

## Migración a Unity 6000.6.9f1 — 2026-11-16

- Alcance: proyectos URP y HDRP y los 654 prefabs presentes; sin cambios de IDs ni de contenido de assets.
- Ambos proyectos se abrieron y compilaron con Unity 6000.6.9f1 (8c45277fb9c5), conservando los paquetes del pipeline 17.6.0. Se actualizaron las instrucciones y el script de producción.
- Validación automática U1: URP, 654 prefabs y 0 con problemas; HDRP, 654 prefabs y 0 con problemas. Informes y registros en `evidencias/migracion-unity-6000.6.9f1/`.
- U2: pendiente de prueba visual y jugable en ambos pipelines; la validación automática no acredita la revisión humana ni el comportamiento en Play Mode.

## Aviso HDRP y APIs de Unity — 2026-11-16

- Unity Hub advierte sobre el futuro de HDRP para todas las versiones de editor. Se conserva el proyecto HDRP para compatibilidad; URP es el pipeline previsto por Unity para el futuro. HDRP 17.6.0 coincide con el paquete integrado en Unity 6000.6.9f1.
- Se actualizaron las búsquedas de objetos que utilizaban sobrecargas obsoletas en los scripts compartidos y se sincronizaron ambos proyectos.
- Compilación y validación automática: 654 prefabs en URP y 654 en HDRP, sin problemas; sin advertencias CS0618 en los registros. Evidencia: `evidencias/apis-unity-6000.6.9f1/`. U2 visual y jugable pendiente en ambos pipelines.

## Paso 53. Náutica y costa, city-655–670 — 2026-11-16

- **Alcance.** Cuatro embarcaciones, dos boyas IALA B, un conjunto de marina, tres módulos costeros y dos remos. Cada ficha tiene Blender, FBX, miniatura, GLB y copia para el visor local. Las referencias de medidas y la reconstrucción están en [Náutica y costa](NAUTICA-Y-COSTA.md).
- **Blender 5.3.** Reimportación de los 16 FBX, tres niveles de detalle con recuentos decrecientes, medidas dentro de 2,5 cm respecto de los ejes de referencia y retorno de los dos clips a su pose inicial. Se midió la densidad de texel por triángulo LOD0. Los mapas principales nuevos usan fuentes nativas 4K de ambientCG con SHA-256 en el informe de descargas. [FBX](evidencias/nautica-655-670/validacion-blender.json) · [Texel](evidencias/nautica-655-670/texel-1024.json) · [Fuentes](evidencias/nautica-655-670/fuentes-texturas.json)
- **Catálogo.** Las cuatro pruebas del servidor pasaron. Chrome mostró las 16 fichas al filtrar por Náutica y costa y cargó los 16 GLB desde la vista local. [Verificación del catálogo](evidencias/nautica-655-670/catalogo-chrome.json)
- **Unity 6000.6.9f1.** URP y HDRP importaron 16 prefabs por pipeline, con cero problemas U1. La escena `Marina.unity` usa una lámina de agua de referencia y permite recorrer el paseo, la pasarela y los pontones. Los informes de Play Mode detallan los recorridos y las pruebas de escotillas y linternas. [U1 URP](evidencias/nautica-655-670/validacion-URP.json) · [U1 HDRP](evidencias/nautica-655-670/validacion-HDRP.json) · [Recorrido URP](evidencias/nautica-655-670/recorrido-URP/recorrido.txt) · [Recorrido HDRP](evidencias/nautica-655-670/recorrido-HDRP/recorrido.txt)
- **Rendimiento.** 90 muestras por pipeline en Play Mode a 1600 × 900, con NVIDIA GeForce RTX 3050 Laptop GPU y D3D11. Medianas de hilo principal y GPU de cámara, respectivamente: URP 2,49 y 2,51 ms, HDRP 11,29 y 11,01 ms. El contador de GPU de fotograma completo quedó sin muestras. [Perfil URP](evidencias/nautica-655-670/recorrido-URP/perfil.csv) · [Perfil HDRP](evidencias/nautica-655-670/recorrido-HDRP/perfil.csv)
- **Dictamen visual.** Los renders y las dos escenas quedan disponibles para revisión. La calificación AAAA sigue sin demostrarse. Queda por refinar el desgaste localizado en cascos, boyas y defensas, el detalle de equipamiento cercano en la semirrígida y el velero, y la continuidad visual de la humedad entre tramos costeros. Las revisiones humanas y las aprobaciones siguen pendientes. [Vistas generales](evidencias/nautica-655-670/galeria-nautica.png) · [Vistas cercanas](evidencias/nautica-655-670/galeria-cercana.png)

## Paso 54. Física de objetos pequeños — 2026-11-16

- Se incorporaron 28 objetos empujables con gravedad, colisión LOD0 y masa estimada en kilogramos. IDs agregados: city-007, 010, 146, 152, 153, 198, 205, 218, 290, 366, 519, 571–575, 583–588, 610, 629, 630, 665, 669 y 670. El jugador detecta los residuos pequeños a ras del suelo y limita su velocidad de empuje.
- **U1 de física.** Unity 6000.6.9f1 reimportó los 28 prefabs por pipeline sin regenerar las escenas. URP y HDRP validaron 670 prefabs cada uno, con 125 empujables y cero errores. [URP](evidencias/fisica-objetos-pequenos/fisica-URP.csv) · [HDRP](evidencias/fisica-objetos-pequenos/fisica-HDRP.csv)
- **U2 automatizado.** En ambos pipelines, el movimiento de `CityPlayer` desplazó el vaso 5,5 cm, la lata 5,8 cm, la caja 40,3 cm y la maceta 32,2 cm. El vaso y la lata se mantuvieron por debajo de 0,7 m/s. El muro bloqueó el paso, la hojarasca dejó pasar y el método que llama la tecla E activó la puerta. La prueba ejecutó la lógica del jugador en Play Mode mediante pasos de tiempo controlados, sin pulsaciones físicas. [URP](evidencias/fisica-objetos-pequenos/recorrido-URP.log) · [HDRP](evidencias/fisica-objetos-pequenos/recorrido-HDRP.log)
- Pasaron las cuatro pruebas del servidor local.

## Paso 55. Correcciones de revisión humana - 2026-11-18

| ID | Corrección |
|---|---|
| city-286 | Cucharas delantera y trasera abiertas, con placas laterales, filo, pasadores y acoples. La trasera tiene dientes. [Referencia de articulaciones Caterpillar](https://www.cat.com/en_US/support/maintenance/parts-reference-guides/backhoe_loader_415_450.html) |
| city-299 | Furgón con vano de servicio abierto, tapa con puntales, mostrador, cocina y extracción. Se detallaron la cabina, los cristales y las luces. [Referencia de conversión](https://foodtrucks4sale.com/vehicle-portfolio/sky-view-food-truck/) |
| city-374 | Caja delante del manubrio sobre los travesaños de una viga baja. La barra de dirección pasa debajo de la caja y acciona la horquilla. [Referencia Urban Arrow Cargo](https://urbanarrow.com/documents) |
| city-509 | Cortadora rediseñada con cuchilla protegida de 300 mm, carro con guía, pisón, regulador y afilador. [Despiece de referencia Berkel](https://www.webstaurantstore.com/documents/pdf/diagram/827a-plus__829e-plus_part_diagram.pdf) |
| city-534 | Se retiró la varilla que ocultaba el cartel y se montó el pedal en una base junto al zócalo. |
| city-536 | Piletas, picos, pedal y placa apoyados en la columna, las ménsulas y la losa. |
| city-626 | Dos cajas apoyan en el suelo con separación lateral. Los cartones plegados se apilan sobre la mayor. |
| city-657 | El collar se fija al casco y los accesorios se montan sobre bases, pedestales y abrazaderas. El fueraborda se ancla al espejo y la hélice tiene cubo. [Referencia Highfield Classic 340](https://www.highfieldboats.com/boat/the-classic-range/classic-340/) |
| city-669, city-670 | Los cuellos unen hojas y ejes. La pala simple encastra con la empuñadura y la doble tiene el pulsador sobre el manguito. |

- **Blender y catálogo.** Se regeneraron los 10 archivos Blender, FBX, miniaturas, GLB y copias para el visor local. Se reimportaron los 10 FBX, se verificaron las dimensiones y los recuentos decrecientes de los tres LOD, y se comparó cada GLB con su copia local. Las 10 fichas quedaron en **Corregido · revisar de nuevo**, con sus comentarios originales. [FBX](evidencias/revision-2026-11-18/validacion-blender.json) · [GLB y LOD](evidencias/revision-2026-11-18/validacion-web.json) · [Correcciones](evidencias/revision-2026-11-18/correcciones.json) · [Renders generales y cercanos](evidencias/revision-2026-11-18/inspeccion/)
- **Unity.** URP abortó al iniciar el editor por el acceso al socket local y a la licencia en modo por lotes. Se detuvo la sesión de escritorio. Quedan pendientes la reimportación y los controles U1/U2 de URP y HDRP para estos FBX. [Registro de Unity URP](evidencias/revision-2026-11-18/unity-URP.log)
- **Servidor local.** Las cuatro pruebas quedaron bloqueadas por el acceso a loopback (WinError 10013). Se verificó el catálogo local leyendo la instantánea y desempaquetando los diez modelos.

## Paso 56. Estacionamiento multinivel city-269 - 2026-11-21

- Al empezar, `city-269` era la única ficha con «Requiere revisión». Se reemplazaron las losas que atravesaban las rampas por plantas con huecos y descansos. Tres rampas alternadas con transiciones de pendiente conectan la planta baja, dos plantas cubiertas y la cubierta transitable. Se añadieron acceso desde calle, escalera exterior, defensas, 16 plazas señalizadas por nivel, luminarias y desgaste en la fachada. La planta usa rampas separadas de las áreas de estacionamiento, siguiendo el esquema de circulación descrito por PCI. [Referencia de diseño](https://www.pci.org/PCI_Docs/PCI_Manuals_PDFs/Promotional/Precast-Prestressed-Concrete-Parking-Structure-Recommended-Practice-for-Design-and-Construction-3rd-Edition-MNL-129-15.pdf)
- **Blender.** Reimportación del FBX con escala medida de 44,70 × 42,00 × 10,425 m. Se muestrearon 936 puntos por tramo y LOD sobre las rampas y descansos. El gálibo mínimo medido en el recorrido es 2,70 m. El FBX registra 40.402 / 25.652 / 14.805 triángulos por LOD. Las vistas de inspección incluyen fachada, acceso a altura de peatón, descanso, plazas y cubierta. [FBX](evidencias/revision-city-269/validacion-blender.json) · [Rampas](evidencias/revision-city-269/validacion-rampas.json) · [Renders](evidencias/revision-city-269/render-final/)
- **Catálogo.** El GLB coincide byte a byte con la copia del visor local. Pasaron las cuatro pruebas del servidor. La ficha quedó como «Corregido · revisar de nuevo» con el comentario original. El resultado AAAA sigue pendiente de demostrar, incluida la densidad de texel de los calcos. [GLB](evidencias/revision-city-269/validacion-web.json) · [Corrección](evidencias/revision-city-269/correcciones.json)
- **Unity.** El importador conserva los MeshColliders de la geometría estructural y omite las mallas finas de pintura y luminarias de city-269. URP abortó al conectar con el servicio de licencias. HDRP abortó durante el arranque y el reintento falló al inicializar el servicio de datos de Unity. La reimportación y U1/U2 siguen pendientes en ambos pipelines para city-269 y las diez correcciones del paso 55. [URP](evidencias/revision-city-269/unity-URP.log) · [HDRP](evidencias/revision-city-269/unity-HDRP-reintento.log)

## Paso 57. Realismo de vehículos y embarcaciones - 2026-11-21

Se revisaron los 33 vehículos del lote PR-J y las cuatro embarcaciones del lote náutico. Los modelos genéricos conservan sus IDs y usan las referencias de fabricantes para dimensiones y componentes. Los materiales proceden de la biblioteca PBR del catálogo.

| Familia | IDs | Cambios |
|---|---|---|
| Bicicletas, triciclos y patinetes | 222–224, 371, 374–375 | Rodadura, rayos cruzados, guardabarros curvos, frenos, soportes y accesorios según el vehículo. |
| Motocicletas | 225, 372, 376 | Frenos, cilindro con aletas, intermitentes, estribos, cableado y guardabarros. |
| Autos, pickup, remolque y furgones | 226–228, 277–278, 280, 299, 373 | Habitáculos visibles en los autos, juntas, ópticas, ruedas con frenos, caja de pickup vaciada, parabrisas de furgón ajustados y tapa del food truck articulada. |
| Transporte urbano y ferroviario | 275–276, 313–314, 378–379 | Acristalamiento independiente y asientos donde se abre la carrocería, escalera del autobús turístico, bogies con suspensión y pestañas interiores, tranvía con cabina en ambos extremos. |
| Camiones y maquinaria | 279, 281–288, 377 | Bastidores y rodajes, tolva abierta, descarga de cisterna, conjunto de tambor y canaleta, zapatas de oruga, cucharas de chapa y herrajes de servicio. |
| Embarcaciones | 655–658 | Fijaciones de asientos, manguera y depósito de la semirrígida, escotas, luces y timón del velero. |

- **Referencias de proporción.** [Toyota Yaris](https://tddashboard.s3.ap-southeast-2.amazonaws.com/1787727295-toyota-yaris-spec-sheet.pdf), [Ford Ranger](https://www.ford.co.uk/content/dam/guxeu/uk/documents/brochures/commercial-vehicles/BRO-Ranger.pdf), [Mercedes-Benz Citaro](https://www.mercedes-benz-bus.com/es/es/models/citaro/facts-citaro.html), [Caterpillar 320](https://www.cat.com/es_ES/products/new/equipment/excavators/medium-excavators/126532.html), [Alstom Citadis X05](https://www.alstom.com/sites/alstom.com/files/2021/09/17/Alstom_Product_Sheet_Citadis_X05_EN_0.pdf), [Urban Arrow](https://urbanarrow.com/manual-cargo) y [Highfield Classic 340](https://www.highfieldboats.com/boat/the-classic-range/classic-340/).
- **Interacción.** Los prefabs de vehículos con ópticas compatibles reciben un control de emisión por material con métodos públicos. El food truck usa el clip de apertura y cierre de la tapa de atención. La colisión omite bandas de rodadura, etiquetas y otros detalles pequeños. Los tres LOD comparten el control de luces, con el estado en el componente raíz.
- **Blender 5.3.** Pasaron 37 reimportaciones, con medidas dentro de la tolerancia de 25 mm respecto del modelo exportado. Las embarcaciones también se comprobaron contra las medidas náuticas de referencia. Los recuentos llegan a 110.396, 46.924 y 19.868 triángulos en LOD0, LOD1 y LOD2, respectivamente. Se comprobó el ciclo de la tapa del food truck y se detectaron los nodos animados del kayak y el velero. [Informe FBX](evidencias/vehiculos-realismo/validacion-blender.json) · [Galería](evidencias/vehiculos-realismo/galeria-vehiculos.jpg) · [Renders cercanos y generales](evidencias/vehiculos-realismo/renders/)
- **Catálogo local.** Se exportaron los 37 GLB. Se comprobó que cada uno conserva el LOD0, incluye animación cuando corresponde y coincide byte a byte con la copia del visor local. Pasaron las cuatro pruebas del servidor del catálogo. [Informe GLB](evidencias/vehiculos-realismo/validacion-web.json)
- **Unity 6000.6.9f1.** El código de juego y editor compiló en ambos proyectos con el compilador y las referencias de Unity. El arranque de HDRP falló al inicializar el cliente de Unity Data Store. URP tuvo errores de conexión con el servicio de licencias y se detuvo el reintento al agotar el tiempo de arranque. La reimportación y U1/U2 quedan pendientes en ambos proyectos. [Importación HDRP](evidencias/vehiculos-realismo/unity-HDRP-importacion.log) · [Importación URP](evidencias/vehiculos-realismo/unity-URP-importacion.log)
- **Dictamen visual.** La calidad AAAA+ sigue pendiente de demostrar. Las vistas cercanas dejan por resolver refinamientos de silueta y uniones de paneles, pose y mecanizado de algunos conjuntos y desgaste localizado específico de cada vehículo. Las fichas llevan el detalle correspondiente a su familia.

## Paso 58. Renovación desde referencias: piloto — 2026-11-22

- **Alcance:** seis acabados sobre dos previsualizaciones: Streetfox S5 (`city-226`) y ambulancia (`city-280`). Las 10 láminas se desglosan en 11 reemplazos y 19 altas en [Vehículos de referencia](VEHICULOS-REFERENCIAS.md). No se cambiaron aún los archivos publicados del catálogo.
- **Blender v2:** reimportación FBX correcta, ruedas apoyadas a 0 m. Triángulos LOD0/1/2: compacto 57.472/30.160/15.888; ambulancia 56.102/27.212/14.045. [Informe FBX](evidencias/vehiculos-referencias/validacion-blender.json).
- **Web v2:** los dos GLB pasan la prueba de `KHR_materials_variants`: 4 acabados en 8 primitivas del compacto y 2 acabados en 1 primitiva de la ambulancia, sin duplicar la malla por color. El servidor pasó sus 4 pruebas.
- **Revisión visual v2:** no alcanza el objetivo. Se ven planos en cristales y perfiles del compacto; en la ambulancia hay sombra bajo la rotulación, material demasiado uniforme y falta trabajo de puertas e interior. [Renders generales y cercanos](evidencias/vehiculos-referencias/renders-v2/). La revisión siguiente trabaja los cristales, la proyección de las libreas y el agrupado de sus mallas.
- **Blender y web v3:** ambos FBX se reimportaron y los GLB mantuvieron los seis acabados. Se agruparon la banda y los chevrones de la ambulancia: de 119 a 74 mallas en LOD0. Los renders confirman que ya no se ve una sombra bajo la banda; queda un defecto de intersección puntual en el extremo delantero y falta acabado de uso. [Informe FBX v3](evidencias/vehiculos-referencias/validacion-blender-v3.json) · [Renders v3](evidencias/vehiculos-referencias/renders-v3/).
- **Ambulancia v4:** se corrigió la intersección de la banda delantera y se abrió un hueco sanitario detrás de las dos hojas articuladas. Reimportación verificada: 32 nodos en movimiento, hoja izquierda y derecha abren hacia atrás y vuelven al cierre. [Informe FBX v4](evidencias/vehiculos-referencias/validacion-blender-v4.json) · [Primer plano](evidencias/vehiculos-referencias/renders-v4/city-280-cerca.png) · [Puertas abiertas](evidencias/vehiculos-referencias/renders-v4/city-280-puertas.png). El compacto v5 agrega techo solar y espejos carenados; su GLB conserva los cuatro acabados.
- **Unity U1 v4:** ambos prefabs pasaron, incluidos materiales, tres LOD, seis acabados intercambiables, luces y dos colisionadores móviles en la ambulancia. [URP](evidencias/vehiculos-referencias/v4/validacion-URP.json) · [HDRP](evidencias/vehiculos-referencias/v4/validacion-HDRP.json). HDRP v2 había agotado 160 s generando UV de lightmap; los pilotos ahora importan para uso con sondas en vez de UV2 de lightmap. U2 queda abierto.
- **Prueba jugable v4:** Play Mode pasó la colisión contra la puerta cerrada, la apertura por el rayo del jugador, el cierre y el cambio de acabado. [URP](evidencias/vehiculos-referencias/v4/recorrido-humo-URP.txt) · [HDRP](evidencias/vehiculos-referencias/v4/recorrido-humo-HDRP.txt). No es U2 completo: no mide FPS ni inspecciona las transiciones visuales de LOD.
- **Blender y web v6:** polvo localizado en los zócalos y mejoras de carrocería en el compacto. Centro de apoyo en suelo a 0 m; compacto 66.740/35.150/17.872 triángulos, ambulancia 77.324/38.202/19.215. [FBX v6](evidencias/vehiculos-referencias/validacion-blender-v6.json) · [Renders v6](evidencias/vehiculos-referencias/renders-v6/) · [Visor aislado](evidencias/vehiculos-referencias/piloto-v6/visor/index.html). Chrome/Playwright confirmó los cuatro acabados del compacto y los dos de la ambulancia tanto por HTTP como al abrir el archivo local.
- **Unity v6:** 2 prefabs y 0 problemas en [U1 URP](evidencias/vehiculos-referencias/v6/validacion-URP.json) y [U1 HDRP](evidencias/vehiculos-referencias/v6/validacion-HDRP.json). La prueba jugable repitió el éxito en [URP](evidencias/vehiculos-referencias/v6/recorrido-humo-URP.txt) y [HDRP](evidencias/vehiculos-referencias/v6/recorrido-humo-HDRP.txt).
- **Inspección en motor v6:** capturas individuales de los tres LOD en ambos pipelines, sin afirmar todavía que la transición automática pase. [Capturas en motor](evidencias/vehiculos-referencias/v6/). Se ve mejor qué falta: frente y paragolpes de la ambulancia aún demasiado lisos, y flancos e interior del compacto con poca definición.
- **Blender v7:** nuevo estampado lateral del compacto y camilla con bastidor, cinchas, cajonera y difusores en el interior sanitario. Se reimportaron ambos FBX por separado y se volvieron a verificar variantes GLB y puertas. [Compacto v7](evidencias/vehiculos-referencias/validacion-blender-compacto-v7.json) · [Ambulancia v7](evidencias/vehiculos-referencias/validacion-blender-ambulancia-v7.json) · [Interior](evidencias/vehiculos-referencias/renders-ambulancia-v7/city-280-puertas.png).
- **Pickup rústica v1:** cuatro acabados (oliva, arena, azul y gris), GLB 5,01 MB y FBX reimportado. El primer render se apartó de la lámina por la altura insuficiente del frente y la cabina demasiado plana; no publicado. [FBX](evidencias/vehiculos-referencias/validacion-blender-pickup-v1.json) · [Renders](evidencias/vehiculos-referencias/renders-pickup-v1/).
- **Pickup v2:** frente más alto, ruedas de mayor diámetro, cristales curvos y ópticas envolventes, en vez de cajas salientes. Conserva cuatro acabados y la reimportación de los tres LOD. [FBX](evidencias/vehiculos-referencias/validacion-blender-pickup-v2.json) · [Renders](evidencias/vehiculos-referencias/renders-pickup-v2/).
- **Pickup Unity v2:** 1 prefab, 0 problemas en [URP](evidencias/vehiculos-referencias/pickup-v2/validacion-URP.json). HDRP agotó el plazo de 120 s sin producir su informe; no se cuenta como aprobado.
- **Perfil de tráfico v6:** 120 fotogramas a 1920×1080, diez vehículos, LOD automático, Ryzen 7 4800H y RTX 3050 Laptop. Tiempo CPU mediano/p95: URP **9,08/12,36 ms**, HDRP **17,28/25,00 ms**. Máximo de llamadas de dibujo: 2.066 en URP y 3.632 en HDRP. El medidor de GPU no devolvió datos; no se extrapola a FPS finales. [CSV URP](evidencias/vehiculos-referencias/v6/trafico-URP.csv) · [CSV HDRP](evidencias/vehiculos-referencias/v6/trafico-HDRP.csv).
- **Agrupado v8:** las mallas LOD0 pasan de 95 a 39 en el compacto y de 87 a 52 en la ambulancia. El agrupado conserva las colisiones separadas, las hojas del portón, los cristales, los emisivos y la asignación de pintura. Blender volvió a verificar FBX y GLB; Chrome pasó el selector por HTTP y archivo local. [FBX v8](evidencias/vehiculos-referencias/validacion-blender-v8.json) · [Visor v8](evidencias/vehiculos-referencias/piloto-v8/visor/index.html).
- **Unity v8:** U1 y la prueba jugable pasaron para los dos prefabs en [URP](evidencias/vehiculos-referencias/v8/validacion-URP.json) y [HDRP](evidencias/vehiculos-referencias/v8/validacion-HDRP.json). El LOD automático coincidió con el esperado en las 24 muestras (12 por pipeline) a ambos lados de los umbrales 45 %, 15 % y 2 %, incluido el ocultamiento. El salto de imagen relativo al objeto al pasar de LOD1 a LOD2 es mayor en el compacto: hasta 7,2 % en URP frente a 2,2 % en la ambulancia. [CSV y capturas del LOD automático](evidencias/vehiculos-referencias/v8/lod-auto/).
- **Tráfico v8, primera corrida:** las llamadas de dibujo máximas bajaron de **2.066 a 1.202 en URP** (−41,8 %) y de **3.632 a 2.192 en HDRP** (−39,6 %). CPU mediana/p95 empeoró a 11,27/20,38 ms en URP y 34,67/82,94 ms en HDRP; había tareas de exportación simultáneas, así que esta corrida no aísla la causa. GPU sin datos. [URP](evidencias/vehiculos-referencias/v8/trafico-URP.csv) · [HDRP](evidencias/vehiculos-referencias/v8/trafico-HDRP.csv).
- **Tráfico v8, repetición sin exportaciones simultáneas:** 120 muestras por pipeline. CPU mediana/p95 **7,05/12,08 ms en URP** y **13,26/15,89 ms en HDRP** frente a 9,08/12,36 y 17,28/25,00 en v6. Los máximos de dibujo de v8 se repitieron exactamente. GPU siguió sin lecturas; no es validación de FPS final. [Repetición](evidencias/vehiculos-referencias/v8/repeticion/).
- **Altas civiles iniciadas:** `city-671` Aether, `city-672` Aeterna y `city-673` Vulcan tienen perfiles distintos de carrocería, ópticas y techo, cuatro acabados PBR cada uno y una prueba de generación de geometría pasada en Blender. La salida con sus texturas finales se revisa por separado; el manifiesto publicado no cambió.
- **Urbanos iniciados:** reemplazo de `city-277` por el taxi híbrido de la lámina (tres acabados) y alta reservada `city-674` para el microauto eléctrico (cuatro). Ambos pasaron la generación de geometría con pintura de prueba; faltan sus controles en motor.
- **FBX y GLB civiles/urbanos:** reimportación de los tres LOD y variantes en cinco diseños: [Aether, Aeterna y Vulcan](evidencias/vehiculos-referencias/validacion-blender-civiles-v1.json) y [taxi y microauto](evidencias/vehiculos-referencias/validacion-blender-urbanos-v1.json). No acreditan el dictamen visual ni U1/U2.
- **Frente de ambulancia v9:** ópticas con proyectores y reflector en lugar de una sola superficie emisiva, parrilla trapezoidal con lamas y zonas de toma baja. El [FBX reimportado](evidencias/vehiculos-referencias/validacion-blender-ambulancia-v9.json) volvió a pasar LOD y puertas; el GLB conserva dos acabados.
- **Furgones iniciados:** reparto `city-373` con portacargas, panel solar y área de carga; transfer `city-675` con cristales, butacas y cartel. Tres acabados por modelo. Comparten base estructural pero no se cuentan como cambios de color; ambos tienen hojas traseras articuladas.
- **Relectura de la ambulancia v9:** en [vista general y primer plano](evidencias/vehiculos-referencias/renders-ambulancia-v9/) el frente todavía se lee como un volumen continuo, con exceso de paño blanco sobre el parabrisas, capó sin junta y sin la banda alta visible en la lámina. La v10 ensancha y eleva el cristal, separa visualmente el capó y el labio inferior, y agrega banda de emergencia y nombre de servicio. No se usa el emblema de la imagen como marca real.
- **Ambulancia v11:** el primer plano v10 mostró cortes en la junta y una gráfica frontal demasiado pequeña. Se subdivide y proyecta la junta sobre la chapa, se amplía y proyecta la leyenda en vez de ponerla en un plano, y se reduce la subdivisión innecesaria de los proyectores. LOD0 pasa de 96.752 a 90.489 triángulos; LOD1 46.305 y LOD2 23.697; ruedas a 0 m y las dos hojas pasan el ciclo completo. [FBX v11](evidencias/vehiculos-referencias/validacion-blender-ambulancia-v11.json) · [Visor v11](evidencias/vehiculos-referencias/ambulancia-v11/visor/index.html), probado con Chrome en HTTP y archivo local.
- **Dictamen visual v11:** la [toma de frente](evidencias/vehiculos-referencias/renders-ambulancia-v11/city-280-frente.png) confirma que la gráfica se lee y la junta lateral del capó ya no se corta. Aún no alcanza la referencia de cerca: el parabrisas no deja leer la cabina, los soportes de espejo y manijas se ven simplificados y la toma inferior no tiene la profundidad del paragolpes de referencia. Se conserva la revisión como piloto, sin publicar como AAA+.
- **URP v11:** el FBX importado coincide byte a byte con el de Blender (`D80E57EC011643A672EB959D326E01B5090421F0EC9220C6154235E5D1AD04F8`). U1: 1 prefab, 0 problemas. Play Mode: colisión trasera, abrir, cerrar, cambiar acabado y verificar emisión en las ópticas delanteras. LOD automático: 6/6. [Evidencia URP](evidencias/vehiculos-referencias/ambulancia-v11/unity/).
- **HDRP v11:** mismo SHA-256, 1 prefab y 0 problemas en U1. Pasaron el mismo recorrido y las 6 muestras de LOD automático. [Informe HDRP](evidencias/vehiculos-referencias/ambulancia-v11/unity/validacion-HDRP.json) · [Play Mode](evidencias/vehiculos-referencias/ambulancia-v11/unity/recorrido-humo-HDRP.txt) · [LOD](evidencias/vehiculos-referencias/ambulancia-v11/unity/lod-auto-HDRP.csv).
- **Cabina de ambulancia v12:** el primer plano v11 mostraba un parabrisas opaco. V12 incorpora un vano bajo el cristal laminado, dos asientos, tablero, pantalla y volante. El [render frontal](evidencias/vehiculos-referencias/renders-ambulancia-v12/city-280-frente.png) ya permite ver el interior, aunque sigue oscuro con el vidrio y la luz de esa toma. [FBX](evidencias/vehiculos-referencias/validacion-blender-ambulancia-v12.json): 93.965/47.805/24.128 triángulos y ciclo de puertas correcto. Se conservan los dos acabados en GLB. No se publicó.
- **Furgones v1:** ambos FBX reimportados con tres LOD y ciclo de puertas. Los dos GLB verificaron tres acabados cada uno. [Informe](evidencias/vehiculos-referencias/validacion-blender-furgones-v1.json).
- **Pendiente para AAA+:** mejorar la silueta y el frente del compacto, el interior y los detalles de servicio de la ambulancia y el desgaste localizado de ambos. Las versiones del piloto no se publican automáticamente al regenerarlas y no acreditan todavía el cierre del lote.

## Paso 59. Sedán Aether con partes móviles — 2026-12-02

- `city-671` retoma el modelo propio de la lámina `Gemini_Generated_Image_kup0mlkup0 (1).jpg`. Se abrieron los vanos de la carrocería y se modelaron cuatro hojas con marcos, cristales, burletes, paneles y pivotes. La cabina se detalla para revisarla desde afuera. Las cuatro ruedas tienen eje propio y las delanteras añaden pivotes de dirección. Las pinzas quedan fuera del giro de las ruedas.
- `CityAether` maneja puertas, ruedas, dirección, faros con proyección, posición trasera, freno, marcha atrás y guiños frontales y traseros por lado. `CityPlayer` acciona puertas y faros con **E**. El cierre se detiene ante un obstáculo y se reanuda al despejarse. [Uso del componente](VEHICULOS-REFERENCIAS.md#sedán-aether-city-671)
- **Blender v6:** mide 4,703 × 1,998 × 1,484 m con espejos y patente. La reimportación verificó apoyo en suelo, 119.302/65.634/36.937 triángulos, cuatro pivotes de puerta, cuatro de giro, dos de dirección y 36 mallas de ópticas distribuidas en tres LOD. El ciclo de apertura se ejecuta desde el componente de Unity. [Informe FBX](evidencias/vehiculos-referencias/aether-v6/validacion-blender.json)
- **Visor v6:** Chrome cargó el GLB y permitió seleccionar los cuatro acabados por HTTP y al abrir el archivo local. [Visor](evidencias/vehiculos-referencias/aether-v6/piloto/visor/index.html) · [Prueba](evidencias/vehiculos-referencias/aether-v6/visor.txt)
- **Revisión visual v6:** V1 y V4 no pasan. De cerca, la chapa y las ópticas tienen menos profundidad que la referencia. Persisten encuentros visibles en el borde de los faros y en la base del acristalado lateral. El modelo queda como piloto y su ficha sigue fuera del manifiesto publicado. [Primer plano](evidencias/vehiculos-referencias/aether-v6/renders/city-671-cerca.png) · [Vista frontal](evidencias/vehiculos-referencias/aether-v6/renders/city-671-frente.png)

## Paso 60 · Revisión de flota · 13/12/2026

- 33 modelos terrestres PR-J, cuatro embarcaciones (655–658) y cinco pilotos (671–675). [Detalle por ID](FLOTA-20261213.md) · [Modelos, escala y triángulos](evidencias/flota-20261213/piloto/REVISION.md) · [Visor local](evidencias/flota-20261213/piloto/visor/index.html).
- Blender 5.3 reimportó los 42 FBX. Cada modelo tiene LOD0 > LOD1 > LOD2 en triángulos. Chrome abrió los 42 GLB por HTTP y desde archivo, con acabados seleccionables en diez modelos. [Pruebas del visor](evidencias/flota-20261213/piloto/visor.log). Las cuatro pruebas de test_serve_catalog.py pasaron.
- U1 en Unity 6000.6.9f1 pasó para 42/42 en [URP](evidencias/flota-20261213/piloto/unity/validacion-URP.json) y [HDRP](evidencias/flota-20261213/piloto/unity/validacion-HDRP.json). Seis prefabs con CityInteraction, 32 con CityVehicleLights y el controlador específico del Aether.
- U2 parcial. CityFleetVerification ejecutó los 42 prefabs por separado y obtuvo ocho vistas por modelo en cada pipeline. Activó luces donde correspondía y comprobó movimiento de apertura en los seis CityInteraction. [Tiempos URP](evidencias/flota-20261213/piloto/unity/flota-URP.csv) · [Tiempos HDRP](evidencias/flota-20261213/piloto/unity/flota-HDRP.csv). Quedan recorridos con jugador, obstrucciones, revisión de las transiciones y perfilado de una manzana con tráfico. Las capturas de umbral no certifican por sí solas la selección del LOD.
- Revisión visual abierta. Persisten volúmenes simples en cabinas y cajas de carga, ópticas poco profundas y cristales con escaso detalle interior. [HDRP 1](evidencias/flota-20261213/hdrp-frente.jpg) · [HDRP 2](evidencias/flota-20261213/hdrp-resto.jpg) · [Muestra URP](evidencias/flota-20261213/urp-muestra.jpg). Se conserva el manifiesto de producción sin publicar ni aprobar los pilotos.

## Paso 61 · Backlog de tickets de GitHub · 2026-12-17

- **Formato:** sección «GitHub Tickets» en `AGENTS.md` (commit `a526836`): plantilla obligatoria con contexto, alcance, plan con comandos literales, criterios de aceptación mapeados a `CRITERIOS-AAA.md`, tests con resultado esperado y evidencia de cierre. Granularidad atómica por asset y tipo de trabajo; tickets relacionados se buscan por `city-###` en el título.
- **Repo:** labels `tipo::`, `area::`, `pipeline::`, `prioridad::` y `bloqueado`; milestones «Referencias autos», «Unity y U2», «Calidad AAA», «Revisión humana», «Constructor de casas» y «Paquetes y documentación».
- **Creados: 358 issues** (357 abiertos; el #13 se cerró al quedar implementado el formato en `AGENTS.md`). Sin títulos duplicados, verificado con `gh issue list`: Referencias autos 30 (#14–43: 11 reemplazos, 5 altas piloto `city-671`–`675` y 14 altas con ID por reservar desde `city-676`, incluidos los 4 props por separado); Calidad AAA 194 (#44–237: 101 sin revisar + 93 no demostrado, uno por asset); Unity y U2 105 (103 atómicos de reimportación U1 #238–340, los 59 de `595–654` bloqueados por el ticket de dirimido #1, más el U2 representativo transversal #2); Revisión humana 18 (#341–358, re-revisión de corregidas); Constructor de casas 5 (#3–7); Paquetes y documentación 6 (#8–13).
- **Contenido por ticket:** estado real del manifiesto (`quality`, `urp`, `hdrp`, `humanReview`, `approvals`), evidencia previa, plan con comandos de Blender/web/Unity de `FLUJO-DE-ASSETS.md`, checklist T/V/U y tests exactos (FBX ±2,5 cm, texel ≥1024 px/m, U1 con 0 problemas por pipeline, `test_serve_catalog.py` 4/4).
- **Próximo paso:** empezar por Referencias (#14 en adelante) y, en paralelo de planificación, el ticket #1 para desbloquear o registrar las 59 de ambientación; no cerrar tickets sin la evidencia indicada en cada uno.

## Paso 62 · Streetfox S5 · 2026-12-22

- Alcance del ticket #14. Reemplazar únicamente city-226, revisar ópticas, techo y montantes a distancia FPS y validar ambos pipelines.
- [Referencia del compacto](../../referencias/autos/Gemini_Generated_Image_kup0mlkup0mlkup0.jpg). La lámina no tiene cotas certificadas. Se conservó la carrocería del piloto de 3,94 × 1,74 m. [El FBX de producción](evidencias/referencias-city-226/validacion-blender.json) mide 3,982 m de largo, 1,998 m con espejos y 1,570 m de alto, con apoyo a 0 m. LOD0/1/2 de 97.330, 52.412 y 25.750 triángulos. Se priorizó el detalle de cerca sobre los 45.000 triángulos orientativos de la lámina.
- Blender 5.3. Proyectores y antinieblas con anillos sobre la carrocería, señal de giro, parrilla cromada, rieles, pilares y junta de capó. Pinturas 4K y mínimo de 1.024 px/m en perfiles texturizados. Vidrio solar y emisivos usan propiedades de shader. [General](evidencias/referencias-city-226/revision/city-226-general.png) · [Cerca](evidencias/referencias-city-226/revision/city-226-cerca.png). Se distingue el desgaste del zócalo. La unión alta del parabrisas y la lectura interior aún requieren trabajo. Dictamen No demostrado.
- [GLB](evidencias/referencias-city-226/validacion-web.json) con plata, azul, rojo y blanco. [Visor](evidencias/referencias-city-226/visor.txt) probado por HTTP simulado y archivo local con una copia de la ficha de producción. Servidor 4/4.
- Unity 6000.6.9f1. El piloto se probó con CityFleetVerification.Run. Para reproducir la prueba final, sincronizar con unity/Preparar.ps1, definir CITY_ASSET_IDS=city-226 y CITY_EVIDENCIA=referencias-city-226/unity y ejecutar en cada proyecto con -batchmode -force-d3d11 -executeMethod CityCatalog.Editor.CityFleetVerification.RunProduction sin -quit. Se conserva la escena del catálogo.
- [URP](evidencias/referencias-city-226/unity/validacion-URP.json) y [HDRP](evidencias/referencias-city-226/unity/validacion-HDRP.json) pasaron U1 con cero problemas y ocho colisionadores por prefab. En Play Mode ambos detuvieron la cápsula a x=1,250 m, activaron y apagaron las luces con CityPlayer.Interact y alternaron los cuatro acabados en los tres LOD. Medias de 30 cuadros en editor con un auto, URP 2,991 ms y HDRP 5,610 ms.
- U2 parcial. [Detalle URP](evidencias/referencias-city-226/unity/city-226-URP-detalle.jpg) y [detalle HDRP](evidencias/referencias-city-226/unity/city-226-HDRP-detalle.jpg). Repetir HDRP con exposición menor, contrastar las seis muestras por pipeline con niveles forzados y completar el recorrido en calle. El ticket #14 queda abierto. Se conservaron las aprobaciones y la revisión humana.

## Paso 63 · Pickup rústica · 2026-12-22

- Ticket #15. Reemplazar solo city-227. Revisar parrilla, caja, acabado y accesorios de la primera fila de la lámina r80wskr80wskr80w. Repetir U1 y Play Mode en URP y HDRP.
- [Lámina](../../referencias/autos/Gemini_Generated_Image_r80wskr80wskr80w.jpg). Las cotas genéricas 5,2 × 2,1 m se repiten en las cuatro filas, incluido el autoelevador. Se mantuvo la carrocería del piloto de 5,28 × 1,99 m. Con espejos, defensa, gancho y portaequipajes mide 5,626 × 2,295 × 1,954 m. [FBX reimportado](evidencias/referencias-city-227/validacion-blender.json) con apoyo a 0 m y 107.730, 52.246 y 21.043 triángulos en LOD0–2.
- Blender 5.3. [Parrilla](evidencias/referencias-city-227/revision/city-227-parrilla.png) con aletas, lamas y cabrestante fijo. [Caja](evidencias/referencias-city-227/revision/city-227-caja.png) con remates, juntas, baúl y pasarruedas. Se cerró la cara interior que dejaba ver la cubierta. El portón permanece fijo. [Perfil](evidencias/referencias-city-227/revision/city-227-perfil.png) y [primer plano](evidencias/referencias-city-227/revision/city-227-cerca.png). Pinturas 4K y mínimo de 1.024 px/m en perfiles texturizados. Emisivos y vidrio solar usan propiedades del material.
- [GLB](evidencias/referencias-city-227/validacion-web.json) con verde oliva, arena, azul pizarra y gris acero. [Visor](evidencias/referencias-city-227/visor.txt) en HTTP simulado y archivo local con ficha aislada. Pruebas del servidor 4/4.
- Unity 6000.6.9f1, RTX 3050 Laptop, Direct3D 11. Usar unity/Preparar.ps1, CITY_ASSET_IDS=city-227, CITY_EVIDENCIA=referencias-city-227/unity y -batchmode -force-d3d11 -executeMethod CityCatalog.Editor.CityFleetVerification.RunProduction sin -quit. Piloto y producción sin errores U1. El jugador rodeó el modelo, chocó lateralmente a x=1,375 m y alternó los faros. Se probaron cuatro acabados y seis muestras de selección automática por pipeline frente a LOD forzados, sin discrepancias.
- [URP](evidencias/referencias-city-227/unity/validacion-URP.json) con 10 colisionadores, [recorrido](evidencias/referencias-city-227/unity/recorrido-URP.csv), [caja](evidencias/referencias-city-227/unity/city-227-URP-caja.jpg) y [LOD](evidencias/referencias-city-227/unity/lod-auto-URP.csv). Media de 3,168 ms en 30 cuadros de editor a 960 × 600.
- [HDRP](evidencias/referencias-city-227/unity/validacion-HDRP.json) con 10 colisionadores, [recorrido](evidencias/referencias-city-227/unity/recorrido-HDRP.csv), [caja](evidencias/referencias-city-227/unity/city-227-HDRP-caja.jpg) y [LOD](evidencias/referencias-city-227/unity/lod-auto-HDRP.csv). Media de 6,924 ms en las mismas condiciones de resolución y muestra. Se redujo la exposición y desactivó el desenfoque de movimiento en la escena de inspección para evitar estelas.
- U2 parcial. Falta perfilar una manzana con tráfico. Dictamen No demostrado por el detalle interior, ópticas y desgaste rural. Se mantiene abierto el ticket #15, sin modificar aprobaciones ni revisión humana.
