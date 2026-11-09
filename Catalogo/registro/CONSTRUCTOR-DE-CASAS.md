# Constructor de casas jugables

El constructor arma viviendas para Ciudad FPS a partir de un plano editable y de los objetos del catálogo. Se usa en el editor de Unity y guarda un prefab y una escena de recorrido por cada generación.

## Preparación

1. Desde la raíz del repositorio, ejecutá `./unity/Preparar.ps1` para sincronizar el código y la plantilla de recorrido.
2. Abrí el proyecto URP o HDRP con Unity 6000.6.7f1 y ejecutá **Ciudad → Importar prefabs del catálogo** si faltan objetos o materiales.
3. Abrí **Ciudad → Constructor de casas**. La misma especificación JSON se puede usar en ambos pipelines.

## Editar una casa existente

Con su escena `Recorrido.unity` abierta, entrá en **Ciudad → Constructor de casas** y pulsá **Editar plano del recorrido abierto**. Editá en **Construcción 3D** y pulsá **Generar casa** para guardar otra entrega.

Si tenés un plano guardado por separado, podés cargarlo con **Abrir JSON**. Los dos ejemplos también están disponibles como [CasaPlana.json](evidencias/constructor-de-casas/URP/CasaPlana.json) y [CasaAlta.json](evidencias/constructor-de-casas/URP/CasaAlta.json).

## Modo construcción en la escena

El modo construcción funciona como el de los Sims. Se edita la casa directamente en la Scene view, en modo Edit y sin entrar en Play.

1. Activalo con **Ciudad → Modo construcción en la escena**, con **Construir en la escena** de la ventana del constructor o desde la herramienta **Construcción de casa** de la barra de herramientas de la Scene view.
2. Si seleccionás una casa publicada (`Casa.prefab` de `Assets/City/Generated/Casas`), se edita con su `Plano.json`. Si no hay ninguna seleccionada, se usa la primera de la escena. La casa publicada se oculta mientras dura la edición y en su lugar aparece una casa en vivo que no se guarda en la escena. Si la escena no tiene casa, se edita el borrador del constructor desde el origen.
3. El panel **Construcción de casa** de la Scene view reúne las herramientas. También se eligen con las teclas 1 a 8:
   - **Ambiente:** arrastrá sobre el terreno para construir un ambiente del tipo elegido. Los ambientes del programa que todavía no ubicaste aparecen como botones. Elegí uno y hacé clic para colocarlo con sus medidas.
   - **Muro:** arrastrá entre dos esquinas de la grilla. El muro divide en dos los ambientes que cruza de lado a lado.
   - **Aberturas:** elegí una pieza de la paleta y pasá el cursor por un muro para ver el hueco. Hacé clic para colocarla. `,` o `.` invierten la apertura de una puerta, y `[` y `]` suben o bajan una ventana de a 25 cm.
   - **Escalera:** hacé clic en la celda de arranque. `,` o `.` cambian el sentido.
   - **Mano:** arrastrá muebles, aberturas, ambientes o la escalera. `,` y `.` giran el mueble elegido 90° (con Mayús, 45°), Supr lo quita y Ctrl lo mueve fuera de la grilla de 25 cm.
   - **Mazo:** un clic demuele muebles, aberturas, ambientes o la escalera. Sobre un muro interior, une los dos ambientes si juntos forman un rectángulo.
   - **Pintura:** elegí **Pisos** o **Paredes** y un material. Un clic pinta un piso o una cara de muro, Mayús+clic pinta todo el ambiente y Ctrl+clic toma el material, como el cuentagotas.
   - **Muebles:** elegí una categoría y una pieza del catálogo. La pieza sigue al cursor en verde si entra y en rojo si choca con un muro, otro mueble o queda fuera de un ambiente. Las piezas chicas se apoyan sobre mesadas y mesas, y las de pared se cuelgan de la cara del muro que mira la cámara.
4. Para mover la cámara, usá WASD; para girarla, Q y E, y para acercarla o alejarla, Z y X. RePág y AvPág cambian de planta. Inicio alterna entre muros **Altos**, **Recortados** (se bajan los que tapan la vista) y **Bajos**. Con **Techo** se muestra la cubierta. Mientras la herramienta está activa, estas teclas reemplazan a los atajos de Unity.
5. Ctrl+Z deshace cada cambio, y la ventana del constructor ve el mismo plano. **Publicar casa** se habilita cuando no quedan pendientes. Genera una entrega nueva y reemplaza la casa de la escena en el mismo lugar. Si estabas en un `Recorrido.unity` anterior, se ofrece abrir el nuevo. **Salir** o elegir otra herramienta vuelve a mostrar la casa publicada.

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
- Cada entrega se guarda bajo `Assets/City/Generated/Casas` con `Casa.prefab`, `Recorrido.unity`, `Plano.json` y las mallas y animaciones necesarias. Unity conserva las referencias a los prefabs y materiales del catálogo. Usá **Guardar JSON** si querés llevar el plano a otro proyecto o guardar un borrador antes de generar.
- El esquema JSON versión 3 conserva el ID de catálogo, la posición y la altura de cada marco. También guarda el material de piso de cada ambiente (`floorMaterial`), la pintura de cada cara de muro (`paints`) y los muebles colocados a mano (`props`, con posición, giro y altura). Se pueden seguir abriendo los planos de versión 1 y 2. Los materiales y muebles fuera de la paleta del editor se rechazan. Los niveles y las celdas se guardan con índices desde cero. La coordenada Z crece hacia el norte.

## Verificación

Ejecutá el método de editor `CityCatalog.Editor.HouseVerification.Run` en cada proyecto cerrado para validar dos casas generadas, propuestas repetibles, reapertura de planos, paso físico por aberturas, portón, peldaños y casos inválidos. El mismo método ejecuta `CityCatalog.Editor.HouseBuildModeVerification.Run`, que prueba las operaciones de muro, la pintura, el encaje de muebles, el esquema 3, el cierre de esquinas, parapetos, fajas y frontones, y la entrada y salida del modo construcción sobre una casa publicada. `CityCatalog.Editor.HouseJointCapture.Run` (en batchmode con gráficos) guarda capturas de esas uniones en `evidencias/paso-43-uniones`.

Para repetir también el recorrido automático, usá `-batchmode -executeMethod CityCatalog.Editor.HousePlayVerification.Run` sin `-quit`. La prueba cierra el editor al finalizar. Mueve el CharacterController del jugador FPS a través de las aberturas de las dos casas, comprueba el cierre obstruido del portón y recorre la escalera en ambos sentidos. Definí `CITY_HOUSE_EVIDENCE` para guardar el informe, los dos ejemplos JSON y las capturas cuando el editor se ejecute con gráficos.
