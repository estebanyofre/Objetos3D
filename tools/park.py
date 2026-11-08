"""Lote PR-K (parque). Paso 26: PR-K1, portal, senderos, puentes, bancos, servicios y miradores (19 IDs).

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Reutiliza las primitivas de household.py, furniture.py y
neighborhood.py (barrido con ingletes, telas, toros, hojas en atlas y arbusto parametrizado).
"""
import math
import random

import bpy
import bmesh
from mathutils import Vector, Matrix

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, _mesh_obj, lathe, loft, prism_x, poly, cutter_box, cutter, cut, merge, finish, handle_bar, slots
from furniture import text_mesh, frame_rect
from neighborhood import (sweep, rect_section, extrude_y, torus, fabric, joined_cutter, leaf_cloud, branches, moved,
                          _soil, PITOSPORO)

M = pbr.get

DESCRIPTIONS = {
    401: "Portal de ingreso al parque con dos pilares de ladrillo con faroles, arco de herrería con volutas, cartel y portones abiertos.",
    404: "Módulo de sendero de grava de 3,00 × 1,50 m con bombeo, piedras sueltas, bordes de chapa y franjas de césped.",
    405: "Módulo de sendero de madera de 3,00 × 1,20 m con tablas sobre largueros, cantoneras y franjas de césped.",
    407: "Puente de jardín en arco de 3,20 m con largueros curvos, tablas, barandas con pasamanos curvo y estribos.",
    408: "Escalera paisajística de cinco escalones de durmientes con huellas de grava, estacas y taludes de césped.",
    409: "Baranda de soga de 4 m con tres postes de madera redondos, cáncamos y soga de cáñamo en catenaria.",
    410: "Banco de parque de 1,80 m con laterales de fundición, asiento y respaldo de listones de madera y bulones.",
    412: "Parrillero público de parque: caja de fuego de acero sobre poste, parrilla, brasas y losa de hormigón.",
    413: "Papelera de parque de listones de madera con aros de acero, techito, bolsa y poste.",
    414: "Contenedor de residuos orgánicos de 240 L marrón con tapa, ruedas, manija y leyenda.",
    415: "Fuente de agua potable de acero inoxidable con pileta, pico, pulsador, bebedero para perros y rejilla.",
    416: "Surtidor para rellenar botellas en columna de acero con nicho, pico, sensor, bandeja y contador.",
    417: "Módulo de baños públicos de 2,60 × 2,00 m con dos puertas, cartelería, rejillas, luz, losa y rampa con baranda.",
    418: "Cambiador de bebés público rebatible abierto, con cinturón, ganchos y pictograma, sobre muestra de pared azulejada.",
    419: "Pérgola botánica de cuatro arcos de acero con listones y una enredadera de hojas sobre canteros.",
    420: "Mirador paisajístico de madera elevado 0,90 m con barandas, escalera, banco y atril con panel interpretativo.",
    421: "Plataforma de observación de aves: pantalla de tablas con mirillas, repisa, alero, laterales y banco.",
    422: "Torre de avistamiento de madera de 6,6 m con tres tramos de escalera, descansos, plataforma con baranda y techo.",
    423: "Telescopio público binocular sobre pedestal con horquilla, oculares, visera, manijas y monedero.",
}


# --------------------------------------------------------------------------- portal y senderos

def park_gate():
    brick, iron = M("ladrillo_visto"), M("herreria_negra")
    for s in (-1, 1):
        x = s * 2.40
        box("Pilar", (x, 0, 1.50), (.60, .60, 3.00), brick, bevel=.004)
        box("Zócalo", (x, 0, .15), (.66, .66, .30), M("hormigon"), bevel=.006)
        prism_x("Remate", [(-.36, 0), (.36, 0), (.36, .06), (0, .16), (-.36, .06)], .72, M("hormigon"), x=x, bevel=.004).location.z = 3.0
        lathe("Base de farol", [(0, 0), (.08, 0), (.06, .10), (.04, .12), (0, .12)], iron, (x, 0, 3.16), segments=24)
        loft("Farol", [(x, 0, 3.28, .09, .09, 4), (x, 0, 3.55, .12, .12, 4)], M("vidrio"), count=24)
        for dx in (-1, 1):
            for dy in (-1, 1):
                rod("Montante de farol", (x + dx * .095, dy * .095, 3.28), (x + dx * .12, dy * .12, 3.55), .006, iron, 6)
        lathe("Sombrero de farol", [(0, 0), (.16, 0), (.06, .10), (.02, .16), (0, .17)], iron, (x, 0, 3.55), segments=4).rotation_euler.z = math.pi / 4
        cylinder("Lámpara", (x, 0, 3.40), .03, .10, M("difusor"), 16, bevel=0)
    # Arco de herrería con volutas y cartel.
    def arc(z0, rise, n=40):
        return [(-2.10 + 4.2 * k / n, 0, z0 + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]
    sweep("Arco superior", arc(2.80, .55), rect_section(.04, .03), iron, up=(0, 1, 0))
    sweep("Arco inferior", arc(2.62, .30), rect_section(.04, .03), iron, up=(0, 1, 0))
    scrolls = []
    for k in range(1, 12):
        x = -2.10 + 4.2 * k / 12
        z1 = 2.80 + .55 * math.sin(math.pi * k / 12)
        z0 = 2.62 + .30 * math.sin(math.pi * k / 12)
        if abs(x) < .85:
            continue
        scrolls.append(torus("Voluta", (x, 0, (z0 + z1) / 2), (z1 - z0) / 2 - .015, .008, iron, "+y", 24, 6))
    merge("Volutas", scrolls)
    box("Cartel", (0, -.035, 2.95), (1.70, .03, .36), iron, bevel=.004)
    text_mesh("Leyenda", "PARQUE MUNICIPAL", (0, -.056, 2.95), .13, M("chapa_prepintada"), depth=.008)
    # Portones abiertos (giran 70° hacia adentro).
    for s in (-1, 1):
        hinge = Vector((s * 2.08, .02, 0))
        parts = [box("Bastidor", (-s * 1.02, 0, z), (2.04, .04, .05), iron, bevel=.003) for z in (.15, 1.0, 1.90)]
        parts += [box("Montante", (-s * x, 0, 1.03), (.05, .04, 1.78), iron, bevel=.003) for x in (.025, 2.015)]
        for k in range(16):
            x = -s * (.12 + k * .118)
            parts.append(box("Barrote", (x, 0, 1.05), (.02, .02, 1.80), iron, bevel=.002))
            parts.append(lathe("Punta", [(0, 0), (.02, 0), (.0, .07)], iron, (x, 0, 1.95), segments=6))
        gate = merge("Portón", parts)
        bpy.context.view_layer.update()
        gate.matrix_world = Matrix.Translation(hinge) @ Matrix.Rotation(-s * math.radians(70), 4, "Z") @ gate.matrix_world
        for z in (.30, 1.75):
            cylinder("Pomela", (s * 2.10, .02, z), .018, .10, iron, 12, bevel=.002)


def _lawn(name, x0, x1, y0, y1, z=.04):
    """Franja de césped con canto redondeado."""
    return box(name, ((x0 + x1) / 2, (y0 + y1) / 2, z / 2), (x1 - x0, y1 - y0, z), M("cesped"), bevel=.008)


def gravel_path():
    L, W = 3.0, 1.5
    rng = random.Random(404)
    bm = bmesh.new()
    nx, ny = 60, 30
    grid = []
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            x, y = -L / 2 + L * i / nx, -W / 2 + W * j / ny
            z = .045 + .015 * (1 - (2 * y / W) ** 2) + rng.uniform(-.004, .004)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    surf = _mesh_obj("Grava", bm, M("grava"))
    mod = surf.modifiers.new("Espesor", "SOLIDIFY")
    mod.thickness, mod.offset = .04, -1
    for s in (-1, 1):
        box("Borde de chapa", (0, s * (W / 2 + .002), .04), (L, .004, .10), M("acero_grafito"), bevel=.001)
        for x in (-1.2, 0, 1.2):
            box("Estaca", (x, s * (W / 2 + .012), .02), (.02, .015, .12), M("acero_grafito"), bevel=.002)
        _lawn("Césped", -L / 2, L / 2, s * W / 2 if s > 0 else -W / 2 - .40, W / 2 + .40 if s > 0 else -W / 2, .05)
    stones = []
    for _ in range(260):
        x, y = rng.uniform(-L / 2, L / 2), rng.uniform(-W / 2 + .03, W / 2 - .03)
        z = .045 + .015 * (1 - (2 * y / W) ** 2) + .004
        st = sphere("Piedra", (x, y, z), rng.uniform(.006, .016), M("grava"), segments=6)
        st.scale = (1, rng.uniform(.6, 1), rng.uniform(.4, .7))
        st.rotation_euler.z = rng.uniform(0, 3)
        stones.append(st)
    merge("Piedras sueltas", stones)


def boardwalk():
    L, W = 3.0, 1.20
    wood = M("madera_exterior")
    for y in (-.45, 0, .45):
        box("Larguero", (0, y, .05), (L, .07, .10), wood, bevel=.003)
    rng = random.Random(405)
    boards = []
    n = int(L / .148)
    for k in range(n):
        x = -L / 2 + .074 + k * .148
        b = box("Tabla", (x, 0, .115), (.14, W, .03), wood, bevel=.003)
        b.rotation_euler.z = rng.uniform(-.004, .004)
        boards.append(b)
    merge("Tablas", boards)
    screws = [cylinder("Tornillo", (-L / 2 + .074 + k * .148 + dx, y, .1305), .0035, .002, M("acero_galvanizado"), 6, bevel=0)
              for k in range(n) for y in (-.45, 0, .45) for dx in (-.035, .035)]
    merge("Tornillos", screws)
    for s in (-1, 1):
        box("Cantonera", (0, s * (W / 2 + .02), .08), (L, .04, .10), wood, bevel=.003)
        _lawn("Césped", -L / 2, L / 2, s * (W / 2 + .04) if s > 0 else -W / 2 - .44, W / 2 + .44 if s > 0 else -W / 2 - .04, .05)


def garden_bridge():
    wood = M("madera_exterior")
    span, rise, Wd = 3.2, .40, 1.0
    def arc(z0, n=32, ext=0):
        return [(-span / 2 - ext + (span + 2 * ext) * k / n, 0, z0 + rise * math.sin(math.pi * (k / n))) for k in range(n + 1)]
    for s in (-1, 1):
        st = sweep("Larguero curvo", arc(.15), rect_section(.08, .22), wood, up=(0, 1, 0))
        st.location.y = s * (Wd / 2 - .04)
    boards = []
    for k in range(22):
        f = (k + .5) / 22
        x = -span / 2 + span * f
        z = .15 + rise * math.sin(math.pi * f) + .125
        b = box("Tabla", (x, 0, z), (.13, Wd + .06, .03), wood, bevel=.003)
        b.rotation_euler.y = -math.atan(rise * math.pi / span * math.cos(math.pi * f))
        boards.append(b)
    merge("Tablas", boards)
    posts = []
    for s in (-1, 1):
        y = s * (Wd / 2 + .02)
        for k in range(5):
            f = k / 4
            x = -span / 2 + .15 + (span - .30) * f
            zb = .15 + rise * math.sin(math.pi * (x + span / 2) / span)
            posts.append(box("Parante", (x, y, zb + .45), (.08, .08, .90), wood, bevel=.004))
            lathe("Remate", [(0, 0), (.045, 0), (.03, .03), (0, .05)], wood, (x, y, zb + .90), segments=4).rotation_euler.z = math.pi / 4
        hr = [(p[0], y, p[2] + .85) for p in arc(.15, 32)[2:-2]]
        tube_path("Pasamanos", hr, .035, wood, vertices=10, bend=0)
        tube_path("Travesaño", [(p[0], y, p[2] + .40) for p in arc(.15, 32)[2:-2]], .025, wood, vertices=8, bend=0)
    merge("Parantes", posts)
    for s in (-1, 1):
        box("Estribo", (s * (span / 2 + .10), 0, .10), (.40, Wd + .30, .20), M("hormigon"), bevel=.01)


def landscape_steps():
    wood = M("madera_exterior")
    W, rise, run, n = 1.40, .15, .40, 5
    for k in range(n):
        y = -1.0 + k * run
        z = k * rise
        box("Durmiente", (0, y - run / 2 + .06, z + rise / 2 + .0), (W, .12, rise + .02), wood, bevel=.006)
        box("Huella de grava", (0, y + .06, z + rise - .01), (W - .02, run - .12, .02), M("grava"), bevel=.004)
        box("Relleno", (0, y + .06, (z + rise) / 2 - .01), (W - .02, run - .12, z + rise - .02 if z + rise > .03 else .01), M("tierra"), bevel=0)
        for x in (-W / 2 + .12, W / 2 - .12):
            cylinder("Estaca", (x, y - run / 2 + .0, z + rise + .005), .012, .02, M("acero_grafito"), 8, bevel=.002)
    top = n * rise
    ylast = -1.0 + n * run - run / 2
    box("Descanso", (0, ylast + .30, top - .01), (W, .60, .02), M("grava"), bevel=.004)
    box("Relleno", (0, ylast + .30, (top - .02) / 2), (W, .60, top - .02), M("tierra"), bevel=0)
    for s in (-1, 1):
        x0 = s * W / 2
        x1 = s * (W / 2 + .60)
        ys = [-1.0 - run / 2 + .0, ylast + .60]
        verts = [(x0, ys[0], 0), (x1, ys[0], 0), (x1, ys[1], 0), (x0, ys[1], 0), (x0, ys[1], top + .03), (x1, ys[1], top + .03), (x0, ys[0], .05), (x1, ys[0], .05)]
        faces = [(0, 1, 2, 3), (6, 7, 5, 4), (0, 3, 4, 6), (1, 7, 5, 2), (0, 6, 7, 1), (3, 2, 5, 4)]
        bank = poly("Talud", verts, faces, M("tierra"), bevel=0)
        top_v = [(x0, ys[0], .05), (x1, ys[0], .05), (x1, ys[1], top + .03), (x0, ys[1], top + .03)]
        grass = poly("Césped del talud", [(v[0], v[1], v[2] + .002) for v in top_v] + [(v[0], v[1], v[2] + .03) for v in top_v],
                     [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M("cesped"), bevel=0)


def rope_barrier():
    wood = M("madera_exterior")
    xs = (-2.0, 0, 2.0)
    for x in xs:
        lathe("Poste", [(0, 0), (.06, 0), (.06, .86), (.045, .90), (0, .91)], wood, (x, 0, 0), segments=24)
        lathe("Cáncamo", [(.012, 0), (.022, 0), (.022, .006), (.012, .006)], M("acero_galvanizado"), (x, -.065, .80), "-y", 16, closed=True)
        torus("Ojal", (x, -.075, .80), .022, .005, M("acero_galvanizado"), "+y", 20, 6)
    ropes = []
    for a, b in zip(xs, xs[1:]):
        pts = [(a + (b - a) * k / 24, -.075, .78 - .16 * math.sin(math.pi * k / 24)) for k in range(25)]
        ropes.append(tube_path("Soga", pts, .016, M("soga"), vertices=12, bend=0))
    for x, s in ((-2.0, -1), (2.0, 1)):
        ropes.append(tube_path("Remate de soga", [(x, -.075, .78), (x + s * .03, -.08, .70), (x + s * .04, -.08, .58)], .016, M("soga"), vertices=12, bend=.03))
    merge("Sogas", ropes)


def park_bench():
    iron = M("herreria_negra")
    for s in (-1, 1):
        x = s * .80
        outline = [(-.30, 0), (-.24, 0), (-.20, .38), (.18, .38), (.22, 0), (.28, 0), (.24, .43), (.27, .85), (.22, .86), (.18, .45), (-.24, .45)]
        side = extrude_y("Lateral de fundición", outline, -.02, .02, iron, bevel=.004)
        side.rotation_euler.z = math.pi / 2
        side.location.x = x
        lathe("Regatón", [(0, 0), (.025, 0), (.025, .015), (0, .015)], M("caucho"), (x, -.27, 0))
        lathe("Regatón", [(0, 0), (.025, 0), (.025, .015), (0, .015)], M("caucho"), (x, .25, 0))
    slats, bolts = [], []
    for k in range(5):
        y = -.20 + k * .085
        slats.append(box("Listón de asiento", (0, y, .465), (1.80, .07, .035), M("roble_claro"), bevel=.004))
        for s in (-1, 1):
            bolts.append(cylinder("Bulón", (s * .80, y, .4835), .006, .003, M("acero_galvanizado"), 8, bevel=.001))
    for k in range(3):
        z = .55 + k * .11
        y = .21 + (z - .45) * .07
        b = box("Listón de respaldo", (0, y + .02, z), (1.80, .03, .085), M("roble_claro"), bevel=.004)
        b.rotation_euler.x = math.radians(-8)
        slats.append(b)
    merge("Listones", slats)
    merge("Bulones", bolts)


# --------------------------------------------------------------------------- servicios

def public_grill():
    box("Losa", (0, 0, .04), (1.10, 1.10, .08), M("hormigon"), bevel=.008)
    iron = M("pintura_equipo")
    box("Poste", (0, .05, .45), (.12, .12, .82), iron, bevel=.004)
    box("Platina", (0, .05, .865), (.30, .20, .012), iron, bevel=.002)
    body = box("Caja de fuego", (0, 0, .96), (.70, .45, .18), iron, bevel=.006)
    cut(body, cutter_box((0, 0, 1.02), (.66, .41, .2)))
    slots(body, [(x, -.226, .92) for x in (-.24, -.12, 0, .12, .24)], (.06, .02, .03))
    for s in (-1, 1):
        box("Manija", (s * .40, 0, 1.0), (.10, .025, .025), M("acero_galvanizado"), bevel=.006)
    merge("Parrilla", [rod("Hierro", (-.32, y, 1.04), (.32, y, 1.04), .005, M("acero_galvanizado"), 8) for y in [-.19 + k * .03 for k in range(13)]]
          + [rod("Marco", (-.32, -.19, 1.04), (-.32, .19, 1.04), .007, M("acero_galvanizado"), 8), rod("Marco", (.32, -.19, 1.04), (.32, .19, 1.04), .007, M("acero_galvanizado"), 8)])
    rng = random.Random(412)
    box("Ceniza", (0, 0, .885), (.64, .39, .01), M("ceniza"), bevel=.002)
    coal, hot = [], []
    for _ in range(70):
        r = .14 * math.sqrt(rng.random())
        t = rng.uniform(0, math.tau)
        c = sphere("Carbón", (r * math.cos(t) * 1.6, r * math.sin(t), .90 + (1 - r / .14) * .03 * rng.random()), rng.uniform(.012, .022), M("pintura_equipo"), segments=8)
        c.scale = (rng.uniform(.8, 1.3), rng.uniform(.6, 1.0), rng.uniform(.5, .8))
        (hot if rng.random() < .4 else coal).append(c)
    merge("Carbón", coal)
    for c in hot:
        c.data.materials[0] = M("brasas")
    merge("Brasas", hot)


def park_bin():
    iron = M("herreria_negra")
    box("Placa", (0, .30, .006), (.16, .16, .012), iron, bevel=.002)
    rod("Poste", (0, .30, 0), (0, .30, 1.05), .03, iron, 16)
    box("Brazo", (0, .25, .80), (.04, .10, .04), iron, bevel=.004)
    R, z0, z1 = .21, .32, .88
    slats = []
    for k in range(18):
        t = k * math.tau / 18
        b = box("Listón", (R * math.cos(t), R * math.sin(t), (z0 + z1) / 2), (.022, .065, z1 - z0), M("madera_exterior"), bevel=.003)
        b.rotation_euler.z = t
        slats.append(b)
    merge("Listones", slats)
    for z in (z0 + .04, z1 - .04):
        torus("Aro", (0, 0, z), R + .014, .008, iron, "+z", 48, 6)
    lathe("Fondo", [(0, 0), (R, 0), (R, .01), (0, .01)], iron, (0, 0, z0), segments=36)
    lathe("Techito", [(.12, 0), (R + .04, 0), (R + .03, .02), (.14, .10), (.12, .10)], iron, (0, 0, z1 + .02), segments=48, closed=True)
    for k in range(4):
        t = k * math.tau / 4 + math.pi / 4
        rod("Soporte de techito", (R * math.cos(t), R * math.sin(t), z1), (R * math.cos(t), R * math.sin(t), z1 + .03), .006, iron, 6)
    bag = lathe("Bolsa", [(0, z0 + .012), (R - .02, z0 + .012), (R - .015, z1 - .02), (R + .01, z1 - .01), (R + .012, z1 - .04)], M("bolsa_residuos"), segments=36)


def organic_bin():
    brown = M("plastico_marron")
    loft("Cuerpo", [(0, 0, .06, .28, .33, 6), (0, 0, .95, .31, .37, 6), (0, 0, .98, .33, .39, 6)], brown, count=48)
    lathe("Rueda", [(0, 0), (.10, 0), (.10, .05), (0, .05)], M("caucho"), (-.31, .37, .10), "+x", 32)
    lathe("Rueda", [(0, 0), (.10, 0), (.10, .05), (0, .05)], M("caucho"), (.26, .37, .10), "+x", 32)
    rod("Eje", (-.33, .37, .10), (.33, .37, .10), .012, M("acero_galvanizado"), 12)
    box("Soporte del eje", (0, .345, .13), (.50, .06, .08), brown, bevel=.01)
    loft("Tapa", [(0, -.01, .98, .35, .41, 6), (0, -.01, 1.02, .34, .40, 6), (0, -.01, 1.04, .31, .37, 6)], brown, count=48)
    handle_bar("Manija", (-.20, .42, .98), (.20, .42, .98), .05, .014, brown, axis="+y")
    box("Asidero de tapa", (0, -.42, 1.01), (.20, .04, .03), brown, bevel=.008)
    for x in (-.22, .22):
        box("Pie delantero", (x, -.26, .03), (.06, .06, .06), brown, bevel=.01)
    lean = math.atan(.04 / .89)
    text_mesh("Leyenda", "ORGÁNICOS", (0, -.366, .74), .06, M("plastico_blanco_liso"), rotation=(math.pi / 2 + lean, 0, 0), depth=.002)
    text_mesh("Detalle", "RESTOS DE COMIDA\nY DE JARDÍN", (0, -.361, .60), .028, M("plastico_blanco_liso"), rotation=(math.pi / 2 + lean, 0, 0), depth=.0015)
    text_mesh("Número", "240 L", (0, -.345, .25), .04, brown, rotation=(math.pi / 2 + lean, 0, 0), depth=.003)


def drinking_fountain():
    inox = M("inox_electro")
    box("Losa", (0, 0, .04), (.90, .90, .08), M("hormigon"), bevel=.008)
    box("Rejilla", (0, 0, .081), (.40, .40, .006), M("fundicion"), bevel=.001)
    lathe("Columna", [(0, .08), (.13, .08), (.13, .12), (.11, .16), (.11, .78), (.14, .84), (0, .84)], inox, segments=48)
    lathe("Pileta", [(0, .84), (.10, .84), (.20, .88), (.22, .92), (.21, .925), (.19, .895), (.06, .875), (0, .875)], inox, segments=48)
    lathe("Sopapa", [(0, 0), (.025, 0), (.025, .003), (0, .003)], M("cromo"), (0, 0, .876), segments=24)
    tube_path("Pico", [(.04, .06, .875), (.04, .06, .93), (.02, .03, .97), (.0, -.01, .96)], .009, M("cromo"), vertices=12, bend=.02)
    lathe("Pulsador", [(0, 0), (.025, 0), (.025, .015), (.02, .02), (0, .02)], M("cromo"), (0, -.11, .62), "-y", 24)
    lathe("Aro del pulsador", [(.026, 0), (.035, 0), (.035, .006), (.026, .006)], inox, (0, -.105, .62), "-y", 24, closed=True)
    lathe("Bebedero para perros", [(0, .08), (.10, .08), (.14, .14), (.13, .145), (.09, .095), (0, .095)], inox, (.30, -.22, 0), segments=40)
    tube_path("Canilla para perros", [(.11, -.03, .30), (.22, -.12, .30), (.28, -.20, .24)], .007, M("cromo"), vertices=10, bend=.03)
    text_mesh("Leyenda", "AGUA POTABLE", (0, -.112, .45), .025, M("plastico_negro"), depth=.001)


def bottle_filler():
    body_mat = M("acero_grafito")
    box("Placa", (0, 0, .01), (.50, .40, .02), M("acero_galvanizado"), bevel=.003)
    body = box("Columna", (0, 0, .62), (.40, .30, 1.20), body_mat, bevel=.012)
    cut(body, cutter_box((0, -.10, 1.00), (.30, .22, .30)))
    box("Fondo del nicho", (0, -.0, 1.00), (.30, .01, .30), M("inox_electro"), bevel=0)
    box("Bandeja", (0, -.10, .86), (.30, .20, .02), M("inox_electro"), bevel=.003)
    slots(bpy.context.scene.objects["Bandeja"], [(-.11 + k * .022, -.10, .86) for k in range(11)], (.008, .16, .05))
    lathe("Pico", [(0, 0), (.015, 0), (.012, .04), (0, .04)], M("cromo"), (0, -.08, 1.14), "-z", 16)
    box("Sensor", (.09, -.006, 1.12), (.04, .004, .03), M("vidrio_negro"), bevel=.002)
    box("Display", (0, -.152, .74), (.14, .004, .05), M("vidrio_negro"), bevel=.002)
    text_mesh("Contador", "001.234", (0, -.155, .745), .022, M("led_verde"), depth=.001)
    text_mesh("Rótulo", "BOTELLAS LLENADAS", (0, -.153, .705), .012, M("plastico_blanco_liso"), depth=.0008)
    text_mesh("Leyenda", "RELLENÁ TU BOTELLA", (0, -.152, 1.21), .022, M("plastico_blanco_liso"), depth=.001)


def toilet_block():
    W, D, H = 2.60, 2.00, 2.55
    box("Platea", (0, 0, .075), (W + .30, D + .30, .15), M("hormigon"), bevel=.008)
    walls = box("Módulo", (0, 0, .15 + H / 2), (W, D, H), M("chapa_prepintada"), bevel=.01)
    for x in (-.65, .65):
        cut(walls, cutter_box((x, -D / 2, .15 + 1.04), (.92, .2, 2.08)))
    box("Tabique", (0, 0, .15 + H / 2), (.06, D - .02, H - .02), M("chapa_prepintada"), bevel=.004)
    merge("Paneles", [box("Junta", (x, -D / 2 - .002, .15 + H / 2), (.006, .004, H - .02), M("acero_grafito"), bevel=0) for x in (-1.25, -1.15, -.15, .15, 1.15, 1.25)])
    for x in (-.65, .65):
        frame_rect("Marco", x - .46, x + .46, .15, .15 + 2.08, -D / 2 - .01, .04, M("acero_grafito"), depth=.04)
        box("Puerta", (x, -D / 2 + .01, .15 + 1.03), (.86, .04, 2.02), M("esmalte_azul") if x < 0 else M("esmalte_azul"), bevel=.006)
        handle_bar("Manija", (x + .30, -D / 2 - .01, 1.10), (x + .30, -D / 2 - .01, 1.25), .04, .011, M("acero_cepillado"))
        box("Indicador", (x + .30, -D / 2 - .012, 1.40), (.06, .006, .03), M("esmalte_rojo_liso"), bevel=.002)
        box("Rejilla de puerta", (x, -D / 2 - .012, .35), (.50, .006, .16), M("acero_grafito"), bevel=.002)
        merge("Lamas", [box("Lama", (x, -D / 2 - .016, .29 + k * .025), (.48, .004, .012), M("acero_grafito"), bevel=0) for k in range(5)])
    # Pictogramas: persona y silla de ruedas en placas.
    for x, kind in ((-.65, "persona"), (.65, "accesible")):
        box("Placa", (x, -D / 2 - .03, 1.85), (.22, .006, .22), M("plastico_blanco_liso"), bevel=.004)
        if kind == "persona":
            y = -D / 2 - .035
            parts = [cylinder("Cabeza", (x, y, 1.935), .016, .004, M("plastico_negro"), 20, AXES["-y"], bevel=0),
                     box("Torso", (x, y, 1.875), (.040, .004, .065), M("plastico_negro"), bevel=.004)]
            for s in (-1, 1):
                arm = box("Brazo", (x + s * .03, y, 1.87), (.011, .004, .06), M("plastico_negro"), bevel=.003)
                arm.rotation_euler.y = s * math.radians(12)
                parts += [arm, box("Pierna", (x + s * .011, y, 1.805), (.015, .004, .08), M("plastico_negro"), bevel=.003)]
            merge("Pictograma", parts)
        else:
            torus("Rueda", (x - .01, -D / 2 - .035, 1.82), .045, .006, M("esmalte_azul"), "+y", 32, 6)
            cylinder("Cabeza", (x + .0, -D / 2 - .035, 1.935), .015, .004, M("esmalte_azul"), 20, AXES["-y"], bevel=0)
            box("Torso", (x - .005, -D / 2 - .035, 1.885), (.014, .004, .065), M("esmalte_azul"), bevel=0)
    text_mesh("Leyenda", "BAÑOS PÚBLICOS", (0, -D / 2 - .03, 2.45), .10, M("esmalte_azul"), depth=.004)
    box("Losa", (0, 0, .15 + H + .06), (W + .40, D + .40, .12), M("hormigon"), bevel=.006)
    for s in (-1, 1):
        g = box("Rejilla de ventilación", (s * (W / 2 + .005), 0, 2.30), (.01, .40, .20), M("acero_grafito"), bevel=.002)
    cylinder("Aplique", (0, -D / 2 - .06, 2.30), .08, .05, M("difusor"), 24, AXES["-y"], bevel=.006)
    # Rampa con baranda para el baño accesible.
    ramp = poly("Rampa", [(.20, -D / 2 - .15, 0), (1.10, -D / 2 - .15, 0), (1.10, -D / 2 - 1.65, 0), (.20, -D / 2 - 1.65, 0),
                          (.20, -D / 2 - .15, .15), (1.10, -D / 2 - .15, .15)], [(0, 1, 2, 3), (4, 5, 1, 0), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)], M("hormigon"), bevel=0)
    for x in (1.14,):
        tube_path("Baranda", [(x, -D / 2 - 1.65, 0), (x, -D / 2 - 1.65, .90), (x, -D / 2 - .15, 1.05), (x, -D / 2 - .15, .15)], .02, M("acero_cepillado"), vertices=12, bend=.06)
        rod("Parante", (x, -D / 2 - .90, .08), (x, -D / 2 - .90, .98), .02, M("acero_cepillado"), 12)


def baby_changer():
    box("Muestra de pared", (0, .05, .75), (1.0, .10, 1.50), M("azulejo_blanco"), bevel=.004)
    white = M("plastico_blanco_liso")
    box("Carcasa", (0, -.04, .95), (.86, .08, .56), white, bevel=.015)
    for s in (-1, 1):
        box("Bisagra", (s * .36, -.09, .70), (.08, .03, .04), M("acero_grafito"), bevel=.006)
    tray = loft("Bandeja", [(0, -.34, .70, .42, .25, 6), (0, -.34, .76, .42, .25, 6)], white, count=48)
    cut(tray, cutter(loft("Cortador", [(0, -.34, .73, .37, .20, 6), (0, -.34, .80, .37, .20, 6)], None, count=48)))
    loft("Colchoneta", [(0, -.34, .73, .37, .20, 6), (0, -.34, .75, .36, .19, 6)], M("vinilo_turquesa"), count=48)
    for s in (-1, 1):
        rod("Brazo de seguridad", (s * .40, -.12, .74), (s * .40, -.22, .95), .006, M("acero_grafito"), 8)
    fabric("Cinturón", 12, 1, lambda u, v: Vector((-.20 + .40 * u, -.34 + .018 * (v - .5) * 2, .755 + .03 * math.sin(math.pi * u))), M("plastico_negro"), .002)
    for x in (-.30, .30):
        tube_path("Gancho", [(x, -.08, 1.12), (x, -.12, 1.12), (x, -.12, 1.08), (x, -.10, 1.06)], .005, M("acero_grafito"), vertices=8, bend=.01)
    box("Pictograma", (0, -.081, 1.05), (.12, .002, .12), M("esmalte_azul"), bevel=.003)
    cylinder("Cabeza", (-.03, -.083, 1.06), .012, .002, M("plastico_blanco_liso"), 16, AXES["-y"], bevel=0)
    box("Bebé", (.01, -.083, 1.06), (.05, .002, .02), M("plastico_blanco_liso"), bevel=0)
    box("Mesa", (0, -.083, 1.035), (.09, .002, .008), M("plastico_blanco_liso"), bevel=0)
    text_mesh("Instrucción", "CARGA MÁX. 15 kg", (0, -.0815, .89), .018, M("plastico_negro"), depth=.001)


def botanic_pergola():
    iron = M("herreria_negra")
    arches = [-1.2, -.4, .4, 1.2]
    pts = lambda y: [(-1.0, y, 0)] + [(-1.0 * math.cos(math.pi * k / 16), y, 1.70 + .90 * math.sin(math.pi * k / 16)) for k in range(17)] + [(1.0, y, 0)]
    for y in arches:
        sweep("Arco", pts(y), rect_section(.05, .05), iron, up=(0, 1, 0))
        for s in (-1, 1):
            box("Placa", (s * 1.0, y, .005), (.14, .14, .01), iron, bevel=.002)
    merge("Listones", [rod("Listón", (-1.0 * math.cos(math.pi * k / 8), -1.30, 1.70 + .90 * math.sin(math.pi * k / 8)),
                           (-1.0 * math.cos(math.pi * k / 8), 1.30, 1.70 + .90 * math.sin(math.pi * k / 8)), .012, iron, 8) for k in range(9)]
          + [rod("Listón", (s * 1.0, -1.30, z), (s * 1.0, 1.30, z), .012, iron, 8) for s in (-1, 1) for z in (.6, 1.2)])
    for s in (-1, 1):
        box("Cantero", (s * 1.0, 0, .10), (.40, 2.80, .20), M("ladrillo_visto"), bevel=.004)
        box("Tierra", (s * 1.0, 0, .19), (.32, 2.72, .04), M("tierra"), bevel=.004)
    # Enredadera: tallos que suben por los arcos y hojas en mechones, más tupidas arriba.
    rng = random.Random(419)
    segs, leaves = [], []
    for y in arches:
        path = [Vector(p) for p in pts(y)][1:-1]
        for side in (0, 1):
            stem = [Vector((p.x, y + (.04 if side else -.04), p.z)) for p in (path if side == 0 else list(reversed(path)))]
            stem = [p for p in stem if p.z > .25 or True]
            start = Vector((stem[0].x, stem[0].y, .21))
            seq = [start] + stem[:12]
            for a, b in zip(seq, seq[1:]):
                segs.append((a, b, .012, .010))
            for a, b in zip(seq, seq[1:]):
                for _ in range(int(70 + 110 * min(1, b.z / 2.2))):
                    p = a.lerp(b, rng.random()) + Vector((rng.gauss(0, .07), rng.gauss(0, .10), rng.gauss(0, .07)))
                    out = Vector((p.x, 0, p.z - 1.70)).normalized() if p.z > 1.70 else Vector((math.copysign(1, p.x), 0, .2)).normalized()
                    d = (out * .5 + Vector((rng.gauss(0, .5), rng.gauss(0, .5), rng.gauss(0, .5) - .2))).normalized()
                    nrm = (out + Vector((rng.gauss(0, .4), rng.gauss(0, .4), rng.gauss(0, .4)))).normalized()
                    nrm = (nrm - d * nrm.dot(d)).normalized()
                    leaves.append((p, d, nrm, rng.uniform(.055, .08), rng.randrange(len(PITOSPORO))))
    # Guías entre arcos por arriba.
    for k in range(4, 13):
        t = math.pi * k / 16
        for y0, y1 in zip(arches, arches[1:]):
            p0 = Vector((-1.0 * math.cos(t), y0, 1.70 + .90 * math.sin(t)))
            p1 = Vector((-1.0 * math.cos(t), y1, 1.70 + .90 * math.sin(t)))
            for _ in range(150):
                p = p0.lerp(p1, rng.random()) + Vector((rng.gauss(0, .06), rng.gauss(0, .04), rng.gauss(0, .05)))
                out = Vector((p.x, 0, p.z - 1.70)).normalized()
                d = (Vector((0, rng.choice((-1, 1)), 0)) * .4 + Vector((rng.gauss(0, .5), rng.gauss(0, .3), rng.gauss(0, .5) - .3))).normalized()
                nrm = (out + Vector((rng.gauss(0, .4), rng.gauss(0, .4), rng.gauss(0, .4)))).normalized()
                nrm = (nrm - d * nrm.dot(d)).normalized()
                leaves.append((p, d, nrm, rng.uniform(.055, .08), rng.randrange(len(PITOSPORO))))
    branches("Tallos", segs, M("corteza"), sides=6)
    leaf_cloud("Hojas", leaves, PITOSPORO, M("hoja_pitosporo"))


# --------------------------------------------------------------------------- miradores

def _railing(points, z0, height, wood, mat_post=None, every=1.0):
    """Baranda de madera sobre una polilínea a cota z0: parantes, pasamanos y travesaños."""
    parts = []
    pts = [Vector(p) for p in points]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round((b - a).length / every))
        for k in range(n + 1):
            p = a.lerp(b, k / n)
            parts.append(box("Parante", (p.x, p.y, z0 + height / 2), (.08, .08, height), mat_post or wood, bevel=.004))
        d = (b - a)
        for h, size in ((height - .03, (.10, .05)), (height * .5, (.07, .035)), (.12, (.07, .035))):
            r = box("Baranda", ((a.x + b.x) / 2, (a.y + b.y) / 2, z0 + h), (d.length + .08, size[0], size[1]), wood, bevel=.004)
            r.rotation_euler.z = math.atan2(d.y, d.x)
            parts.append(r)
    return merge("Baranda", parts)


def viewpoint():
    wood = M("madera_exterior")
    L, W, H = 3.0, 2.5, .90
    for x in (-1.4, 0, 1.4):
        for y in (-1.15, 1.15):
            box("Pilote", (x, y, H / 2), (.12, .12, H), wood, bevel=.004)
            box("Dado", (x, y, .05), (.26, .26, .10), M("hormigon"), bevel=.008)
    for y in (-1.15, 1.15):
        box("Viga", (0, y, H - .10), (L, .08, .20), wood, bevel=.004)
    boards = [box("Tabla", (-L / 2 + .074 + k * .148, 0, H + .015), (.14, W, .03), wood, bevel=.003) for k in range(int(L / .148))]
    merge("Entablonado", boards)
    _railing([(-L / 2, .40), (-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2 + .9, W / 2)], H + .03, .95, wood)
    # Escalera de acceso por el lado −X/+Y.
    for k in range(5):
        z = (k + 1) * H / 6
        box("Escalón", (-L / 2 - .15 - (4 - k) * .28, .85, z - .02), (.28, .80, .04), wood, bevel=.003)
    for y in (.45, 1.25):
        st = box("Zanca", (-L / 2 - .70, y, H / 2), (1.70, .05, .20), wood, bevel=.003)
        st.rotation_euler.y = -math.atan(H / 1.55)
    box("Banco", (0, .90, H + .45), (1.60, .40, .05), wood, bevel=.004)
    for x in (-.70, .70):
        box("Pata de banco", (x, .90, H + .22), (.06, .36, .44), wood, bevel=.003)
    # Atril con panel interpretativo.
    box("Pie del atril", (.9, -.85, H + .45), (.08, .08, .90), wood, bevel=.004)
    panel = box("Panel", (.9, -.95, H + .98), (.70, .04, .45), wood, bevel=.004)
    panel.rotation_euler.x = math.radians(35)
    lam = box("Lámina", (.9, -.977, H + 1.0), (.62, .004, .37), M("senales_info"), bevel=0)
    lam.rotation_euler.x = math.radians(35)
    text_mesh("Título", "MIRADOR DEL LAGO", (.9, -.985, H + 1.11), .035, M("plastico_negro"), rotation=(math.radians(90 + 35), 0, 0), depth=.001)


def bird_hide():
    wood = M("madera_exterior")
    L, H = 3.0, 2.20
    wall = merge("Pantalla", [box("Tabla", (-L / 2 + .07 + k * .145, 0, H / 2), (.14, .04, H), wood, bevel=.003) for k in range(int(L / .145))])
    cut(wall, joined_cutter([cutter_box((x, 0, z), (.50, .2, .12)) for x in (-.9, 0, .9) for z in (1.22,)] +
                            [cutter_box((x, 0, 1.52), (.40, .2, .10)) for x in (-.45, .45)]))
    for x in (-L / 2, L / 2):
        box("Poste", (x, .05, H / 2 + .05), (.10, .10, H + .10), wood, bevel=.004)
        wing = merge("Ala lateral", [box("Tabla", (x + math.copysign(.03, x), .08 + k * .145, H / 2), (.04, .14, H), wood, bevel=.003) for k in range(6)])
    box("Repisa", (0, .14, 1.13), (L - .10, .22, .04), wood, bevel=.004)
    box("Alero", (0, .35, H + .10), (L + .30, 1.00, .04), wood, bevel=.004).rotation_euler.x = math.radians(-6)
    box("Banco", (0, .55, .45), (L - .40, .35, .05), wood, bevel=.004)
    for x in (-1.1, 0, 1.1):
        box("Pata", (x, .55, .22), (.06, .30, .44), wood, bevel=.003)
    box("Cartel", (0, -.03, 1.80), (.60, .02, .16), M("chapa_prepintada"), bevel=.003)
    text_mesh("Leyenda", "SILENCIO · AVES", (0, -.042, 1.80), .05, M("lona_verde"), depth=.002)


def watch_tower():
    wood = M("madera_exterior")
    S, top = 2.40, 4.50
    for x in (-S / 2, S / 2):
        for y in (-S / 2, S / 2):
            box("Poste", (x, y, 3.0), (.16, .16, 6.0), wood, bevel=.004)
            box("Dado", (x, y, .06), (.34, .34, .12), M("hormigon"), bevel=.008)
    braces = []
    for z0, z1 in ((.3, 2.2), (2.3, 4.3)):
        for s in (-1, 1):
            braces.append(rod("Cruz", (-S / 2, s * S / 2, z0), (S / 2, s * S / 2, z1), .035, wood, 4))
            braces.append(rod("Cruz", (s * S / 2, -S / 2, z0), (s * S / 2, S / 2, z1), .035, wood, 4))
    merge("Arriostramiento", braces)
    # Tres tramos de escalera alternados con descansos.
    for k, (z0, y, d) in enumerate(((0.0, -.55, 1), (1.5, .55, -1), (3.0, -.55, 1))):
        x0, x1 = -d * .95, d * .95
        for s in (-1, 1):
            st = rod("Zanca", (x0, y + s * .32, z0 + .05), (x1, y + s * .32, z0 + 1.50), .04, wood, 4)
        for i in range(9):
            f = (i + 1) / 10
            box("Peldaño", (x0 + (x1 - x0) * f, y, z0 + 1.5 * f), (.24, .62, .035), wood, bevel=.003)
        if k < 2:
            box("Descanso", (x1 + d * .10, 0, z0 + 1.5), (.30, S - .1, .05), wood, bevel=.003)
        yh = y - .36 * (1 if y < 0 else -1)
        rod("Pasamanos", (x0, yh, z0 + .95), (x1, yh, z0 + 2.40), .025, wood, 8)
        # Parantes que llevan el pasamanos hasta la zanca (la revisión humana marcó el pasamanos flotando).
        for f in (.12, .45, .78):
            x = x0 + (x1 - x0) * f
            rod("Parante del pasamanos", (x, yh, z0 + .05 + 1.45 * f), (x, yh, z0 + .97 + 1.45 * f), .022, wood, 6)
    # Plataforma con hueco para la escalera.
    boards = []
    for k in range(17):
        y = -S / 2 + .07 + k * .14
        if y < -.15:
            boards.append(box("Tabla", (-.60, y, top + .02), (S * .5 - .1, .135, .04), wood, bevel=.003))
        else:
            boards.append(box("Tabla", (0, y, top + .02), (S + .30, .135, .04), wood, bevel=.003))
    boards.append(box("Tabla de llegada", (1.16, -.70, top + .02), (.42, .80, .04), wood, bevel=.003))
    merge("Piso de la plataforma", boards)
    _railing([(-S / 2 - .15, -S / 2 - .15), (S / 2 + .15, -S / 2 - .15), (S / 2 + .15, S / 2 + .15), (-S / 2 - .15, S / 2 + .15), (-S / 2 - .15, -S / 2 - .15)], top + .04, 1.0, wood, every=.8)
    roof = loft("Techo", [(0, 0, 6.0, 2.30, 2.30, 30), (0, 0, 6.06, 2.30, 2.30, 30), (0, 0, 6.80, .06, .06, 30)], M("asfalto"), count=4)
    roof.rotation_euler.z = math.pi / 4
    box("Viga perimetral", (0, 0, 5.95), (S + .16, S + .16, .12), wood, bevel=.004)
    cut(bpy.context.scene.objects["Viga perimetral"], cutter_box((0, 0, 5.95), (S - .16, S - .16, .3)))


def public_telescope():
    body = M("acero_grafito")
    box("Placa", (0, 0, .01), (.40, .40, .02), M("acero_galvanizado"), bevel=.003)
    lathe("Pedestal", [(0, .02), (.12, .02), (.09, .10), (.06, .14), (.06, 1.02), (0, 1.02)], body, segments=40)
    lathe("Rótula", [(0, 0), (.09, 0), (.09, .05), (0, .06)], body, (0, 0, 1.02), segments=40)
    # Horquilla unida a la rótula por un travesaño, con pernos que entran al cuerpo (antes las ramas flotaban).
    box("Travesaño de la horquilla", (0, 0, 1.095), (.40, .10, .03), body, bevel=.008)
    for s in (-1, 1):
        box("Horquilla", (s * .175, 0, 1.19), (.03, .10, .22), body, bevel=.008)
        rod("Perno", (s * .19, 0, 1.25), (s * .15, 0, 1.25), .018, M("acero_cepillado"), 16)
    loft("Cuerpo", [(0, 0, -.11, .16, .12, 4), (0, 0, .11, .16, .12, 4)], body, count=48).rotation_euler.x = math.pi / 2
    head = bpy.context.scene.objects["Cuerpo"]
    head.location = (0, 0, 1.25)
    for x in (-.075, .075):
        lathe("Objetivo", [(0, 0), (.065, 0), (.065, .10), (.055, .10)], body, (x, -.11, 1.25), "-y", 40, closed=True)
        lathe("Lente", [(0, 0), (.056, 0), (.054, .004), (0, .006)], M("vidrio"), (x, -.205, 1.25), "-y", 40)
        lathe("Ocular", [(0, 0), (.03, 0), (.035, .05), (.03, .06), (0, .06)], M("caucho"), (x, .11, 1.27), "+y", 24)
    box("Visera", (0, .15, 1.33), (.30, .08, .02), M("caucho"), bevel=.006)
    for s in (-1, 1):
        rod("Manija", (s * .16, .05, 1.20), (s * .26, .05, 1.20), .015, M("acero_cepillado"), 16)
        lathe("Puño", [(0, 0), (.022, 0), (.022, .10), (0, .10)], M("caucho"), (s * .26, .05, 1.20), "+x" if s > 0 else "-x", 16)
    box("Monedero", (0, -.07, .92), (.14, .06, .16), M("inox_electro"), bevel=.008)
    box("Ranura", (0, -.101, .97), (.03, .004, .006), M("plastico_negro"), bevel=0)
    text_mesh("Leyenda", "MIRÁ GRATIS", (0, -.102, .90), .015, M("plastico_negro"), depth=.001)


BUILDERS = {
    401: park_gate, 404: gravel_path, 405: boardwalk, 407: garden_bridge, 408: landscape_steps, 409: rope_barrier,
    410: park_bench, 412: public_grill, 413: park_bin, 414: organic_bin, 415: drinking_fountain, 416: bottle_filler,
    417: toilet_block, 418: baby_changer, 419: botanic_pergola, 420: viewpoint, 421: bird_hide, 422: watch_tower,
    423: public_telescope,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
