# Ciudad FPS

Biblioteca de objetos 3D para construir y recorrer una ciudad contemporánea en primera persona. Incluye arquitectura modular, mobiliario, vegetación, vehículos y elementos de ambientación. Los modelos se producen en Blender a escala real (1 unidad = 1 metro), con materiales PBR y tres niveles de detalle (LOD0–LOD2). El proyecto incluye un catálogo web y flujos de importación para Unity URP y HDRP.

Ciudad FPS se desarrolló con asistencia de inteligencia artificial usando **Claude (Anthropic), Codex (OpenAI) y Gemini (Google)**. Gemini también se usó para generar láminas de referencia para el diseño de vehículos. [Referencias de vehículos](Catalogo/registro/VEHICULOS-REFERENCIAS.md)

**[Ver el catálogo completo con imágenes](Catalogo/CATALOGO.md)**: todos los assets por categoría, con miniatura, medidas y estado, sin instalar nada.

## Contenido en una vista

Al 17 de diciembre de 2026 el manifiesto registra **670 assets** (`city-001` a `city-670`, sin huecos), **46 interactivos** y **263 carpetas de material** en `Catalogo/textures/`. Los conteos por categoría salen de `Catalogo/manifest.json`; si el catálogo crece, esa es la fuente a reconsultar.

| Categoría | Cantidad |
| --- | ---: |
| Parque | 110 |
| Ciudad | 108 |
| Casa | 92 |
| Edificio | 80 |
| Barrio | 80 |
| Avenida | 80 |
| Comercio | 23 |
| Arquitectura modular | 21 |
| Náutica y costa | 16 |
| Interiores públicos | 15 |
| Mobiliario urbano | 15 |
| Puertas, Ventanas y Ventanales | 10 c/u |

Cada asset publicado ocupa `Catalogo/assets/city-###/` y puede incluir:

| Archivo | Qué es | ¿Se versiona? |
| --- | --- | --- |
| `model.blend` | Escena editable de Blender (fuente) | Sí, con Git LFS |
| `model.fbx` | Modelo de juego con LOD0, LOD1 y LOD2 | Sí, con Git LFS |
| `thumbnail.png` | Miniatura para el catálogo | Sí |
| `web.glb` | Modelo para el visor web (`<model-viewer>`) | No: se regenera con `tools/export_web.py` |

Las texturas procesadas viven en `Catalogo/textures/<material>/` (también con Git LFS). Por eso un clon correcto necesita Git LFS: sin él, los `.blend`, `.fbx` y PNG son archivos puntero de pocos bytes en vez del binario real.

```powershell
git lfs install
git clone <url-del-repositorio>
git lfs pull
```

## Requisitos

| Herramienta | Para qué | Versión de referencia |
| --- | --- | --- |
| Python | Catálogo web, descargas y exportación de paquetes (`ver-catalogo.cmd` exige 3.9+) | 3.9 o superior |
| Blender | Reconstruir modelos, biblioteca PBR y GLB web | 5.2 (registrada en el [flujo de assets](Catalogo/registro/FLUJO-DE-ASSETS.md); validaciones recientes también corrieron en 5.3) |
| Unity | Importar prefabs en URP/HDRP y recorrer la escena piloto | `6000.6.9f1` |
| Git LFS | Bajar `.blend`, `.fbx` y texturas PNG versionados | Cualquiera reciente |

## Primeros pasos

1. **Explorá el catálogo.** Abrí `Catalogo/index.html` para navegar las fichas. **Ver en 3D** abre el GLB indicado en el campo `web` cuando está disponible localmente.
2. **Registrá una revisión.** En Windows, ejecutá `ver-catalogo.cmd`, abrí **Editar revisión** en la ficha y guardá en `manifest.json`. El servidor levanta solo en loopback (127.0.0.1). El formulario permite marcar **Requiere revisión** y registrar las decisiones de AAA y Realismo.
3. **Probá los prefabs.** Abrí el proyecto URP o HDRP en Unity y ejecutá **Ciudad > Importar catálogo y crear escena**. Para actualizar prefabs conservando la escena, usá **Ciudad > Importar prefabs del catálogo**. [Guía de Unity](unity/README.md)

El [manifiesto](Catalogo/manifest.json) conserva los IDs `city-###`, las rutas y las revisiones. `quality` guarda el dictamen técnico y `approvals` y `humanReview` registran las decisiones manuales. Si editás el manifiesto a mano, ejecutá `python tools/prepare_catalog.py` para actualizar la vista local.

## Cómo usar los assets

### En Unity (vía recomendada)

La forma más completa es exportar el paquete del pipeline que uses (ver [Usar la biblioteca en otro proyecto de Unity](#usar-la-biblioteca-en-otro-proyecto-de-unity)) e instalarlo desde **Window > Package Manager > Add package from disk**. El paquete trae prefabs con materiales PBR ya separados por pipeline, colisiones, LOD y scripts de interacción.

En la escena piloto de este repo, los controles son WASD para desplazarse, ratón para mirar y **E** para accionar elementos (abrir/cerrar, encender/apagar); Escape libera el cursor. Los menús **Ciudad > …** permiten reimportar, validar prefabs, capturar evidencia, crear la sala de exhibición y abrir el constructor de casas. [Guía completa de Unity](unity/README.md) · [Manual del constructor de casas](Catalogo/registro/CONSTRUCTOR-DE-CASAS.md)

### Fuera de Unity (FBX + texturas sueltas)

Cada `model.fbx` trae los tres LOD juntos, con mallas nombradas `_LOD0`, `_LOD1` y `_LOD2`, pivote y jerarquía de piezas móviles conservados entre niveles. La escala es real: 1 unidad = 1 metro, así que podés medir contra un maniquí de 1,80 m o contra las `dimensions` de la ficha.

Los FBX no traen las imágenes embebidas: las texturas se resuelven por material. En `manifest.json`, cada asset lista sus materiales en `materialProfiles` con el `slug` de la carpeta en `Catalogo/textures/<slug>/`, y cada carpeta trae los mapas listos para conectar:

| Archivo en la carpeta del material | Uso |
| --- | --- |
| `<slug>_BaseColor.png` | Color base (sRGB) |
| `<slug>_Normal.png` | Normal en espacio tangente (OpenGL) |
| `<slug>_Roughness.png` / `<slug>_Metallic.png` | Rugosidad y metalicidad separadas |
| `<slug>_AO.png` | Oclusión ambiental |
| `<slug>_MaskMap.png` | Empaquetado HDRP (R metal, G AO, B detalle, A suavidad) |
| `<slug>_MetallicSmoothness.png` | Empaquetado URP (metal y suavidad) |

Si tu motor no usa esos empaquetados, conectá los mapas separados y descartá `MaskMap`/`MetallicSmoothness`.

### Assets interactivos

46 fichas tienen `interactive: true` (puertas, ventanas, cajones, equipos, vehículos). En Unity, los prefabs con piezas móviles incluyen `CityInteraction` ([código](unity/Shared/Assets/City/Runtime/CityInteraction.cs)): llamá su método público `Toggle()` desde tu propio script para abrir/cerrar, invertir el sentido en cualquier momento y sin buscar objetos en la escena. El componente también evita cerrar sobre el jugador. En la escena piloto, `CityPlayer` conecta esa misma tecla **E**. Los vehículos suman scripts propios para cambiar acabados de pintura y luces (`CityVehicleFinish`, `CityVehicleLights` en `unity/Shared/Assets/City/Runtime/`).

### En la web

El catálogo (`Catalogo/index.html`) muestra cada ficha con miniatura, medidas, materiales, triángulos por LOD y, si el GLB local existe, **Ver en 3D**. Los `web.glb` no se versionan: se generan con `tools/export_web.py` (en Blender) y se sirven desde el servidor local de `ver-catalogo.cmd`.

## Estructura del repositorio

| Ruta | Qué contiene |
| --- | --- |
| `Catalogo/manifest.json` | Fuente de verdad: IDs `city-###`, rutas a `.blend`/`.fbx`/`.glb`/miniatura, materiales, medidas, LOD, calidad y aprobaciones |
| `Catalogo/assets/city-###/` | `model.blend`, `model.fbx`, `thumbnail.png` (y `web.glb` local) de cada asset |
| `Catalogo/textures/<material>/` | Mapas PBR procesados por material (263 carpetas) |
| `Catalogo/registro/` | Procedencia de texturas, flujo de producción, criterios AAA, evidencias y registro de trabajo |
| `tools/` | Generadores en Blender/Python, descargadores de fuentes CC0, exportadores y tests |
| `unity/Shared/Assets/City/` | Código compartido: `Editor/` (importador y validadores) y `Runtime/` (jugador e interacciones) |
| `unity/URP/` y `unity/HDRP/` | Proyectos Unity con el pipeline ya configurado; consumen el código de `Shared` |
| `referencias/` | Láminas de diseño de vehículos: referencia de trabajo, no texturas finales |
| `descargas/` | Originales descargados de las fuentes CC0 (local, no versionado) |

Campos del manifiesto que conviene conocer antes de reutilizar un asset: `dimensions` (en metros), `materials`/`materialProfiles` (materiales y sus rutas de textura), `triangleCountByLod`, `interactive` y `modelSource` (origen fotoescaneado, cuando aplica). Ojo: `status: exportado` significa que el modelo existe; no implica aprobación. El dictamen real está en `quality`, `approvals` y `humanReview`, y por objeto también en [ESTADO.md](Catalogo/ESTADO.md).

## Origen de los modelos

Hay tres orígenes, y se pueden distinguir ficha por ficha:

| Origen | Alcance | Cómo verificarlo |
| --- | --- | --- |
| **Producción propia procedural en Blender** | La mayoría del catálogo (621 fichas sin `modelSource`): arquitectura, mobiliario, vehículos, vegetación, ambientación y náutica, generados por los scripts de familia en `tools/` (p. ej. `catalog.py`, `architecture.py`, `building.py`, `vehicle_finish_specs.py`) y ensamblados sobre la biblioteca PBR común. La fuente editable queda en `model.blend`. | Ausencia de `modelSource` en el manifiesto; generador citado en [PRODUCCION.md](Catalogo/registro/PRODUCCION.md) |
| **Fotoescaneos de Poly Haven convertidos** | 49 fichas declaran `modelSource` con la URL de Poly Haven: espejo `ornate_mirror_01` (`city-011`), ventilador `ceiling_fan` (`city-023`), jacarandá `jacaranda_tree` (`city-193`), postes `modular_electricity_poles`, barrera `concrete_road_barrier`, muelle `modular_wooden_pier`, entre otros. Son modelos a escala real con mapas fotográficos 2K (props) o 4K (módulos y piezas grandes), convertidos al estándar del proyecto (LOD0–LOD2, mapas desempaquetados) por [polyhaven_assets.py](tools/polyhaven_assets.py). | Campo `modelSource: "Poly Haven CC0: https://polyhaven.com/a/<id>"` en la ficha |
| **Láminas de referencia generadas con Gemini** | Solo referencia de diseño para los vehículos (`referencias/autos/`): no son texturas finales ni planos certificados. Los modelos finales se construyen en Blender con marcas y libreas ficticias. | [VEHICULOS-REFERENCIAS.md](Catalogo/registro/VEHICULOS-REFERENCIAS.md) |

Los originales descargados de Poly Haven se guardan localmente en `descargas/polyhaven/` (con MD5 oficial y SHA-256 registrados por [download_models.py](tools/download_models.py)) y no se versionan; lo que se publica es la conversión, ya integrada al manifiesto y a las texturas del proyecto.

## Origen de las texturas

| Fuente | Uso en el proyecto | Licencia |
| --- | --- | --- |
| ambientCG | Mapas PBR de la biblioteca común, variantes de materiales, hojas y capas de desgaste. | [CC0 1.0](https://docs.ambientcg.com/license/) |
| Poly Haven | Texturas de vegetación y ambientación, además de mapas procedentes de modelos fotoescaneados. | [CC0 1.0](https://polyhaven.com/license) |
| Producción propia | Atlas de señalética, paneles e impresos, grafitis y mapas procedurales de vegetación o polvo. Algunos atlas combinan gráfica propia con mapas CC0 o renders del catálogo. | [CC0 1.0](LICENSE) |

El **[índice de procedencia por material](Catalogo/registro/TEXTURAS.md)** identifica la fuente original o el generador de cada carpeta. Las descargas originales se guardan localmente en `descargas/` y los mapas procesados en `Catalogo/textures/<material>/`. La biblioteca prepara color base, normal OpenGL, rugosidad, metalicidad y oclusión, además de `MaskMap` para HDRP y `MetallicSmoothness` para URP. [Biblioteca PBR](tools/pbr.py)

### ambientCG (materiales base y capas de desgaste)

[download_textures.py](tools/download_textures.py) descarga una selección fija de assets de ambientCG en 2K/4K (ZIP JPG), verifica SHA-256 y extrae solo las imágenes a `descargas/ambientcg/<ID>/`. Ejemplos: `Wood049`/`Wood062` (maderas), `Concrete034`/`Concrete049` (hormigones), `Asphalt033`, `Bricks051`/`Bricks097` (ladrillos), `Metal009`/`Metal034`/`Metal037` (metales), `Fabric066`/`Fabric034`/`Fabric086` (telas) y `LeafSet022`/`LeafSet024` (hojas). Dos capas transversales se superponen sobre muchas variantes: `SurfaceImperfections015` (suciedad y erosión) y `Scratches003` (rayones). Cada evidencia JSON registra URL, página, licencia, bytes y SHA-256.

### Poly Haven (fotoescaneos y vegetación)

De Poly Haven vienen dos cosas: los mapas de los modelos fotoescaneados (color, normal OpenGL y el mapa `arm` desempaquetado en rugosidad/metal/AO, carpetas `ph_…`) y texturas sueltas de ambientación y vegetación (`env_…`: `brown_mud_leaves_01`, `concrete_moss`, `forest_leaves_03`, etc., más plantas como `flower_gazania` y `potted_plant_04`). El detalle carpeta por carpeta está en [TEXTURAS.md](Catalogo/registro/TEXTURAS.md).

### Producción propia (procedural y compuestos)

- **Atlas gráficos** generados por script: señalética vial e informativa ([signs_atlas.py](tools/signs_atlas.py)), paneles de electrodomésticos ([appliance_atlas.py](tools/appliance_atlas.py)), impresos de quiosco y ambientación ([print_atlas.py](tools/print_atlas.py), `environment_prints.ps1`), suciedad de fachadas ([grime_atlas.py](tools/grime_atlas.py)) y grafitis con erosión CC0.
- **Mapas procedurales**: polvo de zócalo de vehículos ([vehicle_dirt.py](tools/vehicle_dirt.py)) y cortezas/follajes de vegetación ([vegetation_materials.py](tools/vegetation_materials.py)).
- **Compuestos**: algunos atlas combinan gráfica propia con mapas CC0 (p. ej. erosión `SurfaceImperfections015` sobre `Bricks097`) o con renders del propio catálogo (miniaturas reutilizadas como tapa de revista/diario).

La cartelería y los impresos usan tipografías del sistema (Arial, Segoe UI Symbol, Segoe Script, Georgia) horneadas en la imagen. Los archivos de fuente **no** se incluyen en el repo y conservan sus propios términos; lo que se distribuye es la imagen ya renderizada.

## Reconstruir en Blender

Los objetos exportados pueden incluir la fuente editable, un FBX con los tres LOD, una miniatura y un GLB para el visor. Usá `blender` desde la terminal o reemplazalo por la ruta al ejecutable. Este ejemplo reconstruye `city-481` desde la raíz del repositorio.

```powershell
python -I tools/download_textures.py descargas/ambientcg Catalogo/registro/evidencias/paso-04-descargas/descargas-ambientcg.json
python -I tools/download_models.py descargas/polyhaven Catalogo/registro/evidencias/paso-04-descargas/descargas-polyhaven.json
blender -b --factory-startup --python-exit-code 1 --python tools/build_library.py -- Catalogo/registro/evidencias/paso-05-biblioteca/biblioteca.json
blender -b --factory-startup --python-exit-code 1 --python tools/catalog.py -- --id 481 --force
blender -b --factory-startup --python-exit-code 1 --python tools/export_web.py -- --id 481
```

Usá `--pilot --force` en el comando de `catalog.py` para reconstruir el piloto. Cada reconstrucción deja el dictamen técnico del objeto pendiente de revisión. Ejecutá `tools/profile_materials.py` y `tools/verify_fbx.py` desde Blender para medir materiales y comprobar los FBX. `tools/render_review.py` genera una vista general y un primer plano para inspección. [Fuentes y pasos por familia](Catalogo/registro/PRODUCCION.md)

Las dos primeras descargas necesitan conexión a internet la primera vez; los ZIP originales quedan en `descargas/` y no se vuelven a bajar si ya están. Los `web.glb` tampoco se versionan: si clonaste recién, generálo con `export_web.py` para usar **Ver en 3D**.

## Usar la biblioteca en otro proyecto de Unity

- **URP** · Ejecutá `crear-paquete-urp.cmd [versión]` para generar `dist/upm/com.objetos3d.ciudad.urp`.
- **HDRP** · Ejecutá `python tools/export_unity_package.py HDRP` para generar `dist/upm/com.objetos3d.ciudad.hdrp`.

En el proyecto de destino, abrí **Window > Package Manager > + > Add package from disk** y seleccioná el `package.json` generado. El paquete incluye prefabs, materiales PBR, la ventana **Ciudad > Biblioteca de objetos**, el constructor de casas y la sala de exhibición como muestra. Instalalo en un proyecto distinto de `unity/URP` y `unity/HDRP` para evitar GUID duplicados con `Assets/City/Generated`.

Regenerá el paquete después de reimportar los prefabs. Para publicar una versión nueva, actualizá la versión y el CHANGELOG en [el exportador](tools/export_unity_package.py).

## Producción y validación

- Retomá el trabajo con la [guía de traspaso](Catalogo/registro/CONTINUAR.md), consultá la [cobertura verificada](Catalogo/registro/INVENTARIO-VERIFICADO.md) y buscá el [estado por objeto](Catalogo/ESTADO.md).
- Aplicá el [flujo de producción](Catalogo/registro/FLUJO-DE-ASSETS.md) y los [criterios AAA](Catalogo/registro/CRITERIOS-AAA.md). La validación de un objeto requiere U1 y U2 en ambos pipelines, URP y HDRP. [Guía de Unity](unity/README.md)
- Consultá los resultados de revisión, las capturas y los informes técnicos en el [registro de producción](Catalogo/registro/REGISTRO.md).

En corto, un asset solo se aprueba si cumple los [criterios AAA](Catalogo/registro/CRITERIOS-AAA.md): PBR completo (color calibrado, normal, rugosidad, metalicidad y AO) con densidad de texel ≥ 1024 px/m, superficies principales ≥ 2048 px (props) o ≥ 4096 px (módulos arquitectónicos y piezas protagonistas), escala real verificada tras reimportar el FBX (±2,5 cm), biseles y LOD0–LOD2 obligatorios, controles visuales contra fotos del objeto real y recorrido jugable (U2) en URP **y** en HDRP. Que un prefab importe (U1) no alcanza para aprobarlo. Los tests del servidor del catálogo corren con `python -B tools/test_serve_catalog.py`.

## Preguntas frecuentes

**¿Necesito atribuir las fuentes al usar los assets?**
No. La licencia del proyecto y las fuentes de texturas/modelos son CC0 (ver abajo). Si querés dejar constancia, este texto alcanza:

```text
Ciudad FPS (Objetos3D), bajo CC0 1.0.
Modelos y texturas derivados de ambientCG y Poly Haven (CC0),
con producción procedural propia en Blender.
```

**¿Puedo usarlo en un proyecto comercial?**
Sí. CC0 permite copiar, modificar y redistribuir incluso con fines comerciales, sin pedir permiso. Los componentes de terceros conservan su licencia (ver la sección siguiente): si redistribuís el visor web, mantené el aviso de `<model-viewer>`; si redistribuís paquetes de Unity, regite además por los términos de Unity y de cada pipeline.

**Cloné el repo y los FBX pesan casi nada. ¿Qué pasó?**
Faltan los binarios de Git LFS. Instalá Git LFS y corré `git lfs pull`. Pasa lo mismo con `model.blend` y los PNG de `Catalogo/textures/`.

**Cargué un FBX en otro motor y se ve sin texturas. ¿Cómo las conecto?**
Buscá el asset en `manifest.json`: `materialProfiles` indica la carpeta de cada material en `Catalogo/textures/<slug>/`. Conectá BaseColor, Normal, Roughness, Metallic y AO; `MaskMap` y `MetallicSmoothness` son atajos ya empaquetados para HDRP y URP respectivamente.

**¿Por qué `Ver en 3D` no abre ningún modelo?**
El GLB (`web.glb`) no se versiona. Generálo con `blender -b --factory-startup --python-exit-code 1 --python tools/export_web.py -- --id <n>` y volvé a abrir el catálogo.

**¿Un asset con estado «exportado» está aprobado?**
No necesariamente. «Exportado» indica que existe el modelo; la aprobación vive en `quality`, `approvals` y `humanReview` de cada ficha (y en [ESTADO.md](Catalogo/ESTADO.md)). Antes de depender de un asset para un proyecto, revisá esos campos.

**¿Puedo afirmar que un vehículo o cartel representa una marca real?**
No. Las marcas son ficticias a propósito y CC0 no concede derechos de marca ni de patente (LICENSE §4).

## Licencia

El código, la documentación y los recursos originales de Ciudad FPS se dedican al dominio público bajo **CC0 1.0 Universal** ([texto legal](LICENSE) · [resumen de Creative Commons](https://creativecommons.org/publicdomain/zero/1.0/deed.es)), en la medida permitida por la ley. Podés copiarlos, modificarlos y redistribuirlos —incluso sin cambios y con fines comerciales— sin atribución obligatoria ni permiso previo. La atribución es bienvenida, pero no es un requisito.

CC0 se ofrece **sin garantías** («tal cual»), y no transfiere derechos de marca o patente: las marcas y libreas del proyecto son ficticias.

### Qué no cubre esta dedicación (licencias de terceros)

Los recursos de terceros conservan sus propios términos:

| Componente | Licencia | Nota |
| --- | --- | --- |
| Texturas de ambientCG | CC0 1.0 ([licencia](https://docs.ambientcg.com/license/)) | Mapas y capas de desgaste de la biblioteca |
| Modelos y texturas de Poly Haven | CC0 1.0 ([licencia](https://polyhaven.com/license)) | Fotoescaneos convertidos y texturas sueltas |
| Visor web `<model-viewer>` (`Catalogo/vendor/`) | Apache 2.0, BSD de 3 cláusulas y MIT según el archivo | Avisos en [model-viewer-LICENSE.txt](Catalogo/vendor/model-viewer-LICENSE.txt) y en los comentarios de `model-viewer.min.js`; conserválos si redistribuís el catálogo web |
| Tipografías del sistema (Arial, Segoe UI Symbol, Segoe Script, Georgia) | Términos propios de cada fuente | Los archivos de fuente no se incluyen: solo las imágenes ya renderizadas |
| Unity, URP y HDRP | Términos de Unity Technologies | Los paquetes del motor no se relicencian bajo CC0 |
| Láminas de referencia de vehículos (`referencias/autos/`) | Referencia de diseño interna | No son assets finales; los modelos publicados son producción del proyecto |

La procedencia completa, carpeta por carpeta, está en [TEXTURAS.md](Catalogo/registro/TEXTURAS.md). Si redistribuís assets sueltos fuera del paquete de Unity, conviene viajar con ese archivo (o con el fragmento del manifiesto del asset) para poder rastrear el origen de cada textura.
