"""Arquitectura y piezas del piloto: puerta, ventana, hamaca y módulos (metros, Z arriba, coordenadas de mundo)."""
import math
import random

from mathutils import Vector

import pbr
from geo import box, cylinder, rod, tube_path, chain, pivot, keyframes, screw_heads, cushion

# Vano de puerta compartido por la puerta (city-001) y la pared con vano (city-484).
DOOR_OPENING = (1.00, 2.25)   # ancho, alto del vano en la pared
DOOR_LEAF = (.90, 2.10)       # hoja estándar de 0,90 × 2,10 m


def door():
    oak, steel = pbr.get("roble_natural"), pbr.get("acero_cepillado")
    width, height = DOOR_OPENING
    jamb, depth = .05, .14
    # Marco: jambas, cabezal (dintel) y topes de cierre.
    for side in (-1, 1):
        x = side * (width / 2 - jamb / 2)
        box("Jamba", (x, 0, height / 2), (jamb, depth, height), oak, .003)
        box("Tope de jamba", (side * (width / 2 - jamb - .006), .028, 1.06), (.012, .03, 2.12), oak, .002)
    head = height - (DOOR_LEAF[1] + .015)
    box("Cabezal del marco", (0, 0, height - head / 2), (width - 2 * jamb, depth, head), oak, .003)
    box("Tope de cabezal", (0, .028, DOOR_LEAF[1] + .011), (width - 2 * jamb, .03, .012), oak, .002)
    box("Umbral", (0, 0, .006), (width - 2 * jamb, depth + .02, .012), oak, .002)
    # Hoja de bastidor y tableros: largueros, travesaños y dos tableros rehundidos.
    lw, lh, t = DOOR_LEAF[0] - .006, DOOR_LEAF[1] - .015, .048
    hinge_x = -lw / 2
    hinge = pivot("Bisagra", (hinge_x, -.004, 0))
    z0 = .012
    stile = .12
    for side in (-1, 1):
        box("Larguero", (side * (lw / 2 - stile / 2), -.004, z0 + lh / 2), (stile, t, lh), oak, .003, hinge)
    rails = [("Travesaño inferior", .22, z0 + .11), ("Travesaño medio", .18, z0 + 1.0), ("Travesaño superior", .12, z0 + lh - .06)]
    for name, h, z in rails:
        box(name, (0, -.004, z), (lw - 2 * stile, t, h), oak, .003, hinge)
    panel_w = lw - 2 * stile + .02
    for z0p, z1p in ((z0 + .22, z0 + .91), (z0 + 1.09, z0 + lh - .12)):
        box("Tablero rehundido", (0, -.004, (z0p + z1p) / 2), (panel_w, .02, z1p - z0p + .02), oak, .009, hinge)
        for y in (-.004 - .0135, -.004 + .0135):
            box("Moldura de tablero", (0, y, (z0p + z1p) / 2), (panel_w - .03, .007, z1p - z0p - .03), oak, .0035, hinge)
    # Bisagras de libro: dos hojas y nudillo con pasador.
    for z in (.25, 1.05, 1.85):
        cylinder("Nudillo de bisagra", (hinge_x - .002, -.03, z), .0075, .1, steel, 16, parent=hinge)
        cylinder("Pasador", (hinge_x - .002, -.03, z + .053), .004, .008, steel, 12, parent=hinge)
        box("Ala de bisagra", (hinge_x + .012, -.03, z), (.026, .0025, .095), steel, .0008, hinge)
    # Manijas, rosetas y bocallave en ambas caras.
    handle_x, handle_z = lw / 2 - .065, 1.0
    for face in (-1, 1):
        y = -.004 + face * (t / 2 + .005)
        cylinder("Roseta", (handle_x, y, handle_z), .026, .01, steel, 32, (math.pi / 2, 0, 0), .002, parent=hinge)
        cylinder("Bocallave", (handle_x, y, handle_z - .085), .019, .008, steel, 32, (math.pi / 2, 0, 0), .0015, parent=hinge)
        cylinder("Cilindro de cerradura", (handle_x, y + face * .004, handle_z - .085), .0085, .004, steel, 20, (math.pi / 2, 0, 0), .0008, parent=hinge)
        y1 = y + face * .055
        tube_path("Manija", [(handle_x, y, handle_z), (handle_x, y1 - face * .012, handle_z),
                             (handle_x - .012, y1, handle_z), (handle_x - .13, y1, handle_z - .004)], .0095, steel, hinge)
    keyframes(hinge, "rotation_euler", [(1, (0, 0, 0)), (30, (0, 0, -math.radians(95))), (60, (0, 0, 0))], "Puerta_AbrirCerrar")


def window():
    frame, glass, rubber = pbr.get("acero_grafito"), pbr.get("vidrio"), pbr.get("caucho")
    w, h, d = 1.495, 1.25, .10
    # Marco perimetral de aluminio con rieles.
    for side in (-1, 1):
        box("Marco lateral", (side * (w / 2 - .0225), 0, h / 2), (.045, d, h), frame, .0025)
    box("Marco superior", (0, 0, h - .0225), (w - .09, d, .045), frame, .0025)
    box("Marco inferior", (0, 0, .0225), (w - .09, d, .045), frame, .0025)
    for y in (-.022, .022):
        box("Riel inferior", (0, y, .052), (w - .09, .006, .014), frame, .001)
        box("Guía superior", (0, y, h - .052), (w - .09, .006, .014), frame, .001)
    sash = pivot("Hoja corrediza", (0, 0, 0))
    sash_w, sash_h = (w - .09) / 2 + .03, h - .11
    for center, y, parent in ((-sash_w / 2 + .015, -.022, sash), (sash_w / 2 - .015, .022, None)):
        box("Vidrio", (center, y, h / 2), (sash_w - .08, .006, sash_h - .08), glass, 0, parent)
        for gy in (y - .005, y + .005):
            for dz in (-1, 1):
                box("Burlete", (center, gy, h / 2 + dz * (sash_h / 2 - .042)), (sash_w - .08, .004, .006), rubber, .001, parent)
            for dx in (-1, 1):
                box("Burlete", (center + dx * (sash_w / 2 - .042), gy, h / 2), (.006, .004, sash_h - .08), rubber, .001, parent)
        for dx in (-1, 1):
            box("Perfil de hoja vertical", (center + dx * (sash_w / 2 - .02), y, h / 2), (.04, .03, sash_h), frame, .002, parent)
        for dz in (-1, 1):
            box("Perfil de hoja horizontal", (center, y, h / 2 + dz * (sash_h / 2 - .02)), (sash_w - .08, .03, .04), frame, .002, parent)
    box("Tirador", (-.04, -.042, h / 2), (.02, .014, .16), frame, .004, sash)
    box("Cierre", (.04, .042, h / 2), (.016, .012, .05), pbr.get("acero_cepillado"), .002)
    keyframes(sash, "location", [(1, (0, 0, 0)), (30, (.62, 0, 0)), (60, (0, 0, 0))], "Ventana_AbrirCerrar")


def swing():
    paint, galv, rubber = pbr.get("esmalte_azul"), pbr.get("acero_galvanizado"), pbr.get("caucho")
    for x in (-1.20, 1.20):
        for sign in (-1, 1):
            foot, top = Vector((x, sign * .80, .02)), Vector((x, sign * .05, 2.20))
            rod("Pata de caño", foot, top, .038, paint, 24)
            box("Placa de anclaje", (x, sign * .80, .006), (.2, .2, .012), galv, .002)
            screw_heads("Bulón de anclaje", [(x + dx, sign * .80 + dy, .014) for dx in (-.07, .07) for dy in (-.07, .07)], "z", galv, .009)
        cylinder("Unión superior", (x, 0, 2.20), .055, .16, galv, 24, (0, math.pi / 2, 0), .004)
    rod("Travesaño", (-1.28, 0, 2.23), (1.28, 0, 2.23), .045, paint, 28)
    for center in (-.56, .56):
        hinge = pivot("Suspensión", (center, 0, 2.18))
        for x in (-.21, .21):
            cylinder("Grillete", (center + x, 0, 2.18), .012, .03, galv, 12, (0, math.pi / 2, 0), .002, parent=hinge)
            chain("Cadena", (center + x, 0, 2.165), (center + x, 0, .52), galv, parent=hinge)
            box("Gancho del asiento", (center + x, 0, .505), (.012, .012, .04), galv, .003, hinge)
        seat = cushion("Asiento de caucho", (center, 0, .47), (.46, .17, .035), rubber, .25, hinge, sag=.012)
        keyframes(hinge, "rotation_euler", [(1, (0, 0, 0)), (15, (.55, 0, 0)), (30, (0, 0, 0)), (45, (-.55, 0, 0)), (60, (0, 0, 0))], "Hamaca_Oscilar")


def floor_module():
    concrete, oak = pbr.get("hormigon"), pbr.get("roble_natural")
    box("Losa", (0, 0, -.138), (4, 4, .224), concrete, .004)
    rng = random.Random(481)
    width, gap = .20, .002
    for index in range(20):
        x = -2 + width / 2 + index * width
        y = -2.0
        while y < 1.999:
            length = min(rng.uniform(.9, 2.2), 2.0 - y)
            if 2.0 - y - length < .35:
                length = 2.0 - y
            box("Tabla de piso", (x, y + length / 2, -.013 + rng.uniform(-.0004, .0004)), (width - gap, length - gap, .022), oak, .0015)
            y += length


def wall(asset_id):
    plaster, oak = pbr.get("revoque"), pbr.get("roble_natural")
    if asset_id == 482:
        sections = [(0, 1.5, 4, 3)]
    else:
        width, bottom, top = (DOOR_OPENING[0], 0, DOOR_OPENING[1]) if asset_id == 484 else (1.50, .875, 2.125)
        side = (4 - width) / 2
        sections = [(-(width + side) / 2, 1.5, side, 3), ((width + side) / 2, 1.5, side, 3), (0, (3 + top) / 2, width, 3 - top)]
        if bottom:
            sections.append((0, bottom / 2, width, bottom))
    for x, z, w, h in sections:
        box("Paño de pared", (x, 0, z), (w, .25, h), plaster, .004)
        if z - h / 2 < .01:
            for y in (-1, 1):
                box("Zócalo", (x, y * .131, .05), (w, .012, .10), oak, .002)
                box("Moldura de zócalo", (x, y * .1335, .096), (w, .006, .012), oak, .0025)


def roof():
    concrete, plaster, galv = pbr.get("hormigon"), pbr.get("revoque"), pbr.get("acero_galvanizado")
    box("Losa de cubierta", (0, 0, .125), (4, 4, .25), concrete, .004)
    box("Terminación inferior", (0, 0, .006), (3.99, 3.99, .012), plaster, .002)
    for y in (-1, 1):
        box("Babeta de remate", (0, y * 1.96, .262), (4, .1, .006), galv, .001)
        box("Gotero", (0, y * 2.006, .23), (4, .006, .07), galv, .001)


def stairs():
    concrete, galv = pbr.get("hormigon"), pbr.get("acero_galvanizado")
    rise, run, steps, width = .18, .28, 14, 1.25
    for step in range(steps):
        height = (step + 1) * rise
        y = (step - 6.5) * run
        box("Peldaño", (0, y, height / 2), (width, run, height), concrete, .003)
        box("Nariz antideslizante", (0, y - run / 2 + .02, height - .002), (width - .1, .035, .006), galv, .001)
    # Baranda: parantes cada dos peldaños y pasamanos a 0,90 m sobre la línea de narices.
    x = width / 2 - .05
    rail = []
    for step in range(0, steps, 2):
        y = (step - 6.5) * run
        base = (step + 1) * rise
        rod("Parante", (x, y, base), (x, y, base + .90), .02, galv, 16)
        cylinder("Base de parante", (x, y, base + .004), .045, .008, galv, 24, bevel=.002)
        rail.append((x, y, base + .90))
    last = steps - 1
    rail.append((x, (last - 6.5) * run, (last + 1) * rise + .90))
    tube_path("Pasamanos", rail, .024, galv)


BUILDERS = {1: door, 17: window, 474: swing, 481: floor_module, 483: roof, 486: stairs}


def build(asset_id):
    if asset_id in (482, 484, 485):
        wall(asset_id)
    elif asset_id in BUILDERS:
        BUILDERS[asset_id]()
    else:
        raise ValueError(asset_id)
