"""Lote PR-I (edificios completos). Paso 37: viviendas del barrio y edificios públicos y comerciales de la ciudad
(34 IDs, 161–165 y 241–269).

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Son envolventes exteriores para escenario urbano (sin interior),
con fachadas por pisos, ventanas con marco y vidrio, planta baja con acceso y cartel, y azotea con equipos.
Nombres y leyendas genéricos, sin instituciones ni marcas reales.
"""
import math
import random

import bpy
from mathutils import Vector, Matrix

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, lathe, loft, cutter_box, cut, merge, finish, handle_bar
from furniture import text_mesh
from neighborhood import extrude_y, torus, joined_cutter, moved, fabric, shrub
from roads import prism

M = pbr.get

DESCRIPTIONS = {
    161: "Casa unifamiliar de una planta con techo a dos aguas de tejas, galería, ventanas con postigos, chimenea y vereda.",
    162: "Dúplex de dos plantas apareado con balcones, techo de chapa, cocheras y accesos independientes.",
    163: "Edificio residencial de planta baja y tres pisos de ladrillo con balcones, hall de acceso y azotea.",
    164: "Garaje independiente de mampostería con portón levadizo, puerta lateral y techo de losa.",
    165: "Cochera semicubierta de estructura metálica con techo de policarbonato y piso de hormigón.",
    241: "Municipalidad de tres plantas con pórtico de columnas, escalinata, reloj, mástiles y cartel genérico.",
    242: "Hospital de cinco plantas con guardia, marquesina de ambulancias, cruz roja, helipuerto y equipos.",
    243: "Clínica privada de cuatro plantas con muro cortina, acceso con marquesina y cartel genérico.",
    244: "Escuela de dos plantas con patio cercado, galería, mástil y cartel de escuela.",
    245: "Universidad de cuatro plantas con hall vidriado, escalinata, aulas en fachada y cartel genérico.",
    246: "Biblioteca pública de dos plantas con ventanal de lectura, columnas y cartel genérico.",
    247: "Comisaría de dos plantas con acceso controlado, mástil, balizas y cartel.",
    248: "Cuartel de bomberos con tres portones, torre de prácticas y cartel.",
    249: "Estación de tren con edificio de pasajeros, reloj, andén con techo y cartel de estación.",
    250: "Terminal de autobuses con nave de dársenas techada, edificio de boletería y cartel.",
    251: "Aeropuerto regional con terminal de muro cortina, torre de control, mangas y cartel.",
    252: "Museo de dos plantas con fachada de piedra, pórtico, escalinata y banderolas.",
    253: "Teatro con fachada clásica, marquesina luminosa, columnas y cartelera.",
    254: "Cine multisala con fachada ciega, marquesina iluminada, carteleras y boletería.",
    255: "Estadio de fútbol con tribunas en anillo, cancha, techos, torres de iluminación y accesos.",
    256: "Polideportivo con nave de techo curvo, accesos, ventanas altas y cartel.",
    257: "Natatorio municipal con nave de bóveda vidriada, muros y cartel.",
    258: "Centro comercial de dos plantas con muro cortina, cartelería, accesos y estacionamiento en techo.",
    259: "Supermercado con fachada de chapa, acceso vidriado, marquesina y cartel.",
    260: "Farmacia en esquina con vidrieras, cruz verde luminosa y toldo.",
    261: "Sucursal bancaria con fachada de piedra y vidrio, acceso y cajeros.",
    262: "Cajero automático en gabinete exterior con pantalla, teclado, lector, visera y cartel.",
    263: "Oficina de correos con fachada de ladrillo, acceso, buzón y cartel.",
    264: "Hotel de diez plantas con marquesina de acceso, balcones, cartel en altura y equipos.",
    265: "Restaurante de una planta con ventanales, toldo, terraza con mesas y cartel.",
    266: "Cafetería en planta baja con vidrieras, toldo, mesas en vereda y cartel.",
    267: "Estación de servicio con marquesina, islas de surtidores, tienda y pilón de precios.",
    268: "Taller mecánico con dos portones, oficina, cartel y elevador visible.",
    269: "Estacionamiento multinivel de cuatro niveles con rampas, barandas, escalera y cartel.",
}


# --------------------------------------------------------------------------- generador de fachadas

def _window(x, y, z, w, h, facing, frame="acero_grafito", glass="vidrio_gris", sill=True):
    """Ventana sobre la cara cuyo normal es facing (±1 en Y si axis='y'). Devuelve las piezas (sin unir)."""
    n = facing
    parts = [box("Vidrio", (x, y + n * .005, z), (w - .08, .02, h - .08), M(glass), bevel=.002),
             box("Marco", (x, y + n * .02, z + h / 2 - .03), (w, .04, .06), M(frame), bevel=.004),
             box("Marco", (x, y + n * .02, z - h / 2 + .03), (w, .04, .06), M(frame), bevel=.004),
             box("Marco", (x - w / 2 + .03, y + n * .02, z), (.06, .04, h), M(frame), bevel=.004),
             box("Marco", (x + w / 2 - .03, y + n * .02, z), (.06, .04, h), M(frame), bevel=.004)]
    if sill:
        parts.append(box("Alféizar", (x, y + n * .05, z - h / 2 - .03), (w + .10, .10, .05), M("granito"), bevel=.006))
    return parts


def _place_side(obj, side, W, D):
    """Lleva un grupo armado sobre el plano y = 0 (mirando a −Y) a la cara indicada del volumen W × D."""
    bpy.context.view_layer.update()
    angle, offset = {"front": (0.0, (0, -D / 2)), "back": (math.pi, (0, D / 2)),
                     "left": (-math.pi / 2, (-W / 2, 0)), "right": (math.pi / 2, (W / 2, 0))}[side]
    obj.matrix_world = Matrix.Translation((offset[0], offset[1], 0)) @ Matrix.Rotation(angle, 4, "Z") @ obj.matrix_world
    return obj


def _facade_windows(W, D, z0, floors, fh, win_w, win_h, spacing, sides=("front", "back", "left", "right"), frame="acero_grafito", glass="vidrio_gris", sill=True, skip=None):
    groups = []
    for side in sides:
        parts = []
        length = W if side in ("front", "back") else D
        n = max(1, int((length - .8) // spacing))
        x0 = -(n - 1) * spacing / 2
        for f in range(floors):
            z = z0 + f * fh + fh * .55
            for i in range(n):
                if skip and skip(side, f, i, n):
                    continue
                parts += _window(x0 + i * spacing, 0, z, win_w, win_h, -1, frame, glass, sill)
        if parts:
            groups.append(_place_side(merge("Ventanas", parts), side, W, D))
    return groups


def _volume(W, D, H, mat, z0=0.0, bevel=.02, name="Volumen"):
    return box(name, (0, 0, z0 + H / 2), (W, D, H), M(mat), bevel=bevel)


def _parapet(W, D, H, mat, h=.9, t=.20):
    parts = [box("Parapeto", (0, -D / 2 + t / 2, H + h / 2), (W, t, h), M(mat), bevel=.01),
             box("Parapeto", (0, D / 2 - t / 2, H + h / 2), (W, t, h), M(mat), bevel=.01),
             box("Parapeto", (-W / 2 + t / 2, 0, H + h / 2), (t, D - 2 * t, h), M(mat), bevel=.01),
             box("Parapeto", (W / 2 - t / 2, 0, H + h / 2), (t, D - 2 * t, h), M(mat), bevel=.01),
             box("Babeta", (0, 0, H + h + .03), (W + .06, D + .06, .06), M("granito"), bevel=.006)]
    b = merge("Parapeto", parts[:4])
    cut(b, cutter_box((0, 0, H + h / 2 + .2), (W - 2 * t, D - 2 * t, h + 1)))
    box("Membrana", (0, 0, H + .02), (W - 2 * t, D - 2 * t, .04), M("asfalto"), bevel=0)
    return b


def _rooftop(W, D, H, rng, units=3, tank=True):
    parts = []
    for k in range(units):
        x, y = rng.uniform(-W / 3, W / 3), rng.uniform(-D / 4, D / 3)
        parts.append(box("Equipo de aire", (x, y, H + .45), (1.2, .8, .9), M("esmalte_blanco"), bevel=.02))
        parts.append(cylinder("Ventilador", (x, y, H + .91), .32, .03, M("acero_grafito"), 32, bevel=.006))
    if tank:
        x, y = W / 2 - 2.0, D / 2 - 2.0
        parts.append(box("Sala de máquinas", (x, y, H + 1.4), (2.6, 2.6, 2.8), M("revoque"), bevel=.02))
        parts.append(lathe("Tanque", [(0, 0), (1.0, 0), (1.0, 1.4), (0, 1.5)], M("plastico_negro"), (x, y, H + 2.8), segments=32))
    return merge("Azotea", parts) if parts else None


def _sign(text, x, y, z, w, h, bg="esmalte_azul", fg="esmalte_blanco", facing=-1, depth=.12):
    rot = (math.pi / 2, 0, 0 if facing < 0 else math.pi)
    parts = [box("Cartel", (x, y + facing * depth / 2, z), (w, depth, h), M(bg), bevel=.02),
             text_mesh("Leyenda", text, (x, y + facing * (depth + .004), z), h * .45, M(fg), rotation=rot, depth=.01)]
    return merge("Cartel", parts)


def _entrance(x, y, w, h, facing=-1, mat="acero_grafito"):
    parts = [box("Puerta de vidrio", (x, y + facing * .01, h / 2 + .1), (w, .03, h), M("vidrio"), bevel=.004)]
    for xx in (x - w / 2, x, x + w / 2):
        parts.append(box("Parante", (xx, y + facing * .03, h / 2 + .1), (.06, .06, h), M(mat), bevel=.004))
    parts.append(box("Dintel", (x, y + facing * .03, h + .13), (w + .06, .06, .08), M(mat), bevel=.004))
    parts.append(box("Umbral", (x, y + facing * .30, .05), (w + .6, .60, .10), M("granito"), bevel=.006))
    for s in (-1, 1):
        parts.append(handle_bar("Tirador", (x + s * .12, y + facing * .05, .90), (x + s * .12, y + facing * .05, 1.40), .04, .014, M("cromo"), axis="-y" if facing < 0 else "+y"))
    return merge("Acceso", parts)


def _sidewalk(W, D, margin=1.5):
    return box("Vereda", (0, -D / 2 - margin / 2, .05), (W + 2 * margin, margin, .10), M("hormigon_vereda"), bevel=.006)


def _flagpoles(xs, y, h=8.0):
    for x in xs:
        lathe("Mástil", [(0, 0), (.05, 0), (.03, h), (0, h)], M("acero_cepillado"), (x, y, 0), segments=16)
        sphere("Remate", (x, y, h + .05), .05, M("bronce"), segments=12)
        for k, m in enumerate(("esmalte_azul", "esmalte_blanco", "esmalte_azul")):
            fabric("Bandera", 16, 2, lambda u, v, k=k, x=x: Vector((x + .03 + u * 1.2, y + .05 * math.sin(u * 5) * u, h - .1 - (k + v) * .27)), M(m), .002, soft=False)


def _office_block(W, D, floors, fh, mat, name, sign_bg="esmalte_azul", rng=None, win=(1.4, 1.5, 2.4), glass_ground=True, sill=True, frame="acero_grafito"):
    rng = rng or random.Random(0)
    H = floors * fh
    _volume(W, D, H, mat)
    _facade_windows(W, D, fh if glass_ground else 0, floors - (1 if glass_ground else 0), fh, *win, sill=sill, frame=frame)
    if glass_ground:
        box("Vidriado de planta baja", (0, -D / 2 - .01, fh * .5), (W * .8, .03, fh * .75), M("vidrio"), bevel=.004)
        _entrance(0, -D / 2 - .03, 2.4, 2.4)
    _parapet(W, D, H, mat)
    _rooftop(W, D, H, rng)
    _sign(name, 0, -D / 2, fh - .25, min(W * .6, len(name) * .55 + 1.0), .70, bg=sign_bg)
    _sidewalk(W, D)
    return H


# --------------------------------------------------------------------------- barrio

def _gable_roof(W, D, z, rise, mat, overhang=.4, ridge_axis="x"):
    if ridge_axis == "x":
        prof = [(-D / 2 - overhang, 0), (D / 2 + overhang, 0), (0, rise)]
        for s in (-1, 1):
            slope = math.atan2(rise, D / 2 + overhang)
            L = math.hypot(D / 2 + overhang, rise)
            r = box("Faldón", (0, s * (D / 2 + overhang) / 2, z + rise / 2), (W + 2 * overhang, L, .08), M(mat), bevel=.01)
            r.rotation_euler.x = -s * slope
        gable = []
        for x in (-W / 2, W / 2):
            g = extrude_y("Hastial", [(-D / 2, 0), (D / 2, 0), (0, rise * D / 2 / (D / 2 + overhang))], -.15, .15, M("revoque"), bevel=.004)
            g.rotation_euler.z = math.pi / 2
            g.location = (x, 0, z)
            gable.append(g)
        return gable


def single_house():
    W, D, H = 10.0, 8.0, 2.9
    _volume(W, D, H, "revoque", z0=.30)
    box("Platea", (0, 0, .15), (W + .3, D + .3, .30), M("hormigon"), bevel=.01)
    _gable_roof(W, D, H + .30, 2.0, "terracota")
    parts = []
    for x in (-3.3, 3.3):
        parts += _window(x, -D / 2, 1.75, 1.5, 1.3, -1, frame="madera_exterior", glass="vidrio_gris")
        for s in (-1, 1):
            parts.append(box("Postigo", (x + s * 1.15, -D / 2 - .04, 1.75), (.75, .04, 1.35), M("pintura_verde"), bevel=.006))
    for x in (-2.5, 2.5):
        parts += _window(x, D / 2, 1.75, 1.2, 1.2, 1, frame="madera_exterior")
    merge("Ventanas", parts)
    _place_side(merge("Ventanas", _window(-1.5, 0, 1.75, 1.2, 1.2, -1, frame="madera_exterior") + _window(1.5, 0, 1.75, 1.2, 1.2, -1, frame="madera_exterior")), "left", W, D)
    box("Puerta", (0, -D / 2 - .02, 1.35), (1.0, .06, 2.10), M("nogal"), bevel=.006)
    handle_bar("Manija", (.35, -D / 2 - .07, 1.30), (.35, -D / 2 - .07, 1.45), .02, .01, M("bronce"), axis="-y")
    box("Galería", (0, -D / 2 - 1.2, .15), (5.0, 2.4, .30), M("terrazo"), bevel=.01)
    for x in (-2.4, 2.4):
        box("Columna de galería", (x, -D / 2 - 2.3, 1.75), (.20, .20, 2.9), M("madera_exterior"), bevel=.01)
    roof = box("Techo de galería", (0, -D / 2 - 1.2, 3.25), (5.2, 2.6, .10), M("terracota"), bevel=.01)
    roof.rotation_euler.x = math.radians(-6)
    box("Chimenea", (3.0, 1.5, 4.6), (.60, .60, 2.2), M("ladrillo_visto"), bevel=.01)
    _sidewalk(W, D + 2.4, margin=1.2)
    moved(lambda: shrub(161, ground=0.0, scale=.6, outer=3500, tip_leaves=30, mains=7), Vector((-4.2, -D / 2 - 1.0, 0)))


def duplex():
    W, D = 12.0, 9.0
    fh = 2.9
    _volume(W, D, 2 * fh, "revoque", z0=.15)
    box("Platea", (0, 0, .075), (W + .3, D + .3, .15), M("hormigon"), bevel=.01)
    box("Medianera", (0, 0, fh + .2), (.25, D + .1, 2 * fh + .4), M("ladrillo_visto"), bevel=.01)
    roof = box("Techo de chapa", (0, 0, 2 * fh + .45), (W + .6, D + .6, .08), M("chapa_prepintada"), bevel=.01)
    roof.rotation_euler.x = math.radians(5)
    for s in (-1, 1):
        cx = s * W / 4
        parts = []
        parts += _window(cx + s * 1.3, -D / 2, 1.70, 1.6, 1.3, -1)
        parts += _window(cx, -D / 2, fh + 1.70, 2.4, 1.4, -1, sill=False)
        merge("Ventanas", parts)
        box("Puerta", (cx - s * 1.3, -D / 2 - .02, 1.20), (1.0, .06, 2.1), M("nogal"), bevel=.006)
        box("Balcón", (cx, -D / 2 - .6, fh + .25), (3.2, 1.2, .15), M("hormigon"), bevel=.01)
        box("Baranda de vidrio", (cx, -D / 2 - 1.18, fh + .80), (3.2, .02, .95), M("vidrio"), bevel=.002)
        box("Cartel de número", (cx - s * 1.3, -D / 2 - .03, 2.5), (.30, .02, .15), M("esmalte_blanco"), bevel=.003)
        text_mesh("Número", "1240" if s < 0 else "1242", (cx - s * 1.3, -D / 2 - .042, 2.5), .07, M("pintura_antracita"), depth=.001)
    _facade_windows(W, D, .15, 2, fh, 1.2, 1.2, 3.0, sides=("back",))
    _sidewalk(W, D)


def lowrise_apartments():
    W, D, fh, floors = 18.0, 14.0, 3.0, 4
    H = fh * floors
    _volume(W, D, H, "ladrillo_visto")
    box("Basamento", (0, -.01, 1.0), (W + .1, D + .1, 2.0), M("granito"), bevel=.01)
    _facade_windows(W, D, fh, floors - 1, fh, 1.6, 1.5, 3.0, sides=("back", "left", "right"))
    for f in range(1, floors):
        z = f * fh
        for x in (-6.0, 0, 6.0):
            box("Balcón", (x, -D / 2 - .6, z + .1), (3.4, 1.2, .18), M("hormigon"), bevel=.01)
            box("Baranda", (x, -D / 2 - 1.18, z + .65), (3.4, .03, .95), M("herreria_negra"), bevel=.004)
            box("Puerta balcón", (x, -D / 2 - .01, z + 1.2), (2.4, .03, 2.2), M("vidrio_gris"), bevel=.004)
        for x in (-3.0, 3.0):
            merge("Ventana", _window(x, -D / 2, z + fh * .55, 1.4, 1.4, -1))
    _entrance(0, -D / 2 - .03, 2.0, 2.4)
    box("Marquesina", (0, -D / 2 - .8, 2.75), (3.4, 1.6, .15), M("hormigon"), bevel=.01)
    text_mesh("Número", "2550", (0, -D / 2 - 1.61, 2.75), .12, M("bronce"), depth=.003)
    _parapet(W, D, H, "ladrillo_visto")
    _rooftop(W, D, H, random.Random(163))
    _sidewalk(W, D)


def detached_garage():
    W, D, H = 3.6, 6.0, 2.8
    _volume(W, D, H, "revoque")
    box("Losa", (0, 0, H + .1), (W + .3, D + .3, .2), M("hormigon"), bevel=.01)
    box("Portón levadizo", (0, -D / 2 - .03, 1.15), (2.5, .05, 2.2), M("acero_galvanizado"), bevel=.006)
    merge("Paneles", [box("Panel", (0, -D / 2 - .06, .30 + k * .55), (2.5, .01, .02), M("acero_grafito"), bevel=0) for k in range(4)])
    handle_bar("Manija", (-.3, -D / 2 - .07, .40), (.3, -D / 2 - .07, .40), .03, .012, M("acero_grafito"), axis="-y")
    box("Puerta lateral", (W / 2 + .02, 1.5, 1.05), (.05, .90, 2.1), M("nogal"), bevel=.006)
    merge("Ventana", _window(0, D / 2, 1.8, 1.0, .6, 1))
    box("Platea", (0, -1.0, .05), (W + .6, D + 2.0, .10), M("hormigon"), bevel=.01)
    lathe("Aplique", [(0, 0), (.08, 0), (.08, .12), (0, .12)], M("difusor"), (1.5, -D / 2 - .10, 2.5), "-y", 16)


def carport():
    steel = M("pintura_antracita")
    box("Piso", (0, 0, .05), (3.4, 5.6, .10), M("hormigon"), bevel=.01)
    for x in (-1.55, 1.55):
        for y in (-2.6, 0, 2.6):
            box("Columna", (x, y, 1.25), (.10, .10, 2.5), steel, bevel=.004)
        box("Viga", (x, 0, 2.55), (.10, 5.4, .15), steel, bevel=.004)
    for y in [-2.6 + k * .65 for k in range(9)]:
        box("Correa", (0, y, 2.66), (3.3, .05, .08), steel, bevel=.003)
    roof = box("Policarbonato", (0, 0, 2.72), (3.5, 5.6, .02), M("difusor_frio"), bevel=.002)
    roof.rotation_euler.x = math.radians(3)


# --------------------------------------------------------------------------- edificios públicos

def town_hall():
    W, D, fh, floors = 32.0, 18.0, 4.0, 3
    H = fh * floors
    _volume(W, D, H, "travertino")
    box("Basamento", (0, 0, .75), (W + .4, D + .4, 1.5), M("granito"), bevel=.02)
    _facade_windows(W, D, 1.5, floors, fh, 1.6, 2.4, 3.6, sides=("front", "back", "left", "right"), frame="nogal", skip=lambda side, f, i, n: side == "front" and abs(i - (n - 1) / 2) < 2)
    box("Pórtico", (0, -D / 2 - 2.5, H - .5), (12.0, 5.0, 1.2), M("travertino"), bevel=.02)
    for x in [-5.0 + k * 2.0 for k in range(6)]:
        lathe("Columna", [(0, 0), (.45, 0), (.42, .3), (.38, H - 1.6), (.48, H - 1.3), (.48, H - 1.1), (0, H - 1.1)], M("travertino"), (x, -D / 2 - 4.2, 0), segments=32)
    steps = [box("Escalón", (0, -D / 2 - 5.2 - k * .35, .16 * (5 - k) / 2), (13.0, .35 + k * 0, .16 * (5 - k)), M("granito"), bevel=.006) for k in range(5)]
    box("Frontón", (0, -D / 2 - 4.6, H + 1.0), (12.0, .8, 1.8), M("travertino"), bevel=.02)
    cylinder("Reloj", (0, -D / 2 - 5.02, H + 1.0), .70, .05, M("esmalte_blanco"), 48, AXES["-y"], bevel=.01)
    for ang, l in ((0, .45), (math.radians(110), .60)):
        rod("Aguja", (0, -D / 2 - 5.05, H + 1.0), (l * math.sin(ang), -D / 2 - 5.05, H + 1.0 + l * math.cos(ang)), .02, M("pintura_antracita"), 6)
    _entrance(0, -D / 2 - .03, 3.0, 3.0, mat="nogal")
    _parapet(W, D, H, "travertino", h=1.2)
    text_mesh("Leyenda", "MUNICIPALIDAD", (0, -D / 2 - 5.025, H - .5), .60, M("bronce"), depth=.02)
    _flagpoles((-8.0, 8.0), -D / 2 - 6.5, 9.0)
    _sidewalk(W, D + 12.0, margin=1.5)


def hospital():
    W, D, fh, floors = 40.0, 22.0, 3.6, 5
    H = _office_block(W, D, floors, fh, "esmalte_blanco", "HOSPITAL GENERAL", sign_bg="esmalte_rojo_liso", rng=random.Random(242), win=(1.8, 1.6, 3.0))
    box("Marquesina de guardia", (W / 2 - 6, -D / 2 - 3.5, 3.6), (8.0, 7.0, .30), M("esmalte_blanco"), bevel=.02)
    for x in (W / 2 - 9.5, W / 2 - 2.5):
        rod("Columna", (x, -D / 2 - 6.8, 0), (x, -D / 2 - 6.8, 3.45), .15, M("acero_cepillado"), 16)
    _sign("GUARDIA", W / 2 - 6, -D / 2 - 7.0, 3.95, 4.0, .6, bg="esmalte_rojo_liso")
    for k in ((0, 1.5, .5), (0, .5, 1.5)):
        box("Cruz", (-W / 2 + 4, -D / 2 - .15, H - 3.0), (k[1] * 1.2, .2, k[2] * 1.2), M("led_rojo"), bevel=.02)
    lathe("Helipuerto", [(0, 0), (6.0, 0), (6.0, .3), (0, .3)], M("hormigon"), (-W / 4, 0, H + .9), segments=64)
    torus("Marca del helipuerto", (-W / 4, 0, H + 1.21), 4.5, .12, M("esmalte_amarillo"), "+z", 64, 4)
    text_mesh("H", "H", (-W / 4, 0, H + 1.21), 4.0, M("esmalte_blanco"), rotation=(0, 0, 0), depth=.02)


def private_clinic():
    W, D, fh, floors = 22.0, 16.0, 3.5, 4
    H = fh * floors
    _volume(W, D, H, "travertino")
    box("Muro cortina", (0, -D / 2 - .05, H / 2 + fh / 2), (W * .7, .10, H - fh), M("vidrio_gris"), bevel=.01)
    merge("Montantes", [box("Montante", (x, -D / 2 - .11, H / 2 + fh / 2), (.08, .04, H - fh), M("acero_cepillado"), bevel=.004) for x in [-W * .35 + k * 1.54 for k in range(11)]] +
          [box("Travesaño", (0, -D / 2 - .11, fh + f * fh), (W * .7, .04, .08), M("acero_cepillado"), bevel=.004) for f in range(floors)])
    _facade_windows(W, D, fh, floors - 1, fh, 1.4, 1.5, 2.8, sides=("back", "left", "right"))
    _entrance(0, -D / 2 - .03, 2.4, 2.4)
    box("Marquesina", (0, -D / 2 - 1.5, 3.0), (6.0, 3.0, .25), M("acero_cepillado"), bevel=.02)
    _sign("CLÍNICA DEL PARQUE", 0, -D / 2 - 3.0, 3.35, 5.8, .45, bg="esmalte_blanco", fg="esmalte_azul", depth=.05)
    _parapet(W, D, H, "travertino")
    _rooftop(W, D, H, random.Random(243))
    _sidewalk(W, D + 3.0)


def school():
    W, D, fh = 30.0, 12.0, 3.6
    H = 2 * fh
    _volume(W, D, H, "ladrillo_visto")
    _facade_windows(W, D, 0, 2, fh, 2.0, 1.8, 3.0, frame="esmalte_blanco")
    box("Galería", (0, -D / 2 - 1.5, 3.4), (W, 3.0, .20), M("hormigon"), bevel=.01)
    for x in [-W / 2 + 1 + k * 3.5 for k in range(9)]:
        box("Columna", (x, -D / 2 - 2.8, 1.7), (.25, .25, 3.4), M("hormigon"), bevel=.01)
    _entrance(0, -D / 2 - .03, 2.4, 2.4, mat="esmalte_blanco")
    _sign("ESCUELA N.º 12", 0, -D / 2 - 3.0, 4.1, 7.0, .8, bg="esmalte_blanco", fg="esmalte_azul", depth=.06)
    box("Patio", (0, -D / 2 - 9.0, .03), (W, 12.0, .06), M("hormigon_vereda"), bevel=0)
    bars = []
    for x in [-W / 2 + k * .15 for k in range(int(W / .15) + 1)]:
        if abs(x) > 1.5:
            bars.append(rod("Barrote", (x, -D / 2 - 15, 0), (x, -D / 2 - 15, 2.0), .012, M("herreria_negra"), 6))
    merge("Reja", bars)
    for z in (.15, 1.9):
        rod("Planchuela", (-W / 2, -D / 2 - 15, z), (W / 2, -D / 2 - 15, z), .02, M("herreria_negra"), 6)
    _flagpoles((W / 2 - 3.0,), -D / 2 - 12.0, 9.0)
    box("Techo", (0, 0, H + .15), (W + .5, D + .5, .30), M("hormigon"), bevel=.01)


def university():
    W, D, fh, floors = 44.0, 20.0, 3.8, 4
    H = fh * floors
    _volume(W, D, H, "hormigon")
    _facade_windows(W, D, fh, floors - 1, fh, 2.2, 2.0, 3.4, frame="acero_cepillado")
    box("Hall vidriado", (0, -D / 2 - 3.0, H / 2), (12.0, 6.0, H), M("vidrio"), bevel=.02)
    for x in [-6.0 + k * 1.5 for k in range(9)]:
        box("Montante", (x, -D / 2 - 6.02, H / 2), (.10, .06, H), M("acero_cepillado"), bevel=.004)
    for f in range(floors + 1):
        box("Travesaño", (0, -D / 2 - 6.02, f * fh), (12.0, .06, .10), M("acero_cepillado"), bevel=.004)
    box("Techo del hall", (0, -D / 2 - 3.0, H + .15), (12.4, 6.4, .30), M("acero_cepillado"), bevel=.02)
    merge("Escalinata", [box("Escalón", (0, -D / 2 - 6.6 - k * .35, .08 + k * 0), (14.0, .35, .16 * (4 - k)), M("granito"), bevel=.006) for k in range(4)])
    _entrance(0, -D / 2 - 6.05, 4.0, 2.8)
    text_mesh("Leyenda", "UNIVERSIDAD NACIONAL", (0, -D / 2 - 6.08, H - 1.0), .9, M("pintura_antracita"), depth=.02)
    _parapet(W, D, H, "hormigon")
    _rooftop(W, D, H, random.Random(245), units=5)
    _sidewalk(W, D + 8.0)


def public_library():
    W, D, fh = 26.0, 16.0, 4.5
    H = 2 * fh
    _volume(W, D, H, "travertino")
    box("Ventanal de lectura", (0, -D / 2 - .05, H / 2 + 1.0), (W * .75, .10, H - 3.0), M("vidrio_gris"), bevel=.01)
    merge("Columnas", [box("Columna", (x, -D / 2 - .8, H / 2), (.6, .6, H), M("travertino"), bevel=.02) for x in [-W * .375 + k * W * .75 / 5 for k in range(6)]])
    box("Alero", (0, -D / 2 - .8, H + .2), (W + 1.0, 2.0, .40), M("travertino"), bevel=.02)
    _facade_windows(W, D, 0, 2, fh, 1.2, 2.4, 3.2, sides=("back", "left", "right"))
    _entrance(0, -D / 2 - 1.1, 3.0, 2.8, mat="bronce")
    text_mesh("Leyenda", "BIBLIOTECA PÚBLICA", (0, -D / 2 - 1.81, H + .2), .32, M("bronce"), depth=.01)
    _sidewalk(W, D + 2.0)


def police_station():
    W, D, fh = 20.0, 14.0, 3.5
    H = _office_block(W, D, 2, fh, "revoque", "COMISARÍA 7.ª", sign_bg="esmalte_azul", rng=random.Random(247))
    for x in (-3.0, 3.0):
        lathe("Baliza", [(0, 0), (.15, 0), (.15, .25), (0, .3)], M("led_azul"), (x, -D / 2 - .3, 3.0), "+z", 24)
    _flagpoles((-W / 2 + 1.5,), -D / 2 - 1.2, 8.0)


def fire_station():
    W, D, fh = 24.0, 18.0, 4.5
    H = 2 * fh
    _volume(W, D, H, "ladrillo_visto")
    for k, x in enumerate((-7.0, 0, 7.0)):
        box("Portón", (x, -D / 2 - .03, 2.2), (5.0, .06, 4.2), M("esmalte_rojo_liso"), bevel=.01)
        merge("Paneles", [box("Ventana de portón", (x - 1.8 + i * 1.2, -D / 2 - .065, 3.0), (1.0, .01, .6), M("vidrio_gris"), bevel=.004) for i in range(4)])
        text_mesh("Número", str(k + 1), (x, -D / 2 - .03, 4.65), .35, M("esmalte_blanco"), depth=.01)
    _facade_windows(W, D, fh, 1, fh, 1.6, 1.6, 3.0, frame="esmalte_blanco")
    _sign("BOMBEROS VOLUNTARIOS", 0, -D / 2, 5.4, 10.0, .9, bg="esmalte_rojo_liso")
    box("Torre de prácticas", (W / 2 - 2.5, D / 2 - 2.5, 8.0), (4.0, 4.0, 16.0), M("ladrillo_visto"), bevel=.02)
    for f in range(4):
        merge("Ventana", _window(W / 2 - 2.5, D / 2 - 4.5, 4.0 + f * 3.5, 1.2, 1.6, -1))
    _parapet(W, D, H, "ladrillo_visto")
    box("Playón", (0, -D / 2 - 5.0, .03), (W, 10.0, .06), M("hormigon"), bevel=0)


def train_station():
    W, D, fh = 36.0, 12.0, 5.0
    H = 2 * fh
    _volume(W, D, H, "revoque")
    box("Cornisa", (0, 0, H + .3), (W + .8, D + .8, .6), M("revoque"), bevel=.02)
    _facade_windows(W, D, 0, 2, fh, 1.6, 3.0, 3.6, sides=("front", "left", "right"), frame="nogal", skip=lambda side, f, i, n: side == "front" and f == 0 and abs(i - (n - 1) / 2) < 1)
    _entrance(0, -D / 2 - .03, 3.0, 3.6, mat="nogal")
    cylinder("Reloj", (0, -D / 2 - .06, H - 1.2), 1.0, .08, M("esmalte_blanco"), 48, AXES["-y"], bevel=.01)
    torus("Aro del reloj", (0, -D / 2 - .10, H - 1.2), 1.0, .06, M("bronce"), "+y", 48, 8)
    text_mesh("Leyenda", "ESTACIÓN CENTRAL", (0, -D / 2 - .05, H + .3), .45, M("pintura_antracita"), depth=.01)
    box("Andén", (0, D / 2 + 3.0, .55), (W + 10.0, 6.0, 1.1), M("hormigon"), bevel=.02)
    box("Borde amarillo", (0, D / 2 + 5.8, 1.11), (W + 10.0, .4, .01), M("pintura_vial_amarilla"), bevel=0)
    for x in [-W / 2 - 4 + k * 5.0 for k in range(10)]:
        rod("Columna de andén", (x, D / 2 + 3.0, 1.1), (x, D / 2 + 3.0, 5.0), .12, M("herreria_negra"), 16)
    roof = box("Techo de andén", (0, D / 2 + 3.0, 5.1), (W + 10.0, 6.6, .15), M("chapa_prepintada"), bevel=.01)
    roof.rotation_euler.x = math.radians(-4)
    _sidewalk(W, D, margin=3.0)


def bus_terminal():
    W, D = 50.0, 30.0
    box("Playa de dársenas", (0, 0, .05), (W, D, .10), M("hormigon"), bevel=.01)
    for x in [-W / 2 + 2 + k * 6.0 for k in range(9)]:
        for y in (-D / 2 + 2, D / 2 - 2):
            lathe("Columna", [(0, 0), (.3, 0), (.25, 7.5), (0, 7.5)], M("pintura_antracita"), (x, y, 0), segments=24)
    roof = loft("Techo curvo", [(0, 0, -W / 2 - 1, 1.5, D / 2 + 1, 2.2), (0, 0, W / 2 + 1, 1.5, D / 2 + 1, 2.2)], M("chapa_prepintada"), count=64)
    roof.rotation_euler.y = math.pi / 2
    roof.location = (0, 0, 7.5)
    for x in [-W / 2 + 5 + k * 6.0 for k in range(8)]:
        box("Isla de dársena", (x, 0, .2), (1.2, D - 8, .30), M("hormigon_vereda"), bevel=.02)
    box("Boletería", (0, -D / 2 - 5.0, 3.0), (30.0, 10.0, 6.0), M("revoque"), bevel=.02)
    box("Vidriado", (0, -D / 2 - 10.02, 2.6), (26.0, .05, 4.0), M("vidrio"), bevel=.004)
    _entrance(0, -D / 2 - 10.05, 4.0, 2.8)
    _sign("TERMINAL DE ÓMNIBUS", 0, -D / 2 - 10.0, 5.2, 14.0, 1.2, bg="esmalte_azul")


def airport():
    W, D, H = 80.0, 30.0, 14.0
    _volume(W, D, 4.0, "hormigon")
    glass = box("Muro cortina", (0, -D / 2 + .5, 4.0 + (H - 4) / 2), (W, .2, H - 4.0), M("vidrio_gris"), bevel=.02)
    box("Fondo", (0, D / 4, 4.0 + (H - 4) / 2), (W, D / 2, H - 4.0), M("chapa_prepintada"), bevel=.02)
    merge("Montantes", [box("Montante", (x, -D / 2 + .38, 9.0), (.15, .1, 10.0), M("acero_cepillado"), bevel=.004) for x in [-W / 2 + k * 2.5 for k in range(33)]])
    roof = box("Cubierta", (0, 0, H + .4), (W + 6.0, D + 8.0, .8), M("acero_cepillado"), bevel=.04)
    box("Cordón de vereda", (0, -D / 2 - 6.0, .10), (W, 12.0, .20), M("hormigon_vereda"), bevel=.01)
    _sign("AEROPUERTO REGIONAL", 0, -D / 2 - 3.6, H + 1.6, 30.0, 2.0, bg="esmalte_azul")
    for x in (-25.0, 0, 25.0):
        _entrance(x, -D / 2 + .3, 4.0, 3.0)
        tube_path("Manga", [(x, D / 2, 6.0), (x, D / 2 + 12.0, 5.0)], 1.6, M("chapa_prepintada"), vertices=12, bend=0)
    lathe("Fuste de torre", [(0, 0), (3.0, 0), (2.5, 32.0), (0, 32.0)], M("hormigon"), (W / 2 + 15.0, 10.0, 0), segments=40)
    lathe("Cabina de control", [(0, 0), (5.0, 0), (6.0, 4.0), (0, 4.0)], M("vidrio_gris"), (W / 2 + 15.0, 10.0, 32.0), segments=40)
    lathe("Techo de cabina", [(0, 0), (6.4, 0), (6.4, .6), (0, 1.0)], M("acero_cepillado"), (W / 2 + 15.0, 10.0, 36.0), segments=40)
    rod("Antena", (W / 2 + 15.0, 10.0, 37.0), (W / 2 + 15.0, 10.0, 42.0), .1, M("esmalte_rojo"), 8)


def museum():
    W, D, fh = 34.0, 20.0, 5.5
    H = 2 * fh
    _volume(W, D, H, "sillar_piedra")
    _facade_windows(W, D, 1.0, 2, fh, 1.6, 3.2, 4.0, sides=("left", "right", "back"), frame="bronce")
    box("Pórtico", (0, -D / 2 - 3.0, H - .6), (16.0, 6.0, 1.2), M("travertino"), bevel=.02)
    for x in [-7.0 + k * 2.8 for k in range(6)]:
        lathe("Columna", [(0, 0), (.6, 0), (.55, .4), (.5, H - 2.4), (.62, H - 1.8), (.62, H - 1.2), (0, H - 1.2)], M("travertino"), (x, -D / 2 - 5.5, .9), segments=32)
    merge("Escalinata", [box("Escalón", (0, -D / 2 - 6.2 - k * .4, .9 - .15 * (k + .5)), (18.0, .4, .15), M("travertino"), bevel=.006) for k in range(6)])
    box("Podio", (0, -D / 2 - 3.0, .45), (16.0, 6.0, .9), M("travertino"), bevel=.01)
    loft("Frontón", [(0, -D / 2 - 5.9, H, 8.2, .01, 20), (0, -D / 2 - 5.9, H + 2.4, .2, .01, 20)], M("travertino"), count=4)
    text_mesh("Leyenda", "MUSEO DE LA CIUDAD", (0, -D / 2 - 6.02, H - .6), .55, M("bronce"), depth=.02)
    for x in (-5.6, 5.6):
        fabric("Banderola", 6, 16, lambda u, v, x=x: Vector((x - .6 + u * 1.2, -D / 2 - 6.0, H - 1.6 - v * 4.0)), M("esmalte_rojo"), .003, soft=False)
    _entrance(0, -D / 2 - .03, 3.0, 3.4, mat="bronce")
    _sidewalk(W, D + 11.0)


def theater():
    W, D, H = 26.0, 40.0, 16.0
    _volume(W, D, H, "travertino")
    box("Caja escénica", (0, D / 4, H + 4.0), (W - 4, D / 3, 8.0), M("revoque"), bevel=.02)
    for x in [-9.0 + k * 3.6 for k in range(6)]:
        lathe("Columna", [(0, 0), (.5, 0), (.45, 9.0), (.55, 9.4), (0, 9.4)], M("travertino"), (x, -D / 2 - 1.0, 5.0), segments=32)
    box("Entablamento", (0, -D / 2 - 1.0, 14.6), (W, 2.4, 1.2), M("travertino"), bevel=.02)
    box("Marquesina", (0, -D / 2 - 3.0, 4.4), (16.0, 6.0, .8), M("acero_grafito"), bevel=.02)
    merge("Lámparas de marquesina", [sphere("Lámpara", (x, -D / 2 - 6.02, 4.0), .08, M("led_blanco"), segments=8) for x in [-7.5 + k * .5 for k in range(31)]])
    _sign("TEATRO MUNICIPAL", 0, -D / 2 - 6.0, 5.2, 12.0, 1.0, bg="pintura_antracita", fg="led_ambar")
    for x in (-10.5, 10.5):
        box("Cartelera", (x, -D / 2 - .10, 2.5), (3.0, .15, 4.0), M("esmalte_rojo"), bevel=.02)
        text_mesh("Obra", "TEMPORADA\nDE ÓPERA", (x, -D / 2 - .19, 2.5), .32, M("esmalte_blanco"), depth=.005)
    merge("Puertas", [box("Puerta", (x, -D / 2 - .03, 2.0), (1.8, .06, 3.2), M("nogal"), bevel=.01) for x in (-4.0, 0, 4.0)])
    _facade_windows(W, D, 6.0, 2, 4.5, 1.6, 2.8, 3.6, sides=("front",), frame="bronce")
    _sidewalk(W, D, margin=7.0)


def cinema():
    W, D, H = 30.0, 36.0, 14.0
    _volume(W, D, H, "pintura_antracita")
    box("Hall vidriado", (0, -D / 2 - 2.0, 3.5), (W - 4, 4.0, 7.0), M("vidrio"), bevel=.02)
    box("Marquesina", (0, -D / 2 - 4.5, 7.4), (W, 3.0, .8), M("pintura_antracita"), bevel=.02)
    box("Banda luminosa", (0, -D / 2 - 6.02, 7.4), (W, .02, .6), M("led_azul"), bevel=0)
    _sign("CINE · 8 SALAS", 0, -D / 2, 11.0, 14.0, 2.0, bg="esmalte_rojo", fg="esmalte_blanco", depth=.3)
    for k, x in enumerate((-11.0, -5.5, 5.5, 11.0)):
        box("Cartelera", (x, -D / 2 - .15, 4.0), (3.0, .2, 4.5), M("led_blanco"), bevel=.02)
        text_mesh("Película", ("ESTRENO", "AVENTURA", "COMEDIA", "ANIMADA")[k], (x, -D / 2 - .26, 4.0), .35, M("pintura_antracita"), depth=.005)
    box("Boletería", (0, -D / 2 - 3.0, 1.2), (6.0, 1.0, 2.4), M("esmalte_rojo"), bevel=.02)
    _entrance(-8.0, -D / 2 - 4.03, 3.0, 2.8)
    _sidewalk(W, D, margin=6.0)


def stadium():
    R, r_in = 70.0, 45.0
    box("Cancha", (0, 0, .05), (105.0 / 1.2, 68.0 / 1.2, .1), M("cesped"), bevel=0)
    for y in (-60.0 / 2.4, 60.0 / 2.4):
        box("Línea", (0, y, .101), (105.0 / 1.2, .12, .002), M("pintura_vial"), bevel=0)
    box("Línea media", (0, 0, .101), (.12, 68.0 / 1.2, .002), M("pintura_vial"), bevel=0)
    torus("Círculo central", (0, 0, .101), 7.6, .06, M("pintura_vial"), "+z", 64, 4)
    prof = [(r_in, 0), (R, 0), (R, 22.0), (R - 2, 22.0), (r_in, 2.0)]
    stands = lathe("Tribunas", prof, M("hormigon"), (0, 0, 0), segments=96, closed=True)
    stands.scale = (1.0, .75, 1.0)
    seats = lathe("Butacas", [(r_in + .5, 2.1), (R - 2.5, 21.6), (R - 2.5, 21.7), (r_in + .5, 2.2)], M("plastico_azul"), segments=96, closed=True)
    seats.scale = (1.0, .75, 1.0)
    roof = lathe("Techo", [(R - 14.0, 26.0), (R + 1.0, 28.0), (R + 1.0, 28.4), (R - 14.0, 26.4)], M("chapa_prepintada"), segments=96, closed=True)
    roof.scale = (1.0, .75, 1.0)
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        x, y = (R + 4) * math.cos(t), (R + 4) * .75 * math.sin(t)
        lathe("Torre de iluminación", [(0, 0), (.8, 0), (.4, 45.0), (0, 45.0)], M("acero_galvanizado"), (x, y, 0), segments=16)
        b = box("Reflectores", (x, y, 46.0), (6.0, 1.0, 4.0), M("led_blanco"), bevel=.05)
        b.rotation_euler.z = t + math.pi / 2
    for k in range(8):
        t = k * math.tau / 8
        box("Acceso", ((R + .2) * math.cos(t), (R + .2) * .75 * math.sin(t), 2.0), (4.0, 1.0, 4.0), M("pintura_antracita"), bevel=.02).rotation_euler.z = t + math.pi / 2
    for s in (-1, 1):
        box("Arco", (s * 105 / 2.4, 0, 1.22), (.12, 7.32, .12), M("esmalte_blanco"), bevel=.01).location.z = 2.44
        for y in (-3.66, 3.66):
            rod("Palo", (s * 105 / 2.4, y, 0), (s * 105 / 2.4, y, 2.44), .06, M("esmalte_blanco"), 12)


def sports_center():
    W, D, H = 40.0, 30.0, 9.0
    _volume(W, D, H, "chapa_prepintada")
    roof = loft("Techo curvo", [(0, 0, -W / 2 - .5, 3.0, D / 2 + .5, 2.2), (0, 0, W / 2 + .5, 3.0, D / 2 + .5, 2.2)], M("chapa_prepintada"), count=64)
    roof.rotation_euler.y = math.pi / 2
    roof.location = (0, 0, H)
    box("Banda de ventanas", (0, -D / 2 - .05, H - 1.5), (W - 4, .1, 1.6), M("difusor_frio"), bevel=.01)
    box("Banda de ventanas", (0, D / 2 + .05, H - 1.5), (W - 4, .1, 1.6), M("difusor_frio"), bevel=.01)
    box("Basamento", (0, 0, 1.25), (W + .2, D + .2, 2.5), M("hormigon"), bevel=.01)
    _entrance(0, -D / 2 - .13, 4.0, 2.6)
    _sign("POLIDEPORTIVO MUNICIPAL", 0, -D / 2 - .1, 4.6, 16.0, 1.4, bg="esmalte_azul")


def natatorium():
    W, D, H = 50.0, 25.0, 6.0
    _volume(W, D, H, "hormigon")
    vault = loft("Bóveda vidriada", [(0, 0, -W / 2, 6.0, D / 2, 2.0), (0, 0, W / 2, 6.0, D / 2, 2.0)], M("vidrio"), count=64)
    vault.rotation_euler.y = math.pi / 2
    vault.location = (0, 0, H)
    for x in [-W / 2 + k * 5.0 for k in range(11)]:
        ribs = tube_path("Arco", [(x, D / 2 * math.cos(t), H + 6.0 * math.sin(t)) for t in [math.pi * k / 16 for k in range(17)]], .15, M("acero_cepillado"), vertices=8, bend=0)
    _entrance(0, -D / 2 - .03, 4.0, 2.6)
    _sign("NATATORIO MUNICIPAL", 0, -D / 2, 4.6, 14.0, 1.2, bg="esmalte_azul")
    _facade_windows(W, D, 0, 1, H, 3.0, 2.0, 5.0, sides=("front", "back"))


def shopping_mall():
    W, D, fh = 90.0, 50.0, 6.0
    H = 2 * fh
    _volume(W, D, H, "chapa_prepintada")
    box("Muro cortina", (0, -D / 2 - .1, H / 2), (40.0, .2, H), M("vidrio_gris"), bevel=.02)
    merge("Montantes", [box("Montante", (x, -D / 2 - .22, H / 2), (.12, .06, H), M("acero_cepillado"), bevel=.004) for x in [-20 + k * 2.5 for k in range(17)]])
    _sign("PASEO COMERCIAL", 0, -D / 2 - .2, H + 1.5, 24.0, 2.5, bg="esmalte_rojo")
    for x in (-30.0, 0, 30.0):
        _entrance(x, -D / 2 - .23, 5.0, 3.2)
    box("Estacionamiento en techo", (0, 0, H + .1), (W - 2, D - 2, .2), M("asfalto"), bevel=0)
    merge("Demarcación", [box("Línea", (x, y, H + .21), (.10, 5.0, .002), M("pintura_vial"), bevel=0) for x in [-40 + k * 2.6 for k in range(31)] for y in (-12.0, 12.0)])
    box("Rampa", (W / 2 + 4, 0, H / 2), (6.0, 40.0, .4), M("hormigon"), bevel=.02).rotation_euler.x = math.atan2(H, 40.0)
    _sidewalk(W, D, margin=4.0)


def supermarket():
    W, D, H = 50.0, 40.0, 7.0
    _volume(W, D, H, "chapa_prepintada")
    box("Fachada", (0, -D / 2 - .1, H / 2 + .5), (W, .2, H + 1.0), M("esmalte_rojo"), bevel=.02)
    box("Vidriado de acceso", (-8.0, -D / 2 - .25, 1.7), (14.0, .1, 3.2), M("vidrio"), bevel=.01)
    box("Marquesina", (-8.0, -D / 2 - 2.0, 3.6), (16.0, 3.6, .3), M("acero_cepillado"), bevel=.02)
    _sign("SUPERMERCADO", 6.0, -D / 2 - .2, 5.5, 18.0, 1.8, bg="esmalte_blanco", fg="esmalte_rojo")
    for x in (-12.0, -4.0):
        _entrance(x, -D / 2 - .3, 3.0, 2.8)
    box("Playa de estacionamiento", (0, -D / 2 - 12.0, .03), (W, 20.0, .06), M("asfalto"), bevel=0)
    merge("Demarcación", [box("Línea", (x, -D / 2 - 12.0, .061), (.10, 5.0, .002), M("pintura_vial"), bevel=0) for x in [-24 + k * 2.6 for k in range(19)]])


def pharmacy():
    W, D, H = 10.0, 12.0, 4.5
    _volume(W, D, H, "esmalte_blanco")
    for x in (-2.6, 2.6):
        box("Vidriera", (x, -D / 2 - .03, 1.9), (3.6, .06, 2.8), M("vidrio"), bevel=.006)
    _place_side(merge("Vidriera lateral", _window(2.0, 0, 1.9, 3.6, 2.8, -1, sill=False)), "left", W, D)
    _entrance(0, -D / 2 - .06, 1.6, 2.5)
    for k in ((1.0, .35), (.35, 1.0)):
        box("Cruz verde", (W / 2 - .2, -D / 2 - .7, 3.4), (.12, k[0], k[1]), M("led_verde"), bevel=.02)
    rod("Ménsula", (W / 2, -D / 2, 3.4), (W / 2, -D / 2 - .5, 3.4), .03, M("acero_grafito"), 8)
    _sign("FARMACIA", 0, -D / 2, 3.75, 6.0, .8, bg="pintura_verde")
    def p(u, v):
        return Vector((-W / 2 + u * W, -D / 2 - .1 - v * 1.2, 3.25 - v * .5))
    fabric("Toldo", 24, 6, p, M("lona_verde"), .003, soft=False)
    _parapet(W, D, H, "esmalte_blanco", h=.6)
    _sidewalk(W, D)


def bank_branch():
    W, D, H = 16.0, 20.0, 8.0
    _volume(W, D, H, "granito")
    box("Vidriado", (0, -D / 2 - .05, H / 2 + .5), (W - 4.0, .10, H - 2.0), M("vidrio_gris"), bevel=.01)
    _entrance(-2.0, -D / 2 - .12, 2.4, 2.6)
    for x in (3.5, 5.5):
        box("Cajero", (x, -D / 2 - .15, 1.2), (1.0, .3, 2.0), M("acero_cepillado"), bevel=.02)
        box("Pantalla", (x, -D / 2 - .31, 1.45), (.40, .01, .30), M("vidrio_negro"), bevel=.004)
    _sign("BANCO DE LA CIUDAD", 0, -D / 2, H - .5, 10.0, .9, bg="esmalte_azul")
    _parapet(W, D, H, "granito")
    _sidewalk(W, D)


def atm_kiosk():
    body = M("acero_cepillado")
    box("Base", (0, 0, .05), (1.0, .9, .10), M("hormigon"), bevel=.01)
    box("Gabinete", (0, 0, 1.0), (.85, .75, 1.80), M("esmalte_azul"), bevel=.03)
    box("Frente", (0, -.38, 1.05), (.70, .02, 1.20), body, bevel=.01)
    scr = box("Pantalla", (0, -.395, 1.38), (.38, .01, .28), M("vidrio_negro"), bevel=.006)
    text_mesh("Mensaje", "BIENVENIDO", (0, -.401, 1.40), .03, M("led_blanco"), depth=.0006)
    merge("Teclado", [box("Tecla", (-.08 + (k % 3) * .06, -.40, 1.10 - (k // 3) * .04), (.05, .02, .03), M("acero_grafito"), bevel=.004) for k in range(12)])
    box("Lector de tarjetas", (.20, -.40, 1.14), (.10, .03, .05), M("plastico_negro"), bevel=.01)
    box("Dispensador", (0, -.40, .82), (.30, .03, .04), M("plastico_negro"), bevel=.01)
    box("Visera", (0, -.48, 1.75), (.85, .25, .04), M("esmalte_azul"), bevel=.01)
    box("Cartel", (0, -.38, 1.85), (.80, .02, .14), M("esmalte_blanco"), bevel=.004)
    text_mesh("Leyenda", "CAJERO 24 H", (0, -.392, 1.85), .06, M("esmalte_azul"), depth=.001)


def post_office():
    W, D, H = 18.0, 16.0, 7.0
    _office_block(W, D, 2, 3.5, "ladrillo_visto", "CORREO", sign_bg="esmalte_amarillo", rng=random.Random(263))
    lathe("Buzón", [(0, 0), (.25, 0), (.25, 1.0), (.20, 1.15), (0, 1.2)], M("esmalte_amarillo"), (W / 2 - 2.0, -D / 2 - 1.0, 0), segments=32)
    box("Boca del buzón", (W / 2 - 2.0, -D / 2 - 1.25, .95), (.20, .02, .04), M("plastico_negro"), bevel=.004)


def hotel():
    W, D, fh, floors = 24.0, 16.0, 3.2, 10
    H = fh * floors
    _volume(W, D, H, "esmalte_blanco")
    for f in range(1, floors):
        for x in [-W / 2 + 2.0 + k * 4.0 for k in range(6)]:
            box("Balcón", (x, -D / 2 - .6, f * fh + .1), (3.4, 1.2, .15), M("hormigon"), bevel=.01)
            box("Baranda", (x, -D / 2 - 1.19, f * fh + .65), (3.4, .02, .95), M("vidrio"), bevel=.002)
            box("Ventanal", (x, -D / 2 - .01, f * fh + 1.3), (2.6, .03, 2.3), M("vidrio_gris"), bevel=.004)
    _facade_windows(W, D, fh, floors - 1, fh, 1.4, 1.6, 3.0, sides=("back", "left", "right"))
    box("Vidriado de lobby", (0, -D / 2 - .02, fh / 2), (W * .8, .04, fh * .8), M("vidrio"), bevel=.004)
    _entrance(0, -D / 2 - .05, 3.0, 2.6)
    box("Marquesina", (0, -D / 2 - 3.0, 3.1), (8.0, 6.0, .4), M("acero_grafito"), bevel=.02)
    for x in (-3.8, 3.8):
        rod("Columna", (x, -D / 2 - 5.8, 0), (x, -D / 2 - 5.8, 2.9), .12, M("acero_cepillado"), 16)
    _sign("HOTEL CENTRAL", 0, -D / 2 - 6.0, 3.6, 7.0, .6, bg="pintura_antracita", fg="led_ambar")
    box("Cartel en altura", (0, -D / 2 - .2, H + 1.8), (10.0, .4, 2.4), M("pintura_antracita"), bevel=.03)
    text_mesh("Nombre", "HOTEL", (0, -D / 2 - .41, H + 1.8), 1.6, M("led_ambar"), depth=.02)
    _parapet(W, D, H, "esmalte_blanco")
    _rooftop(W, D, H, random.Random(264), units=4)
    _sidewalk(W, D, margin=7.0)


def restaurant():
    W, D, H = 16.0, 14.0, 4.5
    _volume(W, D, H, "ladrillo_visto")
    box("Ventanal", (0, -D / 2 - .03, 2.0), (W - 4.0, .06, 2.6), M("vidrio"), bevel=.006)
    merge("Montantes", [box("Montante", (x, -D / 2 - .07, 2.0), (.08, .04, 2.6), M("herreria_negra"), bevel=.003) for x in [-6.0 + k * 2.0 for k in range(7)]])
    _entrance(W / 2 - 1.2, -D / 2 - .05, 1.4, 2.4)
    _sign("RESTAURANTE", 0, -D / 2, 3.85, 7.0, .8, bg="pintura_antracita", fg="esmalte_amarillo")
    def p(u, v):
        return Vector((-W / 2 + u * W, -D / 2 - .1 - v * 2.0, 3.35 - v * .6))
    fabric("Toldo", 32, 6, p, M("esmalte_rojo"), .003, soft=False)
    box("Deck", (0, -D / 2 - 2.5, .08), (W, 5.0, .16), M("madera_exterior"), bevel=.01)
    tables = []
    for x in (-5.0, -1.5, 2.0, 5.5):
        tables.append(lathe("Mesa", [(0, 0), (.25, 0), (.03, .05), (.03, .72), (.40, .72), (.40, .75), (0, .75)], M("acero_grafito"), (x, -D / 2 - 2.8, .16), segments=24))
        for s in (-1, 1):
            tables.append(box("Silla", (x + s * .6, -D / 2 - 2.8, .60), (.45, .45, .05), M("madera_exterior"), bevel=.01))
            tables.append(box("Respaldo", (x + s * .82, -D / 2 - 2.8, .85), (.05, .45, .45), M("madera_exterior"), bevel=.01))
    merge("Mesas", tables)
    _parapet(W, D, H, "ladrillo_visto", h=.6)
    _rooftop(W, D, H, random.Random(265), units=2, tank=False)


def cafe():
    W, D, H = 8.0, 12.0, 4.2
    _volume(W, D, H, "revoque")
    for x in (-2.2, 2.2):
        box("Vidriera", (x, -D / 2 - .03, 1.8), (3.0, .06, 2.6), M("vidrio"), bevel=.006)
    _entrance(0, -D / 2 - .06, 1.2, 2.4, mat="nogal")
    _sign("CAFÉ", 0, -D / 2, 3.65, 3.0, .7, bg="nogal", fg="esmalte_blanco")
    def p(u, v):
        return Vector((-W / 2 + u * W, -D / 2 - .1 - v * 1.4, 3.20 - v * .5))
    fabric("Toldo", 24, 6, p, M("lona_verde"), .003, soft=False)
    tables = []
    for x in (-2.5, 0, 2.5):
        tables.append(lathe("Mesa", [(0, 0), (.22, 0), (.03, .04), (.03, .72), (.32, .72), (.32, .75), (0, .75)], M("acero_grafito"), (x, -D / 2 - 1.2, 0), segments=24))
        for s in (-1, 1):
            tables.append(box("Silla", (x + s * .5, -D / 2 - 1.2, .45), (.40, .40, .04), M("bambu"), bevel=.01))
    merge("Mesas", tables)
    _sidewalk(W, D, margin=2.4)


def gas_station():
    W, D = 24.0, 14.0
    box("Playa", (0, -4.0, .05), (W + 16, D + 12, .10), M("hormigon"), bevel=.01)
    for x in (-8.0, 0, 8.0):
        for y in (-3.0, 3.0):
            lathe("Columna", [(0, 0), (.35, 0), (.35, 5.4), (0, 5.4)], M("esmalte_blanco"), (x, y - 4.0, 0), segments=24)
    box("Marquesina", (0, -4.0, 5.8), (W, D, .8), M("esmalte_blanco"), bevel=.04)
    box("Banda", (0, -4.0 - D / 2 - .01, 5.8), (W, .02, .5), M("esmalte_rojo"), bevel=0)
    text_mesh("Leyenda", "COMBUSTIBLES", (0, -4.0 - D / 2 - .03, 5.8), .35, M("esmalte_blanco"), depth=.01)
    from cityworks import fuel_dispenser
    for x in (-8.0, 0, 8.0):
        moved(fuel_dispenser, Vector((x, -4.0, 0)), rotation_z=math.pi / 2)
    box("Tienda", (0, 10.0, 2.0), (14.0, 7.0, 4.0), M("esmalte_blanco"), bevel=.02)
    box("Vidriado", (0, 6.48, 1.6), (10.0, .05, 2.6), M("vidrio"), bevel=.006)
    _sign("MINIMERCADO 24 H", 0, 6.5, 3.4, 8.0, .7, bg="esmalte_rojo")
    lathe("Pilón", [(0, 0), (.5, 0), (.5, .4), (0, .4)], M("hormigon"), (W / 2 + 4.0, -14.0, 0), segments=24)
    box("Pilón de precios", (W / 2 + 4.0, -14.0, 3.5), (2.0, .5, 6.0), M("esmalte_rojo"), bevel=.04)
    for k, (name, price) in enumerate((("SUPER", "1.050"), ("PREMIUM", "1.290"), ("DIESEL", "1.120"))):
        box("Precio", (W / 2 + 4.0, -14.26, 5.4 - k * 1.2), (1.8, .02, .9), M("pintura_antracita"), bevel=.004)
        text_mesh("Nombre", name, (W / 2 + 4.0, -14.28, 5.6 - k * 1.2), .2, M("esmalte_blanco"), depth=.003)
        text_mesh("Valor", price, (W / 2 + 4.0, -14.28, 5.25 - k * 1.2), .28, M("led_ambar"), depth=.003)


def car_workshop():
    W, D, H = 20.0, 16.0, 6.0
    _volume(W, D, H, "chapa_prepintada")
    for x in (-5.0, 3.0):
        box("Portón", (x, -D / 2 - .03, 2.2), (4.5, .06, 4.2), M("acero_galvanizado"), bevel=.01)
        merge("Lamas", [box("Lama", (x, -D / 2 - .065, .4 + k * .2), (4.5, .01, .02), M("acero_grafito"), bevel=0) for k in range(20)])
    box("Oficina", (W / 2 - 2.0, -D / 2 - .03, 1.3), (2.0, .06, 2.4), M("vidrio_gris"), bevel=.006)
    _sign("TALLER MECÁNICO", 0, -D / 2, 5.2, 12.0, 1.0, bg="esmalte_amarillo", fg="pintura_antracita")
    box("Playón", (0, -D / 2 - 4.0, .03), (W, 8.0, .06), M("hormigon"), bevel=0)
    lift = []
    for s in (-1, 1):
        lift.append(box("Columna de elevador", (-5.0 + s * 1.6, -D / 2 + 3.0, 2.0), (.30, .40, 4.0), M("esmalte_rojo"), bevel=.02))
        lift.append(box("Brazo de elevador", (-5.0 + s * 1.0, -D / 2 + 3.0, 1.2), (1.0, .2, .12), M("esmalte_rojo"), bevel=.01))
    merge("Elevador", lift)


def parking_garage():
    W, D, fh, levels = 40.0, 32.0, 3.0, 4
    conc = M("hormigon")
    for k in range(levels + 1):
        box("Losa", (0, 0, k * fh + .15), (W, D, .30), conc, bevel=.02)
        if k:
            for s in (-1, 1):
                box("Antepecho", (0, s * (D / 2 - .1), k * fh + .75), (W, .20, .9), conc, bevel=.01)
                box("Antepecho", (s * (W / 2 - .1), 0, k * fh + .75), (.20, D, .9), conc, bevel=.01)
    for x in [-W / 2 + 1 + k * 7.6 for k in range(6)]:
        for y in [-D / 2 + 1 + k * 7.5 for k in range(5)]:
            box("Columna", (x, y, levels * fh / 2), (.6, .6, levels * fh), conc, bevel=.01)
    for k in range(levels):
        r = box("Rampa", (W / 2 - 4.0, 0, k * fh + fh / 2 + .15), (6.0, 14.0, .30), conc, bevel=.02)
        r.rotation_euler.x = math.atan2(fh, 14.0) * (1 if k % 2 == 0 else -1)
    box("Torre de escalera", (-W / 2 + 2.5, -D / 2 + 2.5, levels * fh / 2 + 1.0), (4.0, 4.0, levels * fh + 2.0), M("revoque"), bevel=.02)
    _sign("ESTACIONAMIENTO", 0, -D / 2, fh * 1.5, 14.0, 1.2, bg="esmalte_azul")
    box("Barrera", (5.0, -D / 2 - .5, 1.0), (3.5, .08, .1), M("esmalte_rojo"), bevel=.01)
    text_mesh("Altura", "ALTURA MÁX. 2,10 m", (0, -D / 2 - .03, fh - .5), .3, M("esmalte_amarillo"), depth=.01)


BUILDERS = {
    161: single_house, 162: duplex, 163: lowrise_apartments, 164: detached_garage, 165: carport,
    241: town_hall, 242: hospital, 243: private_clinic, 244: school, 245: university, 246: public_library,
    247: police_station, 248: fire_station, 249: train_station, 250: bus_terminal, 251: airport, 252: museum,
    253: theater, 254: cinema, 255: stadium, 256: sports_center, 257: natatorium, 258: shopping_mall,
    259: supermarket, 260: pharmacy, 261: bank_branch, 262: atm_kiosk, 263: post_office, 264: hotel,
    265: restaurant, 266: cafe, 267: gas_station, 268: car_workshop, 269: parking_garage,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
