# Constructor de casas jugables

El constructor arma viviendas para Ciudad FPS a partir de un plano editable y de los objetos del catálogo. Se usa en el editor de Unity y guarda un prefab y una escena de recorrido por cada generación.

## Preparación

1. Desde la raíz del repositorio, ejecutá `./unity/Preparar.ps1` para sincronizar el código y la plantilla de recorrido.
2. Abrí el proyecto URP o HDRP con Unity 6000.6.9f1 y ejecutá **Ciudad → Importar prefabs del catálogo** si faltan objetos o materiales.
3. Abrí **Ciudad → Modo construcción en la escena** para editar con ratón y teclado en la Scene view. Abrí **Ciudad → Constructor de casas** para definir el programa, revisar el plano 2D o cargar y guardar JSON. Ambas vistas comparten el borrador y la misma especificación JSON se puede usar en los dos pipelines.

## Editar una casa existente

Con su escena `Recorrido.unity` abierta, seleccioná la casa y activá **Ciudad → Modo construcción en la escena**. Si preferís la ventana, abrí **Ciudad → Constructor de casas** y pulsá **Editar plano del recorrido abierto**. Ahí también podés revisar el borrador y pulsar **Generar casa** para guardar otra entrega.

Si tenés un plano guardado por separado, podés cargarlo con **Abrir JSON**. Los dos ejemplos también están disponibles como [CasaPlana.json](evidencias/constructor-de-casas/URP/CasaPlana.json) y [CasaAlta.json](evidencias/constructor-de-casas/URP/CasaAlta.json).

## Modo construcción en la escena

El modo construcción funciona como el de los Sims. Se edita la casa directamente en la Scene view, en modo Edit y sin entrar en Play.

1. Activalo con **Ciudad → Modo construcción en la escena**, con **Construir en la escena** de la ventana del constructor o desde la herramienta **Construcción de casa** de la barra de herramientas de la Scene view.
2. Si seleccionás una casa publicada (`Casa.prefab` de `Assets/City/Generated/Casas`), se edita con su `Plano.json`. Si no hay ninguna seleccionada, se busca la primera instancia en la raíz de la escena activa. La casa publicada se oculta mientras dura la edición y en su lugar aparece una casa en vivo que no se guarda en la escena. Si la escena no tiene casa, se edita el borrador del constructor desde el origen.
3. El panel **Construcción de casa** de la Scene view reúne las herramientas. Se eligen con las teclas 1 a 9 o con las mismas letras que en el modo construcción de los Sims 4 (P, B, H, K, R, M e I). La E sigue girando la cámara, así que el cuentagotas usa la I:
   - **Ambiente (P):** arrastrá sobre el terreno para construir un ambiente del tipo elegido. Los ambientes del programa que todavía no ubicaste aparecen como botones. Elegí uno y hacé clic para colocarlo con sus medidas. Un clic sobre un ambiente existente lo elige, y arrastrar su piso lo mueve con sus muebles. Ctrl+Mayús+clic lo demuele.
   - **Flechas del ambiente:** el ambiente elegido, o el que acabás de construir, muestra una flecha doble en cada lado. Arrastrala para empujar o tirar ese muro de a 4 m. Si el muro es compartido, el ambiente vecino lo sigue y cambia de tamaño. Con Ctrl, solo cambia el ambiente elegido. `,` y `.` lo giran 90° sobre su centro con sus muebles, aberturas y pintura. El panel muestra las medidas y la superficie, y permite cambiar el uso (por ejemplo, de Living a Dormitorio).
   - **Muro (B):** arrastrá entre dos esquinas de la grilla. El muro divide en dos los ambientes que cruza de lado a lado. Con Ctrl, el trazo se ve en rojo y quita los muros interiores de esa línea.
   - **Aberturas (3):** elegí una pieza de la paleta y pasá el cursor por un muro para ver el hueco. Hacé clic para colocarla. `,` o `.` invierten la apertura de una puerta, y `[` y `]` suben o bajan una ventana de a 25 cm.
   - **Escalera (4):** hacé clic en la celda de arranque. `,` o `.` cambian el sentido.
   - **Mano (H):** arrastrá muebles, aberturas, ambientes o la escalera. `,` y `.` giran lo elegido 90° (un mueble con Mayús, 45°), Supr lo quita y Ctrl lo mueve fuera de la grilla de 25 cm. Un ambiente elegido con la mano también muestra sus flechas.
   - **Mazo (K):** un clic demuele muebles, aberturas, ambientes o la escalera. Sobre un muro interior, une los dos ambientes si juntos forman un rectángulo.
   - **Pintura (R):** elegí **Pisos** o **Paredes** y un material. Un clic pinta el piso del ambiente o la cara seleccionada del muro. Si arrastrás, pintás varias caras o pisos y se deshacen en un solo paso. Mayús+clic pinta todos los pisos del nivel o todas las paredes interiores del ambiente. Ctrl+clic toma el material.
   - **Muebles (M):** elegí una categoría y una pieza del catálogo. La pieza sigue al cursor en verde si entra y en rojo si choca con un muro, otro mueble o queda fuera de un ambiente. Las piezas chicas se apoyan sobre mesadas y mesas, y las de pared se cuelgan de la cara del muro que mira la cámara.
   - **Cuentagotas (I):** un clic copia lo que está bajo el cursor y activa la herramienta correspondiente: un mueble con su giro, una abertura con su altura y su sentido, la pintura de una cara de muro o el material de un piso.
4. Para mover la cámara, usá WASD; para girarla, Q y E, y para acercarla o alejarla, Z y X. T alterna la vista cenital y G muestra u oculta la grilla. RePág y AvPág cambian de planta. Inicio alterna entre muros **Altos**, **Recortados** (se bajan los que tapan la vista) y **Bajos**. Con **Techo** se muestra la cubierta. Mientras la herramienta está activa, estas teclas reemplazan a los atajos de Unity.
5. Ctrl+Z deshace cambios del plano, y la ventana del constructor ve el mismo borrador. **Publicar casa** se habilita cuando no quedan pendientes. Genera una entrega nueva y conserva la posición y rotación al reemplazar la instancia en una escena de trabajo. Si estabas en un `Recorrido.unity` anterior, se ofrece abrir el nuevo. **Salir** o elegir otra herramienta vuelve a mostrar la casa publicada.

Mientras se resuelve la recuperación de borradores, usá **Guardar JSON** antes de salir del modo o entrar en Play. Si al seleccionar una casa aparece un aviso de que no se pudo leer su plano, cargá el JSON correspondiente antes de publicar.

## Dibujar y generar

### Construcción 3D

1. Elegí **Ambientes**. Seleccioná uno existente o pulsá **Añadir ambiente**. Arrastrá sobre la grilla para dibujarlo en módulos de 4 m. Un clic lo mueve con sus medidas actuales. Podés alternar entre planta baja y alta cuando el programa tiene dos pisos.
2. Abrí **Aberturas**, elegí una categoría y una pieza de la paleta. Pasá el cursor sobre el muro para ver el marco y el hueco antes de confirmar. Las posiciones y la altura de ventanas se ajustan en pasos de 25 cm. Usá **Invertir apertura** para cambiar hacia dónde abre una puerta.
3. Usá **Seleccionar marco** para mover, reemplazar o quitar una abertura. Los ventanales anchos pueden atravesar juntas entre módulos continuos del mismo muro. El editor señala los cruces y los marcos que invaden una esquina.
4. Girá la vista con el botón derecho, acercá con la rueda o elegí **Cenital**. La vista se actualiza al editar. **Generar casa** guarda el prefab, el recorrido y el plano.

La paleta incluye las puertas abatibles, ventanas y ventanales del catálogo y el portón levadizo. Las puertas de granero y embutidas requieren un riel o una cavidad específicos y quedan fuera de esta paleta.

### Programa y plano 2D

1. Indicá el frente, el estilo, el número de pisos y el ancho y fondo disponibles. Cada celda mide 4 × 4 m. Los campos de medidas se redondean al múltiplo de 4 m más cercano. El editor admite grillas de hasta 16 × 16 celdas y hasta 32 ambientes.
2. Ingresá cuántos dormitorios, baños, cocinas, comedores, livings y cocheras querés. Elegí un ambiente para ajustar su medida y nivel. La cochera ocupa 4 × 8 m en planta baja y orienta el lado angosto hacia el frente.
3. Usá **Proponer planta** para obtener una distribución con entrada, puertas interiores y ventanas sugeridas. También podés empezar con **Dibujar desde cero**. En modo **Ambientes**, seleccioná un ambiente y hacé clic en su esquina suroeste para ubicarlo o moverlo. En **Aberturas**, hacé clic en el centro de un muro y elegí su abertura. Los puntos amarillos marcan los muros exteriores de planta baja con acceso libre, donde podés elegir **Entrada principal**. Si ya había una entrada, la nueva toma su lugar. **Completar aberturas** conserva la entrada elegida y, si falta, busca primero un muro sin abertura. Se puede deshacer con el comando de Unity.
4. Si querés un segundo piso, pulsá **Agregar o editar planta alta**. La grilla muestra la huella inferior. Marcá el arranque de la escalera y su sentido. Reservá dos celdas contiguas y una conexión interior en cada desembarco. En una propuesta de dos pisos, si todavía no asignaste ambientes arriba, se asigna un dormitorio disponible o el último ambiente compatible.
5. Revisá el volumen en **Construcción 3D**. Podés ocultar cubiertas, aislar niveles, orbitar y editar en metros la posición y el giro de los muebles del ambiente seleccionado. La vista indica qué piezas quedaron pendientes y qué ajustes invaden puertas o recorridos.
6. Guardá el plano con **Guardar JSON**. Pulsá **Generar casa** y luego **Abrir último recorrido**. En Play, usá WASD y el ratón para recorrer, E para accionar puertas y portones, y Escape para liberar el cursor.

Si **Generar casa** aparece deshabilitado, revisá los avisos debajo del botón. **Completar aberturas** resuelve la entrada y las conexiones entre ambientes contiguos. La generación también verifica el apoyo de la planta superior, la geometría del techo, los ajustes de muebles y la presencia de los prefabs. Los muebles automáticos que no entran se informan como pendientes. Un ajuste manual inválido bloquea la publicación hasta corregirlo u omitirlo.

## Encaje y archivos

- **Contemporánea** usa muros revocados y cubierta plana. **Ladrillo visto** agrega revestimiento exterior y un techo de chapa a dos aguas sobre la huella rectangular del nivel más alto. Los sectores bajos expuestos conservan la cubierta plana.
- Las uniones se cierran con piezas propias del ensamble:
  - **Esquinas en L:** como cada muro termina en el eje del otro, una pieza de esquina rellena el cuadrante libre con la terminación de la cara (revoque, pintura o ladrillo).
  - **Azoteas:** los muros exteriores siguen como parapeto de 45 cm con albardilla de chapa galvanizada que dobla las esquinas y tapa el borde de la cubierta.
  - **Entre plantas:** una faja de 1,5 cm cubre el canto de la losa.
  - **Base:** abajo hay un zócalo de hormigón hasta 10 cm sobre el piso. Donde la planta alta apoya sobre una azotea, una babeta de chapa cumple esa función.
  - **Frontón:** el de ladrillo es macizo hasta la cara del revestimiento.
  - **Juntas:** las secciones de muro se solapan 3 mm para que la luz no se filtre por las juntas.
- El ensamble usa módulos `city-481` a `city-485`, puertas `city-001`, ventanas `city-017` y muebles esenciales del catálogo. La escalera interior sigue el diseño de `city-486` con una geometría calculada para 3,25 m entre pisos. Cada cochera recibe un vano propio y una instancia animada de `city-167` que usa la interacción FPS del proyecto.
- Cada entrega se guarda bajo `Assets/City/Generated/Casas` (en un proyecto que usa el paquete UPM, bajo `Assets/Ciudad/Casas`) con `Casa.prefab`, `Recorrido.unity`, `Plano.json` y las mallas y animaciones necesarias. Unity conserva las referencias a los prefabs y materiales del catálogo. Usá **Guardar JSON** si querés llevar el plano a otro proyecto o guardar un borrador antes de generar.
- El esquema JSON versión 3 conserva el ID de catálogo, la posición y la altura de cada marco. También guarda el material de piso de cada ambiente (`floorMaterial`), la pintura de cada cara de muro (`paints`) y los muebles colocados a mano (`props`, con posición, giro y altura). Se pueden seguir abriendo los planos de versión 1 y 2. Los materiales y muebles fuera de la paleta del editor se rechazan. Los niveles y las celdas se guardan con índices desde cero. La coordenada Z crece hacia el norte.

## Cómo se organiza el código

- `HousePlan` mantiene el esquema del plano, las reglas de apoyo y circulación y el encaje de aberturas. También resuelve las operaciones de ambiente del modo construcción (`PushWall`, `RotateRoom`, `RemoveWalls` y `ChangeKind`), así que se pueden probar sin la Scene view. `HouseOpeningAsset` define las medidas del marco y `HouseDecor` reúne los acabados y muebles disponibles.
- `HouseSession` comparte el borrador y el historial de edición entre `HouseWindow` y la herramienta de escena. `HouseSceneTool` integra el modo con la Scene view y `HouseBuildMode` administra la casa en vivo, los controles y la interacción.
- `HousePaths` resuelve las rutas: en los proyectos de origen el catálogo está en `Assets/City/Generated`; dentro del paquete UPM (`tools/export_unity_package.py`) lee `Packages/<paquete>/Content` y publica en `Assets/Ciudad/Casas`, porque el paquete puede ser de solo lectura.
- `HouseBuild` ensambla prefabs, mallas, colisiones y terminaciones. La vista de edición usa el mismo ensamble que la publicación. Los archivos editables se guardan junto al prefab y al recorrido, en una carpeta por entrega.

## Verificación

Ejecutá el método de editor `CityCatalog.Editor.HouseVerification.Run` en cada proyecto cerrado para validar dos casas generadas, propuestas repetibles, reapertura de planos, paso físico por aberturas, portón, peldaños y casos inválidos. El mismo método ejecuta `CityCatalog.Editor.HouseBuildModeVerification.Run`, que prueba las operaciones de muro, las flechas de ambiente (empujar y tirar muros, girar, cambiar el uso y quitar muros en línea), la pintura, el encaje de muebles, el esquema 3, el cierre de esquinas, parapetos, fajas y frontones, y la entrada y salida del modo construcción sobre una casa publicada. `CityCatalog.Editor.HouseJointCapture.Run` (en batchmode con gráficos) guarda capturas de esas uniones en `evidencias/paso-43-uniones`.

Para repetir también el recorrido automático, usá `-batchmode -executeMethod CityCatalog.Editor.HousePlayVerification.Run` sin `-quit`. La prueba cierra el editor al finalizar. Mueve el CharacterController del jugador FPS a través de las aberturas de las dos casas, comprueba el cierre obstruido del portón y recorre la escalera en ambos sentidos. Definí `CITY_HOUSE_EVIDENCE` para guardar el informe, los dos ejemplos JSON y las capturas cuando el editor se ejecute con gráficos.

### Estado y mejoras pendientes

En el paso 46, URP pasó las **46 comprobaciones** de `HouseBuildModeVerification.Run` (33 anteriores y 13 de las flechas de ambiente). La prueba con ratón y teclado de las flechas, el cuentagotas y la pintura arrastrando sigue pendiente. La revisión de los pasos 42 y 43 repitió en HDRP las **33 comprobaciones** de `HouseBuildModeVerification.Run` y revisó las capturas de uniones. En URP, el código compartido coincide con la copia de HDRP y la compilación contra las referencias del proyecto terminó correctamente. Queda pendiente repetir allí el recorrido de verificación completo con las uniones del paso 43. La prueba manual con ratón y teclado en la Scene view también está pendiente en ambos pipelines. [Capturas HDRP](evidencias/paso-43-uniones/).

1. **Proteger el plano antes de publicar.** Si falta `Plano.json` o falla su lectura, mantener visible la casa original y bloquear su reemplazo hasta cargar su plano. Conservar los cambios del borrador al volver al mismo recorrido y comprobar que Deshacer restaura tanto la escena como el vínculo con la casa editada.
2. **Conservar escala y circulación.** Probar la publicación de una casa escalada y definir cómo se conserva su transformación. Aplicar al mobiliario colocado a mano las mismas comprobaciones de paso y barrido de puertas que al automático, incluso tras levantar un muro.
3. **Completar la interacción en escena.** Verificar la selección de marcos con muros bajos o recortados, agregar el reemplazo de modelo en la Scene view y probar los atajos y la publicación con ratón y teclado en URP y HDRP.
4. **Compartir las reglas de las dos vistas.** Centralizar la detección y el encaje de aberturas entre la ventana 3D y la Scene view para que ambas ofrezcan el mismo comportamiento.
