"""Lote PR-J (vehículos). Paso 36: bicicletas, motos, autos, utilitarios, camiones, colectivos, máquinas viales,
ferrocarril y tranvía (33 IDs, incluye el food truck 299).

Metros, Z arriba, frente hacia −Y, ruedas apoyadas en z = 0. Carrocerías genéricas modeladas por estaciones
(secciones superelípticas a lo largo del largo), sin marcas, logos ni diseños de fabricantes reales.
Patentes y leyendas inventadas.
"""
import math
import random

import bpy
from mathutils import Vector, Matrix

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, lathe, loft, cutter_box, cutter, cut, merge, finish, handle_bar
from furniture import text_mesh
from neighborhood import extrude_y, torus, joined_cutter, moved, fabric

M = pbr.get

DESCRIPTIONS = {
    222: "Bicicleta infantil rodado 16 con cuadro pintado, rueditas, guardabarros, canasto, asiento y pedales.",
    223: "Monopatín infantil de aluminio con plataforma, manubrio en T, puños, ruedas de poliuretano y freno trasero.",
    224: "Triciclo infantil con cuadro, rueda delantera con pedales, dos ruedas traseras, asiento y canasto.",
    225: "Motocicleta de calle de 150 cc estacionada sobre el pie lateral, con tanque, motor, escape, horquilla y espejos.",
    226: "Automóvil compacto de cinco puertas genérico, con faros, paragolpes, espejos, manijas y patentes.",
    227: "Camioneta pickup doble cabina genérica con caja de carga, barra antivuelco, estribos y llantas de acero.",
    228: "Remolque de carga liviano de un eje con caja de chapa, guardabarros, lanza, enganche, rueda de apoyo y luces.",
    275: "Autobús urbano de 12 m de piso bajo con puertas dobles, ventanillas, cartel de destino, espejos y patente.",
    276: "Colectivo articulado de 18 m con dos módulos, fuelle de articulación, tres puertas y cartel de destino.",
    277: "Taxi sedán genérico negro y amarillo con letrero luminoso de techo y número de licencia.",
    278: "Patrullero sedán genérico blanco y azul con barra de luces, leyenda POLICÍA y número de móvil.",
    279: "Autobomba urbana con cabina doble, cajoneras, panel de bomba, escalera de techo, mangueras y balizas.",
    280: "Ambulancia en furgón alto con franjas, balizas, leyenda AMBULANCIA y puertas traseras.",
    281: "Camión recolector de basura con caja compactadora, tolva trasera, estribos y balizas.",
    282: "Camión repartidor con furgón térmico, cortina trasera, cabina y leyenda genérica.",
    283: "Camión cisterna con tanque de 3 ejes, válvulas, escalera, pasarela y rombos de seguridad.",
    284: "Grúa móvil sobre camión de tres ejes con pluma telescópica, cabina de grúa y estabilizadores desplegados.",
    285: "Excavadora sobre orugas de 20 t con superestructura, cabina, pluma, brazo, balde y contrapeso.",
    286: "Retroexcavadora con pala cargadora delantera, brazo retro trasero, cabina ROPS y estabilizadores.",
    287: "Camión hormigonera con trompo de 8 m³, canaleta, escalera, tanque de agua y tres ejes.",
    288: "Apisonadora vibratoria con rodillo delantero, ruedas traseras, cabina ROPS y baliza.",
    299: "Food truck en furgón con ventana de atención, toldo, mostrador, pizarra de menú y luces.",
    313: "Vagón de pasajeros de 20 m con ventanillas, puertas, fuelles de intercomunicación y bogies.",
    314: "Locomotora diésel de 18 m con cabina, capó, ventilaciones, barandas, bogies de tres ejes y faros.",
    371: "Patinete eléctrico compartido con plataforma, manubrio con display, ruedas de 10″, batería y código.",
    372: "Motocicleta de delivery de 110 cc con caja térmica trasera, parabrisas y pie lateral.",
    373: "Furgoneta de reparto urbano con techo alto, puerta corrediza, puertas traseras y leyenda genérica.",
    374: "Bicicleta de carga de dos ruedas con caja delantera de madera, pie doble y asistencia eléctrica.",
    375: "Triciclo de reparto con caja trasera cerrada, cuadro reforzado y asiento.",
    376: "Motocicleta policial con baliza, sirena, maletas laterales, parabrisas y leyenda POLICÍA.",
    377: "Camión de bomberos con escalera mecánica giratoria sobre torreta, estabilizadores y cajoneras.",
    378: "Autobús turístico de dos pisos con piso superior descubierto, barandas y escalera.",
    379: "Tranvía de piso bajo de dos módulos, pantógrafo, puertas dobles y cartel de destino.",
}


# --------------------------------------------------------------------------- piezas comunes

def _hull(name, stations, mat, n=4.0, count=48):
    """Carrocería por estaciones a lo largo de Y: [(y, semiancho, z inferior, z superior)], de adelante (−Y) hacia atrás."""
    stations = sorted(stations)
    secs = [(0, -(zb + zt) / 2, y, hw, (zt - zb) / 2, n) for y, hw, zb, zt in stations]
    obj = loft(name, secs, mat, count=count)
    obj.rotation_euler.x = -math.pi / 2
    return obj


def wheel(name, c, r, w, rim="acero_cepillado", spokes=5, hub=.6, outer=1):
    """Rueda con cubierta, llanta y rayos, eje X. outer = ±1 indica el lado visible de la llanta."""
    x, y, z = c
    prof = [(r * hub, -w / 2), (r * .93, -w / 2), (r, -w * .32), (r, w * .32), (r * .93, w / 2), (r * hub, w / 2)]
    parts = [lathe(name, prof, M("caucho"), (x, y, z), "+x", 48, closed=True)]
    parts.append(lathe("Llanta", [(0, -w * .38), (r * hub + .002, -w * .38), (r * hub + .002, w * .38), (0, w * .38)], M(rim), (x, y, z), "+x", 40))
    parts.append(lathe("Maza", [(0, 0), (r * .18, 0), (r * .15, .02), (0, .025)], M(rim), (x + outer * w * .38, y, z), "+x" if outer > 0 else "-x", 24))
    for k in range(spokes):
        t = k * math.tau / spokes
        p = Vector((x + outer * w * .39, y + r * hub * .55 * math.cos(t), z + r * hub * .55 * math.sin(t)))
        b = box("Rayo de llanta", tuple(p), (.012, r * hub * .75, r * .10), M(rim), bevel=.004)
        b.rotation_euler.x = t + math.pi / 2
        parts.append(b)
    return merge(name, parts)


def spoke_wheel(name, c, r, w=.035, rim="cromo", n=24):
    """Rueda de bicicleta o moto: cubierta, aro y rayos, eje X."""
    x, y, z = c
    parts = [torus(name, c, r - w / 2, w / 2, M("caucho"), "+x", 48, 10),
             torus("Aro", c, r - w * 1.1, w * .28, M(rim), "+x", 48, 6),
             lathe("Maza", [(0, -w), (w * .7, -w), (w * .7, w), (0, w)], M(rim), c, "+x", 16)]
    for k in range(n):
        t = k * math.tau / n
        side = w * .8 * (1 if k % 2 else -1)
        parts.append(rod("Rayo", (x + side, y, z), (x, y + (r - w * 1.2) * math.cos(t), z + (r - w * 1.2) * math.sin(t)), .0012, M(rim), 4))
    return merge(name, parts)


def _plate(x, y, z, text, facing=-1, w=.40, h=.13):
    rot = (math.pi / 2, 0, 0 if facing < 0 else math.pi)
    parts = [box("Patente", (x, y, z), (w, .006, h), M("esmalte_blanco"), bevel=.004),
             box("Franja de patente", (x, y + facing * .0032, z + h * .38), (w, .001, h * .22), M("esmalte_azul"), bevel=0),
             text_mesh("Número", text, (x, y + facing * .0035, z - .01), h * .38, M("pintura_antracita"), rotation=rot, depth=.0008)]
    return merge("Patente", parts)


def _label(text, x, y, z, size, mat, side, depth=.002):
    """Leyenda sobre un lateral: side = −1 (lado −X) o +1 (lado +X); se lee desde afuera."""
    return text_mesh("Leyenda", text, (x, y, z), size, M(mat), rotation=(math.pi / 2, 0, side * math.pi / 2), depth=depth)


def _mirror(x, y, z, side, mat):
    parts = [rod("Brazo de espejo", (x, y, z), (x + side * .12, y + .02, z + .04), .012, M("plastico_negro"), 8),
             box("Espejo", (x + side * .17, y + .02, z + .06), (.10, .05, .09), mat, bevel=.015)]
    return merge("Espejo", parts)


def _lightbar(cx, cy, z, w, colors=("led_azul", "led_rojo")):
    parts = [box("Barra de luces", (cx, cy, z), (w, .28, .10), M("pintura_antracita"), bevel=.02)]
    for k in range(4):
        parts.append(box("Luz", (cx - w * .375 + k * w * .25, cy, z + .01), (w * .22, .26, .08), M(colors[k % 2 if k < 2 else 1 - k % 2]), bevel=.015))
    return merge("Barra de luces", parts)


# --------------------------------------------------------------------------- autos

def _car(paint, L=4.4, W=1.78, kind="sedan", trim="cromo", plate="AB 123 CD", glass="vidrio_negro"):
    hw = W / 2
    r, tw = .32, .21
    wy = (-L / 2 + .85, L / 2 - .85 if kind != "pickup" else L / 2 - 1.0)
    body = _hull("Carrocería", [(-L / 2, hw * .86, .36, .70), (-L / 2 + .12, hw * .96, .28, .82), (-L / 2 + .8, hw, .25, .92),
                                (L / 2 - .8, hw, .25, .97 if kind != "pickup" else 1.02), (L / 2 - .10, hw * .96, .30, .95 if kind != "pickup" else 1.02), (L / 2, hw * .88, .40, .84)], M(paint), n=3.6)
    arches = [cylinder("Cortador", (s * (hw + .05), y, r), r + .045, .55, M(paint), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in wy]
    for a in arches:
        CUTTERS.append(a)
    cut(body, joined_cutter(arches))
    if kind == "sedan":
        gh = [(-L / 2 + 1.10, hw * .88, .88, .94), (-L / 2 + 1.80, hw * .80, .88, 1.42), (L / 2 - 1.30, hw * .80, .88, 1.44), (L / 2 - .62, hw * .86, .88, 1.00)]
        roof = [(-L / 2 + 1.74, hw * .79, 1.39, 1.45), (L / 2 - 1.36, hw * .79, 1.40, 1.47)]
    elif kind == "hatch":
        gh = [(-L / 2 + 1.05, hw * .88, .88, .94), (-L / 2 + 1.75, hw * .80, .88, 1.46), (L / 2 - .40, hw * .80, .88, 1.48), (L / 2 - .12, hw * .84, .88, 1.10)]
        roof = [(-L / 2 + 1.70, hw * .79, 1.43, 1.50), (L / 2 - .36, hw * .79, 1.45, 1.52)]
    else:  # pickup: doble cabina
        gh = [(-L / 2 + 1.15, hw * .88, .95, 1.00), (-L / 2 + 1.85, hw * .82, .95, 1.62), (-.10, hw * .82, .95, 1.64), (.05, hw * .84, .95, 1.60)]
        roof = [(-L / 2 + 1.80, hw * .81, 1.58, 1.66), (.0, hw * .81, 1.60, 1.68)]
    _hull("Vidrios", gh, M(glass), n=3.2)
    _hull("Techo", roof, M(paint), n=3.4)
    # Parantes y molduras.
    pillars = []
    for s in (-1, 1):
        ys = (-.05, .55) if kind == "sedan" else ((-.05, .70) if kind == "hatch" else (-.55, .02))
        for y in ys:
            pillars.append(box("Parante", (s * hw * .81, y, (gh[1][3] + gh[0][2]) / 2), (.03, .09, gh[1][3] - gh[0][2]), M(paint), bevel=.01))
        pillars.append(box("Moldura", (s * hw * .995, 0, .55), (.012, L - 1.6, .03), M("plastico_negro"), bevel=.004))
        for y in ((-.45, .30) if kind != "pickup" else (-.75, -.10)):
            pillars.append(box("Manija", (s * (hw + .004), y, .85 if kind != "pickup" else .92), (.012, .14, .03), M(trim), bevel=.006))
            pillars.append(box("Junta de puerta", (s * (hw + .001), y + .30, .62), (.004, .006, .55), M("plastico_negro"), bevel=0))
        pillars.append(_mirror(s * hw * .9, -L / 2 + 1.30, .98 if kind != "pickup" else 1.05, s, M(paint)))
    merge("Parantes", pillars)
    for s in (-1, 1):
        for y in wy:
            wheel("Rueda", (s * (hw - .12), y, r), r, tw, rim="acero_cepillado" if kind != "pickup" else "pintura_antracita", outer=s)
    # Frente y cola.
    for s in (-1, 1):
        box("Faro", (s * hw * .70, -L / 2 + .07, .74), (.34, .10, .12), M("difusor_frio"), bevel=.02)
        box("Luz trasera", (s * hw * .76, L / 2 - .05, .78 if kind != "pickup" else .90), (.28, .10, .12), M("led_rojo"), bevel=.015)
    box("Parrilla", (0, -L / 2 + .02, .58), (W * .45, .06, .16), M("plastico_negro"), bevel=.015)
    box("Paragolpes", (0, -L / 2 - .01, .42), (W * .96, .12, .14), M("plastico_negro"), bevel=.03)
    box("Paragolpes", (0, L / 2 + .01, .42), (W * .96, .12, .14), M("plastico_negro"), bevel=.03)
    _plate(0, -L / 2 - .075, .42, plate)
    _plate(0, L / 2 + .075, .48, plate, facing=1)
    box("Bajo", (0, 0, .22), (W - .25, L - .6, .06), M("plastico_negro"), bevel=.01)
    if kind == "pickup":
        bed = box("Caja de carga", (0, L / 2 - .80, .75), (W - .04, 1.55, .55), M(paint), bevel=.015)
        cut(bed, cutter_box((0, L / 2 - .78, .86), (W - .14, 1.45, .55)))
        box("Piso de caja", (0, L / 2 - .78, .55), (W - .14, 1.45, .02), M("plastico_negro"), bevel=.002)
        tube_path("Barra antivuelco", [(-hw + .08, .12, 1.02), (-hw + .12, .12, 1.45), (hw - .12, .12, 1.45), (hw - .08, .12, 1.02)], .03, M("cromo"), vertices=12, bend=.1)
        for s in (-1, 1):
            box("Estribo", (s * (hw + .05), -.55, .32), (.12, 1.6, .04), M("cromo"), bevel=.01)
    return body


def compact_car():
    _car("esmalte_rojo", L=3.95, W=1.74, kind="hatch", plate="AE 512 KT")


def pickup_truck():
    _car("esmalte_blanco", L=5.30, W=1.90, kind="pickup", plate="AF 908 PL")


def taxi():
    hw = .89
    _car("pintura_antracita", L=4.50, W=1.78, kind="sedan", plate="AD 437 TX")
    # Techo y laterales amarillos (combinación genérica de taxi) y letrero luminoso.
    _hull("Techo amarillo", [(-.45, hw * .78, 1.455, 1.48), (.80, hw * .78, 1.465, 1.49)], M("esmalte_amarillo"), n=3.4)
    for s in (-1, 1):
        box("Puerta amarilla", (s * (hw + .002), -.10, .70), (.006, 1.8, .28), M("esmalte_amarillo"), bevel=.002)
        _label("TAXI  12345", s * (hw + .006), -.10, .70, .09, "pintura_antracita", s)
    box("Letrero", (0, .10, 1.56), (.55, .16, .14), M("difusor"), bevel=.02)
    for s in (-1, 1):
        text_mesh("Taxi", "TAXI", (0, .10 + s * .081, 1.56), .08, M("pintura_antracita"), rotation=(math.pi / 2, 0, 0 if s < 0 else math.pi), depth=.002)


def patrol_car():
    hw = .89
    _car("esmalte_blanco", L=4.60, W=1.80, kind="sedan", plate="AA 000 PO")
    for s in (-1, 1):
        box("Franja azul", (s * (hw + .002), 0, .62), (.006, 3.0, .16), M("esmalte_azul"), bevel=.002)
        _label("POLICÍA", s * (hw + .007), -.20, .80, .13, "esmalte_azul", s)
        _label("MÓVIL 204", s * (hw + .007), .90, .62, .07, "esmalte_blanco", s)
    _lightbar(0, .05, 1.55, 1.20)
    box("Defensa delantera", (0, -2.40, .55), (1.10, .08, .30), M("plastico_negro"), bevel=.02)


# --------------------------------------------------------------------------- furgones

def _van(paint, L=5.2, W=2.0, H=2.55, plate="AG 456 VN", glass="vidrio_negro", high=True):
    hw = W / 2
    r, tw = .34, .22
    wy = (-L / 2 + .85, L / 2 - .95)
    body = _hull("Carrocería", [(-L / 2, hw * .86, .38, .78), (-L / 2 + .12, hw * .95, .30, .95), (-L / 2 + .70, hw, .28, 1.12),
                                (-L / 2 + 1.20, hw, .28, H - .02), (L / 2 - .05, hw, .28, H), (L / 2, hw * .97, .30, H - .04)], M(paint), n=5)
    arches = [cylinder("Cortador", (s * (hw + .05), y, r), r + .05, .55, M(paint), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in wy]
    CUTTERS.extend(arches)
    cut(body, joined_cutter(arches))
    ws = box("Parabrisas", (0, -L / 2 + .95, 1.55), (W * .88, .02, .80), M(glass), bevel=.01)
    ws.rotation_euler.x = math.radians(-38)
    for s in (-1, 1):
        box("Ventanilla", (s * (hw + .001), -L / 2 + 1.45, 1.50), (.012, .70, .55), M(glass), bevel=.01)
        _mirror(s * hw * .95, -L / 2 + 1.05, 1.40, s, M("plastico_negro"))
        box("Manija", (s * (hw + .004), -L / 2 + 1.75, 1.10), (.012, .14, .03), M("plastico_negro"), bevel=.006)
        box("Riel de puerta", (s * (hw + .004), .40, 1.55), (.012, 1.6, .03), M("plastico_negro"), bevel=.004)
        for y in wy:
            wheel("Rueda", (s * (hw - .12), y, r), r, tw, outer=s)
        box("Faro", (s * hw * .70, -L / 2 + .09, .92), (.32, .10, .14), M("difusor_frio"), bevel=.02)
        box("Luz trasera", (s * (hw - .06), L / 2 + .005, 1.10), (.10, .04, .40), M("led_rojo"), bevel=.01)
    box("Junta de puertas traseras", (0, L / 2 + .002, 1.40), (.008, .006, H - .55), M("plastico_negro"), bevel=0)
    box("Parrilla", (0, -L / 2 + .04, .70), (W * .50, .06, .18), M("plastico_negro"), bevel=.015)
    box("Paragolpes", (0, -L / 2 - .01, .45), (W * .96, .12, .16), M("plastico_negro"), bevel=.03)
    box("Paragolpes", (0, L / 2 + .02, .45), (W * .96, .10, .16), M("plastico_negro"), bevel=.03)
    _plate(0, -L / 2 - .075, .45, plate)
    _plate(0, L / 2 + .075, .62, plate, facing=1)
    box("Bajo", (0, 0, .24), (W - .3, L - .6, .06), M("plastico_negro"), bevel=.01)
    return body


def delivery_van():
    _van("esmalte_blanco", plate="AG 771 RP")
    for s in (-1, 1):
        box("Franja", (s * 1.003, .40, 1.25), (.004, 3.0, .25), M("esmalte_azul"), bevel=0)
        _label("REPARTO EXPRESS", s * 1.008, .40, 1.85, .16, "esmalte_azul", s)


def ambulance():
    _van("esmalte_blanco", L=5.6, H=2.70, plate="AC 112 AM")
    for s in (-1, 1):
        box("Franja roja", (s * 1.003, .30, 1.15), (.004, 4.2, .22), M("esmalte_rojo_liso"), bevel=0)
        _label("AMBULANCIA", s * 1.008, .40, 1.75, .20, "esmalte_rojo_liso", s)
        for y in (-1.20, 2.6):
            lathe("Baliza", [(0, 0), (.06, 0), (.06, .10), (0, .12)], M("led_azul" if y < 0 else "led_rojo"), (s * .80, y, 2.70), segments=24)
    _lightbar(0, -1.50, 2.74, 1.40, ("led_azul", "led_rojo"))
    text_mesh("Frente", "AMBULANCIA", (0, -2.83, 1.05), .09, M("esmalte_rojo_liso"), rotation=(math.pi / 2, 0, math.pi), depth=.002)
    box("Cruz", (0, 2.805, 2.0), (.40, .01, .12), M("esmalte_rojo_liso"), bevel=0)
    box("Cruz", (0, 2.805, 2.0), (.12, .01, .40), M("esmalte_rojo_liso"), bevel=0)


def food_truck():
    _van("esmalte_amarillo", L=5.6, H=2.75, plate="AH 300 FT")
    win = box("Ventana de atención", (-1.002, .55, 1.65), (.03, 2.0, .80), M("pintura_antracita"), bevel=.006)
    box("Mostrador", (-1.15, .55, 1.22), (.30, 2.0, .04), M("acero_cepillado"), bevel=.004)
    for y in (-.30, 1.40):
        tube_path("Puntal del toldo", [(-1.0, y, 2.10), (-1.75, y, 2.20)], .015, M("acero_cepillado"), vertices=8, bend=0)
    def p(u, v):
        return Vector((-1.0 - v * .80, -.40 + u * 1.90, 2.12 + v * .10 - .02 * math.sin(u * math.pi * 8) * v))
    fabric("Toldo", 32, 6, p, M("esmalte_rojo"), .003, soft=False)
    box("Pizarra", (-1.005, -1.10, 1.70), (.02, .70, .90), M("pintura_antracita"), bevel=.006)
    _label("MENÚ\nHAMBURGUESA\nPAPAS\nLIMONADA", -1.016, -1.10, 1.72, .07, "esmalte_blanco", -1)
    _label("COMIDA AL PASO", 1.008, .40, 1.95, .20, "esmalte_rojo", 1)
    _label("COMIDA AL PASO", -1.008, .55, 2.35, .14, "esmalte_rojo", -1)
    for y in (-.20, .55, 1.30):
        box("Luz", (-1.05, y, 2.07), (.06, .12, .03), M("led_blanco"), bevel=.006)
    rod("Chimenea", (.60, 1.80, 2.75), (.60, 1.80, 3.05), .06, M("acero_cepillado"), 16)


# --------------------------------------------------------------------------- camiones

def _truck_cab(paint, W=2.40, y0=-4.0, H=2.90, crew=False):
    """Cabina avanzada; y0 = frente. Devuelve el y de la espalda de la cabina."""
    depth = 2.6 if crew else 1.9
    hw = W / 2
    _hull("Cabina", [(y0, hw * .92, .70, 2.10), (y0 + .10, hw, .65, H - .1), (y0 + depth - .05, hw, .65, H), (y0 + depth, hw * .97, .70, H - .05)], M(paint), n=6)
    box("Parabrisas", (0, y0 - .005, 2.00), (W * .86, .02, .85), M("vidrio_negro"), bevel=.01)
    for s in (-1, 1):
        box("Ventanilla", (s * (hw + .001), y0 + .70, 2.05), (.012, .80, .70), M("vidrio_negro"), bevel=.01)
        if crew:
            box("Ventanilla", (s * (hw + .001), y0 + 1.80, 2.05), (.012, .70, .70), M("vidrio_negro"), bevel=.01)
        rod("Brazo de espejo", (s * hw, y0 + .30, 2.30), (s * (hw + .25), y0 + .30, 2.30), .015, M("acero_grafito"), 8)
        box("Espejo", (s * (hw + .28), y0 + .30, 2.10), (.06, .22, .40), M("plastico_negro"), bevel=.02)
        box("Faro", (s * hw * .75, y0 - .01, 1.00), (.35, .04, .16), M("difusor_frio"), bevel=.02)
        merge("Estribos", [box("Estribo", (s * (hw - .05), y0 + .60, z), (.12, .45, .03), M("acero_cepillado"), bevel=.004) for z in (.55, .90)])
    box("Parrilla", (0, y0 - .01, 1.30), (W * .60, .04, .50), M("plastico_negro"), bevel=.02)
    box("Paragolpes", (0, y0 - .06, .65), (W, .16, .28), M("pintura_antracita"), bevel=.03)
    _plate(0, y0 - .145, .65, "AB 777 CM")
    lathe("Baliza", [(0, 0), (.08, 0), (.08, .10), (0, .13)], M("led_ambar"), (0, y0 + .5, H), segments=24)
    return y0 + depth


def _chassis(y0, y1, axles, W=2.40, r=.50, paint="pintura_antracita"):
    for x in (-.45, .45):
        box("Larguero", (x, (y0 + y1) / 2, .85), (.12, y1 - y0, .25), M(paint), bevel=.01)
    for y, dual in axles:
        for s in (-1, 1):
            wheel("Rueda", (s * (W / 2 - .30), y, r), r, .30, rim="acero_cepillado", spokes=8, outer=s)
            if dual:
                wheel("Rueda gemela", (s * (W / 2 - .62), y, r), r, .30, rim="acero_cepillado", spokes=8, outer=s)
        rod("Eje", (-W / 2 + .3, y, r), (W / 2 - .3, y, r), .06, M("acero_grafito"), 12)
    for s in (-1, 1):
        for y, _ in axles:
            box("Guardabarros", (s * (W / 2 - .30), y, r * 2 + .12), (.40, 1.15, .04), M("plastico_negro"), bevel=.01)
    box("Paragolpes trasero", (0, y1 + .05, .55), (W - .2, .10, .14), M("esmalte_amarillo"), bevel=.01)
    for s in (-1, 1):
        box("Luz trasera", (s * (W / 2 - .25), y1 + .10, .60), (.25, .03, .10), M("led_rojo"), bevel=.01)


def delivery_truck():
    back = _truck_cab("esmalte_blanco", y0=-3.6)
    _chassis(-3.0, 3.6, [(-2.6, False), (2.2, True)])
    box("Furgón", (0, (back + .1 + 3.6) / 2, 2.15), (2.48, 3.6 - back - .1, 2.50), M("esmalte_blanco"), bevel=.02)
    box("Cortina trasera", (0, 3.60 + .002, 2.05), (2.20, .01, 2.20), M("acero_galvanizado"), bevel=.002)
    merge("Lamas de cortina", [box("Lama", (0, 3.61, 1.0 + k * .10), (2.20, .006, .012), M("acero_grafito"), bevel=0) for k in range(22)])
    for s in (-1, 1):
        _label("DISTRIBUCIÓN\nY LOGÍSTICA", s * 1.245, 1.3, 2.4, .28, "esmalte_azul", s)
    box("Equipo de frío", (0, back + .05, 3.20), (1.6, .25, .55), M("plastico_blanco_liso"), bevel=.03)


def garbage_truck():
    back = _truck_cab("esmalte_blanco", y0=-4.6)
    _chassis(-4.0, 4.0, [(-3.6, False), (1.6, True), (2.9, True)])
    box("Caja compactadora", (0, (back + 2.6) / 2, 2.05), (2.50, 2.6 - back, 2.40), M("pintura_verde"), bevel=.04)
    hopper = _hull("Tolva trasera", [(2.6, 1.25, .70, 3.20), (3.6, 1.25, .80, 2.90), (4.1, 1.20, .65, 1.80)], M("pintura_verde"), n=6)
    box("Boca de carga", (0, 4.05, 1.10), (2.0, .20, .70), M("pintura_antracita"), bevel=.04)
    for s in (-1, 1):
        box("Estribo trasero", (s * .80, 4.25, .55), (.50, .30, .04), M("acero_cepillado"), bevel=.004)
        tube_path("Agarradera", [(s * 1.10, 4.10, 1.40), (s * 1.15, 4.25, 1.50), (s * 1.15, 4.25, 2.40), (s * 1.10, 4.10, 2.50)], .02, M("acero_cepillado"), vertices=10, bend=.05)
        _label("RECOLECCIÓN\nDE RESIDUOS", s * 1.255, .2, 2.20, .26, "esmalte_blanco", s)
        rod("Cilindro hidráulico", (s * 1.28, 2.7, 2.9), (s * 1.28, 3.8, 2.3), .05, M("cromo"), 12)
    for y in (2.8, 3.9):
        lathe("Baliza", [(0, 0), (.08, 0), (.08, .10), (0, .13)], M("led_ambar"), (0, y, 3.22 if y < 3 else 2.92), segments=24)


def tanker_truck():
    back = _truck_cab("esmalte_rojo", y0=-5.0)
    _chassis(-4.4, 4.6, [(-4.0, False), (2.4, True), (3.7, True)])
    tank = _hull("Tanque", [(back + .3, 1.15, 1.10, 2.90), (back + .5, 1.20, 1.05, 2.95), (4.4, 1.20, 1.05, 2.95), (4.6, 1.15, 1.10, 2.90)], M("acero_cepillado"), n=2.4, count=64)
    for y in [back + .8 + k * 1.6 for k in range(4)]:
        lathe("Boca de carga", [(0, 0), (.25, 0), (.25, .08), (0, .10)], M("acero_cepillado"), (0, y, 2.93), segments=32)
    box("Pasarela", (0, 1.3, 3.05), (.60, 6.0, .03), M("acero_galvanizado"), bevel=.004)
    for k in range(5):
        rod("Escalón", (.90, 4.75, 1.0 + k * .40), (1.10, 4.75, 1.0 + k * .40), .015, M("acero_galvanizado"), 8)
    for s in (-1, 1):
        rod("Larguero de escalera", (s * .10 + 1.0, 4.75, .9), (s * .10 + 1.0, 4.75, 3.0), .02, M("acero_galvanizado"), 8)
        rhomb = box("Rombo", (s * 1.205, 4.0, 2.0), (.004, .30, .30), M("esmalte_rojo"), bevel=0)
        rhomb.rotation_euler.x = math.pi / 4
        text_mesh("Número", "1203", (s * 1.208, 3.2, 2.0), .12, M("pintura_antracita"), rotation=(math.pi / 2, 0, s * math.pi / 2), depth=.002)
        box("Placa naranja", (s * 1.205, 3.2, 2.0), (.004, .45, .20), M("plastico_naranja"), bevel=0)
    for y in (0, 1.6, 3.2):
        tube_path("Válvula", [(0, y, 1.05), (0, y, .85), (.6, y, .85)], .04, M("acero_grafito"), vertices=10, bend=.05)


def mixer_truck():
    back = _truck_cab("esmalte_blanco", y0=-4.6)
    _chassis(-4.0, 4.2, [(-3.6, False), (1.8, True), (3.1, True)])
    drum = lathe("Trompo", [(0, 0), (.80, 0), (1.15, 1.6), (1.15, 2.4), (.55, 4.0), (.40, 4.2), (0, 4.2)], M("esmalte_blanco"), (0, 0, 0), "+z", 64)
    drum.rotation_euler.x = math.radians(-90 + 14)
    drum.location = (0, back + .2, 2.0)
    for k in range(3):
        torus("Banda", (0, 0, 1.0 + k * .7), 1.16, .03, M("esmalte_rojo"), "+z", 64, 6).rotation_euler.x = 0
    bands = [o for o in bpy.context.scene.objects if o.name.startswith("Banda")]
    for o in bands:
        o.rotation_euler.x = math.radians(-90 + 14)
        o.location = Vector((0, back + .2, 2.0)) + Matrix.Rotation(math.radians(-90 + 14), 4, "X") @ Vector(o.location)
    box("Soporte del trompo", (0, back + .35, 1.70), (1.6, .5, 1.0), M("pintura_antracita"), bevel=.02)
    box("Soporte trasero", (0, 3.6, 1.85), (1.2, .4, 1.3), M("pintura_antracita"), bevel=.02)
    lathe("Embudo", [(.30, 0), (.50, .50), (.46, .52), (.26, .02)], M("pintura_antracita"), (0, 4.0, 2.70), segments=32, closed=True)
    tube_path("Canaleta", [(0, 4.1, 2.40), (0, 4.6, 2.0), (.8, 5.0, 1.6)], .12, M("acero_galvanizado"), vertices=12, bend=.2)
    lathe("Tanque de agua", [(0, 0), (.30, 0), (.30, 1.0), (0, 1.0)], M("esmalte_blanco"), (0, back + .2, 1.0), "+x", 32).location.x = -.5
    for k in range(7):
        rod("Peldaño", (.95, 4.15, 1.0 + k * .30), (1.15, 4.15, 1.0 + k * .30), .015, M("acero_galvanizado"), 8)


def _lattice_box(y0, y1, z, w, h, mat):
    parts = []
    for x in (-w / 2, w / 2):
        for zz in (z, z + h):
            parts.append(rod("Cordón", (x, y0, zz), (x, y1, zz), .04, mat, 8))
    n = int((y1 - y0) / .6)
    for k in range(n + 1):
        y = y0 + (y1 - y0) * k / n
        for x in (-w / 2, w / 2):
            parts.append(rod("Montante", (x, y, z), (x, y, z + h), .025, mat, 6))
            if k < n:
                parts.append(rod("Diagonal", (x, y, z), (x, y + (y1 - y0) / n, z + h), .02, mat, 6))
    return merge("Celosía", parts)


def mobile_crane():
    back = _truck_cab("esmalte_amarillo", y0=-5.6, W=2.5)
    _chassis(-5.0, 5.0, [(-4.6, False), (-3.2, False), (2.6, False), (4.0, False)], W=2.5, r=.55, paint="esmalte_amarillo")
    box("Plataforma", (0, 0, 1.30), (2.5, 9.0, .40), M("esmalte_amarillo"), bevel=.03)
    for y in (-2.0, 3.3):
        for s in (-1, 1):
            box("Brazo estabilizador", (s * 1.90, y, 1.15), (1.4, .25, .20), M("esmalte_amarillo"), bevel=.02)
            rod("Gato", (s * 2.55, y, 1.15), (s * 2.55, y, .10), .08, M("cromo"), 12)
            box("Zapata", (s * 2.55, y, .05), (.50, .50, .10), M("acero_grafito"), bevel=.01)
    lathe("Corona", [(0, 0), (1.0, 0), (1.0, .30), (0, .30)], M("pintura_antracita"), (0, 2.6, 1.50), segments=48)
    box("Superestructura", (0, 2.9, 2.20), (2.3, 2.6, 1.10), M("esmalte_amarillo"), bevel=.04)
    box("Contrapeso", (0, 4.3, 2.20), (2.2, .6, 1.0), M("pintura_antracita"), bevel=.04)
    box("Cabina de grúa", (-.85, 1.8, 2.50), (.75, 1.1, 1.50), M("esmalte_amarillo"), bevel=.04)
    box("Vidrio", (-.85, 1.24, 2.65), (.65, .01, 1.0), M("vidrio_negro"), bevel=.004)
    tilt = math.radians(32)
    d = Vector((0, -math.cos(tilt), math.sin(tilt)))
    base = Vector((0, 3.4, 2.6))
    for k, (L, w) in enumerate(((7.0, .80), (6.0, .66), (5.0, .52))):
        p = base + d * (k * 5.2 + L / 2)
        sec = box("Pluma", tuple(p), (w, L, w), M("esmalte_amarillo"), bevel=.03)
        sec.rotation_euler.x = -tilt
    tip = base + d * (5.2 * 2 + 5.0)
    rod("Cilindro de elevación", (0, 2.2, 1.8), tuple(base + d * 3.0 - Vector((0, 0, .3))), .14, M("cromo"), 16)
    cylinder("Polea", tuple(tip), .25, .20, M("acero_grafito"), 32, AXES["+x"], bevel=.02)
    rod("Cable", tuple(tip), (0, tip.y, 3.0), .012, M("acero_grafito"), 6)
    box("Aparejo", (0, tip.y, 2.8), (.4, .25, .5), M("esmalte_rojo"), bevel=.03)
    tube_path("Gancho", [(0, tip.y, 2.55), (0, tip.y, 2.30), (.15, tip.y, 2.22), (.22, tip.y, 2.35)], .04, M("acero_grafito"), vertices=10, bend=.06)


def fire_engine():
    red = "esmalte_rojo_liso"
    back = _truck_cab(red, y0=-4.4, crew=True, H=3.0)
    _chassis(-3.8, 4.4, [(-3.3, False), (2.9, True)])
    box("Carrozado", (0, (back + .05 + 4.3) / 2, 1.85), (2.50, 4.3 - back - .05, 2.10), M(red), bevel=.03)
    doors = []
    for s in (-1, 1):
        for k in range(3):
            y = back + .55 + k * 1.2
            doors.append(box("Persiana de cajonera", (s * 1.253, y, 1.70), (.01, 1.05, 1.50), M("acero_cepillado"), bevel=.004))
            for j in range(10):
                doors.append(box("Lama", (s * 1.259, y, 1.0 + j * .15), (.004, 1.03, .012), M("acero_grafito"), bevel=0))
        _label("BOMBEROS", s * 1.262, -2.9, 1.65, .20, "esmalte_blanco", s)
        box("Franja reflectiva", (s * 1.255, -2.0, .90), (.006, 4.5, .10), M("esmalte_amarillo"), bevel=0)
    merge("Cajoneras", doors)
    box("Panel de bomba", (0, 4.35, 1.6), (2.2, .10, 1.2), M("acero_cepillado"), bevel=.01)
    for k in range(4):
        cylinder("Boca", (-.75 + k * .5, 4.42, 1.4), .07, .08, M("bronce"), 24, AXES["-y"] if False else AXES["+y"], bevel=.01)
        cylinder("Manómetro", (-.75 + k * .5, 4.405, 1.95), .06, .02, M("esmalte_blanco"), 24, AXES["+y"], bevel=.005)
    for y in (back + .5, 3.8):
        for s in (-1, 1):
            rod("Soporte de escalera", (s * .5, y, 2.9), (s * .5, y, 3.1), .03, M("acero_cepillado"), 8)
    for s in (-1, 1):
        rod("Larguero", (s * .25, back + .2, 3.15), (s * .25, 4.2, 3.15), .03, M("acero_cepillado"), 8)
    merge("Peldaños", [rod("Peldaño", (-.25, y, 3.15), (.25, y, 3.15), .015, M("acero_cepillado"), 8) for y in [back + .4 + k * .30 for k in range(12)]])
    torus("Manguera enrollada", (0, back + 1.0, 3.10), .40, .045, M("plastico_naranja"), "+z", 48, 8)
    _lightbar(0, -4.0, 3.06, 1.80, ("led_rojo", "led_rojo"))


def ladder_truck():
    red = "esmalte_rojo_liso"
    back = _truck_cab(red, y0=-5.4, crew=True, H=3.0)
    _chassis(-4.8, 5.0, [(-4.2, False), (2.6, True), (3.9, True)])
    box("Carrozado", (0, (back + 5.0) / 2, 1.65), (2.50, 5.0 - back, 1.70), M(red), bevel=.03)
    for s in (-1, 1):
        _label("BOMBEROS", s * 1.262, -3.9, 1.65, .20, "esmalte_blanco", s)
        for y in (-.4, 4.4):
            box("Estabilizador", (s * 1.70, y, .90), (1.0, .30, .25), M(red), bevel=.02)
            rod("Gato", (s * 2.15, y, .90), (s * 2.15, y, .08), .07, M("cromo"), 12)
            box("Zapata", (s * 2.15, y, .04), (.45, .45, .08), M("acero_grafito"), bevel=.01)
    lathe("Torreta", [(0, 0), (.90, 0), (.90, .40), (.70, .55), (0, .55)], M("acero_cepillado"), (0, 3.6, 2.50), segments=48)
    tilt = math.radians(12)
    d = Vector((0, -math.cos(tilt), math.sin(tilt)))
    base = Vector((0, 3.6, 3.20))
    for k, (L, w) in enumerate(((8.5, 1.00), (8.0, .85))):
        p0 = base + d * (k * 1.0)
        p1 = p0 + d * L
        for s in (-1, 1):
            rod("Larguero de escalera", tuple(p0 + Vector((s * w / 2, 0, k * .12))), tuple(p1 + Vector((s * w / 2, 0, k * .12))), .045, M("acero_cepillado"), 10)
        n = int(L / .35)
        merge("Peldaños", [rod("Peldaño", tuple(p0 + d * (L * j / n) + Vector((-w / 2, 0, k * .12))), tuple(p0 + d * (L * j / n) + Vector((w / 2, 0, k * .12))), .018, M("acero_cepillado"), 6) for j in range(1, n)])
    box("Canasto", tuple(base + d * 9.2 + Vector((0, -.4, .2))), (1.2, .8, 1.0), M(red), bevel=.03)
    _lightbar(0, -5.0, 3.06, 1.80, ("led_rojo", "led_rojo"))


# --------------------------------------------------------------------------- colectivos, tren y tranvía

def _bus_body(y0, y1, paint, H=3.0, W=2.55, zb=.30, front=True, rear=True, windows=True, doors=(), name="Carrocería", stripe="esmalte_blanco"):
    hw = W / 2
    st = []
    if front:
        st += [(y0, hw * .94, zb + .05, H - .25), (y0 + .12, hw, zb, H - .05)]
    else:
        st += [(y0, hw * .98, zb, H)]
    if rear:
        st += [(y1 - .12, hw, zb, H - .05), (y1, hw * .94, zb + .05, H - .20)]
    else:
        st += [(y1, hw * .98, zb, H)]
    body = _hull(name, st, M(paint), n=8, count=64)
    if windows:
        for s in (-1, 1):
            box("Ventanillas", (s * (hw + .002), (y0 + y1) / 2 + (.3 if front else 0), H - .85), (.01, (y1 - y0) - (1.6 if front else .4), 1.05), M("vidrio_negro"), bevel=.01)
            box("Franja", (s * (hw + .003), (y0 + y1) / 2, 1.05), (.006, y1 - y0 - .4, .10), M(stripe), bevel=0)
    for y, s in doors:
        box("Puerta", (s * (hw + .006), y, (H + zb) / 2 - .1), (.014, 1.2, H - zb - .4), M("vidrio_negro"), bevel=.01)
        box("Junta de puerta", (s * (hw + .014), y, (H + zb) / 2 - .1), (.004, .02, H - zb - .4), M("plastico_negro"), bevel=0)
    if front:
        box("Parabrisas", (0, y0 - .005, H - 1.15), (W * .90, .02, 1.70), M("vidrio_negro"), bevel=.02)
        box("Cartel de destino", (0, y0 - .02, H - .18), (W * .80, .02, .22), M("vidrio_negro"), bevel=.004)
        for sd in (-1, 1):
            box("Faro", (sd * hw * .78, y0 - .01, .70), (.35, .04, .14), M("difusor_frio"), bevel=.02)
            tube_path("Brazo de espejo", [(sd * hw * .9, y0 + .2, H - .4), (sd * (hw + .30), y0 - .25, H - .5), (sd * (hw + .30), y0 - .35, H - .9)], .02, M("pintura_antracita"), vertices=8, bend=.1)
            box("Espejo", (sd * (hw + .30), y0 - .38, H - 1.15), (.08, .06, .40), M("plastico_negro"), bevel=.02)
        box("Paragolpes", (0, y0 - .03, .45), (W, .10, .25), M("pintura_antracita"), bevel=.03)
    if rear:
        for sd in (-1, 1):
            box("Luz trasera", (sd * hw * .82, y1 + .005, .90), (.15, .03, .45), M("led_rojo"), bevel=.01)
        box("Paragolpes", (0, y1 + .03, .45), (W, .10, .25), M("pintura_antracita"), bevel=.03)
        box("Ventana trasera", (0, y1 + .002, H - .9), (W * .7, .01, .8), M("vidrio_negro"), bevel=.01)
    return body


def _bus_wheels(ys, W=2.55, r=.50):
    for y in ys:
        for s in (-1, 1):
            wheel("Rueda", (s * (W / 2 - .30), y, r), r, .30, rim="acero_cepillado", spokes=8, outer=s)


def city_bus():
    L = 12.0
    body = _bus_body(-L / 2, L / 2, "esmalte_azul", doors=((-L / 2 + 1.1, -1), (-.5, -1)))
    arches = [cylinder("Cortador", (s * 1.30, y, .50), .56, .60, M("esmalte_azul"), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in (-L / 2 + 2.6, L / 2 - 3.0)]
    CUTTERS.extend(arches)
    cut(body, joined_cutter(arches))
    _bus_wheels((-L / 2 + 2.6, L / 2 - 3.0))
    text_mesh("Destino", "152  CENTRO", (0, -L / 2 - .033, 2.82), .12, M("led_ambar"), rotation=(math.pi / 2, 0, 0), depth=.001)
    _plate(0, -L / 2 - .085, .45, "AA 152 CL")
    _plate(0, L / 2 + .085, .45, "AA 152 CL", facing=1)
    box("Techo técnico", (0, 1.0, 3.10), (2.0, 4.0, .25), M("esmalte_blanco"), bevel=.03)


def articulated_bus():
    body1 = _bus_body(-9.0, -.6, "pintura_verde", rear=False, doors=((-7.9, -1), (-3.4, -1)), name="Módulo delantero")
    body2 = _bus_body(.6, 9.0, "pintura_verde", front=False, doors=((3.0, -1),), name="Módulo trasero")
    arches = [cylinder("Cortador", (s * 1.30, y, .50), .56, .60, M("pintura_verde"), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in (-6.4, -1.8)]
    CUTTERS.extend(arches)
    cut(body1, joined_cutter(arches))
    arches = [cylinder("Cortador", (s * 1.30, y, .50), .56, .60, M("pintura_verde"), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in (6.0,)]
    CUTTERS.extend(arches)
    cut(body2, joined_cutter(arches))
    _bus_wheels((-6.4, -1.8, 6.0))
    bellows = [loft("Fuelle", [(0, -1.55, -.6, 1.22, 1.30, 8), (0, -1.55, .6, 1.22, 1.30, 8)], M("caucho"), count=64)]
    bellows[0].rotation_euler.x = -math.pi / 2
    bellows[0].location = (0, 0, 0)
    for k in range(9):
        ring = loft("Pliegue", [(0, -1.55, -.6 + k * .15 - .015, 1.25, 1.33, 8), (0, -1.55, -.6 + k * .15 + .015, 1.25, 1.33, 8)], M("caucho"), count=64)
        ring.rotation_euler.x = -math.pi / 2
    text_mesh("Destino", "METROBÚS  60", (0, -9.033, 2.82), .12, M("led_ambar"), rotation=(math.pi / 2, 0, 0), depth=.001)
    _plate(0, -9.085, .45, "AA 600 MB")


def double_decker():
    L, H = 11.0, 4.20
    body = _bus_body(-L / 2, L / 2, "esmalte_rojo", H=2.60, doors=((-L / 2 + 1.1, -1),), name="Planta baja")
    arches = [cylinder("Cortador", (s * 1.30, y, .50), .56, .60, M("esmalte_rojo"), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in (-L / 2 + 2.4, L / 2 - 2.6)]
    CUTTERS.extend(arches)
    cut(body, joined_cutter(arches))
    _bus_wheels((-L / 2 + 2.4, L / 2 - 2.6))
    upper = box("Piso superior", (0, 0, 3.05), (2.55, L, .90), M("esmalte_rojo"), bevel=.04)
    cut(upper, cutter_box((0, 0, 3.40), (2.40, L - .15, .80)))
    for s in (-1, 1):
        rod("Pasamanos", (s * 1.22, -L / 2 + .2, 3.75), (s * 1.22, L / 2 - .2, 3.75), .025, M("cromo"), 10)
        for y in [-L / 2 + .3 + k * 1.0 for k in range(11)]:
            rod("Parante", (s * 1.22, y, 3.50), (s * 1.22, y, 3.75), .02, M("cromo"), 8)
        _label("CITY TOUR", s * 1.28, 0, 3.0, .32, "esmalte_amarillo", s)
    seats = []
    for y in [-L / 2 + 1.0 + k * .80 for k in range(12)]:
        for x in (-.75, -.30, .30, .75):
            seats.append(box("Asiento", (x, y, 3.0), (.42, .45, .08), M("plastico_azul"), bevel=.02))
            seats.append(box("Respaldo", (x, y + .20, 3.30), (.42, .06, .50), M("plastico_azul"), bevel=.02))
    merge("Asientos", seats)
    text_mesh("Destino", "PASEO TURÍSTICO", (0, -L / 2 - .033, 2.42), .10, M("led_ambar"), rotation=(math.pi / 2, 0, 0), depth=.001)
    _plate(0, -L / 2 - .085, .45, "AB 200 TR")


def _bogie(y, gauge=1.435, r=.46, axles=2, span=2.5):
    parts = [box("Bastidor de bogie", (0, y, r + .10), (gauge + .5, span + 1.0, .35), M("pintura_antracita"), bevel=.03)]
    for k in range(axles):
        yy = y - span / 2 + k * span / max(1, axles - 1)
        for s in (-1, 1):
            parts.append(lathe("Rueda ferroviaria", [(0, -.07), (r, -.07), (r + .03, -.07), (r + .03, -.04), (r, -.03), (r, .07), (0, .07)], M("acero_grafito"), (s * gauge / 2, yy, r), "+x", 40))
        parts.append(rod("Eje", (-gauge / 2, yy, r), (gauge / 2, yy, r), .08, M("acero_grafito"), 12))
    for s in (-1, 1):
        parts.append(cylinder("Resorte", (s * (gauge / 2 + .15), y, r + .40), .14, .30, M("esmalte_amarillo"), 16, bevel=.02))
    return merge("Bogie", parts)


def rail_coach():
    L, W, H = 20.0, 2.90, 4.0
    body = _bus_body(-L / 2 + .3, L / 2 - .3, "chapa_prepintada", H=H, W=W, zb=1.10, front=False, rear=False, doors=((-L / 2 + 1.5, -1), (-L / 2 + 1.5, 1), (L / 2 - 1.5, -1), (L / 2 - 1.5, 1)), stripe="esmalte_azul")
    roof = _hull("Techo", [(-L / 2 + .3, W / 2 * .9, H - .1, H + .25), (L / 2 - .3, W / 2 * .9, H - .1, H + .25)], M("acero_galvanizado"), n=2.5)
    for y in (-L / 2 + 3.5, L / 2 - 3.5):
        _bogie(y)
    for s in (-1, 1):
        z0, z1 = sorted((s * (L / 2 - .3), s * (L / 2 + .1)))
        loft("Fuelle", [(0, -2.4, z0, 1.1, 1.3, 6), (0, -2.4, z1, 1.1, 1.3, 6)], M("caucho"), count=48).rotation_euler.x = -math.pi / 2
        box("Enganche", (0, s * (L / 2 + .1), 1.05), (.30, .40, .30), M("acero_grafito"), bevel=.02)
        _label("2104", s * (W / 2 + .006), 0, 1.6, .20, "esmalte_blanco", s)


def locomotive():
    L, W = 18.0, 3.0
    box("Bastidor", (0, 0, 1.35), (W, L, .40), M("pintura_antracita"), bevel=.03)
    for y in (-L / 2 + 3.2, L / 2 - 3.2):
        _bogie(y, axles=3, span=3.6, r=.52)
    cab = _hull("Cabina", [(-L / 2 + .2, W / 2 * .92, 1.55, 3.6), (-L / 2 + .7, W / 2, 1.55, 4.1), (-L / 2 + 3.3, W / 2, 1.55, 4.15)], M("esmalte_amarillo"), n=8)
    box("Parabrisas", (0, -L / 2 + .45, 3.40), (W * .80, .02, .70), M("vidrio_negro"), bevel=.01).rotation_euler.x = math.radians(-15)
    hood = box("Capó", (0, 1.9, 2.75), (W - .70, L - 6.4, 2.40), M("esmalte_azul"), bevel=.06)
    for s in (-1, 1):
        merge("Ventilaciones", [box("Rejilla", (s * (W / 2 - .348), y, 3.0), (.01, .80, 1.2), M("acero_grafito"), bevel=.003) for y in (-2.0, 0.0, 2.0, 4.0)])
        rod("Baranda", (s * (W / 2 - .05), -L / 2 + 3.4, 2.65), (s * (W / 2 - .05), L / 2 - .3, 2.65), .02, M("esmalte_amarillo"), 8)
        for y in [-L / 2 + 3.4 + k * 1.6 for k in range(10)]:
            rod("Parante", (s * (W / 2 - .05), y, 1.55), (s * (W / 2 - .05), y, 2.65), .018, M("esmalte_amarillo"), 8)
        box("Ventanilla", (s * (W / 2 + .001), -L / 2 + 1.8, 3.30), (.012, 1.0, .70), M("vidrio_negro"), bevel=.01)
        box("Faro", (s * .9, -L / 2 + .2, 2.0), (.25, .04, .20), M("difusor_frio"), bevel=.02)
        _label("6020", s * (W / 2 - .34), 2.0, 2.0, .30, "esmalte_amarillo", s)
    box("Faro superior", (0, -L / 2 + .25, 3.95), (.40, .04, .15), M("difusor_frio"), bevel=.02)
    for k in range(3):
        cylinder("Ventilador", (0, 2.0 + k * 2.0, 3.97), .55, .05, M("acero_grafito"), 40, bevel=.01)
    for s in (-1, 1):
        box("Enganche", (0, s * (L / 2 + .15), 1.05), (.30, .40, .30), M("acero_grafito"), bevel=.02)
        box("Quitapiedras", (0, s * (L / 2 + .05), .55), (W - .3, .10, .45), M("pintura_antracita"), bevel=.02)


def tram():
    L1 = 13.0
    b1 = _bus_body(-L1, -.4, "esmalte_blanco", H=3.40, zb=.35, rear=False, doors=((-L1 + 3.0, -1), (-L1 + 7.5, -1)), name="Módulo 1", stripe="esmalte_rojo")
    b2 = _bus_body(.4, L1, "esmalte_blanco", H=3.40, zb=.35, front=False, doors=((4.5, -1), (9.0, -1)), name="Módulo 2", stripe="esmalte_rojo")
    for y in (-L1 + 2.0, -3.0, 3.0, L1 - 2.0):
        _bogie(y, axles=2, span=1.8, r=.33)
    loft("Fuelle", [(0, -1.75, -.4, 1.2, 1.45, 8), (0, -1.75, .4, 1.2, 1.45, 8)], M("caucho"), count=48).rotation_euler.x = -math.pi / 2
    box("Equipos de techo", (0, -6.0, 3.55), (1.8, 4.0, .30), M("esmalte_blanco"), bevel=.04)
    base = Vector((0, -6.0, 3.70))
    rod("Brazo inferior", tuple(base), tuple(base + Vector((0, .8, .9))), .03, M("acero_grafito"), 8)
    rod("Brazo superior", tuple(base + Vector((0, .8, .9))), tuple(base + Vector((0, 0, 1.7))), .025, M("acero_grafito"), 8)
    box("Frotador", tuple(base + Vector((0, 0, 1.72))), (1.4, .06, .04), M("acero_grafito"), bevel=.01)
    text_mesh("Destino", "TRANVÍA  ESTE", (0, -L1 - .033, 3.22), .12, M("led_ambar"), rotation=(math.pi / 2, 0, 0), depth=.001)


# --------------------------------------------------------------------------- bicicletas, patinetes y motos

def _bike_frame(rear, front, seat_h, mat, bb=None, r=.33):
    """Cuadro diamante: rear/front = (y, z) de los ejes; devuelve posiciones útiles."""
    ry, rz = rear
    fy, fz = front
    bb = bb or (ry - (ry - fy) * .42, r * .9)
    st = (bb[0] + .10, seat_h)
    ht = (fy + .12, seat_h + .05)
    htb = (fy + .08, seat_h - .18)
    parts = [rod("Tubo", (0, *bb), (0, *st), .016, mat, 10), rod("Tubo", (0, *st), (0, *ht), .016, mat, 10),
             rod("Tubo", (0, *bb), (0, *htb), .019, mat, 10), rod("Tubo", (0, *ht), (0, *htb), .02, mat, 10)]
    for s in (-1, 1):
        parts.append(rod("Vaina", (s * .05, ry, rz), (s * .02, *bb), .010, mat, 8))
        parts.append(rod("Tirante", (s * .05, ry, rz), (s * .02, *st), .009, mat, 8))
        parts.append(rod("Horquilla", (s * .05, fy, fz), (s * .02, *htb), .012, mat, 8))
    return merge("Cuadro", parts), bb, st, ht


def _cranks(bb, mat):
    y, z = bb
    parts = [torus("Plato", (.06, y, z), .09, .006, M("acero_grafito"), "+x", 32, 6)]
    for s in (-1, 1):
        p = Vector((s * .08, y + s * .14, z - s * .05))
        parts.append(rod("Biela", (s * .08, y, z), tuple(p), .010, M("acero_grafito"), 8))
        parts.append(box("Pedal", tuple(p + Vector((s * .05, 0, 0))), (.09, .06, .02), M("plastico_negro"), bevel=.006))
    return merge("Bielas", parts)


def _saddle(y, z, mat="plastico_negro"):
    s = loft("Asiento", [(0, y, z, .07, .13, 2.5), (0, y, z + .04, .08, .14, 2.5), (0, y, z + .055, .05, .12, 2)], M(mat), count=24)
    return s


def _handlebar(y, z, w, mat):
    parts = [rod("Manubrio", (-w / 2, y, z), (w / 2, y, z), .011, mat, 10)]
    for s in (-1, 1):
        parts.append(lathe("Puño", [(0, 0), (.016, 0), (.016, .10), (0, .10)], M("caucho"), (s * w / 2, y, z), "+x" if s > 0 else "-x", 12))
    return merge("Manubrio", parts)


def kids_bike():
    r = .21
    color = M("esmalte_azul")
    rear, front = (.34, r), (-.38, r)
    spoke_wheel("Rueda trasera", (0, rear[0], r), r, .045, n=20)
    spoke_wheel("Rueda delantera", (0, front[0], r), r, .045, n=20)
    frame, bb, st, ht = _bike_frame(rear, front, .52, color, bb=(.0, .17))
    _cranks(bb, color)
    _saddle(st[0] + .02, .56)
    rod("Caño de asiento", (0, st[0], st[1]), (0, st[0] + .02, .56), .012, M("cromo"), 8)
    rod("Potencia", (0, ht[0], ht[1]), (0, ht[0] - .02, .66), .012, M("cromo"), 8)
    _handlebar(ht[0] - .04, .66, .48, M("cromo"))
    for s in (-1, 1):
        tube_path("Soporte de rueditas", [(s * .05, rear[0], r), (s * .18, rear[0] + .02, .12)], .008, M("cromo"), vertices=6, bend=.02)
        spoke_wheel("Rueditas", (s * .20, rear[0] + .03, .07), .07, .03, n=8)
    for y, c in ((rear[0], 1), (front[0], -1)):
        tube_path("Guardabarros", [(0, y + c * .20 * math.cos(t), r + .245 * math.sin(t)) for t in [math.radians(a) for a in range(30, 160, 15)]], .03, M("plastico_blanco_liso"), vertices=8, bend=0)
    lathe("Canasto", [(.10, 0), (.12, 0), (.13, .12), (.11, .12)], M("plastico_blanco_liso"), (0, front[0] - .05, .62), segments=24, closed=True)


def kick_scooter():
    alu = M("acero_cepillado")
    box("Plataforma", (0, 0, .09), (.12, .55, .025), alu, bevel=.006)
    box("Lija", (0, .02, .1035), (.11, .45, .002), M("caucho"), bevel=0)
    for y in (-.33, .33):
        cylinder("Rueda", (0, y, .06), .06, .025, M("plastico_azul"), 32, AXES["+x"], bevel=.006)
        cylinder("Rulemán", (0, y, .06), .02, .03, M("cromo"), 16, AXES["+x"], bevel=.002)
    tube_path("Cuello", [(0, -.27, .09), (0, -.33, .12), (0, -.36, .20)], .015, alu, vertices=8, bend=.03)
    rod("Columna", (0, -.36, .20), (0, -.38, .78), .016, alu, 12)
    _handlebar(-.38, .78, .36, alu)
    for s in (-1, 1):
        rod("Horquilla", (s * .02, -.36, .20), (s * .02, -.33, .06), .007, alu, 6)
    tube_path("Freno trasero", [(0, .25, .11), (0, .36, .12), (0, .40, .08)], .01, M("plastico_negro"), vertices=6, bend=.03)


def tricycle():
    red = M("esmalte_rojo")
    spoke_wheel("Rueda delantera", (0, -.30, .22), .22, .04, n=16)
    for s in (-1, 1):
        cylinder("Rueda trasera", (s * .25, .30, .13), .13, .05, M("caucho"), 32, AXES["+x"], bevel=.01)
        cylinder("Llanta", (s * .25, .30, .13), .08, .055, M("plastico_blanco_liso"), 24, AXES["+x"], bevel=.004)
    rod("Eje trasero", (-.25, .30, .13), (.25, .30, .13), .012, M("cromo"), 8)
    tube_path("Cuadro", [(0, .30, .20), (0, .05, .30), (0, -.22, .45)], .022, red, vertices=10, bend=.08)
    for s in (-1, 1):
        rod("Horquilla", (s * .03, -.30, .22), (s * .02, -.22, .45), .011, red, 8)
        p = Vector((s * .08, -.30 + s * .05, .22 - s * .07))
        rod("Biela", (s * .05, -.30, .22), tuple(p), .009, M("cromo"), 6)
        box("Pedal", tuple(p + Vector((s * .03, 0, 0))), (.05, .04, .015), M("plastico_negro"), bevel=.004)
    _saddle(.10, .36)
    rod("Potencia", (0, -.22, .45), (0, -.24, .58), .012, red, 8)
    _handlebar(-.24, .58, .36, red)
    box("Canasto trasero", (0, .38, .30), (.30, .18, .12), M("plastico_blanco_liso"), bevel=.02)


def _moto(paint, kind="calle"):
    r = .30
    rear, front = .65, -.72
    spoke_wheel("Rueda trasera", (0, rear, r), r, .10, rim="acero_grafito", n=6)
    spoke_wheel("Rueda delantera", (0, front, r), r, .085, rim="acero_grafito", n=6)
    tilt = math.radians(-6)
    parts = []
    lathe("Disco de freno", [(.06, 0), (.13, 0), (.13, .005), (.06, .005)], M("cromo"), (.05, front, r), "+x", 32, closed=True)
    for s in (-1, 1):
        rod("Barral", (s * .09, front + .02, r), (s * .09, front + .22, .92), .022, M("cromo"), 12)
        rod("Basculante", (s * .10, rear, r), (s * .10, .10, .42), .022, M("pintura_antracita"), 10)
    rod("Amortiguador", (.10, .50, .40), (.08, .30, .72), .025, M("esmalte_rojo"), 10)
    box("Motor", (0, -.05, .42), (.28, .45, .30), M("acero_grafito"), bevel=.05)
    box("Tapa de motor", (.15, -.05, .42), (.02, .30, .22), M("acero_cepillado"), bevel=.03)
    tube_path("Cuadro", [(0, -.52, .98), (0, -.10, .78), (0, .30, .72), (0, .55, .80)], .03, M("pintura_antracita"), vertices=10, bend=.15)
    tube_path("Cuadro inferior", [(0, -.52, .95), (0, -.30, .45), (0, .05, .30)], .025, M("pintura_antracita"), vertices=10, bend=.12)
    tank = loft("Tanque", [(0, 0, 0, .14, .22, 2.4), (0, -.02, .14, .16, .24, 2.4), (0, -.04, .22, .12, .18, 2.2)], M(paint), count=32)
    tank.location = (0, -.28, .80)
    _hull("Asiento", [(-.05, .14, .82, .92), (.20, .15, .82, .93), (.55, .11, .84, .95), (.70, .08, .86, .93)], M("plastico_negro"), n=2.6, count=32)
    _hull("Cola", [(.50, .11, .78, .86), (.85, .07, .82, .90)], M(paint), n=3, count=24)
    box("Luz trasera", (0, .86, .86), (.10, .03, .05), M("led_rojo"), bevel=.01)
    tube_path("Escape", [(-.12, -.20, .30), (-.15, .10, .30), (-.16, .60, .45)], .04, M("cromo"), vertices=12, bend=.1)
    lathe("Silenciador", [(0, 0), (.06, 0), (.06, .35), (.045, .40), (0, .40)], M("cromo"), (-.16, .45, .42), "+y", 24).rotation_euler.x = math.radians(-80)
    rod("Potencia", (0, front + .22, .92), (0, front + .24, 1.02), .03, M("acero_grafito"), 10)
    _handlebar(front + .26, 1.05, .70, M("acero_grafito"))
    lathe("Faro", [(0, 0), (.09, 0), (.10, .08), (0, .09)], M("cromo"), (0, front + .10, .98), "-y", 32)
    lathe("Vidrio de faro", [(0, 0), (.085, 0), (.085, .004), (0, .006)], M("difusor_frio"), (0, front + .01, .98), "-y", 32)
    for s in (-1, 1):
        tube_path("Espejo", [(s * .25, front + .26, 1.05), (s * .30, front + .26, 1.25)], .007, M("acero_grafito"), vertices=6, bend=.02)
        cylinder("Luna", (s * .30, front + .26, 1.30), .05, .02, M("espejo"), 24, AXES["-y"], bevel=.006)
    tube_path("Guardabarros", [(0, front + .30 * math.cos(t), r + .34 * math.sin(t)) for t in [math.radians(a) for a in range(40, 150, 15)]], .06, M(paint), vertices=8, bend=0)
    tube_path("Pie lateral", [(-.10, .10, .40), (-.30, .05, .02)], .015, M("acero_grafito"), vertices=6, bend=0)
    _plate(0, .90, .70, "A 123 BCD", facing=1, w=.20, h=.14)


def _lean(angle_deg):
    """Inclina toda la escena sobre el pie lateral (eje Y, apoyo en las ruedas)."""
    bpy.context.view_layer.update()
    m = Matrix.Rotation(math.radians(angle_deg), 4, "Y")
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and o not in CUTTERS]:
        o.matrix_world = m @ o.matrix_world


def motorcycle():
    _moto("esmalte_rojo")
    _lean(-8)


def delivery_moto():
    _moto("esmalte_negro" if False else "pintura_antracita")
    box("Parrilla", (0, .70, .98), (.35, .35, .03), M("acero_grafito"), bevel=.004)
    box("Caja térmica", (0, .70, 1.23), (.45, .42, .45), M("esmalte_rojo"), bevel=.04)
    _label("DELIVERY", .227, .70, 1.25, .07, "esmalte_blanco", 1)
    _label("DELIVERY", -.227, .70, 1.25, .07, "esmalte_blanco", -1)
    box("Parabrisas", (0, -.56, 1.22), (.40, .01, .35), M("vidrio"), bevel=.02).rotation_euler.x = math.radians(-20)
    _lean(-8)


def police_moto():
    _moto("esmalte_blanco")
    box("Parabrisas", (0, -.58, 1.30), (.50, .01, .45), M("vidrio"), bevel=.02).rotation_euler.x = math.radians(-20)
    for s in (-1, 1):
        box("Maleta", (s * .28, .55, .70), (.20, .45, .35), M("esmalte_blanco"), bevel=.04)
        _label("POLICÍA", s * .382, .55, .70, .06, "esmalte_azul", s)
        lathe("Baliza", [(0, 0), (.035, 0), (.035, .06), (0, .07)], M("led_azul" if s < 0 else "led_rojo"), (s * .12, -.60, 1.10), segments=16)
    rod("Mástil de baliza", (0, .80, .95), (0, .80, 1.45), .012, M("acero_grafito"), 8)
    lathe("Baliza", [(0, 0), (.05, 0), (.05, .10), (0, .12)], M("led_azul"), (0, .80, 1.45), segments=24)
    box("Sirena", (0, -.45, .55), (.12, .12, .10), M("pintura_antracita"), bevel=.02)
    _lean(-8)


def e_scooter():
    green = M("lona_verde")
    box("Plataforma", (0, 0, .13), (.17, .70, .05), M("pintura_antracita"), bevel=.015)
    box("Batería", (0, 0, .095), (.14, .55, .03), green, bevel=.006)
    for y, rr in ((-.42, .13), (.40, .13)):
        cylinder("Rueda", (0, y, rr), rr, .06, M("caucho"), 40, AXES["+x"], bevel=.015)
        cylinder("Llanta", (0, y, rr), rr * .6, .065, M("acero_grafito"), 24, AXES["+x"], bevel=.004)
    tube_path("Guardabarros", [(0, .40 + .15 * math.cos(t), .13 + .15 * math.sin(t)) for t in [math.radians(a) for a in range(10, 120, 15)]], .03, M("pintura_antracita"), vertices=8, bend=0)
    tube_path("Cuello", [(0, -.32, .13), (0, -.40, .20), (0, -.44, .30)], .025, green, vertices=10, bend=.04)
    rod("Columna", (0, -.44, .30), (0, -.48, 1.10), .022, green, 12)
    _handlebar(-.48, 1.12, .50, M("pintura_antracita"))
    box("Display", (0, -.48, 1.14), (.08, .06, .02), M("vidrio_negro"), bevel=.006)
    box("Código", (0, -.452, .85), (.06, .004, .08), M("esmalte_blanco"), bevel=.001)
    lathe("Faro", [(0, 0), (.03, 0), (.03, .02), (0, .025)], M("difusor_frio"), (0, -.50, .95), "-y", 20)
    tube_path("Pie", [(.06, .10, .10), (.10, .20, .01)], .008, M("acero_grafito"), vertices=6, bend=0)
    _lean(-4)


def cargo_bike():
    r = .33
    rear, front = (.70, r), (-.95, .25)
    spoke_wheel("Rueda trasera", (0, rear[0], r), r, .05, n=32)
    spoke_wheel("Rueda delantera", (0, front[0], .25), .25, .05, n=28)
    mat = M("pintura_antracita")
    parts = [rod("Tubo", (0, .30, .30), (0, .45, .95), .02, mat, 10), rod("Tubo", (0, .30, .30), (0, -.50, .40), .03, mat, 10),
             rod("Tubo", (0, -.50, .40), (0, -.60, .95), .025, mat, 10), rod("Tubo", (0, .45, .95), (0, -.55, .95), .02, mat, 10)]
    for s in (-1, 1):
        parts.append(rod("Vaina", (s * .05, rear[0], r), (s * .02, .30, .30), .012, mat, 8))
        parts.append(rod("Tirante", (s * .05, rear[0], r), (s * .02, .45, .95), .011, mat, 8))
        parts.append(rod("Horquilla", (s * .05, front[0], .25), (s * .02, -1.00, .55), .013, mat, 8))
    merge("Cuadro", parts)
    tube_path("Caño de dirección", [(0, -1.00, .55), (0, -.60, .95)], .012, mat, vertices=8, bend=0)
    _cranks((.30, .30), mat)
    _saddle(.45, 1.00)
    rod("Potencia", (0, -.60, .95), (0, -.62, 1.10), .015, mat, 8)
    _handlebar(-.64, 1.10, .60, mat)
    crate = box("Caja de carga", (0, -.55, .55), (.62, .62, .40), M("contrachapado"), bevel=.01)
    cut(crate, cutter_box((0, -.55, .62), (.56, .56, .40)))
    box("Batería", (0, .38, .80), (.08, .10, .30), M("plastico_negro"), bevel=.015)
    tube_path("Pie doble", [(-.20, .55, .02), (-.18, .62, .30), (.18, .62, .30), (.20, .55, .02)], .012, mat, vertices=8, bend=.04)


def delivery_trike():
    r = .30
    spoke_wheel("Rueda delantera", (0, -.85, r), r, .045, n=28)
    for s in (-1, 1):
        spoke_wheel("Rueda trasera", (s * .45, .55, r), r, .045, n=28)
    rod("Eje trasero", (-.45, .55, r), (.45, .55, r), .02, M("acero_grafito"), 10)
    mat = M("esmalte_azul")
    rod("Tubo", (0, -.10, .30), (0, -.70, .95), .028, mat, 10)
    rod("Tubo", (0, -.10, .30), (0, .10, .90), .022, mat, 10)
    rod("Tubo", (0, -.10, .30), (0, .45, .45), .03, mat, 10)
    for s in (-1, 1):
        rod("Horquilla", (s * .05, -.85, r), (s * .02, -.70, .95), .012, mat, 8)
    _cranks((-.10, .30), mat)
    _saddle(.12, .95)
    _handlebar(-.72, 1.08, .55, mat)
    rod("Potencia", (0, -.70, .95), (0, -.72, 1.08), .015, mat, 8)
    box("Base de caja", (0, .65, .62), (1.0, .70, .04), M("acero_galvanizado"), bevel=.004)
    box("Caja", (0, .65, 1.02), (.96, .66, .76), M("esmalte_blanco"), bevel=.02)
    for s in (-1, 1):
        _label("REPARTO", s * .482, .65, 1.05, .10, "esmalte_azul", s)
    box("Puerta de caja", (0, .985, 1.02), (.80, .01, .66), M("esmalte_blanco"), bevel=.006)
    handle_bar("Manija", (.30, .995, .95), (.30, .995, 1.10), .02, .008, M("acero_grafito"), axis="+y")


# --------------------------------------------------------------------------- remolque y máquinas

def cargo_trailer():
    r = .30
    caja = box("Caja", (0, .3, .80), (1.40, 2.40, .50), M("acero_galvanizado"), bevel=.01)
    cut(caja, cutter_box((0, .3, .92), (1.34, 2.34, .50)))
    box("Piso", (0, .3, .57), (1.34, 2.34, .03), M("contrachapado"), bevel=.002)
    for s in (-1, 1):
        wheel("Rueda", (s * .85, .30, r), r, .18, outer=s)
        tube_path("Guardabarros", [(s * .85, .30 + .36 * math.cos(t), r + .36 * math.sin(t)) for t in [math.radians(a) for a in range(10, 171, 20)]], .05, M("pintura_antracita"), vertices=8, bend=0)
        box("Luz trasera", (s * .55, 1.51, .70), (.15, .02, .08), M("led_rojo"), bevel=.01)
    rod("Eje", (-.85, .30, r), (.85, .30, r), .03, M("acero_grafito"), 10)
    for s in (-1, 1):
        rod("Lanza", (s * .60, -.85, .55), (0, -1.95, .48), .035, M("pintura_antracita"), 10)
    lathe("Enganche", [(0, 0), (.04, 0), (.05, .03), (.04, .14), (0, .15)], M("acero_grafito"), (0, -2.0, .48), "-y", 24)
    rod("Rueda de apoyo", (0, -1.55, .55), (0, -1.55, .12), .025, M("acero_grafito"), 10)
    cylinder("Ruedita", (0, -1.55, .08), .08, .05, M("caucho"), 24, AXES["+x"], bevel=.01)
    _plate(0, 1.52, .55, "AA 456 RM", facing=1)


def excavator():
    yellow = M("esmalte_amarillo")
    for s in (-1, 1):
        _hull("Oruga", [(-2.3, .30, 0, .85), (-2.0, .30, 0, .90), (2.0, .30, 0, .90), (2.3, .30, 0, .85)], M("acero_grafito"), n=2.0, count=32).location.x = s * 1.15
        merge("Tejas", [box("Teja", (s * 1.15, -2.0 + k * .20, .03), (.62, .16, .06), M("acero_grafito"), bevel=.01) for k in range(21)])
    box("Bastidor inferior", (0, 0, .70), (1.8, 3.2, .45), M("pintura_antracita"), bevel=.04)
    lathe("Corona", [(0, 0), (.9, 0), (.9, .20), (0, .20)], M("pintura_antracita"), (0, 0, .92), segments=48)
    box("Superestructura", (0, .55, 1.65), (2.5, 3.0, 1.25), yellow, bevel=.06)
    box("Contrapeso", (0, 2.05, 1.40), (2.5, .60, .90), M("pintura_antracita"), bevel=.08)
    box("Cabina", (-.75, -.65, 2.30), (.95, 1.10, 1.50), yellow, bevel=.05)
    box("Vidrio frontal", (-.75, -1.205, 2.50), (.85, .01, 1.0), M("vidrio_negro"), bevel=.01)
    box("Vidrio lateral", (-1.225, -.65, 2.50), (.01, .95, 1.0), M("vidrio_negro"), bevel=.01)
    box("Escape", (.8, 1.4, 2.50), (.10, .10, .40), M("acero_grafito"), bevel=.02)
    p0 = Vector((.35, -.80, 1.90))
    p1 = Vector((.35, -3.40, 3.80))
    p2 = Vector((.35, -5.00, 1.40))
    def beam(a, b, w, h, name):
        d = b - a
        o = box(name, tuple((a + b) / 2), (w, d.length, h), yellow, bevel=.05)
        o.rotation_euler.x = math.atan2(d.z, -d.y) * -1 if False else -math.atan2(d.z, -d.y)
        return o
    pluma = beam(p0, p1, .45, .55, "Pluma")
    brazo = beam(p1, p2, .38, .42, "Brazo")
    rod("Cilindro de pluma", (.35, -1.30, 1.40), tuple(p0.lerp(p1, .55) - Vector((0, 0, .3))), .09, M("cromo"), 16)
    rod("Cilindro de brazo", tuple(p0.lerp(p1, .7) + Vector((0, 0, .35))), tuple(p1 + Vector((0, .3, .4))), .08, M("cromo"), 16)
    bucket = extrude_y("Balde", [(-.45, 0), (.0, -.45), (.35, -.35), (.45, .15), (.30, .40), (-.20, .45)], -.55, .55, M("pintura_antracita"), bevel=.02)
    bucket.rotation_euler.z = math.pi / 2
    bucket.location = (p2.x, p2.y, p2.z - .35)
    merge("Dientes", [box("Diente", (p2.x - .45 + k * .18, p2.y - .06, p2.z - .80), (.08, .18, .10), M("acero_grafito"), bevel=.02) for k in range(6)])


def backhoe():
    yellow = M("esmalte_amarillo")
    for s in (-1, 1):
        wheel("Rueda delantera", (s * .95, -1.20, .55), .55, .40, rim="esmalte_amarillo", spokes=6, outer=s)
        wheel("Rueda trasera", (s * 1.00, 1.10, .78), .78, .50, rim="esmalte_amarillo", spokes=6, outer=s)
    box("Chasis", (0, 0, 1.00), (1.4, 4.0, .60), yellow, bevel=.06)
    box("Capó", (0, -1.20, 1.55), (1.1, 1.6, .70), yellow, bevel=.08)
    box("Cabina", (0, .70, 2.20), (1.70, 1.60, 1.80), M("vidrio_negro"), bevel=.04)
    box("Techo", (0, .70, 3.12), (1.85, 1.75, .10), yellow, bevel=.03)
    for x in (-.82, .82):
        for y in (-.07, 1.47):
            box("Parante ROPS", (x, y, 2.20), (.08, .08, 1.80), yellow, bevel=.01)
    rod("Escape", (.45, -1.40, 1.85), (.45, -1.40, 2.60), .05, M("acero_grafito"), 12)
    for s in (-1, 1):
        rod("Brazo de pala", (s * .80, .20, 1.40), (s * .80, -2.30, .70), .08, yellow, 12)
        rod("Cilindro de pala", (s * .65, -.60, 1.70), (s * .65, -2.0, .95), .05, M("cromo"), 12)
    pala = extrude_y("Pala", [(-.50, 0), (.35, 0), (.45, .15), (.30, .70), (-.40, .60)], -1.15, 1.15, M("esmalte_amarillo"), bevel=.02)
    pala.rotation_euler.z = math.pi / 2
    pala.location = (0, -2.55, .05)
    for s in (-1, 1):
        rod("Estabilizador", (s * .70, 1.90, 1.10), (s * 1.30, 2.30, .10), .07, yellow, 12)
        box("Zapata", (s * 1.30, 2.30, .05), (.40, .40, .10), M("acero_grafito"), bevel=.01)
    p0 = Vector((0, 2.10, 1.50))
    p1 = Vector((0, 3.60, 3.00))
    p2 = Vector((0, 4.60, 1.20))
    for a, b, w in ((p0, p1, .30), (p1, p2, .26)):
        d = b - a
        o = box("Brazo retro", tuple((a + b) / 2), (w, d.length, w * 1.2), yellow, bevel=.04)
        o.rotation_euler.x = math.atan2(d.z, d.y)
    bucket = extrude_y("Balde retro", [(-.30, 0), (.0, -.30), (.25, -.25), (.30, .10), (-.15, .30)], -.30, .30, M("pintura_antracita"), bevel=.02)
    bucket.rotation_euler.z = math.pi / 2
    bucket.location = (0, 4.70, .90)


def road_roller():
    yellow = M("esmalte_amarillo")
    cylinder("Rodillo", (0, -1.60, .75), .75, 1.70, M("acero_grafito"), 64, AXES["+x"], bevel=.02)
    box("Bastidor del rodillo", (0, -1.60, 1.25), (2.0, 1.0, .40), yellow, bevel=.05)
    for s in (-1, 1):
        box("Horquilla", (s * .95, -1.60, 1.0), (.10, .80, .60), yellow, bevel=.03)
        wheel("Rueda", (s * .80, 1.20, .65), .65, .55, rim="esmalte_amarillo", spokes=6, outer=s)
    box("Cuerpo", (0, .70, 1.30), (1.6, 2.6, 1.10), yellow, bevel=.08)
    box("Articulación", (0, -.80, 1.0), (.6, .5, .5), M("pintura_antracita"), bevel=.04)
    box("Plataforma", (0, .30, 1.90), (1.8, 1.4, .08), M("pintura_antracita"), bevel=.02)
    box("Asiento", (0, .55, 2.20), (.50, .45, .12), M("plastico_negro"), bevel=.04)
    box("Respaldo", (0, .76, 2.45), (.50, .08, .45), M("plastico_negro"), bevel=.03)
    box("Consola", (0, -.05, 2.25), (.60, .25, .60), M("pintura_antracita"), bevel=.04)
    lathe("Volante", [(.16, 0), (.18, 0), (.18, .02), (.16, .02)], M("plastico_negro"), (0, .05, 2.60), segments=32, closed=True).rotation_euler.x = math.radians(-50)
    for x in (-.85, .85):
        for y in (-.30, .90):
            box("Parante ROPS", (x, y, 2.75), (.08, .08, 1.70), yellow, bevel=.01)
    box("Techo", (0, .30, 3.62), (1.9, 1.5, .08), yellow, bevel=.03)
    lathe("Baliza", [(0, 0), (.08, 0), (.08, .12), (0, .15)], M("led_ambar"), (0, .30, 3.66), segments=24)


BUILDERS = {
    222: kids_bike, 223: kick_scooter, 224: tricycle, 225: motorcycle, 226: compact_car, 227: pickup_truck, 228: cargo_trailer,
    275: city_bus, 276: articulated_bus, 277: taxi, 278: patrol_car, 279: fire_engine, 280: ambulance, 281: garbage_truck,
    282: delivery_truck, 283: tanker_truck, 284: mobile_crane, 285: excavator, 286: backhoe, 287: mixer_truck,
    288: road_roller, 299: food_truck, 313: rail_coach, 314: locomotive, 371: e_scooter, 372: delivery_moto,
    373: delivery_van, 374: cargo_bike, 375: delivery_trike, 376: police_moto, 377: ladder_truck, 378: double_decker,
    379: tram,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
