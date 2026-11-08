"""Atlas de impresos para el quiosco (revistas y diarios) renderizado en Blender. Paso 11.

Uso: blender -b --factory-startup --python tools/print_atlas.py -- <evidencia.json>
Genera Catalogo/textures/impresos/impresos_<mapa>.png (2048 × 2048, celdas de 512 px en 4 × 4):
  0–11 tapas de revista · 12–13 portadas de diario · 14 cantos de pila de papel · 15 papel liso.
Las tapas y portadas ocupan el rectángulo izquierdo 0,75 × 1 de su celda (proporción real 21 × 28 cm).
Títulos, textos y diseño son genéricos e inventados para este proyecto; las fotos salen de las texturas
CC0 ya registradas en el paso 4 (plantas de Poly Haven, maderas y hormigón de ambientCG).
"""
import hashlib
import json
import random
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbr

OUT = pbr.TEXTURES / "impresos"
SIZE = 2048
TITLES = ["CIUDAD", "HOGAR", "JARDÍN", "PLAZAS", "BARRIOS", "COCINA", "DECO", "DESCANSO", "CASA", "NIÑOS", "OBRA", "NOCHE"]
LINES = ["Especial de verano", "Guía de barrios", "Entrevista exclusiva", "Las mejores recetas", "Rutas de fin de semana",
         "Todo sobre el clásico", "Cómo ahorrar energía", "Plantas de interior", "Estrenos del mes", "Tendencias 2026",
         "Casas con historia", "Probamos 10 modelos", "Dormir mejor", "Café de especialidad", "Mapas y escapadas"]
PAPERS = ["EL DIARIO DEL BARRIO", "LA CRÓNICA URBANA"]
HEADLINES = [("Nueva línea de colectivos", "une el centro con el parque"), ("La plaza renueva sus juegos", "y suma árboles nativos")]
# Fotos de tapa: renders propios del proyecto (paso 9), uno por tema de revista.
REVIEW = pbr.ROOT / "Catalogo" / "registro" / "evidencias" / "paso-07-revision"
PHOTOS = [REVIEW / f"{i}-general.png" for i in ("city-273", "city-029", "city-298", "city-477", "city-176", "city-041",
                                                 "city-066", "city-064", "city-001", "city-474", "city-486", "city-177")]
NEWS_PHOTOS = [REVIEW / "city-273-cerca.png", REVIEW / "city-477-general.png"]
PALETTE = [(.80, .10, .08), (.05, .20, .55), (.95, .75, .10), (.10, .45, .25), (.10, .10, .12), (.92, .92, .90),
           (.55, .10, .45), (.95, .45, .10), (.10, .55, .65), (.75, .70, .60), (.20, .20, .35), (.85, .20, .35)]


def emission(name, color=None, image=None, uv_scale=(1.0, 1.0), uv_offset=(0, 0), gray=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    links.new(em.outputs["Emission"], out.inputs["Surface"])
    if image:
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(image), check_existing=True)
        coord = nodes.new("ShaderNodeTexCoord")
        mapping = nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1)
        mapping.inputs["Location"].default_value = (*uv_offset, 0)
        links.new(coord.outputs["UV"], mapping.inputs["Vector"])
        links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
        color_out = tex.outputs["Color"]
        if gray:
            bw = nodes.new("ShaderNodeRGBToBW")
            links.new(color_out, bw.inputs["Color"])
            color_out = bw.outputs["Val"]
        links.new(color_out, em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = (*color, 1)
    return mat


def plane(x, y, w, h, mat, z=0.0):
    """Rectángulo con esquina superior izquierda en (x, y), en metros de escena (1 m = 1 celda)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x + w / 2, y - h / 2, z))
    obj = bpy.context.object
    obj.scale = (w, h, 1)
    obj.data.materials.append(mat)
    return obj


def text(body, x, y, size, color, z=.01, align="LEFT", width=None):
    bpy.ops.object.text_add(location=(x, y, z))
    obj = bpy.context.object
    obj.data.body = body
    obj.data.size = size
    obj.data.align_x = align
    obj.data.align_y = "TOP"
    if width:
        obj.data.text_boxes[0].width = width
    obj.data.materials.append(emission("texto", color))
    return obj


def cell_origin(index):
    col, row = index % 4, index // 4
    return col * 1.0, 4.0 - row * 1.0  # esquina superior izquierda


def magazine(index, rng):
    x0, y0 = cell_origin(index)
    w = .75
    bg = PALETTE[index % len(PALETTE)]
    light = sum(bg) / 3 > .55
    ink = (.05, .05, .06) if light else (.97, .97, .95)
    plane(x0, y0, w, 1, emission("fondo", bg))
    photo = PHOTOS[index % len(PHOTOS)]
    # Recorte centrado del render 16:10 al recuadro de foto (0,69 × 0,62 m de escena).
    sx = (.69 / .62) / 1.6 * .85
    plane(x0 + .03, y0 - .20, w - .06, .62, emission("foto", image=photo, uv_scale=(sx, .85),
                                                         uv_offset=((1 - sx) / 2, .08)), z=.005)
    text(TITLES[index], x0 + w / 2, y0 - .03, .135, ink, align="CENTER")
    for k, line in enumerate(rng.sample(LINES, 3)):
        text(line, x0 + .05, y0 - .84 - k * .045, .032, ink, z=.02)
    text(f"Nº {rng.randint(120, 480)} · $ {rng.randint(9, 29) * 100}", x0 + .05, y0 - .17, .026, ink, z=.02)
    plane(x0 + w - .17, y0 - .90, .13, .07, emission("blanco", (.97, .97, .97)), z=.015)
    for b in range(22):
        if rng.random() < .65:
            plane(x0 + w - .165 + b * .0055, y0 - .905, .003, .055, emission("barra", (.02, .02, .02)), z=.02)


def newspaper(index, which):
    x0, y0 = cell_origin(index)
    w = .75
    paper = (.86, .85, .80)
    ink = (.08, .08, .09)
    plane(x0, y0, w, 1, emission("papel", paper))
    text(PAPERS[which], x0 + w / 2, y0 - .03, .055, ink, align="CENTER")
    plane(x0 + .03, y0 - .105, w - .06, .004, emission("filete", ink), z=.01)
    text("Martes 6 de noviembre de 2026 · Edición de la tarde", x0 + .03, y0 - .115, .016, ink)
    a, b = HEADLINES[which]
    text(a, x0 + .03, y0 - .15, .048, ink)
    text(b, x0 + .03, y0 - .205, .048, ink)
    plane(x0 + .03, y0 - .27, .42, .30, emission("foto", image=NEWS_PHOTOS[which], uv_scale=((.42 / .30) / 1.6, 1.0),
                                                  uv_offset=((1 - (.42 / .30) / 1.6) / 2, 0), gray=True), z=.005)
    rng = random.Random(which)
    # Columnas de texto: renglones de largo variable, como texto impreso visto a distancia de lectura.
    for col, (cx, top, bottom) in enumerate([(x0 + .03, y0 - .59, y0 - .97), (x0 + .48, y0 - .27, y0 - .97),
                                            (x0 + .03 + .225, y0 - .59, y0 - .97)]):
        width = .2 if col != 1 else .24
        yy = top
        while yy > bottom:
            if rng.random() < .07:
                yy -= .02
                continue
            plane(cx, yy, width * rng.uniform(.7, 1.0) if rng.random() < .15 else width, .0065, emission("renglón", (.25, .25, .26)), z=.01)
            yy -= .014


def page_edges(index):
    x0, y0 = cell_origin(index)
    rng = random.Random(14)
    plane(x0, y0, 1, 1, emission("canto", (.80, .79, .74)))
    yy = y0
    while yy > y0 - 1:
        h = rng.uniform(.002, .006)
        plane(x0, yy, 1, h, emission("línea", (.55, .54, .50)), z=.01)
        yy -= rng.uniform(.008, .02)


def main():
    evidence = sys.argv[sys.argv.index("--") + 1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(297)
    for i in range(12):
        magazine(i, rng)
    newspaper(12, 0)
    newspaper(13, 1)
    page_edges(14)
    plane(3.0, 1.0, 1, 1, emission("papel liso", (.88, .87, .83)))
    cam_data = bpy.data.cameras.new("Cámara atlas")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 4
    cam = bpy.data.objects.new("Cámara atlas", cam_data)
    scene.collection.objects.link(cam)
    cam.location = (2, 2, 5)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    OUT.mkdir(parents=True, exist_ok=True)
    color_path = OUT / "impresos_BaseColor.png"
    scene.render.filepath = str(color_path)
    scene.render.image_settings.file_format = "PNG"
    pbr.enable_gpu(scene)
    bpy.ops.render.render(write_still=True)
    # Mapas derivados: tapas brillantes (rugosidad 0,32) y papel de diario mate (0,78); sin metal ni relieve.
    ones = np.ones((SIZE, SIZE), dtype=np.float32)
    # En Blender la fila 0 de píxeles es la de abajo: la fila inferior de celdas (diarios, cantos, papel) queda mate.
    rough = ones * .78
    rough[SIZE // 4:, :] = .32
    smooth = 1 - rough
    zero = ones * 0
    maps = {"Normal": np.dstack([ones * .5, ones * .5, ones, ones]), "Roughness": np.dstack([rough, rough, rough, ones]),
            "Metallic": np.dstack([zero, zero, zero, ones]), "AO": np.dstack([ones, ones, ones, ones]),
            "MaskMap": np.dstack([zero, ones, ones, smooth]), "MetallicSmoothness": np.dstack([zero, zero, zero, smooth])}
    for key, data in maps.items():
        pbr._write(OUT / f"impresos_{key}.png", data)
    files = {k: f"textures/impresos/impresos_{k}.png" for k in pbr.MAPS}
    record = {"slug": "impresos", "nombre": "Impresos (revistas y diarios)", "origen": "Generado en Blender (tools/print_atlas.py)",
              "resolucion": [SIZE, SIZE], "celdas": "4 × 4 de 512 px; 0–11 revistas, 12–13 diarios, 14 cantos, 15 papel",
              "textos": "inventados y genéricos", "fotos": [str(p.relative_to(pbr.ROOT)) for p in PHOTOS + NEWS_PHOTOS],
              "archivos": files, "sha256": {Path(r).name: hashlib.sha256((pbr.ROOT / "Catalogo" / r).read_bytes()).hexdigest() for r in files.values()}}
    Path(evidence).write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ATLAS", color_path)


main()
