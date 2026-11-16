# Validación Unity

Para conocer la cobertura real y elegir el siguiente lote, consultá [CONTINUAR.md](../Catalogo/registro/CONTINUAR.md) y el [inventario verificado](../Catalogo/registro/INVENTARIO-VERIFICADO.md).

Los proyectos URP y HDRP utilizan Unity 6000.6.9f1 y el mismo código fuente en `Shared`. Ejecutar `Preparar.ps1` después de modificar ese código para sincronizarlo en los proyectos. Abrir cada proyecto desde Unity Hub y ejecutar `Ciudad > Importar catálogo y crear escena`. El importador lee `Catalogo/manifest.json` y los modelos y miniaturas locales, genera prefabs, materiales específicos del pipeline y la escena `Assets/City/Generated/EscenaPiloto.unity`.

La escena permite desplazarse con WASD, mirar con el ratón y accionar elementos con E. Escape libera el cursor. El buscador está disponible en `Ciudad > Buscar catálogo`.

Para ejecución en lote, con el proyecto cerrado, usar `Unity.exe -batchmode -quit -projectPath <ruta-del-proyecto> -executeMethod CityCatalog.Editor.CityCatalogTools.ImportCatalog -logFile <ruta-del-registro>`.

Para reimportar una selección, definir `CITY_ASSET_IDS` con los IDs exportados separados por comas. Esto conserva la escena existente y actualiza los prefabs seleccionados. El método `CityCatalog.Editor.CityCatalogTools.ImportAndValidate` reimporta, revisa los prefabs y guarda capturas en una sola ejecución.

`Ciudad > Importar prefabs del catálogo` actualiza los modelos exportados sin rehacer la escena (CLI: `CityCatalog.Editor.CityCatalogTools.ImportPrefabs`). `Ciudad > Buscar catálogo` muestra los prefabs fijos, los empujables con su masa en kg y las fichas que todavía no tienen modelo. Se pueden localizar los prefabs desde la ficha.

Los prefabs tienen colisión desde el LOD principal: cajas por pieza y malla en pasos, arcos y rampas donde hace falta conservar la forma. Los objetos sueltos seleccionados llevan un `Rigidbody` dinámico con gravedad y masa estimada en `CityCatalogPhysics.cs`. Se empujan caminando contra ellos con el jugador de la escena. Las piezas instaladas o pesadas conservan colisión fija. `Ciudad > Validar física del catálogo` comprueba cobertura, colisiones y masas; deja un CSV por pipeline en `Catalogo/registro/evidencias/prefabs-fisica-unity` (CLI: `CityCatalog.Editor.CityCatalogValidation.ValidatePhysics`).

El ensayo automatizado de empuje se ejecuta en ambos proyectos con `-batchmode -nographics -executeMethod CityCatalog.Editor.CityPushVerification.Run`. Entra en Play Mode con una escena temporal y comprueba el contacto del jugador, la gravedad y el paso sobre decoración. El ensayo cierra el editor al terminar.

La creación de prefabs y escena no equivale a aprobar el asset. Es necesario comprobar en el editor ambos pipelines, materiales, clips, colisiones y rendimiento. Los proyectos necesitan resolver los paquetes URP/HDRP y una licencia funcional de Unity.

## Escena piloto y controles

Para diseñar una casa con los prefabs importados, abrí **Ciudad → Modo construcción en la escena**. **Ciudad → Constructor de casas** abre el programa, el plano 2D y las opciones para guardar JSON. [Manual del constructor](../Catalogo/registro/CONSTRUCTOR-DE-CASAS.md).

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

## Importar y validar un lote por CLI

Ejecutá desde la raíz. Ajustá el ejecutable y los IDs. Elegí un nombre de evidencia propio del lote para conservar los informes previos.

```powershell
./unity/Preparar.ps1
$unity = 'C:/Program Files/Unity/Hub/Editor/6000.6.9f1/Editor/Unity.exe'
$env:CITY_ASSET_IDS = 'city-200,city-201'
$env:CITY_EVIDENCIA = 'lote-en-revision'
$evidencia = Join-Path (Resolve-Path 'Catalogo/registro/evidencias') $env:CITY_EVIDENCIA
New-Item -ItemType Directory -Force $evidencia | Out-Null
try {
    foreach ($pipeline in 'URP', 'HDRP') {
        $proyecto = (Resolve-Path "unity/$pipeline").Path
        & $unity -batchmode -quit -projectPath $proyecto `
            -executeMethod CityCatalog.Editor.CityCatalogTools.ImportPrefabs `
            -logFile (Join-Path $evidencia "importar-$pipeline.log") | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Falló la importación en $pipeline" }
        & $unity -batchmode -quit -projectPath $proyecto `
            -executeMethod CityCatalog.Editor.CityCatalogValidation.Validate `
            -logFile (Join-Path $evidencia "validar-$pipeline.log") | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Falló la validación en $pipeline" }
    }
} finally {
    Remove-Item Env:CITY_ASSET_IDS, Env:CITY_EVIDENCIA -ErrorAction SilentlyContinue
}
```

La validación técnica examina todos los prefabs presentes en cada proyecto. Verificá que el informe incluye los IDs del lote y revisá `conProblemas`, incluso si Unity termina con código 0. Para U2, abrí cada proyecto, entrá a Play Mode y registrá lo que probaste, incluido el comportamiento de las colisiones, las interacciones y los cambios de LOD. Usá [CRITERIOS-AAA.md](../Catalogo/registro/CRITERIOS-AAA.md) para decidir el cierre.

Si se interrumpe una importación, registrá el último ID y verificá qué prefabs llegaron a guardarse. Revisá el espacio disponible, la licencia, los errores del log y si hay otro editor abierto antes de reintentar. Limitá el reintento a los IDs afectados. Para importar todo mientras haya previsualizaciones en disco, armá `CITY_ASSET_IDS` a partir de los FBX registrados en el manifiesto.

### Recorrido de vegetación

Con el proyecto cerrado, usá `-batchmode -force-d3d11 -profiler-enable
-executeMethod CityCatalog.Editor.CityVegetationVerification.Run`
con GPU disponible. El verificador entra en Play Mode y cierra el editor al terminar. Admite
`CITY_ASSET_IDS` para limitar la selección y `CITY_EVIDENCIA` para elegir la carpeta. Sin selección
importa el lote 571–594.

El recorrido comprueba las colisiones de maceta y tronco con la cápsula del jugador, registra los
umbrales de LOD y captura los ejemplares desde la cámara FPS. El perfil registra 90 fotogramas
a 1920 × 1080 después de 150 fotogramas de calentamiento, con cuatro copias de cada modelo
y una cuadra de referencia. Revisá los PNG y los CSV de cada pipeline.

Para repetir solo la medición con la escena ya generada, usá `-batchmode
-executeMethod CityCatalog.Editor.CityVegetationVerification.Profile`. El CSV separa
el tiempo de GPU de fotograma del tiempo de GPU de cámara cuando Unity ofrece ambas
métricas.
