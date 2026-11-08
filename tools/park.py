"""Lote PR-K (parque). Paso 26: PR-K1, portal, senderos, puentes, bancos, servicios y miradores (19 IDs).
Paso 29: PR-K2, arte, jardín, agua, fauna y casetas (21 IDs).
Paso 30: PR-K3, herramientas, riego, iluminación, gimnasio y juegos (27 IDs).

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Reutiliza las primitivas de household.py, furniture.py y
neighborhood.py (barrido con ingletes, telas, toros, hojas en atlas y arbusto parametrizado).
"""
import math
import random

import bpy
import bmesh
from mathutils import Vector, Matrix, noise

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, _mesh_obj, lathe, loft, prism_x, poly, cutter_box, cutter, cut, merge, finish, handle_bar, slots, knob
from furniture import text_mesh, frame_rect
from neighborhood import (sweep, rect_section, extrude_y, torus, fabric, joined_cutter, leaf_cloud, branches, moved,
                          _soil, shrub, PITOSPORO, LIGUSTRINA)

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
    # PR-K2 (paso 29).
    426: "Escultura abstracta de dos cintas de acero inoxidable sobre basamento de hormigón, con placa de bronce.",
    427: "Reloj solar con cuadrante de bronce, líneas y números horarios, gnomon a la latitud de Buenos Aires y pedestal de travertino.",
    428: "Jardín vertical de 2 × 2 m con bolsillos de fieltro, unas 4400 hojas, riego por goteo y canaleta, sobre muestra de muro.",
    429: "Macizo de flores circular de 2 m con borde de ladrillos inclinados, tierra, flores fotoescaneadas y un pitosporo central.",
    430: "Rosaleda de 3 × 1,2 m con borde de madera, cuatro rosales con flores, plaquitas con variedades y cartel.",
    431: "Estanque ornamental de 2,9 × 1,8 m con borde de rocas, agua, nenúfares con flor y juncos.",
    432: "Nenúfar con hojas flotantes y flor blanca rosada sobre un espejo de agua.",
    433: "Fuente de chorros de piso de 3 × 3 m en granito con nueve boquillas, chorros de agua y rejilla perimetral.",
    434: "Cascada artificial de rocas de 1,6 m con lámina de agua, pileta, espuma y rocas de borde.",
    435: "Tramo de arroyo artificial de 4 m con lecho de grava, agua, márgenes de césped, rocas y piedras de paso.",
    436: "Puente de piedra de arco rebajado de 3 m de luz con dovelas, pretiles con albardilla y calzada de grava.",
    440: "Nido artificial de madera con orificio, percha y techo inclinado, sobre poste.",
    441: "Hotel de insectos con cañas de bambú, troncos perforados, piñas, ladrillos huecos, paja, ramitas y malla.",
    442: "Colmena didáctica Langstroth con cámaras de cría, alza, techo de chapa, base y cartel de advertencia.",
    443: "Comedero para aves colgante con depósito transparente de semillas, bandeja y techo, en poste con brazo.",
    444: "Bebedero para aves de terracota con agua y piedra, sobre trípode de hierro.",
    445: "Piletón de baño para pájaros de hormigón con pedestal y agua.",
    446: "Caseta de guardaparques de madera de 3 × 2,5 m con puerta, ventanas, galería con banco, techo a dos aguas y cartel.",
    447: "Cobertizo de chapa nervada de 2 × 1,5 m con puertas corredizas, techo a dos aguas y rejillas.",
    448: "Tolva de fertilizante de empuje con disco esparcidor, ruedas, manija y palanca de caudal.",
    449: "Carretilla de jardín con batea esmaltada, rueda neumática, varales de madera y patas.",
    # PR-K3 (paso 30).
    451: "Rastrillo de jardín de 14 dientes de acero con arcos, virola y mango de madera, apoyado en el suelo.",
    452: "Azada de jardín con hoja de acero, cuello curvo, ojo y mango de madera, apoyada en el suelo.",
    453: "Tijera de podar de mano con hoja y contrahoja, perno, resorte, traba y empuñaduras rojas.",
    454: "Cortacésped a explosión de empuje con carcasa, motor, arranque, cuatro ruedas, manija y bolsa recolectora.",
    455: "Sopladora de hojas de mano con carcasa naranja, motor, arranque, manija con gatillo y tubo soplador.",
    457: "Compostera comunitaria de tres bateas de tablas de madera con compost en distintas etapas y cartel.",
    458: "Tanque de captación de agua de lluvia de 700 L con embudo y filtro, rebalse, canilla, rótulo y bloques.",
    459: "Programador automático de riego en gabinete sobre poste, con display, selector, botones y caja de válvulas.",
    460: "Muestra de cantero con tres líneas de riego por goteo, goteros, conectores, colector, filtro y estacas.",
    461: "Reflector de jardín LED orientable en estaca, con aletas de disipación, vidrio y cable.",
    462: "Luminaria solar de sendero de acero inoxidable con difusor, sombrero y panel fotovoltaico.",
    463: "Baliza de sendero de aluminio de 0,62 m con ranuras de luz, tapa y placa de anclaje.",
    464: "Guirnalda de luces de 5 m entre dos postes de madera, con cable en catenaria y once lámparas de filamento.",
    465: "Cámara de fototrampeo camuflada con lente, sensor, leds infrarrojos y correa, sujeta a un tramo de tronco.",
    466: "Panel solar fotovoltaico de 60 celdas sobre estructura de aluminio inclinada 30° y bases de hormigón.",
    467: "Banco de abdominales de gimnasio público con tabla inclinada, barra de pies con rodillos y cartel.",
    468: "Barras de dominadas de gimnasio público a dos alturas sobre tres postes, con cartel de instrucciones.",
    469: "Bicicleta fija de gimnasio público con bastidor, asiento, manubrio, volante cubierto y pedales.",
    470: "Elíptico de exterior con poste, brazos, manijas, pedales sobre bielas y volantes.",
    471: "Escaladora de exterior con poste, manillar y dos pedales basculantes con amortiguador.",
    472: "Rueda para ejercicios de hombros: dos ruedas con rayos y perillas sobre un cabezal en poste.",
    473: "Estación de elongación con tres postes, barras a tres alturas, apoyos de pierna y cartel.",
    475: "Tobogán infantil con torre de cuatro postes, plataforma, barandas, escalera, techo y canal plástico.",
    476: "Subibaja de 3 m con soporte de pivote, viga, asientos, manijas y topes de caucho.",
    478: "Trepador de cuerdas cónico de 3 m con mástil, red de cuerdas radiales y anulares con nudos y anclajes.",
    479: "Arenero de 2,5 × 2,5 m con bordes y asientos de madera, arena con relieve, balde y pala.",
    480: "Tirolesa infantil de 8 m con caballetes, plataforma con escalones, cable, carro, cuerda y asiento de disco.",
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


# --------------------------------------------------------------------------- PR-K2: arte, jardín, agua, fauna y casetas (paso 29)

def rock(name, center, size, seed, flat=.35, mat=None):
    """Roca: icoesfera deformada con ruido suave y base aplanada para apoyarla."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    off = Vector((seed * 13.17, seed * 7.71, seed * 3.37))
    for v in bm.verts:
        n = v.co.normalized()
        d = 1 + .26 * noise.noise(n * 1.3 + off) + .09 * noise.noise(n * 3.4 + off)
        p = n * d
        p = Vector((p.x * size[0], p.y * size[1], max(p.z * size[2], -size[2] * flat)))
        v.co = p + Vector(center)
    return _mesh_obj(name, bm, mat or M("roca"))


def water(name, outline, z, mat=None):
    """Lámina de agua plana (3 cm) con el contorno dado en XY."""
    n = len(outline)
    verts = [(x, y, z - .03) for x, y in outline] + [(x, y, z) for x, y in outline]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return poly(name, verts, faces, mat or M("agua"), bevel=0)


def blob(cx, cy, rx, ry, n=48, wob=(.12, .06), seed=0):
    """Contorno orgánico (riñón) en XY."""
    rng = random.Random(seed)
    p1, p2 = rng.uniform(0, 6), rng.uniform(0, 6)
    pts = []
    for k in range(n):
        t = k * math.tau / n
        r = 1 + wob[0] * math.cos(2 * t + p1) + wob[1] * math.sin(3 * t + p2)
        pts.append((cx + rx * r * math.cos(t), cy + ry * r * math.sin(t)))
    return pts


def abstract_sculpture():
    box("Basamento", (0, 0, .20), (1.30, .80, .40), M("hormigon"), bevel=.01)
    inox = M("inox_electro")
    def ribbon(phase, height, width):
        pts = []
        for k in range(41):
            t = k / 40
            pts.append((-.42 + .84 * t + .30 * math.sin(math.tau * t + phase), .22 * math.sin(math.pi * t) * math.cos(math.tau * t + phase),
                        .40 + height * math.sin(math.pi * t) ** .8))
        return pts
    sweep("Cinta mayor", ribbon(0, 2.1, .32), rect_section(.30, .022, .006), inox, up=(0, 1, 0))
    sweep("Cinta menor", [(y, -x, z) for x, y, z in ribbon(1.6, 1.3, .24)], rect_section(.22, .022, .006), inox, up=(1, 0, 0))
    box("Placa", (0, -.402, .22), (.36, .006, .12), M("bronce"), bevel=.002)
    text_mesh("Título", "FORMA Y VIENTO", (0, -.406, .24), .025, M("fundicion"), depth=.002)
    text_mesh("Autor", "Acero inoxidable · 2026", (0, -.406, .20), .014, M("fundicion"), depth=.0015)


def sundial():
    trav = M("travertino")
    lathe("Pedestal", [(0, 0), (.32, 0), (.32, .08), (.24, .12), (.16, .16), (.13, .22), (.12, .80), (.15, .86), (.22, .90), (.22, .95), (0, .95)], trav, segments=48)
    lathe("Cuadrante", [(0, .95), (.26, .95), (.26, .965), (.255, .97), (0, .97)], M("bronce"), segments=72)
    marks = []
    for h in range(13):
        a = math.radians(-90 + h * 15)
        d = Vector((math.cos(a), math.sin(a), 0))
        m = box("Línea horaria", tuple(d * .17 + Vector((0, 0, .971))), (.12, .006, .002), M("fundicion"), bevel=0)
        m.rotation_euler.z = a
        marks.append(m)
        numeral = ["VI", "VII", "VIII", "IX", "X", "XI", "XII", "I", "II", "III", "IV", "V", "VI"][h]
        t = text_mesh("Número", numeral, tuple(d * .235 + Vector((0, 0, .9715))), .022, M("fundicion"), rotation=(0, 0, a - math.pi / 2), depth=.001)
        marks.append(t)
    merge("Marcas horarias", marks)
    lat = math.radians(34.6)
    gnomon = extrude_y("Gnomon", [(-.0, 0), (.19, 0), (0, .19 * math.tan(lat))], -.004, .004, M("bronce"), bevel=.0015)
    gnomon.rotation_euler.z = math.pi / 2
    gnomon.location = (0, -.02, .97)
    box("Placa", (0, -.127, .55), (.20, .006, .06), M("bronce"), bevel=.002)
    text_mesh("Leyenda", "HORA SOLAR\nLAT. 34° 36' S", (0, -.131, .55), .016, M("fundicion"), depth=.0015)


def vertical_garden():
    box("Muro", (0, .15, 1.30), (2.40, .20, 2.60), M("revoque"), bevel=.006)
    frame_rect("Bastidor", -1.0, 1.0, .40, 2.40, .03, .04, M("acero_grafito"), depth=.04)
    box("Fieltro", (0, .045, 1.40), (1.96, .01, 1.96), M("fieltro_gris"), bevel=0)
    rows = 7
    for r in range(rows):
        z = .48 + r * .28
        box("Bolsillo", (0, .02, z), (1.94, .05, .14), M("fieltro_gris"), bevel=.01)
    rng = random.Random(428)
    lig, pit = [], []
    for r in range(rows):
        for c in range(9):
            cx, cz = -.88 + c * .22 + rng.uniform(-.03, .03), .55 + r * .28
            target = lig if (r + c) % 3 else pit
            for _ in range(130):
                p = Vector((cx + rng.gauss(0, .08), -.02 - abs(rng.gauss(0, .07)), cz + rng.gauss(0, .08) + .04))
                out = Vector((p.x - cx, -1.2, p.z - cz)).normalized()
                d = (out * .5 + Vector((rng.gauss(0, .5), rng.gauss(0, .3), rng.gauss(0, .5) + .3))).normalized()
                nrm = (out + Vector((rng.gauss(0, .4), 0, rng.gauss(0, .4) + .3))).normalized()
                nrm = (nrm - d * nrm.dot(d)).normalized()
                rects = LIGUSTRINA if target is lig else PITOSPORO
                target.append((p, d, nrm, rng.uniform(.04, .065), rng.randrange(len(rects))))
    leaf_cloud("Hojas de ligustrina", lig, LIGUSTRINA, M("hoja_ligustrina"))
    leaf_cloud("Hojas de pitosporo", pit, PITOSPORO, M("hoja_pitosporo"))
    rod("Riego por goteo", (-1.0, -.01, 2.36), (1.0, -.01, 2.36), .008, M("plastico_negro"), 10)
    gutter = [(-.05, 0), (.05, 0), (.06, .06), (.055, .06), (.045, .006), (-.045, .006), (-.055, .06), (-.06, .06)]
    g = prism_x("Canaleta", gutter, 2.0, M("acero_grafito"), bevel=.001)
    g.location = (0, -.02, .32)
    rod("Desagüe", (1.0, -.02, .35), (1.10, -.02, .35), .015, M("plastico_negro"), 12)


def flower_bed():
    import urban
    R = 1.0
    bricks = []
    for k in range(40):
        t = k * math.tau / 40
        # Ladrillo macizo de una pieza: la textura de pared (Bricks051) mostraba varios ladrillos dentro de cada uno.
        b = box("Ladrillo de borde", (R * math.cos(t), R * math.sin(t), .09), (.06, .16, .18), M("terracota"), bevel=.006)
        b.rotation_euler = (0, math.radians(-25), t)
        bricks.append(b)
    merge("Borde de ladrillos", bricks)
    _soil("Tierra", R - .04, R - .04, 0.0, .10)
    plants = [("planta_gazania", "flower_gazania", "flower_gazania_c"), ("planta_ursinia", "flower_ursinia", "flower_ursinia_c"),
              ("planta_vinca", "periwinkle_plant", "periwinkle_plant_04"), ("planta_gazania", "flower_gazania", "flower_gazania_d"),
              ("planta_ursinia", "flower_ursinia", "flower_ursinia_d"), ("planta_vinca", "periwinkle_plant", "periwinkle_plant_03")]
    rng = random.Random(429)
    k = 0
    for ring_r, count in ((.80, 14), (.55, 10)):
        for i in range(count):
            t = i * math.tau / count + ring_r
            slug, asset, part = plants[(i + (0 if ring_r > .7 else 1)) % len(plants)]
            z = .02 + .10 * (1 - (ring_r / R) ** 2)
            urban._plant(slug, asset, part, (ring_r * math.cos(t), ring_r * math.sin(t), z), rng.uniform(0, math.tau))
            k += 1
    shrub(429, ground=.09, scale=.42, outer=2600, tip_leaves=25, mains=6)


def _rose_bush(cx, cy, seed, ground=.06):
    rng = random.Random(seed)
    segs, tips = [], []
    for k in range(7):
        a = rng.uniform(0, math.tau)
        lean = rng.uniform(.10, .30)
        h = rng.uniform(.45, .80)
        p0 = Vector((cx + rng.uniform(-.03, .03), cy + rng.uniform(-.03, .03), ground))
        p1 = p0 + Vector((math.cos(a) * lean * .5, math.sin(a) * lean * .5, h * .55))
        p2 = p0 + Vector((math.cos(a) * lean, math.sin(a) * lean, h))
        segs += [(p0, p1, .009, .007), (p1, p2, .007, .004)]
        tips.append((p1, p2))
    branches("Tallos de rosal", segs, M("corteza"), sides=5)
    leaves, flowers = [], []
    for p1, p2 in tips:
        for _ in range(55):
            p = p1.lerp(p2, rng.uniform(-.2, 1.0)) + Vector((rng.gauss(0, .05), rng.gauss(0, .05), rng.gauss(0, .03)))
            out = (p - Vector((cx, cy, p.z - .1))).normalized()
            d = (out * .6 + Vector((rng.gauss(0, .5), rng.gauss(0, .5), rng.gauss(0, .3) + .2))).normalized()
            nrm = (Vector((0, 0, 1)) + out * .5 + Vector((rng.gauss(0, .3), rng.gauss(0, .3), 0))).normalized()
            nrm = (nrm - d * nrm.dot(d)).normalized()
            leaves.append((p, d, nrm, rng.uniform(.035, .05), rng.randrange(len(PITOSPORO))))
        # Flor abierta en la punta: tres coronas de pétalos ahuecados.
        petals = []
        for ring_i, (r, tilt, count) in enumerate(((.012, 25, 5), (.022, 45, 6), (.032, 65, 7))):
            for j in range(count):
                t = j * math.tau / count + ring_i * .5
                pe = sphere("Pétalo", (0, 0, 0), 1, M("petalo_rojo"), segments=10)
                pe.scale = (.020 + ring_i * .006, .004, .016 + ring_i * .004)
                pe.rotation_euler = (math.radians(tilt), 0, t + math.pi / 2)
                pe.location = (r * math.cos(t), r * math.sin(t), .012 + ring_i * .004)
                petals.append(pe)
        bloom = merge("Rosa", petals)
        bpy.context.view_layer.update()
        bloom.location = bloom.location + p2
        bloom.rotation_euler.z = rng.uniform(0, math.tau)
        flowers.append(bloom)
    leaf_cloud("Hojas de rosal", leaves, PITOSPORO, M("hoja_pitosporo"))
    return flowers


def rose_garden():
    wood = M("madera_exterior")
    L, W = 3.0, 1.2
    for s in (-1, 1):
        box("Borde", (0, s * (W / 2 + .02), .08), (L + .08, .04, .16), wood, bevel=.004)
        box("Borde", (s * (L / 2 + .02), 0, .08), (.04, W, .16), wood, bevel=.004)
    _soil("Tierra", L / 2, W / 2, 0.0, .08)
    flowers = []
    for k, x in enumerate((-1.1, -.35, .4, 1.15)):
        flowers += _rose_bush(x, (-.15 if k % 2 else .15), 430 + k)
    merge("Rosas", flowers)
    merge("Estacas", [rod("Estaca", (x, -.45, 0), (x, -.45, .30), .006, M("acero_galvanizado"), 8) for x in (-1.1, -.35, .4, 1.15)])
    labels = []
    for x, name in zip((-1.1, -.35, .4, 1.15), ("Rosa 'Mme. Meilland'", "Rosa 'Iceberg'", "Rosa 'Papa Meilland'", "Rosa 'Ingrid Bergman'")):
        pl = box("Plaquita", (x, -.47, .30), (.10, .004, .05), M("acero_cepillado"), bevel=.001)
        pl.rotation_euler.x = math.radians(-30)
        labels.append(pl)
    merge("Plaquitas", labels)
    box("Poste del cartel", (L / 2 + .25, -.30, .45), (.06, .06, .90), wood, bevel=.004)
    box("Cartel", (L / 2 + .25, -.335, .82), (.50, .02, .18), wood, bevel=.004)
    text_mesh("Leyenda", "ROSALEDA", (L / 2 + .25, -.347, .82), .06, M("plastico_blanco_liso"), depth=.002)


def _lily(cx, cy, z, seed, pads=7, flower=True):
    rng = random.Random(seed)
    leaves = []
    for k in range(pads):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(.05, .32)
        base = Vector((cx + r * math.cos(a), cy + r * math.sin(a), z + .004))
        d = Vector((math.cos(a + rng.uniform(-.6, .6)), math.sin(a + rng.uniform(-.6, .6)), 0)).normalized()
        base.z += k * .0015  # alturas escalonadas: las hojas superpuestas no se pisan
        leaves.append((base - d * .11, d, Vector((0, 0, 1)), rng.uniform(.20, .28), rng.randrange(len(PITOSPORO))))
    cloud = leaf_cloud("Hojas de nenúfar", leaves, PITOSPORO, M("hoja_pitosporo"))
    if flower:
        petals = []
        for ring_i, (tilt, count, size) in enumerate(((30, 8, .045), (55, 8, .040), (75, 6, .030))):
            for j in range(count):
                t = j * math.tau / count + ring_i * .4
                pe = sphere("Pétalo", (0, 0, 0), 1, M("petalo_blanco"), segments=10)
                pe.scale = (size, .010, size * .35)
                pe.rotation_euler = (0, math.radians(-tilt), t)
                pe.location = (math.cos(t) * size * .8, math.sin(t) * size * .8, .02)
                petals.append(pe)
        cyl = cylinder("Estambres", (0, 0, .025), .014, .012, M("esmalte_amarillo"), 16, bevel=.004)
        petals.append(cyl)
        fl = merge("Flor de nenúfar", petals)
        bpy.context.view_layer.update()
        fl.location = fl.location + Vector((cx + .03, cy - .02, z))
    return cloud


def water_lily():
    water("Agua", blob(0, 0, .55, .50, 40, (.05, .03), 432), .05)
    _soil("Fondo", .55, .50, 0.0, .02)
    _lily(0, 0, .05, 432, pads=9)


def ornamental_pond():
    outline = blob(0, 0, 1.45, .90, 64, (.14, .07), 431)
    rng = random.Random(431)
    rocks = []
    for k, (x, y) in enumerate(outline[::2]):
        n = Vector((x, y, 0)).normalized()
        c = Vector((x, y, 0)) + n * .08
        s = rng.uniform(.13, .22)
        rocks.append(rock("Roca", (c.x, c.y, s * .3), (s, s * rng.uniform(.7, 1.1), s * rng.uniform(.6, .9)), 431 + k))
    merge("Rocas de borde", rocks)
    inner = blob(0, 0, 1.40, .86, 64, (.14, .07), 431)
    poly("Fondo", [(x, y, .005) for x, y in inner] + [(x, y, .02) for x, y in inner],
         [list(range(64))[::-1], list(range(64, 128))] + [(i, (i + 1) % 64, 64 + (i + 1) % 64, 64 + i) for i in range(64)], M("tierra"), bevel=0)
    water("Agua", inner, .14)
    _lily(-.45, .15, .14, 4311, pads=7)
    _lily(.55, -.20, .14, 4312, pads=5, flower=False)
    reeds = []
    for k in range(18):
        x, y = .95 + rng.uniform(-.15, .15), .45 + rng.uniform(-.12, .12)
        h = rng.uniform(.7, 1.1)
        reeds.append(rod("Junco", (x, y, .02), (x + rng.uniform(-.05, .05), y + rng.uniform(-.05, .05), h), .005, M("lona_verde"), 6))
        if k % 3 == 0:
            reeds.append(cylinder("Espiga", (x, y, h - .06), .012, .10, M("corteza"), 10, bevel=.004))
    merge("Juncos", reeds)


def splash_pad():
    S = 3.0
    slab = box("Solado de granito", (0, 0, .05), (S, S, .10), M("granito"), bevel=.006)
    jets = []
    for i in range(3):
        for j in range(3):
            x, y = -.8 + i * .8, -.8 + j * .8
            lathe("Boquilla", [(.02, 0), (.045, 0), (.045, .004), (.02, .006)], M("inox_electro"), (x, y, .10), segments=24, closed=True)
            cylinder("Orificio", (x, y, .101), .02, .002, M("plastico_negro"), 16, bevel=0)
            h = .6 + .5 * ((i + j) % 3) / 2
            jets.append(lathe("Chorro", [(0, 0), (.016, 0), (.024, h * .5), (.034, h * .9), (.05, h), (.03, h + .03), (0, h + .04)], M("agua"), (x, y, .10), segments=20))
            for k in range(8):
                t = k * math.tau / 8
                jets.append(sphere("Gota", (x + .07 * math.cos(t), y + .07 * math.sin(t), .10 + h - .06), .012, M("agua"), segments=8))
    merge("Chorros", jets)
    for s in (-1, 1):
        g = box("Rejilla perimetral", (0, s * (S / 2 - .10), .1005), (S - .2, .10, .002), M("fundicion"), bevel=0)
        g2 = box("Rejilla perimetral", (s * (S / 2 - .10), 0, .1005), (.10, S - .2, .002), M("fundicion"), bevel=0)
    merge("Ranuras", [box("Ranura", (x, s * (S / 2 - .10), .1012), (.012, .08, .001), M("plastico_negro"), bevel=0) for s in (-1, 1) for x in [-1.35 + k * .05 for k in range(55)]]
          + [box("Ranura", (s * (S / 2 - .10), y, .1012), (.08, .012, .001), M("plastico_negro"), bevel=0) for s in (-1, 1) for y in [-1.30 + k * .05 for k in range(53)]])
    text_mesh("Aviso", "AGUA NO POTABLE", (0, -S / 2 + .25, .102), .06, M("plastico_negro"), rotation=(0, 0, 0), depth=.001)


def cascade():
    rng = random.Random(434)
    rocks = []
    layout = [((0, .35, .35), (.70, .45, .40)), ((-.45, .30, .30), (.40, .40, .35)), ((.48, .32, .30), (.42, .40, .35)),
              ((0, .45, .95), (.55, .38, .32)), ((-.40, .40, .80), (.32, .32, .30)), ((.42, .42, .85), (.34, .34, .32)),
              ((-.05, .50, 1.40), (.40, .32, .25)), ((.35, .45, 1.30), (.25, .25, .22)), ((-.70, .25, .20), (.30, .28, .22)), ((.75, .25, .22), (.30, .28, .22))]
    for k, (c, s) in enumerate(layout):
        rocks.append(rock("Roca", c, s, 434 + k))
    merge("Rocas", rocks)
    # La lámina baja pegada a la cara de las rocas (de la piedra de arriba a la pileta), un poco más angosta abajo.
    profile = [(1.52, .14), (1.30, .10), (1.05, .04), (.85, .00), (.62, -.06), (.40, -.14), (.22, -.22), (.15, -.30)]
    def sheet(u, v):
        f = u * (len(profile) - 1)
        i = min(int(f), len(profile) - 2)
        t = f - i
        z = profile[i][0] + (profile[i + 1][0] - profile[i][0]) * t
        y = profile[i][1] + (profile[i + 1][1] - profile[i][1]) * t
        w = .17 - .04 * u
        return Vector((-w + 2 * w * v + .01 * math.sin(u * 12), y - .012 * math.sin(v * math.pi), z))
    fabric("Lámina de agua", 32, 8, sheet, M("agua"), .006, soft=False)
    outline = blob(0, -.45, .85, .40, 40, (.08, .04), 434)
    water("Agua del pileta", outline, .14)
    poly("Fondo", [(x, y, .005) for x, y in outline] + [(x, y, .02) for x, y in outline],
         [list(range(40))[::-1], list(range(40, 80))] + [(i, (i + 1) % 40, 40 + (i + 1) % 40, 40 + i) for i in range(40)], M("tierra"), bevel=0)
    edge = []
    for k, (x, y) in enumerate(blob(0, -.45, .92, .47, 40, (.08, .04), 434)[::2]):
        if y > -.2:
            continue
        s = rng.uniform(.10, .16)
        edge.append(rock("Roca de borde", (x, y, s * .3), (s, s, s * .7), 4340 + k))
    merge("Rocas de borde", edge)


def stream():
    L = 4.0
    rng = random.Random(435)
    def center(t):
        return Vector((-L / 2 + L * t, .25 * math.sin(t * math.tau * .8), 0))
    bed, wat, banks = [], [], []
    bm = bmesh.new()
    rows = []
    for i in range(41):
        t = i / 40
        c = center(t)
        z = .10 - .06 * t
        row = [bm.verts.new(c + Vector((0, (j / 6 - .5) * .70, z - .08 * (1 - ((j / 6 - .5) * 2) ** 2)))) for j in range(7)]
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(6):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    lecho = _mesh_obj("Lecho de grava", bm, M("grava"))
    lecho.modifiers.new("Espesor", "SOLIDIFY").thickness = .03
    wpts_l = [center(i / 40) + Vector((0, -.28, .10 - .06 * i / 40 + .005)) for i in range(41)]
    wpts_r = [center(i / 40) + Vector((0, .28, .10 - .06 * i / 40 + .005)) for i in range(41)]
    bm = bmesh.new()
    vl, vr = [bm.verts.new(p) for p in wpts_l], [bm.verts.new(p) for p in wpts_r]
    for k in range(40):
        bm.faces.new((vl[k], vl[k + 1], vr[k + 1], vr[k]))
    wsurf = _mesh_obj("Agua", bm, M("agua"))
    wsurf.modifiers.new("Espesor", "SOLIDIFY").thickness = .02
    for s in (-1, 1):
        bm = bmesh.new()
        inner = [bm.verts.new(center(i / 40) + Vector((0, s * .35, .10 - .06 * i / 40 + .02))) for i in range(41)]
        outer = [bm.verts.new(center(i / 40) + Vector((0, s * .85, .16 - .06 * i / 40))) for i in range(41)]
        for k in range(40):
            f = (inner[k], inner[k + 1], outer[k + 1], outer[k]) if s > 0 else (inner[k], outer[k], outer[k + 1], inner[k + 1])
            bm.faces.new(f)
        bank = _mesh_obj("Margen de césped", bm, M("cesped"))
        mod = bank.modifiers.new("Espesor", "SOLIDIFY")
        mod.thickness, mod.offset = .14, -1
    rocks = []
    for k in range(16):
        t = rng.uniform(.03, .97)
        s_side = rng.choice((-1, 1))
        c = center(t) + Vector((0, s_side * rng.uniform(.30, .40), .08))
        sz = rng.uniform(.07, .14)
        rocks.append(rock("Roca", tuple(c), (sz, sz * .8, sz * .6), 435 + k))
    for k, t in enumerate((.35, .45, .55)):
        c = center(t) + Vector((0, (k - 1) * .08, .10))
        rocks.append(rock("Piedra de paso", tuple(c), (.16, .14, .06), 4350 + k, flat=.6))
    merge("Rocas", rocks)


def stone_bridge():
    stone = M("sillar_piedra")
    span, rise, W, deck = 3.0, .75, 1.6, 1.20
    R = (span ** 2 / 4 + rise ** 2) / (2 * rise)
    zc = rise - R
    a0 = math.asin((span / 2) / R)
    intr = [(R * math.sin(a), zc + R * math.cos(a)) for a in [a0 - 2 * a0 * k / 24 for k in range(25)]]
    arch = list(reversed(intr))[1:-1]  # sin los arranques, que ya están en el contorno
    outline = [(-span / 2 - 1.0, 0), (-span / 2, 0)] + arch + [(span / 2, 0), (span / 2 + 1.0, 0), (span / 2 + 1.0, deck), (-span / 2 - 1.0, deck)]
    extrude_y("Cuerpo del puente", outline, -W / 2, W / 2, stone, bevel=.01)
    vous = []
    for k in range(17):
        a = -a0 + 2 * a0 * (k + .5) / 17
        for s in (-1, 1):
            c = Vector(((R + .18) * math.sin(a), s * (W / 2 + .012), zc + (R + .18) * math.cos(a)))
            v = box("Dovela", tuple(c), (2 * a0 * R / 17 - .012, .03, .36), stone, bevel=.008)
            v.rotation_euler.y = a
            vous.append(v)
    merge("Dovelas", vous)
    for s in (-1, 1):
        box("Pretil", (0, s * (W / 2 - .12), deck + .30), (span + 2.0, .24, .60), stone, bevel=.01)
        box("Albardilla", (0, s * (W / 2 - .12), deck + .63), (span + 2.06, .30, .06), M("travertino"), bevel=.01)
    box("Calzada de grava", (0, 0, deck + .01), (span + 2.0, W - .48, .02), M("grava"), bevel=0)


def nest_box():
    wood = M("madera_exterior")
    box("Poste", (0, .10, .95), (.08, .08, 1.90), wood, bevel=.004)
    box("Ménsula", (0, .045, 1.55), (.06, .03, .30), wood, bevel=.003)
    body = box("Caja", (0, -.05, 1.55), (.18, .16, .26), wood, bevel=.004)
    cut(body, cutter(lathe("Cortador", [(0, 0), (.016, 0), (.016, .1), (0, .1)], None, (0, -.18, 1.60), "+y", 24)))
    roof = box("Techo", (0, -.07, 1.70), (.24, .24, .02), wood, bevel=.004)
    roof.rotation_euler.x = math.radians(-15)
    rod("Percha", (0, -.13, 1.55), (0, -.19, 1.55), .005, wood, 10)
    for x in (-.091, .091):
        cylinder("Clavo", (x, -.10, 1.64), .003, .004, M("acero_galvanizado"), 8, AXES["+x"], bevel=0)


def insect_hotel():
    wood = M("madera_exterior")
    W, D, H, z0 = .90, .25, 1.0, .50
    for x in (-W / 2 + .03, W / 2 - .03):
        box("Pata", (x, .08, (z0 + .02) / 2), (.06, .06, z0 + .02), wood, bevel=.004)
    frame = box("Caja", (0, 0, z0 + H / 2), (W, D, H), wood, bevel=.004)
    cut(frame, cutter_box((0, -.03, z0 + H / 2), (W - .06, D, H - .06)))
    for z in (z0 + .33, z0 + .66):
        box("Estante", (0, 0, z), (W - .06, D - .02, .025), wood, bevel=.002)
    box("Divisor", (0, 0, z0 + H / 2), (.025, D - .02, H - .06), wood, bevel=.002)
    for s in (-1, 1):
        r = box("Techo", (s * .25, -.02, z0 + H + .14), (.58, D + .12, .025), wood, bevel=.004)
        r.rotation_euler.y = s * math.radians(30)
    rng = random.Random(441)
    tubes = []
    for i in range(8):
        for j in range(5):
            x, z = -.392 + i * .042, z0 + .052 + j * .054
            tubes.append(cylinder("Caña", (x, -.01, z), .019, .22, M("bambu"), 12, AXES["+y"], bevel=0))
            tubes.append(cylinder("Hueco", (x, -.121, z), .012, .002, M("plastico_negro"), 10, AXES["+y"], bevel=0))
    merge("Cañas", tubes)
    logs = []
    for i in range(3):
        for j in range(2):
            x, z = .08 + i * .12, z0 + .08 + j * .13
            logs.append(cylinder("Tronco", (x, -.01, z), .055, .22, M("corteza"), 20, AXES["+y"], bevel=.004))
            logs.append(cylinder("Cara", (x, -.121, z), .05, .002, M("madera_exterior"), 20, AXES["+y"], bevel=0))
            for _ in range(5):
                a, r = rng.uniform(0, math.tau), rng.uniform(0, .035)
                logs.append(cylinder("Agujero", (x + r * math.cos(a), -.1225, z + r * math.sin(a)), .004, .002, M("plastico_negro"), 8, AXES["+y"], bevel=0))
    merge("Troncos perforados", logs)
    cones = []
    for i in range(6):
        for j in range(2):
            c = sphere("Piña", (-.36 + i * .058, -.02, z0 + .33 + .0125 + .042 + j * .085), .03, M("corteza"), segments=10)
            c.scale = (1, 1, 1.4)
            cones.append(c)
    merge("Piñas", cones)
    bricks = []
    for i in range(2):
        zb = z0 + .33 + .0125 + .05  # apoyado sobre el estante
        b = box("Ladrillo hueco", (.12 + i * .17, -.01, zb), (.16, .20, .10), M("terracota"), bevel=.004)
        cut(b, joined_cutter([cutter_box((.12 + i * .17 + dx, -.01, zb + dz), (.03, .3, .025)) for dx in (-.04, 0, .04) for dz in (-.025, .025)]))
        bricks.append(b)
    merge("Paja", [box("Paja", (rng.uniform(-.40, -.05), -.01, z0 + .75 + rng.uniform(-.06, .06)), (.20, .20, .006), M("lona_cruda"), bevel=.002) for _ in range(40)])
    merge("Ramitas", [rod("Ramita", (rng.uniform(.06, .40), -.11, z0 + .72 + rng.uniform(-.07, .07)), (rng.uniform(.06, .40), .10, z0 + .72 + rng.uniform(-.07, .07)), .008, M("corteza"), 5) for _ in range(30)])


def beehive():
    wood = M("laca_blanca")
    for y in (-.20, .20):
        box("Larguero", (0, y, .25), (.70, .06, .06), M("madera_exterior"), bevel=.003)
        for x in (-.28, .28):
            box("Bloque", (x, y, .11), (.20, .12, .22), M("hormigon"), bevel=.004)
    box("Piso", (0, 0, .30), (.42, .55, .04), M("madera_exterior"), bevel=.003)
    box("Piquera", (0, -.282, .29), (.30, .015, .02), M("madera_exterior"), bevel=.002)
    zs = [.32, .56, .80]
    for k, (z, h) in enumerate(((.32, .24), (.56, .24), (.80, .16))):
        b = box("Alza" if k == 2 else "Cámara de cría", (0, 0, z + h / 2), (.40, .50, h), wood if k < 2 else M("esmalte_amarillo"), bevel=.004)
        for s in (-1, 1):
            cut(b, cutter_box((s * .20, 0, z + h * .65), (.04, .14, .04)))
    box("Entretapa", (0, 0, .975), (.40, .50, .015), M("madera_exterior"), bevel=.002)
    box("Techo", (0, 0, 1.00), (.46, .56, .04), M("acero_galvanizado"), bevel=.004)
    box("Poste del cartel", (.55, -.30, .55), (.05, .05, 1.10), M("madera_exterior"), bevel=.003)
    sign = box("Cartel", (.55, -.33, 1.0), (.40, .02, .26), M("chapa_prepintada"), bevel=.003)
    text_mesh("Leyenda", "COLMENA DIDÁCTICA\nNO TOCAR · ABEJAS", (.55, -.342, 1.0), .03, M("plastico_negro"), depth=.002)
    box("Franja", (.55, -.342, 1.11), (.40, .002, .03), M("esmalte_amarillo"), bevel=0)


def bird_feeder():
    iron = M("herreria_negra")
    box("Placa", (0, 0, .006), (.16, .16, .012), iron, bevel=.002)
    rod("Poste", (0, 0, 0), (0, 0, 1.80), .02, iron, 16)
    tube_path("Brazo", [(0, 0, 1.75), (0, 0, 1.80), (.06, 0, 1.84), (.30, 0, 1.84), (.33, 0, 1.80)], .008, iron, vertices=10, bend=.04)
    hang = Vector((.33, 0, 1.40))
    rod("Alambre", (.33, 0, 1.80), (.33, 0, 1.62), .002, M("acero_galvanizado"), 6)
    torus("Argolla", (.33, 0, 1.61), .012, .002, M("acero_galvanizado"), "+y", 16, 6)
    box("Bandeja", (.33, 0, 1.40), (.26, .20, .02), M("madera_exterior"), bevel=.003)
    for s in (-1, 1):
        box("Reborde", (.33, s * .095, 1.42), (.26, .01, .02), M("madera_exterior"), bevel=.002)
    box("Depósito", (.33, 0, 1.48), (.16, .12, .14), M("vidrio"), bevel=.004)
    box("Semillas", (.33, 0, 1.45), (.15, .11, .08), M("alimento"), bevel=.01)
    for s in (-1, 1):
        r = box("Techo", (.33 + s * .055, 0, 1.585), (.13, .18, .012), M("madera_exterior"), bevel=.003)
        r.rotation_euler.y = s * math.radians(30)
    rng = random.Random(443)
    merge("Semillas sueltas", [cylinder("Semilla", (.33 + rng.uniform(-.11, .11), rng.uniform(-.08, .08), 1.413), .004, .003, M("alimento"), 6, bevel=0) for _ in range(40)])


def bird_waterer():
    iron = M("herreria_negra")
    for k in range(3):
        t = k * math.tau / 3
        tube_path("Pata", [(.18 * math.cos(t), .18 * math.sin(t), 0), (.10 * math.cos(t), .10 * math.sin(t), .35), (.13 * math.cos(t), .13 * math.sin(t), .66)], .008, iron, vertices=8, bend=.08)
    torus("Aro", (0, 0, .66), .13, .007, iron, "+z", 40, 6)
    lathe("Plato", [(0, .64), (.10, .64), (.155, .69), (.16, .70), (.15, .70), (.095, .655), (0, .655)], M("terracota"), segments=48)
    lathe("Agua", [(0, .655), (.13, .655), (.14, .685), (0, .685)], M("agua"), segments=40)
    rock("Piedra", (.04, .02, .675), (.035, .03, .02), 444)


def bird_bath():
    conc = M("hormigon")
    lathe("Base", [(0, 0), (.22, 0), (.22, .05), (.16, .09), (.10, .12), (0, .12)], conc, segments=48)
    lathe("Columna", [(0, .12), (.07, .12), (.06, .40), (.08, .55), (.10, .60), (0, .60)], conc, segments=40)
    lathe("Pileta", [(0, .60), (.10, .60), (.26, .66), (.30, .70), (.30, .72), (.28, .72), (.24, .685), (.10, .64), (0, .635)], conc, segments=64)
    lathe("Agua", [(0, .636), (.22, .636), (.245, .68), (0, .68)], M("agua"), segments=48)


def ranger_station():
    wood = M("madera_exterior")
    W, D, H = 3.0, 2.5, 2.40
    box("Platea", (0, 0, .08), (W + .80, D + .20, .16), M("hormigon"), bevel=.006)
    planks = []
    for k in range(16):
        z = .16 + .075 + k * .15
        for s in (-1, 1):
            planks.append(box("Tabla", (0, s * D / 2, z), (W, .05, .155), wood, bevel=.006))
            planks.append(box("Tabla", (s * W / 2, 0, z), (.05, D, .155), wood, bevel=.006))
    walls = merge("Paredes", planks)
    cut(walls, joined_cutter([cutter_box((-.60, -D / 2, .16 + 1.05), (.90, .3, 2.10)), cutter_box((.70, -D / 2, 1.50), (.90, .3, .80)),
                              cutter_box((W / 2, .30, 1.50), (.3, .80, .80))]))
    trim = M("chapa_prepintada")
    frame_rect("Marco de puerta", -1.05, -.15, .16, 2.26, -D / 2 - .02, .05, trim, depth=.05)
    box("Puerta", (-.60, -D / 2 + .005, 1.21), (.86, .04, 2.06), M("esmalte_azul"), bevel=.006)
    handle_bar("Manija", (-.25, -D / 2 - .02, 1.10), (-.25, -D / 2 - .02, 1.25), .04, .01, M("acero_cepillado"))
    for (x, y, w, axis) in ((.70, -D / 2, .90, "y"), (W / 2, .30, .80, "x")):
        if axis == "y":
            frame_rect("Marco de ventana", x - w / 2, x + w / 2, 1.10, 1.90, y - .02, .05, trim, depth=.05)
            box("Vidrio", (x, y, 1.50), (w - .10, .01, .70), M("vidrio"), bevel=0)
            box("Travesaño", (x, y - .02, 1.50), (w - .10, .03, .03), trim, bevel=.002)
        else:
            for dy in (-1, 1):
                box("Marco de ventana", (x + .02, y + dy * (w / 2 - .025), 1.50), (.05, .05, .80), trim, bevel=.003)
            for dz in (-1, 1):
                box("Marco de ventana", (x + .02, y, 1.50 + dz * .375), (.05, w, .05), trim, bevel=.003)
            box("Vidrio", (x, y, 1.50), (.01, w - .10, .70), M("vidrio"), bevel=0)
    # Techo a dos aguas con alero sobre la galería del frente.
    pitch = math.radians(25)
    eave = .16 + H
    ridge = eave + (D / 2) * math.tan(pitch)
    for s, over in ((-1, 1.20), (1, .30)):
        length = (D / 2 + over) / math.cos(pitch)
        yc = s * (D / 2 + over) / 2
        zc = ridge - (D / 2 + over) / 2 * math.tan(pitch) + .03
        r = box("Faldón", (0, yc, zc), (W + .50, length, .04), M("asfalto"), bevel=.006)
        r.rotation_euler.x = -s * pitch
    for s in (-1, 1):
        g = extrude_y("Hastial", [(-D / 2, eave), (D / 2, eave), (0, ridge)], -.025, .025, wood, bevel=.004)
        g.rotation_euler.z = math.pi / 2
        g.location.x = s * W / 2
    for x in (-1.30, 1.30):
        box("Poste de galería", (x, -D / 2 - 1.05, .16 + (H - .30) / 2), (.12, .12, H - .30 + .10), wood, bevel=.004)
    box("Viga de galería", (0, -D / 2 - 1.05, H - .05), (W + .10, .12, .16), wood, bevel=.004)
    box("Piso de galería", (0, -D / 2 - .55, .17), (W + .30, 1.10, .04), wood, bevel=.004)
    box("Cartel", (0, -D / 2 - 1.12, H - .05), (1.40, .03, .22), M("lona_verde"), bevel=.004)
    text_mesh("Leyenda", "GUARDAPARQUES", (0, -D / 2 - 1.137, H - .05), .12, M("plastico_blanco_liso"), depth=.003)
    box("Banco", (1.0, -D / 2 - .30, .60), (1.0, .35, .05), wood, bevel=.004)
    for x in (.62, 1.38):
        box("Pata de banco", (x, -D / 2 - .30, .38), (.06, .30, .42), wood, bevel=.003)


def tool_shed():
    """Cobertizo de chapa prepintada nervada con dos puertas corredizas, techo a dos aguas y rejillas."""
    sheet = M("chapa_prepintada")
    W, D, H = 2.0, 1.5, 1.80
    box("Bastidor de piso", (0, 0, .03), (W, D, .06), M("acero_galvanizado"), bevel=.004)
    ribs = []
    def wall(name, cx, cy, length, along_x, outward):
        box(name, (cx, cy, .06 + H / 2), (length, .012, H) if along_x else (.012, length, H), sheet, bevel=.002)
        n = int(length / .10)
        for k in range(n):
            t = -length / 2 + (k + .5) * length / n
            pos = (cx + t, cy + outward * .010, .06 + H / 2) if along_x else (cx + outward * .010, cy + t, .06 + H / 2)
            ribs.append(box("Nervio", pos, (.03, .012, H) if along_x else (.012, .03, H), sheet, bevel=.004))
    wall("Fondo", 0, D / 2, W, True, 1)
    wall("Lateral", -W / 2, 0, D, False, -1)
    wall("Lateral", W / 2, 0, D, False, 1)
    wall("Puerta corrediza", -W / 4 + .01, -D / 2 - .012, W / 2 - .02, True, -1)
    wall("Puerta corrediza", W / 4 - .01, -D / 2 - .034, W / 2 - .02, True, -1)
    merge("Nervios", ribs)
    for s in (-1, 1):
        handle_bar("Manija", (s * .12, -D / 2 - .05, .95), (s * .12, -D / 2 - .05, 1.10), .03, .01, M("plastico_negro"))
    box("Riel superior", (0, -D / 2 - .025, H + .08), (W + .05, .05, .05), sheet, bevel=.004)
    pitch = math.radians(12)
    ridge = H + .06 + (W / 2) * math.tan(pitch)
    for s in (-1, 1):
        r = box("Techo", (s * W / 4, 0, (H + .06 + ridge) / 2 + .02), ((W / 2 + .10) / math.cos(pitch), D + .14, .02), sheet, bevel=.004)
        r.rotation_euler.y = s * pitch
    for s in (-1, 1):
        extrude_y("Hastial", [(-W / 2, H + .06), (W / 2, H + .06), (0, ridge)], s * D / 2 - .006, s * D / 2 + .006, sheet, bevel=.002)
    box("Cumbrera", (0, 0, ridge + .03), (.12, D + .16, .03), sheet, bevel=.004)
    merge("Rejillas", [box("Rejilla", (s * (W / 2 + .02), .40, 1.55), (.012, .25, .10), M("acero_grafito"), bevel=.002) for s in (-1, 1)])


def fertilizer_spreader():
    steel, green = M("acero_cepillado"), M("plastico_verde")
    lathe("Tolva", [(.08, .42), (.10, .42), (.26, .72), (.25, .73), (.09, .44), (.08, .44)], green, segments=48, closed=True)
    lathe("Fondo de tolva", [(0, .40), (.10, .40), (.10, .43), (0, .43)], green, segments=32)
    lathe("Fertilizante", [(0, .60), (.205, .60), (.23, .66), (0, .67)], M("grava"), segments=40)
    lathe("Disco esparcidor", [(0, .30), (.14, .30), (.14, .31), (0, .31)], M("plastico_negro"), segments=40)
    merge("Paletas", [box("Paleta", (.07 * math.cos(t), .07 * math.sin(t), .32), (.12, .006, .02), M("plastico_negro"), bevel=.001) for t in [k * math.tau / 4 for k in range(4)]])
    rod("Eje del disco", (0, 0, .30), (0, 0, .42), .008, steel, 8)
    for s in (-1, 1):
        tube_path("Bastidor", [(s * .14, .10, .45), (s * .16, .05, .25), (s * .24, .0, .16)], .012, steel, vertices=10, bend=.05)
        cylinder("Rueda", (s * .28, 0, .16), .16, .05, M("caucho"), 40, AXES["+x"], bevel=.008)
        lathe("Llanta", [(0, 0), (.09, 0), (.09, .055), (0, .055)], M("plastico_negro"), (s * .255, 0, .16), "+x" if s > 0 else "-x", 24)
    rod("Eje", (-.30, 0, .16), (.30, 0, .16), .012, steel, 12)
    for s in (-1, 1):
        tube_path("Manija", [(s * .14, .12, .45), (s * .15, .45, .80), (s * .16, .65, 1.00)], .012, steel, vertices=10, bend=.05)
    rod("Empuñadura", (-.18, .67, 1.01), (.18, .67, 1.01), .016, M("caucho"), 16)
    box("Palanca de caudal", (.10, .60, .96), (.02, .06, .08), M("esmalte_rojo_liso"), bevel=.004)
    tube_path("Cable de comando", [(.10, .60, .94), (.15, .40, .75), (.12, .15, .50), (.08, .05, .44)], .003, M("plastico_negro"), vertices=6, bend=.05)


def wheelbarrow():
    tray_m, wood = M("esmalte_azul"), M("madera_exterior")
    tray = loft("Batea", [(0, .12, .50, .22, .28, 3), (0, .08, .62, .30, .36, 3), (0, .05, .78, .34, .40, 3)], tray_m, cap_top=False, count=48)
    mod = tray.modifiers.new("Espesor", "SOLIDIFY")
    mod.thickness = .003
    for s in (-1, 1):
        rod("Varal", (s * .22, -.55, .52), (s * .26, .85, .60), .022, wood, 10)
        lathe("Puño", [(0, 0), (.026, 0), (.026, .14), (0, .14)], M("caucho"), (s * .26, .85, .60), "+y", 16)
        tube_path("Pata", [(s * .23, .35, .55), (s * .25, .38, .30), (s * .26, .40, .02)], .011, M("acero_galvanizado"), vertices=8, bend=.04)
        box("Regatón", (s * .26, .40, .012), (.05, .06, .025), M("caucho"), bevel=.006)
        tube_path("Horquilla", [(s * .21, -.40, .50), (s * .08, -.60, .26)], .011, M("acero_galvanizado"), vertices=8, bend=.02)
    cylinder("Rueda", (0, -.62, .20), .20, .08, M("caucho"), 48, AXES["+x"], bevel=.02)
    lathe("Llanta", [(0, 0), (.11, 0), (.11, .062), (0, .062)], M("esmalte_rojo_liso"), (-.031, -.62, .20), "+x", 32)
    rod("Eje", (-.09, -.62, .20), (.09, -.62, .20), .012, M("acero_galvanizado"), 12)
    rod("Travesaño", (-.24, .30, .52), (.24, .30, .52), .012, M("acero_galvanizado"), 10)


# --------------------------------------------------------------------------- PR-K3: herramientas, riego, iluminación, gimnasio y juegos (paso 30)

def _plate(name, x, y, z, w, h, title, lines="", rot_z=0.0):
    """Cartel de instrucciones sobre su chapa (texto en relieve), mirando a −Y antes de girar."""
    parts = [box(name, (0, 0, 0), (w, .006, h), M("chapa_prepintada"), bevel=.002),
             text_mesh(name + " título", title, (0, -.004, h * .30), h * .16, M("lona_verde"), depth=.0015)]
    if lines:
        parts.append(text_mesh(name + " texto", lines, (0, -.004, -h * .12), h * .075, M("plastico_negro"), depth=.001))
    plate = merge(name, parts)
    plate.location = (x, y, z)
    plate.rotation_euler.z = rot_z
    return plate


def garden_rake():
    steel, wood = M("pintura_verde"), M("madera_exterior")
    head = Vector((0, 0, .075))
    box("Travesaño", tuple(head), (.035, .40, .025), steel, bevel=.004)
    merge("Dientes", [lathe("Diente", [(0, 0), (.006, 0), (.002, .07), (0, .072)], steel, (0, -.18 + k * .0277, .066), "-z", 8) for k in range(14)])
    for s in (-1, 1):
        tube_path("Arco", [(0, s * .19, .085), (.05, s * .12, .11), (.12, s * .02, .09), (.15, 0, .085)], .005, steel, vertices=8, bend=.04)
    lathe("Virola", [(0, 0), (.018, 0), (.018, .07), (.016, .08), (0, .08)], steel, (.14, 0, .084), "+x", 16).rotation_euler.y = math.radians(90 + 2.4)
    rod("Mango", (.20, 0, .081), (1.55, 0, .022), .016, wood, 16)
    lathe("Puño", [(0, 0), (.019, 0), (.019, .12), (.012, .13), (0, .13)], M("plastico_negro"), (1.43, 0, .027), "+x", 16).rotation_euler.y = math.radians(90 + 2.4)


def garden_hoe():
    steel, wood = M("acero_grafito"), M("madera_exterior")
    blade = extrude_y("Hoja", [(-.075, 0), (.075, 0), (.068, .13), (-.068, .13)], -.0025, .0025, steel, bevel=.001)
    blade.rotation_euler = (0, math.radians(-28), math.pi / 2)
    blade.location = (.012, 0, .004)
    tube_path("Cuello", [(.012, 0, .03), (.04, 0, .05), (.075, 0, .03), (.10, 0, .02)], .008, steel, vertices=10, bend=.02)
    lathe("Ojo", [(0, 0), (.021, 0), (.021, .06), (0, .06)], steel, (.09, 0, .0205), "+x", 16)
    rod("Mango", (.12, 0, .0165), (1.45, 0, .0165), .016, wood, 16)


def pruning_shears():
    """Tijera de podar de mano apoyada en el suelo (en el plano XY)."""
    steel, red = M("cromo"), M("esmalte_rojo_liso")
    def flat(name, outline, mat, z, t):
        o = extrude_y(name, outline, -t / 2, t / 2, mat, bevel=.0008)
        o.rotation_euler.x = math.pi / 2
        o.location.z = z
        return o
    flat("Hoja de corte", [(0, -.004), (.02, -.006), (.075, .002), (.08, .010), (.04, .010), (0, .006)], steel, .014, .004)
    flat("Contrahoja", [(0, .002), (.03, -.004), (.065, -.012), (.07, -.004), (.03, .008), (0, .008)], M("acero_grafito"), .009, .005)
    for s in (-1, 1):
        outline = [(.004, -s * .002), (-.135, s * .024), (-.14, s * .032), (-.004, s * .010)]
        flat("Mango", outline if s > 0 else outline[::-1], M("acero_grafito"), .011, .008)
        tube_path("Empuñadura", [(-.04, -s * .011, .011), (-.09, -s * .019, .011), (-.138, -s * .027, .011)], .0095, red, vertices=24, bend=.02)
    cylinder("Perno", (0, 0, .0115), .006, .011, steel, 16, bevel=.001)
    tube_path("Resorte", [(-.032, -.012, .012), (-.018, 0, .012), (-.032, .012, .012)], .0015, steel, vertices=6, bend=.006)
    box("Traba", (-.012, 0, .019), (.012, .006, .004), red, bevel=.001)


def lawn_mower():
    deck_m = M("esmalte_rojo_liso")
    loft("Carcasa", [(0, 0, .08, .27, .30, 4), (0, 0, .20, .26, .29, 4), (0, 0, .24, .20, .22, 3)], deck_m, count=64)
    for x in (-.25, .25):
        for y in (-.24, .22):
            cylinder("Rueda", (x * 1.24, y, .09), .09, .045, M("caucho"), 36, AXES["+x"], bevel=.008)
            lathe("Maza", [(0, 0), (.05, 0), (.05, .03), (0, .03)], M("plastico_negro"), (x * 1.24 + (.02 if x > 0 else -.02), y, .09), "+x" if x > 0 else "-x", 24)
    eng = M("pintura_equipo")
    lathe("Motor", [(0, .24), (.12, .24), (.12, .40), (.10, .44), (0, .45)], eng, (0, -.02, 0), segments=40)
    lathe("Arranque", [(0, .45), (.08, .45), (.08, .49), (0, .50)], M("plastico_negro"), (0, -.02, 0), segments=32)
    box("Filtro de aire", (-.12, -.10, .38), (.10, .08, .10), M("plastico_negro"), bevel=.012)
    lathe("Tapa de combustible", [(0, 0), (.022, 0), (.022, .025), (0, .03)], M("plastico_naranja"), (.08, -.10, .44))
    tube_path("Cuerda de arranque", [(0, .02, .50), (.05, .15, .62), (.12, .32, .78)], .002, M("plastico_negro"), vertices=6, bend=.05)
    for s in (-1, 1):
        tube_path("Manija", [(s * .20, .22, .22), (s * .21, .45, .55), (s * .22, .70, .95)], .014, eng, vertices=12, bend=.06)
    rod("Manillar", (-.22, .70, .95), (.22, .70, .95), .015, eng, 12)
    rod("Barra de seguridad", (-.20, .66, .92), (.20, .66, .92), .009, deck_m, 10)
    loft("Recolector", [(0, .45, .12, .20, .14, 4), (0, .48, .36, .21, .16, 4), (0, .44, .44, .18, .12, 4)], M("lona_verde"), count=40)


def leaf_blower():
    orange = M("plastico_naranja")
    loft("Carcasa", [(0, 0, .02, .10, .14, 3), (0, 0, .20, .11, .15, 3), (0, 0, .28, .08, .11, 3)], orange, count=48)
    box("Motor", (0, .02, .14), (.16, .16, .18), M("pintura_equipo"), bevel=.02)
    tube_path("Manija superior", [(0, -.08, .28), (0, -.06, .36), (0, .08, .36), (0, .10, .28)], .016, orange, vertices=12, bend=.04)
    box("Gatillo", (0, -.02, .335), (.02, .04, .02), M("plastico_negro"), bevel=.004)
    lathe("Arranque", [(0, 0), (.05, 0), (.05, .02), (0, .025)], M("plastico_negro"), (.11, .03, .14), "+x", 24)
    lathe("Tubo", [(.045, 0), (.05, 0), (.04, .55), (.035, .70), (.03, .70)], orange, (0, -.14, .12), "-y", 32, closed=True)
    tube_path("Tubo flexible", [(0, -.10, .12), (0, -.15, .12)], .045, M("plastico_negro"), vertices=16, bend=0)
    for x in (-.07, .07):
        box("Pie", (x, .05, .01), (.04, .20, .02), M("caucho"), bevel=.006)


def community_compost():
    wood = M("madera_exterior")
    L, D, H = 3.0, 1.0, .90
    posts = [box("Poste", (x, y, H / 2), (.08, .08, H), wood, bevel=.004) for x in (-1.5, -.5, .5, 1.5) for y in (-.5, .5)]
    merge("Postes", posts)
    slats = []
    for k in range(6):
        z = .08 + k * .14
        slats.append(box("Tabla trasera", (0, .52, z), (L, .025, .11), wood, bevel=.003))
        for x in (-1.5, -.5, .5, 1.5):
            slats.append(box("Tabla lateral", (x + (.04 if x < 0 else -.04) * 0, 0, z), (.025, D, .11), wood, bevel=.003))
        if k < 3:
            for xc in (-1.0, 0, 1.0):
                slats.append(box("Tabla frontal", (xc, -.52, z), (.95, .025, .11), wood, bevel=.003))
    merge("Tablas", slats)
    for xc, h in ((-1.0, .65), (0, .45), (1.0, .25)):
        loft("Compost", [(xc, .02, 0, .46, .46, 3), (xc, .05, h * .7, .40, .38, 2.5), (xc, .08, h, .22, .20, 2)], M("tierra"), count=32)
    rng = random.Random(457)
    merge("Restos", [rock("Resto", (xc + rng.uniform(-.25, .25), rng.uniform(-.2, .3), h * .8 + .02), (.04, .03, .015), 4570 + k, mat=M("corteza"))
                     for k, (xc, h) in enumerate([(-1.0, .65)] * 6 + [(0, .45)] * 5 + [(1.0, .25)] * 3)])
    box("Poste del cartel", (1.75, -.40, .60), (.06, .06, 1.20), wood, bevel=.004)
    _plate("Cartel", 1.75, -.435, 1.08, .55, .30, "COMPOSTERA\nCOMUNITARIA", "1 · RESTOS FRESCOS\n2 · MADURANDO\n3 · LISTO")


def _wrap_cylinder(obj, radius):
    """Curva un texto plano (en y = −radio) sobre la cara de un cilindro vertical centrado en el origen."""
    obj.data.transform(obj.matrix_world)
    obj.matrix_world = Matrix.Identity(4)
    for v in obj.data.vertices:
        out = -v.co.y - radius
        a = v.co.x / radius
        v.co.x, v.co.y = (radius + out) * math.sin(a), -(radius + out) * math.cos(a)
    obj.data.update()
    return obj


def rain_tank():
    green = M("plastico_verde")
    for x in (-.25, .25):
        box("Bloque", (x, 0, .10), (.20, .80, .20), M("hormigon"), bevel=.006)
    lathe("Tanque", [(0, .20), (.42, .20), (.45, .24), (.45, 1.20), (.42, 1.26), (0, 1.27)], green, segments=64)
    merge("Nervios", [torus("Nervio", (0, 0, z), .452, .008, green, "+z", 64, 6) for z in (.45, .75, 1.05)])
    lathe("Tapa", [(0, 1.27), (.14, 1.27), (.14, 1.31), (0, 1.32)], green, segments=40)
    lathe("Embudo de entrada", [(.07, 0), (.09, 0), (.11, .07), (.095, .07), (.075, .015)], M("plastico_negro"), (.21, .17, 1.255), segments=40, closed=True)
    lathe("Filtro de hojas", [(0, 0), (.085, 0), (.085, .004), (0, .004)], M("acero_galvanizado"), (.21, .17, 1.275), segments=40)
    rod("Rebalse", (-.45, 0, 1.12), (-.62, 0, 1.12), .02, M("plastico_negro"), 16)
    tube_path("Caño de rebalse", [(-.62, 0, 1.12), (-.70, 0, 1.08), (-.70, 0, .05)], .02, M("plastico_negro"), vertices=12, bend=.04)
    rod("Canilla", (0, -.45, .30), (0, -.53, .30), .012, M("bronce"), 16)
    box("Llave", (0, -.53, .33), (.02, .02, .05), M("esmalte_rojo_liso"), bevel=.004)
    lathe("Pico", [(0, 0), (.012, 0), (.010, .05), (0, .05)], M("bronce"), (0, -.53, .30), "-z", 16)
    _wrap_cylinder(text_mesh("Rótulo", "AGUA DE LLUVIA\nNO POTABLE", (0, -.452, .90), .032, M("plastico_blanco_liso"), depth=.002), .45)


def irrigation_controller():
    box("Poste", (0, .06, .55), (.08, .08, 1.10), M("acero_galvanizado"), bevel=.004)
    body = box("Gabinete", (0, -.03, .95), (.24, .10, .30), M("plastico_blanco"), bevel=.012)
    box("Visera", (0, -.06, 1.104), (.26, .07, .012), M("plastico_blanco"), bevel=.004)
    box("Display", (0, -.081, 1.02), (.10, .004, .04), M("vidrio_negro"), bevel=.0015)
    text_mesh("Hora", "PROG A  06:00", (0, -.0832, 1.02), .012, M("led_verde"), depth=.0006)
    knob("Selector", (-.05, -.080, .93), .025, .015, M("plastico_negro"))
    merge("Botones", [box("Botón", (.03 + k * .025, -.081, .93), (.018, .006, .014), M("plastico_azul"), bevel=.003) for k in range(3)])
    text_mesh("Rótulo", "RIEGO · 6 ZONAS", (0, -.0806, .86), .012, M("plastico_negro"), depth=.0008)
    tube_path("Caño de cables", [(0, -.03, .80), (0, -.03, .40), (.05, -.10, .10), (.30, -.25, .10)], .012, M("plastico_negro"), vertices=10, bend=.06)
    box("Caja de válvulas", (.40, -.30, .07), (.40, .28, .14), M("plastico_verde"), bevel=.01)
    box("Tapa de válvulas", (.40, -.30, .145), (.42, .30, .02), M("plastico_verde"), bevel=.006)
    text_mesh("Leyenda", "VÁLVULAS", (.40, -.30, .157), .03, M("plastico_blanco_liso"), rotation=(0, 0, 0), depth=.0015)


def drip_line():
    L, W = 1.8, 1.0
    _soil("Cantero", L / 2, W / 2, 0.0, .08)
    rod("Colector", (-L / 2 - .10, -W / 2 + .05, .075), (L / 2 + .10, -W / 2 + .05, .075), .012, M("plastico_negro"), 16)
    rng = random.Random(460)
    drippers = []
    for k, x in enumerate((-.6, 0, .6)):
        pts = [(x, -W / 2 + .05, .075)]
        for i in range(1, 13):
            t = i / 12
            pts.append((x + .18 * math.sin(t * math.pi * 2.0), -W / 2 + .05 + t * (W - .12), .07 + .008 * (1 - (2 * t - 1) ** 2)))
        tube_path("Cinta de goteo", pts, .008, M("plastico_negro"), vertices=10, bend=.05)
        for p in pts[1:]:
            drippers.append(cylinder("Gotero", (p[0], p[1], p[2] + .008), .006, .012, M("plastico_verde"), 10, bevel=.002))
        lathe("Conector", [(0, 0), (.012, 0), (.012, .03), (0, .03)], M("plastico_verde"), (x, -W / 2 + .05, .075), "+y", 16)
    merge("Goteros", drippers)
    merge("Estacas", [rod("Estaca", (x, y, .02), (x, y, .10), .003, M("acero_galvanizado"), 6) for x, y in ((-.6, 0), (0, .2), (.6, -.1), (-.4, .35), (.4, .3))])
    lathe("Filtro", [(0, 0), (.04, 0), (.04, .12), (0, .12)], M("plastico_azul"), (-L / 2 - .10, -W / 2 + .05, .075), "-x", 24)


def garden_spotlight():
    black = M("pintura_equipo")
    lathe("Estaca", [(0, -.0), (.012, .02), (.02, .20), (.018, .22), (0, .22)], M("plastico_negro"), segments=16)
    box("Rótula", (0, 0, .235), (.03, .03, .03), black, bevel=.008)
    housing = lathe("Cuerpo", [(0, 0), (.040, 0), (.042, .02), (.042, .14), (.038, .15), (0, .15)], black, (0, 0, 0), "-y", 40)
    housing.rotation_euler = (math.radians(90 - 35), 0, 0)
    housing.location = (0, .02, .26)
    lens = lathe("Vidrio", [(0, 0), (.036, 0), (.036, .004), (0, .004)], M("difusor_frio"), (0, 0, 0), "-y", 32)
    lens.rotation_euler = (math.radians(90 - 35), 0, 0)
    lens.location = (0, .02 - .15 * math.cos(math.radians(35)), .26 + .15 * math.sin(math.radians(35)))
    d = Vector((0, -math.cos(math.radians(35)), math.sin(math.radians(35))))
    fins = []
    for k in range(5):
        fin = torus("Aleta", (0, 0, 0), .044, .0025, black, "+z", 40, 6)
        fin.rotation_euler = (math.radians(90 - 35), 0, 0)
        fin.location = Vector((0, .02, .26)) + d * (.015 + .012 * k)
        fins.append(fin)
    merge("Aletas", fins)
    tube_path("Cable", [(0, .03, .24), (.03, .08, .18), (.06, .20, .02), (.20, .30, .01)], .004, M("plastico_negro"), vertices=8, bend=.05)


def solar_path_light():
    inox = M("inox_electro")
    lathe("Estaca", [(0, -.0), (.010, .03), (.018, .12), (0, .12)], M("plastico_negro"), segments=16)
    lathe("Columna", [(0, .12), (.03, .12), (.03, .42), (0, .42)], inox, segments=32)
    lathe("Difusor", [(.028, .42), (.034, .42), (.034, .50), (.028, .50)], M("difusor"), segments=32, closed=True)
    lathe("Sombrero", [(0, .50), (.06, .50), (.062, .51), (.05, .53), (0, .53)], inox, segments=40)
    box("Panel solar", (0, 0, .532), (.07, .07, .004), M("vidrio_negro"), bevel=.001)
    merge("Celdas", [box("Línea", (x, 0, .5342), (.001, .066, .0005), M("cromo"), bevel=0) for x in (-.017, 0, .017)])


def path_bollard():
    alu = M("acero_grafito")
    box("Placa", (0, 0, .006), (.18, .18, .012), alu, bevel=.002)
    body = box("Cuerpo", (0, 0, .31), (.12, .12, .60), alu, bevel=.008)
    cut(body, joined_cutter([cutter_box((0, 0, .50 + k * .025), size) for k in range(4) for size in ((.09, .20, .012), (.20, .09, .012))]))
    lathe("Fuente de luz", [(0, .48), (.045, .48), (.045, .58), (0, .58)], M("difusor"), segments=24)
    box("Tapa", (0, 0, .615), (.13, .13, .015), alu, bevel=.004)
    for x in (-.065, .065):
        for y in (-.065, .065):
            cylinder("Tornillo", (x, y, .013), .006, .004, M("cromo"), 6, bevel=.001)


def string_lights():
    wood = M("madera_exterior")
    span, top = 5.0, 2.60
    for x in (-span / 2, span / 2):
        box("Poste", (x, 0, top / 2), (.09, .09, top), wood, bevel=.004)
        box("Base", (x, 0, .04), (.30, .30, .08), M("hormigon"), bevel=.006)
        torus("Cáncamo", (x + (.06 if x < 0 else -.06), 0, top - .08), .015, .003, M("acero_galvanizado"), "+y", 16, 6)
    sag = .30
    cable = [(x, 0, top - .08 - sag * (1 - (2 * x / (span - .12)) ** 2)) for x in [-(span - .12) / 2 + (span - .12) * k / 40 for k in range(41)]]
    tube_path("Cable", cable, .004, M("plastico_negro"), vertices=8, bend=0)
    bulbs, sockets, filaments = [], [], []
    for k in range(1, 12):
        x = -(span - .12) / 2 + (span - .12) * k / 12
        z = top - .08 - sag * (1 - (2 * x / (span - .12)) ** 2)
        sockets.append(lathe("Portalámpara", [(0, 0), (.014, 0), (.014, .045), (0, .05)], M("plastico_negro"), (x, 0, z - .05)))
        bulbs.append(lathe("Lámpara", [(0, 0), (.02, .005), (.032, .03), (.03, .055), (.012, .07), (0, .072)], M("vidrio"), (x, 0, z - .05), "-z", 24))
        filaments.append(cylinder("Filamento", (x, 0, z - .095), .004, .03, M("difusor"), 8, bevel=0))
    merge("Portalámparas", sockets)
    merge("Lámparas", bulbs)
    merge("Filamentos", filaments)


def trail_camera():
    lathe("Tronco", [(0, 0), (.16, 0), (.15, 1.60), (0, 1.60)], M("corteza"), segments=32)
    cam_y = -.155
    body = box("Cámara", (0, cam_y - .05, 1.10), (.12, .09, .17), M("plastico_verde"), bevel=.015)
    box("Visera", (0, cam_y - .095, 1.17), (.11, .02, .015), M("plastico_negro"), bevel=.004)
    lathe("Lente", [(0, 0), (.016, 0), (.016, .006), (0, .008)], M("vidrio_negro"), (0, cam_y - .096, 1.13), "-y", 24)
    box("Sensor", (0, cam_y - .096, 1.07), (.05, .006, .025), M("vidrio_negro"), bevel=.006)
    merge("Leds infrarrojos", [cylinder("Led", (-.035 + i * .0175, cam_y - .097, 1.04 + j * .015), .005, .003, M("plastico_negro"), 8, AXES["-y"], bevel=0) for i in range(5) for j in range(2)])
    box("Cerradura", (.064, cam_y - .05, 1.10), (.012, .03, .03), M("acero_grafito"), bevel=.004)
    def strap(u, v):
        t = -math.pi * .95 + u * math.pi * 1.9
        r = .162
        return Vector((r * math.sin(t), r * math.cos(t) * (-1), 1.08 + v * .03))
    fabric("Correa", 40, 1, strap, M("plastico_negro"), .003, soft=False)


def solar_panel():
    alu = M("acero_cepillado")
    tilt = math.radians(30)
    W, H = 1.72, 1.13
    for x in (-.75, .75):
        box("Pie", (x, 0, .04), (.20, 1.10, .08), M("hormigon"), bevel=.006)
        rod("Pata trasera", (x, .40, .08), (x, .40, .08 + H * math.sin(tilt) * .95), .02, alu, 8)
        rod("Riel", (x, -.48, .10), (x, -.48 + H * math.cos(tilt), .10 + H * math.sin(tilt)), .02, alu, 8)
    center = Vector((0, -.48 + H / 2 * math.cos(tilt), .14 + H / 2 * math.sin(tilt)))
    parts = [box("Marco", (0, 0, 0), (W, H, .035), alu, bevel=.003)]
    glass = box("Vidrio", (0, 0, .018), (W - .03, H - .03, .002), M("vidrio_negro"), bevel=0)
    parts.append(glass)
    for i in range(1, 10):
        parts.append(box("Separación", (-W / 2 + .015 + i * (W - .03) / 10, 0, .0195), (.002, H - .03, .0005), M("cromo"), bevel=0))
    for j in range(1, 6):
        parts.append(box("Separación", (0, -H / 2 + .015 + j * (H - .03) / 6, .0195), (W - .03, .002, .0005), M("cromo"), bevel=0))
    for i in range(10):
        for b in (-1, 1):
            parts.append(box("Barra colectora", (-W / 2 + .015 + (i + .5) * (W - .03) / 10 + b * .04, 0, .0196), (.0012, H - .03, .0004), M("cromo"), bevel=0))
    parts.append(box("Caja de conexión", (0, .30, -.03), (.12, .08, .03), M("plastico_negro"), bevel=.006))
    panel = merge("Panel", parts)
    bpy.context.view_layer.update()
    panel.rotation_euler.x = tilt
    panel.location = center
    tube_path("Cable", [(.05, .40, .55), (.10, .45, .30), (.20, .45, .02), (.60, .45, .02)], .004, M("plastico_negro"), vertices=8, bend=.05)


def _gym_post(x, y, h, mat):
    parts = [lathe("Poste", [(0, 0), (.057, 0), (.057, h - .02), (.05, h), (0, h)], mat, (x, y, 0), segments=32),
             lathe("Base", [(0, 0), (.12, 0), (.12, .015), (.06, .03), (0, .03)], mat, (x, y, 0), segments=32)]
    return merge("Poste", parts)


def situp_bench():
    green, yellow = M("pintura_verde"), M("pintura_amarilla")
    a = math.radians(22)
    L = 1.60
    for s in (-1, 1):
        rod("Larguero", (s * .22, -.75, .20), (s * .22, -.75 + L * math.cos(a), .20 + L * math.sin(a)), .03, green, 16)
        rod("Pata delantera", (s * .22, -.70, 0), (s * .22, -.70, .21), .03, green, 16)
        rod("Pata trasera", (s * .22, .70, 0), (s * .22, .70, .20 + (.70 + .75) * math.tan(a)), .03, green, 16)
    board = box("Tabla", (0, -.75 + L / 2 * math.cos(a), .25 + L / 2 * math.sin(a)), (.40, L - .10, .04), M("plastico_negro"), bevel=.012)
    board.rotation_euler.x = a
    yb, zb = -.75 + 1.50 * math.cos(a), .20 + 1.50 * math.sin(a) + .20
    rod("Barra de pies", (-.30, yb, zb), (.30, yb, zb), .022, yellow, 16)
    for s in (-1, 1):
        rod("Soporte de barra", (s * .22, yb, zb - .18), (s * .22, yb, zb), .022, yellow, 12)
        cylinder("Rodillo", (s * .12, yb, zb), .045, .14, M("caucho"), 24, AXES["+x"], bevel=.01)
    _plate("Instrucciones", .55, -.20, .90, .35, .25, "ABDOMINALES", "15 REPETICIONES\nX 3 SERIES")
    rod("Poste del cartel", (.55, -.18, 0), (.55, -.18, .78), .025, green, 12)


def pullup_bars():
    green, yellow = M("pintura_verde"), M("pintura_amarilla")
    hs = (2.10, 2.40, 2.10)
    xs = (-1.1, 0, 1.1)
    for x, h in zip(xs, hs):
        _gym_post(x, 0, h + .05, green)
        lathe("Tapón", [(0, 0), (.06, 0), (.04, .04), (0, .05)], yellow, (x, 0, h + .05))
    rod("Barra", (-1.1, 0, 1.90), (0, 0, 1.90), .016, yellow, 16)
    rod("Barra", (0, 0, 2.30), (1.1, 0, 2.30), .016, yellow, 16)
    _plate("Instrucciones", 1.40, -.10, 1.40, .35, .25, "DOMINADAS", "TOMAR LA BARRA\nY SUBIR EL MENTÓN")
    rod("Poste del cartel", (1.40, -.08, 0), (1.40, -.08, 1.28), .025, green, 12)


def exercise_bike():
    green, yellow = M("pintura_verde"), M("pintura_amarilla")
    box("Placa base", (0, 0, .01), (.50, 1.10, .02), green, bevel=.004)
    tube_path("Bastidor", [(0, -.40, .02), (0, -.20, .45), (0, .10, .55), (0, .35, .75)], .04, yellow, vertices=16, bend=.12)
    rod("Columna del asiento", (0, .35, .75), (0, .38, .90), .03, yellow, 12)
    loft("Asiento", [(0, .40, .90, .14, .16, 3), (0, .40, .96, .13, .15, 3)], M("caucho"), count=32)
    tube_path("Manillar", [(0, -.20, .45), (0, -.30, .95), (0, -.25, 1.05)], .03, yellow, vertices=12, bend=.08)
    rod("Manubrio", (-.25, -.25, 1.05), (.25, -.25, 1.05), .02, yellow, 12)
    for s in (-1, 1):
        lathe("Puño", [(0, 0), (.025, 0), (.025, .10), (0, .10)], M("caucho"), (s * .20, -.25, 1.05), "+x" if s > 0 else "-x", 16)
        lathe("Cubierta del volante", [(0, 0), (.20, 0), (.20, .03), (0, .03)], green, (s * .03, -.05, .42), "+x" if s > 0 else "-x", 40)
        tube_path("Biela", [(s * .07, -.05, .42), (s * .07, .05, .32)], .015, M("acero_grafito"), vertices=8, bend=0)
        box("Pedal", (s * .14, .05, .32), (.10, .12, .025), M("caucho"), bevel=.006)
    _plate("Instrucciones", 0, -.28, 1.18, .20, .12, "BICICLETA", "", 0)


def elliptical():
    green, yellow = M("pintura_verde"), M("pintura_amarilla")
    _gym_post(0, 0, 1.30, green)
    rod("Eje", (-.30, 0, 1.10), (.30, 0, 1.10), .03, yellow, 16)
    for s in (-1, 1):
        x = s * .25
        rod("Brazo", (x, 0, 1.10), (x, -.15, .25), .025, yellow, 12)
        rod("Manija", (x, 0, 1.10), (x, .08, 1.55), .022, yellow, 12)
        lathe("Puño", [(0, 0), (.026, 0), (.026, .14), (0, .14)], M("caucho"), (x, .08, 1.42), segments=16)
        tube_path("Biela", [(x, -.15, .25), (x, .30, .20), (x, .55, .40)], .02, yellow, vertices=10, bend=.05)
        box("Pedal", (x, .10, .26), (.14, .32, .03), M("caucho"), bevel=.006)
        lathe("Volante", [(0, 0), (.16, 0), (.16, .03), (0, .03)], green, (s * .10, .55, .40), "+x" if s > 0 else "-x", 32)
    rod("Eje trasero", (-.12, .55, .40), (.12, .55, .40), .025, green, 12)
    rod("Soporte trasero", (0, .55, .40), (0, .55, 0), .05, green, 16)
    _plate("Instrucciones", 0, -.07, 1.40, .28, .16, "ELÍPTICO", "")


def stepper():
    green, yellow = M("pintura_verde"), M("pintura_amarilla")
    _gym_post(0, .30, 1.20, green)
    rod("Manillar", (-.30, .25, 1.15), (.30, .25, 1.15), .025, yellow, 16)
    for s in (-1, 1):
        rod("Brazo de manillar", (s * .30, .25, 1.15), (s * .30, .05, 1.10), .022, yellow, 12)
        lathe("Puño", [(0, 0), (.026, 0), (.026, .12), (0, .12)], M("caucho"), (s * .30, .05, 1.10), "-y", 16)
        rod("Brazo de pedal", (s * .14, .28, .45), (s * .14, -.25, .20 + (.08 if s > 0 else 0)), .025, yellow, 12)
        box("Pedal", (s * .14, -.28, .21 + (.08 if s > 0 else 0)), (.13, .22, .03), M("caucho"), bevel=.006)
    rod("Eje", (-.20, .28, .45), (.20, .28, .45), .025, green, 12)
    lathe("Amortiguador", [(0, 0), (.02, 0), (.02, .25), (0, .25)], M("plastico_negro"), (.14, .10, .10), segments=16)
    _plate("Instrucciones", 0, .23, 1.30, .28, .16, "ESCALADORA", "")


def shoulder_wheel():
    green, yellow = M("pintura_verde"), M("pintura_amarilla")
    _gym_post(0, 0, 1.60, green)
    box("Cabezal", (0, 0, 1.45), (.30, .14, .14), green, bevel=.012)
    for s in (-1, 1):
        x = s * .20
        rod("Eje", (0, 0, 1.45), (x, 0, 1.45), .025, yellow, 12)
        torus("Rueda", (x, 0, 1.45), .32, .02, yellow, "+x", 64, 8)
        merge("Rayos", [rod("Rayo", (x, 0, 1.45), (x, .32 * math.cos(t), 1.45 + .32 * math.sin(t)), .012, yellow, 8) for t in [k * math.tau / 6 for k in range(6)]])
        lathe("Maza", [(0, 0), (.06, 0), (.06, .05), (0, .05)], green, (x, 0, 1.45), "+x" if s > 0 else "-x", 24)
        rod("Perilla", (x, .32 * math.cos(.7), 1.45 + .32 * math.sin(.7)), (x + s * .10, .32 * math.cos(.7), 1.45 + .32 * math.sin(.7)), .018, M("caucho"), 12)
    _plate("Instrucciones", 0, -.08, 1.08, .28, .16, "RUEDA DE HOMBROS", "")


def stretching_station():
    green, yellow = M("pintura_verde"), M("pintura_amarilla")
    xs = (-.9, 0, .9)
    for x in xs:
        _gym_post(x, 0, 1.40, green)
    for z in (.60, .95, 1.30):
        rod("Barra", (-.9, 0, z), (.9, 0, z), .02, yellow, 16)
    rod("Apoyo de pierna", (-.9, -.35, .45), (-.9, 0, .45), .02, yellow, 12)
    rod("Apoyo de pierna", (.9, -.35, .75), (.9, 0, .75), .02, yellow, 12)
    _plate("Instrucciones", 0, -.06, 1.60, .50, .25, "ELONGACIÓN", "MANTENER 20 SEGUNDOS\nSIN REBOTE")
    rod("Soporte del cartel", (0, -.03, 1.40), (0, -.03, 1.48), .015, green, 8)


def playground_slide():
    green, yellow, chute = M("pintura_verde"), M("pintura_amarilla"), M("plastico_azul")
    H = 1.20
    for x in (-.40, .40):
        for y in (-.40, .40):
            _gym_post(x, y, H + 1.0, green)
    box("Plataforma", (0, 0, H), (.86, .86, .05), M("plastico_negro"), bevel=.008)
    for y in (-.40, .40):
        rod("Baranda", (-.40, y, H + .80), (.40, y, H + .80), .022, yellow, 12)
        rod("Baranda", (-.40, y, H + .45), (.40, y, H + .45), .018, yellow, 12)
    # Escalera por −X.
    for s in (-1, 1):
        rod("Larguero de escalera", (-.43, s * .25, H + .02), (-1.15, s * .25, 0), .025, yellow, 12)
    merge("Peldaños", [rod("Peldaño", (-.43 - .72 * k / 5, -.25, H * (1 - k / 5)), (-.43 - .72 * k / 5, .25, H * (1 - k / 5)), .018, yellow, 12) for k in range(1, 5)])
    # Tobogán en canal por +X.
    path = [(.43, 0, H + .02), (.70, 0, H - .05), (1.90, 0, .45), (2.40, 0, .30), (2.80, 0, .28)]
    prof = [(-.28, .00), (-.28, .22), (-.25, .22), (-.25, .03), (.25, .03), (.25, .22), (.28, .22), (.28, 0)]
    sweep("Tobogán", path, [(-a, b) for a, b in prof], chute, up=(0, 0, 1))
    for x in (1.90, 2.70):
        rod("Pata del tobogán", (x, -.20, 0), (x, -.20, .28 if x > 2 else .44), .025, green, 12)
        rod("Pata del tobogán", (x, .20, 0), (x, .20, .28 if x > 2 else .44), .025, green, 12)
    box("Techo", (0, 0, H + 1.02), (.95, .95, .04), M("plastico_naranja"), bevel=.012)


def seesaw():
    green, yellow = M("pintura_verde"), M("pintura_amarilla")
    box("Placa", (0, 0, .01), (.50, .40, .02), green, bevel=.004)
    for s in (-1, 1):
        rod("Pata", (0, s * .15, .02), (0, s * .08, .45), .03, green, 12)
    rod("Eje", (0, -.12, .45), (0, .12, .45), .025, yellow, 12)
    tilt = math.radians(9)
    beam = box("Viga", (0, 0, .50), (3.0, .10, .08), yellow, bevel=.012)
    for x in (-1.25, 1.25):
        loft("Asiento", [(x, 0, .545, .18, .14, 3), (x, 0, .575, .17, .13, 3)], M("plastico_azul"), count=32)
        tube_path("Manija", [(x + (.25 if x < 0 else -.25), -.10, .54), (x + (.25 if x < 0 else -.25), -.10, .80), (x + (.25 if x < 0 else -.25), .10, .80), (x + (.25 if x < 0 else -.25), .10, .54)], .015, green, vertices=10, bend=.04)
    bpy.context.view_layer.update()
    pivot_m = Matrix.Translation((0, 0, .50)) @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Translation((0, 0, -.50))
    for o in [o for o in bpy.context.scene.objects if o.name.startswith(("Viga", "Asiento", "Manija"))]:
        o.matrix_world = pivot_m @ o.matrix_world
    for x in (-1.25, 1.25):
        lathe("Tope de caucho", [(0, 0), (.10, 0), (.11, .03), (.10, .06), (0, .06)], M("caucho"), (x, 0, 0), segments=32)


def rope_climber():
    rope = M("soga")
    H, R, n = 3.0, 1.9, 8
    lathe("Mástil", [(0, 0), (.06, 0), (.06, H), (0, H + .02)], M("pintura_amarilla"), segments=24)
    lathe("Remate", [(0, 0), (.10, 0), (.08, .08), (0, .12)], M("pintura_verde"), (0, 0, H), segments=24)
    anchors = [Vector((R * math.cos(k * math.tau / n), R * math.sin(k * math.tau / n), .05)) for k in range(n)]
    top = Vector((0, 0, H - .05))
    ropes = []
    for a in anchors:
        ropes.append(rod("Cuerda radial", a, top, .012, rope, 8))
        lathe("Anclaje", [(0, 0), (.10, 0), (.10, .05), (0, .05)], M("hormigon"), (a.x, a.y, 0), segments=16)
    for f in (.18, .34, .50, .66, .80):
        ring = [a.lerp(top, f) for a in anchors]
        ropes.append(tube_path("Cuerda anular", ring + [ring[0]], .010, rope, vertices=8, bend=0))
        for p in ring:
            ropes.append(sphere("Nudo", tuple(p), .022, M("plastico_negro"), segments=8))
    merge("Red de cuerdas", ropes)


def sandbox():
    wood = M("madera_exterior")
    S = 2.5
    for s in (-1, 1):
        box("Borde", (0, s * (S / 2), .15), (S + .10, .10, .30), wood, bevel=.006)
        box("Borde", (s * (S / 2), 0, .15), (.10, S - .10, .30), wood, bevel=.006)
        box("Asiento", (0, s * (S / 2 + .05), .315), (S + .30, .30, .03), wood, bevel=.004)
        box("Asiento", (s * (S / 2 + .05), 0, .315), (.30, S - .30, .03), wood, bevel=.004)
    bm = bmesh.new()
    rng = random.Random(479)
    n = 30
    grid = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            x, y = -S / 2 + .05 + (S - .10) * i / n, -S / 2 + .05 + (S - .10) * j / n
            z = .22 + .05 * noise.noise(Vector((x * 1.3, y * 1.3, 4.79))) + .03 * math.exp(-((x - .4) ** 2 + (y + .3) ** 2) / .08)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(n):
        for j in range(n):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    sand = _mesh_obj("Arena", bm, M("arena"))
    mod = sand.modifiers.new("Espesor", "SOLIDIFY")
    mod.thickness, mod.offset = .20, -1
    lathe("Balde", [(0, 0), (.08, 0), (.10, .14), (.095, .14), (.075, .006), (0, .006)], M("plastico_naranja"), (.40, -.30, .25), segments=32)
    tube_path("Asa del balde", [(.30, -.30, .38), (.40, -.30, .45), (.50, -.30, .38)], .004, M("plastico_naranja"), vertices=6, bend=.05)
    def sand_z(x, y):
        return .22 + .05 * noise.noise(Vector((x * 1.3, y * 1.3, 4.79))) + .03 * math.exp(-((x - .4) ** 2 + (y + .3) ** 2) / .08)
    px, py = -.30, .35
    pala = extrude_y("Pala", [(-.045, -.06), (.045, -.06), (.04, .05), (.012, .07), (-.012, .07), (-.04, .05)], -.003, .003, M("plastico_azul"), bevel=.002)
    pala.rotation_euler = (math.pi / 2 - math.radians(6), 0, .6)
    pala.location = (px, py, sand_z(px, py) + .006)
    u = Vector((-math.sin(.6), math.cos(.6), 0))
    a, b = Vector((px, py, 0)) + u * .07, Vector((px, py, 0)) + u * .24
    rod("Mango de la pala", (a.x, a.y, sand_z(px, py) + .014), (b.x, b.y, sand_z(b.x, b.y) + .010), .009, M("plastico_azul"), 12)


def kids_zipline():
    green, yellow = M("pintura_verde"), M("pintura_amarilla")
    span = 8.0
    H0, H1 = 2.60, 2.10
    for x, h in ((0, H0), (span, H1)):
        for y in (-.60, .60):
            rod("Pata", (x - .30 * (1 if x == 0 else -1) * 0, y, 0), (x, 0, h), .05, green, 16)
        rod("Travesaño", (x, -.30, h * .5), (x, .30, h * .5), .03, green, 12)
    box("Plataforma", (.55, 0, .80), (.80, .80, .05), M("madera_exterior"), bevel=.006)
    for x in (.20, .90):
        for y in (-.35, .35):
            rod("Poste de plataforma", (x, y, 0), (x, y, .80), .035, green, 12)
    merge("Escalones", [box("Escalón", (.55, -.525 - .25 * k, .80 - .20 * (k + 1)), (.70, .25, .04), M("madera_exterior"), bevel=.004) for k in range(3)])
    for x in (.21, .89):
        rod("Larguero de escalones", (x, -.40, .80), (x, -1.20, 0), .025, green, 12)
    cable = [Vector((0, 0, H0 - .05)), Vector((span, 0, H1 - .05))]
    sag = .15
    pts = [cable[0].lerp(cable[1], t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in [k / 30 for k in range(31)]]
    tube_path("Cable", [tuple(p) for p in pts], .006, M("acero_galvanizado"), vertices=8, bend=0)
    t = .86
    pc = cable[0].lerp(cable[1], t) - Vector((0, 0, sag * 4 * t * (1 - t)))
    box("Carro", (pc.x, 0, pc.z - .04), (.22, .05, .10), yellow, bevel=.01)
    for dx in (-.06, .06):
        cylinder("Polea", (pc.x + dx, 0, pc.z), .025, .03, M("plastico_negro"), 20, AXES["+y"], bevel=.004)
    tube_path("Cuerda", [(pc.x, 0, pc.z - .09), (pc.x, 0, .45)], .012, M("soga"), vertices=10, bend=0)
    lathe("Asiento", [(0, 0), (.17, 0), (.17, .03), (.15, .045), (0, .05)], M("plastico_naranja"), (pc.x, 0, .40), segments=40)
    pe = cable[0].lerp(cable[1], .93) - Vector((0, 0, sag * 4 * .93 * .07))
    lathe("Tope", [(0, 0), (.06, 0), (.06, .30), (0, .30)], M("caucho"), (pe.x - .15, 0, pe.z), "+x", 20)


BUILDERS = {
    401: park_gate, 404: gravel_path, 405: boardwalk, 407: garden_bridge, 408: landscape_steps, 409: rope_barrier,
    410: park_bench, 412: public_grill, 413: park_bin, 414: organic_bin, 415: drinking_fountain, 416: bottle_filler,
    417: toilet_block, 418: baby_changer, 419: botanic_pergola, 420: viewpoint, 421: bird_hide, 422: watch_tower,
    423: public_telescope,
    # PR-K2 (paso 29).
    426: abstract_sculpture, 427: sundial, 428: vertical_garden, 429: flower_bed, 430: rose_garden, 431: ornamental_pond,
    432: water_lily, 433: splash_pad, 434: cascade, 435: stream, 436: stone_bridge, 440: nest_box, 441: insect_hotel,
    442: beehive, 443: bird_feeder, 444: bird_waterer, 445: bird_bath, 446: ranger_station, 447: tool_shed,
    448: fertilizer_spreader, 449: wheelbarrow,
    # PR-K3 (paso 30).
    451: garden_rake, 452: garden_hoe, 453: pruning_shears, 454: lawn_mower, 455: leaf_blower, 457: community_compost,
    458: rain_tank, 459: irrigation_controller, 460: drip_line, 461: garden_spotlight, 462: solar_path_light,
    463: path_bollard, 464: string_lights, 465: trail_camera, 466: solar_panel, 467: situp_bench, 468: pullup_bars,
    469: exercise_bike, 470: elliptical, 471: stepper, 472: shoulder_wheel, 473: stretching_station, 475: playground_slide,
    476: seesaw, 478: rope_climber, 479: sandbox, 480: kids_zipline,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
