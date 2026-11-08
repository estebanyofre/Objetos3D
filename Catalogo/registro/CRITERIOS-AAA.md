# Criterios de revisión AAA

Lista de control derivada de `prompt.md`. Un asset recibe **Pasa** solo si cumple todos los puntos marcados como obligatorios. Si falla alguno, recibe **No pasa**, con el motivo. Cada revisión registra fecha, tipo (técnica, visual o en motor) y evidencia.

## Controles técnicos (medibles)

| # | Control | Umbral | Fuente del dato |
|---|---|---|---|
| T1 | Todos los materiales visibles usan texturas PBR fotoescaneadas, salvo vidrio y emisivos físicos | 100 % | `materialProfiles` del manifiesto |
| T2 | Densidad de texel | ≥ 1.024 px/m | `texelDensity` del perfil (resolución / medida real de la muestra) |
| T3 | Resolución de las superficies principales | ≥ 2048 en props; ≥ 4096 en módulos arquitectónicos | `resolution` del perfil |
| T4 | Valores PBR plausibles: no metales con luminancia sRGB 30–240; metales con color base 180–250 | Excepciones justificadas en el registro | `biblioteca.json` |
| T5 | Escala real: medidas del objeto real que representa, verificadas tras reimportar el FBX | Tolerancia de ±2,5 cm | `validacion-blender.json` y medidas de referencia |
| T6 | Geometría con biseles reales, normales ponderadas, UV sin estiramiento visible y LOD1/LOD2 | Obligatorio | Escena `.blend`, triángulos por LOD |
| T7 | Animaciones e interacciones funcionando tras reimportar | Obligatorio en los assets interactivos | `validacion-blender.json` (`animatedNodes` > 0) |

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
| U1 | El prefab importa sin errores en URP y HDRP, con los mapas asignados | Logs de importación de Unity |
| U2 | Recorrido en primera persona en ambos pipelines y revisión visual en el editor | Capturas del editor (requieren una sesión interactiva de Unity) |

U1 y U2 son condición para el estado **aprobado** del catálogo. El resultado **Pasa** de calidad se puede registrar con T1–T7 y V1–V4, pero un asset no se aprueba sin U1 y U2.
