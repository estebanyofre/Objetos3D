"""Lote PR-L1 (comercio e interiores). Paso 32: equipamiento de supermercado, panadería, tienda y fiambrería,
aplique de pared y gabinete de desfibrilador (16 IDs).

Metros, Z arriba, frente hacia −Y, apoyado en z = 0 (los objetos de pared tienen el dorso en y = 0).
Mercadería genérica sin marcas: envases con colores lisos y leyendas inventadas.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, lathe, loft, cutter_box, cutter, cut, merge, finish, handle_bar, knob, feet
from furniture import text_mesh, caster
from neighborhood import extrude_y, torus, fabric, joined_cutter, moved

M = pbr.get

DESCRIPTIONS = {
    13: "Aplique de pared con placa redonda de latón, brazo curvo, portalámpara y pantalla de vidrio esmerilado.",
    496: "Vitrina refrigerada de bebidas de una puerta de vidrio, con cuatro estantes de botellas y latas, cartel luminoso y rejilla.",
    497: "Góndola de supermercado doble de 1,25 m con panel central perforado, cuatro estantes por lado con mercadería y cenefa.",
    498: "Pila de tres canastos de compras apilables de polipropileno rojo con ranuras y asas plegadas.",
    499: "Caja registradora de supermercado con cinta transportadora, separador, escáner, monitor, terminal de pago y embolsado.",
    500: "Balanza comercial de mostrador de acero inoxidable con plato, columna con visores de ambos lados y teclado.",
    501: "Dispensador de alimentos a granel de cuatro tolvas transparentes con cereales y legumbres, palancas y picos.",
    503: "Exhibidor de panadería con mueble de roble, frente y tapa de vidrio, dos bandejas con panes, medialunas y bollos.",
    504: "Probador modular de tienda con paneles laqueados, espejo, perchero, banqueta y cortina corrida a medias.",
    505: "Perchero circular de tienda con base, columna, aro de 0,90 m y prendas colgadas en perchas.",
    506: "Estación de autoservicio de supermercado con pantalla táctil, escáner, balanza de embolsado, terminal y señalero.",
    507: "Carrito de reparto de bandejas de acero inoxidable con diez guías, bandejas y cuatro ruedas giratorias.",
    508: "Armario refrigerado industrial de dos puertas de acero inoxidable con manijas, controlador y patas regulables.",
    509: "Cortadora de fiambre de mostrador con cuchilla inclinada de 300 mm, carro sobre guía, pisón, regulador y afilador integrado.",
    510: "Exhibidor inclinado de frutas de madera con tres cajones de manzanas, naranjas y limones y cartel de precios.",
    525: "Gabinete de desfibrilador de pared con puerta de vidrio, equipo DEA, cartel verde y alarma.",
}


# --------------------------------------------------------------------------- mercadería genérica

PACK_COLORS = ("esmalte_rojo", "esmalte_azul", "esmalte_amarillo", "esmalte_blanco", "plastico_verde", "plastico_naranja", "carton", "plastico_azul")


def _bottle(x, y, z, h, r, glass, cap):
    prof = [(0, 0), (r * .92, 0), (r, r * .3), (r, h * .58), (r * .45, h * .80), (r * .38, h * .93), (0, h * .93)]
    return [lathe("Botella", prof, glass, (x, y, z), segments=20),
            lathe("Tapa", [(0, 0), (r * .42, 0), (r * .42, h * .07), (0, h * .07)], cap, (x, y, z + h * .93), segments=12)]


def _can(x, y, z, h, r, body):
    return [lathe("Lata", [(0, 0), (r * .85, 0), (r, r * .25), (r, h - r * .25), (r * .85, h), (0, h)], body, (x, y, z), segments=20),
            lathe("Tapa de lata", [(0, 0), (r * .84, 0), (r * .84, .002), (0, .002)], M("cromo"), (x, y, z + h - .001), segments=20)]


def _products(x0, x1, y, z, depth, rng, kind="mixto", facing=-1):
    """Fila de productos sobre un estante (frente hacia facing·Y), unida en un objeto por estante."""
    parts = []
    x = x0
    while x < x1 - .05:
        k = kind if kind != "mixto" else rng.choice(("caja", "caja", "frasco", "botella", "lata"))
        mat = M(rng.choice(PACK_COLORS))
        if k == "caja":
            w, d, h = rng.uniform(.06, .12), min(depth - .02, rng.uniform(.06, .20)), rng.uniform(.14, .26)
            if x + w > x1:
                break
            for j in range(max(1, int((depth - .02) // d))):
                parts.append(box("Caja", (x + w / 2, y + facing * (d / 2 + .01 + j * d), z + h / 2), (w - .004, d - .004, h), mat, bevel=.003))
            x += w
        elif k == "frasco":
            r = .035
            for j in range(int((depth - .02) // (2 * r))):
                cy = y + facing * (r + .01 + j * 2 * r)
                parts.append(lathe("Frasco", [(0, 0), (r * .9, 0), (r, .01), (r, .09), (r * .8, .10), (0, .10)], M("vidrio"), (x + r, cy, z), segments=16))
                parts.append(lathe("Tapa", [(0, 0), (r * .82, 0), (r * .82, .02), (0, .022)], mat, (x + r, cy, z + .10), segments=16))
            x += 2 * r + .005
        elif k == "botella":
            r = .038
            for j in range(int((depth - .02) // (2 * r))):
                parts += _bottle(x + r, y + facing * (r + .01 + j * 2 * r), z, .30, r, M("vidrio"), mat)
            x += 2 * r + .005
        else:
            r = .033
            for j in range(int((depth - .02) // (2 * r))):
                parts += _can(x + r, y + facing * (r + .01 + j * 2 * r), z, .12, r, mat)
            x += 2 * r + .004
    return merge("Productos", parts) if parts else None


def _price_strip(x0, x1, y, z):
    strip = box("Portaprecios", ((x0 + x1) / 2, y, z), (x1 - x0, .006, .035), M("plastico_blanco_liso"), bevel=.001)
    tags = [box("Etiqueta de precio", (x, y - .0035, z), (.06, .001, .026), M("esmalte_amarillo"), bevel=0) for x in [x0 + .10 + k * .30 for k in range(int((x1 - x0 - .1) / .30) + 1)]]
    return merge("Portaprecios", [strip] + tags)


# --------------------------------------------------------------------------- 013 · aplique de pared

def wall_sconce():
    brass = M("bronce")
    lathe("Placa", [(0, 0), (.060, 0), (.060, .010), (.050, .022), (0, .022)], brass, (0, 0, .16), "-y", 48)
    tube_path("Brazo", [(0, -.02, .16), (0, -.07, .17), (0, -.12, .21), (0, -.14, .26)], .007, brass, vertices=12, bend=.04)
    lathe("Portalámpara", [(0, 0), (.016, 0), (.018, .045), (0, .045)], brass, (0, -.14, .255), segments=24)
    lathe("Lámpara", [(0, 0), (.011, 0), (.022, .03), (.020, .06), (0, .075)], M("difusor"), (0, -.14, .30), segments=24)
    shade = [(.040, 0), (.044, .004), (.090, .12), (.086, .124), (.036, .004)]
    lathe("Pantalla", shade, M("difusor_frio"), (0, -.14, .27), segments=64, closed=True)
    for z in (.13, .19):
        cylinder("Tornillo", (0, -.023, z), .004, .003, brass, 12, AXES["-y"], bevel=.001)


# --------------------------------------------------------------------------- 496 · vitrina de bebidas

def drinks_cooler():
    W, D, H = .62, .65, 2.0
    black = M("pintura_antracita")
    shell = box("Gabinete", (0, 0, H / 2), (W, D, H), black, bevel=.008)
    cut(shell, cutter_box((0, -.05, 1.05), (W - .07, D, 1.50)))
    box("Interior", (0, .26, 1.05), (W - .07, .03, 1.50), M("laca_blanca"), bevel=0)
    rng = random.Random(496)
    for k, z in enumerate((.36, .70, 1.04, 1.38)):
        box("Estante", (0, -.03, z), (W - .08, .48, .012), M("acero_galvanizado"), bevel=.001)
        if k % 2:
            parts = []
            for i in range(7):
                for j in range(5):
                    parts += _can(-.24 + i * .08, .17 - j * .085, z + .006, .12, .032, M(rng.choice(PACK_COLORS[:6])))
            merge("Latas", parts)
        else:
            parts = []
            for i in range(6):
                cap = M(rng.choice(PACK_COLORS[:6]))
                for j in range(4):
                    parts += _bottle(-.23 + i * .092, .16 - j * .10, z + .006, .30, .04, M("vidrio"), cap)
            merge("Botellas", parts)
    # Puerta de vidrio con marco de aluminio y manija vertical.
    fr = M("acero_grafito")
    merge("Marco de puerta", [box("Marco", (0, -D / 2 - .02, .30), (W - .02, .04, .05), fr, bevel=.004),
                               box("Marco", (0, -D / 2 - .02, 1.80), (W - .02, .04, .05), fr, bevel=.004),
                               box("Marco", (-W / 2 + .035, -D / 2 - .02, 1.05), (.05, .04, 1.55), fr, bevel=.004),
                               box("Marco", (W / 2 - .035, -D / 2 - .02, 1.05), (.05, .04, 1.55), fr, bevel=.004)])
    box("Vidrio", (0, -D / 2 - .02, 1.05), (W - .10, .012, 1.45), M("vidrio"), bevel=.001)
    handle_bar("Manija", (W / 2 - .07, -D / 2 - .04, .80), (W / 2 - .07, -D / 2 - .04, 1.30), .03, .012, M("cromo"), axis="-y")
    # Cartel luminoso superior y rejilla inferior.
    box("Cartel luminoso", (0, -D / 2 - .005, 1.90), (W - .06, .01, .14), M("difusor"), bevel=.003)
    text_mesh("Leyenda", "BEBIDAS FRÍAS", (0, -D / 2 - .011, 1.90), .055, M("esmalte_azul"), depth=.002)
    grille = box("Rejilla", (0, -D / 2 - .002, .14), (W - .08, .006, .16), black, bevel=.002)
    cut(grille, joined_cutter([cutter_box((0, -D / 2 - .002, .08 + k * .025), (W - .14, .03, .010)) for k in range(5)]))
    feet([(x, y) for x in (-.26, .26) for y in (-.27, .27)], .02, .04, M("plastico_negro"), z=-.04)
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.location.z += .04


# --------------------------------------------------------------------------- 497 · góndola

def gondola():
    L, H = 1.25, 1.60
    steel = M("esmalte_blanco")
    for x in (-L / 2 + .03, L / 2 - .03):
        box("Parante", (x, 0, H / 2), (.06, .04, H), steel, bevel=.004)
    back = box("Panel central", (0, 0, .95), (L - .12, .02, 1.25), steel, bevel=.002)
    cut(back, joined_cutter([cutter_box((x, 0, z), (.008, .05, .008)) for x in [-.54 + i * .05 for i in range(22)] for z in [.40 + j * .05 for j in range(22)]]))
    rng = random.Random(497)
    for s in (-1, 1):
        box("Base", (0, s * .24, .06), (L, .46, .12), steel, bevel=.004)
        box("Zócalo", (0, s * .465, .06), (L, .01, .12), M("pintura_antracita"), bevel=.002)
        _products(-L / 2 + .02, L / 2 - .02, s * .03, .12, .44, rng, facing=s)
        for z in (.48, .82, 1.16):
            box("Estante", (0, s * .22, z), (L - .02, .40, .015), steel, bevel=.003)
            box("Pestaña", (0, s * .418, z + .015), (L - .02, .006, .045), steel, bevel=.001)
            _price_strip(-L / 2 + .03, L / 2 - .03, s * .424, z + .012)
            prod = _products(-L / 2 + .03, L / 2 - .03, s * .03, z + .0075, .38, rng, facing=s)
    box("Cenefa", (0, 0, H + .08), (L, .06, .16), M("esmalte_rojo"), bevel=.004)
    for s in (-1, 1):
        text_mesh("Rótulo", "ALMACÉN", (0, s * .031, H + .08), .07, M("esmalte_blanco"), rotation=(math.pi / 2, 0, 0 if s < 0 else math.pi), depth=.002)


# --------------------------------------------------------------------------- 498 · canastos apilables

def stacked_baskets():
    red = M("plastico_rojo")
    for k in range(3):
        z = k * .08
        outer = loft("Canasto", [(0, 0, z, .185, .120, 6), (0, 0, z + .21, .215, .150, 6)], red, count=64)
        inner = cutter(loft("Hueco", [(0, 0, z + .010, .177, .112, 6), (0, 0, z + .26, .210, .145, 6)], red, count=64))
        slots = [cutter_box((x, 0, z + .11), (.022, .40, .10)) for x in [-.15 + i * .05 for i in range(7)]]
        slots += [cutter_box((0, y, z + .11), (.50, .022, .10)) for y in (-.05, 0, .05)]
        slots += [cutter_box((x, y, z + .004), (.022, .05, .03)) for x in [-.12 + i * .06 for i in range(5)] for y in (-.07, .07)]
        CUTTERS.remove(inner)
        cut(outer, joined_cutter([inner] + slots))
        for s in (-1, 1):
            tube_path("Asa", [(-.12, s * .135, z + .20), (-.12, s * .175, z + .19), (.12, s * .175, z + .19), (.12, s * .135, z + .20)], .007, M("plastico_negro"), vertices=10, bend=.03)


# --------------------------------------------------------------------------- 499 · caja registradora

def checkout_counter():
    L, D, Hc = 1.90, .62, .88
    body, top = M("laca_blanca"), M("acero_cepillado")
    box("Mueble", (0, 0, Hc / 2 - .02), (L, D, Hc - .04), body, bevel=.006)
    box("Zócalo", (0, -.01, .03), (L - .02, D - .04, .06), M("pintura_antracita"), bevel=.003)
    box("Mesada", (0, 0, Hc - .01), (L + .02, D + .02, .02), top, bevel=.004)
    belt = box("Cinta transportadora", (-.40, -.06, Hc + .004), (1.0, .40, .012), M("caucho"), bevel=.004)
    for x in (-.91, .11):
        cylinder("Rodillo", (x, -.06, Hc + .004), .010, .40, M("cromo"), 16, AXES["+y"], bevel=.002)
    for y in (-.27, .15):
        box("Guarda lateral", (-.40, y, Hc + .02), (1.04, .02, .04), top, bevel=.004)
    divider = extrude_y("Separador", [(-.02, 0), (.02, 0), (0, .035)], -.18, .18, M("plastico_negro"), bevel=.002)
    divider.rotation_euler.z = math.pi / 2
    divider.location = (-.55, -.06, Hc + .01)
    box("Escáner", (.30, -.06, Hc + .001), (.30, .30, .004), M("vidrio_negro"), bevel=.002)
    box("Torre de escáner", (.30, .14, Hc + .09), (.30, .06, .18), M("plastico_negro"), bevel=.01)
    box("Ventana de escáner", (.30, .109, Hc + .10), (.20, .004, .10), M("vidrio_negro"), bevel=.002)
    box("Embolsado", (.80, -.06, Hc + .005), (.26, .40, .01), top, bevel=.003)
    rod("Poste de monitor", (.15, .25, Hc), (.15, .25, Hc + .35), .02, M("plastico_negro"), 16)
    mon = box("Monitor", (.15, .25, Hc + .42), (.32, .04, .22), M("plastico_negro"), bevel=.01)
    mon.rotation_euler.z = math.radians(20)
    scr = box("Pantalla", (.15 - .021 * math.sin(math.radians(20)), .25 + .021 * math.cos(math.radians(20)), Hc + .42), (.29, .002, .19), M("vidrio_negro"), bevel=0)
    scr.rotation_euler.z = math.radians(20)
    box("Visor al cliente", (.15, .228, Hc + .58), (.18, .03, .06), M("plastico_negro"), bevel=.006)
    text_mesh("Total", "TOTAL  0,00", (.15, .212, Hc + .58), .018, M("led_verde"), depth=.0008)
    box("Terminal de pago", (.55, -.22, Hc + .05), (.08, .16, .03), M("plastico_negro"), bevel=.008)
    box("Pantalla de terminal", (.55, -.24, Hc + .066), (.06, .06, .002), M("vidrio_negro"), bevel=0)
    rod("Soporte de terminal", (.55, -.22, Hc), (.55, -.22, Hc + .04), .012, M("cromo"), 12)
    box("Cajón de dinero", (-.20, D / 2 - .01, .72), (.42, .02, .12), M("plastico_negro"), bevel=.004)


# --------------------------------------------------------------------------- 500 · balanza

def counter_scale():
    inox = M("inox_electro")
    box("Base", (0, 0, .04), (.34, .36, .08), inox, bevel=.012)
    box("Plato", (0, -.04, .085), (.32, .26, .008), M("acero_cepillado"), bevel=.003)
    for x in (-.15, .15):
        for y in (-.15, .15):
            cylinder("Pata", (x, y, .004), .012, .008, M("caucho"), 16, bevel=.002)
    rod("Columna", (0, .15, .08), (0, .15, .40), .022, inox, 24)
    for s in (-1, 1):
        head = box("Visor", (0, .15 + s * .03, .44), (.26, .03, .09), M("plastico_negro"), bevel=.008)
        box("Display", (0, .15 + s * .046, .45), (.20, .002, .035), M("vidrio_negro"), bevel=0)
        text_mesh("Lectura", "0,000 kg   $ 0,00", (0, .15 + s * .0475, .45), .014, M("led_verde"), rotation=(math.pi / 2, 0, 0 if s < 0 else math.pi), depth=.0006)
    box("Teclado", (0, -.17, .07), (.26, .04, .04), M("plastico_negro"), bevel=.006)
    merge("Teclas", [box("Tecla", (-.10 + i * .04, -.192, .072), (.03, .004, .016), M("plastico_blanco_liso"), bevel=.002) for i in range(6)])


# --------------------------------------------------------------------------- 501 · dispensador a granel

def bulk_dispenser():
    wood = M("roble_claro")
    box("Tablero", (0, .02, .80), (1.0, .03, 1.30), wood, bevel=.004)
    box("Repisa inferior", (0, -.10, .18), (1.0, .26, .025), wood, bevel=.004)
    fills = ("alimento", "cafe", "arena", "terracota")
    names = ("GRANOLA", "CAFÉ", "ARROZ", "LENTEJAS")
    for k, x in enumerate((-.36, -.12, .12, .36)):
        box("Soporte", (x, -.05, .92), (.10, .12, .03), M("acero_grafito"), bevel=.003)
        lathe("Tolva", [(.085, 0), (.09, 0), (.09, .46), (.085, .46)], M("vidrio"), (x, -.10, .60), segments=40, closed=True)
        lathe("Contenido", [(0, 0), (.083, 0), (.083, .30), (0, .30)], M(fills[k]), (x, -.10, .60), segments=32)
        lathe("Tapa", [(0, 0), (.095, 0), (.095, .03), (.03, .04), (0, .05)], M("plastico_negro"), (x, -.10, 1.06), segments=40)
        lathe("Embudo", [(.03, 0), (.088, .12), (.09, .13), (.035, .01)], M("plastico_negro"), (x, -.10, .47), segments=40, closed=True)
        lathe("Pico", [(.028, 0), (.034, 0), (.034, .10), (.028, .10)], M("plastico_negro"), (x, -.10, .38), segments=24, closed=True)
        tube_path("Palanca", [(x, -.135, .52), (x, -.20, .53), (x, -.24, .58)], .008, M("cromo"), vertices=10, bend=.03)
        sphere("Pomo", (x, -.24, .585), .016, M("plastico_negro"), segments=16)
        box("Etiqueta", (x, -.065, 1.0), (.12, .004, .035), M("plastico_blanco_liso"), bevel=.001)
        text_mesh("Nombre", names[k], (x, -.0675, 1.0), .016, M("plastico_negro"), depth=.0008)
    box("Cenefa", (0, .01, 1.42), (1.0, .05, .10), M("lona_verde"), bevel=.004)
    text_mesh("Rótulo", "GRANEL · SERVITE", (0, -.016, 1.42), .045, M("esmalte_blanco"), depth=.002)
    lathe("Bolsa", [(0, 0), (.06, 0), (.07, .16), (.06, .18), (0, .18)], M("carton"), (.36, -.12, .19), segments=24)


# --------------------------------------------------------------------------- 503 · exhibidor de panadería

def _loaf(x, y, z, l, r, mat, rot=0.0):
    o = loft("Pan", [(0, 0, 0, r * .95, l / 2 * .95, 2.3), (0, 0, r * .55, r, l / 2, 2.3), (0, 0, r * 1.05, r * .55, l / 2 * .80, 2.0)], mat, count=24)
    o.rotation_euler.z = rot
    o.location = (x, y, z)
    return o


def bakery_display():
    wood, glass = M("roble_claro"), M("vidrio")
    L, D = 1.20, .62
    box("Mueble", (0, 0, .40), (L, D, .80), wood, bevel=.006)
    box("Zócalo", (0, -.01, .04), (L - .04, D - .06, .08), M("pintura_antracita"), bevel=.003)
    box("Base de vitrina", (0, 0, .815), (L, D, .03), M("acero_cepillado"), bevel=.004)
    for x in (-L / 2 + .01, L / 2 - .01):
        box("Lateral de vidrio", (x, 0, 1.06), (.012, D - .02, .46), glass, bevel=.001)
    front = box("Frente de vidrio", (0, -D / 2 + .10, 1.04), (L - .04, .010, .50), glass, bevel=.001)
    front.rotation_euler.x = math.radians(-20)
    box("Tapa de vidrio", (0, .04, 1.29), (L - .02, D - .18, .010), glass, bevel=.001)
    box("Perfil superior", (0, -D / 2 + .19, 1.285), (L, .025, .02), M("acero_cepillado"), bevel=.003)
    rng = random.Random(503)
    for z, items in ((.83, "pan"), (1.04, "factura")):
        box("Bandeja", (0, .05, z + .005), (L - .06, .40, .01), M("acero_cepillado"), bevel=.002)
        if z > .9:
            for x in (-L / 2 + .04, L / 2 - .04):
                rod("Soporte de bandeja", (x, .05, .83), (x, .05, z), .006, M("cromo"), 8)
        parts = []
        if items == "pan":
            for i in range(6):
                parts.append(_loaf(-.48 + i * .19, -.04, z + .01, .28, .055, M("pan"), rng.uniform(-.2, .2)))
            for i in range(9):
                parts.append(_loaf(-.50 + i * .125, .15, z + .01, .09, .04, M("pan"), rng.uniform(0, math.pi)))
        else:
            for i in range(8):
                for j in range(2):
                    cx, cy = -.48 + i * .135, -.04 + j * .15
                    a0 = rng.uniform(0, math.tau)
                    pts = [(cx + .05 * math.cos(a0 + t), cy + .05 * math.sin(a0 + t), z + .035) for t in [k * .35 for k in range(9)]]
                    parts.append(tube_path("Medialuna", pts, .022, M("pan"), vertices=12, bend=.03))
        merge("Panes", parts)
    box("Cartel", (0, -D / 2 + .005, .70), (.50, .01, .10), M("esmalte_blanco"), bevel=.003)
    text_mesh("Leyenda", "PANADERÍA", (0, -D / 2 - .001, .70), .05, M("pan"), depth=.002)


# --------------------------------------------------------------------------- 504 · probador

def fitting_room():
    white = M("laca_blanca")
    W, D, H = 1.0, 1.0, 2.10
    for x in (-W / 2, W / 2):
        box("Panel lateral", (x, 0, H / 2 + .05), (.025, D, H), white, bevel=.004)
    box("Panel trasero", (0, D / 2, H / 2 + .05), (W + .025, .025, H), white, bevel=.004)
    box("Espejo", (0, D / 2 - .016, 1.05), (.50, .006, 1.40), M("espejo"), bevel=.002)
    box("Marco de espejo", (0, D / 2 - .011, 1.05), (.53, .004, 1.43), M("acero_grafito"), bevel=.001)
    box("Piso", (0, 0, .025), (W, D, .05), M("alfombra"), bevel=.004)
    for z in (1.70,):
        for x in (-.46, .46):
            tube_path("Gancho", [(x, .30, z), (x + (.04 if x < 0 else -.04), .30, z), (x + (.05 if x < 0 else -.05), .30, z + .03)], .004, M("cromo"), vertices=8, bend=.01)
    rod("Riel de cortina", (-W / 2, -D / 2 + .03, H + .02), (W / 2, -D / 2 + .03, H + .02), .012, M("cromo"), 16)
    def curtain(u, v):
        x = -W / 2 + .02 + u * .55
        return Vector((x, -D / 2 + .03 + .035 * math.sin(u * 14 * math.pi), H - .01 - v * (H - .08)))
    fabric("Cortina", 96, 24, curtain, M("lino_grafito"), .002)
    merge("Argollas", [torus("Argolla", (-W / 2 + .03 + k * .05, -D / 2 + .03, H + .02), .016, .003, M("cromo"), "+x", 16, 6) for k in range(12)])
    lathe("Banqueta", [(0, 0), (.15, 0), (.15, .025), (0, .025)], M("tapizado_pizarra"), (.30, .25, .43), segments=40)
    for a in range(3):
        t = a * math.tau / 3
        rod("Pata de banqueta", (.30 + .12 * math.cos(t), .25 + .12 * math.sin(t), .05), (.30 + .08 * math.cos(t), .25 + .08 * math.sin(t), .43), .012, M("acero_grafito"), 12)


# --------------------------------------------------------------------------- 505 · perchero circular

def _garment(cx, cy, z, ang, mat, length):
    d = Vector((math.cos(ang), math.sin(ang), 0))
    n = Vector((-d.y, d.x, 0))
    def p(u, v):
        w = .22 + .06 * (1 - v) ** 3
        return Vector((cx, cy, 0)) + n * (u - .5) * w * 2 + d * .010 * math.sin(u * math.pi) + Vector((0, 0, z - .05 - v * length))
    return fabric("Prenda", 8, 10, p, mat, .006, soft=False)


def circular_rack():
    chrome = M("cromo")
    for a in range(4):
        t = a * math.pi / 2 + math.pi / 4
        rod("Pie", (0, 0, .05), (.32 * math.cos(t), .32 * math.sin(t), .03), .015, chrome, 12)
        sphere("Regatón", (.32 * math.cos(t), .32 * math.sin(t), .025), .025, M("plastico_negro"), segments=12)
    rod("Columna", (0, 0, .03), (0, 0, 1.32), .02, chrome, 20)
    torus("Aro", (0, 0, 1.30), .45, .012, chrome, "+z", 96, 10)
    for a in range(2):
        t = a * math.pi / 2
        rod("Brazo", (-.45 * math.cos(t), -.45 * math.sin(t), 1.30), (.45 * math.cos(t), .45 * math.sin(t), 1.30), .010, chrome, 12)
    rng = random.Random(505)
    hangers, cloth = [], {}
    colors = ("lino_blanco", "lino_grafito", "lona_azul", "tapizado_vivo", "lona_cruda", "fieltro_azul")
    for k in range(26):
        t = k * math.tau / 26 + rng.uniform(-.03, .03)
        cx, cy = .45 * math.cos(t), .45 * math.sin(t)
        d = Vector((math.cos(t), math.sin(t), 0))
        hangers.append(tube_path("Gancho", [(cx, cy, 1.30), (cx + .012 * math.cos(t), cy + .012 * math.sin(t), 1.33), (cx, cy, 1.34), (cx, cy, 1.25)], .002, chrome, vertices=6, bend=.006))
        a, b = Vector((cx, cy, 1.25)) - d * .20, Vector((cx, cy, 1.25)) + d * .20
        hangers.append(tube_path("Percha", [tuple(a + Vector((0, 0, -.03))), (cx, cy, 1.25), tuple(b + Vector((0, 0, -.03)))], .006, M("plastico_negro"), vertices=8, bend=.02))
        mat = rng.choice(colors)
        cloth.setdefault(mat, []).append(_garment(cx, cy, 1.24, t - math.pi / 2, M(mat), rng.uniform(.55, .75)))
    merge("Perchas", hangers)
    for mat, objs in cloth.items():
        merge("Prendas", objs)


# --------------------------------------------------------------------------- 506 · autoservicio

def self_checkout():
    body, dark = M("laca_blanca"), M("plastico_negro")
    box("Mueble", (0, 0, .42), (.55, .55, .84), body, bevel=.01)
    box("Zócalo", (0, 0, .03), (.53, .53, .06), M("pintura_antracita"), bevel=.003)
    box("Escáner", (0, -.05, .845), (.36, .36, .01), M("vidrio_negro"), bevel=.003)
    rod("Soporte de pantalla", (0, .20, .84), (0, .20, 1.12), .03, dark, 16)
    scr = box("Pantalla táctil", (0, .18, 1.22), (.40, .04, .28), dark, bevel=.012)
    scr.rotation_euler.x = math.radians(-15)
    glass = box("Vidrio táctil", (0, .158, 1.225), (.36, .002, .24), M("vidrio_negro"), bevel=0)
    glass.rotation_euler.x = math.radians(-15)
    box("Terminal", (.21, -.22, .90), (.09, .16, .10), dark, bevel=.01)
    box("Teclado de terminal", (.21, -.26, .955), (.07, .07, .004), M("vidrio_negro"), bevel=0)
    box("Mesa de embolsado", (.58, 0, .82), (.60, .50, .03), M("acero_cepillado"), bevel=.004)
    box("Columna de embolsado", (.58, .15, .41), (.10, .10, .80), body, bevel=.006)
    for y in (-.20, .20):
        tube_path("Portabolsas", [(.32, y, .84), (.32, y, 1.15), (.84, y, 1.15), (.84, y, .84)], .010, M("cromo"), vertices=10, bend=.04)
    rod("Señalero", (-.24, .24, .84), (-.24, .24, 1.55), .015, dark, 12)
    lathe("Luz de estado", [(0, 0), (.035, 0), (.035, .10), (0, .10)], M("led_verde"), (-.24, .24, 1.55), segments=24)
    box("Cartel", (0, .17, 1.42), (.40, .03, .07), M("esmalte_azul"), bevel=.004)
    text_mesh("Leyenda", "AUTOSERVICIO", (0, .154, 1.42), .035, M("esmalte_blanco"), depth=.0015)


# --------------------------------------------------------------------------- 507 · carro de bandejas

def tray_trolley():
    inox = M("inox_electro")
    W, D, H = .46, .66, 1.70
    for x in (-W / 2, W / 2):
        for y in (-D / 2 + .02, D / 2 - .02):
            box("Parante", (x, y, H / 2 + .09), (.025, .025, H), inox, bevel=.003)
        guides = [box("Guía", (x - math.copysign(.02, x), 0, .20 + k * .15), (.012, D - .04, .015), inox, bevel=.002) for k in range(10)]
        merge("Guías", guides)
        box("Travesaño", (x, 0, H + .085), (.025, D, .025), inox, bevel=.003)
    for y in (-D / 2 + .02, D / 2 - .02):
        box("Travesaño", (0, y, .12), (W, .025, .04), inox, bevel=.003)
        box("Travesaño", (0, y, H + .085), (W, .025, .025), inox, bevel=.003)
    trays = []
    for k in (0, 1, 2, 4, 5, 7, 9):
        z = .20 + k * .15 + .015
        trays.append(box("Bandeja", (0, 0, z), (W - .07, D - .06, .02), M("acero_cepillado"), bevel=.004))
    merge("Bandejas", trays)
    for x in (-W / 2, W / 2):
        for y in (-D / 2 + .02, D / 2 - .02):
            merge("Rueda", caster(x, y, r=.04, brake=y > 0))


# --------------------------------------------------------------------------- 508 · armario refrigerado

def industrial_fridge():
    inox = M("inox_electro")
    W, D, H = 1.40, .70, 2.0
    box("Gabinete", (0, 0, 1.11), (W, D, 1.98), inox, bevel=.008)
    for s in (-1, 1):
        box("Puerta", (s * W / 4, -D / 2 - .03, 1.10), (W / 2 - .02, .06, 1.76), inox, bevel=.008)
        box("Burlete", (s * W / 4, -D / 2 + .002, 1.10), (W / 2 - .04, .006, 1.74), M("caucho"), bevel=.002)
        handle_bar("Manija", (s * .06, -D / 2 - .06, .85), (s * .06, -D / 2 - .06, 1.35), .035, .013, M("cromo"), axis="-y")
        cylinder("Cerradura", (s * W / 4, -D / 2 - .061, 1.92), .012, .01, M("cromo"), 16, AXES["-y"], bevel=.002)
    box("Panel de control", (0, -D / 2 - .005, 2.04), (.40, .01, .08), M("pintura_antracita"), bevel=.003)
    box("Display", (0, -D / 2 - .011, 2.04), (.12, .002, .045), M("vidrio_negro"), bevel=0)
    text_mesh("Temperatura", "+3 °C", (0, -D / 2 - .0125, 2.04), .025, M("led_verde"), depth=.0006)
    merge("Rejilla", [box("Lama", (0, -D / 2 - .005, .14 + k * .022), (W - .2, .008, .010), M("pintura_antracita"), bevel=.002) for k in range(3)])
    for x in (-W / 2 + .08, W / 2 - .08):
        for y in (-D / 2 + .08, D / 2 - .08):
            lathe("Pata regulable", [(0, 0), (.03, 0), (.03, .02), (.015, .03), (.015, .12), (0, .12)], inox, (x, y, 0), segments=24)


# --------------------------------------------------------------------------- 509 · cortadora de fiambre

def meat_slicer():
    alu, steel, black = M("acero_cepillado"), M("cromo"), M("plastico_negro")
    loft("Bancada fundida", [(0, 0, .025, .29, .224, 5), (0, 0, .062, .287, .222, 5),
                           (0, .018, .117, .255, .197, 4)], alu, count=64)
    for x in (-.232, .232):
        for y in (-.175, .175):
            cylinder("Pie de goma", (x, y, .017), .026, .034, M("caucho"), 24, bevel=.005)
    box("Cuerpo de transmisión", (-.109, .120, .203), (.243, .192, .250), alu, bevel=.051)
    box("Bandeja receptora", (-.146, -.088, .121), (.232, .163, .017), alu, bevel=.013)
    for x in (-.247, -.046):
        box("Reborde de bandeja", (x, -.088, .133), (.009, .150, .014), alu, bevel=.003)

    def blade_assembly():
        lathe("Cuchilla de 300 mm", [(0, 0), (.140, 0), (.150, .003), (.141, .008), (0, .008)],
              steel, segments=96)
        lathe("Anillo protector", [(.151, -.005), (.16, -.005), (.162, .008),
                                  (.158, .014), (.152, .014)], alu, segments=96, closed=True)
        lathe("Cubrecentro", [(0, .007), (.132, .007), (.137, .012), (.13, .021), (0, .029)],
              alu, segments=80)
        lathe("Maza de cuchilla", [(0, -.079), (.048, -.079), (.048, .012), (0, .012)], steel, segments=32)
        box("Soporte del afilador", (-.053, .149, -.016), (.047, .047, .054), alu, bevel=.010)
        box("Cubierta del afilador", (-.043, .174, .004), (.090, .061, .068), alu, bevel=.017)
        cylinder("Mando de afilado", (-.043, .175, .043), .012, .020, black, 24, bevel=.003)
        box("Apoyo de placa de espesor", (.092, -.080, -.068), (.13, .085, .14), alu, bevel=.019)
        box("Placa de espesor", (.202, -.010, .006), (.096, .267, .018), alu, bevel=.015)

    moved(blade_assembly, Vector((-.104, .065, .292)), rotation=Matrix.Rotation(math.radians(73), 4, "X"))

    rod("Guía del carro", (-.223, -.168, .092), (.244, -.168, .092), .015, steel, 24)
    box("Ménsula del carro", (.103, -.162, .148), (.131, .056, .114), alu, bevel=.015)
    rack_center = Vector((.123, -.106, .208))

    def carriage():
        box("Mesa acanalada", (0, 0, 0), (.249, .194, .016), alu, bevel=.009)
        for x in (-.095, -.064, -.032, 0, .032, .064, .095):
            box("Nervio de mesa", (x, 0, .010), (.005, .161, .004), alu, bevel=.0015)
        box("Respaldo de mesa", (.119, 0, .046), (.015, .190, .100), alu, bevel=.007)
        rod("Guía del pisón", (.117, -.077, .068), (.117, .082, .079), .008, steel, 18)
        tube_path("Brazo del pisón", [(.117, .008, .075), (.091, .008, .107), (.029, .008, .091)],
                  .011, alu, vertices=14, bend=.019)
        box("Prensa del producto", (-.015, .008, .087), (.102, .093, .017), alu, bevel=.009)
        rod("Asa del carro", (.112, -.074, .012), (.112, -.126, .028), .013, black, 18)
        rod("Empuñadura", (.112, -.128, .025), (.112, -.174, .036), .020, black, 20)

    moved(carriage, rack_center, rotation=Matrix.Rotation(math.radians(20), 4, "X"))
    box("Apoyo del regulador", (.201, -.112, .133), (.110, .159, .082), alu, bevel=.020)
    knob("Perilla graduada de espesor", (.203, -.188, .139), .034, .024, black, axis="-y")
    box("Marco de mandos", (-.153, -.198, .063), (.089, .013, .034), black, bevel=.005)
    for x, slug in ((-.173, "plastico_verde"), (-.135, "esmalte_rojo_liso")):
        cylinder("Pulsador", (x, -.206, .063), .011, .008, M(slug), 20,
                 rotation=AXES["-y"], bevel=.0015)


# --------------------------------------------------------------------------- 510 · exhibidor de frutas

def fruit_display():
    wood = M("madera_exterior")
    L = 1.20
    for x in (-L / 2 + .02, L / 2 - .02):
        side = extrude_y("Lateral", [(-.45, 0), (.45, 0), (.45, 1.10), (.30, 1.10), (-.45, .45)], -.02, .02, wood, bevel=.003)
        side.rotation_euler.z = math.pi / 2
        side.location.x = x
    rng = random.Random(510)
    fruits = (("fruta_roja", .040), ("fruta_naranja", .040), ("fruta_amarilla", .032))
    for k, (mat, r) in enumerate(fruits):
        y0 = -.30 + k * .25
        z0 = .40 + k * .25
        crate = box("Cajón", (0, y0, z0), (L - .06, .30, .02), wood, bevel=.003)
        crate.rotation_euler.x = math.radians(15)
        for dy, h in ((-.15, .10), (.15, .06)):
            lip = box("Borde de cajón", (0, y0 + dy * math.cos(math.radians(15)), z0 + dy * math.sin(math.radians(15)) + h / 2), (L - .06, .015, h), wood, bevel=.002)
        parts = {}
        nx = int((L - .10) / (2 * r))
        for j in range(4):
            for i in range(nx):
                x = -L / 2 + .06 + r + i * 2 * r + rng.uniform(-.004, .004)
                yy = -.12 + j * 2 * r * .95
                p = Vector((x, y0 + yy * math.cos(math.radians(15)), z0 + .012 + r * .95 + yy * math.sin(math.radians(15))))
                m = "fruta_verde" if mat == "fruta_roja" and rng.random() < .25 else mat
                parts.setdefault(m, []).append(sphere("Fruta", tuple(p), r * rng.uniform(.92, 1.0), M(m), segments=16))
        for objs in parts.values():
            merge("Frutas", objs)
    for y in (-.40, .40):
        box("Travesaño", (0, y, .12), (L - .04, .03, .05), wood, bevel=.003)
    box("Pizarra", (.40, -.47, .75), (.25, .015, .18), M("pintura_antracita"), bevel=.003)
    text_mesh("Precio", "FRUTA\nDE ESTACIÓN", (.40, -.478, .75), .028, M("esmalte_blanco"), depth=.0008)


# --------------------------------------------------------------------------- 525 · gabinete DEA

def aed_cabinet():
    green = M("pintura_verde")
    W, D, H = .42, .20, .48
    shell = box("Gabinete", (0, -D / 2, H / 2 + .80), (W, D, H), M("esmalte_blanco"), bevel=.008)
    cut(shell, cutter_box((0, -D / 2 - .03, H / 2 + .80), (W - .05, D, H - .05)))
    box("Fondo verde", (0, -.012, H / 2 + .80), (W - .05, .004, H - .05), green, bevel=0)
    fr = box("Marco de puerta", (0, -D - .01, H / 2 + .80), (W, .02, H), M("esmalte_blanco"), bevel=.004)
    cut(fr, cutter_box((0, -D - .01, H / 2 + .80), (W - .07, .05, H - .07)))
    box("Vidrio", (0, -D - .008, H / 2 + .80), (W - .07, .006, H - .07), M("vidrio"), bevel=.001)
    box("Tirador", (W / 2 - .04, -D - .03, H / 2 + .80), (.02, .02, .10), M("plastico_negro"), bevel=.005)
    # Equipo DEA dentro.
    box("Desfibrilador", (0, -.10, .96), (.28, .10, .30), M("esmalte_amarillo"), bevel=.025)
    box("Frente del equipo", (0, -.151, .98), (.20, .004, .16), M("plastico_negro"), bevel=.004)
    cylinder("Botón de descarga", (0, -.154, .93), .02, .006, M("esmalte_rojo"), 24, AXES["-y"], bevel=.002)
    tube_path("Asa del equipo", [(-.07, -.10, 1.11), (-.07, -.10, 1.15), (.07, -.10, 1.15), (.07, -.10, 1.11)], .01, M("plastico_negro"), vertices=10, bend=.02)
    box("Alarma", (0, -.04, 1.34), (.08, .07, .06), M("esmalte_rojo"), bevel=.01)
    # Cartel verde con corazón y rayo.
    box("Cartel", (0, -.006, 1.55), (.40, .012, .30), green, bevel=.004)
    pts = []
    for k in range(32):
        t = k * math.tau / 32
        pts.append((.0045 * 16 * math.sin(t) ** 3, .004 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    h = extrude_y("Corazón", pts[::-1], -.0135, -.0115, M("esmalte_blanco"), bevel=0)
    h.location = (0, 0, 1.58)
    bolt = extrude_y("Rayo", [(.01, .05), (-.02, .0), (.0, .0), (-.01, -.05), (.02, .005), (.0, .005)][::-1], -.0145, -.0125, green, bevel=0)
    bolt.location = (0, 0, 1.585)
    text_mesh("Leyenda", "DESFIBRILADOR", (0, -.0135, 1.445), .03, M("esmalte_blanco"), depth=.0015)


BUILDERS = {
    13: wall_sconce, 496: drinks_cooler, 497: gondola, 498: stacked_baskets, 499: checkout_counter, 500: counter_scale,
    501: bulk_dispenser, 503: bakery_display, 504: fitting_room, 505: circular_rack, 506: self_checkout, 507: tray_trolley,
    508: industrial_fridge, 509: meat_slicer, 510: fruit_display, 525: aed_cabinet,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
