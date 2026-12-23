# Renovación de vehículos por láminas

Las imágenes de `referencias/autos/` son referencias de diseño, no texturas finales ni planos certificados. El sufijo identifica el JPG `Gemini_Generated_Image_<sufijo>.jpg`. Cuando las cotas o las vistas se contradicen, documentar la cota adoptada y contrastarla con vehículos de la misma clase. Usar marcas y libreas ficticias.

| Lámina | Reemplazos, con el ID original | Altas pendientes de asignar |
|---|---|---|
| `kup0mlkup0mlkup0` | [Streetfox S5](evidencias/referencias-city-226/revision/city-226-general.png) (`city-226`, publicado, revisión visual abierta) | — |
| `kup0mlkup0mlkup0 (1)` | — | Sedán Aether (`city-671`, piloto con piezas móviles) |
| `kup0mlkup0mlkup0 (2)` | — | SUV Aeterna (`city-672`, reservado) |
| `kup0mlkup0mlkup0 (3)` | — | Coupé Vulcan (`city-673`, reservado) |
| `r80wskr80wskr80w` | [Pickup rústica](evidencias/referencias-city-227/revision/city-227-general.png) (`city-227`, publicada, revisión visual abierta), furgoneta (`city-373`) | Autoelevador, UTV de carga |
| `6zdcuw6zdcuw6zdc` | Autobomba (`city-279`), ambulancia (`city-280`, piloto) | Pickup de Defensa Civil, UTV de rescate |
| `dm3qhtdm3qhtdm3q` | SUV de patrulla (`city-278`), moto policial (`city-376`), hormigonera (`city-287`) | Pickup policial |
| `v204wrv204wrv204` | Colectivo articulado (`city-276`) | Bus escolar, transfer de aeropuerto (`city-675`, reservado), microauto eléctrico (`city-674`, reservado) |
| `emxe54emxe54emxe` | Taxi híbrido (`city-277`), vagón clásico de pasajeros (`city-313`) | Tren de alta velocidad y tres vagones de carga: plataforma, cerrado y tolva |
| `2iz1722iz1722iz1` | — | Cuatro props visuales estáticos; no incluir sistemas de armas funcionales |

Son 30 diseños: 11 reemplazos y 19 altas. Ni la locomotora diésel `city-314` ni los otros vehículos sin equivalente en las referencias se reemplazan. Varios perfiles de un mismo diseño no producen fichas adicionales. Una referencia con carrocería, función o equipamiento distintos no cuenta como cambio de color.

La pickup rústica `city-227` se publicó en el paso 63. Usá `--id 227` en el generador de previsualización y en los verificadores de FBX y GLB para probarla sin tocar su ficha publicada. El render de revisión incluye [perfil](evidencias/referencias-city-227/revision/city-227-perfil.png), [parrilla](evidencias/referencias-city-227/revision/city-227-parrilla.png) y [caja](evidencias/referencias-city-227/revision/city-227-caja.png).

## Piloto en Blender 5.3

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
$evidence = 'Catalogo/registro/evidencias/vehiculos-referencias'
$preview = "$evidence/piloto"
& $blender -b --factory-startup --python-exit-code 1 --python tools/preview_reference_vehicles.py -- $preview
& $blender -b --factory-startup --python-exit-code 1 --python tools/verify_fbx.py -- --preview-root $preview --id 226 --id 280 --output "$evidence/validacion-blender.json"
python -B tools/test_vehicle_glb.py $preview
python -B tools/prepare_vehicle_preview.py $preview
$env:CITY_REVIEW_MODELS = $preview
& $blender -b --factory-startup --python-exit-code 1 --python tools/render_review.py -- "$evidence/renders" city-226 city-280
Remove-Item Env:CITY_REVIEW_MODELS
```

El piloto no actualiza el manifiesto, los prefabs ni los modelos publicados. Abrí `$preview/visor/index.html` para inspeccionar ambos modelos sin un servidor. Los acabados se definen en `tools/vehicle_finish_specs.py`: cuatro para el compacto y dos para la ambulancia. Blender usa sus variantes de material; el GLB usa `KHR_materials_variants` para mostrar todos los acabados sin duplicar mallas. En Unity, `CityVehicleFinish.SetFinish(id)` cambia exclusivamente los slots de pintura en los tres LOD.

Para U1 de la previsualización, sincronizá `unity/Shared` y ejecutá el importador aislado para cada proyecto. Deja los prefabs experimentales en `Assets/City/Generated/ReferenceVehiclePilot`, sin sobrescribir los de producción. El ensayo comprueba que el material base y cada alternativa se aplican en los tres niveles.

```powershell
$env:CITY_VEHICLE_PREVIEW = (Resolve-Path $preview).Path
$env:CITY_EVIDENCIA = 'vehiculos-referencias'
unity run ./unity/URP -- -nographics -executeMethod CityCatalog.Editor.CityCatalogTools.ImportReferenceVehiclePilot
unity run ./unity/HDRP -- -nographics -executeMethod CityCatalog.Editor.CityCatalogTools.ImportReferenceVehiclePilot
Remove-Item Env:CITY_VEHICLE_PREVIEW, Env:CITY_EVIDENCIA
```

El cierre de cada lote requiere renders cercanos y generales, reimportación FBX, prueba del visor, U1 y U2 por pipeline y registro conforme a [CRITERIOS-AAA.md](CRITERIOS-AAA.md).

La prueba jugable de humo `CityCatalog.Editor.CityVehiclePilotVerification.Run` usa los prefabs ya importados. Ejecutala para cada pipeline con Unity `-batchmode -nographics -executeMethod CityCatalog.Editor.CityVehiclePilotVerification.Run`, sin `-quit`, para que pueda entrar a Play Mode. Comprueba colisión, apertura desde el jugador, cierre y cambio de acabado. No sustituye el recorrido visual ni el perfil de rendimiento de U2.

Después de esa prueba, `CityCatalog.Editor.CityVehiclePilotVerification.Capture` captura los tres LOD por separado con GPU. `CityCatalog.Editor.CityVehiclePilotVerification.Profile` entra en Play Mode (sin `-quit`, ni `-nographics`) y mide 120 cuadros a 1080p con diez vehículos y LOD automático. Su CSV deja un campo vacío si el motor no entrega ese contador.

`CityCatalog.Editor.CityVehiclePilotVerification.VerifyAutomaticLods` compara el LOD que se ve con el forzado a la misma distancia, antes y después de 45 %, 15 % y 2 % de altura de pantalla. Ejecutalo con GPU, después de `Run`, también en ambos pipelines. El CSV incluye una medida relativa de diferencia de imagen; es apoyo para la inspección visual, no un umbral de aprobación.

Para retestar una revisión de ambulancia sin reimportar el compacto, con ese prefab ya en el piloto y el código compartido sincronizado:

```powershell
./unity/Validar-AmbulanciaPiloto.ps1 -Preview "$evidence/ambulancia-v11" -Evidence 'vehiculos-referencias/ambulancia-v11/unity'
```

El comando coteja el SHA-256 del FBX en ambos proyectos y comprueba el informe U1, los dos modos de interacción (portón y luces) y seis muestras del LOD automático por pipeline.

## Sedán Aether `city-671`

`CityAether` controla las cuatro puertas y ruedas, la dirección delantera y las ópticas. La tecla **E** abre o cierra la puerta apuntada. Al apuntar a la carrocería, alterna los faros y la posición trasera. Las puertas interrumpen el cierre mientras haya un obstáculo. Cualquier controlador de juego puede usar el mismo componente.

```csharp
sedan.ToggleDoor(CityAether.Corner.FrontLeft);
sedan.SetWheelRotation(CityAether.Corner.RearRight, 120f);
sedan.SetSteering(18f);
sedan.SetHeadlights(true);
sedan.SetBrakeLights(true);
sedan.SetReverseLights(false);
sedan.SetTurnSignal(CityAether.TurnSignal.Left);
```

Para regenerar el piloto usá `tools/preview_reference_vehicles.py` con `--id 671`. Reimportalo con `CityCatalogTools.ImportReferenceVehiclePilot` y ejecutá `CityCatalog.Editor.CityAetherVerification.Run` en cada pipeline con `-batchmode -force-d3d11 -profiler-enable`. El ensayo entra en Play Mode, por lo que se ejecuta sin `-quit`. Produce capturas, un informe de interacción y 120 muestras de rendimiento con diez autos.
