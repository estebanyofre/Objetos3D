# Estructura de una ficha en manifest.json

Referencia para crear objetos nuevos con la misma estructura. `manifest.json` es la
fuente de verdad del catálogo: `schemaVersion` va en la raíz y cada objeto vive en
`assets`. Los IDs `city-###` son estables y consecutivos; nunca se reutilizan ni se
renumeran. Los lectores de Unity (`CityCatalogTools.cs` y similares) usan
`JsonUtility` y **ignoran los campos que no declaran**, por eso agregar campos nuevos
no rompe los pipelines.

## Campos de cada asset

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `id` | string | Sí | `city-###` con tres dígitos, único y consecutivo (`city-571`, `city-572`…). |
| `name` | string | Sí | Nombre visible en la ficha. Único en todo el catálogo (lo valida `audit_catalog.py`). |
| `category` | string | Sí | Familia principal (una sola). La usan las herramientas de Unity y `inventory_report.py`. No agregar familias sin revisar los lectores. |
| `tags` | string[] | Sí | Clasificaciones múltiples, 1 a 4, del vocabulario cerrado de abajo. Se asignan con `tools/classify_assets.py`; también se pueden ajustar a mano. El buscador y los filtros de `index.html` las usan. |
| `description` | string | Sí | Una o dos oraciones describiendo la pieza y su construcción. |
| `sourceId` | number | Sí | Número de origen en el inventario adjunto original. |
| `type` | string | Sí | `prop`, `modular` o `variante arquitectónica`. |
| `source` | string | Sí | Procedencia del inventario (texto libre). |
| `interactive` | bool | Sí | `true` si el objeto tiene piezas animadas o usables en el juego (puertas, cajones, grifos). |
| `status` | string | Sí | `exportado` cuando tiene FBX y miniatura; `pendiente` mientras no. |
| `dimensions` | number[3] | Sí | Medidas reales X × Y × Z en metros, medidas en Blender. |
| `materials` | string[] | Sí | Nombres legibles de los materiales, en el mismo orden que `materialProfiles`. |
| `lod` | string[] | Sí | Niveles presentes: `LOD0`, `LOD1`, `LOD2`. |
| `animations` | string[] | Sí | Clips registrados, por ejemplo `["Ciclo 1–60"]`; si no hay, `["Sin clips registrados"]`. |
| `blend` | string | Sí | `assets/city-###/model.blend`. |
| `fbx` | string | Sí | `assets/city-###/model.fbx`. Vacío solo si `status` es `pendiente`. |
| `thumbnail` | string | Sí | `assets/city-###/thumbnail.png`. |
| `web` | string | Sí | `assets/city-###/web.glb` para el visor 3D. |
| `urp` | string | Sí | Estado en URP, por ejemplo `importado y validado (U1, paso 39); falta recorrido jugable`. |
| `hdrp` | string | Sí | Igual que `urp` pero para HDRP. |
| `materialProfiles` | object[] | Sí | Un elemento por material (ver abajo). |
| `triangleCount` | number | Sí | Triángulos de LOD0. |
| `triangleCountByLod` | object | Sí | `{"LOD0": n, "LOD1": n, "LOD2": n}`. |
| `quality` | object | Sí | Dictamen técnico (ver abajo). |
| `approvals` | object | Sí | Aprobaciones AAA y realismo (ver abajo). |
| `humanReview` | object | Sí | Estado de la verificación humana (ver abajo). |
| `modelSource` | string | No | Origen del modelo cuando no es procedural, por ejemplo `Poly Haven CC0: https://…`. |
| `variant` | object | No | Solo para `variante arquitectónica` (ver abajo). |

## Campo `tags` — vocabulario cerrado

Máximo 4 por ficha. Se ordenan con el orden canónico de
`tools/classify_assets.py` (`TAG_ORDER`). Contexto (dónde se usa): **Casa, Barrio,
Edificio, Ciudad, Comercio, Interiores, Parque, Plaza, Calle, Avenida**. Elemento
(qué es): **Puertas, Ventanas, Ventanales, Plantas, Vegetación, Jardinería, Bancos, Mobiliario
urbano, Iluminación, Señalización, Residuos, Vehículos, Juegos infantiles, Modular**.
El lote de ambientación suma **Ambientación** y **Suciedad**. Agregar una etiqueta nueva requiere sumarla a `TAG_ORDER` y a las reglas del script.

## Subobjetos

### `approvals`

```json
{ "aaa": "pendiente", "realism": "pendiente" }
```

Valores admitidos: `pendiente`, `aprobado`, `rechazado` (los mismos que valida
`serve_catalog.py`).

### `humanReview`

```json
{
  "status": "pendiente",
  "comment": ""
}
```

`status`: `pendiente`, `sin_observaciones`, `requiere_revision`, `corregido`.
`comment` es obligatorio si el estado es `requiere_revision` (lo valida el servidor).
Opcionalmente, al corregir se agrega `correction`:

```json
{ "date": "2026-11-08", "previousStatus": "requiere_revision", "step": 29, "summary": "Resumen del arreglo" }
```

### `quality`

| Campo | Tipo | Descripción |
|---|---|---|
| `level` | string | `AAA en Blender`, `Corrección visual verificada`, `AAA pendiente de demostrar` o `Sin evaluar`. |
| `reviewed` | bool | Si hubo revisión con criterios escritos. |
| `review` | string | Qué se revisó y con qué evidencia. |
| `date` | string | `YYYY-MM-DD` de la revisión. |
| `result` | string | `Pasa`, `No pasa`, `No demostrado` o `Sin revisar`. |
| `notes` | string | Observaciones técnicas visibles en la ficha. |
| `evidence` | string[] | Rutas relativas a capturas y renders. |

Registro técnico separado de `approvals` (decisión humana) y de `humanReview`.

### `variant` — solo `variante arquitectónica`

```json
{
  "opening": "batiente izquierda",
  "frameWidth": 1.0,
  "frameHeight": 2.18,
  "variantOf": "city-001",
  "leafWidths": [0.88],
  "openThumbnail": "assets/city-541/thumbnail-open.png"
}
```

`variantOf` apunta a la ficha de origen. `leafWidths` es el ancho de cada hoja sin
marco en metros; `measuredLeafWidthsMeters` lo reemplaza si hubo medición nueva.

### `materialProfiles[]` — uno por material

| Campo | Tipo | Descripción |
|---|---|---|
| `name` | string | Nombre legible, igual al de `materials`. |
| `slug` | string | Carpeta de texturas en `Catalogo/textures/<slug>/`. |
| `color` | number[4] | RGBA lineal 0–1 cuando no hay textura; `[1,1,1,1]` si es texturizado. |
| `roughness` | number | 0–1; `-1` cuando lo define la textura. |
| `metallic` | number | 0–1; `-1` cuando lo define la textura. |
| `textured` | bool | Si el material usa mapas. |
| `doubleSided` | bool | Follaje y telas finas. |
| `transparent` | bool | Vidrio y difusores. |
| `alphaClip` | bool | Recorte alfa (hojas). |
| `textures` | object | Rutas relativas (ver abajo); claves ausentes si no aplican. |
| `texelDensity` | number | px por metro contra el mínimo de 1024. |
| `resolution` | number | Lado mayor de los mapas del material. |
| `textureDimensions` | number[2] | Ancho × alto en píxeles. |

Claves de `textures`: `baseColor`, `normal`, `roughness`, `metallic`, `aO`,
`maskMap` (HDRP), `metallicSmoothness` (URP). Vidrio y difusor van sin textura:
se resuelven con `transparent` y parámetros físicos.

## Ejemplo mínimo para un objeto nuevo

```json
{
  "id": "city-571",
  "name": "Banco doble de plaza",
  "category": "Mobiliario urbano",
  "tags": ["Plaza", "Mobiliario urbano", "Bancos"],
  "description": "Banco doble de listones de madera exterior sobre bastidor de hierro galvanizado.",
  "sourceId": 571,
  "type": "prop",
  "source": "Inventario adjunto",
  "interactive": false,
  "status": "exportado",
  "dimensions": [1.8, 0.45, 0.62],
  "materials": ["Madera exterior", "Acero galvanizado"],
  "lod": ["LOD0", "LOD1", "LOD2"],
  "animations": ["Sin clips registrados"],
  "blend": "assets/city-571/model.blend",
  "fbx": "assets/city-571/model.fbx",
  "thumbnail": "assets/city-571/thumbnail.png",
  "web": "assets/city-571/web.glb",
  "urp": "pendiente",
  "hdrp": "pendiente",
  "materialProfiles": [],
  "triangleCount": 0,
  "triangleCountByLod": { "LOD0": 0, "LOD1": 0, "LOD2": 0 },
  "quality": { "level": "Sin evaluar", "reviewed": false, "review": "", "date": "", "result": "Sin revisar", "notes": "", "evidence": [] },
  "approvals": { "aaa": "pendiente", "realism": "pendiente" },
  "humanReview": { "status": "pendiente", "comment": "" }
}
```

La forma de rellenar cada campo (materiales con textura real, LODs decimados,
validación en Blender y Unity) está en el [flujo de assets](FLUJO-DE-ASSETS.md) y
los [criterios AAA](CRITERIOS-AAA.md). Después de editar el manifest a mano correr
`python tools/prepare_catalog.py` para refrescar `catalogo-local.js`.
