# Criterios de revisión AAA

Lista de control derivada de `prompt.md`. Un asset recibe **Pasa** solo si cumple todos los puntos marcados como obligatorios. Si falla alguno, recibe **No pasa**, con el motivo. Cada revisión registra fecha, tipo (técnica, visual o en motor) y evidencia.

## Controles técnicos (medibles)

| # | Control | Umbral | Fuente del dato |
|---|---|---|---|
| T1 | PBR fotorrealista con Base Color calibrado, Normal, Roughness, Metallic y AO. Usar fotoescaneos donde reproduzcan la superficie y atlas propios para rótulos. Documentar las excepciones físicas, como vidrio y emisivos | Todos los materiales visibles | `materialProfiles` del manifiesto |
| T2 | Densidad de texel | ≥ 1.024 px/m | `texelDensity` del perfil (resolución / medida real de la muestra) |
| T3 | Resolución de las superficies principales | ≥ 2048 × 2048 en props y mobiliario. ≥ 4096 × 4096 en módulos arquitectónicos y objetos protagonistas | `textureDimensions` y `resolution` del perfil |
| T4 | Valores PBR plausibles: no metales con luminancia sRGB 30–240; metales con color base 180–250 | Excepciones justificadas en el registro | `biblioteca.json` |
| T5 | Escala real: medidas del objeto real que representa, verificadas tras reimportar el FBX | Tolerancia de ±2,5 cm | `validacion-blender.json` y medidas de referencia |
| T6 | Geometría con biseles reales, normales ponderadas, UV sin estiramiento visible y LOD1/LOD2 | Obligatorio | Escena `.blend`, triángulos por LOD |
| T7 | Animaciones e interacciones funcionando tras reimportar | Obligatorio en los assets interactivos | `validacion-blender.json` (`animatedNodes` > 0) |

### Geometría y LOD para primera persona

| Nivel | Qué debe conservar | Qué simplificar |
|---|---|---|
| LOD0 | Silueta, espesor real, uniones, biseles, herrajes visibles, UV y partes móviles separadas | Pasar microdetalle al mapa normal cuando corresponda |
| LOD1 | Volumen, material, apertura y silueta a distancia media | Reducir segmentos, subdivisión y detalles pequeños. Evitar cambios bruscos de forma o brillo |
| LOD2 | Silueta, proporción y lectura del material a distancia | Eliminar detalles que ya no se distinguen. Mantener geometría simple cuando decimarla rompe vidrio, paneles o perfiles |

Nombrá las mallas con `_LOD0`, `_LOD1` y `_LOD2`. Conservá pivote, escala y jerarquía de las partes móviles entre niveles. El importador configura el `LODGroup` con umbrales relativos de altura de pantalla de 45 %, 15 % y 2 %. Los ratios de decimado de `pbr.py` son un punto de partida para ciertas mallas. Medí los triángulos reales por nivel y ajustá por familia, silueta y rendimiento. Por encima de 150.000 triángulos en LOD0, el importador omite la generación automática de UV2. Esa condición exige revisar geometría y estrategia de lightmaps antes de validar. Para follaje, reducí hojas preservando cobertura y revisá el recorte alfa en los dos pipelines.

Modelá en metros, con rejilla modular de 0,25 m y pivotes de encaje en arquitectura. Medí cada hoja móvil de puerta sin marco ni herrajes. En las variantes de puertas, el mínimo es 0,80 m por hoja. Verificá la lectura de la escala con el maniquí de 1,80 m.

Para puertas, ventanas, cajones y juegos, separá las piezas móviles y sus colisiones. Usá el ciclo de apertura y cierre del proyecto de 60 cuadros a 30 fps y comprobá que las variantes vuelven a su pose cerrada. En Unity, activá la interacción con `E`. Probá que una puerta abierta deja pasar y que una obstrucción detiene el cierre.

## Controles visuales (render de revisión)

| # | Control | Evidencia |
|---|---|---|
| V1 | A la distancia de juego en primera persona, el asset resiste la comparación con fotos del objeto real: materiales, proporciones y detalle constructivo | `<id>-cerca.png` |
| V2 | La silueta y las proporciones son creíbles en la vista general | `<id>-general.png` |
| V3 | El acabado incluye variación y desgaste acordes al uso (bordes, polvo, suciedad, marcas). Un acabado "de catálogo" perfecto en un objeto urbano de uso diario no pasa | `<id>-cerca.png` |
| V4 | No hay errores visibles: interpenetraciones, piezas flotando, costuras de UV, repetición evidente, sombreado roto | Ambos renders |

## Control en motor

| # | Control | Evidencia |
|---|---|---|
| U1 | Cada prefab importa en URP y HDRP con materiales, clips, LOD y colliders correctos | Informe `validacion-<pipeline>.json`, logs e informe de física cuando aplique |
| U2 | Recorrido jugable en ambos pipelines. Revisar escala, transiciones de LOD, materiales y FPS de cerca. Probar aperturas, pasos, obstrucciones y empuje según el objeto. Perfilar la escena piloto y una manzana representativa | Capturas o video, resultados por pipeline, hardware y métricas de rendimiento |

U1 y U2 son condición para el estado **aprobado** del catálogo. El resultado **Pasa** de calidad se puede registrar con T1–T7 y V1–V4, pero un asset no se aprueba sin U1 y U2.

En URP se usa `Universal Render Pipeline/Lit` con Base Color, Normal, `MetallicSmoothness` y AO separado. En HDRP se usa `HDRP/Lit` con Base Color, Normal y `MaskMap` (R metalicidad, G AO, B máscara de detalle y A suavidad). En ambos, el color base se importa en sRGB y los mapas de datos en lineal. Revisá por separado vidrio, emisión, corte alfa y doble cara. Compará los dos pipelines a exposición e iluminación equivalentes.
