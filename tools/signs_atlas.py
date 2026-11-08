"""Atlas de caras de señales (lote PR-B) renderizados en Blender con Workbench (colores planos exactos).

Uso: blender -b --factory-startup --python tools/signs_atlas.py -- <evidencia.json>
Genera dos atlas de 4096 × 4096 (celdas de 1024 px en 4 × 4, fila 0 arriba) en Catalogo/textures/:
  senales_viales: 0 PARE · 1 ceda el paso · 2 prohibido estacionar · 3 contramano · 4 giro obligatorio ·
                  5 zona escolar · 6 altura máxima · 7 prohibido camiones · 8 velocidad máxima 30 · 9 calle sin salida ·
                  10 estacionamiento medido · 11 nomenclador de avenida · 12 salida de emergencia · 13 número de piso ·
                  14 numeración domiciliaria · 15 alerta vecinal
  senales_info:   0 cartel turístico · 1 horarios del parque · 2 plano de senderos · 3 identificación botánica ·
                  4 placa conmemorativa (bronce) · 10/11/14/15 (bloque 2 × 2) mapa urbano público
Densidad: 1024 px por celda; una señal de 0,75 m queda en 1365 px/m (mínimo del proyecto: 1024 px/m).
Textos, nombres y mapas son inventados para el proyecto; pictogramas de la fuente Segoe UI Symbol de Windows.
Colores: RAL de señalización vial (blanco 9016, rojo 3020, azul 5017, amarillo 1023, verde 6024, marrón 8011).
"""
import hashlib
import json
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbr

SIZE = 4096
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT = "C:/Windows/Fonts/arial.ttf"
FONT_SYM = "C:/Windows/Fonts/seguisym.ttf"


def srgb(hexcode):
    c = [int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)


WHITE, RED, BLUE, YELLOW = srgb("EDEBE4"), srgb("B8211F"), srgb("1A4F93"), srgb("F0C419")
GREEN, BROWN, BLACK, ANTHRACITE = srgb("1E8A4C"), srgb("5A3A22"), srgb("1A1A1A"), srgb("2E3236")
BRONZE, BRONZE_LIGHT, BEIGE, PARK = srgb("4A3A26"), srgb("C9A06A"), srgb("D9C9A3"), srgb("2F5D3A")
GRASS, WATER, BLOCK, STREET = srgb("8DB86B"), srgb("6FA3D2"), srgb("D8D2C4"), srgb("F7F5EF")

_fonts = {}


def font(path):
    if path not in _fonts:
        _fonts[path] = bpy.data.fonts.load(path)
    return _fonts[path]


class Canvas:
    """Coordenadas en metros de escena: cada celda mide 1 × 1; el atlas completo 4 × 4 (y hacia arriba)."""

    def __init__(self):
        self.z = 0.0

    def _obj(self, name, data, color):
        obj = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(obj)
        obj.color = (*color, 1)
        self.z += .0005
        obj.location.z = self.z
        return obj

    def poly(self, points, color):
        mesh = bpy.data.meshes.new("p")
        mesh.from_pydata([(x, y, 0) for x, y in points], [], [list(range(len(points)))])
        return self._obj("p", mesh, color)

    def rect(self, x0, y0, x1, y1, color):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color)

    def circle(self, cx, cy, r, color, n=128):
        return self.poly([(cx + r * math.cos(t * math.tau / n), cy + r * math.sin(t * math.tau / n)) for t in range(n)], color)

    def ngon(self, cx, cy, r, sides, color, rot=0.0):
        return self.poly([(cx + r * math.cos(rot + t * math.tau / sides), cy + r * math.sin(rot + t * math.tau / sides)) for t in range(sides)], color)

    def text(self, body, x, y, size, color, face=FONT_BOLD, align="CENTER", valign="CENTER", width=None, spacing=1.0):
        curve = bpy.data.curves.new("t", "FONT")
        curve.body, curve.size, curve.font = body, size, font(face)
        curve.align_x, curve.align_y = align, valign
        curve.space_line = spacing
        if width:
            curve.text_boxes[0].width = width
        obj = self._obj("t", curve, color)
        obj.location.x, obj.location.y = x, y
        return obj

    def bar(self, x0, y0, x1, y1, width, color):
        """Trazo recto de ancho dado (diagonales, flechas)."""
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        return self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)


def origin(cell):
    """Esquina inferior izquierda de una celda (fila 0 arriba)."""
    col, row = cell % 4, cell // 4
    return col, 3 - row


def prohibition(c, cx, cy, slash=True):
    c.circle(cx, cy, .47, RED)
    c.circle(cx, cy, .36, WHITE)
    if slash:
        return lambda: c.bar(cx - .27, cy + .27, cx + .27, cy - .27, .075, RED)
    return lambda: None


def road(c):
    # 0 PARE: octógono rojo con borde blanco.
    x, y = origin(0); cx, cy = x + .5, y + .5
    c.ngon(cx, cy, .5, 8, WHITE, math.pi / 8)
    c.ngon(cx, cy, .47, 8, RED, math.pi / 8)
    c.ngon(cx, cy, .44, 8, WHITE, math.pi / 8)
    c.ngon(cx, cy, .425, 8, RED, math.pi / 8)
    c.text("PARE", cx, cy, .30, WHITE)
    # 1 Ceda el paso: triángulo invertido blanco con borde rojo.
    x, y = origin(1); cx, cy = x + .5, y + .5
    tri = lambda r, col: c.poly([(cx + r * math.cos(a), cy + .14 + r * math.sin(a)) for a in (math.radians(90 + 120 * k) + math.pi for k in range(3))], col)
    tri(.56, WHITE); tri(.53, RED); tri(.37, WHITE)  # vértice inferior dentro de la celda
    # 2 Prohibido estacionar: E tachada.
    x, y = origin(2); cx, cy = x + .5, y + .5
    s = prohibition(c, cx, cy)
    c.text("E", cx, cy, .52, BLACK)
    s()
    # 3 Contramano: círculo rojo con barra blanca.
    x, y = origin(3); cx, cy = x + .5, y + .5
    c.circle(cx, cy, .49, WHITE); c.circle(cx, cy, .47, RED)
    c.rect(cx - .33, cy - .075, cx + .33, cy + .075, WHITE)
    # 4 Giro obligatorio a la derecha: círculo azul, flecha blanca.
    x, y = origin(4); cx, cy = x + .5, y + .5
    c.circle(cx, cy, .49, WHITE); c.circle(cx, cy, .47, BLUE)
    c.rect(cx - .17, cy - .30, cx - .05, cy + .06, WHITE)
    c.rect(cx - .17, cy - .04, cx + .12, cy + .08, WHITE)
    c.poly([(cx + .10, cy + .17), (cx + .30, cy + .02), (cx + .10, cy - .13)], WHITE)
    # 5 Zona escolar: rombo amarillo con niños.
    x, y = origin(5); cx, cy = x + .5, y + .5
    c.ngon(cx, cy, .5, 4, BLACK, 0); c.ngon(cx, cy, .47, 4, YELLOW, 0); c.ngon(cx, cy, .43, 4, BLACK, 0); c.ngon(cx, cy, .415, 4, YELLOW, 0)
    c.text("\U0001F6B8", cx, cy + .04, .42, BLACK, FONT_SYM)
    c.text("ESCUELA", cx, cy - .22, .075, BLACK)
    # 6 Altura máxima 3,5 m.
    x, y = origin(6); cx, cy = x + .5, y + .5
    s = prohibition(c, cx, cy, slash=False)
    c.text("3,5 m", cx, cy, .19, BLACK)
    c.poly([(cx - .07, cy + .30), (cx + .07, cy + .30), (cx, cy + .19)], BLACK)
    c.poly([(cx - .07, cy - .30), (cx + .07, cy - .30), (cx, cy - .19)], BLACK)
    # 7 Prohibido camiones.
    x, y = origin(7); cx, cy = x + .5, y + .5
    s = prohibition(c, cx, cy)
    c.text("\U0001F69A", cx, cy + .02, .78, BLACK, FONT_SYM)
    s()
    # 8 Velocidad máxima 30.
    x, y = origin(8); cx, cy = x + .5, y + .5
    prohibition(c, cx, cy, slash=False)
    c.text("30", cx, cy - .01, .40, BLACK)
    # 9 Calle sin salida: cuadrado azul con T.
    x, y = origin(9); cx, cy = x + .5, y + .5
    c.rect(x + .01, y + .01, x + .99, y + .99, WHITE); c.rect(x + .04, y + .04, x + .96, y + .96, BLUE)
    c.rect(cx - .08, y + .14, cx + .08, y + .70, WHITE)
    c.rect(cx - .28, y + .70, cx + .28, y + .84, RED)
    # 10 Estacionamiento medido (0,60 × 0,90 m, retrato).
    x, y = origin(10); x0 = x + (1 - .6667) / 2
    c.rect(x0, y, x0 + .6667, y + 1, WHITE); c.rect(x0 + .02, y + .02, x0 + .6467, y + .98, BLUE)
    c.text("E", x0 + .3333, y + .67, .42, WHITE)
    c.text("MEDIDO", x0 + .3333, y + .38, .085, WHITE)
    c.text("Lun a Vie 8 a 20 h\nSáb 8 a 13 h", x0 + .3333, y + .20, .048, WHITE, FONT, spacing=1.1)
    # 11 Nomenclador de avenida (1,00 × 0,25 m): franja centrada en la celda.
    x, y = origin(11); y0 = y + .375
    c.rect(x, y0, x + 1, y0 + .25, ANTHRACITE)
    c.rect(x + .008, y0 + .008, x + .992, y0 + .242, WHITE)
    c.rect(x + .014, y0 + .014, x + .986, y0 + .236, ANTHRACITE)
    c.text("AV. DE LOS ÁRBOLES", x + .44, y0 + .125, .075, WHITE)
    c.rect(x + .86, y0 + .03, x + .865, y0 + .22, WHITE)
    c.text("1200\n1300", x + .925, y0 + .125, .045, WHITE, spacing=1.0)
    # 12 Salida de emergencia (0,40 × 0,20 m).
    x, y = origin(12); y0 = y + .25
    c.rect(x, y0, x + 1, y0 + .5, GREEN)
    c.text("\U0001F3C3", x + .20, y0 + .25, .36, WHITE, FONT_SYM)
    c.rect(x + .40, y0 + .06, x + .405, y0 + .44, WHITE)
    c.text("SALIDA", x + .60, y0 + .30, .12, WHITE)
    c.text("\u2794", x + .88, y0 + .25, .26, WHITE, FONT_SYM)
    c.text("EXIT", x + .60, y0 + .13, .07, WHITE)
    # 13 Número de piso (0,25 × 0,25 m).
    x, y = origin(13); cx, cy = x + .5, y + .5
    c.rect(x, y, x + 1, y + 1, ANTHRACITE)
    c.text("3", cx, cy + .08, .62, WHITE)
    c.text("PISO", cx, y + .14, .13, WHITE)
    # 14 Numeración domiciliaria (0,20 × 0,12 m): esmalte blanco con filete azul.
    x, y = origin(14); y0 = y + .2
    c.rect(x, y0, x + 1, y0 + .6, BLUE); c.rect(x + .04, y0 + .04, x + .96, y0 + .56, WHITE)
    c.rect(x + .07, y0 + .07, x + .93, y0 + .53, BLUE); c.rect(x + .085, y0 + .085, x + .915, y0 + .515, WHITE)
    c.text("1458", x + .5, y0 + .30, .30, BLUE)
    # 15 Alerta vecinal (0,60 × 0,40 m).
    x, y = origin(15); y0 = y + (1 - .6667) / 2
    c.rect(x, y0, x + 1, y0 + .6667, YELLOW)
    c.rect(x + .03, y0 + .03, x + .97, y0 + .6367, BLACK); c.rect(x + .045, y0 + .045, x + .955, y0 + .6217, YELLOW)
    c.text("ALERTA VECINAL", x + .5, y0 + .52, .10, BLACK)
    c.rect(x + .1, y0 + .44, x + .9, y0 + .45, BLACK)
    c.text("Barrio protegido\npor sus vecinos", x + .5, y0 + .30, .065, BLACK, spacing=1.1)
    c.text("Ante una emergencia llame al 911", x + .5, y0 + .11, .042, BLACK, FONT)


def info(c):
    # 0 Cartel turístico (0,90 × 0,60 m).
    x, y = origin(0); y0 = y + (1 - .6667) / 2
    c.rect(x, y0, x + 1, y0 + .6667, WHITE); c.rect(x + .015, y0 + .015, x + .985, y0 + .6517, BROWN)
    c.text("CENTRO HISTÓRICO", x + .45, y0 + .50, .085, WHITE)
    c.text("Museo de la Ciudad  ·  Catedral", x + .45, y0 + .36, .05, WHITE, FONT)
    c.text("Plaza Mayor  ·  Mercado", x + .45, y0 + .28, .05, WHITE, FONT)
    c.text("\u2794", x + .86, y0 + .44, .20, WHITE, FONT_SYM)
    c.text("350 m", x + .86, y0 + .25, .06, WHITE)
    c.rect(x + .06, y0 + .10, x + .94, y0 + .105, WHITE)
    c.text("\U0001F6B6 6 min", x + .25, y0 + .06, .045, WHITE, FONT_SYM)
    c.text("\U0001F6B2 2 min", x + .70, y0 + .06, .045, WHITE, FONT_SYM)
    # 1 Horarios del parque (0,60 × 0,80 m).
    x, y = origin(1); x0, h = x + .125, 1.0
    c.rect(x0, y, x0 + .75, y + h, PARK); c.rect(x0 + .02, y + .02, x0 + .73, y + h - .02, BEIGE); c.rect(x0 + .035, y + .035, x0 + .715, y + h - .035, PARK)
    c.text("PARQUE\nMUNICIPAL", x0 + .375, y + .82, .075, WHITE, spacing=1.0)
    c.rect(x0 + .08, y + .70, x0 + .67, y + .705, BEIGE)
    lines = ["HORARIO", "Lunes a viernes  7 a 21 h", "Sábados y domingos  8 a 22 h", "", "Prohibido el ingreso de", "vehículos a motor", "Mascotas con correa", "Cuidemos el parque"]
    for k, line in enumerate(lines):
        c.text(line, x0 + .375, y + .64 - k * .07, .055 if k == 0 else .040, WHITE if k else BEIGE, FONT_BOLD if k == 0 else FONT)
    # 2 Plano de senderos (1,00 × 0,70 m).
    x, y = origin(2); y0 = y + .15
    rng = random.Random(403)
    c.rect(x, y0, x + 1, y0 + .7, PARK); c.rect(x + .015, y0 + .015, x + .985, y0 + .685, GRASS)
    c.poly([(x + .55 + .12 * math.cos(t / 40 * math.tau) * (1 + .15 * math.sin(3 * t / 40 * math.tau)),
             y0 + .40 + .08 * math.sin(t / 40 * math.tau)) for t in range(40)], WATER)
    for k in range(5):  # senderos curvos
        pts = []
        sx, sy = x + .05 + k * .02, y0 + .1 + k * .12
        for t in range(22):
            pts.append((sx + t * .039, sy + .06 * math.sin(t * .35 + k)))
        pts = [(px, min(max(py, y0 + .04), y0 + .66)) for px, py in pts if px < x + .95]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            c.bar(ax, ay, bx, by, .012, BEIGE)
    for k in range(30):  # copas de árboles
        c.circle(x + rng.uniform(.05, .95), y0 + rng.uniform(.06, .64), rng.uniform(.012, .025), PARK, 16)
    c.circle(x + .30, y0 + .32, .025, RED)
    c.rect(x + .22, y0 + .255, x + .38, y0 + .285, WHITE); c.text("Usted está aquí", x + .30, y0 + .27, .024, BLACK)
    c.rect(x + .70, y0 + .55, x + .97, y0 + .67, WHITE)
    c.text("PLANO DE SENDEROS", x + .835, y0 + .62, .022, BLACK)
    c.text("Lago  ·  Rosaleda  ·  Mirador", x + .835, y0 + .58, .016, BLACK, FONT)
    # 3 Identificación botánica (0,30 × 0,20 m).
    x, y = origin(3); y0 = y + (1 - .6667) / 2
    c.rect(x, y0, x + 1, y0 + .6667, PARK); c.rect(x + .03, y0 + .03, x + .97, y0 + .6367, BEIGE)
    c.text("Jacarandá", x + .5, y0 + .50, .12, PARK)
    c.text("Jacaranda mimosifolia", x + .5, y0 + .36, .065, BLACK, "C:/Windows/Fonts/ariali.ttf")
    c.text("Familia: Bignoniáceas\nOrigen: Sudamérica  ·  Florece en primavera", x + .5, y0 + .17, .045, BLACK, FONT, spacing=1.15)
    # 4 Placa conmemorativa de bronce (0,60 × 0,40 m): letras en relieve más claras.
    x, y = origin(4); y0 = y + (1 - .6667) / 2
    c.rect(x, y0, x + 1, y0 + .6667, BRONZE_LIGHT); c.rect(x + .03, y0 + .03, x + .97, y0 + .6367, BRONZE)
    c.rect(x + .05, y0 + .05, x + .95, y0 + .6167, BRONZE_LIGHT); c.rect(x + .056, y0 + .056, x + .944, y0 + .6107, BRONZE)
    c.text("PLAZA DE LOS VECINOS", x + .5, y0 + .51, .075, BRONZE_LIGHT)
    c.text("Este espacio fue recuperado\npor la comunidad del barrio\ny la Municipalidad", x + .5, y0 + .33, .052, BRONZE_LIGHT, spacing=1.15)
    c.text("12 de octubre de 2024", x + .5, y0 + .13, .045, BRONZE_LIGHT)
    # Bloque 2 × 2 (celdas 10, 11, 14 y 15): mapa urbano público de 1,20 × 1,60 m (retrato 0,75 × 1).
    bx, by = 2.0, 0.0
    x0, w = bx + (2 - 1.5) / 2, 1.5
    c.rect(x0, by, x0 + w, by + 2, ANTHRACITE)
    c.rect(x0 + .03, by + .30, x0 + w - .03, by + 1.80, STREET)
    rng = random.Random(307)
    for i in range(9):  # manzanas de la cuadrícula
        for j in range(11):
            ux, uy = x0 + .05 + i * .158, by + .32 + j * .132
            if (i, j) in {(3, 4), (4, 4), (3, 5), (4, 5)}:
                c.rect(ux, uy, ux + .145, uy + .12, GRASS)
            elif not (j == 8 and i < 9):
                c.rect(ux, uy, ux + .145, uy + .12, BLOCK)
    c.rect(x0 + .03, by + 1.39, x0 + w - .03, by + 1.43, WATER)  # arroyo
    c.bar(x0 + .03, by + .40, x0 + w - .03, by + 1.70, .04, srgb("F2D06B"))  # avenida diagonal
    c.circle(x0 + .66, by + .93, .035, RED); c.circle(x0 + .66, by + .93, .015, WHITE)
    c.text("USTED ESTÁ AQUÍ", x0 + .66, by + .86, .035, RED)
    c.text("MAPA DEL BARRIO", x0 + w / 2, by + 1.90, .09, WHITE)
    c.text("Calles  ·  Paradas  ·  Servicios", x0 + w / 2, by + 1.84, .035, WHITE, FONT)
    legend = [("\U0001F68C", "Parada de colectivo"), ("\U0001F6B2", "Bicicletas públicas"), ("\u267F", "Acceso accesible"), ("\U0001F6BB", "Baños públicos")]
    for k, (glyph, label) in enumerate(legend):
        c.text(glyph, x0 + .12 + (k % 2) * .70, by + .20 - (k // 2) * .10, .06, WHITE, FONT_SYM)
        c.text(label, x0 + .18 + (k % 2) * .70, by + .20 - (k // 2) * .10, .035, WHITE, FONT, align="LEFT")


def render(name, draw):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _fonts.clear()  # las fuentes cargadas se pierden al reiniciar la escena
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "FLAT"
    scene.display.shading.color_type = "OBJECT"
    scene.display.render_aa = "32"
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Fondo")
    scene.world.color = srgb("808080")
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    cam_data = bpy.data.cameras.new("Cámara")
    cam_data.type, cam_data.ortho_scale = "ORTHO", 4
    cam = bpy.data.objects.new("Cámara", cam_data)
    scene.collection.objects.link(cam)
    cam.location = (2, 2, 5)
    scene.camera = cam
    draw(Canvas())
    out = pbr.TEXTURES / name
    out.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out / f"{name}_BaseColor.png")
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    return out


def maps(name, out, bronze_cells=()):
    """Mapas PBR: lámina retrorreflectiva (rugosidad 0,32), suciedad leve de ambientCG; bronce metálico donde corresponde."""
    color = pbr._read(out / f"{name}_BaseColor.png", SIZE)
    h, w = color.shape[:2]
    ones = np.ones((h, w), dtype=np.float32)
    rough = ones * .32
    metal = ones * 0
    for cell in bronze_cells:
        col, row = cell % 4, cell // 4
        ys, xs = slice(h - (row + 1) * h // 4, h - row * h // 4), slice(col * w // 4, (col + 1) * w // 4)
        # Relieve pulido (letras y marco claros) = metal; fondo con pátina oscura = no metálico y más rugoso.
        lum = color[ys, xs, :3].mean(-1)
        polished = np.clip((lum - .25) / .15, 0, 1)
        metal[ys, xs], rough[ys, xs] = polished, .62 - .32 * polished
    rgb, rough, metal = pbr._apply_wear(color[..., :3], rough, metal, (.30, 0.0), SIZE, h, w)
    smooth = 1 - rough
    gray = lambda m: np.dstack([m, m, m, ones])
    data = {"BaseColor": np.dstack([rgb, ones]), "Normal": np.dstack([ones * .5, ones * .5, ones, ones]), "Roughness": gray(rough),
            "Metallic": gray(metal), "AO": gray(ones), "MaskMap": np.dstack([metal, ones, ones, smooth]),
            "MetallicSmoothness": np.dstack([metal, metal, metal, smooth])}
    for key, d in data.items():
        pbr._write(out / f"{name}_{key}.png", d)
    files = {k: f"textures/{name}/{name}_{k}.png" for k in pbr.MAPS}
    return {"slug": name, "resolucion": [SIZE, SIZE], "celda_px": SIZE // 4, "archivos": files,
            "sha256": {Path(r).name: hashlib.sha256((pbr.ROOT / "Catalogo" / r).read_bytes()).hexdigest() for r in files.values()}}


def main():
    evidence = sys.argv[sys.argv.index("--") + 1]
    records = [maps("senales_viales", render("senales_viales", road)),
               maps("senales_info", render("senales_info", info), bronze_cells=(4,))]
    Path(evidence).write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ATLAS OK")


if __name__ == "__main__":
    main()
