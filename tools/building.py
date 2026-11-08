"""Lote PR-G1: acceso, circulación y seguridad contra incendios de edificios (22 IDs, 081–103).

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Mismo método que PR-D/E y PR-F: piezas con bisel real,
materiales fotoescaneados de pbr.py y LOD por pbr.finalize_scene(). Medidas: puerta giratoria de 2 m de diámetro,
cabina de ascensor de 1,10 × 1,40 m (8 personas), escalera de emergencia con huella de 0,25 m y contrahuella de
0,18 m, baranda a 0,90 m, matafuego ABC de 5 kg, rociador colgante de 1/2".
"""
import math

import bpy
import bmesh
from mathutils import Vector

import pbr
from geo import box, cylinder, rod, tube_path, sphere, ring
from household import AXES, CUTTERS, lathe, loft, prism_x, poly, cutter_box, cutter, cut, merge, finish, handle_bar, feet, slots, knob
from furniture import text_mesh, frame_rect, square_tube

M = pbr.get

DESCRIPTIONS = {
    81: "Puerta giratoria de cuatro hojas de 2,00 m de diámetro y 2,30 m de paso, con tambor de vidrio curvo, techo y barras de empuje.",
    82: "Molinete de acceso de paso rápido: dos gabinetes de acero inoxidable con aletas de vidrio, lectores y franjas de señalización.",
    83: "Mostrador de recepción de 2,40 m con frente de listones de roble, tapa de granito a 1,10 m, puesto de trabajo y monitor.",
    84: "Tótem de directorio de 1,90 m con panel de vidrio, listado de pisos en relieve y base de acero.",
    85: "Panel de portero eléctrico de acero inoxidable con cámara, parlante, teclado y botones con identificación de departamento.",
    86: "Cámara de seguridad domo de techo con cúpula ahumada, cámara interior y base.",
    87: "Lector de tarjetas RFID de pared con frente de vidrio negro, símbolo de lectura e indicador LED.",
    88: "Cabina de ascensor de 1,10 × 1,40 × 2,30 m con puertas centrales abiertas, paneles de acero, pasamanos, botonera y luces.",
    89: "Botonera de cabina de ascensor de acero inoxidable con display, botones con braille, alarma y apertura de puertas.",
    90: "Tramo de escalera de emergencia exterior de acero con descansos, peldaños de rejilla y barandas.",
    91: "Baranda de acero inoxidable de 2,00 m con parantes, pasamanos y tres travesaños.",
    92: "Pasamanos de pared de 2,00 m de acero inoxidable con soportes y extremos curvados.",
    93: "Rampa de accesibilidad exterior de hormigón de 1,20 × 6,00 m (pendiente 8 %) con zócalos, doble pasamanos y franjas táctiles.",
    94: "Plataforma salvaescaleras sobre riel inclinado con plataforma rebatible, barras de seguridad y tramo de cinco peldaños.",
    96: "Luz de emergencia autónoma de pared con dos lámparas LED, difusor y testigo de carga.",
    97: "Matafuego ABC de 5 kg con cabezal, manómetro, manguera, etiqueta y soporte de pared.",
    98: "Gabinete de hidrante de chapa roja con puerta vidriada, válvula de bronce, manguera plegada y leyenda.",
    99: "Manguera contra incendios de 25 m arrollada con uniones de bronce y lanza.",
    100: "Rociador contra incendios colgante de 1/2\" con ampolla roja, deflector, roseta cromada y bajada de caño.",
    101: "Detector de humo óptico de techo con rejilla perimetral y testigo LED.",
    102: "Sirena de incendio con baliza: cuerpo rojo, rejilla de sonido, lente estroboscópica y leyenda.",
    103: "Central de alarmas de incendio con display, testigos de zona, teclado y llave de habilitación.",
}


def arc_wall(name, radius, a0, a1, z0, z1, thickness, mat, segments=24):
    """Pared curva (sector de cilindro) entre los ángulos a0 y a1, con espesor real."""
    bm = bmesh.new()
    outer, inner = [], []
    for i in range(segments + 1):
        t = a0 + (a1 - a0) * i / segments
        for r, lst in ((radius, outer), (radius - thickness, inner)):
            lst.append((bm.verts.new((r * math.cos(t), r * math.sin(t), z0)), bm.verts.new((r * math.cos(t), r * math.sin(t), z1))))
    for i in range(segments):
        for lst in (outer, inner):
            a, b = lst[i], lst[i + 1]
            bm.faces.new((a[0], b[0], b[1], a[1]))
        bm.faces.new((outer[i][1], outer[i + 1][1], inner[i + 1][1], inner[i][1]))
        bm.faces.new((outer[i][0], inner[i][0], inner[i + 1][0], outer[i + 1][0]))
    for i in (0, segments):
        bm.faces.new((outer[i][0], outer[i][1], inner[i][1], inner[i][0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def railing(name, points, height, mat, posts_every=1.0, rails=(.30, .60), radius=.021, post_radius=.02):
    """Baranda sobre una polilínea a nivel de piso: parantes, pasamanos y travesaños."""
    pts = [Vector(p) for p in points]
    parts = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, round((b - a).length / posts_every))
        for k in range(n + 1):
            p = a.lerp(b, k / n)
            parts.append(rod("Parante", p, p + Vector((0, 0, height)), post_radius, mat, 16))
        for h in rails:
            parts.append(rod("Travesaño", a + Vector((0, 0, h)), b + Vector((0, 0, h)), radius * .55, mat, 12))
    parts.append(tube_path("Pasamanos", [p + Vector((0, 0, height)) for p in pts], radius, mat, vertices=16, bend=.05))
    return merge(name, parts)


# --------------------------------------------------------------------------- acceso

def revolving_door():
    steel, glass = M("acero_cepillado"), M("vidrio")
    r = 1.0
    for s in (1, -1):
        a0, a1 = (math.radians(30), math.radians(150)) if s > 0 else (math.radians(210), math.radians(330))
        arc_wall("Tambor de vidrio", r, a0, a1, .02, 2.30, .012, glass, 32)
        arc_wall("Perfil inferior", r + .01, a0, a1, 0, .05, .04, steel, 32)
        arc_wall("Perfil superior", r + .01, a0, a1, 2.28, 2.34, .04, steel, 32)
        for a in (a0, a1):
            rod("Montante", (r * math.cos(a), r * math.sin(a), 0), (r * math.cos(a), r * math.sin(a), 2.34), .03, steel, 20)
    lathe("Techo", [(0, 2.34), (1.04, 2.34), (1.05, 2.36), (1.05, 2.58), (1.04, 2.60), (0, 2.60)], steel, segments=96)
    lathe("Anillo de piso", [(.96, 0), (1.02, 0), (1.02, .006), (.96, .006)], steel, segments=96, closed=True)
    lathe("Eje", [(0, 0), (.06, 0), (.06, 2.34), (0, 2.34)], steel, segments=32)
    wings = []
    for k in range(4):
        t = k * math.pi / 2 + math.pi / 4
        d = Vector((math.cos(t), math.sin(t), 0))
        c = d * .50
        w = box("Hoja de vidrio", (c.x, c.y, 1.16), (.86, .012, 2.18), glass, bevel=.002)
        w.rotation_euler = (0, 0, t)
        wings.append(w)
        for z in (.05, 2.27):
            f = box("Perfil de hoja", (c.x, c.y, z), (.88, .04, .06), steel, bevel=.004)
            f.rotation_euler = (0, 0, t)
            wings.append(f)
        f = box("Perfil de hoja", (d.x * .955, d.y * .955, 1.16), (.03, .04, 2.22), steel, bevel=.004)
        f.rotation_euler = (0, 0, t)
        wings.append(f)
        for side in (-1, 1):
            n = Vector((-d.y, d.x, 0)) * side * .04
            p0 = d * .25 + n + Vector((0, 0, 1.0))
            p1 = d * .80 + n + Vector((0, 0, 1.0))
            wings.append(rod("Barra de empuje", p0, p1, .016, steel, 16))
    merge("Hojas", wings)


def speed_gate():
    inox, glass = M("inox_electro"), M("vidrio")
    for s in (-1, 1):
        x = s * .40
        prism_x("Gabinete", [(-.70, 0), (.70, 0), (.70, .96), (.60, 1.0), (-.60, 1.0), (-.70, .96)], .20, inox, x=x, bevel=.008)
        box("Tapa de vidrio", (x, 0, 1.006), (.20, 1.22, .012), M("vidrio_negro"), bevel=.003)
        box("Lector", (x, -.48, 1.014), (.12, .14, .006), M("vidrio_negro"), bevel=.002)
        box("Indicador", (x, -.48, 1.018), (.03, .03, .001), M("led_verde"), bevel=0)
        box("Franja LED", (x - s * .101, 0, .90), (.003, 1.30, .012), M("led_azul"), bevel=0)
        flap = box("Aleta de vidrio", (x - s * .30, 0, .62), (.40, .015, .55), glass, bevel=.004)
        box("Burlete de aleta", (x - s * .495, 0, .62), (.01, .02, .55), M("caucho"), bevel=.002)
    box("Zócalo", (0, 0, .003), (1.10, 1.40, .006), M("pintura_equipo"), bevel=.001)


def reception_desk():
    oak, stone = M("roble_natural"), M("granito")
    box("Estructura", (0, .15, .55), (2.40, .30, 1.06), M("laca_blanca"), bevel=.004)
    merge("Listones", [box("Listón", (-1.17 + i * .045, -.012, .55), (.035, .025, 1.06), oak, bevel=.003) for i in range(53)])
    box("Tapa alta", (0, .08, 1.085), (2.46, .36, .03), stone, bevel=.003)
    box("Escritorio", (0, .55, .735), (2.30, .60, .03), oak, bevel=.003)
    for x in (-1.13, 1.13):
        box("Lateral", (x, .55, .36), (.04, .60, .72), M("laca_blanca"), bevel=.003)
    box("Cajonera", (.85, .58, .36), (.45, .50, .70), M("laca_blanca"), bevel=.003)
    for z in (.62, .44, .22):
        box("Frente", (.85, .325, z), (.43, .01, .16), M("laca_blanca"), bevel=.002)
    box("Monitor", (-.30, .62, 1.05), (.54, .02, .32), M("plastico_negro"), bevel=.004)
    box("Pantalla", (-.30, .609, 1.055), (.528, .002, .297), M("vidrio_negro"), bevel=0)
    rod("Pie del monitor", (-.30, .65, .75), (-.30, .65, .90), .02, M("acero_grafito"))
    box("Base del monitor", (-.30, .66, .755), (.20, .16, .01), M("acero_grafito"), bevel=.003)
    box("Teclado", (-.30, .45, .757), (.42, .13, .015), M("plastico_negro"), bevel=.003)
    box("Zócalo", (0, .15, .02), (2.38, .28, .04), M("pintura_equipo"), bevel=.002)


def directory_totem():
    steel = M("acero_grafito")
    box("Base", (0, 0, .025), (.70, .40, .05), steel, bevel=.006)
    box("Cuerpo", (0, .05, .97), (.60, .10, 1.84), steel, bevel=.008)
    box("Panel de vidrio", (0, -.004, 1.10), (.54, .008, 1.40), M("vidrio_negro"), bevel=.002)
    white = M("plastico_blanco_liso")
    text_mesh("Título", "DIRECTORIO", (0, -.0095, 1.70), .045, white)
    rows = ["PB  Recepción · Seguridad", "1  Administración", "2  Recursos Humanos", "3  Sistemas", "4  Contaduría",
            "5  Legales", "6  Comercial", "7  Gerencia", "8  Salón de usos múltiples", "SS  Cocheras"]
    for k, line in enumerate(rows):
        text_mesh("Piso", line, (0, -.0095, 1.58 - k * .095), .03, white, font="C:/Windows/Fonts/arial.ttf")
    box("Franja", (0, -.0095, 1.64), (.46, .002, .004), M("led_azul"), bevel=0)
    text_mesh("Usted está aquí", "Usted está en PB", (0, -.0095, .52), .026, M("esmalte_amarillo"), font="C:/Windows/Fonts/arial.ttf")


def door_entry_panel():
    inox = M("inox_electro")
    box("Panel", (0, .008, .15), (.12, .016, .30), inox, bevel=.003)
    lathe("Cámara", [(0, 0), (.012, 0), (.012, .004), (.006, .006), (0, .006)], M("vidrio_negro"), (0, -.0, .265), "-y")
    holes = [cutter_box((x, 0, z), (.003, .02, .003)) for x in (-.03 + .01 * i for i in range(7)) for z in (.225, .232, .239)]
    for h in holes:
        CUTTERS.remove(h)
    hj = merge("Cortador parlante", holes)
    CUTTERS.append(hj)
    cut(bpy.data.objects["Panel"], hj)
    keys = []
    labels = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"]
    for k, lab in enumerate(labels):
        x, z = -.03 + (k % 3) * .03, .19 - (k // 3) * .028
        keys.append(box("Tecla", (x, -.002, z), (.022, .006, .02), inox, bevel=.003))
        keys.append(text_mesh("Leyenda", lab, (x, -.0052, z), .011, M("plastico_negro")))
    merge("Teclado", keys)
    names = []
    for k, lab in enumerate(["1A", "1B", "2A", "2B"]):
        z = .07 - k * .0
        x = -.028 + (k % 2) * .056
        z = .065 - (k // 2) * .035
        names.append(box("Botón de departamento", (x, -.002, z), (.048, .006, .026), inox, bevel=.003))
        names.append(box("Tarjetero", (x - .005, -.0052, z), (.03, .001, .016), M("plastico_blanco_liso"), bevel=0))
        names.append(text_mesh("Departamento", lab, (x - .005, -.0058, z), .009, M("plastico_negro")))
    merge("Botones de departamentos", names)


def dome_camera():
    lathe("Base", [(0, .12), (.075, .12), (.075, .095), (.07, .09), (0, .09)], M("plastico_blanco_liso"), segments=64)
    lathe("Cúpula", [(.062, .09), (.064, .09), (.06, .05), (.045, .025), (.02, .013), (0, .011), (0, .014), (.019, .016), (.043, .028), (.058, .051), (.062, .09)],
          M("vidrio_negro"), segments=64)
    sphere("Cámara", (0, 0, .055), .03, M("plastico_negro"), segments=24)
    lathe("Lente", [(0, 0), (.011, 0), (.011, .012), (0, .013)], M("vidrio_negro"), (0, -.018, .045), "-y")


def rfid_reader():
    box("Cuerpo", (0, .012, .06), (.08, .024, .12), M("plastico_negro"), bevel=.006)
    box("Frente de vidrio", (0, -.0005, .07), (.07, .003, .09), M("vidrio_negro"), bevel=.0015)
    for k, r in enumerate((.009, .015, .021)):
        lathe("Onda", [(r - .0012, 0), (r, 0), (r, .0006), (r - .0012, .0006)], M("plastico_blanco_liso"), (0, -.0021, .08), "-y", closed=True)
    box("Indicador", (0, -.0022, .035), (.03, .0006, .004), M("led_verde"), bevel=0)


def elevator_cabin():
    inox = M("inox_electro")
    box("Piso", (0, .70, .03), (1.10, 1.40, .06), M("granito"), bevel=.002)
    box("Techo", (0, .70, 2.33), (1.14, 1.44, .06), inox, bevel=.003)
    for x in (-.565, .565):
        box("Pared lateral", (x, .70, 1.18), (.02, 1.40, 2.24), inox, bevel=.002)
    box("Pared de fondo", (0, 1.41, 1.18), (1.14, .02, 2.24), inox, bevel=.002)
    box("Espejo de fondo", (0, 1.398, 1.40), (.90, .004, 1.20), M("espejo"), bevel=.0005)
    for x in (-.40, .40):
        box("Frente", (x, .0, 1.18), (.30, .03, 2.24), inox, bevel=.002)
        box("Hoja de puerta abierta", (x * 1.05, .04, 1.08), (.32, .025, 2.06), inox, bevel=.002)
    box("Dintel", (0, 0, 2.22), (1.14, .03, .16), inox, bevel=.002)
    box("Umbral", (0, .0, .065), (.80, .06, .01), M("acero_galvanizado"), bevel=.001)
    railing_parts = [rod("Pasamanos", (-.53, .25, .90), (-.53, 1.25, .90), .019, inox)]
    railing_parts += [rod("Pasamanos", (.53, .25, .90), (.53, 1.25, .90), .019, inox)]
    railing_parts += [rod("Pasamanos", (-.40, 1.38, .90), (.40, 1.38, .90), .019, inox)]
    railing_parts += [rod("Soporte", (s * .555, y, .90), (s * .53, y, .90), .01, inox) for s in (-1, 1) for y in (.30, 1.20)]
    merge("Pasamanos", railing_parts)
    merge("Luces", [cylinder("Luz", (x, y, 2.296), .05, .006, M("difusor_frio"), 32, bevel=.001) for x in (-.30, .30) for y in (.40, 1.0)])
    box("Botonera", (.545, .12, 1.10), (.008, .12, .50), inox, bevel=.002)
    for k in range(8):
        cylinder("Botón", (.538, .10 + (k % 2) * .04, .95 + (k // 2) * .06), .011, .004, M("cromo"), 24, AXES["-x"], bevel=.001)
    box("Display", (.539, .12, 1.30), (.004, .07, .04), M("vidrio_negro"), bevel=0)
    text_mesh("Piso", "3", (.5368, .12, 1.30), .028, M("led_ambar"), rotation=(math.pi / 2, 0, -math.pi / 2))


def elevator_panel():
    inox = M("inox_electro")
    box("Panel", (0, .006, .30), (.14, .012, .60), inox, bevel=.003)
    box("Display", (0, -.0005, .52), (.09, .002, .05), M("vidrio_negro"), bevel=.0008)
    text_mesh("Piso", "PB", (0, -.0018, .52), .03, M("led_ambar"))
    text_mesh("Flecha", "▲", (.034, -.0018, .52), .018, M("led_ambar"), font="C:/Windows/Fonts/seguisym.ttf")
    buttons = []
    floors = ["SS", "PB", "1", "2", "3", "4", "5", "6", "7", "8"]
    for k, lab in enumerate(floors):
        x, z = -.025 + (k % 2) * .05, .14 + (k // 2) * .06
        buttons.append(lathe("Botón", [(0, 0), (.013, 0), (.013, .004), (.011, .006), (0, .006)], M("cromo"), (x, -.0005, z), "-y"))
        buttons.append(text_mesh("Número", lab, (x - .022, -.0012, z), .011, M("plastico_negro")))
        for dz in (-.003, .003):
            buttons.append(sphere("Braille", (x + .019, -.001, z + dz), .0009, inox, segments=8))
    for k, (lab, mat) in enumerate((("▶◀", "cromo"), ("◀▶", "cromo"), ("ALARMA", "esmalte_amarillo"))):
        x = -.04 + k * .04
        buttons.append(lathe("Botón de función", [(0, 0), (.012, 0), (.012, .005), (0, .006)], M(mat), (x, -.0005, .07), "-y"))
    merge("Botones", buttons)
    text_mesh("Leyenda", "CARGA MÁXIMA 600 kg · 8 PERSONAS", (0, -.0012, .025), .007, M("plastico_negro"))


# --------------------------------------------------------------------------- circulación

def fire_escape():
    steel = M("pintura_antracita")
    rise, run, n = .18, .25, 9
    width = 1.0
    for y0, z in ((-.50, 0.0), (n * run + .50, n * rise)):
        landing = box("Descanso", (0, y0, z + .02), (width, 1.0, .04), M("acero_galvanizado"), bevel=.003)
        slots(landing, [(0, y0 - .45 + i * .03, z + .02) for i in range(31)], (width - .06, .012, .06))
        for x in (-.48, .48):
            for yy in (y0 - .48, y0 + .48):
                box("Columna", (x, yy, (z + .04) / 2 if z > 0 else .02), (.06, .06, max(z + .04, .04)), steel, bevel=.004)
    for s in (-1, 1):
        prism = poly("Zanca", [(s * .51, 0, .02), (s * .51, n * run, n * rise + .02), (s * .51, n * run, n * rise - .22), (s * .51, 0, -.22 + .22)],
                     [(0, 1, 2, 3)], steel, bevel=0)
        mod = prism.modifiers.new("Espesor", "SOLIDIFY")
        mod.thickness = .012
    treads = []
    for k in range(n):
        t = box("Peldaño", (0, k * run + run / 2, (k + 1) * rise), (width, run - .01, .03), M("acero_galvanizado"), bevel=.002)
        treads.append(t)
    merge("Peldaños", treads)
    for s in (-1, 1):
        railing("Baranda", [(s * .50, -.95, 0), (s * .50, 0, 0), (s * .50, n * run, n * rise), (s * .50, n * run + .95, n * rise)], .90, steel, rails=(.45,))


def steel_railing():
    railing("Baranda", [(-1.0, 0, 0), (1.0, 0, 0)], .90, M("inox_electro"), posts_every=1.0, rails=(.20, .45, .70))
    merge("Bases", [lathe("Base", [(0, 0), (.04, 0), (.04, .008), (.025, .015), (0, .015)], M("inox_electro"), (x, 0, 0)) for x in (-1.0, 0, 1.0)])


def wall_handrail():
    inox = M("inox_electro")
    tube_path("Pasamanos", [(-1.0, .05, .70), (-1.0, -.0, .78), (-1.0, -.0, .90), (1.0, -.0, .90), (1.0, -.0, .78), (1.0, .05, .70)], .021, inox, vertices=20, bend=.06)
    parts = []
    for x in (-.80, 0, .80):
        parts.append(tube_path("Soporte", [(x, .07, .86), (x, .03, .86), (x, .0, .88)], .007, inox, vertices=10, bend=.02))
        parts.append(lathe("Roseta", [(0, 0), (.03, 0), (.03, .006), (0, .008)], inox, (x, .07, .86), "-y"))
    merge("Soportes", parts)


def access_ramp():
    conc = M("hormigon_vereda")
    length, rise, w = 6.0, .48, 1.20
    prism_x("Rampa", [(0, 0), (length, rise), (length + 1.5, rise), (length + 1.5, 0)], w + .30, conc, bevel=.006)
    bpy.data.objects["Rampa"].location = (0, -length / 2, 0)
    for s in (-1, 1):
        x = s * (w / 2 + .075)
        poly("Zócalo", [(x - .05, -3.0, 0), (x + .05, -3.0, 0), (x + .05, -3.0, .10), (x - .05, -3.0, .10),
                        (x - .05, 3.0, rise), (x + .05, 3.0, rise), (x + .05, 3.0, rise + .10), (x - .05, 3.0, rise + .10)],
             [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], conc, bevel=.004)
        for h in (.75, .90):
            railing(f"Pasamanos {h}", [(s * w / 2, -3.3, 0), (s * w / 2, -3.0, 0), (s * w / 2, 3.0, rise), (s * w / 2, 4.5, rise)], h, M("inox_electro"), posts_every=1.5, rails=())
    tactile = []
    for y, z in ((-3.45, .001), (3.25, rise + .001)):
        for i in range(12):
            for j in range(5):
                tactile.append(cylinder("Domo táctil", (-.55 + i * .1, y + j * .06, z + .0025), .0125, .005, M("esmalte_amarillo"), 16, bevel=.002))
        tactile.append(box("Base táctil", (0, y + .12, z), (1.20, .30, .002), M("esmalte_amarillo"), bevel=0))
    merge("Franjas táctiles", tactile)


def stair_lift():
    """Salvaescaleras de plataforma estacionado al pie de la escalera: el riel baja en horizontal hasta el descanso
    inferior, la plataforma apoya en el piso y las barras de seguridad pivotan desde el carro."""
    conc = M("hormigon")
    rise, run = .18, .28
    for k in range(5):
        box("Peldaño", (0, k * run + run / 2, (k + 1) * rise / 2), (1.20, run, (k + 1) * rise), conc, bevel=.004)
    box("Descanso", (0, 5 * run + .50, 5 * rise / 2), (1.20, 1.0, 5 * rise), conc, bevel=.004)
    steel = M("acero_galvanizado")
    rails = []
    for h in (.30, .60):
        rails.append(tube_path("Riel", [(.68, -1.25, h), (.68, -.05, h), (.68, 5 * run + .60, 5 * rise + h)], .03, steel, vertices=24, bend=.25))
    for y in (-1.10, -.45, .20, .80, 1.30):
        z = max(0.0, min(5 * rise, (y + .05) * rise / run)) if y > -.05 else 0.0
        floor = 0.0 if y < 0 else min(5 * rise, (int(y / run) + 1) * rise)
        rails.append(rod("Soporte de riel", (.68, y, floor), (.68, y, z + .62), .025, steel, 16))
        box("Placa de anclaje", (.68, y, floor + .006), (.10, .10, .012), steel, bevel=.002)
    merge("Rieles", rails)
    y0 = -.62
    box("Carro", (.56, y0, .45), (.12, .44, .62), M("esmalte_amarillo"), bevel=.02)
    for h in (.30, .60):
        box("Patín", (.645, y0, h), (.05, .30, .08), M("pintura_equipo"), bevel=.008)
    box("Bastidor", (.10, y0, .065), (.80, .90, .05), M("pintura_equipo"), bevel=.004)
    box("Plataforma", (.10, y0, .10), (.76, .86, .03), M("caucho"), bevel=.006)
    box("Brazo de la plataforma", (.46, y0, .09), (.12, .40, .06), M("pintura_equipo"), bevel=.006)
    for s in (-1, 1):
        flap = box("Aleta rebatible", (.10, y0 + s * .45, .14), (.70, .015, .10), M("pintura_equipo"), bevel=.003)
        flap.rotation_euler.x = math.radians(s * 75)
        yb = y0 + s * .20
        tube_path("Barra de seguridad", [(.50, yb, .74), (.50, yb, .92), (.40, y0 + s * .43, .95), (-.26, y0 + s * .43, .95)], .016, M("esmalte_amarillo"), vertices=12, bend=.06)
        cylinder("Pivote", (.52, yb, .74), .025, .04, M("pintura_equipo"), 16, AXES["+x"], bevel=.004)
    box("Mando", (.56, y0, .80), (.08, .12, .05), M("plastico_negro"), bevel=.008)
    cylinder("Botón de parada", (.56, y0, .83), .012, .008, M("esmalte_rojo_liso"), 24, bevel=.002)
    box("Llamador", (.70, -1.30, 1.0), (.08, .03, .12), M("plastico_negro"), bevel=.006)
    rod("Poste del llamador", (.70, -1.30, 0), (.70, -1.30, .94), .02, steel, 12)


# --------------------------------------------------------------------------- incendio y alarmas

def emergency_light():
    white = M("plastico_blanco_liso")
    box("Cuerpo", (0, .03, .06), (.35, .06, .12), white, bevel=.012)
    box("Difusor", (0, -.0005, .045), (.30, .004, .05), M("difusor_frio"), bevel=.0015)
    for x in (-.10, .10):
        lathe("Lámpara LED", [(0, 0), (.02, 0), (.022, .02), (.016, .03), (0, .031)], white, (x, .03, .0), "-z")
    box("Testigo", (.15, -.001, .10), (.008, .002, .004), M("led_verde"), bevel=0)
    text_mesh("Leyenda", "SALIDA", (-.06, -.0012, .095), .016, M("led_verde"))


def extinguisher():
    red = M("esmalte_rojo_liso")
    lathe("Cilindro", [(0, 0), (.072, 0), (.078, .01), (.078, .40), (.07, .44), (.035, .47), (.022, .48), (0, .48)], red, segments=48)
    lathe("Base", [(0, 0), (.08, 0), (.08, .03), (0, .03)], M("plastico_negro"), segments=48)
    lathe("Cabezal", [(0, .48), (.024, .48), (.024, .53), (0, .53)], M("bronce"))
    box("Palanca", (0, -.04, .55), (.03, .12, .012), M("acero_galvanizado"), bevel=.003).rotation_euler = (math.radians(8), 0, 0)
    box("Manija", (0, -.035, .52), (.03, .10, .012), M("acero_galvanizado"), bevel=.003)
    rod("Precinto", (.012, -.02, .53), (.012, .0, .53), .0035, M("esmalte_amarillo"))
    lathe("Manómetro", [(0, 0), (.02, 0), (.02, .012), (0, .012)], M("cromo"), (.025, -.005, .505), "-y")
    cylinder("Esfera", (.025, -.0175, .505), .016, .001, M("plastico_blanco_liso"), 24, AXES["-y"], bevel=0)
    tube_path("Manguera", [(-.024, 0, .50), (-.05, 0, .49), (-.085, -.01, .38), (-.085, -.02, .18), (-.06, -.05, .12)], .009, M("plastico_negro"), vertices=12, bend=.04)
    lathe("Boquilla", [(0, 0), (.012, 0), (.008, .05), (0, .05)], M("plastico_negro"), (-.06, -.05, .12), "-z")
    box("Etiqueta", (0, -.0785, .25), (.10, .002, .14), M("plastico_blanco_liso"), bevel=0)
    text_mesh("Leyenda", "ABC", (0, -.080, .29), .03, red)
    text_mesh("Carga", "5 kg", (0, -.080, .245), .02, M("plastico_negro"))
    box("Soporte de pared", (0, .085, .35), (.06, .01, .20), M("acero_galvanizado"), bevel=.002)


def hydrant_cabinet():
    """Gabinete de hidrante con alimentación desde arriba, válvula angular con volante, unión y manguera chata continua
    plegada en serpentina sobre un soporte, más la lanza en su gancho."""
    red = M("esmalte_rojo_liso")
    body = box("Gabinete", (0, .125, .45), (.80, .25, .90), red, bevel=.004)
    cut(body, cutter_box((0, .10, .45), (.74, .24, .84)))
    frame_rect("Marco de puerta", -.40, .40, 0, .90, -.006, .04, red, depth=.012)
    box("Vidrio", (0, -.004, .45), (.72, .004, .82), M("vidrio"), bevel=.001)
    text_mesh("Leyenda", "INCENDIO", (0, -.007, .78), .06, M("plastico_blanco_liso"))
    # Alimentación, válvula angular y unión.
    rod("Cañería de alimentación", (-.26, .16, .95), (-.26, .16, .66), .021, red, 20)
    lathe("Cuerpo de válvula", [(0, 0), (.032, 0), (.04, .03), (.04, .08), (.032, .10), (0, .10)], M("bronce"), (-.26, .16, .56), segments=32)
    rod("Vástago", (-.26, .16, .66), (-.26, .16, .70), .006, M("bronce"), 12)
    knob("Volante", (-.26, .16, .70), .045, .018, red, "+z")
    rod("Salida de válvula", (-.26, .16, .60), (-.18, .16, .60), .024, M("bronce"), 24)
    lathe("Unión", [(0, 0), (.034, 0), (.034, .05), (.03, .055), (0, .055)], M("bronce"), (-.18, .16, .60), "+x", 6)
    # Soporte de manguera y manguera chata continua plegada.
    for x in (-.02, .30):
        rod("Gancho del soporte", (x, .22, .52), (x, .08, .52), .008, M("cromo"), 12)
        rod("Gancho del soporte", (x, .22, .12), (x, .08, .12), .008, M("cromo"), 12)
    path = [(-.125, .16, .60), (-.08, .16, .59), (-.06, .16, .54), (-.06, .16, .50)]
    z, k = .50, 0
    while z > .17:
        x0, x1 = (-.06, .34) if k % 2 == 0 else (.34, -.06)
        path.append((x1, .16, z))
        side = 1 if x1 > x0 else -1
        for a in range(1, 8):
            t = math.pi * a / 8
            path.append((x1 + side * .025 * math.sin(t), .16, z - .025 * (1 - math.cos(t))))
        z -= .05
        path.append((x1, .16, z))
        k += 1
    from neighborhood import sweep
    sweep("Manguera", path, [(-.035, -.007), (.035, -.007), (.035, .007), (-.035, .007)], M("lino_blanco"), up=(0, 1, 0))
    lathe("Lanza", [(0, 0), (.025, 0), (.022, .05), (.015, .25), (.01, .26), (0, .26)], M("bronce"), (.34, .12, .62), "-z", 24)
    rod("Gancho de la lanza", (.34, .22, .66), (.34, .14, .66), .006, M("cromo"), 10)
    handle_bar("Manija", (.35, -.012, .40), (.35, -.012, .50), .02, .006, M("cromo"))


def fire_hose():
    hose = []
    for k in range(10):
        r = .07 + k * .022
        hose.append(lathe("Vuelta", [(r - .006, 0), (r + .006, 0), (r + .007, .035), (r + .006, .07), (r - .006, .07), (r - .007, .035)], M("lino_blanco"), segments=64, closed=True))
    merge("Manguera arrollada", hose)
    lathe("Unión", [(0, 0), (.035, 0), (.04, .015), (.04, .05), (.035, .06), (0, .06)], M("bronce"), (.0, -.33, .035), "-y")
    rod("Tramo libre", (0, -.29, .035), (0, -.33, .035), .022, M("lino_blanco"))
    lathe("Lanza", [(0, 0), (.03, 0), (.022, .20), (.012, .30), (0, .30)], M("bronce"), (.35, -.20, .025), "+x")
    lathe("Unión de lanza", [(0, 0), (.035, 0), (.035, .04), (0, .04)], M("bronce"), (.32, -.20, .025), "+x")
    text_mesh("Leyenda", "25 m · 44,5 mm", (0, 0, .071), .03, M("esmalte_rojo_liso"), rotation=(0, 0, 0))


def sprinkler():
    lathe("Bajada de caño", [(0, .06), (.0105, .06), (.0105, .30), (0, .30)], M("pintura_antracita"))
    lathe("Roseta", [(0, .05), (.04, .05), (.035, .056), (.012, .06), (0, .06)], M("cromo"), segments=48)
    lathe("Cuerpo", [(0, .03), (.008, .03), (.009, .05), (0, .05)], M("bronce"))
    for s in (-1, 1):
        rod("Brazo", (s * .007, 0, .045), (s * .006, 0, .012), .0018, M("bronce"), 8)
    lathe("Ampolla", [(0, .013), (.0025, .016), (.0028, .026), (.002, .03), (0, .031)], M("esmalte_rojo_liso"))
    lathe("Deflector", [(0, .008), (.016, .008), (.016, .011), (0, .011)], M("bronce"), segments=36)
    for k in range(12):
        t = k * math.tau / 12
        cutter_box((.014 * math.cos(t), .014 * math.sin(t), .0095), (.004, .002, .01), (0, 0, t))
    cut(bpy.data.objects["Deflector"], merge("Cortador deflector", [c for c in list(CUTTERS)]))
    CUTTERS[:] = [bpy.data.objects["Cortador deflector"]]


def smoke_detector():
    lathe("Base", [(0, .045), (.055, .045), (.055, .04), (0, .04)], M("plastico_blanco_liso"), segments=64)
    body = lathe("Cuerpo", [(0, .0), (.035, .0), (.045, .006), (.05, .02), (.052, .04), (0, .04)], M("plastico_blanco_liso"), segments=64)
    slots(body, [(.05 * math.cos(t), .05 * math.sin(t), .025) for t in (k * math.tau / 24 for k in range(24))], (.008, .008, .012))
    cylinder("Testigo", (.02, 0, .0), .002, .001, M("led_ambar"), 12, bevel=0)
    text_mesh("Leyenda", "PRUEBA", (0, -.012, -.0005), .006, M("plastico_negro"), rotation=(math.pi, 0, 0))


def fire_siren():
    red = M("esmalte_rojo_liso")
    box("Cuerpo", (0, .04, .08), (.12, .08, .16), red, bevel=.012)
    grille = box("Rejilla", (0, -.001, .055), (.09, .004, .07), red, bevel=.002)
    slots(grille, [(0, 0, .03 + k * .009) for k in range(6)], (.07, .02, .004))
    lathe("Lente estroboscópica", [(0, 0), (.035, 0), (.035, .02), (.02, .035), (0, .038)], M("vidrio"), (0, .04, .16))
    lathe("Lámpara", [(0, 0), (.012, 0), (.012, .02), (0, .02)], M("difusor"), (0, .04, .162))
    text_mesh("Leyenda", "FUEGO", (0, -.0035, .12), .018, M("plastico_blanco_liso"))


def alarm_panel():
    box("Gabinete", (0, .05, .15), (.40, .10, .30), M("esmalte_rojo_liso"), bevel=.006)
    box("Frente", (0, -.002, .15), (.36, .004, .26), M("pintura_equipo"), bevel=.002)
    box("Display", (-.05, -.0045, .22), (.20, .002, .06), M("vidrio_negro"), bevel=.001)
    text_mesh("Display", "SISTEMA NORMAL", (-.05, -.0058, .23), .012, M("led_verde"))
    text_mesh("Display", "07/11 08:45", (-.05, -.0058, .21), .01, M("led_verde"))
    leds = []
    for k in range(8):
        z = .25 - k * .022
        leds.append(box("Testigo de zona", (.12, -.0045, z), (.006, .002, .006), M("led_verde" if k else "led_ambar"), bevel=0))
        leds.append(text_mesh("Zona", f"Z{k + 1}", (.145, -.0048, z), .008, M("plastico_blanco_liso")))
    merge("Testigos", leds)
    keys = []
    for k, lab in enumerate(["SILENCIAR", "REPONER", "EVACUAR", "PRUEBA"]):
        x = -.13 + k * .06
        keys.append(box("Tecla", (x, -.006, .14), (.05, .006, .025), M("plastico_negro") if k != 2 else M("esmalte_rojo_liso"), bevel=.003))
        keys.append(text_mesh("Leyenda", lab, (x, -.0005 - .0085, .14), .006, M("plastico_blanco_liso")))
    merge("Teclado", keys)
    lathe("Llave", [(0, 0), (.01, 0), (.01, .006), (0, .006)], M("cromo"), (.12, -.004, .07), "-y")
    text_mesh("Título", "CENTRAL DE INCENDIO", (-.05, -.0045, .05), .014, M("plastico_blanco_liso"))


BUILDERS = {
    81: revolving_door, 82: speed_gate, 83: reception_desk, 84: directory_totem, 85: door_entry_panel, 86: dome_camera,
    87: rfid_reader, 88: elevator_cabin, 89: elevator_panel, 90: fire_escape, 91: steel_railing, 92: wall_handrail,
    93: access_ramp, 94: stair_lift, 96: emergency_light, 97: extinguisher, 98: hydrant_cabinet, 99: fire_hose,
    100: sprinkler, 101: smoke_detector, 102: fire_siren, 103: alarm_panel,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
