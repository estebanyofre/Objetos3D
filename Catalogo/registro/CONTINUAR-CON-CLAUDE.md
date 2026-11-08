# Continuación de Objetos3D

> Punto de reanudación histórico del lote de aberturas. Para continuar desde el estado actual, usá [CONTINUAR.md](CONTINUAR.md).

Continuá el proyecto Objetos3D desde el estado actual del workspace. Priorizá terminar las aberturas y después seguí produciendo los otros objetos pendientes del manifiesto en lotes.

Aberturas: 10 puertas city-541 a city-550, 10 ventanas de distintos tamaños city-551 a city-560 y 10 ventanales grandes city-561 a city-570. Cada hoja móvil de puerta debe medir al menos 0,80 m de ancho real, medido sobre la malla de la hoja y sin contar marco ni herrajes. Verificá el ancho de cada hoja de las puertas dobles. Diseñá hojas separadas, pivotes o rieles correctos, ciclos de apertura y cierre, marcos con luz real y colisiones apropiadas.

El último punto de reanudación tiene 13 variantes exportadas: puertas 541–550, ventanas 551 y 555, y ventanal 563. Quedan las ventanas 552–554 y 556–560 y los ventanales 561–562 y 564–570. Contrastá este listado con Catalogo/manifest.json. Ya existen tools/door_variants.py, tools/window_variants.py, tools/picture_window_variants.py y la opción tools/catalog.py -- --openings para exportar los pendientes sin --force. Revisá cualquier salida parcial antes de reutilizarla.

Registrá cada pieza en el catálogo con medidas de marco y hojas, tipo de apertura, descripción, miniaturas cerrada y abierta, .blend editable, FBX, mapas PBR, LOD, vista GLB del visor existente y resultados de pruebas. Comprobá que el FBX conserva escala y animación, y validá prefabs en Unity HDRP y URP cuando los proyectos estén disponibles. Actualizá ESTADO.md y registro/REGISTRO.md con los resultados reales y el siguiente lote. Conservá los IDs y el trabajo ya validado. Si alcanzás el límite de uso, dejá un punto de reanudación con IDs terminados y pendientes.
