# Procedencia de las texturas

Índice por carpeta de material de `Catalogo/textures/`. Cada fila identifica la fuente de los mapas de color, normal, rugosidad, metalicidad y oclusión, incluidos el alfa y los mapas empaquetados cuando corresponden. Los materiales de cada objeto figuran en el manifiesto. Los exportadores preparan versiones para el visor web y Unity.

Las fuentes descargables de ambientCG y Poly Haven se publican bajo **CC0 1.0 Universal**. La gráfica y los mapas procedurales propios se ofrecen con la misma dedicación. [Licencia de ambientCG](https://docs.ambientcg.com/license/) · [Licencia de Poly Haven](https://polyhaven.com/license) · [Licencia del proyecto](../../LICENSE)

Los originales descargados se guardan localmente en `descargas/`. Los descargadores registran las URLs y sumas de verificación en las evidencias de producción. Para los fotoescaneos, el `material.json` de las carpetas `ph_*` y `envscan_*` registra los archivos fuente declarados en la conversión y las fichas correspondientes del manifiesto incluyen `modelSource`. [Descargador de ambientCG](../../tools/download_textures.py) · [Descargador de modelos de Poly Haven](../../tools/download_models.py) · [Lote de ambientación](../../tools/download_environment.ps1) · [Registro de producción](REGISTRO.md) · [Manifiesto](../manifest.json)

La cartelería y los impresos usan, según el generador, tipografías del sistema como Arial, Segoe UI Symbol, Segoe Script y Georgia. Los archivos de fuente tienen sus propios términos.

## Mapas derivados de ambientCG

| Carpeta | Origen | Generador o referencia |
| --- | --- | --- |
| `acero_cepillado` | [Metal009](https://ambientcg.com/a/Metal009) | [Biblioteca PBR](../../tools/pbr.py) |
| `acero_galvanizado` | [Metal037](https://ambientcg.com/a/Metal037) | [Biblioteca PBR](../../tools/pbr.py) |
| `acero_grafito` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015), [Scratches003](https://ambientcg.com/a/Scratches003) | [Biblioteca PBR](../../tools/pbr.py) |
| `adoquin` | [PavingStones138](https://ambientcg.com/a/PavingStones138) | [Biblioteca PBR](../../tools/pbr.py) |
| `alfombra` | [Carpet012](https://ambientcg.com/a/Carpet012) | [Biblioteca PBR](../../tools/pbr.py) |
| `alimento` | [Clay005](https://ambientcg.com/a/Clay005) | [Biblioteca PBR](../../tools/pbr.py) |
| `arena` | [Ground054](https://ambientcg.com/a/Ground054) | [Biblioteca PBR](../../tools/pbr.py) |
| `asfalto` | [Asphalt033](https://ambientcg.com/a/Asphalt033) | [Biblioteca PBR](../../tools/pbr.py) |
| `auto_226_azul` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_226_blanco` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_226_plata` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_226_rojo` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_227_arena` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_227_azul` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_227_gris` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_227_oliva` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_277_amarillo` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_277_blanco` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_277_negro` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_280_blanco` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_280_marfil` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_373_azul` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_373_blanco` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_373_gris` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_671_azul` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_671_gris` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_671_plata` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_671_rojo` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_672_azul` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_672_blanco` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_672_bronce` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_672_verde` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_673_amarillo` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_673_gris` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_673_negro` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_673_rojo` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_674_azul` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_674_crema` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_674_menta` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_674_rojo` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_675_azul` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_675_blanco` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `auto_675_gris` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Acabados de vehículos](../../tools/vehicle_finish_specs.py) |
| `azulejo_blanco` | [Tiles107](https://ambientcg.com/a/Tiles107) | [Biblioteca PBR](../../tools/pbr.py) |
| `bambu` | [Bamboo001B](https://ambientcg.com/a/Bamboo001B) | [Biblioteca PBR](../../tools/pbr.py) |
| `barro` | [Clay005](https://ambientcg.com/a/Clay005) | [Biblioteca PBR](../../tools/pbr.py) |
| `bolsa_residuos` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `bronce` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Biblioteca PBR](../../tools/pbr.py) |
| `carton` | [Fabric034](https://ambientcg.com/a/Fabric034) | [Biblioteca PBR](../../tools/pbr.py) |
| `caucho` | [Rubber001](https://ambientcg.com/a/Rubber001) | [Biblioteca PBR](../../tools/pbr.py) |
| `ceniza` | [Concrete034](https://ambientcg.com/a/Concrete034) | [Biblioteca PBR](../../tools/pbr.py) |
| `ceramica_sanitaria` | [Porcelain001](https://ambientcg.com/a/Porcelain001) | [Biblioteca PBR](../../tools/pbr.py) |
| `cesped` | [Grass004](https://ambientcg.com/a/Grass004) | [Biblioteca PBR](../../tools/pbr.py) |
| `chapa_prepintada` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Biblioteca PBR](../../tools/pbr.py) |
| `contrachapado` | [Wood061](https://ambientcg.com/a/Wood061) | [Biblioteca PBR](../../tools/pbr.py) |
| `corteza` | [Bark012](https://ambientcg.com/a/Bark012) | [Biblioteca PBR](../../tools/pbr.py) |
| `cromo` | [Metal009](https://ambientcg.com/a/Metal009) | [Biblioteca PBR](../../tools/pbr.py) |
| `env_hojas_caidas` | [LeafSet028](https://ambientcg.com/a/LeafSet028) | [Ambientación](../../tools/environment.py) |
| `esmalte_amarillo` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015), [Scratches003](https://ambientcg.com/a/Scratches003) | [Biblioteca PBR](../../tools/pbr.py) |
| `esmalte_azul` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015), [Scratches003](https://ambientcg.com/a/Scratches003) | [Biblioteca PBR](../../tools/pbr.py) |
| `esmalte_blanco` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015), [Scratches003](https://ambientcg.com/a/Scratches003) | [Biblioteca PBR](../../tools/pbr.py) |
| `esmalte_electro` | [Porcelain001](https://ambientcg.com/a/Porcelain001) | [Biblioteca PBR](../../tools/pbr.py) |
| `esmalte_rojo` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015), [Scratches003](https://ambientcg.com/a/Scratches003) | [Biblioteca PBR](../../tools/pbr.py) |
| `esmalte_rojo_liso` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Biblioteca PBR](../../tools/pbr.py) |
| `espejo` | [Metal009](https://ambientcg.com/a/Metal009) | [Biblioteca PBR](../../tools/pbr.py) |
| `fiambre` | [Clay005](https://ambientcg.com/a/Clay005) | [Biblioteca PBR](../../tools/pbr.py) |
| `fieltro_azul` | [Fabric034](https://ambientcg.com/a/Fabric034) | [Biblioteca PBR](../../tools/pbr.py) |
| `fieltro_gris` | [Fabric034](https://ambientcg.com/a/Fabric034) | [Biblioteca PBR](../../tools/pbr.py) |
| `flor_jacaranda` | [LeafSet022](https://ambientcg.com/a/LeafSet022) | [Biblioteca PBR](../../tools/pbr.py) |
| `follaje_sombra` | [Bark012](https://ambientcg.com/a/Bark012) | [Biblioteca PBR](../../tools/pbr.py) |
| `fruta_amarilla` | [Porcelain003](https://ambientcg.com/a/Porcelain003) | [Biblioteca PBR](../../tools/pbr.py) |
| `fruta_naranja` | [Porcelain003](https://ambientcg.com/a/Porcelain003) | [Biblioteca PBR](../../tools/pbr.py) |
| `fruta_roja` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `fruta_verde` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `fundicion` | [Metal028](https://ambientcg.com/a/Metal028), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Biblioteca PBR](../../tools/pbr.py) |
| `granito` | [Granite002A](https://ambientcg.com/a/Granite002A) | [Biblioteca PBR](../../tools/pbr.py) |
| `grava` | [Gravel041](https://ambientcg.com/a/Gravel041) | [Biblioteca PBR](../../tools/pbr.py) |
| `herreria_negra` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015), [Scratches003](https://ambientcg.com/a/Scratches003) | [Biblioteca PBR](../../tools/pbr.py) |
| `hoja_ligustrina` | [LeafSet022](https://ambientcg.com/a/LeafSet022) | [Biblioteca PBR](../../tools/pbr.py) |
| `hoja_pitosporo` | [LeafSet024](https://ambientcg.com/a/LeafSet024) | [Biblioteca PBR](../../tools/pbr.py) |
| `hormigon` | [Concrete034](https://ambientcg.com/a/Concrete034) | [Biblioteca PBR](../../tools/pbr.py) |
| `hormigon_vereda` | [Concrete049](https://ambientcg.com/a/Concrete049) | [Biblioteca PBR](../../tools/pbr.py) |
| `inox_electro` | [Metal009](https://ambientcg.com/a/Metal009) | [Biblioteca PBR](../../tools/pbr.py) |
| `laca_blanca` | [Porcelain001](https://ambientcg.com/a/Porcelain001) | [Biblioteca PBR](../../tools/pbr.py) |
| `ladrillo_viejo` | [Bricks097](https://ambientcg.com/a/Bricks097) | [Biblioteca PBR](../../tools/pbr.py) |
| `ladrillo_visto` | [Bricks051](https://ambientcg.com/a/Bricks051) | [Biblioteca PBR](../../tools/pbr.py) |
| `lino_blanco` | [Fabric066](https://ambientcg.com/a/Fabric066) | [Biblioteca PBR](../../tools/pbr.py) |
| `lino_grafito` | [Fabric066](https://ambientcg.com/a/Fabric066) | [Biblioteca PBR](../../tools/pbr.py) |
| `lona_azul` | [Fabric066](https://ambientcg.com/a/Fabric066) | [Biblioteca PBR](../../tools/pbr.py) |
| `lona_cruda` | [Fabric066](https://ambientcg.com/a/Fabric066) | [Biblioteca PBR](../../tools/pbr.py) |
| `lona_verde` | [Fabric066](https://ambientcg.com/a/Fabric066) | [Biblioteca PBR](../../tools/pbr.py) |
| `madera_exterior` | [Wood062](https://ambientcg.com/a/Wood062) | [Biblioteca PBR](../../tools/pbr.py) |
| `mar_aluminio` | [Metal009](https://ambientcg.com/a/Metal009) | [Materiales náuticos](../../tools/nautical.py) · base `acero_cepillado` |
| `mar_botadero` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Materiales náuticos](../../tools/nautical.py) · base `plastico_negro` |
| `mar_boya_roja` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Materiales náuticos](../../tools/nautical.py) · base `plastico_naranja` |
| `mar_boya_verde` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Materiales náuticos](../../tools/nautical.py) · base `plastico_naranja` |
| `mar_canoa` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Materiales náuticos](../../tools/nautical.py) · base `plastico_naranja` |
| `mar_gelcoat` | [Porcelain001](https://ambientcg.com/a/Porcelain001) | [Materiales náuticos](../../tools/nautical.py) · base `plastico_blanco_liso` |
| `mar_kayak` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Materiales náuticos](../../tools/nautical.py) · base `plastico_naranja` |
| `mar_mojado` | [Concrete034](https://ambientcg.com/a/Concrete034) | [Materiales náuticos](../../tools/nautical.py) · base `hormigon` |
| `mar_peatonal` | [Wood062](https://ambientcg.com/a/Wood062) | [Materiales náuticos](../../tools/nautical.py) · base `madera_exterior` |
| `mar_roca` | [Rock060](https://ambientcg.com/a/Rock060) | [Materiales náuticos](../../tools/nautical.py) · base `roca` |
| `mar_roca_humeda` | [Rock060](https://ambientcg.com/a/Rock060) | [Materiales náuticos](../../tools/nautical.py) · base `roca` |
| `mar_tubo` | [Rubber001](https://ambientcg.com/a/Rubber001) | [Materiales náuticos](../../tools/nautical.py) · base `caucho` |
| `marmol` | [Marble012](https://ambientcg.com/a/Marble012) | [Biblioteca PBR](../../tools/pbr.py) |
| `nogal` | [Wood060](https://ambientcg.com/a/Wood060) | [Biblioteca PBR](../../tools/pbr.py) |
| `pan` | [Clay005](https://ambientcg.com/a/Clay005) | [Biblioteca PBR](../../tools/pbr.py) |
| `petalo_blanco` | [Fabric066](https://ambientcg.com/a/Fabric066) | [Biblioteca PBR](../../tools/pbr.py) |
| `petalo_rojo` | [Fabric066](https://ambientcg.com/a/Fabric066) | [Biblioteca PBR](../../tools/pbr.py) |
| `pintura_amarilla` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015), [Scratches003](https://ambientcg.com/a/Scratches003) | [Biblioteca PBR](../../tools/pbr.py) |
| `pintura_antracita` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015), [Scratches003](https://ambientcg.com/a/Scratches003) | [Biblioteca PBR](../../tools/pbr.py) |
| `pintura_equipo` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Biblioteca PBR](../../tools/pbr.py) |
| `pintura_verde` | [Metal034](https://ambientcg.com/a/Metal034), [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015), [Scratches003](https://ambientcg.com/a/Scratches003) | [Biblioteca PBR](../../tools/pbr.py) |
| `pintura_vial` | [Concrete049](https://ambientcg.com/a/Concrete049) | [Biblioteca PBR](../../tools/pbr.py) |
| `pintura_vial_amarilla` | [Concrete049](https://ambientcg.com/a/Concrete049) | [Biblioteca PBR](../../tools/pbr.py) |
| `pintura_vial_verde` | [Concrete049](https://ambientcg.com/a/Concrete049) | [Biblioteca PBR](../../tools/pbr.py) |
| `plastico_azul` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `plastico_beige` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `plastico_blanco` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `plastico_blanco_liso` | [Porcelain001](https://ambientcg.com/a/Porcelain001) | [Biblioteca PBR](../../tools/pbr.py) |
| `plastico_marron` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `plastico_naranja` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `plastico_negro` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `plastico_rojo` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `plastico_verde` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |
| `revoque` | [Plaster001](https://ambientcg.com/a/Plaster001) | [Biblioteca PBR](../../tools/pbr.py) |
| `roble_claro` | [Wood095](https://ambientcg.com/a/Wood095) | [Biblioteca PBR](../../tools/pbr.py) |
| `roble_dorado` | [Wood048](https://ambientcg.com/a/Wood048) | [Biblioteca PBR](../../tools/pbr.py) |
| `roble_natural` | [Wood049](https://ambientcg.com/a/Wood049) | [Biblioteca PBR](../../tools/pbr.py) |
| `roca` | [Rock060](https://ambientcg.com/a/Rock060) | [Biblioteca PBR](../../tools/pbr.py) |
| `sillar_piedra` | [Bricks100](https://ambientcg.com/a/Bricks100) | [Biblioteca PBR](../../tools/pbr.py) |
| `soga` | [Rope001](https://ambientcg.com/a/Rope001) | [Biblioteca PBR](../../tools/pbr.py) |
| `tapizado_pizarra` | [Fabric086](https://ambientcg.com/a/Fabric086) | [Biblioteca PBR](../../tools/pbr.py) |
| `tapizado_vivo` | [Fabric086](https://ambientcg.com/a/Fabric086) | [Biblioteca PBR](../../tools/pbr.py) |
| `terracota` | [Clay005](https://ambientcg.com/a/Clay005) | [Biblioteca PBR](../../tools/pbr.py) |
| `terrazo` | [Terrazzo013](https://ambientcg.com/a/Terrazzo013) | [Biblioteca PBR](../../tools/pbr.py) |
| `tierra` | [Ground048](https://ambientcg.com/a/Ground048) | [Biblioteca PBR](../../tools/pbr.py) |
| `travertino` | [Travertine009](https://ambientcg.com/a/Travertine009) | [Biblioteca PBR](../../tools/pbr.py) |
| `venecita` | [Tiles067](https://ambientcg.com/a/Tiles067) | [Biblioteca PBR](../../tools/pbr.py) |
| `vidrio_negro` | [Porcelain003](https://ambientcg.com/a/Porcelain003) | [Biblioteca PBR](../../tools/pbr.py) |
| `vinilo_turquesa` | [Plastic010](https://ambientcg.com/a/Plastic010) | [Biblioteca PBR](../../tools/pbr.py) |

## Texturas y mapas de modelos de Poly Haven

| Carpeta | Origen | Generador o referencia |
| --- | --- | --- |
| `env_brown_mud_leaves_01` | [brown_mud_leaves_01](https://polyhaven.com/a/brown_mud_leaves_01) | [Ambientación](../../tools/environment.py) |
| `env_concrete_moss` | [concrete_moss](https://polyhaven.com/a/concrete_moss) | [Ambientación](../../tools/environment.py) |
| `env_dry_decay_leaves` | [dry_decay_leaves](https://polyhaven.com/a/dry_decay_leaves) | [Ambientación](../../tools/environment.py) |
| `env_forest_leaves_03` | [forest_leaves_03](https://polyhaven.com/a/forest_leaves_03) | [Ambientación](../../tools/environment.py) |
| `envscan_cardboard_box_01_cardboard_box_01` | [cardboard_box_01](https://polyhaven.com/a/cardboard_box_01) | [Ambientación](../../tools/environment.py) |
| `envscan_moss_01_moss_01` | [moss_01](https://polyhaven.com/a/moss_01) | [Ambientación](../../tools/environment.py) |
| `envscan_trashbag_trashbag` | [trashbag](https://polyhaven.com/a/trashbag) | [Ambientación](../../tools/environment.py) |
| `ph_boombox` | [boombox](https://polyhaven.com/a/boombox) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_boombox_speakers` | [boombox](https://polyhaven.com/a/boombox) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_ceiling_fan` | [ceiling_fan](https://polyhaven.com/a/ceiling_fan) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_concrete_road_barrier` | [concrete_road_barrier](https://polyhaven.com/a/concrete_road_barrier) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_dead_tree_trunk` | [dead_tree_trunk](https://polyhaven.com/a/dead_tree_trunk) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_desk_lamp_arm_01` | [desk_lamp_arm_01](https://polyhaven.com/a/desk_lamp_arm_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_desk_lamp_arm_01_light` | [desk_lamp_arm_01](https://polyhaven.com/a/desk_lamp_arm_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_exterior_aircon_unit_01` | [exterior_aircon_unit](https://polyhaven.com/a/exterior_aircon_unit) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_exterior_aircon_unit_02` | [exterior_aircon_unit](https://polyhaven.com/a/exterior_aircon_unit) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_fire_hydrant` | [fire_hydrant](https://polyhaven.com/a/fire_hydrant) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_garden_hose_wall_mounted_01` | [garden_hose_wall_mounted_01](https://polyhaven.com/a/garden_hose_wall_mounted_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_garden_sprinkler_01` | [garden_sprinkler_01](https://polyhaven.com/a/garden_sprinkler_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_hanging_picture_frame_01` | [hanging_picture_frame_01](https://polyhaven.com/a/hanging_picture_frame_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_hanging_picture_frame_01_artwork` | [hanging_picture_frame_01](https://polyhaven.com/a/hanging_picture_frame_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_hanging_picture_frame_01_glass` | [hanging_picture_frame_01](https://polyhaven.com/a/hanging_picture_frame_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_jacaranda_tree_branches` | [jacaranda_tree](https://polyhaven.com/a/jacaranda_tree) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_jacaranda_tree_leaves` | [jacaranda_tree](https://polyhaven.com/a/jacaranda_tree) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_jacaranda_tree_trunk` | [jacaranda_tree](https://polyhaven.com/a/jacaranda_tree) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_metal_office_desk` | [metal_office_desk](https://polyhaven.com/a/metal_office_desk) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_metal_trash_can` | [metal_trash_can](https://polyhaven.com/a/metal_trash_can) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modern_ceiling_lamp_01` | [modern_ceiling_lamp_01](https://polyhaven.com/a/modern_ceiling_lamp_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modern_ceiling_lamp_01_glass` | [modern_ceiling_lamp_01](https://polyhaven.com/a/modern_ceiling_lamp_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modern_ceiling_lamp_01_modern_ceiling_globe` | [modern_ceiling_lamp_01](https://polyhaven.com/a/modern_ceiling_lamp_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modern_coffee_table_01` | [modern_coffee_table_01](https://polyhaven.com/a/modern_coffee_table_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modern_wooden_cabinet` | [modern_wooden_cabinet](https://polyhaven.com/a/modern_wooden_cabinet) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_airduct_rectangular_01_parts01` | [modular_airduct_rectangular_01](https://polyhaven.com/a/modular_airduct_rectangular_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_airduct_rectangular_01_parts02` | [modular_airduct_rectangular_01](https://polyhaven.com/a/modular_airduct_rectangular_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_chainlink_fence_posts` | [modular_chainlink_fence](https://polyhaven.com/a/modular_chainlink_fence) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_chainlink_fence_wire` | [modular_chainlink_fence](https://polyhaven.com/a/modular_chainlink_fence) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_electricity_poles` | [modular_electricity_poles](https://polyhaven.com/a/modular_electricity_poles) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_electricity_poles_pieces` | [modular_electricity_poles](https://polyhaven.com/a/modular_electricity_poles) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_metal_gutter` | [modular_metal_gutter](https://polyhaven.com/a/modular_metal_gutter) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_metal_gutter_001` | [modular_metal_gutter](https://polyhaven.com/a/modular_metal_gutter) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_pipes_metal` | [modular_pipes](https://polyhaven.com/a/modular_pipes) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_wooden_pier_planks` | [modular_wooden_pier](https://polyhaven.com/a/modular_wooden_pier) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_modular_wooden_pier_poles_001` | [modular_wooden_pier](https://polyhaven.com/a/modular_wooden_pier) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_ornate_mirror_01` | [ornate_mirror_01](https://polyhaven.com/a/ornate_mirror_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_ottoman_01` | [Ottoman_01](https://polyhaven.com/a/Ottoman_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_outdoor_table_chair_set_01_chair` | [outdoor_table_chair_set_01](https://polyhaven.com/a/outdoor_table_chair_set_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_outdoor_table_chair_set_01_table` | [outdoor_table_chair_set_01](https://polyhaven.com/a/outdoor_table_chair_set_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_pachira_aquatica_01_bark` | [pachira_aquatica_01](https://polyhaven.com/a/pachira_aquatica_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_pachira_aquatica_01_leaves` | [pachira_aquatica_01](https://polyhaven.com/a/pachira_aquatica_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_painted_wooden_cabinet` | [painted_wooden_cabinet](https://polyhaven.com/a/painted_wooden_cabinet) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_painted_wooden_nightstand` | [painted_wooden_nightstand](https://polyhaven.com/a/painted_wooden_nightstand) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_planter_box_01` | [planter_box_01](https://polyhaven.com/a/planter_box_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_planter_pot_clay` | [planter_pot_clay](https://polyhaven.com/a/planter_pot_clay) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_portable_generator` | [portable_generator](https://polyhaven.com/a/portable_generator) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_power_box_01` | [power_box_01](https://polyhaven.com/a/power_box_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_projector_screen` | [projector_screen](https://polyhaven.com/a/projector_screen) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_projector_screen_frame` | [projector_screen](https://polyhaven.com/a/projector_screen) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_rock_moss_set_01` | [rock_moss_set_01](https://polyhaven.com/a/rock_moss_set_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_rollershutter_door` | [rollershutter_door](https://polyhaven.com/a/rollershutter_door) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_rollershutter_window_01` | [rollershutter_window_01](https://polyhaven.com/a/rollershutter_window_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_rollershutter_window_01_graffiti` | [rollershutter_window_01](https://polyhaven.com/a/rollershutter_window_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_rusted_spade_01` | [rusted_spade_01](https://polyhaven.com/a/rusted_spade_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_side_table_01` | [side_table_01](https://polyhaven.com/a/side_table_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_standing_chalkboard_01_board` | [standing_chalkboard_01](https://polyhaven.com/a/standing_chalkboard_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_standing_chalkboard_01_frame` | [standing_chalkboard_01](https://polyhaven.com/a/standing_chalkboard_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_tree_stump_01` | [tree_stump_01](https://polyhaven.com/a/tree_stump_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_utility_box_01` | [utility_box_01](https://polyhaven.com/a/utility_box_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_utility_box_02` | [utility_box_02](https://polyhaven.com/a/utility_box_02) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_wall_clock` | [wall_clock](https://polyhaven.com/a/wall_clock) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_water_manhole_cover` | [water_manhole_cover](https://polyhaven.com/a/water_manhole_cover) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_watering_can_metal_01` | [watering_can_metal_01](https://polyhaven.com/a/watering_can_metal_01) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_wooden_bookshelf_worn` | [wooden_bookshelf_worn](https://polyhaven.com/a/wooden_bookshelf_worn) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_wooden_cutting_board` | [wooden_cutting_board](https://polyhaven.com/a/wooden_cutting_board) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_wooden_picnic_table_bottom` | [wooden_picnic_table](https://polyhaven.com/a/wooden_picnic_table) | [Importador](../../tools/polyhaven_assets.py) |
| `ph_wooden_picnic_table_table` | [wooden_picnic_table](https://polyhaven.com/a/wooden_picnic_table) | [Importador](../../tools/polyhaven_assets.py) |
| `planta_gazania` | [flower_gazania](https://polyhaven.com/a/flower_gazania) | [Biblioteca PBR](../../tools/pbr.py) |
| `planta_suculenta` | [potted_plant_04](https://polyhaven.com/a/potted_plant_04) | [Biblioteca PBR](../../tools/pbr.py) |
| `planta_ursinia` | [flower_ursinia](https://polyhaven.com/a/flower_ursinia) | [Biblioteca PBR](../../tools/pbr.py) |
| `planta_vinca` | [periwinkle_plant](https://polyhaven.com/a/periwinkle_plant) | [Biblioteca PBR](../../tools/pbr.py) |

## Mapas procedurales y gráficos compuestos

| Carpeta | Origen | Generador o referencia |
| --- | --- | --- |
| `auto_polvo_zocalo` | Mapa procedural del proyecto | [Generador de polvo](../../tools/vehicle_dirt.py) |
| `corteza_ceiba` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `corteza_crespon` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `corteza_pindo` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `corteza_platano` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `env_diario` | Gráfica propia y miniatura de `city-411` si está disponible | [Gráfica de ambientación](../../tools/environment_prints.ps1) · [Ambientación](../../tools/environment.py) |
| `env_folleto` | Gráfica propia | [Gráfica de ambientación](../../tools/environment_prints.ps1) · [Ambientación](../../tools/environment.py) |
| `env_grafiti0` | Gráfica propia con erosión de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) sobre [Bricks097](https://ambientcg.com/a/Bricks097) | [Gráfica de ambientación](../../tools/environment_prints.ps1) · [Ambientación](../../tools/environment.py) |
| `env_grafiti1` | Gráfica propia con erosión de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) sobre [Plaster001](https://ambientcg.com/a/Plaster001) | [Gráfica de ambientación](../../tools/environment_prints.ps1) · [Ambientación](../../tools/environment.py) |
| `env_grafiti2` | Gráfica propia con erosión de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) sobre [Plaster001](https://ambientcg.com/a/Plaster001) | [Gráfica de ambientación](../../tools/environment_prints.ps1) · [Ambientación](../../tools/environment.py) |
| `env_grafiti3` | Gráfica propia con erosión de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) sobre [Bricks097](https://ambientcg.com/a/Bricks097) | [Gráfica de ambientación](../../tools/environment_prints.ps1) · [Ambientación](../../tools/environment.py) |
| `env_grafiti4` | Gráfica propia con erosión de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) sobre [Plaster001](https://ambientcg.com/a/Plaster001) | [Gráfica de ambientación](../../tools/environment_prints.ps1) · [Ambientación](../../tools/environment.py) |
| `env_grafiti5` | Gráfica propia con erosión de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) sobre [Bricks097](https://ambientcg.com/a/Bricks097) | [Gráfica de ambientación](../../tools/environment_prints.ps1) · [Ambientación](../../tools/environment.py) |
| `env_revista` | Gráfica propia y miniatura de `city-298` si está disponible | [Gráfica de ambientación](../../tools/environment_prints.ps1) · [Ambientación](../../tools/environment.py) |
| `follaje_571` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_572` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_573` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_574` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_575` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_576` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_577` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_578` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_579` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_580` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_581` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_582` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_583` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_584` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_585` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_586` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_587` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_588` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_589` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_590` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_591` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_592` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_593` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `follaje_594` | Mapas procedurales del proyecto | [Generador de vegetación](../../tools/vegetation_materials.py) |
| `impresos` | Gráfica y renders propios con materiales de ambientCG y Poly Haven | [Atlas de quiosco](../../tools/print_atlas.py) |
| `paneles_electro` | Gráfica propia con desgaste de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Atlas de electrodomésticos](../../tools/appliance_atlas.py) |
| `senales_info` | Gráfica propia con desgaste de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Atlas de señalética](../../tools/signs_atlas.py) |
| `senales_viales` | Gráfica propia con desgaste de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Atlas de señalética](../../tools/signs_atlas.py) |
| `suciedad_fachada` | Gráfica procedural con opacidad derivada de [SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015) | [Atlas de suciedad](../../tools/grime_atlas.py) |
