# Catálogo de 540 assets 3D para una ciudad FPS en Unity

## Entrega

Crear **540 assets 3D distintos** en Blender para una ciudad contemporánea de estética internacional neutra. Entregar los archivos `.blend` editables, exportaciones FBX, texturas PBR, prefabs de Unity y un catálogo visual en español con miniaturas renderizadas y descripciones. Validar el mismo contenido en **HDRP y URP** con Unity `6000.6.7f1` y Blender 5.2, ambos instalados en el equipo.

Usar las 480 entradas del adjunto como inventario inicial y añadir 60 tipos, distribuidos en partes iguales entre módulos transitables, equipamiento comercial, interiores públicos y mobiliario urbano. Conservar la trazabilidad de las entradas originales. Cuando dos entradas describan el mismo asset, resolverlas con una pieza distinta de la misma familia para mantener 540 entregables únicos. Las variantes de acabado y los niveles de detalle quedan asociados a su asset principal.

## Calidad AAA obligatoria y escala real

Este requisito es **excluyente y no negociable**: los 540 assets, sin excepción, deben tener como mínimo **calidad AAA de un juego actual**, con **texturas realistas**. No se aceptan estilos low‑poly o caricaturescos, placeholders, materiales de color plano, texturas procedurales simples que se vean sintéticas ni piezas de calidad inferior "para completar la cantidad". La calidad no se rebaja por plazos, volumen ni créditos.

- **Texturas realistas exigidas.** Cada material debe ser PBR fotorrealista (metal/rugosidad) con, como mínimo, mapas de color base, normal, rugosidad, metalicidad y oclusión ambiental, más altura, opacidad o emisión cuando corresponda. Las texturas tienen que reproducir el material real: variación de tono, microdetalle, vetas de madera, poros, tramas de tela, juntas, oxidación, desgaste en bordes, suciedad y marcas de uso coherentes con la función del objeto. El color base debe estar calibrado, sin luces ni sombras horneadas, y con valores físicamente plausibles.
- **Resolución y densidad mínimas.** 2048 × 2048 para props y mobiliario, 4096 × 4096 para módulos arquitectónicos y assets protagonistas, y una densidad de texel uniforme no inferior a **1024 px/m** en todo lo que el jugador pueda mirar de cerca. Usar texturas tileables y trim sheets de la misma calidad para superficies grandes, sin repeticiones evidentes.
- **Geometría AAA.** Aristas con biseles reales, siluetas detalladas, normales horneadas desde high‑poly cuando aporte detalle, UV sin estiramientos ni costuras visibles y un segundo canal de UV para lightmaps. Nada de cajas simples con una textura encima.
- **Escala real: 1 unidad = 1 metro.** Blender en sistema métrico con escala de unidad 1,0 y Unity con escala de importación 1, sin reescalar prefabs. Cada asset debe tener las medidas del objeto real que representa (por ejemplo, puerta de 0,80–0,90 × 2,05 m, mesa de 0,75 m de alto, asiento de silla a 0,45 m, contrahuella de 0,17–0,18 m con huella de 0,28 m, piso a techo de 2,60–2,80 m). Registrar las medidas en el manifiesto y comprobarlas en escena junto a un maniquí de referencia de 1,80 m.
- **Criterio de rechazo.** Un asset que a distancia de juego en primera persona no resista la comparación con fotografías del objeto real, o que se vea por debajo del estándar de un juego AAA reciente, queda **rechazado** y vuelve a modelado o texturizado. El piloto fija la vara mínima y ningún lote posterior puede quedar por debajo.

## Producción

- Empezar con un piloto de **20 assets** que cubra una casa transitable y un tramo de calle con plaza. Incluir módulos de piso, pared y techo, puerta con bisagras, ventana corrediza, placard, cómoda, cama, sillón, mesa, silla, farol, parada de colectivo, señal de calle, puesto de flores, kiosco, calesita y hamaca. Usar el piloto para fijar materiales, densidad de texturas, presupuestos de geometría y criterios de revisión visual en primera persona, siempre dentro del estándar AAA y de texturas realistas definido arriba.
- Repartir la producción entre subagentes **GPT‑6.1 Terra Medium** por familias de assets. Cada lote tendrá IDs y carpetas asignados, con archivos de Blender independientes y revisión de integración antes de incorporarse al catálogo.
- Modelar en metros a escala real (1 unidad = 1 m) con una rejilla arquitectónica de 0,25 m, pivotes de encaje consistentes y aberturas físicas. Entregar módulos reutilizables y ensamblajes de ejemplo con habitaciones conectadas, escaleras, accesos y mobiliario.
- Separar hojas, cajones, mecanismos y sus colisiones. Animar en Blender la apertura y el cierre de puertas, ventanas, placares y muebles, y el movimiento de calesitas y hamacas. Configurar los prefabs con Animator y una interfaz común de interacción. La escena de prueba permitirá activarlos con `E` y comprobar que una puerta se detiene si el jugador obstruye su cierre.

## Catálogo e integración

- Generar el catálogo HTML navegable y un buscador dentro del editor de Unity desde un manifiesto JSON común. Cada ficha incluirá ID, nombre, descripción, categoría, medidas reales en metros, miniatura, tipo, materiales, resolución de texturas, procedencia, LOD, interacciones, estado y rutas a los archivos. Los prefabs se podrán localizar desde el buscador.
- Compartir las mallas, texturas y animaciones entre los dos proyectos de validación. Mantener materiales específicos para HDRP y URP, incluidos vidrio, emisión y superficies PBR, con el mismo nivel de realismo en ambos pipelines. Aplicar colisiones simples y LOD donde corresponda, con límites por familia fijados en el piloto.
- Producir modelos, referencias y miniaturas localmente. Registrar por asset las etapas pendiente, modelado, texturizado, exportado, validado y aprobado, con resultados separados para HDRP y URP. En `Catalogo/ESTADO.md`, generado desde el manifiesto, cada item hecho debe figurar con su **calidad actual**, si **fue revisado** (tipo de revisión y fecha) y si **pasa o no pasa** el estándar AAA, con el motivo. Ningún item pasa a aprobado sin un resultado **Pasa**, y toda nueva exportación vuelve a dejarlo sin revisar. Si se agotan los créditos de la sesión o se interrumpe el trabajo, dejar un resumen con los IDs aprobados, en curso y pendientes, más el siguiente lote. Al retomar, continuar desde la última etapa registrada.

## Validación y cierre

- Recorrer la escena piloto en primera persona en ambos pipelines. Entrar y salir de la casa, subir escaleras, pasar por puertas abiertas, comprobar que las cerradas bloquean el paso y accionar ventanas, cajones, placares y juegos infantiles. Revisar escala real, pivotes, colisiones, materiales y transiciones de LOD.
- Revisar visualmente cada lote con miniaturas y vistas cercanas, comparándolo con fotografías de referencia y con el estándar AAA. Perfilar la escena piloto y una manzana representativa en ambos pipelines, y registrar hardware y resultados. Usar el piloto como referencia visual de acabado mínimo para la producción.
- Cerrar la entrega cuando los **540 IDs** tengan miniatura, descripción, fuente editable, exportación, prefab verificado en ambos pipelines, **texturas realistas de calidad AAA aprobadas** y medidas reales comprobadas. Las entradas con errores de importación, materiales faltantes, texturas por debajo del estándar AAA, escala incorrecta o interacciones incompletas seguirán pendientes.

Referencias técnicas para el intercambio y los niveles de detalle. [Exportación FBX en Blender](https://docs.blender.org/manual/en/5.3/files/import_export/fbx_legacy.html), [ModelImporter de Unity](https://docs.unity3d.com/ScriptReference/ModelImporter.html), [LODGroup de Unity](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/LODGroup.html).

