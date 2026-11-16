# Náutica y costa, city-655–670

Marina modular para primera persona. Los modelos se hicieron en Blender a escala métrica y con una línea de agua compartida. En Blender es Z=0 local y en Unity es Y=0 local. El pontón, la costa y las embarcaciones tienen geometría visible bajo esa línea. La escena usa una superficie de referencia a nivel fijo. Los prefabs se colocan como objetos fijos en este lote.

| ID | Pieza | Referencia y criterio de modelado |
|---|---|---|
| 655 | Kayak cerrado | [Old Town Loon 126](https://oldtownwatercraft.johnsonoutdoors.com/us/shop/kayaks/recreation/loon-126), 3,81 × 0,79 m. Bañera con asiento, pedales, elásticos y tambucho. |
| 656 | Canoa de dos plazas | [Old Town Discovery 158](https://oldtownwatercraft.johnsonoutdoors.com/us/shop/canoes/recreation/discovery-158), 4,80 × 0,90 m. Polietileno, bordas, asientos de cincha y travesaño. |
| 657 | Lancha semirrígida | [Highfield Classic 340](https://www.highfieldboats.com/boat/the-classic-range/classic-340/), 3,40 × 1,70 m de referencia para casco y tubos. Consola y fueraborda son equipamiento del modelo. |
| 658 | Velero costero | [Bénéteau First 24](https://www.beneteau.com/es-mx/first/first-24), 7,29 × 2,50 m. Configuración de amarre con vela recogida, escotilla y bañera. |
| 659–660 | Boyas laterales | [Sealite SL-B1250](https://www.sealite.com/wp-content/uploads/2018/04/SPEC_SL-B1250.pdf) para cuerpo de Ø1,25 m y altura focal de 1,18 m. [IALA R1001](https://www.iala.int/product/r1001-el-sistema-de-balizamiento-maritimo-iala/) para las marcas de región B, babor verde cilíndrico y estribor rojo cónico. |
| 661 | Pontón | [SF Marina SF1024](https://sfmarina.com/wp-content/uploads/2021/01/SF_Pontoon1000_2021.pdf), 9,95 × 2,65 m aproximadamente con defensas y francobordo de 0,45–0,50 m. |
| 662 | Pasarela | [Marine Dock Systems](https://www.marinedocksystems.com/ramps.htm), 6 × 1,20 m con largueros de aluminio, listones, bisagras y rodillos. |
| 663 | Botadero | [EZ Dock](https://www.ez-dock.com/es/product/ez-launch-residential/), referencia de 4,27 × 1,49 m, canal y asideros. |
| 664 | Noray | [Shibata Single Bitt](https://www.shibata-fender.team/files/content/Downloads/SFT_Product_Catalogue_A4_English.pdf), placa con cuatro anclajes y cabeza con salientes. |
| 665 | Defensa esférica | [Polyform A-2](https://corp.polyformus.com/buoys/a-series), Ø0,368 × 0,495 m, con cuello y ojal de cabo. |
| 666–668 | Recta, esquina y escollera | [Muros y escolleras](https://www.mass.gov/info-details/stormsmart-properties-fact-sheet-7-repair-and-reconstruction-of-seawalls-and-revetments) para la distinción constructiva y [plano M-19 de Oceanside](https://documents.coastal.ca.gov/reports/2022/7/W19a/W19a-7-2022-exhibits.pdf) para el perfil de roca. La recta y la escollera avanzan 4 m por módulo. La esquina gira 90° con radio exterior de 2 m y comparte cotas de coronamiento y base con la recta. |
| 669–670 | Remos | Geometrías genéricas de 1,52 y 2,20 m para uso con la canoa y el kayak, respectivamente. |

Las referencias de fabricante se usaron para proporciones y construcción de modelos genéricos. Los mapas derivados del lote provienen de [ambientCG CC0](https://docs.ambientcg.com/license/). Los archivos de origen y sus SHA-256 se registran en [fuentes-texturas.json](evidencias/nautica-655-670/fuentes-texturas.json).

## Reconstrucción y uso

Con la biblioteca PBR base preparada, descargá las fuentes nativas del lote y ejecutá el flujo de producción. Usá un Python local funcional.

```powershell
python -B tools/download_textures.py descargas/ambientcg Catalogo/registro/evidencias/nautica-655-670/fuentes-texturas.json --asset-4k Plastic010 --asset-4k Porcelain001 --asset-4k Metal009 --asset-4k Rubber001 --asset-4k Concrete034 --asset-4k Rock060 --asset-4k Wood062
./tools/produce_nautical.ps1
```

Las etapas `Build`, `Prepare`, `Review`, `URP` y `HDRP` también se pueden ejecutar por separado. Para generar la escena manualmente, importá los 16 prefabs del lote y usá **Ciudad > Crear escena de marina**. La escena se guarda en `Assets/City/Generated/Marina.unity`.

La apertura del tambucho del kayak y la escotilla del velero usa `CityInteraction.Toggle()`. Las linternas se controlan con `CityBeacon.Toggle()` o `SetLit(bool)`. El jugador de la escena acciona ambas interacciones con **E**. El kayak y la canoa exponen `BoardingPoint` como posición para integrar el embarque desde el juego. Las boyas conservan el color de su señal al encenderse.
