"""Lote PR-L2 (mobiliario urbano). Paso 33: equipamiento de vereda y plaza (15 IDs, 526–540).

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Leyendas genéricas, sin marcas ni operadores reales.
"""
import math
import random

import bpy
from mathutils import Vector, Matrix

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, lathe, loft, cutter_box, cut, merge, finish, handle_bar, knob
from furniture import text_mesh
from neighborhood import extrude_y, torus, joined_cutter, moved, shrub, _soil

M = pbr.get

DESCRIPTIONS = {
    526: "Biciestación de reparación con poste y brazos para colgar la bicicleta, herramientas con cable de acero e inflador de pie.",
    527: "Barrera abatible de estacionamiento con gabinete motor, brazo de 3,5 m a franjas rojas y blancas y apoyo de brazo.",
    528: "Gabinete de fibra óptica de vereda sobre zócalo de hormigón, con dos puertas, cerraduras, ventilación y rotulado.",
    529: "Estación de carga para bicicletas eléctricas: columna con cuatro tomas, pantalla y aros de amarre.",
    530: "Puesto de diarios cerrado con persianas de chapa, alero, carteles y zócalo, de 2,40 × 1,60 m.",
    531: "Módulo de orientación turística con techito, plano de la ciudad, pictograma de información y textos.",
    532: "Taquilla urbana de paquetería de 2,0 m con casilleros de tres tamaños, pantalla, teclado, lector y alero.",
    533: "Macetero vial de hormigón de 2,0 × 0,80 m con asiento de listones de madera y arbusto.",
    534: "Contenedor soterrado de residuos: buzón de acero con boca y pedal sobre plataforma de 1,6 × 1,6 m.",
    535: "Barrera antivehículos retráctil: bolardo de acero de 0,80 m con bandas reflectivas, aro LED y tapa de piso.",
    536: "Fuente pública para mascotas: columna con bebedero para personas, bebedero bajo para perros y pulsador de pie.",
    537: "Rampa portátil de escenario de aluminio con superficie antideslizante, barandas y descanso, para 0,60 m de altura.",
    538: "Pérgola fotovoltaica para plaza de 5,0 × 3,0 m con columnas, vigas, seis paneles solares y banco.",
    539: "Soporte de patinetes compartidos con cinco anclajes, cartel y demarcación de piso.",
    540: "Valla plegable para eventos: dos tramos de 2,0 m de caño galvanizado con barrotes, ganchos y pies.",
}


def _post_sign(x, y, z, w, h, title, body="", mat="esmalte_azul", rot=0.0):
    parts = [box("Cartel", (0, 0, 0), (w, .012, h), M(mat), bevel=.004),
             text_mesh("Título", title, (0, -.007, h * .28), h * .17, M("esmalte_blanco"), depth=.0015)]
    if body:
        parts.append(text_mesh("Texto", body, (0, -.007, -h * .15), h * .085, M("esmalte_blanco"), depth=.001))
    sign = merge("Cartel", parts)
    sign.location, sign.rotation_euler.z = (x, y, z), rot
    return sign


# --------------------------------------------------------------------------- 526 · biciestación

def bike_repair_station():
    green = M("pintura_verde")
    box("Placa de anclaje", (0, 0, .006), (.25, .25, .012), M("acero_galvanizado"), bevel=.002)
    lathe("Columna", [(0, 0), (.06, 0), (.06, 1.20), (.055, 1.22), (0, 1.22)], green, segments=40)
    for s in (-1, 1):
        tube_path("Brazo", [(0, 0, 1.15), (s * .10, -.05, 1.25), (s * .26, -.10, 1.32), (s * .30, -.10, 1.38)], .016, green, vertices=12, bend=.04)
        lathe("Funda", [(0, 0), (.022, 0), (.022, .06), (0, .06)], M("caucho"), (s * .30, -.10, 1.33), segments=16)
    tools = []
    for k, x in enumerate((-.045, -.015, .015, .045)):
        z0 = .95
        tools.append(tube_path("Cable", [(x, -.062, 1.05), (x, -.075, .98), (x, -.072, z0)], .002, M("cromo"), vertices=6, bend=.01))
        if k % 2:
            tools.append(box("Llave", (x, -.072, z0 - .08), (.016, .006, .15), M("cromo"), bevel=.002))
            tools.append(torus("Boca", (x, -.072, z0 - .165), .018, .006, M("cromo"), "+y", 16, 6))
        else:
            tools.append(lathe("Mango", [(0, 0), (.012, 0), (.012, .08), (0, .08)], M("esmalte_rojo"), (x, -.072, z0 - .09), segments=12))
            tools.append(rod("Punta", (x, -.072, z0 - .09), (x, -.072, z0 - .17), .003, M("cromo"), 8))
    merge("Herramientas", tools)
    for x in (-.045, -.015, .015, .045):
        torus("Ojal", (x, -.06, 1.05), .008, .002, M("cromo"), "+x", 12, 6)
    # Inflador de pie.
    box("Base del inflador", (.45, .05, .005), (.16, .16, .01), M("acero_galvanizado"), bevel=.002)
    lathe("Inflador", [(0, 0), (.045, 0), (.045, .80), (.03, .84), (0, .84)], green, (.45, .05, 0), segments=32)
    cylinder("Manómetro", (.45, -.002, .70), .035, .02, M("cromo"), 32, AXES["-y"], bevel=.003)
    cylinder("Cuadrante", (.45, -.0125, .70), .028, .002, M("esmalte_blanco"), 32, AXES["-y"], bevel=0)
    tube_path("Manguera", [(.45, -.04, .60), (.40, -.10, .45), (.36, -.08, .80), (.40, -.07, .90)], .007, M("plastico_negro"), vertices=10, bend=.05)
    _post_sign(0, -.065, .60, .18, .22, "TALLER", "BICIS\nLIBRE", mat="pintura_verde")


# --------------------------------------------------------------------------- 527 · barrera de estacionamiento

def parking_barrier():
    box("Base", (0, 0, .01), (.40, .40, .02), M("acero_galvanizado"), bevel=.003)
    box("Gabinete", (0, 0, .52), (.32, .30, 1.00), M("esmalte_amarillo"), bevel=.015)
    box("Tapa", (0, 0, 1.035), (.34, .32, .03), M("pintura_antracita"), bevel=.006)
    box("Puerta de servicio", (0, -.152, .45), (.24, .006, .70), M("esmalte_amarillo"), bevel=.003)
    cylinder("Cerradura", (.08, -.156, .70), .01, .006, M("cromo"), 16, AXES["-y"], bevel=.001)
    cylinder("Eje", (.17, 0, .90), .05, .06, M("acero_grafito"), 32, AXES["+x"], bevel=.006)
    arm = []
    L = 3.5
    for k in range(7):
        x0 = .20 + k * L / 7
        arm.append(box("Brazo", (x0 + L / 14, 0, .90), (L / 7 - .002, .05, .09), M("esmalte_rojo_liso" if k % 2 == 0 else "esmalte_blanco"), bevel=.008))
    merge("Brazo", arm)
    cylinder("Tapón", (.20 + L + .005, 0, .90), .03, .02, M("plastico_negro"), 16, AXES["+x"], bevel=.004)
    box("Poste de apoyo", (L + .05, 0, .40), (.06, .06, .80), M("esmalte_amarillo"), bevel=.006)
    tube_path("Horquilla", [(L + .05, -.06, .83), (L + .05, -.06, .80), (L + .05, .06, .80), (L + .05, .06, .83)], .008, M("acero_galvanizado"), vertices=8, bend=.01)
    box("Base del apoyo", (L + .05, 0, .006), (.16, .16, .012), M("acero_galvanizado"), bevel=.002)
    lathe("Luz", [(0, 0), (.035, 0), (.035, .05), (0, .07)], M("led_ambar"), (0, 0, 1.05), segments=24)


# --------------------------------------------------------------------------- 528 · gabinete de fibra

def fiber_cabinet():
    gray = M("chapa_prepintada")
    box("Zócalo", (0, 0, .10), (.86, .42, .20), M("hormigon"), bevel=.008)
    box("Gabinete", (0, 0, .78), (.80, .36, 1.16), gray, bevel=.01)
    box("Techo", (0, 0, 1.375), (.86, .42, .03), gray, bevel=.006)
    for s in (-1, 1):
        box("Puerta", (s * .1975, -.183, .78), (.385, .008, 1.10), gray, bevel=.004)
        handle_bar("Manija", (s * .03, -.19, .70), (s * .03, -.19, .82), .02, .008, M("acero_grafito"), axis="-y")
        cylinder("Cerradura", (s * .03, -.19, .90), .012, .01, M("cromo"), 16, AXES["-y"], bevel=.002)
        merge("Ventilación", [box("Lama", (s * .1975, -.188, .34 + k * .025), (.28, .006, .01), gray, bevel=.002) for k in range(5)])
    box("Etiqueta", (-.1975, -.188, 1.18), (.20, .002, .08), M("esmalte_amarillo"), bevel=.001)
    text_mesh("Rótulo", "FIBRA ÓPTICA\nNO ABRIR", (-.1975, -.1895, 1.18), .022, M("plastico_negro"), depth=.0006)
    text_mesh("Número", "NODO 2047", (.1975, -.1885, 1.20), .022, M("esmalte_blanco"), depth=.0006)


# --------------------------------------------------------------------------- 529 · carga de bicicletas

def bike_charger():
    dark = M("pintura_antracita")
    box("Placa", (0, 0, .006), (.30, .30, .012), M("acero_galvanizado"), bevel=.002)
    body = loft("Columna", [(0, 0, 0, .12, .08, 4), (0, 0, 1.30, .12, .08, 4), (0, 0, 1.36, .10, .06, 4)], dark, count=48)
    box("Frente", (0, -.081, .80), (.20, .004, 1.0), M("lona_verde"), bevel=.002)
    box("Pantalla", (0, -.085, 1.12), (.14, .004, .09), M("vidrio_negro"), bevel=.002)
    text_mesh("Leyenda", "CARGA\nE-BICI", (0, -.0875, 1.12), .022, M("led_verde"), depth=.0006)
    for k, (x, z) in enumerate(((-.05, .80), (.05, .80), (-.05, .62), (.05, .62))):
        cylinder("Toma", (x, -.086, z), .028, .012, M("plastico_negro"), 24, AXES["-y"], bevel=.003)
        lathe("Tapa de toma", [(0, 0), (.02, 0), (.02, .004), (0, .004)], M("plastico_azul" if k % 2 else "esmalte_amarillo"), (x, -.092, z), "-y", 20)
    for s in (-1, 1):
        tube_path("Aro de amarre", [(s * .45, .30, 0), (s * .45, .30, .65), (s * .45, -.30, .65), (s * .45, -.30, 0)], .024, M("acero_galvanizado"), vertices=12, bend=.15)
    lathe("Luz de estado", [(0, 0), (.06, 0), (.04, .02), (0, .025)], M("led_azul"), (0, 0, 1.36), segments=24)


# --------------------------------------------------------------------------- 530 · puesto de diarios cerrado

def closed_newsstand():
    green = M("pintura_verde")
    W, D, H = 2.40, 1.60, 2.40
    box("Zócalo", (0, 0, .08), (W, D, .16), M("hormigon"), bevel=.006)
    box("Cuerpo", (0, 0, 1.25), (W - .02, D - .02, 2.0), green, bevel=.01)
    roof = loft("Techo", [(0, 0, H - .14, W / 2 + .25, D / 2 + .25, 6), (0, 0, H - .06, W / 2 + .25, D / 2 + .25, 6), (0, 0, H + .06, W / 2 - .2, D / 2 - .2, 4)], green, count=64)
    # Persianas de chapa (frente y laterales) con su cajón y guías.
    for side, (cx, cy, w, rot) in enumerate(((0, -D / 2, W - .24, 0.0), (-W / 2, 0, D - .24, -math.pi / 2), (W / 2, 0, D - .24, math.pi / 2))):
        n = Vector((math.sin(rot), -math.cos(rot), 0))
        t = Vector((math.cos(rot), math.sin(rot), 0))
        c = Vector((cx, cy, 0)) + n * .02
        size = (w, .012, .05) if not rot else (.012, w, .05)
        merge("Persiana", [box("Lama", tuple(c + Vector((0, 0, .30 + k * .055))), size, M("acero_galvanizado"), bevel=.004) for k in range(32)])
        box("Cajón de persiana", tuple(c + n * .05 + Vector((0, 0, 2.12))), (w + .10, .14, .18) if not rot else (.14, w + .10, .18), green, bevel=.006)
        for s in (-1, 1):
            g = c + t * s * (w / 2 + .02) + Vector((0, 0, 1.17))
            box("Guía", tuple(g), (.04, .05, 1.74) if not rot else (.05, .04, 1.74), green, bevel=.003)
        box("Candado", tuple(c + n * .02 + Vector((0, 0, .34))), (.05, .03, .07), M("bronce"), bevel=.006)
    for s in (-1, 1):
        sign = _post_sign(0, s * (D / 2 + .25), H - .10, 1.8, .16, "DIARIOS Y REVISTAS", mat="lona_verde", rot=0 if s < 0 else math.pi)
    box("Puerta trasera", (.6, D / 2 - .002, 1.10), (.80, .02, 1.85), green, bevel=.004)
    handle_bar("Manija", (.30, D / 2 + .01, 1.0), (.30, D / 2 + .01, 1.12), .02, .008, M("acero_grafito"), axis="+y")


# --------------------------------------------------------------------------- 531 · orientación turística

def tourist_totem():
    dark = M("pintura_antracita")
    for x in (-.55, .55):
        box("Parante", (x, 0, 1.10), (.08, .12, 2.20), dark, bevel=.006)
    box("Base", (0, 0, .05), (1.30, .30, .10), M("hormigon"), bevel=.008)
    box("Panel", (0, 0, 1.25), (1.02, .06, 1.40), dark, bevel=.004)
    roof = box("Techito", (0, 0, 2.25), (1.30, .40, .04), M("acero_cepillado"), bevel=.006)
    for s in (-1, 1):
        y = s * .032
        box("Plano", (0, y, 1.30), (.94, .004, .94), M("esmalte_blanco"), bevel=.001)
        rot = (math.pi / 2, 0, 0 if s < 0 else math.pi)
        rng = random.Random(531 + s)
        blocks = []
        for i in range(7):
            for j in range(7):
                if rng.random() < .8:
                    blocks.append(box("Manzana", (-.40 + i * .133, y + s * .0025, .90 + j * .115), (.10, .001, .085), M(rng.choice(("pintura_verde", "terracota", "chapa_prepintada"))), bevel=0))
        merge("Manzanas del plano", blocks)
        box("Recorrido", (0, y + s * .003, 1.30), (.90, .001, .012), M("esmalte_rojo"), bevel=0)
        sphere("Usted está aquí", (.05, y + s * .004, 1.16), .02, M("esmalte_rojo"), segments=16)
        box("Franja de título", (0, y + s * .0025, 1.86), (.94, .001, .14), M("esmalte_azul"), bevel=0)
        text_mesh("Título", "CENTRO · PLANO DE LA ZONA", (0, y + s * .0035, 1.86), .05, M("esmalte_blanco"), rotation=rot, depth=.001)
        cylinder("Pictograma", (.38, y + s * .004, .66), .07, .004, M("esmalte_azul"), 40, AXES["-y"] if s < 0 else AXES["+y"], bevel=0)
        text_mesh("i", "i", (.38, y + s * .007, .66), .10, M("esmalte_blanco"), rotation=rot, depth=.001)
        text_mesh("Leyenda", "MUSEOS · PLAZAS\nTRANSPORTE", (-.15, y + s * .0035, .66), .035, M("pintura_antracita"), rotation=rot, depth=.001)


# --------------------------------------------------------------------------- 532 · taquilla de paquetería

def parcel_locker():
    body = M("laca_blanca")
    W, D, H = 2.0, .60, 1.90
    box("Gabinete", (0, .02, H / 2 + .05), (W, D - .04, H), body, bevel=.008)
    box("Zócalo", (0, .02, .025), (W - .04, D - .08, .05), M("pintura_antracita"), bevel=.003)
    box("Alero", (0, -.02, H + .09), (W + .10, D + .10, .06), M("acero_grafito"), bevel=.006)
    cols = (-.80, -.40, .40, .80)
    doors = []
    for x in cols:
        z = .10
        for h in (.42, .30, .30, .20, .20, .20, .12):
            doors.append(box("Puerta", (x, -D / 2 + .01, z + h / 2), (.385, .012, h - .012), M("lona_azul") if h > .35 else body, bevel=.003))
            doors.append(box("Tirador", (x + .15, -D / 2 + .002, z + h / 2), (.012, .008, .05), M("acero_grafito"), bevel=.002))
            z += h + .004
    merge("Puertas", doors)
    box("Módulo central", (0, -D / 2 + .01, .975), (.39, .012, 1.75), M("pintura_antracita"), bevel=.003)
    box("Pantalla", (0, -D / 2 + .003, 1.40), (.30, .004, .22), M("vidrio_negro"), bevel=.002)
    text_mesh("Leyenda", "RETIRÁ TU\nPAQUETE", (0, -D / 2 + .0005, 1.40), .035, M("led_verde"), depth=.0006)
    merge("Teclado", [box("Tecla", (-.06 + (k % 3) * .06, -D / 2 + .002, 1.15 - (k // 3) * .05), (.045, .008, .035), M("acero_cepillado"), bevel=.003) for k in range(12)])
    box("Lector", (0, -D / 2 + .001, .90), (.12, .01, .08), M("vidrio_negro"), bevel=.004)
    text_mesh("Rótulo", "PAQUETES 24 H", (0, -D / 2 - .03, H + .09), .04, M("esmalte_blanco"), depth=.0015)


# --------------------------------------------------------------------------- 533 · macetero con asiento

def planter_bench():
    conc = M("hormigon")
    L, Wd, H = 2.0, .80, .45
    shell = box("Macetero", (0, 0, H / 2), (L, Wd, H), conc, bevel=.012)
    cut(shell, cutter_box((.25, 0, H / 2 + .08), (L - .62, Wd - .16, H)))
    _soil("Tierra", (L - .62) / 2 - .01, (Wd - .16) / 2 - .01, H - .12, .06).location.x = .25
    for k in range(6):
        box("Listón", (-.70, -.33 + k * .132, H + .025), (.56, .11, .05), M("madera_exterior"), bevel=.006)
    for x in (-.94, -.46):
        box("Ménsula", (x, 0, H + .005), (.05, .74, .01), M("acero_grafito"), bevel=.002)
    moved(lambda: shrub(533, ground=0.0, scale=.55, outer=4500, tip_leaves=30, mains=7), Vector((.25, 0, H - .07)))


# --------------------------------------------------------------------------- 534 · contenedor soterrado

def underground_bin():
    steel = M("acero_galvanizado")
    box("Plataforma", (0, 0, .01), (1.6, 1.6, .02), steel, bevel=.003)
    merge("Estrías", [box("Estría", (0, -.75 + k * .1, .021), (1.56, .02, .002), steel, bevel=0) for k in range(16)])
    body = loft("Buzón", [(0, 0, .02, .30, .30, 3), (0, 0, 1.05, .30, .30, 3), (0, 0, 1.15, .22, .22, 2.5)], M("pintura_antracita"), count=64)
    box("Boca", (0, -.29, .92), (.34, .06, .22), M("plastico_negro"), bevel=.02)
    box("Tapa de boca", (0, -.322, .95), (.30, .012, .16), M("lona_verde"), bevel=.006)
    handle_bar("Tirador", (-.08, -.33, 1.00), (.08, -.33, 1.00), .02, .01, M("cromo"), axis="-y")
    box("Soporte de pedal", (0, -.268, .063), (.24, .13, .081), M("acero_grafito"), bevel=.007)
    box("Pedal", (0, -.36, .07), (.22, .16, .03), M("acero_grafito"), bevel=.005)
    box("Etiqueta", (0, -.302, .62), (.28, .004, .18), M("lona_verde"), bevel=.002)
    text_mesh("Leyenda", "RESIDUOS\nRECICLABLES", (0, -.3045, .62), .03, M("esmalte_blanco"), depth=.001)
    torus("Gancho de izaje", (0, 0, 1.19), .05, .012, M("cromo"), "+y", 24, 8)


# --------------------------------------------------------------------------- 535 · bolardo retráctil

def retractable_bollard():
    steel = M("inox_electro")
    box("Tapa de piso", (0, 0, .005), (.42, .42, .01), M("acero_cepillado"), bevel=.002)
    torus("Aro LED", (0, 0, .011), .155, .006, M("led_ambar"), "+z", 64, 8)
    lathe("Bolardo", [(0, .0), (.137, 0), (.137, .78), (.13, .80), (0, .80)], steel, segments=64)
    for z in (.62, .70):
        lathe("Banda reflectiva", [(.138, 0), (.140, 0), (.140, .04), (.138, .04)], M("esmalte_rojo_liso"), (0, 0, z), segments=64, closed=True)
    lathe("Tapa", [(0, 0), (.125, 0), (.12, .006), (0, .008)], M("plastico_negro"), (0, 0, .80), segments=48)
    for a in range(4):
        t = a * math.pi / 2 + math.pi / 4
        cylinder("Tornillo", (.18 * math.cos(t), .18 * math.sin(t), .011), .008, .003, M("cromo"), 6, bevel=.001)


# --------------------------------------------------------------------------- 536 · fuente para mascotas

def pet_fountain():
    steel = M("inox_electro")
    chrome = M("cromo")
    box("Losa", (-.04, 0, .03), (1.12, .76, .06), M("hormigon"), bevel=.008)
    cylinder("Brida de anclaje", (0, .12, .071), .142, .024, steel, 48, bevel=.004)
    lathe("Columna", [(0, 0), (.102, 0), (.102, .81), (.097, .875), (0, .875)],
          steel, (0, .12, .072), segments=48)
    bowl = [(0, 0), (.067, 0), (.153, .044), (.18, .078), (.18, .099),
            (.168, .102), (.145, .073), (.059, .022), (0, .022)]
    box("Ménsula de pileta", (0, -.033, .865), (.112, .276, .075), steel, bevel=.022)
    lathe("Pileta superior", bowl, steel, (0, -.126, .895), segments=64)
    tube_path("Pico superior", [(.065, -.022, .971), (.065, -.038, 1.078), (.044, -.105, 1.079)],
              .012, chrome, vertices=16, bend=.028)
    box("Pulsador", (0, .015, .751), (.054, .032, .054), chrome, bevel=.010)
    box("Apoyo del bebedero de perros", (-.21, .020, .117), (.332, .101, .074), steel, bevel=.020)
    cylinder("Pedestal del bebedero", (-.320, .009, .109), .074, .104, steel, 36, bevel=.008)
    lathe("Bebedero de perros", bowl, steel, (-.320, .009, .156), segments=64)
    tube_path("Pico bajo", [(-.085, .067, .290), (-.171, .063, .290), (-.217, .038, .268)],
              .011, chrome, vertices=16, bend=.018)
    box("Soporte de pedal", (.105, -.009, .092), (.172, .125, .062), steel, bevel=.011)
    box("Pedal", (.137, -.110, .091), (.124, .148, .030), M("acero_grafito"), bevel=.006)
    box("Rejilla", (-.055, -.268, .061), (.61, .124, .006), M("fundicion"), bevel=.002)
    for x in (-.29, -.14, .14, .26):
        cylinder("Anclaje de losa", (x, .194, .063), .009, .009, chrome, 6, bevel=.001)
    box("Soporte de placa", (0, .023, .55), (.129, .034, .107), steel, bevel=.005)
    box("Placa", (0, .003, .55), (.120, .010, .099), M("esmalte_azul"), bevel=.003)
    text_mesh("Leyenda", "AGUA\nMASCOTAS", (0, -.004, .55), .018, M("esmalte_blanco"), depth=.0006)


# --------------------------------------------------------------------------- 537 · rampa de escenario

def stage_ramp():
    alu = M("acero_cepillado")
    W, L, H = 1.20, 2.40, .60
    a = math.atan2(H, L)
    deck = box("Superficie", (0, 0, 0), (W, math.hypot(L, H), .04), alu, bevel=.004)
    deck.rotation_euler.x = a
    deck.location = (0, -L / 2, H / 2 + .02)
    ribs = [box("Antideslizante", (0, -L + (k + .5) * L / 24, (k + .5) * H / 24 + .043), (W - .06, .012, .004), M("caucho"), bevel=0) for k in range(24)]
    for r in ribs:
        r.rotation_euler.x = a
    merge("Antideslizante", ribs)
    box("Descanso", (0, .40, H), (W, .80, .04), alu, bevel=.004)
    for x in (-W / 2 + .03, W / 2 - .03):
        for y in (.06, .74):
            box("Pata", (x, y, H / 2 - .01), (.05, .05, H - .02), alu, bevel=.003)
        box("Larguero", (x, -L / 2, H / 2 - .03), (.05, L * 1.02, .06), alu, bevel=.003).rotation_euler.x = a
        for y in (-L + .15, -L / 2, .0, .74):
            z0 = H * (1 + y / L) if y < 0 else H
            rod("Parante", (x, y, max(z0, .03)), (x, y, max(z0, .03) + .90), .02, alu, 12)
        tube_path("Pasamanos", [(x, -L + .15, .90 + H * .15 / L), (x, 0, H + .90), (x, .74, H + .90)], .021, alu, vertices=12, bend=.10)
        tube_path("Baranda media", [(x, -L + .15, .45 + H * .15 / L), (x, 0, H + .45), (x, .74, H + .45)], .015, alu, vertices=10, bend=.10)
    box("Labio", (0, -L - .04, .006), (W, .10, .012), alu, bevel=.002)


# --------------------------------------------------------------------------- 538 · pérgola fotovoltaica

def solar_pergola():
    steel = M("pintura_antracita")
    Lx, Ly, H = 5.0, 3.0, 3.0
    for x in (-Lx / 2 + .15, Lx / 2 - .15):
        for y in (-Ly / 2 + .15, Ly / 2 - .15):
            box("Columna", (x, y, H / 2), (.12, .12, H), steel, bevel=.004)
            box("Placa", (x, y, .006), (.30, .30, .012), steel, bevel=.002)
    for y in (-Ly / 2 + .15, Ly / 2 - .15):
        box("Viga", (0, y, H + .08), (Lx, .12, .16), steel, bevel=.004)
    for x in (-2.0, -1.0, 0, 1.0, 2.0):
        box("Correa", (x, 0, H + .20), (.06, Ly + .2, .08), steel, bevel=.003)
    panels = []
    for i in range(3):
        for j in range(2):
            cx, cy = -1.70 + i * 1.70, -.58 + j * 1.16
            panels.append(box("Marco de panel", (cx, cy, H + .26), (1.68, 1.12, .035), M("acero_cepillado"), bevel=.003))
            panels.append(box("Celdas", (cx, cy, H + .2785), (1.64, 1.08, .002), M("vidrio_negro"), bevel=0))
            for k in range(1, 10):
                panels.append(box("Separación", (cx - .82 + k * .164, cy, H + .2795), (.002, 1.08, .0005), M("cromo"), bevel=0))
    merge("Paneles", panels)
    tube_path("Cable", [(Lx / 2 - .15, -Ly / 2 + .21, H), (Lx / 2 - .15, -Ly / 2 + .21, .40)], .012, M("plastico_negro"), vertices=8, bend=0)
    box("Inversor", (Lx / 2 - .15, -Ly / 2 + .27, 1.20), (.30, .10, .40), M("esmalte_blanco"), bevel=.01)
    for x in (-1.0, 1.0):
        for s in (-.18, .18):
            box("Listón", (x, s * .55, .45), (1.60, .10, .04), M("madera_exterior"), bevel=.004)
        for dx in (-.65, .65):
            box("Pie de banco", (x + dx, 0, .22), (.06, .30, .44), steel, bevel=.004)


# --------------------------------------------------------------------------- 539 · soporte de patinetes

def scooter_dock():
    green = M("lona_verde")
    box("Demarcación", (0, -.40, .001), (2.40, 1.20, .002), M("pintura_vial_verde"), bevel=0)
    box("Viga", (0, .10, .08), (2.20, .12, .16), M("pintura_antracita"), bevel=.006)
    for k in range(5):
        x = -.88 + k * .44
        box("Anclaje", (x, .02, .30), (.10, .08, .30), M("pintura_antracita"), bevel=.015)
        box("Cerrojo", (x, -.022, .36), (.05, .01, .06), M("led_verde"), bevel=.004)
        box("Ranura", (x, -.022, .22), (.04, .006, .08), M("plastico_negro"), bevel=.002)
    rod("Poste", (1.20, .10, 0), (1.20, .10, 1.60), .03, M("pintura_antracita"), 16)
    _post_sign(1.20, .065, 1.40, .40, .30, "PATINETES", "ESTACIONÁ AQUÍ", mat="lona_verde")


# --------------------------------------------------------------------------- 540 · valla plegable

def _barrier_section(x0):
    steel = M("acero_galvanizado")
    L, H = 2.0, 1.05
    parts = [tube_path("Marco", [(x0, 0, .12), (x0, 0, H), (x0 + L, 0, H), (x0 + L, 0, .12), (x0, 0, .12)], .019, steel, vertices=12, bend=.05)]
    for k in range(1, 14):
        x = x0 + k * L / 14
        parts.append(rod("Barrote", (x, 0, .12), (x, 0, H), .009, steel, 10))
    for x in (x0 + .12, x0 + L - .12):
        parts.append(tube_path("Pie", [(x - .30, 0, .01), (x - .10, 0, .02), (x, 0, .12), (x + .10, 0, .02), (x + .30, 0, .01)], .015, steel, vertices=8, bend=.04))
        parts.append(rod("Pata", (x, 0, .02), (x, 0, .12), .015, steel, 10))
    parts.append(tube_path("Gancho", [(x0 + L, 0, .85), (x0 + L + .05, 0, .85), (x0 + L + .05, 0, .80)], .009, steel, vertices=8, bend=.015))
    parts.append(torus("Ojal", (x0 - .03, 0, .82), .018, .006, steel, "+z", 16, 6))
    return merge("Tramo de valla", parts)


def event_barrier():
    _barrier_section(-2.05)
    s2 = _barrier_section(.03)
    s2.rotation_euler.z = math.radians(-12)
    s2.location.x = 0


BUILDERS = {
    526: bike_repair_station, 527: parking_barrier, 528: fiber_cabinet, 529: bike_charger, 530: closed_newsstand,
    531: tourist_totem, 532: parcel_locker, 533: planter_bench, 534: underground_bin, 535: retractable_bollard,
    536: pet_fountain, 537: stage_ramp, 538: solar_pergola, 539: scooter_dock, 540: event_barrier,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
