# Validación Unity

Los proyectos URP y HDRP utilizan Unity 6000.6.7f1 y el mismo código fuente en `Shared`. Ejecutar `Preparar.ps1` después de modificar ese código para sincronizarlo en los proyectos. Abrir cada proyecto desde Unity Hub y ejecutar `Ciudad > Importar catálogo y crear escena`. El importador lee `Catalogo/manifest.json` y los modelos y miniaturas locales, genera prefabs, materiales específicos del pipeline y la escena `Assets/City/Generated/EscenaPiloto.unity`.

La escena permite desplazarse con WASD, mirar con el ratón y accionar elementos con E. Escape libera el cursor. El buscador está disponible en `Ciudad > Buscar catálogo`.

Para ejecución en lote, con el proyecto cerrado, usar `Unity.exe -batchmode -quit -projectPath <ruta-del-proyecto> -executeMethod CityCatalog.Editor.CityCatalogTools.ImportCatalog -logFile <ruta-del-registro>`.

Para reimportar una selección, definir `CITY_ASSET_IDS` con los IDs exportados separados por comas. Esto conserva la escena existente y actualiza los prefabs seleccionados. El método `CityCatalog.Editor.CityCatalogTools.ImportAndValidate` reimporta, revisa los prefabs y guarda capturas en una sola ejecución.

`Ciudad > Importar prefabs del catálogo` actualiza los modelos exportados sin rehacer la escena (CLI: `CityCatalog.Editor.CityCatalogTools.ImportPrefabs`). `Ciudad > Buscar catálogo` muestra los prefabs fijos, los empujables con su masa en kg y las fichas que todavía no tienen modelo. Se pueden localizar los prefabs desde la ficha.

Los prefabs tienen colisión desde el LOD principal: cajas por pieza y malla en pasos, arcos y rampas donde hace falta conservar la forma. Los objetos sueltos seleccionados llevan un `Rigidbody` dinámico con gravedad y masa estimada en `CityCatalogPhysics.cs`. Se empujan caminando contra ellos con el jugador de la escena. Las piezas instaladas o pesadas conservan colisión fija. `Ciudad > Validar física del catálogo` comprueba cobertura, colisiones y masas; deja un CSV por pipeline en `Catalogo/registro/evidencias/prefabs-fisica-unity` (CLI: `CityCatalog.Editor.CityCatalogValidation.ValidatePhysics`).

La creación de prefabs y escena no equivale a aprobar el asset. Es necesario comprobar en el editor ambos pipelines, materiales, clips, colisiones y rendimiento. Los proyectos necesitan resolver los paquetes URP/HDRP y una licencia funcional de Unity.

## Escena piloto y controles

La escena piloto es una casa de dos ambientes (dormitorio y comedor) armada con los módulos de 4 m, con la calle delante. La distribución y el motivo de cada pieza están en `Shared/Assets/City/Editor/CityCatalogScene.cs`. Menús disponibles:

- `Ciudad > Crear escena piloto`: rearma la escena sin reimportar.
- `Ciudad > Controlar distribución`: detecta superposiciones, muebles que atraviesan muros o salen de su ambiente, y barridos de puertas invadidos.
- `Ciudad > Probar control de distribución`: provoca fallas a propósito, sin guardar, para comprobar que el control las detecta.
- `Ciudad > Validar prefabs`: LOD, mapas, colisiones, animación y medidas.
- `Ciudad > Capturar vistas de evidencia`: capturas a 1,65 m de altura.
- `Ciudad > Crear sala de exhibición`: todos los prefabs por categoría, a escala real, con cartel de ID, nombre y medidas y un maniquí de 1,80 m por fila (`Assets/City/Generated/SalaExhibicion.unity`).
- `Ciudad > Capturar sala de exhibición`: una captura en motor por asset.
- CLI: `-executeMethod CityCatalog.Editor.CityCatalogShowroom.ImportAndShowroom` hace importación, validación, sala y capturas. Admite `CITY_ASSET_IDS` (IDs separados por coma) y `CITY_EVIDENCIA` (carpeta de evidencia).
- CLI sin reimportar: `-executeMethod CityCatalog.Editor.CityCatalogShowroom.ShowroomOnly` rearma la sala y captura. En HDRP la sala lleva un volumen con cielo degradado (sin cielo, el inoxidable y el cromo reflejan negro).

Los informes se guardan en `Catalogo/registro/evidencias/<carpeta>`. La carpeta se elige con la variable de entorno `CITY_EVIDENCIA`.
