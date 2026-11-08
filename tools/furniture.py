"""Lote PR-F: mobiliario interior (31 IDs). Metros, Z arriba, frente hacia −Y, apoyado en z = 0.

Mismo método que el piloto y que PR-D/E: piezas con bisel real, materiales fotoescaneados de pbr.py
(ambientCG 2K/4K, UV a escala real) y LOD por pbr.finalize_scene(). El sofá usa el tapizado del sillón
del piloto (interior.upholstered_pad: fuelle cosido, hundimiento y vivos). Primitivas de household.py.
"""
import math

import bpy
from mathutils import Vector

import pbr
from geo import box, cylinder, rod, tube_path, sphere, cushion, taper, ring
from household import (AXES, CUTTERS, lathe, loft, prism_x, poly, cutter_box, cutter, cut, merge, finish,
                       handle_bar, feet, slots, knob)
import interior

M = pbr.get

DESCRIPTIONS = {
    8: "Perchero de pie de roble de 1,78 m con fuste torneado, cuatro patas abiertas y ocho ganchos de acero grafito.",
    9: "Paragüero de acero de 0,24 m de diámetro y 0,50 m con bandeja de goteo y dos paraguas cerrados.",
    10: "Consola de recibidor de 1,00 × 0,32 × 0,80 m con tapa y cajón de roble, estructura de caño cuadrado y estante inferior.",
    19: "Par de cortinas de lino de 2,40 m de caída con pliegue ondulado, dobladillo y argollas.",
    20: "Barral de cortina de 2,00 m de acero grafito con dos soportes de pared, topes y terminales esféricos.",
    21: "Mosquitero de ventana de 1,00 × 1,20 m con marco de aluminio, malla de fibra de vidrio, escuadras y tiradores.",
    22: "Reja de ventana de 1,00 × 1,25 m de hierro pintado con barrotes de 16 mm, planchuelas y grapas de amure.",
    25: "Radiador de calefacción de aluminio de diez elementos (0,80 × 0,60 m) con válvula termostática, detentor y caños.",
    26: "Chimenea a leña de 1,60 × 0,50 × 2,60 m con frente revocado, hogar de ladrillo refractario, base de granito, repisa de roble y leños.",
    27: "Estufa a leña de chapa de 0,55 × 0,45 m con puerta vidriada, fuego visible, cenicero y caño de salida de 150 mm.",
    28: "Sofá de tres cuerpos de 2,10 m tapizado, con almohadones cosidos con vivo, apoyabrazos y patas de nogal.",
    36: "Alfombra de pelo de 2,00 × 1,40 m con orillo de lino grafito.",
    45: "Lámpara de pie de 1,62 m con base de mármol, fuste de acero, pantalla de lino y lámpara encendida.",
    69: "Silla de oficina giratoria con base de cinco rayos y ruedas, columna a gas, asiento y respaldo tapizados y apoyabrazos.",
    146: "Banco de espera de tres asientos sobre viga de acero, con apoyabrazos y patas en T.",
    158: "Mesa de reuniones de 2,40 × 1,10 m de roble con esquinas redondeadas, caballetes de acero y pasacables.",
    159: "Pizarra blanca de 1,80 × 1,20 m con marco de aluminio, bandeja, marcadores y borrador.",
    511: "Pupitre escolar doble de 1,20 × 0,50 m con tapa laminada, estructura de caño y bandeja portalibros.",
    512: "Mesa de laboratorio escolar de 1,80 × 0,75 m con mesada de resina negra, bacha, canilla de laboratorio y dos llaves de gas.",
    513: "Pizarra blanca sobre ruedas de 1,50 × 1,00 m, basculante, con bastidor de aluminio y cuatro ruedas con freno.",
    514: "Carro de medicación con seis cajones, bandeja superior con baranda, manija de empuje y ruedas.",
    515: "Camilla de examen articulada con tapizado de vinilo, respaldo regulable, estructura de acero y portarrollo de papel.",
    516: "Biombo hospitalario plegable de tres paneles de 0,55 × 1,75 m con marcos de acero, tela y ruedas.",
    517: "Soporte de suero de 2,00 m con base de cinco patas y ruedas, cuatro ganchos, bolsa de suero y guía.",
    518: "Archivador móvil de oficina de tres cajones con cerradura, tiradores y ruedas.",
    519: "Divisor acústico de escritorio de 1,40 × 0,60 m de fieltro con dos abrazaderas.",
    520: "Cabina de reunión individual de 1,00 × 1,00 × 2,20 m con puerta de vidrio, interior de fieltro acústico, mesa, banqueta y luz.",
    521: "Buzón de devolución de biblioteca de chapa con boca basculante, puerta con cerradura y leyenda.",
    522: "Atril de sala de conferencias de roble con tapa inclinada, micrófono de cuello flexible y zócalo.",
    523: "Torno de acceso trípode de acero inoxidable con brazos giratorios y lector de tarjetas con indicador.",
    524: "Ropero de vestuario deportivo de tres puertas de chapa esmaltada con ventilación, manijas y números.",
}


# --------------------------------------------------------------------------- utilidades

def text_mesh(name, body, location, size, mat, rotation=(math.pi / 2, 0, 0), depth=.001, font="C:/Windows/Fonts/arialbd.ttf"):
    """Texto en relieve convertido a malla (por defecto en el plano XZ, mirando a −Y)."""
    curve = bpy.data.curves.new(name, "FONT")
    curve.body, curve.size = body, size
    curve.font = bpy.data.fonts.load(font, check_existing=True)
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.extrude = depth / 2
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location, obj.rotation_euler = location, rotation
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.view_layer.objects.active
    obj.data.materials.append(mat)
    return obj


def caster(x, y, r=.025, brake=False):
    """Rueda giratoria: placa, horquilla y rueda de caucho."""
    parts = [box("Placa de rueda", (x, y, 2 * r + .012), (.045, .045, .004), M("acero_galvanizado"), bevel=.001),
             box("Horquilla", (x, y + .006, r + .006), (.026, .036, 2 * r + .01), M("plastico_negro"), bevel=.004),
             cylinder("Rueda", (x, y + .012, r), r, .02, M("caucho"), 32, AXES["+x"], bevel=.003)]
    if brake:
        parts.append(box("Freno", (x, y - .02, r * 1.3), (.02, .03, .006), M("esmalte_rojo"), bevel=.002))
    return parts


def square_tube(name, p0, p1, size, mat):
    """Caño cuadrado entre dos puntos (ejes alineados)."""
    a, b = Vector(p0), Vector(p1)
    d = b - a
    dims = [abs(d.x) + size, abs(d.y) + size, abs(d.z) + size]
    return box(name, (a + b) / 2, dims, mat, bevel=size * .18, segments=2)


def frame_rect(name, x0, x1, z0, z1, y, size, mat, depth=None):
    """Marco rectangular en el plano XZ (perfil de size × depth)."""
    d = depth or size
    parts = [box(name, ((x0 + x1) / 2, y, z0 + size / 2), (x1 - x0, d, size), mat, bevel=.002),
             box(name, ((x0 + x1) / 2, y, z1 - size / 2), (x1 - x0, d, size), mat, bevel=.002),
             box(name, (x0 + size / 2, y, (z0 + z1) / 2), (size, d, z1 - z0 - 2 * size + .002), mat, bevel=.002),
             box(name, (x1 - size / 2, y, (z0 + z1) / 2), (size, d, z1 - z0 - 2 * size + .002), mat, bevel=.002)]
    return merge(name, parts)


def pleated(name, width, height, mat, wave=.10, amp=.035, seed=0, nx=None, nz=48):
    """Paño de cortina: pliegues de paso y profundidad irregulares (como una tela real colgada de argollas),
    más juntos arriba, que se abren y ensanchan hacia el dobladillo, con espesor real."""
    import random
    rng = random.Random(int(seed * 1000) + 7)
    nx = nx or int(width / wave * 14)
    # Fase acumulada con paso variable: cada pliegue tiene su ancho y su profundidad.
    phases, amps, phase = [], [], 0.0
    folds = [(rng.uniform(.75, 1.3), rng.uniform(.6, 1.25)) for _ in range(int(width / wave) + 3)]
    for i in range(nx + 1):
        x = width * i / nx
        k = min(int(x / wave), len(folds) - 1)
        step, a = folds[k]
        phase += (2 * math.pi * (width / nx) / wave) / step
        phases.append(phase)
        amps.append(a)
    verts, faces = [], []
    for j in range(nz + 1):
        t = j / nz
        z = height * t
        open_factor = 1.0 + .45 * (1 - t) ** 1.5      # se abre hacia abajo
        for i in range(nx + 1):
            x = -width / 2 + width * i / nx
            y = amp * amps[i] * open_factor * math.sin(phases[i] + seed) + .006 * math.sin(5 * x + 2.3 * z + seed) * (1 - t)
            verts.append((x * (1 + .03 * (1 - t)), y, z))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    s = obj.modifiers.new("Espesor", "SOLIDIFY")
    s.thickness, s.offset = .0025, 0
    return obj


# --------------------------------------------------------------------------- recibidor y ventanas

def coat_rack():
    wood, metal = M("roble_natural"), M("acero_grafito")
    lathe("Fuste", [(0, .30), (.022, .30), (.022, 1.62), (.026, 1.64), (.026, 1.68), (.018, 1.70), (.024, 1.73), (.012, 1.78), (0, 1.785)], wood, segments=40)
    lathe("Anillo", [(0, .27), (.03, .27), (.032, .30), (.03, .33), (0, .33)], wood, segments=40)
    legs = []
    for k in range(4):
        t = k * math.pi / 2 + math.pi / 4
        legs.append(rod("Pata", (.02 * math.cos(t), .02 * math.sin(t), .30), (.30 * math.cos(t), .30 * math.sin(t), .015), .016, wood, 20))
        legs.append(sphere("Regatón", (.30 * math.cos(t), .30 * math.sin(t), .012), .012, M("caucho"), segments=16))
    merge("Patas", legs)
    hooks = []
    for k in range(8):
        t = k * math.pi / 4
        z = 1.66 if k % 2 == 0 else 1.50
        d = Vector((math.cos(t), math.sin(t), 0))
        base = Vector((0, 0, z))
        pts = [base + d * .02, base + d * .09 + Vector((0, 0, .02)), base + d * .13 + Vector((0, 0, .07))]
        hooks.append(tube_path("Gancho", pts, .005, metal, vertices=12, bend=.05))
        hooks.append(sphere("Remate de gancho", pts[-1], .009, metal, segments=16))
    merge("Ganchos", hooks)


def umbrella_stand():
    steel = M("acero_grafito")
    lathe("Cuerpo", [(.12, 0), (.12, .50), (.118, .50), (.118, .006), (0, .006), (0, 0)], steel, segments=64, closed=True)
    lathe("Aro superior", [(.112, .493), (.124, .493), (.124, .506), (.112, .506)], M("acero_cepillado"), segments=64, closed=True)
    lathe("Bandeja de goteo", [(0, .006), (.112, .006), (.112, .02), (.108, .02), (.108, .010), (0, .010)], M("plastico_negro"), segments=48)
    for i, (x, y, tilt, col) in enumerate(((-.03, .02, 8, "tapizado_pizarra"), (.04, -.02, -10, "lino_grafito"))):
        shaft_dir = Vector((math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt))))
        base = Vector((x, y, .02))
        parts = [rod("Regatón", base, base + shaft_dir * .03, .004, M("plastico_negro"), 12)]
        canopy = loft("Paraguas", [(0, 0, 0, .006, .006, 2), (0, 0, .05, .02, .02, .7), (0, 0, .30, .032, .032, .7), (0, 0, .56, .03, .03, .7), (0, 0, .60, .01, .01, 2)],
                      M(col), subsurf=1, count=48)
        canopy.location = base + shaft_dir * .03
        canopy.rotation_euler = (0, math.radians(tilt), 0)
        parts.append(canopy)
        top = base + shaft_dir * .63
        parts.append(rod("Caña", top, top + shaft_dir * .12, .0045, M("acero_cepillado"), 12))
        h = top + shaft_dir * .12
        parts.append(tube_path("Mango", [h, h + Vector((0, 0, .06)), h + Vector((.05, 0, .07)), h + Vector((.06, 0, .03))], .012, M("nogal"), vertices=16, bend=.025))
        merge(f"Paraguas {i + 1}", parts)


def console_table():
    wood, metal = M("roble_natural"), M("acero_grafito")
    box("Tapa", (0, 0, .7875), (1.0, .32, .025), wood, bevel=.003)
    box("Cajón", (0, 0, .715), (.90, .28, .11), wood, bevel=.002)
    box("Frente de cajón", (0, -.141, .715), (.88, .006, .095), wood, bevel=.0015)
    interior.bar_pull("Tirador", (0, -.144, .715), .16, M("acero_cepillado"))
    tubes = []
    for x in (-.48, .48):
        for y in (-.14, .14):
            tubes.append(square_tube("Pata", (x, y, 0), (x, y, .775), .02, metal))
        tubes.append(square_tube("Travesaño", (x, -.14, .15), (x, .14, .15), .02, metal))
    for y in (-.14, .14):
        tubes.append(square_tube("Larguero", (-.48, y, .66), (.48, y, .66), .02, metal))
    merge("Estructura", tubes)
    box("Estante", (0, 0, .17), (.94, .27, .02), wood, bevel=.002)
    feet([(x, y) for x in (-.48, .48) for y in (-.14, .14)], .009, .004, M("caucho"))


def curtains():
    fabric = M("lino_blanco")
    for i, x in enumerate((-.70, .70)):
        # Paso de 15 cm y 3 cm de profundidad: crestas redondeadas de ~2 cm de radio, como un pliegue ondulado real.
        panel = pleated("Paño de cortina", 1.30, 2.40, fabric, wave=.15, amp=.03, seed=i * 1.7, nx=int(1.30 / .15 * 32))
        panel.location = (x, 0, .01)
        panel["soft"] = True
        rings = []
        for k in range(14):
            rx = x - .62 + k * (1.24 / 13)
            rings.append(ring("Argolla", (0, 0, 0), .022, .0028, M("acero_grafito"), 24))
            rings[-1].rotation_euler = (math.pi / 2, 0, 0)
            rings[-1].location = (rx, 0, 2.445)
            rings.append(rod("Gancho", (rx, 0, 2.40), (rx, 0, 2.43), .0015, M("acero_grafito"), 8))
        merge(f"Argollas {i + 1}", rings)


def curtain_rod():
    metal = M("acero_grafito")
    rod("Barral", (-1.0, 0, .06), (1.0, 0, .06), .014, metal, 32)
    for s in (-1, 1):
        lathe("Terminal", [(0, 0), (.012, 0), (.018, .012), (.024, .03), (.018, .048), (0, .052)], metal, (s * 1.0, 0, .06), "+x" if s > 0 else "-x")
        lathe("Tope", [(.0145, 0), (.02, 0), (.02, .012), (.0145, .012)], metal, (s * .96, 0, .06), "+x", closed=True)
        x = s * .85
        parts = [lathe("Roseta de pared", [(0, 0), (.035, 0), (.035, .008), (.03, .012), (0, .012)], metal, (x, .11, .06), "-y"),
                 rod("Brazo", (x, .10, .06), (x, .0, .06), .007, metal, 16),
                 box("Abrazadera", (x, 0, .06), (.03, .036, .036), metal, bevel=.006)]
        merge("Soporte", parts)


def insect_screen():
    alu = M("acero_cepillado")
    frame_rect("Marco", -.50, .50, 0, 1.20, 0, .025, alu, depth=.02)
    box("Malla", (0, 0, .60), (.952, .0015, 1.152), M("malla"), bevel=0)
    corners = [box("Escuadra", (x, -.011, z), (.03, .004, .03), M("plastico_negro"), bevel=.003) for x in (-.4875, .4875) for z in (.0125, 1.1875)]
    tabs = [box("Tirador", (s * .52, -.006, .60), (.03, .008, .06), M("plastico_negro"), bevel=.003) for s in (-1, 1)]
    clips = [box("Traba", (0, .012, z), (.06, .006, .02), M("plastico_negro"), bevel=.002) for z in (.02, 1.18)]
    merge("Escuadras y tiradores", corners + tabs + clips)


def window_grille():
    iron = M("pintura_antracita")
    frame_rect("Marco de planchuela", -.50, .50, 0, 1.25, 0, .032, iron, depth=.008)
    merge("Planchuelas", [box("Planchuela", (0, 0, z), (.936, .008, .032), iron, bevel=.0015) for z in (.42, .83)])
    merge("Barrotes", [rod("Barrote", (x, 0, .03), (x, 0, 1.22), .008, iron, 20) for x in [-.40 + i * .1 for i in range(9)]])
    tabs = []
    for x in (-.50, .50):
        for z in (.20, 1.05):
            s = 1 if x > 0 else -1
            tabs.append(box("Grapa", (x + s * .032, .007, z), (.096, .006, .03), iron, bevel=.002))
            tabs.append(box("Grapa", (x + s * .077, .037, z), (.006, .066, .03), iron, bevel=.002))
    merge("Grapas de amure", tabs)


# --------------------------------------------------------------------------- calefacción

def radiator():
    white = M("esmalte_electro")
    elems = []
    for i in range(10):
        x = -.36 + i * .08
        elems.append(box("Elemento", (x, 0, .42), (.074, .08, .58), white, bevel=.01))
        for dx in (-.018, .018):
            elems.append(box("Aleta", (x + dx, -.045, .42), (.006, .012, .52), white, bevel=.0025))
        elems.append(box("Cabezal", (x, .0, .725), (.078, .07, .03), white, bevel=.012))
    merge("Cuerpo", elems)
    chrome = M("cromo")
    lathe("Válvula termostática", [(0, 0), (.016, 0), (.016, .03), (.026, .035), (.026, .08), (.02, .09), (0, .092)], chrome, (.44, .0, .14))
    knob("Cabezal termostático", (.44, 0, .235), .026, .05, M("plastico_blanco_liso"), "+z")
    lathe("Detentor", [(0, 0), (.015, 0), (.015, .05), (0, .05)], chrome, (-.44, 0, .14))
    merge("Caños", [rod("Caño", (x, 0, 0), (x, 0, .15), .0075, chrome, 16) for x in (-.44, .44)]
          + [rod("Conexión", (s * .40, 0, .17), (s * .44, 0, .17), .009, chrome, 16) for s in (-1, 1)]
          + [lathe("Roseta", [(0, 0), (.02, 0), (.02, .004), (0, .005)], chrome, (x, 0, 0)) for x in (-.44, .44)])
    merge("Soportes", [box("Soporte", (x, .06, .64), (.03, .04, .04), white, bevel=.004) for x in (-.24, .24)])


def fireplace():
    plaster = M("revoque")
    breast = box("Frente revocado", (0, .25, 1.30), (1.60, .50, 2.60), plaster, bevel=.008)
    cut(breast, cutter_box((0, .17, .70), (.90, .40, .66)))
    brick = M("ladrillo_viejo")
    box("Fondo del hogar", (0, .365, .70), (.90, .02, .66), brick, bevel=0)
    for s in (-1, 1):
        side = box("Lateral del hogar", (s * .44, .17, .70), (.02, .38, .66), brick, bevel=0)
        side.rotation_euler = (0, 0, s * math.radians(-6))
    box("Techo del hogar", (0, .17, 1.025), (.90, .40, .02), brick, bevel=0)
    box("Base de granito", (0, .06, .025), (1.80, .48, .05), M("granito"), bevel=.003)
    box("Piso del hogar", (0, .17, .375), (.88, .38, .02), brick, bevel=0)
    box("Repisa", (0, .0, 1.20), (1.70, .22, .09), M("roble_natural"), bevel=.004)
    grate = [box("Barra de parrilla", (x, .17, .41), (.012, .26, .012), M("fundicion"), bevel=.002) for x in [-.21 + i * .06 for i in range(8)]]
    grate += [box("Travesaño de parrilla", (0, y, .40), (.46, .012, .012), M("fundicion"), bevel=.002) for y in (.06, .28)]
    grate += [box("Pata de parrilla", (x, y, .39), (.012, .012, .03), M("fundicion"), bevel=.002) for x in (-.22, .22) for y in (.06, .28)]
    merge("Parrilla", grate)
    logs = []
    for k, (x, y, z, a, r) in enumerate(((-.08, .15, .46, 15, .055), (.10, .19, .46, -10, .05), (.0, .17, .55, 80, .045))):
        log = cylinder("Leño", (x, y, z), r, .42, M("madera_exterior"), 20, (0, math.radians(90), math.radians(a)), bevel=.008)
        logs.append(log)
    merge("Leños", logs)
    box("Brasas", (0, .17, .425), (.40, .20, .006), M("brasas"), bevel=0)


def wood_stove():
    steel = M("pintura_antracita")
    body = box("Cuerpo", (0, .225, .45), (.55, .45, .60), steel, bevel=.01)
    cut(body, cutter_box((0, .20, .47), (.40, .38, .34)))
    box("Fondo refractario", (0, .38, .47), (.40, .02, .34), M("ladrillo_viejo"), bevel=0)
    box("Piso refractario", (0, .21, .30), (.40, .34, .02), M("ladrillo_viejo"), bevel=0)
    for k, (x, a) in enumerate(((-.06, 12), (.07, -14))):
        cylinder("Leño", (x, .22, .345), .04, .30, M("madera_exterior"), 20, (math.radians(90), 0, math.radians(a)), bevel=.006)
    box("Brasas", (0, .22, .312), (.30, .20, .004), M("brasas"), bevel=0)
    frame_rect("Marco de puerta", -.24, .24, .27, .67, -.008, .045, steel, depth=.016)
    box("Vidrio de puerta", (0, -.006, .47), (.40, .005, .32), M("vidrio_gris"), bevel=.001)
    handle_bar("Manija", (.21, -.016, .40), (.21, -.016, .56), .035, .008, M("acero_cepillado"))
    knob("Regulador de aire", (-.18, -.016, .22), .014, .016, M("acero_cepillado"))
    box("Cenicero", (0, -.004, .19), (.42, .012, .07), steel, bevel=.004)
    box("Tapa superior", (0, .225, .755), (.57, .47, .012), steel, bevel=.004)
    for x in (-.24, .24):
        for y in (.03, .42):
            box("Pata", (x, y, .075), (.04, .04, .15), steel, bevel=.005)
    lathe("Collarín", [(.08, .76), (.09, .76), (.09, .80), (.08, .80)], steel, (0, .30, 0), closed=True)
    lathe("Caño de salida", [(.075, .76), (.077, .76), (.077, 2.20), (.075, 2.20)], steel, (0, .30, 0), closed=True, segments=48)
    rod("Regulador de tiro", (-.10, .30, 1.20), (.10, .30, 1.20), .005, steel, 12)


# --------------------------------------------------------------------------- living

def sofa3():
    m = interior.palette()
    box("Bastidor tapizado", (0, .02, .23), (2.10, .82, .22), m["fabric"], .036, segments=5)
    for x in (-.645, 0, .645):
        interior.upholstered_pad("Almohadón de asiento", (x, -.065, .416), (.625, .669, .154), m["fabric"], m["piping"], compression=.024)
        interior.upholstered_pad("Almohadón de respaldo", (x, .183, .705), (.615, .48, .166), m["fabric"], m["piping"],
                                 rotation=math.radians(78), compression=.014)
    cushion("Respaldo estructural", (0, .332, .673), (2.09, .18, .61), m["fabric"], .4)
    for side in (-1, 1):
        arm = cushion("Apoyabrazos", (side * .978, -.026, .495), (.145, .782, .328), m["fabric"], .45)
        for vertex in arm.data.vertices:
            vertex.co.z -= .014 * max(0, -vertex.co.y / .39) ** 2 * max(0, -side * vertex.co.x / .073)
        interior.arm_front_seam(arm, m["piping"])
    for x in (-.95, 0, .95):
        for y in (-.32, .32):
            leg = box("Pata cónica", (x, y, .06), (.05, .05, .12), m["dark"], .004)
            taper(leg, 2, .7)
            cylinder("Regatón", (x, y, .003), .016, .006, m["metal"], 16)


def rug():
    box("Alfombra", (0, 0, .006), (2.0, 1.4, .012), M("alfombra"), bevel=.004)
    border = [box("Orillo", (0, s * .69, .0065), (2.0, .022, .012), M("lino_grafito"), bevel=.003) for s in (-1, 1)]
    border += [box("Orillo", (s * .99, 0, .0065), (.022, 1.36, .012), M("lino_grafito"), bevel=.003) for s in (-1, 1)]
    merge("Orillo", border)


def floor_lamp():
    lathe("Base", [(0, 0), (.14, 0), (.142, .006), (.138, .028), (.12, .032), (0, .032)], M("marmol"), segments=64)
    rod("Fuste", (0, 0, .03), (0, 0, 1.36), .011, M("acero_cepillado"), 24)
    lathe("Portalámpara", [(0, 1.34), (.018, 1.34), (.018, 1.40), (0, 1.40)], M("plastico_negro"))
    sphere("Lámpara", (0, 0, 1.43), .03, M("difusor"), segments=24)
    lathe("Pantalla", [(.22, 1.30), (.19, 1.60), (.188, 1.60), (.218, 1.30)], M("lino_blanco"), segments=64, closed=True)
    merge("Araña", [rod("Rayo", (0, 0, 1.40), (.20 * math.cos(t), .20 * math.sin(t), 1.42), .002, M("acero_cepillado"), 8) for t in (0, 2.09, 4.19)])
    lathe("Difusor inferior", [(0, 1.31), (.205, 1.31), (.205, 1.312), (0, 1.312)], M("difusor"), segments=64)
    box("Interruptor de pie", (.25, -.10, .012), (.05, .03, .024), M("plastico_negro"), bevel=.006)
    tube_path("Cable", [(.10, .02, .004), (.18, -.05, .004), (.25, -.10, .004), (.40, -.18, .004)], .003, M("plastico_negro"), vertices=8, bend=.05)


def office_chair():
    black = M("plastico_negro")
    arms = []
    for k in range(5):
        t = k * math.tau / 5 + math.pi / 2
        end = Vector((.31 * math.cos(t), .31 * math.sin(t), .085))
        arm = rod("Rayo", (0, 0, .10), end, .016, black, 12)
        arms.append(arm)
        arms += caster(end.x, end.y, .025)
    merge("Base de cinco rayos", arms + [lathe("Cubo", [(0, .07), (.045, .07), (.045, .13), (0, .13)], black)])
    rod("Columna a gas", (0, 0, .12), (0, 0, .40), .024, M("cromo"), 32)
    lathe("Fuelle", [(0, .12), (.03, .12), (.03, .28), (0, .28)], black)
    box("Mecanismo", (0, .02, .42), (.22, .26, .05), black, bevel=.008)
    box("Palanca", (.14, -.04, .42), (.08, .015, .01), black, bevel=.004)
    cushion("Asiento", (0, -.01, .48), (.50, .48, .08), M("lino_grafito"), .45)
    box("Carcasa del asiento", (0, -.01, .445), (.48, .46, .02), black, bevel=.008)
    back = cushion("Respaldo", (0, .26, .80), (.46, .06, .55), M("lino_grafito"), .45)
    back.rotation_euler = (math.radians(-8), 0, 0)
    shell = box("Carcasa del respaldo", (0, .29, .80), (.47, .02, .56), black, bevel=.01)
    shell.rotation_euler = (math.radians(-8), 0, 0)
    tube_path("Brazo del respaldo", [(0, .10, .43), (0, .30, .43), (0, .32, .58)], .018, black, vertices=12, bend=.06)
    for s in (-1, 1):
        tube_path("Apoyabrazos", [(s * .21, .10, .44), (s * .27, .10, .44), (s * .27, .05, .64)], .014, black, vertices=12, bend=.04)
        box("Almohadilla", (s * .27, .02, .655), (.06, .24, .025), black, bevel=.01)


# --------------------------------------------------------------------------- edificio y oficina

def waiting_bench():
    steel = M("acero_grafito")
    box("Viga", (0, .05, .36), (1.95, .08, .06), steel, bevel=.004)
    for x in (-.80, .80):
        box("Pata", (x, .05, .18), (.06, .06, .33), steel, bevel=.004)
        box("Pie", (x, .05, .01), (.08, .55, .02), steel, bevel=.004)
    profile_pts = [(-.24, .43), (.18, .41), (.22, .44), (.24, .85), (.21, .85), (.19, .46), (.16, .44), (-.24, .46)]
    for k, x in enumerate((-.62, 0, .62)):
        seat = prism_x("Asiento", [(y, z) for y, z in profile_pts], .52, M("plastico_negro"), x=x, bevel=.008)
        merge("Soporte de asiento", [box("Soporte", (x, .05, .40), (.06, .30, .04), steel, bevel=.004)])
    for x in (-.93, -.31, .31, .93):
        arm = [box("Apoyabrazos", (x, -.02, .63), (.05, .32, .025), M("plastico_negro"), bevel=.008),
               box("Poste de apoyabrazos", (x, .08, .51), (.03, .03, .24), steel, bevel=.004)]
        merge("Apoyabrazos", arm)


def meeting_table():
    oak = M("roble_natural")
    top = loft("Tapa", [(0, 0, .72, 1.20, .55, 8), (0, 0, .75, 1.20, .55, 8)], oak, count=128)
    bevel = top.modifiers.new("Bisel", "BEVEL")
    bevel.width, bevel.segments, bevel.limit_method = .004, 2, "ANGLE"
    cut(top, cutter(lathe("Cortador", [(0, 0), (.04, 0), (.04, .05), (0, .05)], None, (0, 0, .71))))
    lathe("Pasacables", [(.034, .748), (.045, .748), (.045, .752), (.034, .752)], M("cromo"), closed=True)
    lathe("Tapa de pasacables", [(0, .742), (.034, .742), (.034, .746), (0, .746)], M("plastico_negro"))
    steel = M("acero_grafito")
    legs = []
    for x in (-.85, .85):
        legs += [square_tube("Caballete", (x, -.40, .02), (x, .40, .02), .04, steel), square_tube("Caballete", (x, -.40, .70), (x, .40, .70), .04, steel)]
        legs += [square_tube("Caballete", (x, y, .02), (x, y, .70), .04, steel) for y in (-.40, .40)]
    legs.append(square_tube("Viga", (-.85, 0, .62), (.85, 0, .62), .04, steel))
    merge("Estructura", legs)
    feet([(x, y) for x in (-.85, .85) for y in (-.40, .40)], .012, .004, M("caucho"))


def whiteboard_parts(w, h, z0, y=0.0, name="Pizarra"):
    alu = M("acero_cepillado")
    parts = [box(name, (0, y, z0 + h / 2), (w - .03, .012, h - .03), M("esmalte_electro"), bevel=.001),
             frame_rect("Marco", -w / 2, w / 2, z0, z0 + h, y - .002, .022, alu, depth=.02)]
    corners = [box("Esquinero", (x, y - .004, z), (.034, .022, .034), M("plastico_negro"), bevel=.006) for x in (-w / 2 + .01, w / 2 - .01) for z in (z0 + .01, z0 + h - .01)]
    parts.append(merge("Esquineros", corners))
    tray = prism_x("Bandeja", [(-.002, z0 - .005), (-.07, z0 - .01), (-.075, z0 + .005), (-.068, z0 + .007), (-.065, z0 - .003), (-.004, z0 + .004)], w * .6, alu, bevel=.0015)
    parts.append(tray)
    markers = []
    for k, color in enumerate(("esmalte_rojo", "esmalte_azul", "plastico_negro")):
        x = -.20 + k * .05
        markers.append(rod("Marcador", (x - .055, y - .045, z0 + .005), (x + .055, y - .045, z0 + .005), .009, M("plastico_blanco_liso"), 16))
        markers.append(rod("Tapa de marcador", (x + .055, y - .045, z0 + .005), (x + .08, y - .045, z0 + .005), .0095, M(color), 16))
    parts.append(merge("Marcadores", markers))
    eraser = [box("Borrador", (.12, y - .042, z0 + .018), (.13, .045, .03), M("plastico_negro"), bevel=.006),
              box("Fieltro de borrador", (.12, y - .042, z0 + .0015), (.125, .04, .006), M("fieltro_gris"), bevel=.002)]
    parts.append(merge("Borrador", eraser))
    return parts


def whiteboard():
    whiteboard_parts(1.80, 1.20, .02)


def school_desk():
    top = box("Tapa", (0, 0, .745), (1.20, .50, .025), M("roble_claro"), bevel=.003)
    box("Canto", (0, 0, .745), (1.204, .504, .02), M("plastico_negro"), bevel=.003)
    steel = M("acero_grafito")
    tubes = []
    for x in (-.55, .55):
        tubes.append(tube_path("Lateral", [(x, -.22, .01), (x, -.22, .73), (x, .22, .73), (x, .22, .01)], .013, steel, vertices=12, bend=.04))
        tubes.append(rod("Travesaño", (x, -.22, .12), (x, .22, .12), .011, steel))
    tubes.append(rod("Larguero", (-.55, .20, .25), (.55, .20, .25), .011, steel))
    merge("Estructura", tubes)
    shelf = box("Bandeja portalibros", (0, .02, .62), (1.06, .38, .004), steel, bevel=.001)
    merge("Laterales de bandeja", [box("Lateral de bandeja", (0, .21, .645), (1.06, .004, .05), steel, bevel=.001)]
          + [box("Lateral de bandeja", (s * .53, .02, .645), (.004, .38, .05), steel, bevel=.001) for s in (-1, 1)])
    feet([(x, y) for x in (-.55, .55) for y in (-.22, .22)], .014, .01, M("caucho"))


def lab_table():
    white = M("laca_blanca")
    box("Zócalo", (0, .36, .05), (1.76, .62, .10), M("pintura_equipo"), bevel=.002)
    cabinet = box("Gabinete", (0, .38, .48), (1.78, .70, .76), white, bevel=.002)
    for i, x in enumerate((-.66, -.22, .22, .66)):
        box("Puerta", (x, .02, .48), (.437, .02, .757), white, bevel=.0015)
        interior.bar_pull("Tirador", (x + (.17 if i % 2 else -.17), .01, .70), .12, M("acero_cepillado"), axis="z")
    top = box("Mesada de resina", (0, .375, .88), (1.80, .75, .025), M("plastico_negro"), bevel=.003)
    sink_c = loft("Cortador", [(.55, .40, .70, .18, .15, 6), (.55, .40, .90, .18, .15, 6)], None, count=64)
    cut(top, cutter(sink_c))
    cut(cabinet, sink_c)  # la tapa del gabinete también se abre para la bacha
    bowl = loft("Bacha", [(.55, .40, .70, .17, .14, 6), (.55, .40, .89, .18, .15, 6)], M("plastico_negro"), cap_top=False, count=64)
    s = bowl.modifiers.new("Espesor", "SOLIDIFY")
    s.thickness, s.offset = .004, 1
    lathe("Sopapa", [(0, 0), (.02, 0), (.02, .003), (0, .004)], M("acero_cepillado"), (.55, .40, .70))
    chrome = M("cromo")
    lathe("Base de canilla", [(0, 0), (.025, 0), (.022, .02), (0, .02)], chrome, (.55, .66, .8925))
    tube_path("Canilla de laboratorio", [(.55, .66, .90), (.55, .66, 1.20), (.55, .52, 1.20), (.55, .48, 1.12)], .009, chrome, vertices=16, bend=.06)
    for x in (.48, .62):
        knob("Llave de agua", (x, .66, .95), .012, .014, M("esmalte_azul") if x > .55 else M("esmalte_rojo"), "+z")
    for x in (-.60, -.30):
        lathe("Llave de gas", [(0, 0), (.015, 0), (.015, .07), (.01, .08), (0, .08)], chrome, (x, .68, .8925))
        rod("Pico de gas", (x, .68, .95), (x, .62, .95), .006, chrome)
        box("Palanca de gas", (x, .69, .975), (.012, .05, .008), M("esmalte_amarillo"), bevel=.003)


def mobile_whiteboard():
    alu = M("acero_cepillado")
    parts = whiteboard_parts(1.50, 1.00, .70, y=0.0)
    frame = [rod("Poste", (s * .80, 0, .10), (s * .80, 0, 1.90), .016, alu, 20) for s in (-1, 1)]
    frame += [rod("Travesaño", (-.80, 0, .30), (.80, 0, .30), .013, alu, 20)]
    for s in (-1, 1):
        frame.append(box("Pie", (s * .80, 0, .08), (.05, .60, .04), alu, bevel=.006))
        frame.append(cylinder("Pivote", (s * .77, 0, 1.20), .022, .03, M("plastico_negro"), 24, AXES["+x"], bevel=.004))
        for y in (-.27, .27):
            frame += caster(s * .80, y, .025, brake=y < 0)
    merge("Bastidor", frame)


def medication_cart():
    white = M("plastico_blanco_liso")
    box("Gabinete", (0, .02, .52), (.60, .46, .84), white, bevel=.02)
    heights = [.10, .10, .10, .16, .16, .18]
    z = .12
    fronts, handles = [], []
    for h in heights:
        fronts.append(box("Frente de cajón", (0, -.212, z + h / 2), (.54, .012, h - .006), white, bevel=.004))
        handles.append(box("Tirador", (0, -.22, z + h - .025), (.30, .012, .014), M("plastico_azul"), bevel=.004))
        z += h
    merge("Cajones", fronts)
    merge("Tiradores", handles)
    tray = box("Bandeja superior", (0, .02, .955), (.64, .50, .03), white, bevel=.008)
    rails = [box("Baranda", (0, s * .245, .99), (.64, .012, .04), white, bevel=.004) for s in (-1, 1)]
    rails += [box("Baranda", (s * .315, .02, .99), (.012, .48, .04), white, bevel=.004) for s in (-1, 1)]
    merge("Baranda", rails)
    handle_bar("Manija de empuje", (-.24, .25, .90), (.24, .25, .90), .06, .012, M("acero_cepillado"), axis="+y")
    lathe("Cerradura", [(0, 0), (.009, 0), (.009, .006), (0, .006)], M("cromo"), (.22, -.214, .90), "-y")
    box("Recipiente lateral", (.33, .02, .70), (.06, .30, .20), M("plastico_azul"), bevel=.01)
    wheels = []
    for x in (-.24, .24):
        for y in (-.17, .21):
            wheels += caster(x, y, .035, brake=y < 0)
    merge("Ruedas", wheels)


def exam_couch():
    steel, vinyl = M("acero_cepillado"), M("vinilo_turquesa")
    tubes = []
    for x in (-.80, .80):
        for y in (-.27, .27):
            tubes.append(rod("Pata", (x, y, .0), (x, y, .62), .015, steel, 20))
        tubes.append(rod("Travesaño", (x, -.27, .62), (x, .27, .62), .013, steel))
        tubes.append(rod("Travesaño bajo", (x, -.27, .12), (x, .27, .12), .013, steel))
    for y in (-.27, .27):
        tubes.append(rod("Larguero", (-.80, y, .62), (.80, y, .62), .013, steel))
    merge("Estructura", tubes)
    feet([(x, y) for x in (-.80, .80) for y in (-.27, .27)], .018, .012, M("caucho"))
    box("Tablero", (-.20, 0, .645), (1.24, .64, .02), M("contrachapado"), bevel=.002)
    cushion("Colchoneta", (-.20, 0, .695), (1.24, .64, .08), vinyl, .35)
    hinge = Vector((.42, 0, .66))
    back = cushion("Respaldo", (0, 0, 0), (.62, .64, .08), vinyl, .35)
    back.location = hinge + Vector((math.cos(math.radians(35)) * .31, 0, math.sin(math.radians(35)) * .31 + .04))
    back.rotation_euler = (0, math.radians(-35), 0)
    rod("Soporte del respaldo", (.55, 0, .63), (.60, 0, .80), .012, steel)
    merge("Portarrollo", [rod("Eje del portarrollo", (-.86, -.30, .70), (-.86, .30, .70), .006, steel),
                          box("Brazo del portarrollo", (-.84, -.30, .67), (.05, .01, .06), steel, bevel=.002),
                          box("Brazo del portarrollo", (-.84, .30, .67), (.05, .01, .06), steel, bevel=.002)])
    lathe("Rollo de papel", [(.018, -.28), (.05, -.28), (.05, .28), (.018, .28)], M("lino_blanco"), (-.86, 0, .70), "+y", closed=True)
    paper = box("Papel", (-.20, 0, .7365), (1.30, .50, .0008), M("lino_blanco"), bevel=0)


def folding_screen():
    steel, fabric = M("acero_cepillado"), M("lino_blanco")
    angles = (30, -30, 30)
    x = -.80
    for k, a in enumerate(angles):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        p0 = Vector((x, 0, 0)) if k == 0 else start
        p1 = p0 + d * .55
        parts = [rod("Montante", p0 + Vector((0, 0, .08)), p0 + Vector((0, 0, 1.80)), .012, steel),
                 rod("Montante", p1 + Vector((0, 0, .08)), p1 + Vector((0, 0, 1.80)), .012, steel),
                 rod("Travesaño", p0 + Vector((0, 0, 1.80)), p1 + Vector((0, 0, 1.80)), .012, steel),
                 rod("Travesaño", p0 + Vector((0, 0, .25)), p1 + Vector((0, 0, .25)), .012, steel)]
        cloth = box("Tela", ((p0 + p1) / 2) + Vector((0, 0, 1.025)), (.52, .003, 1.50), fabric, bevel=.0005)
        cloth.rotation_euler = (0, 0, math.radians(a))
        parts.append(cloth)
        for p in (p0, p1):
            parts += caster(p.x, p.y, .03)
        merge(f"Panel {k + 1}", parts)
        start = p1 + d * .02


def iv_pole():
    chrome = M("cromo")
    base = [lathe("Cubo", [(0, .06), (.035, .06), (.035, .12), (0, .12)], chrome)]
    for k in range(5):
        t = k * math.tau / 5
        end = Vector((.28 * math.cos(t), .28 * math.sin(t), .075))
        base.append(rod("Pata", (0, 0, .09), end, .012, chrome))
        base += caster(end.x, end.y, .025)
    merge("Base", base)
    rod("Columna", (0, 0, .12), (0, 0, 1.30), .0125, chrome, 24)
    rod("Columna superior", (0, 0, 1.25), (0, 0, 2.00), .0095, chrome, 24)
    lathe("Perilla de altura", [(.0125, 1.27), (.03, 1.27), (.03, 1.31), (.0125, 1.31)], M("plastico_negro"), closed=True)
    hooks = []
    for k in range(4):
        t = k * math.pi / 2
        d = Vector((math.cos(t), math.sin(t), 0))
        pts = [Vector((0, 0, 1.98)), d * .10 + Vector((0, 0, 1.98)), d * .13 + Vector((0, 0, 2.02)), d * .12 + Vector((0, 0, 2.05))]
        hooks.append(tube_path("Gancho", pts, .004, chrome, vertices=12, bend=.02))
    merge("Ganchos", hooks)
    bag = loft("Bolsa de suero", [(.10, 0, 1.70, .006, .006, 2), (.10, 0, 1.73, .055, .012, 2.5), (.10, 0, 1.90, .06, .016, 3), (.10, 0, 1.96, .05, .006, 2)], M("vidrio"), subsurf=1, count=32)
    loft("Solución", [(.10, 0, 1.735, .05, .009, 2.5), (.10, 0, 1.85, .055, .012, 3)], M("agua"), count=32)
    rod("Colgador de bolsa", (.10, 0, 1.96), (.10, 0, 2.00), .002, M("plastico_blanco_liso"), 8)
    lathe("Cámara de goteo", [(0, 1.60), (.008, 1.60), (.009, 1.66), (.006, 1.70), (0, 1.70)], M("vidrio"), (.10, 0, 0))
    tube_path("Guía de suero", [(.10, 0, 1.60), (.10, -.02, 1.30), (.14, -.06, 1.10), (.20, -.04, 1.20)], .002, M("vidrio"), vertices=6, bend=.08)


def file_pedestal():
    steel = M("acero_grafito")
    box("Gabinete", (0, .02, .32), (.40, .54, .56), steel, bevel=.004)
    for z, h in ((.535, .11), (.405, .13), (.18, .29)):
        box("Frente de cajón", (0, -.252, z), (.39, .015, h - .006), steel, bevel=.003)
        interior.bar_pull("Tirador", (0, -.26, z + h / 2 - .03), .14, M("acero_cepillado"))
    lathe("Cerradura", [(0, 0), (.009, 0), (.009, .005), (0, .005)], M("cromo"), (.15, -.26, .575), "-y")
    wheels = []
    for x in (-.16, .16):
        for y in (-.22, .25):
            wheels += caster(x, y, .022)
    merge("Ruedas", wheels)


def desk_divider():
    panel = box("Panel de fieltro", (0, 0, .40), (1.40, .025, .60), M("fieltro_gris"), bevel=.011)
    clamps = []
    for x in (-.45, .45):
        clamps += [box("Abrazadera", (x, 0, .10), (.04, .045, .02), M("acero_grafito"), bevel=.004),
                   box("Abrazadera", (x, .03, .05), (.04, .012, .11), M("acero_grafito"), bevel=.003),
                   box("Abrazadera", (x, .055, .0), (.04, .06, .012), M("acero_grafito"), bevel=.003),
                   box("Abrazadera", (x, -.03, .07), (.04, .012, .07), M("acero_grafito"), bevel=.003)]
        clamps.append(rod("Tornillo", (x, .055, -.05), (x, .055, .0), .004, M("cromo"), 12))
        clamps.append(cylinder("Perilla", (x, .055, -.055), .012, .01, M("plastico_negro"), 20, bevel=.002))
    merge("Abrazaderas", clamps)


def phone_booth():
    shell_mat = M("laca_blanca")
    shell = box("Cabina", (0, .50, 1.11), (1.00, 1.00, 2.16), shell_mat, bevel=.01)
    cut(shell, cutter_box((0, .47, 1.11), (.92, .90, 2.06)))
    cut(shell, cutter_box((0, -.02, 1.07), (.80, .20, 1.96)))
    felt = M("fieltro_azul")
    box("Fieltro fondo", (0, .915, 1.11), (.92, .01, 2.06), felt, bevel=0)
    for s in (-1, 1):
        box("Fieltro lateral", (s * .455, .47, 1.11), (.01, .90, 2.06), felt, bevel=0)
    box("Piso", (0, .47, .087), (.92, .90, .01), M("alfombra"), bevel=0)
    frame_rect("Marco de puerta", -.40, .40, .09, 2.05, .0, .03, M("acero_grafito"), depth=.03)
    box("Puerta de vidrio", (0, -.01, 1.07), (.76, .01, 1.92), M("vidrio"), bevel=.002)
    handle_bar("Manija de puerta", (.32, -.015, .70), (.32, -.015, 1.40), .045, .012, M("acero_grafito"))
    box("Mesa", (0, .80, .75), (.88, .22, .03), M("roble_natural"), bevel=.003)
    lathe("Asiento de banqueta", [(0, .62), (.18, .62), (.18, .66), (0, .66)], M("fieltro_gris"), (0, .45, 0), segments=48)
    rod("Columna de banqueta", (0, .45, .10), (0, .45, .62), .02, M("acero_grafito"))
    lathe("Base de banqueta", [(0, .095), (.20, .095), (.20, .11), (0, .11)], M("acero_grafito"), (0, .45, 0))
    box("Luz de techo", (0, .47, 2.135), (.60, .40, .008), M("difusor_frio"), bevel=0)
    vents = box("Rejilla de ventilación", (0, .70, 2.192), (.40, .20, .006), M("acero_grafito"), bevel=.001)
    feet([(x, y) for x in (-.45, .45) for y in (.05, .95)], .02, .03, M("plastico_negro"))
    box("Base", (0, .50, .055), (.98, .98, .05), M("pintura_equipo"), bevel=.004)


def book_return():
    steel = M("pintura_equipo")
    box("Cuerpo", (0, .30, .58), (.60, .60, 1.00), steel, bevel=.008)
    box("Zócalo", (0, .30, .04), (.56, .56, .08), M("acero_grafito"), bevel=.003)
    box("Techo inclinado", (0, .30, 1.10), (.62, .62, .03), steel, bevel=.006)
    box("Boca", (0, -.01, .93), (.46, .04, .16), M("acero_cepillado"), bevel=.006)
    flap = box("Tapa basculante", (0, -.032, .935), (.40, .008, .10), M("acero_cepillado"), bevel=.003)
    flap.rotation_euler = (math.radians(12), 0, 0)
    box("Manija de tapa", (0, -.045, .89), (.20, .02, .015), M("plastico_negro"), bevel=.005)
    box("Puerta", (0, -.004, .42), (.50, .01, .58), steel, bevel=.003)
    lathe("Cerradura", [(0, 0), (.011, 0), (.011, .006), (0, .006)], M("cromo"), (.19, -.009, .60), "-y")
    sign = box("Cartel", (0, -.006, .79), (.50, .006, .09), M("esmalte_azul"), bevel=.002)
    text_mesh("Leyenda", "DEVOLUCIÓN DE LIBROS", (0, -.0095, .79), .036, M("plastico_blanco_liso"))
    text_mesh("Horario", "Abierto las 24 horas", (0, -.009, .25), .025, M("plastico_blanco_liso"))


def lectern():
    """Atril: el público está del lado −Y (panel frontal) y el orador del lado +Y. La tapa baja hacia el orador, con
    el tope de papel en ese borde, y el micrófono sale del lado alto y apunta al orador."""
    oak = M("roble_natural")
    slope = math.radians(15)
    def on_top(y, h):
        """Punto de la tapa a la profundidad y (alta en −Y), h sobre la superficie inclinada."""
        z = 1.02 + (.20 - y) * math.tan(slope)
        return (0, y + h * math.sin(slope), z + h * math.cos(slope))
    prism_x("Cuerpo", [(-.20, .08), (.20, .08), (.20, 1.02), (-.20, 1.02 + .40 * math.tan(slope))], .55, oak, bevel=.004)
    top = box("Tapa inclinada", on_top(-.04, .015), (.62, .50, .03), oak, bevel=.004)
    top.rotation_euler = (-slope, 0, 0)
    stop = box("Tope de papel", on_top(.19, .04), (.56, .015, .02), oak, bevel=.003)
    stop.rotation_euler = (-slope, 0, 0)
    box("Zócalo", (0, 0, .04), (.65, .50, .08), M("pintura_equipo"), bevel=.004)
    box("Panel frontal", (0, -.203, .55), (.45, .006, .70), M("nogal"), bevel=.002)
    bx, by = .22, -.14
    bz = on_top(by, .03)[2]
    lathe("Base del micrófono", [(0, 0), (.02, 0), (.02, .03), (0, .03)], M("plastico_negro"), (bx, by, bz - .03))
    tube_path("Cuello flexible", [(bx, by, bz), (bx, by - .01, bz + .14), (bx - .02, by + .07, bz + .25), (bx - .05, by + .15, bz + .28)], .0045, M("plastico_negro"), vertices=12, bend=.08)
    tip = Vector((bx - .05, by + .15, bz + .28))
    capsule = lathe("Micrófono", [(0, 0), (.008, 0), (.011, .04), (.010, .05), (0, .052)], M("plastico_negro"), tuple(tip), "+y")
    capsule.rotation_euler.x += math.radians(10)
    sphere("Anillo LED", tuple(tip), .0115, M("led_ambar"), segments=16).scale = (1, .2, 1)


def turnstile():
    inox = M("inox_electro")
    prism_x("Gabinete", [(-.40, 0), (.40, 0), (.40, .95), (.25, 1.02), (-.40, 1.02)], .28, inox, bevel=.006)
    box("Tapa superior", (0, -.075, 1.03), (.29, .67, .015), inox, bevel=.003)
    # Molinete trípode en el costado del paso (−X): eje a 45° hacia el paso y hacia abajo; los brazos forman un
    # cono de 45° alrededor del eje, así el brazo superior queda horizontal cruzando el paso (como los trípodes reales).
    axis = Vector((-1, 0, -1)).normalized()
    u, v = Vector((-1, 0, 1)).normalized(), Vector((0, 1, 0))
    hub_center = Vector((-.155, -.10, .92))
    hub = lathe("Cabezal", [(0, 0), (.075, 0), (.08, .04), (.065, .075), (0, .08)], inox, tuple(hub_center), "+z")
    hub.rotation_euler = Vector((0, 0, 1)).rotation_difference(axis).to_euler()
    lathe("Brida", [(0, 0), (.09, 0), (.09, .015), (0, .015)], inox, tuple(hub_center - axis * .012), "+z").rotation_euler = hub.rotation_euler.copy()
    arms = []
    start = hub_center + axis * .06
    for k in range(3):
        t = k * math.tau / 3
        d = (axis * math.cos(math.radians(45)) + (u * math.cos(t) + v * math.sin(t)) * math.sin(math.radians(45))).normalized()
        arms.append(rod("Brazo", start, start + d * .50, .019, inox, 24))
        arms.append(sphere("Remate", start + d * .50, .019, M("plastico_negro"), segments=16))
    merge("Brazos", arms)
    box("Lector de tarjetas", (.14, -.075, 1.04), (.10, .14, .012), M("vidrio_negro"), bevel=.003)
    box("Indicador", (.14, -.40, .90), (.06, .004, .06), M("vidrio_negro"), bevel=.002)
    box("Flecha verde", (.14, -.4025, .90), (.025, .001, .025), M("led_verde"), bevel=0)


def locker():
    paint = M("esmalte_azul")
    box("Zócalo", (0, .25, .05), (.88, .46, .10), M("pintura_equipo"), bevel=.003)
    box("Cuerpo", (0, .26, .95), (.90, .48, 1.70), paint, bevel=.004)
    for i, x in enumerate((-.30, 0, .30)):
        door = box("Puerta", (x, .01, .95), (.292, .02, 1.66), paint, bevel=.003)
        slots(door, [(x, 0, z) for z in [1.55 + k * .025 for k in range(6)] + [.25 + k * .025 for k in range(6)]], (.18, .05, .008))
        box("Fondo de ventilación", (x, .0205, 1.61), (.20, .001, .17), M("pintura_equipo"), bevel=0)
        box("Fondo de ventilación", (x, .0205, .31), (.20, .001, .17), M("pintura_equipo"), bevel=0)
        lathe("Manija", [(0, 0), (.016, 0), (.016, .01), (.012, .02), (0, .022)], M("cromo"), (x + .10, -.001, 1.00), "-y")
        box("Portacandado", (x + .10, -.008, 1.06), (.012, .02, .03), M("cromo"), bevel=.002)
        box("Placa de número", (x, -.001, 1.35), (.07, .004, .05), M("acero_cepillado"), bevel=.0015)
        text_mesh("Número", str(i + 1), (x, -.0035, 1.35), .035, M("plastico_negro"))
        merge("Bisagras", [cylinder("Bisagra", (x - .145, -.002, z), .006, .06, M("acero_galvanizado"), 16, bevel=.001) for z in (.30, 1.60)])


BUILDERS = {
    8: coat_rack, 9: umbrella_stand, 10: console_table, 19: curtains, 20: curtain_rod, 21: insect_screen, 22: window_grille,
    25: radiator, 26: fireplace, 27: wood_stove, 28: sofa3, 36: rug, 45: floor_lamp, 69: office_chair,
    146: waiting_bench, 158: meeting_table, 159: whiteboard,
    511: school_desk, 512: lab_table, 513: mobile_whiteboard, 514: medication_cart, 515: exam_couch, 516: folding_screen,
    517: iv_pole, 518: file_pedestal, 519: desk_divider, 520: phone_booth, 521: book_return, 522: lectern, 523: turnstile, 524: locker,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
