"""Lote PR-G2: servicios, envolvente, estructura y equipamiento de edificio (38 IDs). Paso 23.

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Mismo método que building.py (PR-G1); reutiliza sus
primitivas y las de household.py y furniture.py. Los objetos de techo se modelan en posición de montaje.
"""
import math

import bpy
from mathutils import Vector

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, lathe, loft, prism_x, poly, cutter_box, cutter, cut, merge, finish, handle_bar, slots
from furniture import text_mesh, frame_rect, caster

M = pbr.get

DESCRIPTIONS = {
    104: "Rejilla de ventilación de aluminio de 0,40 × 0,25 m con lamas inclinadas a 40°, marco y tornillos.",
    105: "Extractor industrial axial de 0,60 m con placa galvanizada, vénturi, hélice de seis palas, motor y reja de protección.",
    109: "Gabinete de medidor de electricidad con visor, medidor digital con display, precinto y llave termomagnética.",
    110: "Transformador seco con tres bobinas encapsuladas, núcleo, barras de cobre, bastidor, ruedas y cartel de peligro.",
    112: "Banco de baterías en rack de dos niveles con 24 baterías selladas, puentes de conexión y bornes.",
    113: "Tanque de reserva de agua de polietileno de 1100 L con nervaduras, tapa, conexiones de bronce y base.",
    114: "Bomba presurizadora con motor eléctrico aletado, cuerpo de bomba, presostato, manómetro y base.",
    116: "Válvula esférica de corte de 1\" de bronce con palanca roja y niples.",
    117: "Gabinete de medidores de gas de chapa con puertas ventiladas, leyenda y cerraduras.",
    118: "Medidor de agua de bronce con visor, totalizador y uniones dobles.",
    119: "Caño pluvial de 110 mm de acero galvanizado de 3 m con codos, abrazaderas y pileta de patio.",
    120: "Rejilla de desagüe de piso de acero inoxidable de 0,20 × 0,20 m con ranuras y marco, sobre muestra de piso.",
    121: "Sumidero de terraza con domo parahojas, brida de fundición y membrana asfáltica.",
    122: "Tragaluz a dos aguas de 1,20 × 0,80 m con vidrio laminado, perfilería de aluminio y zócalo de hormigón.",
    123: "Cúpula de vidrio de 2,00 m de diámetro con costillas y anillos de acero sobre anillo de hormigón.",
    124: "Módulo de muro cortina de 3,00 × 3,50 m con parantes, travesaños, vidrio de control solar y antepecho opaco.",
    125: "Módulo de fachada de 3 × 3 paneles de aluminio compuesto de 1 m con juntas abiertas y subestructura.",
    126: "Parasol de aluminio de 3,00 m con ocho lamas de perfil alar sobre ménsulas.",
    127: "Revestimiento de travertino de 2 × 2 m en placas de 0,60 × 0,30 m trabadas con juntas de 5 mm.",
    128: "Columna estructural circular de hormigón visto de 0,40 m de diámetro y 3 m con juntas de encofrado.",
    129: "Viga premoldeada de hormigón en T invertida de 4 m con apoyos de neopreno y ganchos de izaje.",
    130: "Losa alveolar premoldeada de 1,20 × 4,00 × 0,20 m con seis alvéolos y capa de compresión.",
    131: "Junta de dilatación de piso con cubrejunta de aluminio, inserto de caucho y tornillos entre dos losas.",
    132: "Tabique de vidrio templado sin marco de 2,00 × 2,70 m con puerta, herrajes de punto y perfiles U.",
    133: "Puerta cortafuego de chapa de 1,00 × 2,10 m con marco, barra antipánico, cierrapuertas y cartel.",
    134: "Cierrapuertas hidráulico de brazo articulado con cuerpo de aluminio, brazos y placa de montaje.",
    136: "Batería de doce buzones de correspondencia de chapa con bocas, cerraduras y tarjeteros numerados.",
    137: "Casillero inteligente de paquetería con puertas de tres tamaños y terminal con pantalla y lector QR.",
    139: "Compactadora de basura con tolva, puerta de carga, cilindro hidráulico, tablero y franjas de seguridad.",
    140: "Carrito de limpieza con balde escurridor, bolsa de residuos, estante con productos, mopa y ruedas.",
    141: "Máquina lustradora de pisos con disco, carcasa con paragolpes, mango con comandos y cable.",
    142: "Dispensador de alcohol en gel de pared con visor, palanca y bandeja de goteo.",
    143: "Dispensador de jabón de acero inoxidable con pulsador y visor.",
    144: "Secador de manos eléctrico de pared con boca de aire, sensor y rejilla.",
    145: "Bebedero de pared de acero inoxidable con pileta, pico, pulsador y llenador de botellas.",
    148: "Máquina expendedora con frente vidriado iluminado, espirales con latas y paquetes, teclado, lector y boca de retiro.",
    149: "Dispensador de tickets de turno en pedestal con botón, boca, ticket y leyenda.",
    160: "Cartel corporativo tipo monolito de 3 m de aluminio con letras en relieve, logo y número de calle.",
}


def _joined_slots(target, centers, size, rotation=(0, 0, 0)):
    return slots(target, centers, size, rotation)


# --------------------------------------------------------------------------- instalaciones

def louvre_grille():
    alu = M("acero_cepillado")
    frame_rect("Marco", -.20, .20, 0, .25, 0, .02, alu, depth=.012)
    blades = []
    for k in range(10):
        b = box("Lama", (0, .006, .025 + k * .021), (.36, .024, .002), alu, bevel=.0005)
        b.rotation_euler = (math.radians(40), 0, 0)
        blades.append(b)
    merge("Lamas", blades)
    box("Fondo", (0, .02, .125), (.36, .002, .21), M("plastico_negro"), bevel=0)
    merge("Tornillos", [cylinder("Tornillo", (x, -.0065, z), .003, .002, M("cromo"), 12, AXES["-y"], bevel=.0005) for x in (-.19, .19) for z in (.01, .24)])


def axial_fan():
    galv = M("acero_galvanizado")
    plate = box("Placa", (0, .03, .30), (.60, .06, .60), galv, bevel=.004)
    cut(plate, cutter(lathe("Cortador", [(0, 0), (.27, 0), (.27, .2), (0, .2)], None, (0, -.05, .30), "+y")))
    lathe("Vénturi", [(.27, 0), (.272, 0), (.272, .06), (.30, .085), (.298, .087), (.27, .062)], galv, (0, -.02, .30), "+y", 64, closed=True)
    lathe("Motor", [(0, 0), (.07, 0), (.07, .16), (.06, .18), (0, .18)], M("esmalte_azul"), (0, .02, .30), "+y")
    lathe("Cubo", [(0, 0), (.05, 0), (.05, .04), (.03, .06), (0, .065)], galv, (0, -.01, .30), "-y")
    blades = []
    for k in range(6):
        t = k * math.tau / 6
        bl = box("Pala", (.15 * math.cos(t), -.02, .30 + .15 * math.sin(t)), (.21, .004, .08), galv, bevel=.002)
        bl.rotation_euler = (math.radians(25), -t, 0)
        blades.append(bl)
    merge("Hélice", blades)
    paint = M("pintura_equipo")
    guard = [lathe("Aro de reja", [(r - .002, 0), (r + .002, 0), (r + .002, .004), (r - .002, .004)], paint, (0, -.10, .30), "-y", 64, closed=True) for r in (.06, .12, .18, .24, .29)]
    guard += [rod("Rayo de reja", (0, -.10, .30), (.29 * math.cos(t), -.10, .30 + .29 * math.sin(t)), .002, paint, 8) for t in (k * math.tau / 8 for k in range(8))]
    guard += [rod("Soporte de reja", (.29 * math.cos(t), -.10, .30 + .29 * math.sin(t)), (.29 * math.cos(t), 0, .30 + .29 * math.sin(t)), .003, paint, 8) for t in (k * math.tau / 4 + .4 for k in range(4))]
    merge("Reja", guard)
    box("Caja de conexión", (.22, .07, .48), (.08, .05, .08), paint, bevel=.004)


def electricity_meter():
    box("Gabinete", (0, .075, .225), (.30, .15, .45), M("plastico_blanco_liso"), bevel=.01)
    box("Visor", (0, -.0005, .29), (.22, .003, .20), M("vidrio"), bevel=.002)
    box("Medidor", (0, .03, .29), (.16, .05, .18), M("plastico_negro"), bevel=.006)
    box("Display", (0, .0045, .32), (.10, .002, .03), M("vidrio_negro"), bevel=0)
    text_mesh("Lectura", "045217,3 kWh", (0, .0032, .32), .011, M("led_verde"))
    box("Testigo de pulso", (.05, .0045, .28), (.006, .002, .006), M("led_ambar"), bevel=0)
    text_mesh("Rótulo", "220 V  10(60) A", (0, .0035, .255), .008, M("plastico_blanco_liso"))
    box("Precinto", (.13, -.003, .15), (.012, .006, .02), M("esmalte_rojo_liso"), bevel=.002)
    box("Térmica", (0, .02, .09), (.036, .06, .09), M("plastico_blanco_liso"), bevel=.004)
    box("Palanca", (0, -.012, .095), (.012, .012, .02), M("plastico_negro"), bevel=.002)
    cover = box("Tapa inferior", (0, -.001, .09), (.20, .003, .12), M("plastico_blanco_liso"), bevel=.002)
    cut(cover, cutter_box((0, 0, .09), (.04, .02, .10)))


def dry_transformer():
    frame = M("pintura_equipo")
    for y in (-.30, .30):
        box("Perfil de base", (0, y, .12), (1.50, .10, .08), frame, bevel=.004)
        box("Perfil superior", (0, y, 1.55), (1.50, .10, .08), frame, bevel=.004)
    for x in (-.55, .55):
        for y in (-.30, .30):
            cylinder("Rueda", (x, y, .05), .05, .04, M("fundicion"), 24, AXES["+y"], bevel=.004)
    for x in (-.50, 0, .50):
        lathe("Bobina", [(.14, .22), (.24, .22), (.245, .24), (.245, 1.43), (.24, 1.45), (.14, 1.45)], M("plastico_blanco_liso"), (x, 0, 0), segments=48, closed=True)
        lathe("Columna del núcleo", [(0, .16), (.13, .16), (.13, 1.51), (0, 1.51)], M("acero_grafito"), (x, 0, 0), segments=8)
        for z in (.40, 1.25):
            box("Terminal", (x, -.27, z), (.06, .06, .04), M("bronce"), bevel=.004)
    box("Yugo inferior", (0, 0, .19), (1.30, .26, .10), M("acero_grafito"), bevel=.003)
    box("Yugo superior", (0, 0, 1.48), (1.30, .26, .10), M("acero_grafito"), bevel=.003)
    for k, y in enumerate((-.20, -.10, 0)):
        rod("Barra de cobre", (-.70, y, 1.707), (.70, y, 1.707), .012, M("bronce"), 12)
        rod("Bajada de cobre", (-.50 + k * .50, -.20, 1.43), (-.50 + k * .50, -.20, 1.55), .01, M("bronce"), 12)
        rod("Bajada de cobre", (-.50 + k * .50, -.20, 1.55), (-.50 + k * .50, y, 1.70), .01, M("bronce"), 12)
    # Parantes del bastidor (el superior no tenía apoyo), travesaños con aisladores para las barras y cartel colgado.
    for x in (-.72, .72):
        for y in (-.30, .30):
            box("Parante", (x, y, .84), (.07, .07, 1.36), frame, bevel=.004)
    for x in (-.60, .60):
        box("Travesaño", (x, 0, 1.60), (.06, .66, .05), frame, bevel=.003)
        for y in (-.20, -.10, 0):
            lathe("Aislador", [(0, 0), (.022, 0), (.026, .02), (.018, .03), (.024, .05), (.016, .07), (0, .07)], M("ceramica_sanitaria"), (x, y, 1.625), segments=20)
    box("Chapa del cartel", (.40, -.345, 1.38), (.24, .006, .18), frame, bevel=.002)
    for x in (.32, .48):
        box("Colgante", (x, -.33, 1.49), (.02, .03, .06), frame, bevel=.002)
    box("Cartel", (.40, -.349, 1.38), (.20, .002, .14), M("esmalte_amarillo"), bevel=0)
    text_mesh("Leyenda", "PELIGRO\n13,2 kV", (.40, -.351, 1.38), .03, M("plastico_negro"))


def battery_bank():
    steel = M("pintura_equipo")
    for z in (.05, .55):
        box("Estante", (0, 0, z), (1.40, .40, .03), steel, bevel=.003)
    for x in (-.69, .69):
        for y in (-.19, .19):
            box("Parante", (x, y, .55), (.03, .03, 1.10), steel, bevel=.003)
    parts, links = [], []
    for z in (.065, .565):
        for k in range(12):
            x = -.605 + k * .11
            parts.append(box("Batería", (x, -.02, z + .085), (.10, .17, .17), M("plastico_negro"), bevel=.006))
            parts.append(cylinder("Borne positivo", (x - .025, -.06, z + .175), .008, .012, M("esmalte_rojo_liso"), 16, bevel=.002))
            parts.append(cylinder("Borne negativo", (x + .025, -.06, z + .175), .008, .012, M("plastico_negro"), 16, bevel=.002))
            parts.append(box("Etiqueta", (x, -.1055, z + .11), (.07, .001, .05), M("plastico_blanco_liso"), bevel=0))
            if k < 11:
                links.append(box("Puente", (x + .055, -.06, z + .182), (.08, .015, .003), M("bronce"), bevel=.0008))
    merge("Baterías", parts)
    merge("Puentes", links)
    tube_path("Cable entre niveles", [(-.63, -.06, .245), (-.70, -.10, .30), (-.70, -.10, .70), (-.63, -.06, .745)], .008, M("esmalte_rojo_liso"), vertices=10, bend=.04)


def water_tank():
    prof = [(0, .05), (.50, .05), (.55, .10)]
    z = .10
    for k in range(6):
        prof += [(.55, z + .08), (.565, z + .10), (.565, z + .14), (.55, z + .16)]
        z += .18
    prof += [(.55, 1.22), (.40, 1.32), (.24, 1.34), (0, 1.34)]
    lathe("Tanque", prof, M("plastico_negro"), segments=72)
    lathe("Tapa", [(0, 1.34), (.25, 1.34), (.255, 1.38), (.22, 1.40), (0, 1.41)], M("plastico_azul"), segments=48)
    lathe("Base", [(0, 0), (.58, 0), (.58, .05), (0, .05)], M("hormigon"), segments=48)
    for z, s in ((.20, 1), (1.10, -1)):
        rod("Conexión", (s * .54, 0, z), (s * .62, 0, z), .02, M("bronce"), 20)
        lathe("Unión", [(0, 0), (.026, 0), (.026, .03), (0, .03)], M("bronce"), (s * .62, 0, z), "+x" if s > 0 else "-x")
    text_mesh("Rótulo", "1100 L", (0, -.556, .95), .06, M("plastico_blanco_liso"))


def booster_pump():
    blue = M("esmalte_azul")
    box("Base", (0, 0, .015), (.45, .20, .03), M("pintura_equipo"), bevel=.004)
    lathe("Motor", [(0, 0), (.075, 0), (.075, .22), (.06, .24), (0, .24)], blue, (-.08, 0, .12), "+x", 48)
    merge("Aletas", [lathe("Aleta", [(.075, 0), (.084, 0), (.084, .004), (.075, .004)], blue, (-.06 + k * .02, 0, .12), "+x", 48, closed=True) for k in range(9)])
    lathe("Tapa de ventilador", [(0, 0), (.078, 0), (.078, .05), (0, .05)], M("pintura_equipo"), (-.08, 0, .12), "-x", 48)
    lathe("Cuerpo de bomba", [(0, 0), (.09, 0), (.095, .02), (.09, .08), (0, .09)], M("fundicion"), (.16, 0, .12), "+x", 48)
    rod("Succión", (.25, 0, .12), (.32, 0, .12), .02, M("bronce"))
    rod("Impulsión", (.21, 0, .20), (.21, 0, .32), .018, M("bronce"))
    box("Presostato", (.21, -.06, .34), (.05, .05, .06), M("plastico_negro"), bevel=.006)
    lathe("Manómetro", [(0, 0), (.03, 0), (.03, .02), (0, .02)], M("cromo"), (.21, 0, .34), "-y")
    cylinder("Esfera del manómetro", (.21, -.021, .34), .026, .001, M("plastico_blanco_liso"), 24, AXES["-y"], bevel=0)
    box("Bornera", (-.04, 0, .21), (.07, .08, .03), blue, bevel=.006)


def ball_valve():
    brass = M("bronce")
    lathe("Cuerpo", [(0, -.04), (.018, -.04), (.02, -.03), (.028, -.015), (.028, .015), (.02, .03), (.018, .04), (0, .04)], brass, (0, 0, .03), "+x", 32)
    for s in (-1, 1):
        lathe("Niple", [(0, 0), (.0165, 0), (.0165, .05), (0, .05)], brass, (s * .04, 0, .03), "+x" if s > 0 else "-x")
        lathe("Tuerca", [(.0165, 0), (.022, 0), (.022, .012), (.0165, .012)], brass, (s * .04, 0, .03), "+x" if s > 0 else "-x", 6, closed=True)
    rod("Vástago", (0, 0, .055), (0, 0, .07), .006, brass)
    box("Palanca", (.04, 0, .074), (.10, .018, .006), M("esmalte_rojo_liso"), bevel=.002)


def gas_meter_cabinet():
    steel = M("acero_galvanizado")
    box("Gabinete", (0, .175, .45), (1.20, .35, .90), steel, bevel=.004)
    for x in (-.30, .30):
        door = box("Puerta", (x, -.004, .45), (.59, .012, .88), steel, bevel=.003)
        slots(door, [(x, 0, z) for z in [.10 + k * .03 for k in range(5)] + [.68 + k * .03 for k in range(5)]], (.40, .03, .01))
        lathe("Cerradura", [(0, 0), (.01, 0), (.01, .006), (0, .006)], M("cromo"), (x + (.24 if x < 0 else -.24), -.011, .45), "-y")
    box("Fondo de ventilación", (0, .006, .45), (1.16, .002, .86), M("plastico_negro"), bevel=0)
    box("Cartel", (0, -.0105, .45), (.30, .002, .10), M("esmalte_amarillo"), bevel=0)
    text_mesh("Leyenda", "GAS", (0, -.012, .45), .06, M("plastico_negro"))


def water_meter():
    brass = M("bronce")
    lathe("Cuerpo", [(0, -.07), (.02, -.07), (.03, -.04), (.04, -.02), (.04, .02), (.03, .04), (.02, .07), (0, .07)], brass, (0, 0, .04), "+x", 32)
    lathe("Totalizador", [(0, 0), (.042, 0), (.044, .02), (.04, .03), (0, .03)], brass, (0, 0, .07))
    cylinder("Esfera", (0, 0, .1), .034, .001, M("plastico_blanco_liso"), 32, bevel=0)
    text_mesh("Lectura", "00845", (0, .006, .1012), .008, M("plastico_negro"), rotation=(0, 0, 0))
    lathe("Visor", [(0, .03), (.036, .03), (.034, .035), (0, .036)], M("vidrio"), (0, 0, .07))
    for s in (-1, 1):
        lathe("Unión doble", [(.012, 0), (.022, 0), (.022, .03), (.012, .03)], brass, (s * .07, 0, .04), "+x" if s > 0 else "-x", 6, closed=True)
        lathe("Caño", [(0, 0), (.0135, 0), (.0135, .06), (0, .06)], M("acero_galvanizado"), (s * .10, 0, .04), "+x" if s > 0 else "-x")


def downpipe():
    galv = M("acero_galvanizado")
    tube_path("Caño pluvial", [(0, .30, 3.10), (0, .30, 2.95), (0, .08, 2.80), (0, .08, .25), (0, -.10, .08)], .055, galv, vertices=24, bend=.12)
    merge("Abrazaderas", [lathe("Abrazadera", [(.055, 0), (.06, 0), (.06, .03), (.055, .03)], M("acero_grafito"), (0, .08, z), segments=32, closed=True) for z in (.80, 1.80, 2.60)]
          + [box("Grapa", (0, .14, z + .015), (.02, .08, .02), M("acero_grafito"), bevel=.003) for z in (.80, 1.80, 2.60)])
    box("Pileta de patio", (0, -.10, .02), (.30, .30, .04), M("hormigon_vereda"), bevel=.006)


def floor_drain():
    inox = M("inox_electro")
    box("Marco", (0, 0, .007), (.20, .20, .006), inox, bevel=.002)
    grate = box("Rejilla", (0, 0, .011), (.17, .17, .004), inox, bevel=.001)
    slots(grate, [(-.07 + k * .014, 0, .011) for k in range(11)], (.006, .14, .02))
    box("Fondo", (0, 0, .0075), (.16, .16, .001), M("plastico_negro"), bevel=0)
    box("Muestra de piso", (0, 0, .002), (.40, .40, .004), M("azulejo_blanco"), bevel=.001)


def roof_drain():
    box("Membrana asfáltica", (0, 0, .002), (.80, .80, .004), M("asfalto"), bevel=.001)
    lathe("Brida", [(0, .004), (.20, .004), (.19, .014), (.09, .016), (0, .016)], M("fundicion"), segments=48)
    dome = lathe("Domo parahojas", [(0, .016), (.09, .016), (.088, .08), (.06, .14), (0, .16)], M("plastico_negro"), segments=48)
    slots(dome, [(.087 * math.cos(t), .087 * math.sin(t), .05) for t in (k * math.tau / 16 for k in range(16))], (.03, .012, .05))


def ridge_skylight():
    alu = M("acero_cepillado")
    # Zócalo hueco: brocal de hormigón de 10 cm alrededor del vano del techo (revisión humana, paso 30).
    curb = box("Zócalo", (0, 0, .10), (1.30, .90, .20), M("hormigon"), bevel=.004)
    cut(curb, cutter_box((0, 0, .10), (1.10, .70, .40)))
    frame = box("Marco base", (0, 0, .215), (1.24, .84, .03), alu, bevel=.003)
    cut(frame, cutter_box((0, 0, .215), (1.12, .72, .10)))
    for s in (-1, 1):
        g = box("Vidrio", (0, s * .21, .36), (1.18, .48, .012), M("vidrio_gris"), bevel=.002)
        g.rotation_euler = (math.radians(-s * 32), 0, 0)  # cada faldón baja hacia su lado
    rod("Cumbrera", (-.62, 0, .49), (.62, 0, .49), .022, alu, 16)
    for x in (-.62, 0, .62):
        for s in (-1, 1):
            rod("Cabio", (x, s * .42, .23), (x, 0, .49), .015, alu, 12)


def glass_dome():
    steel = M("acero_grafito")
    shell = [(1.0 * math.cos(math.radians(a)), .20 + 1.0 * math.sin(math.radians(a))) for a in range(0, 90, 5)] + [(0, 1.20)]
    inner = [(0, 1.19)] + [(.99 * math.cos(math.radians(a)), .20 + .99 * math.sin(math.radians(a))) for a in range(85, -1, -5)]
    lathe("Vidrio de cúpula", shell + inner, M("vidrio"), segments=96, closed=True)
    lathe("Anillo de base", [(.96, 0), (1.06, 0), (1.06, .20), (.96, .20)], M("hormigon"), segments=96, closed=True)
    ribs = []
    for k in range(16):
        t = k * math.tau / 16
        pts = [(1.006 * math.cos(math.radians(a)) * math.cos(t), 1.006 * math.cos(math.radians(a)) * math.sin(t), .20 + 1.006 * math.sin(math.radians(a))) for a in range(0, 86, 5)]
        ribs.append(tube_path("Costilla", pts, .012, steel, vertices=8, bend=0))
    for a in (25, 50, 70):
        r = 1.006 * math.cos(math.radians(a))
        z = .20 + 1.006 * math.sin(math.radians(a))
        ribs.append(lathe("Anillo", [(r - .01, z - .01), (r + .01, z - .01), (r + .01, z + .01), (r - .01, z + .01)], steel, segments=64, closed=True))
    ribs.append(lathe("Linterna", [(0, 1.18), (.10, 1.18), (.10, 1.22), (0, 1.23)], steel, segments=32))
    merge("Costillas", ribs)


def curtain_wall():
    alu = M("acero_grafito")
    for x in (-1.5, 0, 1.5):
        box("Parante", (x, .05, 1.75), (.06, .15, 3.5), alu, bevel=.004)
        box("Tapajunta", (x, -.035, 1.75), (.06, .03, 3.5), alu, bevel=.006)
    for z in (.03, 1.10, 1.30, 3.47):
        box("Travesaño", (0, .05, z), (3.0, .12, .06), alu, bevel=.004)
        box("Tapajunta", (0, -.025, z), (3.0, .02, .06), alu, bevel=.005)
    for x in (-.75, .75):
        box("Antepecho opaco", (x, .04, .57), (1.44, .02, 1.04), M("vidrio_negro"), bevel=.002)
        box("Vidrio de control solar", (x, .04, 1.20), (1.44, .02, .14), M("vidrio_gris"), bevel=.002)
        box("Vidrio de control solar", (x, .04, 2.385), (1.44, .02, 2.11), M("vidrio_gris"), bevel=.002)


def facade_panels():
    for x in (-1.0, 0, 1.0):
        box("Montante", (x, .06, 1.5), (.05, .06, 3.0), M("acero_galvanizado"), bevel=.002)
    merge("Paneles", [box("Panel de aluminio compuesto", (-1.0 + i * 1.0, 0, .5 + j * 1.0), (.985, .03, .985), M("acero_grafito"), bevel=.004) for i in range(3) for j in range(3)])
    box("Fondo de junta", (0, .04, 1.5), (3.0, .01, 3.0), M("plastico_negro"), bevel=0)


def sun_louvres():
    alu = M("acero_cepillado")
    for x in (-1.45, 0, 1.45):
        box("Ménsula", (x, .20, .52), (.02, .40, 1.05), alu, bevel=.003)
        box("Placa de anclaje", (x, .40, .52), (.10, .01, 1.10), alu, bevel=.002)
    profile = [(-.10, 0), (-.05, .012), (.04, .014), (.10, .004), (.10, -.002), (.04, .002), (-.05, -.004), (-.10, -.002)]
    merge("Lamas", [prism_x("Lama", [(y + .20, zz + .06 + k * .13) for y, zz in profile], 3.0, alu, bevel=.002) for k in range(8)])


def stone_cladding():
    box("Revoque de base", (0, .03, 1.0), (2.0, .04, 2.0), M("revoque"), bevel=.002)
    slabs = []
    for row in range(7):
        z = .005 + row * .305
        h = min(.30, 2.0 - z - .005)
        if h <= .02:
            continue
        x = -1.0 - (.30 if row % 2 else 0)
        while x < 1.0:
            x0, x1 = max(x + .0025, -1.0), min(x + .6 - .0025, 1.0)
            if x1 - x0 > .02:
                slabs.append(box("Placa de travertino", ((x0 + x1) / 2, 0, z + h / 2), (x1 - x0, .02, h), M("travertino"), bevel=.0015))
            x += .6
    merge("Placas", slabs)


# --------------------------------------------------------------------------- estructura

def round_column():
    conc = M("hormigon")
    lathe("Columna", [(0, 0), (.20, 0), (.20, 3.0), (0, 3.0)], conc, segments=48)
    merge("Juntas de encofrado", [lathe("Junta", [(.199, z), (.2015, z), (.2015, z + .006), (.199, z + .006)], conc, segments=48, closed=True) for z in (.6, 1.2, 1.8, 2.4)])


def precast_beam():
    prism_x("Viga T invertida", [(-.25, .01), (.25, .01), (.25, .16), (.10, .21), (.10, .56), (-.10, .56), (-.10, .21), (-.25, .16)], 4.0, M("hormigon"), bevel=.01)
    for x in (-1.9, 1.9):
        box("Apoyo de neopreno", (x, 0, .005), (.15, .40, .01), M("caucho"), bevel=.002)
    merge("Ganchos de izaje", [tube_path("Gancho", [(x - .05, 0, .55), (x - .05, 0, .62), (x + .05, 0, .62), (x + .05, 0, .55)], .008, M("acero_galvanizado"), vertices=8, bend=.03) for x in (-1.2, 1.2)])


def hollow_core():
    slab = prism_x("Losa alveolar", [(-.6, 0), (.6, 0), (.6, .20), (-.6, .20)], 4.0, M("hormigon"), bevel=.006)
    holes = [lathe("Cortador", [(0, 0), (.06, 0), (.06, 4.2), (0, 4.2)], None, (-2.1, y, .10), "+x", 24) for y in (-.45, -.27, -.09, .09, .27, .45)]
    hj = merge("Cortador alvéolos", holes)
    CUTTERS.append(hj)
    cut(slab, hj)
    box("Capa de compresión", (0, 0, .225), (4.0, 1.2, .05), M("hormigon_vereda"), bevel=.004)


def expansion_joint():
    for s in (-1, 1):
        box("Losa", (0, s * .275, .075), (1.0, .50, .15), M("hormigon_vereda"), bevel=.004)
    box("Cubrejunta", (0, 0, .153), (1.0, .14, .006), M("acero_cepillado"), bevel=.002)
    box("Inserto de caucho", (0, 0, .1565), (1.0, .02, .002), M("caucho"), bevel=0)
    merge("Tornillos", [cylinder("Tornillo", (x, s * .05, .1565), .004, .002, M("cromo"), 12, bevel=.0008) for x in (-.4, -.13, .13, .4) for s in (-1, 1)])


def glass_partition():
    chrome = M("cromo")
    box("Perfil U inferior", (0, 0, .015), (2.0, .04, .03), M("acero_cepillado"), bevel=.003)
    box("Perfil U superior", (0, 0, 2.685), (2.0, .04, .03), M("acero_cepillado"), bevel=.003)
    box("Vidrio fijo", (-.55, 0, 1.35), (.89, .010, 2.64), M("vidrio"), bevel=.002)
    box("Puerta de vidrio", (.45, 0, 1.12), (.88, .010, 2.18), M("vidrio"), bevel=.002)
    box("Vidrio sobre puerta", (.45, 0, 2.45), (.89, .010, .44), M("vidrio"), bevel=.002)
    fittings = [box("Herraje de punto", (x, 0, z), (.08, .03, .05), chrome, bevel=.006) for x, z in ((.06, .05), (.06, 2.19), (.84, 2.20))]
    fittings.append(box("Cerradura de piso", (.80, 0, .05), (.08, .03, .05), chrome, bevel=.006))
    merge("Herrajes", fittings)
    handle_bar("Manija exterior", (.80, -.005, .80), (.80, -.005, 1.40), .05, .012, M("inox_electro"))
    handle_bar("Manija interior", (.80, .005, .80), (.80, .005, 1.40), .05, .012, M("inox_electro"), axis="+y")


def door_closer_parts(origin):
    alu = M("acero_cepillado")
    o = Vector(origin)
    pivot = o + Vector((.10, -.04, 0))
    elbow = pivot + Vector((-.20, -.10, .06))
    shoe = pivot + Vector((-.28, .0, .08))
    parts = [box("Cuerpo del cierrapuertas", o, (.25, .05, .06), alu, bevel=.02),
             cylinder("Eje", pivot, .012, .03, alu, 16, bevel=.002),
             rod("Brazo principal", pivot, elbow, .008, alu, 12),
             rod("Brazo de ajuste", elbow, shoe, .008, alu, 12),
             box("Soporte del brazo", shoe + Vector((0, .02, 0)), (.06, .03, .03), alu, bevel=.006)]
    return merge("Cierrapuertas", parts)


def fire_door():
    steel = M("acero_grafito")
    frame_rect("Marco", -.53, .53, 0, 2.13, .02, .05, steel, depth=.10)
    box("Hoja", (0, 0, 1.06), (.96, .05, 2.08), steel, bevel=.003)
    tube_path("Barra antipánico", [(-.40, -.025, .95), (-.40, -.07, .97), (.42, -.07, .97), (.42, -.025, .95)], .016, M("esmalte_rojo_liso"), vertices=12, bend=.03)
    merge("Cajas de barra", [box("Caja de barra", (x, -.045, .96), (.08, .05, .08), M("esmalte_rojo_liso"), bevel=.008) for x in (-.42, .44)])
    door_closer_parts(Vector((.32, -.03, 2.02)))
    merge("Bisagras", [cylinder("Bisagra", (-.485, -.02, z), .009, .12, M("acero_galvanizado"), 16, bevel=.002) for z in (.25, 1.05, 1.85)])
    box("Cartel", (0, -.027, 1.55), (.40, .002, .12), M("esmalte_rojo_liso"), bevel=.001)
    text_mesh("Leyenda", "PUERTA CORTAFUEGO\nMANTENER CERRADA", (0, -.0285, 1.55), .03, M("plastico_blanco_liso"))


def door_closer():
    door_closer_parts(Vector((0, 0, .10)))
    box("Placa de montaje", (0, .03, .10), (.28, .01, .07), M("acero_cepillado"), bevel=.003)


# --------------------------------------------------------------------------- equipamiento

def mailboxes():
    box("Cuerpo", (0, .15, .50), (1.20, .30, 1.0), M("acero_grafito"), bevel=.004)
    doors = []
    for r in range(3):
        for c in range(4):
            x, z = -.45 + c * .30, .18 + r * .32
            doors.append(box("Puerta", (x, -.004, z), (.29, .01, .31), M("acero_cepillado"), bevel=.002))
            doors.append(box("Boca", (x, -.0095, z + .09), (.22, .004, .03), M("plastico_negro"), bevel=.002))
            doors.append(lathe("Cerradura", [(0, 0), (.008, 0), (.008, .004), (0, .004)], M("cromo"), (x + .10, -.009, z - .08), "-y"))
            doors.append(box("Tarjetero", (x - .05, -.0095, z - .08), (.10, .002, .03), M("plastico_blanco_liso"), bevel=0))
            doors.append(text_mesh("Número", f"{r + 1}{'ABCD'[c]}", (x - .05, -.0108, z - .08), .016, M("plastico_negro")))
    merge("Puertas", doors)


def parcel_locker():
    box("Cuerpo", (0, .30, 1.0), (1.80, .60, 2.0), M("laca_blanca"), bevel=.006)
    doors = []
    heights = (.15, .30, .45)
    for col, x in enumerate((-.75, -.45, .45, .75)):
        z, k = .05, 0
        while z < 1.90:
            h = min(heights[(col + k) % 3], 1.95 - z)
            doors.append(box("Puerta", (x, -.004, z + h / 2), (.29, .01, h - .006), M("esmalte_azul"), bevel=.002))
            doors.append(box("Tirador", (x + .11, -.012, z + h / 2), (.012, .012, min(.08, h * .5)), M("cromo"), bevel=.003))
            z += h
            k += 1
    merge("Puertas", doors)
    box("Terminal", (0, -.005, 1.0), (.58, .02, 1.90), M("pintura_equipo"), bevel=.004)
    box("Pantalla", (0, -.016, 1.35), (.40, .004, .30), M("vidrio_negro"), bevel=.002)
    text_mesh("Pantalla", "RETIRO DE PAQUETES\nIngrese su código", (0, -.0185, 1.38), .022, M("plastico_blanco_liso"))
    box("Lector QR", (0, -.016, 1.05), (.10, .004, .08), M("vidrio_negro"), bevel=.002)
    box("Indicador", (0, -.0185, 1.05), (.04, .001, .004), M("led_verde"), bevel=0)


def compactor():
    """Compactadora vertical de residuos (enfardadora) de sala de basura: gabinete de chapa con cabezal de prensa,
    cilindro hidráulico arriba, puerta de carga con mirilla de malla, puerta de expulsión con trabas y tablero."""
    blue, dark = M("esmalte_azul"), M("pintura_equipo")
    W, D, H = 1.10, .80, 2.05
    box("Base", (0, .40, .04), (W + .10, D + .10, .08), dark, bevel=.006)
    for x in (-W / 2 + .03, W / 2 - .03):
        for y in (.03, D - .03):
            box("Parante", (x, y, H / 2 + .08), (.06, .06, H), dark, bevel=.004)
    box("Lateral", (-W / 2 + .01, .40, H / 2 + .08), (.02, D - .06, H), blue, bevel=.003)
    box("Lateral", (W / 2 - .01, .40, H / 2 + .08), (.02, D - .06, H), blue, bevel=.003)
    box("Fondo", (0, D - .01, H / 2 + .08), (W - .06, .02, H), blue, bevel=.003)
    box("Cabezal de prensa", (0, .40, H + .20), (W + .04, D + .04, .30), blue, bevel=.008)
    lathe("Cilindro hidráulico", [(0, 0), (.09, 0), (.09, .50), (.07, .53), (0, .53)], dark, (0, .40, H + .35), segments=40)
    rod("Vástago", (0, .40, H + .88), (0, .40, H + .95), .035, M("cromo"), 20)
    box("Travesaño superior", (0, .40, H + .97), (W - .20, .12, .08), dark, bevel=.006)
    for x in (-.40, .40):
        box("Columna de guía", (x, .40, H + .60), (.08, .08, .70), dark, bevel=.004)
    # Puerta de carga superior (cerrada) con mirilla de malla y puerta inferior de expulsión.
    door = box("Puerta de carga", (0, -.01, 1.42), (W - .08, .03, .82), blue, bevel=.004)
    slots(door, [(x, -.01, 1.52) for x in [-.33 + k * .066 for k in range(11)]], (.035, .06, .30))
    box("Malla de la mirilla", (0, .005, 1.52), (.74, .004, .32), dark, bevel=0)
    handle_bar("Manija de carga", (-.20, -.025, 1.08), (.20, -.025, 1.08), .05, .015, M("cromo"))
    lower = box("Puerta de expulsión", (0, -.01, .55), (W - .08, .03, .88), blue, bevel=.004)
    for z in (.30, .80):
        box("Traba", (.38, -.04, z), (.12, .04, .05), dark, bevel=.008)
        rod("Palanca de traba", (.42, -.06, z), (.42, -.06, z + .14), .012, dark, 12)
    for x in (-.53, .53):
        for z in (.30, .80, 1.20, 1.65):
            cylinder("Bisagra", (x, -.02, z), .015, .10, dark, 16, bevel=.002)
    stripes = []
    for k in range(10):
        st = box("Franja de seguridad", (-.48 + k * .107, -.03, .985), (.05, .004, .10), M("esmalte_amarillo"), bevel=0)
        st.rotation_euler = (0, math.radians(45), 0)
        stripes.append(st)
    merge("Franjas", stripes)
    box("Banda negra", (0, -.029, .985), (W - .08, .003, .07), M("plastico_negro"), bevel=0)
    # Tablero lateral y grupo hidráulico.
    box("Tablero", (W / 2 + .06, .25, 1.30), (.10, .30, .40), dark, bevel=.006)
    for k, mat in enumerate(("led_verde", "esmalte_rojo_liso")):
        cylinder("Botón", (W / 2 + .112, .17 + k * .08, 1.38), .017, .012, M(mat), 20, AXES["+x"], bevel=.003)
    lathe("Parada de emergencia", [(0, 0), (.03, 0), (.035, .02), (.03, .035), (0, .04)], M("esmalte_rojo_liso"), (W / 2 + .11, .25, 1.22), "+x", 24)
    box("Cartel de peligro", (W / 2 + .112, .25, 1.48), (.002, .18, .07), M("esmalte_amarillo"), bevel=0)
    text_mesh("Peligro", "PELIGRO", (W / 2 + .114, .25, 1.48), .03, M("plastico_negro"), rotation=(math.pi / 2, 0, math.pi / 2), depth=.001)
    box("Grupo hidráulico", (W / 2 + .14, .45, .30), (.26, .45, .40), dark, bevel=.008)
    lathe("Motor", [(0, 0), (.08, 0), (.08, .22), (0, .22)], blue, (W / 2 + .14, .45, .50), segments=32)
    tube_path("Manguera", [(W / 2 + .14, .60, .55), (W / 2 + .14, .70, .90), (W / 2 + .02, .70, H + .30), (.10, .55, H + .45)], .014, M("caucho"), vertices=10, bend=.12)
    text_mesh("Rótulo", "COMPACTADORA", (0, -.032, H - .02), .06, M("plastico_blanco_liso"), depth=.002)


def cleaning_cart():
    grey = M("plastico_blanco_liso")
    box("Bandeja inferior", (0, 0, .12), (.90, .45, .04), grey, bevel=.01)
    box("Estante", (.20, 0, .75), (.45, .40, .03), grey, bevel=.01)
    merge("Parantes", [rod("Parante", (x, y, .14), (x, y, .74), .012, grey) for x in (-.02, .42) for y in (-.19, .19)])
    ring_frame = box("Bastidor de bolsa", (.20, 0, .45), (.40, .38, .02), grey, bevel=.006)
    cut(ring_frame, cutter_box((.20, 0, .45), (.33, .31, .1)))
    loft("Bolsa de residuos", [(.20, 0, .15, .15, .14, 3), (.20, 0, .40, .16, .15, 3), (.20, 0, .445, .165, .155, 2.5)], M("bolsa_residuos"), cap_top=False, subsurf=1, count=40)
    loft("Borde de la bolsa", [(.20, 0, .462, .17, .16, 2.5), (.20, 0, .468, .19, .18, 2.5), (.20, 0, .44, .205, .195, 2.5)], M("bolsa_residuos"), cap_bottom=False, cap_top=False, count=40)
    lathe("Balde", [(0, .14), (.15, .14), (.17, .40), (.165, .40), (.145, .145), (0, .145)], M("esmalte_amarillo"), (-.25, 0, 0), segments=48)
    lathe("Agua", [(0, .16), (.155, .16), (.16, .30), (0, .30)], M("agua"), (-.25, 0, 0))
    box("Escurridor", (-.25, .05, .47), (.20, .18, .14), M("esmalte_amarillo"), bevel=.02)
    rod("Palanca del escurridor", (-.25, .12, .50), (-.25, .18, .92), .012, M("plastico_negro"))
    for k, mat in enumerate(("plastico_azul", "esmalte_amarillo", "plastico_naranja")):
        lathe("Botella", [(0, 0), (.035, 0), (.035, .16), (.015, .20), (.015, .23), (0, .23)], M(mat), (.05 + k * .10, -.08, .765))
    rod("Mango de mopa", (-.42, .12, .14), (-.40, .14, 1.30), .012, M("acero_cepillado"))
    box("Mopa", (-.43, .10, .07), (.40, .10, .04), M("lino_blanco"), bevel=.015)
    rod("Manija", (.44, -.15, .95), (.44, .15, .95), .014, grey)
    merge("Soportes de manija", [rod("Soporte", (.42, y, .74), (.44, y, .95), .012, grey) for y in (-.15, .15)])
    wheels = []
    for x in (-.40, .40):
        for y in (-.18, .18):
            wheels += caster(x, y, .04)
    merge("Ruedas", wheels)


def floor_polisher():
    lathe("Carcasa", [(0, .02), (.22, .02), (.23, .04), (.22, .10), (.15, .12), (.15, .30), (.13, .33), (0, .34)], M("esmalte_rojo_liso"), segments=64)
    lathe("Paragolpes", [(.22, .02), (.235, .02), (.235, .06), (.22, .06)], M("caucho"), segments=64, closed=True)
    lathe("Disco", [(0, 0), (.20, 0), (.20, .02), (0, .02)], M("plastico_negro"), segments=48)
    tube_path("Mango", [(0, .10, .30), (0, .35, .70), (0, .55, 1.05)], .016, M("acero_cepillado"), vertices=12, bend=.1)
    box("Comando", (0, .57, 1.08), (.40, .06, .05), M("plastico_negro"), bevel=.012)
    merge("Empuñaduras", [rod("Empuñadura", (s * .20, .57, 1.08), (s * .30, .57, 1.08), .018, M("caucho")) for s in (-1, 1)])


def gel_dispenser():
    box("Cuerpo", (0, .06, .14), (.12, .11, .26), M("plastico_blanco_liso"), bevel=.012)
    box("Visor", (0, -.0005, .17), (.06, .002, .10), M("vidrio"), bevel=.002)
    box("Nivel de gel", (0, .01, .15), (.05, .01, .06), M("agua"), bevel=0)
    box("Palanca", (0, -.005, .04), (.10, .03, .05), M("plastico_azul"), bevel=.008)
    box("Bandeja de goteo", (0, .02, -.04), (.10, .08, .015), M("plastico_blanco_liso"), bevel=.004)
    text_mesh("Leyenda", "ALCOHOL EN GEL", (0, -.0015, .245), .009, M("plastico_azul"))


def soap_dispenser():
    box("Cuerpo", (0, .04, .10), (.12, .08, .20), M("inox_electro"), bevel=.01)
    box("Visor", (0, -.0005, .13), (.015, .002, .08), M("vidrio_negro"), bevel=.001)
    box("Pulsador", (0, -.006, .035), (.06, .012, .04), M("inox_electro"), bevel=.005)
    lathe("Pico", [(0, 0), (.006, 0), (.006, .01), (0, .01)], M("plastico_negro"), (0, .02, 0), "-z")


def hand_dryer():
    loft("Cuerpo", [(0, .05, 0, .13, .05, 3), (0, .06, .05, .15, .08, 4), (0, .07, .25, .15, .08, 4), (0, .075, .30, .13, .06, 3)], M("plastico_blanco_liso"), subsurf=1, count=48)
    box("Boca de aire", (0, .04, .005), (.14, .03, .01), M("plastico_negro"), bevel=.004)
    box("Sensor", (0, -.016, .06), (.03, .004, .015), M("vidrio_negro"), bevel=.002)
    merge("Rejilla", [box("Ranura", (-.06 + k * .015, -.0145, .22), (.006, .004, .05), M("plastico_negro"), bevel=.001) for k in range(9)])


def drinking_fountain():
    inox = M("inox_electro")
    box("Respaldo", (0, .22, .55), (.40, .03, .80), inox, bevel=.004)
    basin = box("Pileta", (0, .02, .90), (.40, .38, .10), inox, bevel=.03)
    cut(basin, cutter(loft("Cortador", [(0, 0, .87, .17, .15, 4), (0, 0, .96, .17, .15, 4)], None)))
    lathe("Desagüe", [(0, 0), (.02, 0), (.02, .003), (0, .004)], M("cromo"), (0, 0, .87))
    tube_path("Pico", [(0, .12, .95), (0, .10, 1.0), (0, .06, 1.0)], .01, M("cromo"), vertices=12, bend=.03)
    box("Pulsador", (.21, .02, .90), (.02, .06, .06), inox, bevel=.006)
    box("Llenador de botellas", (0, .17, 1.25), (.30, .10, .30), inox, bevel=.02)
    rod("Pico del llenador", (0, .14, 1.12), (0, .14, 1.08), .008, M("cromo"))
    box("Sensor", (0, .119, 1.18), (.03, .002, .015), M("vidrio_negro"), bevel=0)
    text_mesh("Leyenda", "AGUA POTABLE", (0, .119, 1.32), .02, M("plastico_negro"))


def vending_machine():
    black = M("pintura_equipo")
    shell = box("Gabinete", (0, .40, .915), (.90, .80, 1.83), black, bevel=.01)
    cut(shell, cutter_box((-.10, .28, 1.05), (.62, .60, 1.30)))  # abre el frente para el vidrio
    box("Fondo iluminado", (-.10, .57, 1.05), (.62, .02, 1.30), M("difusor_frio"), bevel=0)
    box("Vidrio", (-.10, .02, 1.05), (.64, .008, 1.32), M("vidrio"), bevel=.002)
    colors = ["esmalte_rojo_liso", "esmalte_amarillo", "esmalte_azul", "plastico_naranja", "laca_blanca"]
    trays, spirals, goods = [], [], []
    for r in range(5):
        z = .48 + r * .25
        trays.append(box("Bandeja", (-.10, .30, z), (.62, .52, .006), M("acero_galvanizado"), bevel=0))
        for c in range(5):
            x = -.36 + c * .13
            pts = [(x + .035 * math.cos(t), .08 + .40 * t / (6 * math.tau), z + .04 + .035 * math.sin(t)) for t in [i * .4 for i in range(int(6 * math.tau / .4))]]
            spirals.append(tube_path("Espiral", pts, .0025, M("acero_cepillado"), vertices=6, bend=0))
            mat = M(colors[(r + c) % 5])
            for d in range(3):
                y = .10 + d * .13
                if r < 2:
                    goods.append(lathe("Lata", [(0, 0), (.028, 0), (.033, .01), (.033, .11), (.028, .12), (0, .12)], mat, (x, y, z + .006), segments=24))
                else:
                    goods.append(loft("Paquete", [(x, y, z + .01, .05, .012, 4), (x, y, z + .10, .05, .02, 4), (x, y, z + .17, .045, .01, 4)], mat, count=24))
    merge("Bandejas", trays)
    merge("Espirales", spirals)
    merge("Productos", goods)
    box("Panel lateral", (.33, -.004, 1.05), (.20, .012, 1.30), black, bevel=.003)
    box("Display", (.33, -.011, 1.45), (.14, .002, .05), M("vidrio_negro"), bevel=0)
    text_mesh("Display", "ELIJA SU PRODUCTO", (.33, -.0125, 1.45), .009, M("led_verde"))
    keys = []
    for k in range(12):
        x, z = .29 + (k % 3) * .04, 1.33 - (k // 3) * .04
        keys.append(box("Tecla", (x, -.012, z), (.03, .006, .03), M("acero_cepillado"), bevel=.004))
        keys.append(text_mesh("Leyenda", "123456789*0#"[k], (x, -.0155, z), .012, M("plastico_negro")))
    merge("Teclado", keys)
    box("Lector de tarjetas", (.33, -.012, 1.12), (.12, .01, .08), M("vidrio_negro"), bevel=.004)
    box("Boca de monedas", (.33, -.012, 1.0), (.03, .01, .05), M("cromo"), bevel=.004)
    box("Boca de retiro", (-.10, -.004, .22), (.60, .012, .22), black, bevel=.004)
    box("Tapa de retiro", (-.10, -.012, .22), (.56, .006, .18), M("vidrio_negro"), bevel=.003)


def ticket_dispenser():
    steel = M("inox_electro")
    lathe("Base", [(0, 0), (.20, 0), (.20, .02), (.18, .03), (0, .03)], steel, segments=48)
    rod("Columna", (0, 0, .03), (0, 0, .95), .03, steel, 32)
    box("Cabezal", (0, 0, 1.05), (.24, .16, .22), M("esmalte_rojo_liso"), bevel=.02)
    lathe("Botón", [(0, 0), (.025, 0), (.025, .01), (.02, .015), (0, .016)], M("plastico_blanco_liso"), (0, -.08, 1.10), "-y")
    box("Boca de ticket", (0, -.081, 1.00), (.08, .004, .006), M("plastico_negro"), bevel=0)
    ticket = box("Ticket", (0, -.10, .985), (.05, .04, .0008), M("plastico_blanco_liso"), bevel=0)
    ticket.rotation_euler = (math.radians(-30), 0, 0)
    text_mesh("Leyenda", "TOME SU NÚMERO", (0, -.0815, 1.14), .016, M("plastico_blanco_liso"))


def corporate_sign():
    alu = M("acero_cepillado")
    box("Base", (0, 0, .10), (1.10, .40, .20), M("hormigon"), bevel=.006)
    box("Monolito", (0, 0, 1.60), (1.0, .30, 2.80), alu, bevel=.006)
    box("Banda", (0, -.152, 2.55), (1.0, .006, .55), M("acero_grafito"), bevel=.001)
    lathe("Logo", [(.08, 0), (.12, 0), (.12, .02), (.08, .02)], M("esmalte_azul"), (0, -.155, 2.62), "-y", 48, closed=True)
    text_mesh("Nombre", "TORRE NORTE", (0, -.17, 2.40), .10, M("plastico_blanco_liso"), depth=.02)
    text_mesh("Rubro", "OFICINAS", (0, -.16, 2.15), .06, M("acero_grafito"), depth=.008)
    text_mesh("Número", "1250", (0, -.16, .55), .22, M("acero_grafito"), depth=.02)


BUILDERS = {
    104: louvre_grille, 105: axial_fan, 109: electricity_meter, 110: dry_transformer, 112: battery_bank, 113: water_tank,
    114: booster_pump, 116: ball_valve, 117: gas_meter_cabinet, 118: water_meter, 119: downpipe, 120: floor_drain,
    121: roof_drain, 122: ridge_skylight, 123: glass_dome, 124: curtain_wall, 125: facade_panels, 126: sun_louvres,
    127: stone_cladding, 128: round_column, 129: precast_beam, 130: hollow_core, 131: expansion_joint, 132: glass_partition,
    133: fire_door, 134: door_closer, 136: mailboxes, 137: parcel_locker, 139: compactor, 140: cleaning_cart,
    141: floor_polisher, 142: gel_dispenser, 143: soap_dispenser, 144: hand_dryer, 145: drinking_fountain,
    148: vending_machine, 149: ticket_dispenser, 160: corporate_sign,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
