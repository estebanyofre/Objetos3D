"""Lote PR-L3 (avenida). Paso 34: semáforos, cartelería comercial, frentes de local, banderas, bicicletas públicas,
tranvía y equipos de tecnología urbana (31 IDs).

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Los objetos de fachada tienen el dorso en y = 0.
Leyendas genéricas e inventadas; sin marcas, operadores ni escudos reales.
"""
import math
import random

import bpy
from mathutils import Vector, Matrix

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, lathe, loft, cutter_box, cut, merge, finish, handle_bar
from furniture import text_mesh
from neighborhood import extrude_y, torus, joined_cutter, moved, fabric
from roads import prism

M = pbr.get

DESCRIPTIONS = {
    340: "Semáforo vehicular de tres luces de 300 mm con viseras, placa de contraste con borde blanco y soporte.",
    341: "Semáforo peatonal de dos luces con figuras de peatón detenido y caminando, viseras y soporte.",
    342: "Semáforo para ciclistas de tres luces de 200 mm con pictograma de bicicleta, viseras y soporte.",
    343: "Poste semafórico de 4,8 m con ménsula de 3 m, semáforo vehicular colgado, peatonal, pulsador y base.",
    344: "Controlador semafórico en gabinete de vereda con puerta, ventilación, rotulado y zócalo de hormigón.",
    355: "Tótem informativo digital de dos caras con pantallas, cabezal con leyenda y base.",
    356: "Pantalla publicitaria LED de 4,0 × 2,4 m sobre columna, con marco, contenido genérico y gabinete técnico.",
    357: "Cartel comercial luminoso de doble faz en ménsula de pared, con leyenda genérica.",
    358: "Cartel publicitario gigante de 8 × 4 m sobre monoposte de 8 m, con pasarela, baranda, reflectores y gráfica genérica.",
    359: "Marquesina comercial de acero y vidrio de 4,0 × 1,5 m con tensores a la fachada.",
    360: "Toldo retráctil extendido de 3,5 × 2,5 m con cofre, brazos articulados, lona a franjas y faldón.",
    362: "Vidriera de comercio de 4,0 × 3,0 m con perfilería de aluminio, vidrios, umbral y franja para cartel.",
    363: "Puerta automática de vidrio de dos hojas corredizas con paños fijos, cabezal con sensor y guía de piso.",
    364: "Vitrina de exhibición de vidrio con base, tres estantes, iluminación y objetos exhibidos.",
    365: "Exhibidor de promociones de cartón con cabezal OFERTA, tres estantes y cajas.",
    366: "Banderola publicitaria de lona en doble brazo sobre tramo de columna de alumbrado.",
    367: "Poste de banderas de 8 m de aluminio con base, remate, driza y bandera genérica.",
    368: "Bandera municipal genérica en asta inclinada de pared con soporte, de 1,5 × 1,0 m.",
    369: "Soporte para bicicletas de tres arcos de acero inoxidable sobre riel de anclaje.",
    370: "Estación de bicicletas públicas con tótem, seis anclajes y techito (sin bicicletas).",
    380: "Tramo de catenaria de tranvía de 12 m con dos postes, ménsulas, aisladores, sustentador e hilo de contacto.",
    381: "Tramo de vía de tranvía de 4 m con dos rieles de garganta embutidos en losa de hormigón y adoquines.",
    382: "Marquesina de acceso al metro con estructura de acero, techo de vidrio, escalera, barandas y cartel.",
    391: "Armario de control de tráfico doble con antena, ventilación, cerraduras y rotulado.",
    392: "Cámara lectora de patentes con iluminador infrarrojo, visera y ménsula en tramo de poste.",
    393: "Sensor de calidad del aire con abrigo de platos, gabinete, antena y panel solar sobre poste.",
    394: "Estación meteorológica urbana con anemómetro, veleta, abrigo, pluviómetro, panel solar y gabinete en mástil.",
    395: "Pantalla de información de colectivos en poste con líneas, destinos y minutos de llegada.",
    396: "Panel de cuenta regresiva peatonal con dígitos ámbar, mano y visera.",
    397: "Contador de bicicletas en tótem con pantalla de conteo diario y anual y pictograma.",
    398: "Tótem SOS de emergencia con pulsador, intercomunicador, cámara y baliza azul.",
}


# --------------------------------------------------------------------------- semáforos

def _signal_head(x, y, z, n=3, r=.15, lit=0, lens_mats=None, symbols=None, back=True):
    """Cuerpo de semáforo de n luces apiladas (de arriba abajo), frente hacia −Y. lit = índice encendido."""
    pitch = 2 * r + .06
    H = n * pitch + .04
    parts = [box("Cuerpo", (x, y, z), (2 * r + .08, .22, H), M("pintura_antracita"), bevel=.02)]
    if back:
        parts.append(box("Placa de contraste", (x, y + .12, z), (2 * r + .36, .02, H + .24), M("plastico_negro"), bevel=.01))
        parts.append(box("Borde blanco", (x, y + .131, z), (2 * r + .38, .002, H + .26), M("esmalte_blanco"), bevel=0))
    lenses = []
    for k in range(n):
        cz = z + H / 2 - .02 - pitch / 2 - k * pitch
        mat = lens_mats[k] if lens_mats else ("lente_apagada")
        lenses.append(lathe("Lente", [(0, 0), (r, 0), (r * .98, .012), (0, .02)], M(mat if k == lit else "lente_apagada"), (x, y - .111, cz), "-y", 40))
        visor = lathe("Visera", [(r + .005, 0), (r + .012, 0), (r + .012, .22), (r + .005, .22)], M("plastico_negro"), (x, y - .11, cz), "-y", 40, closed=True)
        cut(visor, cutter_box((x, y - .30, cz - r - .05), (2 * r + .1, .30, 2 * r)))
        parts.append(visor)
        if symbols and symbols[k]:
            parts.append(symbols[k](x, y - .132, cz, r, M(mat if k == lit else "lente_apagada")))
    return merge("Semáforo", parts + lenses)


def _walker(walking):
    def make(x, y, z, r, mat):
        s = r * 1.6
        p = [sphere("Cabeza", (x, y, z + .55 * s / 1.6 * 1.0), .07 * s, M("plastico_negro"), segments=12)]
        if walking:
            segs = [((0, .35), (0, -.05)), ((0, .25), (-.18, .05)), ((0, .25), (.18, .12)), ((0, -.05), (-.15, -.45)), ((0, -.05), (.17, -.42))]
        else:
            segs = [((0, .35), (0, -.08)), ((0, .25), (-.10, -.05)), ((0, .25), (.10, -.05)), ((0, -.08), (-.06, -.48)), ((0, -.08), (.06, -.48))]
        for (a, b) in segs:
            p.append(rod("Trazo", (x + a[0] * s * .55, y, z + a[1] * s * .55), (x + b[0] * s * .55, y, z + b[1] * s * .55), .028 * s, M("plastico_negro"), 8))
        return merge("Figura", p)
    return make


def _bike_symbol(x, y, z, r, mat):
    s = r * .9
    parts = [torus("Rueda", (x - .45 * s, y, z - .2 * s), .26 * s, .03 * s, M("plastico_negro"), "+y", 24, 6),
             torus("Rueda", (x + .45 * s, y, z - .2 * s), .26 * s, .03 * s, M("plastico_negro"), "+y", 24, 6)]
    for a, b in (((-.45, -.2), (-.05, -.2)), ((-.05, -.2), (.25, .2)), ((.25, .2), (-.20, .2)), ((-.20, .2), (-.45, -.2)), ((.25, .2), (.45, -.2)), ((-.20, .2), (-.25, .35)), ((.25, .2), (.22, .35))):
        parts.append(rod("Cuadro", (x + a[0] * s, y, z + a[1] * s), (x + b[0] * s, y, z + b[1] * s), .03 * s, M("plastico_negro"), 8))
    return merge("Pictograma", parts)


def _bracket(x, y, z0, z1):
    return merge("Soporte", [box("Abrazadera", (x, y + .13, z), (.12, .06, .05), M("acero_galvanizado"), bevel=.006) for z in (z0, z1)] +
                 [rod("Tubo de soporte", (x, y + .16, z0 - .1), (x, y + .16, z1 + .1), .04, M("acero_galvanizado"), 16)])


def traffic_light():
    _signal_head(0, 0, 1.0, 3, .15, lit=0, lens_mats=("led_rojo", "led_ambar", "led_verde"))
    _bracket(0, 0, .65, 1.35)


def pedestrian_light():
    _signal_head(0, 0, .75, 2, .15, lit=1, lens_mats=("led_rojo", "led_verde"), symbols=(_walker(False), _walker(True)))
    _bracket(0, 0, .55, .95)


def bicycle_light():
    _signal_head(0, 0, .65, 3, .10, lit=2, lens_mats=("led_rojo", "led_ambar", "led_verde"), symbols=(_bike_symbol, _bike_symbol, _bike_symbol))
    _bracket(0, 0, .45, .85)


def signal_pole():
    steel = M("acero_galvanizado")
    box("Base", (0, 0, .015), (.40, .40, .03), steel, bevel=.004)
    lathe("Poste", [(0, 0), (.09, 0), (.08, 4.6), (.075, 4.8), (0, 4.8)], steel, segments=40)
    tube_path("Ménsula", [(0, 0, 4.50), (.4, 0, 4.62), (3.0, 0, 4.75)], .055, steel, vertices=16, bend=.4)
    rod("Tensor", (0, 0, 4.0), (1.6, 0, 4.68), .015, steel, 8)
    moved(traffic_light, Vector((2.4, -.20, 3.30)))
    moved(pedestrian_light, Vector((0, -.25, 2.0)))
    box("Pulsador", (0, -.10, 1.10), (.10, .06, .16), M("esmalte_amarillo"), bevel=.01)
    cylinder("Botón", (0, -.135, 1.08), .022, .01, M("cromo"), 24, AXES["-y"], bevel=.002)
    text_mesh("Leyenda", "PULSE", (0, -.131, 1.15), .018, M("plastico_negro"), depth=.0006)


def _street_cabinet(W, D, H, label, color="chapa_prepintada"):
    gray = M(color)
    box("Zócalo", (0, 0, .10), (W + .06, D + .06, .20), M("hormigon"), bevel=.008)
    box("Gabinete", (0, 0, .20 + H / 2), (W, D, H), gray, bevel=.01)
    box("Techo", (0, 0, .20 + H + .015), (W + .06, D + .06, .03), gray, bevel=.006)
    n = 2 if W > .7 else 1
    dw = W / n
    for i in range(n):
        cx = -W / 2 + dw * (i + .5)
        box("Puerta", (cx, -D / 2 - .004, .20 + H / 2), (dw - .02, .008, H - .06), gray, bevel=.004)
        hx = cx + (dw / 2 - .06) * (1 if i == 0 and n == 2 else -1 if n == 2 else 1)
        handle_bar("Manija", (hx, -D / 2 - .01, .20 + H * .45), (hx, -D / 2 - .01, .20 + H * .55), .02, .008, M("acero_grafito"), axis="-y")
        merge("Ventilación", [box("Lama", (cx, -D / 2 - .009, .30 + k * .025), (dw * .6, .006, .01), gray, bevel=.002) for k in range(5)])
    box("Etiqueta", (-W / 2 + dw / 2, -D / 2 - .009, .20 + H - .12), (min(.30, dw * .8), .002, .08), M("esmalte_amarillo"), bevel=.001)
    text_mesh("Rótulo", label, (-W / 2 + dw / 2, -D / 2 - .0105, .20 + H - .12), .02, M("plastico_negro"), depth=.0006)


def signal_controller():
    _street_cabinet(.70, .40, 1.20, "CONTROL\nDE TRÁNSITO")


def traffic_cabinet():
    _street_cabinet(1.10, .45, 1.30, "TRÁNSITO\nNO ABRIR")
    rod("Antena", (.40, 0, 1.53), (.40, 0, 1.95), .008, M("plastico_negro"), 8)
    sphere("Punta de antena", (.40, 0, 1.95), .012, M("plastico_negro"), segments=8)


# --------------------------------------------------------------------------- pantallas y carteles

def _screen(name, cx, y, cz, w, h, lines, facing=-1, size=None):
    rot = (math.pi / 2, 0, 0 if facing < 0 else math.pi)
    parts = [box(name, (cx, y, cz), (w, .004, h), M("vidrio_negro"), bevel=0)]
    size = size or h / (len(lines) * 1.8)
    for k, (text, mat) in enumerate(lines):
        z = cz + h / 2 - (k + .75) * h / len(lines)
        parts.append(text_mesh("Texto", text, (cx, y + facing * .0025, z), size, M(mat), rotation=rot, depth=.0006))
    return merge(name, parts)


def info_totem():
    dark = M("pintura_antracita")
    box("Base", (0, 0, .04), (.70, .40, .08), M("hormigon"), bevel=.008)
    box("Cuerpo", (0, 0, 1.10), (.62, .22, 2.0), dark, bevel=.02)
    box("Cabezal", (0, 0, 2.20), (.66, .26, .20), M("esmalte_azul"), bevel=.012)
    for s in (-1, 1):
        _screen("Pantalla", 0, s * .112, 1.30, .50, .90, [("INFORMACIÓN", "led_blanco"), ("PLAZA CENTRAL 300 m", "led_ambar"), ("SUBTE  150 m", "led_ambar"), ("17:45   22 °C", "led_verde")], facing=s, size=.032)
        text_mesh("Cabezal", "INFO", (0, s * .131, 2.20), .09, M("esmalte_blanco"), rotation=(math.pi / 2, 0, 0 if s < 0 else math.pi), depth=.002)


def led_billboard():
    steel = M("pintura_antracita")
    lathe("Columna", [(0, 0), (.25, 0), (.25, 3.2), (0, 3.2)], steel, segments=48)
    box("Base", (0, 0, .10), (.9, .9, .20), M("hormigon"), bevel=.01)
    box("Marco", (0, 0, 4.4), (4.2, .40, 2.6), steel, bevel=.02)
    rng = random.Random(356)
    panel = [box("Pantalla", (0, -.202, 4.4), (4.0, .004, 2.4), M("vidrio_negro"), bevel=0)]
    for i in range(10):
        for j in range(6):
            if rng.random() < .55:
                panel.append(box("Bloque de imagen", (-1.8 + i * .4, -.205, 3.4 + j * .4), (.38, .002, .38), M(rng.choice(("led_azul", "led_ambar", "led_blanco"))), bevel=0))
    merge("Pantalla", panel)
    text_mesh("Leyenda", "TU MARCA AQUÍ", (0, -.209, 4.4), .32, M("esmalte_blanco"), depth=.004)
    box("Gabinete técnico", (0, .40, 2.0), (.50, .30, .80), steel, bevel=.01)
    box("Dorso", (0, .202, 4.4), (4.0, .004, 2.4), M("chapa_prepintada"), bevel=0)


def shop_lightbox():
    box("Placa de pared", (0, -.01, 2.6), (.20, .02, .30), M("acero_grafito"), bevel=.003)
    for z in (2.50, 2.70):
        rod("Ménsula", (0, -.02, z), (0, -.15, z), .015, M("acero_grafito"), 12)
    body = box("Caja luminosa", (0, -.45, 2.60), (.08, .60, .60), M("acero_grafito"), bevel=.01)
    for s in (-1, 1):
        box("Acrílico", (s * .041, -.45, 2.60), (.002, .54, .54), M("difusor"), bevel=0)
        text_mesh("Leyenda", "CAFÉ\nBAR", (s * .043, -.45, 2.60), .11, M("esmalte_rojo"), rotation=(math.pi / 2, 0, s * math.pi / 2), depth=.003)


def giant_billboard():
    steel = M("pintura_antracita")
    lathe("Monoposte", [(0, 0), (.45, 0), (.38, 8.0), (0, 8.0)], M("acero_galvanizado"), segments=48)
    box("Fundación", (0, 0, .15), (1.6, 1.6, .30), M("hormigon"), bevel=.01)
    box("Bastidor", (0, .25, 10.0), (8.4, .30, 4.4), steel, bevel=.02)
    box("Cabezal", (0, .25, 8.0), (1.2, .5, .5), steel, bevel=.02)
    face = [box("Lona", (0, .095, 10.0), (8.0, .004, 4.0), M("esmalte_blanco"), bevel=0),
            box("Franja", (0, .092, 11.2), (8.0, .002, 1.2), M("esmalte_azul"), bevel=0),
            box("Franja", (-2.4, .092, 9.4), (3.0, .002, 2.6), M("esmalte_amarillo"), bevel=0)]
    merge("Gráfica", face)
    text_mesh("Titular", "VERANO EN LA CIUDAD", (0, .088, 11.2), .55, M("esmalte_blanco"), depth=.006)
    text_mesh("Bajada", "TU ANUNCIO\nAQUÍ", (1.6, .088, 9.4), .45, M("esmalte_azul"), depth=.006)
    box("Pasarela", (0, -.30, 7.85), (8.0, .70, .04), M("acero_galvanizado"), bevel=.004)
    for x in [-4.0 + k * 1.0 for k in range(9)]:
        rod("Parante de baranda", (x, -.62, 7.87), (x, -.62, 8.87), .018, M("acero_galvanizado"), 8)
    rod("Pasamanos", (-4.0, -.62, 8.87), (4.0, -.62, 8.87), .022, M("acero_galvanizado"), 10)
    rod("Baranda media", (-4.0, -.62, 8.40), (4.0, -.62, 8.40), .016, M("acero_galvanizado"), 10)
    for x in (-3.0, -1.0, 1.0, 3.0):
        tube_path("Brazo de reflector", [(x, -.30, 7.9), (x, -.80, 7.9), (x, -1.1, 8.1)], .02, steel, vertices=8, bend=.08)
        box("Reflector", (x, -1.15, 8.15), (.30, .12, .18), steel, bevel=.01)
        box("Vidrio", (x, -1.15, 8.24), (.26, .10, .004), M("led_blanco"), bevel=0)
    for k in range(32):
        rod("Peldaño", (-.30, 0, .5 + k * .23), (-.30, -.25, .5 + k * .23), .012, M("acero_galvanizado"), 8)


def shop_canopy():
    steel = M("acero_grafito")
    W, P = 4.0, 1.5
    box("Placa de amure", (0, -.005, 2.8), (W, .01, .14), steel, bevel=.002)
    for x in (-1.9, -.95, 0, .95, 1.9):
        box("Ménsula", (x, -P / 2, 2.78), (.06, P, .10), steel, bevel=.004)
        rod("Tensor", (x, -.01, 3.55), (x, -P + .05, 2.84), .010, M("cromo"), 10)
        box("Placa de tensor", (x, -.005, 3.55), (.10, .01, .12), steel, bevel=.002)
    box("Vidrio laminado", (0, -P / 2, 2.85), (W - .02, P - .02, .02), M("vidrio"), bevel=.002)
    box("Perfil frontal", (0, -P + .02, 2.80), (W, .04, .14), steel, bevel=.004)


def retractable_awning():
    W, P = 3.5, 2.5
    box("Cofre", (0, -.10, 2.80), (W + .10, .20, .18), M("esmalte_blanco"), bevel=.03)
    slope = math.radians(14)
    def canvas(u, v):
        return Vector((-W / 2 + u * W, -.18 - v * P * math.cos(slope), 2.72 - v * P * math.sin(slope) - .03 * math.sin(math.pi * u) * math.sin(math.pi * v)))
    stripes = 10
    for k in range(stripes):
        u0, u1 = k / stripes, (k + 1) / stripes
        fabric("Lona", 4, 16, lambda u, v, u0=u0, u1=u1: canvas(u0 + u * (u1 - u0), v), M("lona_verde" if k % 2 == 0 else "lona_cruda"), .003, soft=False)
    yf, zf = -.18 - P * math.cos(slope), 2.72 - P * math.sin(slope)
    box("Barra de carga", (0, yf, zf), (W, .06, .06), M("esmalte_blanco"), bevel=.01)
    for k in range(stripes):
        x0 = -W / 2 + (k + .5) * W / stripes
        fabric("Faldón", 2, 3, lambda u, v, x0=x0: Vector((x0 - W / stripes / 2 + u * W / stripes, yf - .035, zf - .02 - v * .25 + (.03 * math.sin(u * math.pi) if v > .9 else 0))), M("lona_verde" if k % 2 == 0 else "lona_cruda"), .003, soft=False)
    for s in (-1, 1):
        x = s * (W / 2 - .30)
        elbow = Vector((x - s * .25, -1.2, 2.28))
        tube_path("Brazo", [(x, -.20, 2.72), tuple(elbow)], .025, M("esmalte_blanco"), vertices=10, bend=0)
        tube_path("Brazo", [tuple(elbow), (x, yf + .04, zf - .03)], .022, M("esmalte_blanco"), vertices=10, bend=0)
        cylinder("Codo", tuple(elbow), .04, .07, M("acero_grafito"), 20, bevel=.006)
        box("Soporte de brazo", (x, -.03, 2.72), (.10, .06, .14), M("acero_grafito"), bevel=.006)


def _alu_frame(x0, x1, z0, z1, y, mat, depth=.06, w=.06):
    return [box("Perfil", ((x0 + x1) / 2, y, z0 + w / 2), (x1 - x0, depth, w), mat, bevel=.003),
            box("Perfil", ((x0 + x1) / 2, y, z1 - w / 2), (x1 - x0, depth, w), mat, bevel=.003),
            box("Perfil", (x0 + w / 2, y, (z0 + z1) / 2), (w, depth, z1 - z0), mat, bevel=.003),
            box("Perfil", (x1 - w / 2, y, (z0 + z1) / 2), (w, depth, z1 - z0), mat, bevel=.003)]


def shop_window():
    alu = M("acero_grafito")
    W, H = 4.0, 3.0
    frames = _alu_frame(-W / 2, W / 2, 0, H, -.03, alu)
    frames += [box("Travesaño", (0, -.03, 2.35), (W, .06, .06), alu, bevel=.003)]
    frames += [box("Parante", (x, -.03, 1.175), (.06, .06, 2.35), alu, bevel=.003) for x in (-.65, .65)]
    merge("Perfilería", frames)
    for x0, x1 in ((-W / 2 + .06, -.68), (.68, W / 2 - .06)):
        box("Vidrio", ((x0 + x1) / 2, -.03, 1.20), (x1 - x0, .012, 2.24), M("vidrio"), bevel=.001)
    box("Puerta de vidrio", (0, -.035, 1.12), (1.24, .012, 2.18), M("vidrio"), bevel=.001)
    handle_bar("Tirador", (.45, -.07, .90), (.45, -.07, 1.40), .035, .014, M("cromo"), axis="-y")
    box("Franja para cartel", (0, -.03, 2.66), (W - .12, .02, .56), M("esmalte_blanco"), bevel=.003)
    text_mesh("Cartel", "LOCAL", (0, -.042, 2.66), .26, M("pintura_antracita"), depth=.004)
    box("Umbral", (0, -.10, .015), (W, .20, .03), M("granito"), bevel=.004)
    box("Vinilo", (-1.35, -.037, 1.60), (1.0, .001, .12), M("esmalte_rojo"), bevel=0)
    text_mesh("Horario", "ABIERTO 9 A 20", (-1.35, -.0385, 1.60), .05, M("esmalte_blanco"), depth=.0005)


def automatic_door():
    alu = M("acero_cepillado")
    W, H = 3.2, 2.5
    merge("Marco", _alu_frame(-W / 2, W / 2, 0, H, -.04, alu, depth=.08))
    box("Cabezal", (0, -.12, H + .10), (W, .20, .20), alu, bevel=.008)
    box("Sensor", (0, -.225, H + .06), (.20, .02, .05), M("plastico_negro"), bevel=.006)
    lathe("Luz de sensor", [(0, 0), (.006, 0), (.006, .004), (0, .004)], M("led_rojo"), (.07, -.236, H + .06), "-y", 12)
    for s in (-1, 1):
        box("Paño fijo", (s * 1.20, -.04, H / 2), (.70, .012, H - .12), M("vidrio"), bevel=.001)
        x = s * .40
        leaf = _alu_frame(x - .40, x + .40, .02, H - .04, -.10, alu, depth=.04, w=.04)
        merge("Hoja corrediza", leaf)
        box("Vidrio de hoja", (x, -.10, H / 2), (.72, .010, H - .14), M("vidrio"), bevel=.001)
        box("Franja de seguridad", (x, -.106, 1.0), (.72, .001, .06), M("vinilo_turquesa"), bevel=0)
    box("Guía de piso", (0, -.10, .005), (W, .04, .01), alu, bevel=.002)
    text_mesh("Leyenda", "PUERTA AUTOMÁTICA", (0, -.107, 1.10), .035, M("esmalte_blanco"), depth=.0005)


def display_case():
    wood = M("nogal")
    box("Base", (0, 0, .45), (.90, .50, .90), wood, bevel=.006)
    box("Zócalo", (0, -.01, .04), (.86, .44, .08), M("pintura_antracita"), bevel=.003)
    for x in (-.445, .445):
        box("Vidrio lateral", (x, 0, 1.40), (.01, .48, 1.0), M("vidrio"), bevel=.001)
    box("Vidrio frontal", (0, -.245, 1.40), (.88, .01, 1.0), M("vidrio"), bevel=.001)
    box("Fondo", (0, .245, 1.40), (.88, .01, 1.0), M("espejo"), bevel=.001)
    box("Techo", (0, 0, 1.92), (.92, .52, .04), wood, bevel=.004)
    box("Luz", (0, 0, 1.897), (.80, .06, .006), M("led_blanco"), bevel=0)
    rng = random.Random(364)
    items = []
    for k, z in enumerate((.92, 1.25, 1.58)):
        box("Estante", (0, 0, z), (.86, .46, .008), M("vidrio"), bevel=.001)
        for i in range(4):
            x = -.30 + i * .20
            kind = (i + k) % 3
            if kind == 0:
                items.append(lathe("Jarrón", [(0, 0), (.035, 0), (.05, .06), (.03, .14), (.035, .16), (0, .16)], M(rng.choice(("ceramica_sanitaria", "terracota", "esmalte_azul"))), (x, 0, z + .004), segments=24))
            elif kind == 1:
                items.append(box("Estuche", (x, 0, z + .03), (.12, .08, .05), M("tapizado_vivo"), bevel=.01))
                items.append(torus("Anillo", (x, -.01, z + .062), .012, .002, M("bronce"), "+y", 16, 6))
            else:
                items.append(sphere("Esfera", (x, 0, z + .06), .05, M("cromo"), segments=24))
    merge("Objetos", items)
    rod("Cerradura", (.30, -.25, .80), (.30, -.27, .80), .01, M("cromo"), 12)


def promo_stand():
    card = M("carton")
    box("Base", (0, 0, .05), (.62, .42, .10), M("esmalte_rojo"), bevel=.004)
    for x in (-.30, .30):
        box("Lateral", (x, 0, .75), (.02, .40, 1.40), card, bevel=.002)
    box("Fondo", (0, .195, .75), (.60, .01, 1.40), card, bevel=.002)
    rng = random.Random(365)
    boxes = []
    for z in (.10, .55, 1.0):
        box("Estante", (0, 0, z), (.58, .38, .015), card, bevel=.002)
        box("Pestaña", (0, -.195, z + .03), (.58, .006, .06), M("esmalte_rojo"), bevel=.001)
        for i in range(4):
            for j in range(2):
                boxes.append(box("Caja", (-.21 + i * .14, -.09 + j * .17, z + .0075 + .11), (.12, .15, .22), M(rng.choice(("esmalte_amarillo", "esmalte_azul", "esmalte_blanco"))), bevel=.003))
    merge("Cajas", boxes)
    box("Cabezal", (0, -.01, 1.60), (.70, .03, .36), M("esmalte_rojo"), bevel=.006)
    text_mesh("Oferta", "OFERTA", (0, -.027, 1.64), .11, M("esmalte_amarillo"), depth=.003)
    text_mesh("Precio", "2 × 1", (0, -.027, 1.50), .07, M("esmalte_blanco"), depth=.002)


def _flag(name, x0, z_top, w, h, mats, y=0.0, wave=.06, axis_x=True):
    n = len(mats)
    objs = []
    for k, m in enumerate(mats):
        def p(u, v, k=k):
            uu = u
            xx = x0 + uu * w
            return Vector((xx, y + wave * math.sin(uu * 5.0 + 1.0) * uu, z_top - (k + v) * h / n))
        objs.append(fabric(name, 24, 4, p, M(m), .002, soft=False))
    return objs


def street_banner():
    steel = M("acero_galvanizado")
    lathe("Tramo de columna", [(0, 0), (.09, 0), (.07, 5.0), (0, 5.0)], steel, segments=40)
    for z in (4.6, 2.6):
        rod("Brazo", (0, 0, z), (.95, 0, z), .02, steel, 12)
        box("Abrazadera", (0, 0, z), (.18, .18, .06), steel, bevel=.006)
    def p(u, v):
        return Vector((.10 + u * .80, .02 * math.sin(v * 6), 4.55 - v * 1.90))
    fabric("Banderola", 12, 24, p, M("esmalte_azul"), .003, soft=False)
    text_mesh("Leyenda", "FESTIVAL\nDE OTOÑO", (.50, -.03, 3.90), .10, M("esmalte_blanco"), depth=.002)
    text_mesh("Fecha", "12 AL 20\nDE ABRIL", (.50, -.03, 3.10), .07, M("esmalte_amarillo"), depth=.002)


def flagpole():
    alu = M("acero_cepillado")
    box("Base", (0, 0, .10), (.6, .6, .20), M("hormigon"), bevel=.01)
    lathe("Asta", [(0, 0), (.06, 0), (.03, 8.0), (0, 8.0)], alu, segments=32)
    sphere("Remate", (0, 0, 8.05), .06, M("bronce"), segments=24)
    rod("Driza", (.035, 0, 7.9), (.06, 0, 1.2), .003, M("soga"), 6)
    box("Cornamusa", (.07, 0, 1.2), (.03, .02, .10), M("cromo"), bevel=.004)
    _flag("Bandera", .03, 7.90, 1.5, 1.0, ("esmalte_azul", "esmalte_blanco", "esmalte_azul"), wave=.08)


def municipal_flag():
    steel = M("acero_grafito")
    box("Placa de pared", (0, -.01, 2.6), (.16, .02, .22), steel, bevel=.003)
    tilt = math.radians(35)
    d = Vector((0, -math.cos(tilt), math.sin(tilt)))
    base = Vector((0, -.03, 2.6))
    tip = base + d * 2.0
    rod("Asta", tuple(base), tuple(tip), .02, M("esmalte_blanco"), 16)
    sphere("Remate", tuple(tip + d * .04), .035, M("bronce"), segments=16)
    objs = []
    for k, m in enumerate(("esmalte_amarillo", "esmalte_blanco", "esmalte_azul")):
        def p(u, v, k=k):
            along = base + d * (.5 + u * 1.45)
            return along + Vector((.05 * math.sin(u * 4.5) * u, 0, -(k + v) * .40 - .02))
        objs.append(fabric("Bandera", 24, 4, p, M(m), .002, soft=False))
    center = base + d * 1.2 + Vector((-.012, 0, -.60))
    torus("Escudo", tuple(center), .14, .02, M("bronce"), "+x", 32, 8)


def bike_rack():
    steel = M("inox_electro")
    box("Riel", (0, 0, .015), (2.0, .10, .03), M("acero_galvanizado"), bevel=.004)
    for x in (-.75, 0, .75):
        tube_path("Arco", [(x, -.35, .03), (x, -.35, .65), (x, .35, .65), (x, .35, .03)], .025, steel, vertices=16, bend=.20)
        for y in (-.35, .35):
            box("Placa", (x, y, .006), (.10, .10, .012), steel, bevel=.002)


def bike_share_station():
    dark, green = M("pintura_antracita"), M("lona_verde")
    box("Plataforma", (0, 0, .03), (4.4, .80, .06), M("hormigon_vereda"), bevel=.006)
    box("Riel", (.40, .20, .10), (3.4, .16, .08), dark, bevel=.006)
    for k in range(6):
        x = -1.0 + k * .56
        body = loft("Anclaje", [(x, .20, .14, .08, .07, 3), (x, .20, .70, .07, .06, 3), (x, .14, .80, .07, .08, 3)], dark, count=40)
        box("Cerrojo", (x, .07, .74), (.08, .04, .08), M("plastico_negro"), bevel=.01)
        lathe("Luz", [(0, 0), (.012, 0), (.012, .004), (0, .004)], M("led_verde"), (x, .049, .76), "-y", 12)
        box("Número", (x, .125, .60), (.06, .004, .04), M("esmalte_blanco"), bevel=.001)
    box("Tótem", (-1.70, .10, 1.10), (.50, .30, 2.10), green, bevel=.02)
    box("Pantalla", (-1.70, -.052, 1.40), (.30, .004, .22), M("vidrio_negro"), bevel=.002)
    text_mesh("Leyenda", "BICIS\nPÚBLICAS", (-1.70, -.054, 1.85), .06, M("esmalte_blanco"), depth=.002)
    text_mesh("Disponibles", "LIBRES: 6", (-1.70, -.0545, 1.40), .03, M("led_verde"), depth=.0006)
    box("Lector", (-1.70, -.06, 1.15), (.12, .02, .08), M("plastico_negro"), bevel=.008)
    box("Techito", (-1.70, .10, 2.20), (.60, .40, .04), M("acero_cepillado"), bevel=.006)


# --------------------------------------------------------------------------- tranvía y metro

def _groove_rail(name, length, x, top=0.0):
    # Riel de garganta (Ri60) simplificado: patín, alma, hongo y labio de garganta.
    prof = [(-.090, -.180), (.090, -.180), (.090, -.168), (.012, -.155), (.012, -.04), (.040, -.03), (.040, 0), (-.005, 0), (-.005, -.035), (-.040, -.035), (-.040, 0), (-.060, 0), (-.060, -.03), (-.012, -.04), (-.012, -.155), (-.090, -.168)]
    return prism(name, [(u, z + top) for u, z in prof][::-1], length, M("acero_grafito"), .002, axis="y", origin=(x, 0, 0))


def tram_track():
    L = 4.0
    rails = []
    for x in (-.7175, .7175):
        r = _groove_rail("Riel", L, x)
        r.location.x = x
    box("Losa de hormigón", (0, 0, -.20), (2.40, L, .30), M("hormigon"), bevel=.006)
    rng = random.Random(381)
    stones = []
    for j in range(int(L / .20)):
        y = -L / 2 + .10 + j * .20
        for x in [-1.10 + i * .20 for i in range(12)]:
            if any(abs(x - rx) < .14 for rx in (-.7175, .7175)):
                continue
            stones.append(box("Adoquín", (x + (.05 if j % 2 else 0), y, -.025 + rng.uniform(-.002, .002)), (.185, .185, .05), M("adoquin"), bevel=.008))
    merge("Adoquines", stones)
    for rx in (-.7175, .7175):
        for s in (-1, 1):
            box("Banda de caucho", (rx + s * .08, 0, -.025), (.05, L, .05), M("caucho"), bevel=.003)


def tram_catenary():
    steel = M("acero_galvanizado")
    span = 12.0
    for y in (-span / 2, span / 2):
        lathe("Poste", [(0, 0), (.14, 0), (.11, 7.5), (0, 7.5)], steel, (-3.0, y, 0), segments=32)
        box("Base", (-3.0, y, .10), (.6, .6, .20), M("hormigon"), bevel=.008)
        tube_path("Ménsula", [(-3.0, y, 6.8), (-1.0, y, 6.9), (.2, y, 6.9)], .035, steel, vertices=12, bend=.3)
        rod("Tirante", (-3.0, y, 7.4), (-.4, y, 6.92), .012, steel, 8)
        for x in (-.3, .3):
            lathe("Aislador", [(0, 0), (.04, 0), (.05, .03), (.04, .06), (.05, .09), (.04, .12), (0, .12)], M("ceramica_sanitaria"), (x, y, 6.75), segments=20)
        rod("Péndola", (0, y, 6.75), (0, y, 6.0), .004, M("bronce"), 6)
    sag = .25
    msg = [(0, -span / 2 + span * t, 6.75 - sag * 4 * t * (1 - t)) for t in [k / 24 for k in range(25)]]
    tube_path("Sustentador", msg, .006, M("bronce"), vertices=8, bend=0)
    tube_path("Hilo de contacto", [(0, -span / 2, 6.0), (0, span / 2, 6.0)], .0055, M("bronce"), vertices=8, bend=0)
    for t in (.25, .5, .75):
        y = -span / 2 + span * t
        rod("Péndola", (0, y, 6.75 - sag * 4 * t * (1 - t)), (0, y, 6.0), .002, M("bronce"), 6)


def metro_canopy():
    steel = M("pintura_antracita")
    L, W = 4.0, 2.0
    slab = box("Vereda", (0, -.5, -.10), (W + 1.2, L + 1.0, .20), M("hormigon_vereda"), bevel=.006)
    cut(slab, cutter_box((0, 0, -.10), (W - .2, L, .40)))
    steps = []
    for k in range(12):
        steps.append(box("Escalón", (0, -L / 2 + .15 + k * .30, -.10 - (k + 1) * .17), (W - .2, .30, .17), M("granito"), bevel=.004))
    merge("Escalera", steps)
    for x in (-(W - .2) / 2 - .05, (W - .2) / 2 + .05):
        box("Muro", (x, 0, -1.10), (.10, L, 2.2), M("hormigon"), bevel=.004)
        for y in (-L / 2 + .1, L / 2 - .1):
            rod("Parante", (x, y, 0), (x, y, 1.0), .025, M("acero_cepillado"), 12)
        rod("Baranda", (x, -L / 2 + .1, 1.0), (x, L / 2 - .1, 1.0), .03, M("acero_cepillado"), 16)
        box("Vidrio de baranda", (x, 0, .52), (.012, L - .3, .9), M("vidrio"), bevel=.001)
    box("Muro de fondo", (0, L / 2 + .05, -1.10), (W, .10, 2.2), M("hormigon"), bevel=.004)
    for x in (-W / 2 + .05, W / 2 - .05):
        for y in (-L / 2 + .2, L / 2 - .2):
            box("Columna", (x, y, 1.40), (.10, .10, 2.80), steel, bevel=.004)
    for y in (-L / 2 + .2, L / 2 - .2):
        box("Viga", (0, y, 2.86), (W + .2, .12, .14), steel, bevel=.004)
    for x in (-W / 2 + .05, W / 2 - .05):
        box("Viga", (x, 0, 2.86), (.12, L, .14), steel, bevel=.004)
    box("Techo de vidrio", (0, 0, 2.95), (W + .3, L + .2, .02), M("vidrio"), bevel=.002)
    box("Cartel", (0, -L / 2 + .14, 2.55), (1.2, .08, .35), M("esmalte_azul"), bevel=.01)
    text_mesh("Leyenda", "METRO", (0, -L / 2 + .095, 2.55), .18, M("esmalte_blanco"), depth=.003)


# --------------------------------------------------------------------------- tecnología urbana

def _pole_segment(h=3.5, r=.07):
    lathe("Tramo de poste", [(0, 0), (r, 0), (r * .9, h), (0, h)], M("acero_galvanizado"), segments=32)
    box("Base", (0, 0, .015), (.35, .35, .03), M("acero_galvanizado"), bevel=.004)


def plate_camera():
    _pole_segment()
    tube_path("Ménsula", [(0, 0, 3.2), (0, -.4, 3.3), (0, -.6, 3.3)], .03, M("acero_galvanizado"), vertices=10, bend=.1)
    cam = box("Carcasa", (0, -.75, 3.25), (.14, .40, .14), M("esmalte_blanco"), bevel=.02)
    box("Visera", (0, -.78, 3.33), (.17, .44, .01), M("esmalte_blanco"), bevel=.004)
    cylinder("Lente", (0, -.955, 3.25), .045, .01, M("vidrio_negro"), 32, AXES["-y"], bevel=.002)
    box("Iluminador infrarrojo", (0, -.80, 3.13), (.14, .30, .08), M("plastico_negro"), bevel=.01)
    merge("Leds", [cylinder("Led", (-.04 + i * .02, -.952, 3.13), .006, .003, M("led_rojo"), 8, AXES["-y"], bevel=0) for i in range(5)])
    tube_path("Cable", [(0, -.55, 3.25), (0, -.3, 3.2), (0, -.05, 3.0)], .006, M("plastico_negro"), vertices=8, bend=.05)
    box("Cartel", (0, -.075, 2.4), (.30, .01, .20), M("esmalte_azul"), bevel=.003)
    text_mesh("Leyenda", "CONTROL\nDE PATENTES", (0, -.081, 2.4), .025, M("esmalte_blanco"), depth=.0006)


def _radiation_shield(x, y, z, n=8):
    return merge("Abrigo", [lathe("Plato", [(0, 0), (.075, .012), (.075, .016), (0, .004)], M("plastico_blanco_liso"), (x, y, z + k * .028), segments=32) for k in range(n)] +
                 [rod("Varilla", (x + .06 * math.cos(t), y + .06 * math.sin(t), z), (x + .06 * math.cos(t), y + .06 * math.sin(t), z + n * .028), .003, M("cromo"), 6) for t in (0, 2.1, 4.2)])


def air_sensor():
    _pole_segment()
    rod("Brazo", (0, 0, 3.0), (0, -.35, 3.0), .02, M("acero_galvanizado"), 10)
    box("Gabinete", (0, -.40, 2.80), (.22, .12, .30), M("esmalte_blanco"), bevel=.015)
    _radiation_shield(0, -.40, 3.02)
    box("Panel solar", (0, -.20, 3.50), (.40, .30, .02), M("vidrio_negro"), bevel=.003).rotation_euler.x = math.radians(-30)
    rod("Soporte de panel", (0, 0, 3.40), (0, -.12, 3.45), .015, M("acero_galvanizado"), 8)
    rod("Antena", (.09, -.40, 2.95), (.09, -.40, 3.20), .006, M("plastico_negro"), 8)
    text_mesh("Leyenda", "CALIDAD\nDEL AIRE", (0, -.461, 2.78), .025, M("esmalte_azul"), depth=.0006)


def weather_station():
    _pole_segment(h=4.5, r=.05)
    top = 4.5
    rod("Cruceta", (-.50, 0, top - .10), (.50, 0, top - .10), .02, M("acero_galvanizado"), 10)
    # Anemómetro de cazoletas y veleta.
    rod("Eje", (-.50, 0, top - .10), (-.50, 0, top + .15), .01, M("acero_galvanizado"), 8)
    for a in range(3):
        t = a * math.tau / 3
        tip = Vector((-.50 + .12 * math.cos(t), .12 * math.sin(t), top + .15))
        rod("Brazo", (-.50, 0, top + .15), tuple(tip), .004, M("cromo"), 6)
        cup = lathe("Cazoleta", [(0, 0), (.03, 0), (.032, .006), (.005, .03), (0, .03)], M("plastico_negro"), tuple(tip), "+x", 16)
        cup.rotation_euler.z = t
    rod("Eje", (.50, 0, top - .10), (.50, 0, top + .10), .01, M("acero_galvanizado"), 8)
    rod("Veleta", (.30, 0, top + .10), (.72, 0, top + .10), .006, M("cromo"), 8)
    extrude_y("Aleta", [(.60, top + .05), (.74, top + .05), (.74, top + .17), (.66, top + .17)], -.003, .003, M("plastico_negro"), bevel=0)
    _radiation_shield(.18, -.20, 2.9)
    rod("Brazo", (0, 0, 3.0), (.18, -.20, 3.0), .015, M("acero_galvanizado"), 8)
    lathe("Pluviómetro", [(0, 0), (.08, 0), (.08, .30), (.09, .32), (.07, .32), (0, .30)], M("plastico_blanco_liso"), (-.25, -.15, 3.6), segments=32)
    rod("Brazo", (0, 0, 3.6), (-.25, -.15, 3.6), .015, M("acero_galvanizado"), 8)
    box("Gabinete", (0, -.12, 1.90), (.30, .14, .40), M("esmalte_blanco"), bevel=.015)
    box("Panel solar", (0, -.18, 2.50), (.45, .35, .02), M("vidrio_negro"), bevel=.003).rotation_euler.x = math.radians(-35)
    text_mesh("Leyenda", "ESTACIÓN\nMETEOROLÓGICA", (0, -.191, 1.92), .022, M("esmalte_azul"), depth=.0006)


def bus_info_display():
    _pole_segment(h=3.0, r=.06)
    box("Carcasa", (0, -.10, 2.55), (.90, .14, .40), M("pintura_antracita"), bevel=.015)
    _screen("Pantalla", 0, -.172, 2.55, .82, .32, [("152  RETIRO        3 MIN", "led_ambar"), ("29   LA BOCA        8 MIN", "led_ambar"), ("60   CONSTITUCIÓN  12 MIN", "led_ambar")], size=.035)
    box("Visera", (0, -.18, 2.78), (.94, .10, .02), M("pintura_antracita"), bevel=.004)
    text_mesh("Parada", "PARADA 1234", (0, -.172, 2.30), .03, M("esmalte_blanco"), depth=.0006)


def countdown_panel():
    body = box("Carcasa", (0, 0, .30), (.40, .20, .40), M("pintura_antracita"), bevel=.02)
    box("Placa de contraste", (0, .11, .30), (.60, .02, .60), M("plastico_negro"), bevel=.01)
    box("Visera", (0, -.18, .51), (.40, .16, .01), M("plastico_negro"), bevel=.003)
    box("Vidrio", (0, -.101, .30), (.34, .002, .34), M("vidrio_negro"), bevel=0)
    text_mesh("Dígitos", "15", (.05, -.103, .30), .20, M("led_ambar"), depth=.001)
    extrude_y("Mano", [(-.15, .20), (-.07, .20), (-.07, .38), (-.09, .40), (-.11, .38), (-.13, .40), (-.15, .38)], -.104, -.102, M("led_rojo"), bevel=0)
    _bracket(0, 0, .15, .45)


def bike_counter():
    green = M("lona_verde")
    box("Base", (0, 0, .03), (.60, .40, .06), M("hormigon"), bevel=.006)
    box("Tótem", (0, 0, 1.06), (.50, .25, 2.0), green, bevel=.02)
    _screen("Pantalla", 0, -.127, 1.40, .40, .60, [("HOY", "led_blanco"), ("1.234", "led_verde"), ("AÑO", "led_blanco"), ("215.870", "led_verde")], size=.055)
    _bike_symbol(0, -.13, 1.90, .25, None)
    text_mesh("Leyenda", "CONTADOR DE BICIS", (0, -.127, .70), .03, M("esmalte_blanco"), depth=.001)
    box("Sensor en calzada", (0, -1.0, .002), (1.2, .30, .004), M("caucho"), bevel=.001)


def sos_totem():
    body = M("esmalte_amarillo")
    box("Base", (0, 0, .03), (.50, .50, .06), M("hormigon"), bevel=.006)
    loft("Columna", [(0, 0, .06, .16, .12, 3), (0, 0, 2.20, .16, .12, 3)], body, count=48)
    box("Panel", (0, -.121, 1.30), (.24, .004, .50), M("pintura_antracita"), bevel=.003)
    cylinder("Pulsador SOS", (0, -.13, 1.40), .05, .02, M("esmalte_rojo_liso"), 40, AXES["-y"], bevel=.004)
    text_mesh("SOS", "SOS", (0, -.141, 1.40), .035, M("esmalte_blanco"), depth=.001)
    merge("Rejilla de parlante", [cylinder("Agujero", (-.04 + i * .02, -.124, 1.18 + j * .02), .005, .002, M("plastico_negro"), 8, AXES["-y"], bevel=0) for i in range(5) for j in range(3)])
    cylinder("Cámara", (0, -.13, 1.62), .025, .02, M("vidrio_negro"), 24, AXES["-y"], bevel=.004)
    lathe("Baliza", [(0, 0), (.07, 0), (.07, .14), (.05, .17), (0, .18)], M("led_azul"), (0, 0, 2.20), segments=32)
    text_mesh("Leyenda", "EMERGENCIAS", (0, -.124, 1.95), .03, M("esmalte_rojo"), depth=.001)


BUILDERS = {
    340: traffic_light, 341: pedestrian_light, 342: bicycle_light, 343: signal_pole, 344: signal_controller,
    355: info_totem, 356: led_billboard, 357: shop_lightbox, 358: giant_billboard, 359: shop_canopy, 360: retractable_awning,
    362: shop_window, 363: automatic_door, 364: display_case, 365: promo_stand, 366: street_banner, 367: flagpole,
    368: municipal_flag, 369: bike_rack, 370: bike_share_station, 380: tram_catenary, 381: tram_track, 382: metro_canopy,
    391: traffic_cabinet, 392: plate_camera, 393: air_sensor, 394: weather_station, 395: bus_info_display,
    396: countdown_panel, 397: bike_counter, 398: sos_totem,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
