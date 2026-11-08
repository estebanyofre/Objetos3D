"""Lote PR-L4 (ciudad). Paso 35: estacionamiento y carga, obra, feria, monumentos, control de tránsito, ferrocarril y
obras civiles (29 IDs). El food truck (299) va con los vehículos.

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Monumentos y leyendas inventados; sin obras ni marcas reales.
"""
import math
import random

import bpy
from mathutils import Vector, Matrix

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, lathe, loft, cutter_box, cut, merge, finish, handle_bar
from furniture import text_mesh
from neighborhood import extrude_y, torus, joined_cutter, moved, fabric, sweep, rect_section
from roads import prism
from avenue import _signal_head, _bracket, _pole_segment, _screen, _flag

M = pbr.get

DESCRIPTIONS = {
    270: "Parquímetro con cabezal de pantalla, teclado, ranura de monedas, lector de tarjetas, panel solar y cartel, sobre poste.",
    271: "Estación de carga para autos eléctricos con dos conectores y cables, pantalla, anillo LED, bolardos y demarcación.",
    272: "Surtidor de combustible doble con displays, seis picos con mangueras, isla de hormigón y defensas.",
    274: "Marquesina de parada de colectivo con techo de vidrio, panel trasero, banco, plano de líneas y cartel de parada.",
    289: "Torre grúa de 30 m con mástil reticulado, pluma de 40 m, contrapluma con contrapesos, cabina, carro y gancho.",
    290: "Valla de obra de tres paños de malla de 3,5 m con bases de hormigón, abrazaderas y lona con leyenda.",
    291: "Andamio tubular de dos cuerpos y dos niveles con marcos, crucetas, plataformas, barandas, rodapiés y bases.",
    292: "Mezcladora de cemento portátil de 150 L con trompo, corona, motor, volante de vuelco, ruedas y soporte.",
    293: "Pilote prefabricado de hormigón de 8 m y 35 × 35 cm con punta, ganchos de izaje, apoyado en dos tacos de madera.",
    294: "Baño químico de polietileno azul con puerta, indicador libre/ocupado, ventilación y techo traslúcido.",
    295: "Caseta de obra en contenedor de 6 m con chapa ondulada, puerta, ventana con reja, escalón y equipo de aire.",
    296: "Cartel inmobiliario de 2,0 × 1,2 m sobre dos postes con leyenda de venta y teléfono genérico.",
    300: "Puesto de feria artesanal con estructura de caño, techo de lona a dos aguas, mesa con mantel y artesanías.",
    301: "Monumento histórico genérico: estela de granito sobre gradas con medallón y corona de bronce y placas.",
    302: "Estatua ecuestre estilizada de bronce sobre pedestal de granito con placa.",
    303: "Obelisco de granito de 15 m con piramidión sobre basamento escalonado.",
    304: "Fuente monumental de 6 m con pileta, dos tazas, columna central, láminas y chorros de agua.",
    305: "Reloj de torre de 12 m de ladrillo con cuatro cuadrantes, agujas, cornisas y chapitel.",
    308: "Cámara de vigilancia de tránsito tipo domo en brazo sobre poste de 6 m con gabinete.",
    309: "Radar de velocidad en gabinete sobre poste con flash, cartel de control de velocidad y base.",
    310: "Semáforo ferroviario de tres luces con pantalla de contraste, escalera, plataforma y mástil.",
    311: "Señalización de paso a nivel: cruz de San Andrés, dos luces rojas intermitentes, campana y cartel.",
    312: "Barrera ferroviaria con gabinete de accionamiento, brazo de 6 m a franjas con luces, contrapeso y apoyo.",
    315: "Tramo de vía férrea de 6 m con dos rieles, fijaciones, durmientes de hormigón y balasto.",
    316: "Durmiente ferroviario monobloque de hormigón de 2,60 m con placas de asiento y fijaciones elásticas.",
    317: "Tramo de puente vehicular de 20 m con tablero, vigas, defensas metálicas, veredas, pilas y estribos.",
    318: "Pasarela peatonal de 20 m con vigas reticuladas, piso, barandas, techo y dos escaleras.",
    319: "Boca de túnel vehicular con portal de hormigón, tramo de 15 m, calzada, veredas, luminarias y cartel.",
    320: "Boca de acceso al subte con escalera, barandas, columna con cartel luminoso y plano.",
}


# --------------------------------------------------------------------------- estacionamiento y carga

def parking_meter():
    dark = M("pintura_antracita")
    box("Base", (0, 0, .015), (.25, .25, .03), M("acero_galvanizado"), bevel=.004)
    box("Poste", (0, 0, .60), (.10, .10, 1.20), dark, bevel=.006)
    head = box("Cabezal", (0, 0, 1.45), (.34, .26, .50), dark, bevel=.03)
    _screen("Pantalla", 0, -.132, 1.58, .22, .10, [("ESTACIONAMIENTO", "led_blanco"), ("$ 0,00", "led_verde")], size=.016)
    merge("Teclado", [box("Tecla", (-.05 + (k % 3) * .05, -.133, 1.46 - (k // 3) * .035), (.04, .006, .025), M("acero_cepillado"), bevel=.003) for k in range(9)])
    box("Ranura de monedas", (.10, -.133, 1.45), (.03, .006, .05), M("acero_cepillado"), bevel=.003)
    box("Lector de tarjetas", (.10, -.135, 1.33), (.06, .01, .08), M("vidrio_negro"), bevel=.004)
    box("Panel solar", (0, .02, 1.72), (.30, .20, .015), M("vidrio_negro"), bevel=.002).rotation_euler.x = math.radians(20)
    box("Cartel", (0, -.055, .95), (.24, .006, .30), M("esmalte_azul"), bevel=.002)
    text_mesh("E", "E", (0, -.059, 1.03), .10, M("esmalte_blanco"), depth=.001)
    text_mesh("Leyenda", "MEDIDO\nLUN A VIE", (0, -.059, .89), .025, M("esmalte_blanco"), depth=.0006)


def ev_charger():
    green = M("lona_verde")
    box("Demarcación", (0, -1.4, .001), (2.6, 5.0, .002), M("pintura_vial_verde"), bevel=0)
    box("Base", (0, .15, .05), (.60, .40, .10), M("hormigon"), bevel=.008)
    body = loft("Columna", [(0, .15, .10, .22, .14, 4), (0, .15, 1.55, .22, .14, 4), (0, .15, 1.62, .18, .10, 4)], M("esmalte_blanco"), count=48)
    box("Frente", (0, .009, .95), (.36, .004, 1.20), green, bevel=.002)
    _screen("Pantalla", 0, .005, 1.30, .22, .14, [("CARGA RÁPIDA", "led_blanco"), ("LIBRE", "led_verde")], size=.02)
    torus("Anillo LED", (0, .009, 1.52), .05, .006, M("led_verde"), "+y", 32, 6)
    for s in (-1, 1):
        box("Funda de conector", (s * .26, .15, 1.05), (.08, .12, .16), M("plastico_negro"), bevel=.02)
        tube_path("Cable", [(s * .16, .10, .70), (s * .45, -.10, .25), (s * .40, -.05, .55), (s * .30, .10, 1.00)], .018, M("plastico_negro"), vertices=12, bend=.12)
        box("Conector", (s * .26, .15, 1.13), (.06, .06, .12), M("plastico_negro"), bevel=.015)
        lathe("Bolardo", [(0, 0), (.08, 0), (.08, .80), (.06, .86), (0, .86)], M("esmalte_amarillo"), (s * .75, -.10, 0), segments=32)
    text_mesh("Leyenda", "CARGA\nELÉCTRICA", (0, .005, .55), .045, M("esmalte_blanco"), depth=.001)


def fuel_dispenser():
    box("Isla", (0, 0, .10), (1.40, 3.20, .20), M("hormigon"), bevel=.02)
    for y in (-1.60, 1.60):
        lathe("Defensa", [(0, 0), (.08, 0), (.08, .90), (0, .92)], M("esmalte_amarillo"), (0, y + (.12 if y < 0 else -.12), .20), segments=32)
    body = box("Gabinete", (0, 0, 1.20), (1.00, .50, 2.00), M("esmalte_blanco"), bevel=.02)
    box("Base", (0, 0, .30), (1.04, .54, .20), M("pintura_antracita"), bevel=.006)
    box("Cabezal", (0, 0, 2.30), (1.04, .54, .22), M("esmalte_rojo"), bevel=.01)
    for s in (-1, 1):
        y = s * .252
        rot = (math.pi / 2, 0, 0 if s < 0 else math.pi)
        _screen("Display", 0, y, 1.75, .60, .30, [("IMPORTE  $ 0,00", "led_verde"), ("LITROS   0,00", "led_verde")], facing=s, size=.035)
        for k, (x, mat) in enumerate(((-.30, "esmalte_verde" if False else "pintura_verde"), (0, "esmalte_azul"), (.30, "esmalte_amarillo"))):
            box("Funda", (x, y + s * .03, 1.20), (.10, .06, .14), M(mat), bevel=.01)
            tube_path("Pico", [(x, y + s * .06, 1.26), (x, y + s * .10, 1.22), (x, y + s * .10, 1.12)], .012, M("cromo"), vertices=10, bend=.03)
            tube_path("Manguera", [(x, y, 2.10), (x + .05, y + s * .30, 1.6), (x + .02, y + s * .35, .90), (x, y + s * .12, 1.10)], .014, M("plastico_negro"), vertices=10, bend=.15)
        text_mesh("Combustible", "SUPER     PREMIUM     DIESEL", (0, y + s * .003, 1.38), .030, M("pintura_antracita"), rotation=rot, depth=.0006)
        text_mesh("Marca", "COMBUSTIBLES", (0, y + s * .004, 2.30), .07, M("esmalte_blanco"), rotation=rot, depth=.002)


def bus_stop_shelter():
    steel = M("acero_cepillado")
    L, D, H = 3.6, 1.4, 2.5
    for x in (-L / 2 + .05, L / 2 - .05):
        box("Columna", (x, D / 2 - .10, H / 2), (.08, .08, H), steel, bevel=.004)
        box("Placa", (x, D / 2 - .10, .006), (.20, .20, .012), steel, bevel=.002)
    box("Viga", (0, D / 2 - .10, H), (L, .10, .12), steel, bevel=.004)
    roof = box("Techo de vidrio", (0, 0, H + .08), (L + .2, D + .1, .02), M("vidrio"), bevel=.002)
    roof.rotation_euler.x = math.radians(-4)
    for x in (-1.2, 0, 1.2):
        box("Ménsula", (x, 0, H + .03), (.06, D, .06), steel, bevel=.004)
    box("Panel trasero", (-.45, D / 2 - .10, 1.30), (2.5, .012, 2.0), M("vidrio"), bevel=.001)
    box("Panel de publicidad", (1.25, D / 2 - .10, 1.25), (1.1, .10, 1.8), steel, bevel=.006)
    box("Afiche", (1.25, D / 2 - .152, 1.25), (1.0, .002, 1.7), M("led_blanco"), bevel=0)
    text_mesh("Afiche", "VIAJÁ\nEN COLECTIVO", (1.25, D / 2 - .154, 1.30), .12, M("esmalte_azul"), depth=.002)
    for x in (-1.2, .3):
        box("Pie de banco", (x, D / 2 - .30, .22), (.05, .35, .44), steel, bevel=.004)
    box("Banco", (-.45, D / 2 - .30, .46), (1.8, .38, .04), M("madera_exterior"), bevel=.006)
    box("Plano de líneas", (-1.5, D / 2 - .107, 1.40), (.50, .002, .70), M("esmalte_blanco"), bevel=0)
    rng = random.Random(274)
    merge("Líneas", [box("Línea", (-1.5, D / 2 - .109, 1.70 - k * .08), (.42, .001, .012), M(rng.choice(("esmalte_rojo", "esmalte_azul", "pintura_verde", "esmalte_amarillo"))), bevel=0) for k in range(7)])
    rod("Poste de parada", (-L / 2 - .30, -D / 2, 0), (-L / 2 - .30, -D / 2, 2.8), .03, steel, 12)
    box("Cartel de parada", (-L / 2 - .30, -D / 2 - .04, 2.55), (.40, .015, .40), M("esmalte_azul"), bevel=.006)
    text_mesh("Leyenda", "PARADA\n152 · 29", (-L / 2 - .30, -D / 2 - .049, 2.55), .06, M("esmalte_blanco"), depth=.001)


# --------------------------------------------------------------------------- obra

def _lattice(p0, p1, side, n_axis, mat, r=.025):
    """Celosía cuadrada entre p0 y p1 (eje de la celosía), lado side, con diagonales en zigzag."""
    a, b = Vector(p0), Vector(p1)
    axis = (b - a).normalized()
    u = Vector((0, 0, 1)) if abs(axis.z) < .9 else Vector((1, 0, 0))
    v1 = axis.cross(u).normalized() * side / 2
    v2 = axis.cross(v1).normalized() * side / 2
    corners = [v1 + v2, v1 - v2, -v1 - v2, -v1 + v2]
    parts = [rod("Cordón", a + c, b + c, r, mat, 8) for c in corners]
    L = (b - a).length
    n = max(1, int(L / n_axis))
    for k in range(n + 1):
        p = a + axis * (L * k / n)
        for i in range(4):
            parts.append(rod("Montante", p + corners[i], p + corners[(i + 1) % 4], r * .6, mat, 6))
        if k < n:
            q = a + axis * (L * (k + 1) / n)
            for i in range(4):
                parts.append(rod("Diagonal", p + corners[i], q + corners[(i + 1) % 4], r * .5, mat, 6))
    return merge("Celosía", parts)


def tower_crane():
    yellow = M("esmalte_amarillo")
    H = 30.0
    box("Fundación", (0, 0, .5), (5.0, 5.0, 1.0), M("hormigon"), bevel=.02)
    _lattice((0, 0, 1.0), (0, 0, H), 1.6, 1.6, yellow, .045)
    box("Corona", (0, 0, H + .5), (2.0, 2.0, 1.0), yellow, bevel=.02)
    _lattice((0, 0, H + 1.0), (0, 0, H + 6.0), 1.2, 1.25, yellow, .04)
    _lattice((1.0, 0, H + 1.6), (40.0, 0, H + 1.6), 1.2, 2.0, yellow, .035)
    _lattice((-1.0, 0, H + 1.6), (-12.0, 0, H + 1.6), 1.4, 2.0, yellow, .04)
    for x in (20.0, 39.0):
        rod("Tirante", (0, -.3, H + 6.0), (x, -.3, H + 2.2), .02, M("acero_galvanizado"), 8)
        rod("Tirante", (0, .3, H + 6.0), (x, .3, H + 2.2), .02, M("acero_galvanizado"), 8)
    rod("Tirante", (0, 0, H + 6.0), (-11.0, 0, H + 2.4), .025, M("acero_galvanizado"), 8)
    for k in range(4):
        box("Contrapeso", (-10.5 + k * .55, 0, H + .6), (.50, 1.8, 2.0), M("hormigon"), bevel=.02)
    box("Torno", (-7.0, 0, H + 1.0), (1.6, 1.2, 1.0), M("pintura_antracita"), bevel=.03)
    cab = box("Cabina", (1.6, -1.3, H + .6), (1.4, 1.2, 2.0), M("esmalte_blanco"), bevel=.05)
    box("Ventanal", (2.31, -1.3, H + .9), (.02, 1.0, 1.0), M("vidrio_gris"), bevel=.004)
    x_t = 26.0
    box("Carro", (x_t, 0, H + .9), (1.4, 1.4, .3), M("pintura_antracita"), bevel=.02)
    for s in (-.15, .15):
        rod("Cable de izaje", (x_t + s, 0, H + .75), (x_t + s, 0, 14.0), .008, M("acero_grafito"), 6)
    box("Aparejo", (x_t, 0, 13.6), (.6, .3, .7), yellow, bevel=.03)
    tube_path("Gancho", [(x_t, 0, 13.25), (x_t, 0, 12.85), (x_t + .15, 0, 12.75), (x_t + .25, 0, 12.9)], .04, M("acero_grafito"), vertices=10, bend=.08)
    text_mesh("Leyenda", "CONSTRUCTORA", (-10.5 + .8, -.91, H + .6), .30, M("esmalte_rojo"), depth=.004)


def site_fence():
    for k in range(3):
        x0 = -5.25 + k * 3.5
        frame = [tube_path("Marco", [(x0 + .05, 0, .15), (x0 + .05, 0, 2.0), (x0 + 3.45, 0, 2.0), (x0 + 3.45, 0, .15), (x0 + .05, 0, .15)], .02, M("acero_galvanizado"), vertices=10, bend=.03)]
        merge("Marco", frame)
        mesh = box("Malla", (x0 + 1.75, 0, 1.075), (3.38, .004, 1.83), M("malla"), bevel=0)
        for x in (x0 + .05, x0 + 3.45):
            box("Base", (x, 0, .07), (.20, .65, .14), M("hormigon"), bevel=.02)
            rod("Abrazadera", (x, 0, 1.9), (x, 0, 2.0), .03, M("acero_galvanizado"), 12)
    def p(u, v):
        return Vector((-5.0 + u * 10.0, -.03 + .01 * math.sin(u * 30), 1.95 - v * 1.10))
    fabric("Lona", 40, 4, p, M("esmalte_azul"), .002, soft=False)
    text_mesh("Leyenda", "OBRA EN CONSTRUCCIÓN · NUEVO EDIFICIO", (0, -.045, 1.55), .16, M("esmalte_blanco"), depth=.002)
    text_mesh("Aviso", "PROHIBIDO EL INGRESO DE PERSONAS AJENAS A LA OBRA", (0, -.045, 1.12), .07, M("esmalte_amarillo"), depth=.0015)


def scaffold():
    steel = M("acero_galvanizado")
    bays, levels = 2, 2
    L, D, Hl = 2.5, .73, 2.0
    for i in range(bays + 1):
        x = -bays * L / 2 + i * L
        for y in (0, D):
            box("Base", (x, y, .005), (.15, .15, .01), steel, bevel=.002)
            rod("Husillo", (x, y, .01), (x, y, .25), .016, steel, 8)
            rod("Parante", (x, y, .25), (x, y, .25 + levels * Hl + 1.0), .024, steel, 12)
        for k in range(levels + 1):
            rod("Travesaño", (x, 0, .25 + k * Hl), (x, D, .25 + k * Hl), .020, steel, 8)
    for i in range(bays):
        x0 = -bays * L / 2 + i * L
        for k in range(levels):
            z0 = .25 + k * Hl
            rod("Cruceta", (x0, D, z0), (x0 + L, D, z0 + Hl), .016, steel, 8)
            z = z0 + Hl
            planks = [box("Plataforma", (x0 + L / 2, .12 + j * .245, z + .03), (L - .02, .23, .045), M("madera_exterior"), bevel=.004) for j in range(3)]
            merge("Plataforma", planks)
            for zz in (z + .5, z + 1.0):
                rod("Baranda", (x0, 0, zz), (x0 + L, 0, zz), .020, steel, 8)
            box("Rodapié", (x0 + L / 2, .01, z + .12), (L, .025, .15), M("madera_exterior"), bevel=.003)
        rod("Larguero", (x0, 0, .25), (x0 + L, 0, .25), .020, steel, 8)
        rod("Larguero", (x0, D, .25), (x0 + L, D, .25), .020, steel, 8)


def cement_mixer():
    orange = M("plastico_naranja")
    for s in (-1, 1):
        rod("Pata", (s * .45, .20, 0), (s * .10, 0, .55), .022, M("pintura_antracita"), 10)
        cylinder("Rueda", (s * .45, -.30, .18), .18, .06, M("caucho"), 32, AXES["+x"], bevel=.015)
    rod("Eje", (-.48, -.30, .18), (.48, -.30, .18), .02, M("acero_grafito"), 10)
    tube_path("Bastidor", [(-.45, -.30, .18), (-.15, -.10, .50), (.15, -.10, .50), (.45, -.30, .18)], .025, M("pintura_antracita"), vertices=10, bend=.08)
    rod("Pie trasero", (0, .25, 0), (0, .10, .50), .025, M("pintura_antracita"), 10)
    box("Soporte", (0, 0, .62), (.20, .30, .16), M("pintura_antracita"), bevel=.02)
    drum = lathe("Trompo", [(0, 0), (.20, 0), (.36, .25), (.36, .38), (.18, .62), (.15, .62), (.15, .58), (.32, .37), (.32, .27), (.18, .04), (0, .04)], orange, (0, 0, 0), "+z", 64)
    ring = torus("Corona", (0, 0, .30), .375, .02, M("acero_grafito"), "+z", 64, 8)
    for o in (drum, ring):
        o.rotation_euler = (math.radians(-35), 0, 0)
        o.location = (0, 0, .70)
    box("Motor", (.30, .15, .55), (.25, .20, .20), M("esmalte_azul"), bevel=.02)
    torus("Volante de vuelco", (-.45, 0, .85), .14, .012, M("acero_grafito"), "+x", 32, 6)
    rod("Eje de volante", (-.45, 0, .85), (-.10, 0, .75), .012, M("acero_grafito"), 8)


def precast_pile():
    conc = M("hormigon")
    L, a = 8.0, .35
    body = box("Pilote", (0, 0, .25 + a / 2), (L - .5, a, a), conc, bevel=.015)
    tip = loft("Punta", [(0, 0, 0, a / 2, a / 2, 6), (0, 0, .5, .03, .03, 4)], conc, count=32)
    tip.rotation_euler.y = math.pi / 2
    tip.location = ((L - .5) / 2, 0, .25 + a / 2)
    box("Cabeza de acero", (-(L - .5) / 2 - .01, 0, .25 + a / 2), (.02, a + .01, a + .01), M("acero_grafito"), bevel=.003)
    for x in (-L / 5, L / 5):
        torus("Gancho de izaje", (x, 0, .25 + a + .04), .05, .012, M("acero_grafito"), "+y", 16, 6)
        box("Taco", (x, 0, .125), (.20, .60, .25), M("madera_exterior"), bevel=.01)
    text_mesh("Marca", "P-12  8,00 m", (0, -a / 2 - .001, .25 + a / 2), .06, M("esmalte_rojo"), depth=.0008)


def portable_toilet():
    blue = M("plastico_azul")
    box("Base", (0, 0, .05), (1.12, 1.12, .10), blue, bevel=.02)
    box("Cabina", (0, 0, 1.15), (1.08, 1.08, 2.10), blue, bevel=.03)
    for x in [-.45 + k * .15 for k in range(7)]:
        box("Nervio", (x, -.545, 1.15), (.04, .012, 1.9), blue, bevel=.005)
    box("Puerta", (0, -.555, 1.10), (.72, .03, 1.90), blue, bevel=.02)
    handle_bar("Manija", (.25, -.575, 1.05), (.25, -.575, 1.15), .02, .01, M("plastico_blanco_liso"), axis="-y")
    box("Indicador", (.25, -.575, 1.25), (.12, .01, .04), M("pintura_verde"), bevel=.003)
    text_mesh("Libre", "LIBRE", (.25, -.581, 1.25), .018, M("esmalte_blanco"), depth=.0005)
    loft("Techo", [(0, 0, 2.20, .56, .56, 4), (0, 0, 2.30, .50, .50, 3)], M("difusor"), count=48)
    lathe("Ventilación", [(0, 0), (.05, 0), (.05, .35), (.07, .38), (0, .40)], M("plastico_negro"), (.35, .35, 2.15), segments=24)
    text_mesh("Leyenda", "BAÑO", (0, -.572, 1.85), .07, M("esmalte_blanco"), depth=.001)


def site_office():
    L, W, H = 6.0, 2.44, 2.59
    green = M("chapa_prepintada")
    box("Cuerpo", (0, 0, H / 2 + .10), (L, W, H), green, bevel=.02)
    ribs = []
    for s in (-1, 1):
        for x in [-L / 2 + .15 + k * .25 for k in range(24)]:
            ribs.append(box("Onda", (x, s * (W / 2 + .01), H / 2 + .10), (.08, .02, H - .2), green, bevel=.006))
    merge("Chapa ondulada", ribs)
    for x in (-L / 2 + .1, L / 2 - .1):
        for y in (-W / 2 + .1, W / 2 - .1):
            box("Esquinero", (x, y, H / 2 + .10), (.18, .18, H), M("pintura_antracita"), bevel=.01)
            box("Taco", (x, y, .05), (.30, .30, .10), M("hormigon"), bevel=.01)
    box("Puerta", (-1.6, -W / 2 - .025, 1.10), (.90, .04, 2.0), M("esmalte_blanco"), bevel=.006)
    handle_bar("Manija", (-1.25, -W / 2 - .06, 1.05), (-1.25, -W / 2 - .06, 1.15), .02, .01, M("acero_grafito"), axis="-y")
    box("Ventana", (.8, -W / 2 - .02, 1.60), (1.20, .03, .90), M("vidrio_gris"), bevel=.006)
    merge("Reja", [rod("Barrote", (.25 + k * .12, -W / 2 - .06, 1.15), (.25 + k * .12, -W / 2 - .06, 2.05), .008, M("herreria_negra"), 6) for k in range(10)])
    for z in (1.15, 2.05):
        rod("Planchuela", (.22, -W / 2 - .06, z), (1.38, -W / 2 - .06, z), .010, M("herreria_negra"), 6)
    box("Escalón", (-1.6, -W / 2 - .35, .10), (1.0, .50, .20), M("acero_galvanizado"), bevel=.006)
    box("Equipo de aire", (2.2, -W / 2 - .15, 1.5), (.80, .30, .55), M("esmalte_blanco"), bevel=.02)
    cylinder("Ventilador", (2.2, -W / 2 - .30, 1.5), .20, .01, M("plastico_negro"), 32, AXES["-y"], bevel=.002)
    box("Cartel", (-1.6, -W / 2 - .05, 2.35), (.70, .01, .25), M("esmalte_blanco"), bevel=.003)
    text_mesh("Leyenda", "OFICINA\nTÉCNICA", (-1.6, -W / 2 - .056, 2.35), .06, M("esmalte_azul"), depth=.001)


def realty_sign():
    for x in (-.85, .85):
        box("Poste", (x, 0, 1.25), (.08, .08, 2.50), M("madera_exterior"), bevel=.004)
    box("Cartel", (0, -.05, 1.90), (2.0, .02, 1.2), M("esmalte_blanco"), bevel=.006)
    box("Franja", (0, -.061, 2.30), (2.0, .002, .40), M("esmalte_rojo"), bevel=0)
    text_mesh("Venta", "VENDE", (0, -.063, 2.30), .25, M("esmalte_blanco"), depth=.003)
    text_mesh("Detalle", "DEPARTAMENTOS\n2 Y 3 AMBIENTES", (0, -.063, 1.85), .10, M("pintura_antracita"), depth=.002)
    text_mesh("Teléfono", "TEL. 4000-0000", (0, -.063, 1.48), .09, M("esmalte_rojo"), depth=.002)


# --------------------------------------------------------------------------- feria y monumentos

def market_stall():
    steel = M("acero_galvanizado")
    L, D, H = 3.0, 2.0, 2.2
    for x in (-L / 2, L / 2):
        for y in (-D / 2, D / 2):
            rod("Parante", (x, y, 0), (x, y, H), .02, steel, 10)
        tube_path("Cabriada", [(x, -D / 2, H), (x, 0, H + .5), (x, D / 2, H)], .02, steel, vertices=10, bend=.05)
    rod("Cumbrera", (-L / 2, 0, H + .5), (L / 2, 0, H + .5), .02, steel, 10)
    for y in (-D / 2, D / 2):
        rod("Larguero", (-L / 2, y, H), (L / 2, y, H), .02, steel, 10)
    for s in (-1, 1):
        def p(u, v, s=s):
            return Vector((-L / 2 - .05 + u * (L + .1), s * (D / 2 + .05) * (1 - v), H + .5 * v - .02 * math.sin(u * math.pi * 6) * (1 - v) + .03))
        fabric("Lona", 24, 8, p, M("lona_cruda" if s < 0 else "lona_azul"), .003, soft=False)
    box("Mesa", (0, -.40, .74), (2.6, .80, .03), M("contrachapado"), bevel=.004)
    for x in (-1.2, 1.2):
        for y in (-.75, -.05):
            rod("Pata", (x, y, 0), (x, y, .73), .015, steel, 8)
    def cloth(u, v):
        x = -1.32 + u * 2.64
        return Vector((x, -.81 + .01 * math.sin(u * 40), .76 - v * .55)) if v > 0 else Vector((x, -.81, .76))
    fabric("Mantel", 48, 6, cloth, M("tapizado_vivo"), .002, soft=False)
    box("Mantel superior", (0, -.40, .757), (2.64, .82, .004), M("tapizado_vivo"), bevel=0)
    rng = random.Random(300)
    items = []
    for i in range(10):
        x = -1.1 + i * .24
        k = i % 3
        if k == 0:
            items.append(lathe("Vasija", [(0, 0), (.05, 0), (.07, .06), (.04, .14), (.05, .16), (0, .16)], M("terracota"), (x, -.40 + rng.uniform(-.2, .2), .76), segments=24))
        elif k == 1:
            items.append(box("Tejido", (x, -.40 + rng.uniform(-.2, .2), .78), (.20, .15, .04), M(rng.choice(("lona_azul", "tapizado_vivo", "lona_verde"))), bevel=.01))
        else:
            items.append(torus("Canasto", (x, -.40 + rng.uniform(-.2, .2), .80), .07, .025, M("bambu"), "+z", 24, 8))
    merge("Artesanías", items)


def _granite_steps(n, w0, step, h):
    return merge("Gradas", [box("Grada", (0, 0, h * (k + .5)), (w0 - 2 * step * k, w0 - 2 * step * k, h), M("granito"), bevel=.01) for k in range(n)])


def historic_monument():
    _granite_steps(3, 4.0, .35, .25)
    box("Estela", (0, 0, .75 + 2.0), (1.2, .70, 4.0), M("granito"), bevel=.02)
    box("Cornisa", (0, 0, 4.82), (1.40, .90, .15), M("granito"), bevel=.02)
    lathe("Remate", [(0, 0), (.30, 0), (.22, .15), (.25, .30), (0, .45)], M("granito"), (0, 0, 4.90), segments=48)
    cylinder("Medallón", (0, -.36, 3.6), .35, .04, M("bronce"), 64, AXES["-y"], bevel=.01)
    torus("Marco del medallón", (0, -.385, 3.6), .35, .025, M("bronce"), "+y", 64, 8)
    leaves = []
    for k in range(18):
        t = math.pi * .15 + k * math.pi * .7 / 17
        for s in (-1, 1):
            leaves.append(loft("Hoja de laurel", [(0, 0, 0, .03, .012, 2), (0, 0, .09, .005, .004, 2)], M("bronce"), count=12))
            leaves[-1].rotation_euler = (math.pi / 2, s * (t + .5), 0)
            leaves[-1].location = (s * .45 * math.sin(t), -.38, 2.6 + .45 * (1 - math.cos(t)))
    merge("Corona de laurel", leaves)
    box("Placa", (0, -.352, 1.6), (.80, .01, .45), M("bronce"), bevel=.004)
    text_mesh("Inscripción", "A LOS FUNDADORES\nDE LA CIUDAD\n1880 – 1930", (0, -.358, 1.6), .055, M("pintura_antracita"), depth=.002)


def _horse(scale=1.0):
    bronze = M("bronce")
    parts = [loft("Cuerpo", [(0, 0, 0, .28, .70, 2.2), (0, 0, .20, .30, .80, 2.2), (0, 0, .42, .25, .72, 2.2)], bronze, count=40)]
    parts[-1].location.z = 1.05
    neck = loft("Cuello", [(0, 0, 0, .14, .22, 2), (0, 0, .55, .10, .14, 2)], bronze, count=24)
    neck.rotation_euler.x = math.radians(-35)
    neck.location = (0, -.62, 1.35)
    parts.append(neck)
    head = loft("Cabeza", [(0, 0, 0, .09, .11, 2), (0, 0, .45, .06, .07, 2)], bronze, count=24)
    head.rotation_euler.x = math.radians(-110)
    head.location = (0, -.90, 1.82)
    parts.append(head)
    for s in (-1, 1):
        parts.append(loft("Oreja", [(0, 0, 0, .025, .02, 2), (0, 0, .10, .005, .005, 2)], bronze, count=8))
        parts[-1].location = (s * .05, -.88, 1.90)
    legs = [((-.16, -.45), (.0, -.10)), ((.16, -.45), (.0, .05)), ((-.16, .50), (0, .05)), ((.16, .50), (0, -.05))]
    for (x, y), (dy, lift) in legs:
        parts.append(tube_path("Pata", [(x, y, 1.15), (x, y + dy * .5, .70 + lift), (x, y + dy, .30 + lift), (x, y + dy, .03 + lift)], .06, bronze, vertices=12, bend=.08))
        parts.append(lathe("Casco", [(0, 0), (.07, 0), (.06, .08), (0, .08)], bronze, (x, y + dy, lift), segments=16))
    parts.append(tube_path("Cola", [(0, .78, 1.35), (0, .95, 1.15), (0, 1.0, .75)], .05, bronze, vertices=10, bend=.15))
    return merge("Caballo", parts)


def _rider():
    bronze = M("bronce")
    parts = [loft("Torso", [(0, 0, 0, .18, .12, 2), (0, 0, .55, .20, .13, 2)], bronze, count=24)]
    parts[-1].location = (0, -.05, 1.52)
    parts.append(sphere("Cabeza", (0, -.07, 2.22), .12, bronze, segments=20))
    parts.append(lathe("Sombrero", [(0, 0), (.20, 0), (.20, .02), (.11, .03), (.11, .14), (0, .15)], bronze, (0, -.07, 2.30), segments=32))
    for s in (-1, 1):
        parts.append(tube_path("Pierna", [(s * .14, -.05, 1.55), (s * .30, -.25, 1.35), (s * .30, -.20, 1.00)], .07, bronze, vertices=10, bend=.08))
        parts.append(tube_path("Brazo", [(s * .20, -.05, 2.02), (s * .26, -.25, 1.80), (s * .12, -.45, 1.75)], .05, bronze, vertices=10, bend=.06))
    parts.append(tube_path("Capa", [(0, .08, 2.05), (0, .25, 1.70), (0, .30, 1.40)], .12, bronze, vertices=10, bend=.15))
    return merge("Jinete", parts)


def equestrian_statue():
    box("Basamento", (0, 0, .15), (3.4, 4.0, .30), M("granito"), bevel=.02)
    box("Pedestal", (0, 0, .30 + 1.40), (2.4, 3.2, 2.8), M("granito"), bevel=.03)
    box("Cornisa", (0, 0, 3.15), (2.6, 3.4, .12), M("granito"), bevel=.02)
    box("Placa", (0, -1.605, 1.9), (1.2, .01, .5), M("bronce"), bevel=.004)
    text_mesh("Inscripción", "AL CABALLERO\nDE LA LLANURA", (0, -1.611, 1.9), .09, M("pintura_antracita"), depth=.002)
    box("Plinto de bronce", (0, 0, 3.24), (1.2, 2.6, .06), M("bronce"), bevel=.01)
    moved(_horse, Vector((0, 0, 3.27)))
    moved(_rider, Vector((0, .05, 3.27)))


def obelisk():
    _granite_steps(3, 5.0, .4, .3)
    H = 14.0
    loft("Fuste", [(0, 0, .9, .85, .85, 8), (0, 0, .9 + H, .55, .55, 8)], M("granito"), count=64)
    loft("Piramidión", [(0, 0, .9 + H, .55, .55, 8), (0, 0, .9 + H + .9, .02, .02, 8)], M("granito"), count=64)
    box("Placa", (0, -.85, 2.2), (.9, .02, .6), M("bronce"), bevel=.004)
    text_mesh("Inscripción", "CENTENARIO\nDE LA CIUDAD", (0, -.862, 2.2), .09, M("pintura_antracita"), depth=.002)


def monumental_fountain():
    stone = M("travertino")
    lathe("Pileta", [(0, 0), (3.0, 0), (3.0, .55), (2.75, .55), (2.75, .10), (0, .10)], stone, segments=128)
    lathe("Borde", [(2.72, .55), (3.05, .55), (3.05, .62), (2.72, .62)], stone, segments=128, closed=True)
    lathe("Agua de pileta", [(0, 0), (2.76, 0), (2.76, .02), (0, .02)], M("agua"), (0, 0, .40), segments=96)
    lathe("Columna", [(0, 0), (.45, 0), (.40, .30), (.30, .40), (.25, 2.40), (.30, 2.50), (0, 2.50)], stone, (0, 0, .10), segments=64)
    for z, r in ((1.30, 1.40), (2.45, .80)):
        lathe("Taza", [(0, 0), (.25, 0), (r * .9, .20), (r, .32), (r - .06, .32), (r * .85, .24), (.25, .08), (0, .08)], stone, (0, 0, z), segments=96)
        lathe("Lámina de agua", [(r - .02, .30), (r + .02, .28), (r + .10, 0), (r + .14, -(z - .40) * .5), (r + .12, -(z - .40) * .5), (r + .07, 0), (r - .02, .27)], M("agua"), (0, 0, z), segments=96, closed=True)
    lathe("Remate", [(0, 0), (.18, 0), (.10, .30), (.15, .45), (0, .70)], M("bronce"), (0, 0, 2.75), segments=48)
    jets = [lathe("Chorro", [(0, 0), (.025, 0), (.012, 1.0), (0, 1.1)], M("agua"), (2.2 * math.cos(t), 2.2 * math.sin(t), .42), segments=12) for t in [k * math.tau / 8 for k in range(8)]]
    for j, t in zip(jets, [k * math.tau / 8 for k in range(8)]):
        j.rotation_euler = (-math.sin(t) * .35, math.cos(t) * -.35, 0)
    merge("Chorros", jets)


def clock_tower():
    brick = M("ladrillo_visto")
    H = 9.0
    box("Basamento", (0, 0, .4), (3.0, 3.0, .8), M("granito"), bevel=.02)
    box("Fuste", (0, 0, .8 + H / 2), (2.4, 2.4, H), brick, bevel=.01)
    box("Cornisa", (0, 0, .8 + H + .1), (2.7, 2.7, .2), M("revoque"), bevel=.02)
    box("Cuerpo del reloj", (0, 0, .8 + H + .2 + .9), (2.6, 2.6, 1.8), M("revoque"), bevel=.02)
    box("Cornisa", (0, 0, .8 + H + 2.1), (2.9, 2.9, .2), M("revoque"), bevel=.02)
    loft("Chapitel", [(0, 0, .8 + H + 2.2, 1.45, 1.45, 8), (0, 0, .8 + H + 4.2, .05, .05, 8)], M("chapa_prepintada"), count=32)
    zc = .8 + H + 1.1
    for k in range(4):
        rot = k * math.pi / 2
        n = Vector((math.sin(rot), -math.cos(rot), 0))
        c = n * 1.31 + Vector((0, 0, zc))
        face = cylinder("Cuadrante", tuple(c), .70, .02, M("esmalte_blanco"), 64, (math.pi / 2, 0, rot), bevel=.004)
        ring = torus("Aro", tuple(c + n * .01), .70, .03, M("bronce"), "+y", 64, 8)
        ring.rotation_euler = (-math.pi / 2, 0, rot)
        marks = []
        for h in range(12):
            a = h * math.tau / 12
            t = Vector((math.cos(rot), math.sin(rot), 0))
            p = c + n * .012 + t * .60 * math.sin(a) + Vector((0, 0, .60 * math.cos(a)))
            mk = box("Marca", tuple(p), (.03, .004, .08), M("pintura_antracita"), bevel=0)
            mk.rotation_euler = (0, a, rot)
            marks.append(mk)
        merge("Marcas", marks)
        t = Vector((math.cos(rot), math.sin(rot), 0))
        for length, ang, w in ((.42, math.radians(300), .035), (.60, math.radians(60), .022)):
            tip = c + n * .025 + t * length * math.sin(ang) + Vector((0, 0, length * math.cos(ang)))
            rod("Aguja", tuple(c + n * .025), tuple(tip), w / 2, M("pintura_antracita"), 8)
    door = box("Puerta", (0, -1.21, 1.9), (.9, .04, 2.0), M("madera_exterior"), bevel=.006)
    box("Ventana", (0, -1.21, 6.0), (.5, .04, 1.2), M("vidrio_gris"), bevel=.006)


# --------------------------------------------------------------------------- control de tránsito y ferrocarril

def traffic_camera():
    _pole_segment(h=6.0, r=.09)
    tube_path("Brazo", [(0, 0, 5.8), (0, -.5, 5.95), (0, -1.0, 5.95)], .04, M("acero_galvanizado"), vertices=10, bend=.15)
    lathe("Base de domo", [(0, 0), (.14, 0), (.14, .10), (0, .10)], M("esmalte_blanco"), (0, -1.0, 5.80), segments=40)
    lathe("Domo", [(0, 0), (.13, 0), (.13, -.04), (.09, -.12), (0, -.14)], M("vidrio_negro"), (0, -1.0, 5.80), segments=40)
    box("Gabinete", (0, -.12, 2.8), (.35, .18, .50), M("chapa_prepintada"), bevel=.01)
    text_mesh("Leyenda", "MONITOREO", (0, -.211, 2.95), .03, M("esmalte_azul"), depth=.0006)


def speed_radar():
    _pole_segment(h=3.0, r=.08)
    box("Gabinete", (0, -.10, 3.30), (.50, .40, .70), M("esmalte_amarillo"), bevel=.02)
    box("Frente", (0, -.302, 3.35), (.40, .004, .50), M("pintura_antracita"), bevel=.003)
    cylinder("Lente", (-.10, -.31, 3.45), .06, .02, M("vidrio_negro"), 32, AXES["-y"], bevel=.004)
    box("Flash", (.10, -.31, 3.45), (.14, .02, .10), M("difusor_frio"), bevel=.006)
    box("Radar", (0, -.31, 3.20), (.30, .02, .12), M("plastico_negro"), bevel=.006)
    box("Cartel", (0, -.06, 2.20), (.60, .02, .60), M("esmalte_blanco"), bevel=.006)
    torus("Aro", (0, -.075, 2.20), .26, .035, M("esmalte_rojo"), "+y", 48, 8)
    text_mesh("Velocidad", "60", (0, -.075, 2.20), .20, M("pintura_antracita"), depth=.002)
    text_mesh("Control", "CONTROL DE VELOCIDAD", (0, -.075, 1.82), .035, M("pintura_antracita"), depth=.001)
    box("Placa", (0, -.06, 1.82), (.60, .02, .10), M("esmalte_blanco"), bevel=.003)


def rail_signal():
    steel = M("acero_galvanizado")
    box("Fundación", (0, 0, .20), (.80, .80, .40), M("hormigon"), bevel=.01)
    lathe("Mástil", [(0, 0), (.08, 0), (.08, 4.8), (0, 4.8)], steel, (0, 0, .40), segments=32)
    for s in (-1, 1):
        rod("Larguero de escalera", (s * .18, .14, .40), (s * .18, .14, 4.4), .015, steel, 8)
    merge("Peldaños", [rod("Peldaño", (-.18, .14, .70 + k * .30), (.18, .14, .70 + k * .30), .012, steel, 8) for k in range(12)])
    box("Plataforma", (0, .20, 4.40), (.70, .50, .04), steel, bevel=.004)
    rod("Baranda", (-.35, .45, 5.40), (.35, .45, 5.40), .015, steel, 8)
    for x in (-.35, .35):
        rod("Parante", (x, .45, 4.42), (x, .45, 5.40), .015, steel, 8)
    lathe("Pantalla de contraste", [(0, 0), (.42, 0), (.42, .02), (0, .02)], M("plastico_negro"), (0, -.02, 5.0), "-y", 48)
    torus("Borde", (0, -.03, 5.0), .42, .02, M("esmalte_blanco"), "+y", 48, 6)
    _signal_head(0, -.18, 5.0, 3, .09, lit=2, lens_mats=("led_rojo", "led_ambar", "led_verde"), back=False)
    box("Placa de identificación", (0, -.09, 4.2), (.25, .01, .15), M("esmalte_blanco"), bevel=.003)
    text_mesh("Número", "S 142", (0, -.096, 4.2), .06, M("pintura_antracita"), depth=.001)


def level_crossing():
    steel = M("acero_galvanizado")
    box("Base", (0, 0, .15), (.60, .60, .30), M("hormigon"), bevel=.01)
    lathe("Poste", [(0, 0), (.07, 0), (.07, 3.8), (0, 3.8)], steel, (0, 0, .30), segments=32)
    for ang in (math.radians(40), math.radians(-40)):
        arm = box("Brazo de la cruz", (0, -.09, 3.50), (1.30, .02, .22), M("esmalte_blanco"), bevel=.006)
        arm.rotation_euler.y = ang
        for k in (-1, 1):
            b = box("Franja", (0, -.101, 3.50), (.30, .002, .22), M("esmalte_rojo"), bevel=0)
            b.rotation_euler.y = ang
            b.location = Vector((0, -.101, 3.50)) + Vector((math.cos(ang), 0, -math.sin(ang))) * k * .42
    rod("Travesaño", (-.55, -.06, 2.60), (.55, -.06, 2.60), .03, steel, 10)
    for s in (-1, 1):
        x = s * .45
        lathe("Pantalla", [(0, 0), (.25, 0), (.25, .02), (0, .02)], M("plastico_negro"), (x, -.08, 2.60), "-y", 40)
        torus("Borde", (x, -.10, 2.60), .25, .015, M("esmalte_blanco"), "+y", 40, 6)
        _signal_head(x, -.20, 2.60, 1, .12, lit=0 if s < 0 else 1, lens_mats=("led_rojo",), back=False)
    lathe("Campana", [(0, 0), (.12, 0), (.11, .05), (.06, .14), (0, .15)], M("bronce"), (0, -.10, 3.05), "-y", 40)
    box("Cartel", (0, -.07, 1.70), (.70, .02, .40), M("esmalte_blanco"), bevel=.006)
    text_mesh("Leyenda", "PARE\nMIRE  ESCUCHE", (0, -.082, 1.70), .07, M("esmalte_rojo"), depth=.002)


def rail_barrier():
    box("Base", (0, 0, .10), (.70, .70, .20), M("hormigon"), bevel=.01)
    box("Gabinete", (0, 0, .80), (.45, .40, 1.20), M("esmalte_amarillo"), bevel=.02)
    box("Tapa", (0, 0, 1.42), (.48, .43, .04), M("pintura_antracita"), bevel=.006)
    cylinder("Eje", (.25, 0, 1.10), .07, .08, M("acero_grafito"), 32, AXES["+x"], bevel=.008)
    L = 6.0
    segs = []
    for k in range(10):
        segs.append(box("Brazo", (.35 + (k + .5) * L / 10, 0, 1.10), (L / 10 - .002, .06, .12 - k * .005), M("esmalte_rojo_liso" if k % 2 == 0 else "esmalte_blanco"), bevel=.01))
    merge("Brazo", segs)
    for x in (1.5, 3.5, 5.5):
        lathe("Luz", [(0, 0), (.04, 0), (.04, .03), (0, .04)], M("led_rojo"), (x, 0, 1.17), segments=16)
    box("Contrapeso", (-.30, 0, 1.10), (.50, .14, .28), M("hormigon"), bevel=.02)
    box("Apoyo", (L + .25, 0, .50), (.08, .08, 1.0), M("esmalte_amarillo"), bevel=.006)
    tube_path("Horquilla", [(L + .25, -.06, 1.06), (L + .25, -.06, 1.02), (L + .25, .06, 1.02), (L + .25, .06, 1.06)], .01, M("acero_galvanizado"), vertices=8, bend=.01)


def _rail(name, length, x, z0):
    prof = [(-.075, 0), (.075, 0), (.075, .012), (.008, .03), (.008, .130), (.036, .140), (.036, .172), (-.036, .172), (-.036, .140), (-.008, .130), (-.008, .03), (-.075, .012)]
    return prism(name, [(u, z) for u, z in prof][::-1], length, M("acero_grafito"), .002, axis="y", origin=(x, 0, z0))


def _sleeper(y, z0=0.0):
    conc = M("hormigon")
    parts = [loft("Durmiente", [(0, y, z0, 1.30, .14, 6), (0, y, z0 + .21, 1.28, .11, 6)], conc, count=48)]
    for x in (-.7175, .7175):
        parts.append(box("Placa de asiento", (x, y, z0 + .216), (.20, .16, .012), M("caucho"), bevel=.002))
        for s in (-1, 1):
            parts.append(tube_path("Fijación elástica", [(x + s * .12, y - .05, z0 + .22), (x + s * .08, y - .05, z0 + .25), (x + s * .07, y, z0 + .245), (x + s * .08, y + .05, z0 + .25), (x + s * .12, y + .05, z0 + .22)], .009, M("acero_grafito"), vertices=8, bend=.01))
    return merge("Durmiente", parts)


def rail_track():
    L = 6.0
    loft("Balasto", [(0, 0, 0, 1.9, L / 2, 8), (0, 0, .30, 1.6, L / 2, 8)], M("grava"), count=64)
    for k in range(10):
        _sleeper(-L / 2 + .30 + k * .60, .12)
    for x in (-.7175, .7175):
        _rail("Riel", L, x, .348)
    box("Eclisa", (.7175 + .02, 1.0, .41), (.02, .60, .10), M("acero_grafito"), bevel=.003)


def rail_sleeper():
    _sleeper(0, 0)


def road_bridge():
    conc = M("hormigon")
    L, W = 20.0, 10.0
    box("Tablero", (0, 0, 6.0), (W, L, .30), conc, bevel=.02)
    box("Calzada", (0, 0, 6.16), (7.0, L, .02), M("asfalto"), bevel=0)
    for x in (-3.5 + 1.75, 0, 1.75):
        pass
    merge("Demarcación", [box("Línea", (0, -L / 2 + 1.5 + k * 3, 6.172), (.12, 1.5, .002), M("pintura_vial"), bevel=0) for k in range(7)])
    for s in (-1, 1):
        box("Vereda", (s * 4.25, 0, 6.27), (1.5, L, .24), conc, bevel=.01)
        for k in range(11):
            rod("Parante", (s * 4.95, -L / 2 + k * 2, 6.39), (s * 4.95, -L / 2 + k * 2, 7.40), .04, M("acero_galvanizado"), 10)
        rod("Pasamanos", (s * 4.95, -L / 2, 7.40), (s * 4.95, L / 2, 7.40), .05, M("acero_galvanizado"), 12)
        box("Defensa metálica", (s * 3.45, 0, 6.65), (.04, L, .30), M("acero_galvanizado"), bevel=.006)
        for k in range(11):
            box("Poste de defensa", (s * 3.55, -L / 2 + k * 2, 6.45), (.08, .08, .55), M("acero_galvanizado"), bevel=.004)
    for x in (-3.0, 0, 3.0):
        box("Viga", (x, 0, 5.25), (.50, L, 1.20), conc, bevel=.01)
    for y in (-L / 2 + .5, L / 2 - .5):
        box("Estribo", (0, y, 2.35), (W + .4, 1.0, 4.70), conc, bevel=.01)
        box("Cabezal", (0, y, 4.75), (W + .6, 1.2, .3), conc, bevel=.01)


def footbridge():
    steel = M("pintura_antracita")
    L, W, H = 20.0, 2.5, 5.5
    box("Piso", (0, 0, H), (L, W, .15), M("hormigon"), bevel=.01)
    for s in (-1, 1):
        y = s * W / 2
        rod("Cordón inferior", (-L / 2, y, H), (L / 2, y, H), .08, steel, 12)
        rod("Cordón superior", (-L / 2, y, H + 1.6), (L / 2, y, H + 1.6), .08, steel, 12)
        for k in range(11):
            x = -L / 2 + k * 2
            rod("Montante", (x, y, H), (x, y, H + 1.6), .05, steel, 10)
            if k < 10:
                rod("Diagonal", (x, y, H), (x + 2, y, H + 1.6), .04, steel, 8)
        box("Vidrio de baranda", (0, y - s * .05, H + .6), (L, .012, 1.0), M("vidrio"), bevel=.001)
    for k in range(6):
        x = -L / 2 + 2 + k * 3.2
        rod("Arco de techo", (x, -W / 2, H + 1.6), (x, W / 2, H + 1.6), .04, steel, 8)
    box("Techo", (0, 0, H + 1.75), (L, W + .3, .03), M("vidrio_gris"), bevel=.003)
    for s in (-1, 1):
        x0 = s * L / 2
        for y in (-W / 2, W / 2):
            box("Columna", (x0, y, H / 2), (.30, .30, H), steel, bevel=.01)
        n = 32
        steps = []
        for k in range(n):
            z = H - (k + 1) * H / n
            steps.append(box("Escalón", (x0 + s * (.15 + (k + .5) * .30), 0, z + H / n / 2), (.30, W - .1, H / n), M("hormigon"), bevel=.004))
        merge("Escalera", steps)
        for y in (-W / 2, W / 2):
            rod("Baranda de escalera", (x0, y, H + 1.0), (x0 + s * (.15 + n * .30), y, 1.0), .03, steel, 10)
            box("Zanca", (x0 + s * (.15 + n * .15), y, H / 2), (math.hypot(n * .30, H), .10, .30), steel, bevel=.004).rotation_euler.y = s * math.atan2(H, n * .30)


def tunnel_portal():
    conc = M("hormigon")
    W, Hh, L = 9.0, 6.0, 15.0
    box("Calzada", (0, L / 2, -.05), (W, L, .10), M("asfalto"), bevel=0)
    merge("Demarcación", [box("Línea", (0, .9 + k * 3, .002), (.12, 1.5, .002), M("pintura_vial"), bevel=0) for k in range(5)])
    for s in (-1, 1):
        box("Vereda", (s * (W / 2 - .5), L / 2, .12), (1.0, L, .24), conc, bevel=.01)
    shell = []
    n = 24
    R = W / 2
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        pass
    prof = [(R * math.cos(a), 2.0 + R * .9 * math.sin(a)) for a in [math.pi * k / 32 for k in range(33)]]
    outline_out = [(R + .5, 0)] + [(x * (R + .5) / R, 2.0 + (z - 2.0) * (R + .5) / R) for x, z in prof] + [(-R - .5, 0)]
    vault = extrude_y("Bóveda", [(-R - .5, 0), (-R - .5, -0.0)] if False else [(x, z) for x, z in reversed(outline_out)], 0, L, conc, bevel=.01)
    cutp = extrude_y("Hueco", [(R, 0)] + [(x, z) for x, z in prof] + [(-R, 0)], -.5, L + .5, conc, bevel=0)
    cutp.name = "Cortador"
    CUTTERS.append(cutp)
    cut(vault, cutp)
    portal = box("Portal", (0, -.30, 4.5), (W + 4.0, .6, 9.0), conc, bevel=.02)
    cutq = extrude_y("Hueco del portal", [(R, -.1)] + [(x, z) for x, z in prof] + [(-R, -.1)], -1.0, .5, conc, bevel=0)
    cutq.name = "Cortador"
    CUTTERS.append(cutq)
    cut(portal, cutq)
    box("Cartel", (0, -.65, 8.2), (4.0, .10, .80), M("pintura_verde"), bevel=.01)
    text_mesh("Leyenda", "TÚNEL  ALTURA MÁX. 4,5 m", (0, -.705, 8.2), .28, M("esmalte_blanco"), depth=.004)
    lights = [box("Luminaria", (s * (R - .6), 2.0 + L * 0 + k * 3.0 + 1.0, 0), (.4, .25, .1), M("led_blanco"), bevel=.01) for s in (-1, 1) for k in range(5)]
    for l, (s, k) in zip(lights, [(s, k) for s in (-1, 1) for k in range(5)]):
        l.location = (s * (R * .78), 1.5 + k * 3.0, 2.0 + R * .9 * math.sin(math.acos(.78)))
    merge("Luminarias", lights)


def subway_entrance():
    conc = M("hormigon")
    L, W = 4.5, 2.0
    slab = box("Vereda", (0, -.4, -.10), (W + 1.6, L + 1.2, .20), M("hormigon_vereda"), bevel=.006)
    cut(slab, cutter_box((0, 0, -.10), (W, L, .40)))
    merge("Escalera", [box("Escalón", (0, -L / 2 + .15 + k * .30, -.10 - (k + 1) * .17), (W, .30, .17), M("granito"), bevel=.004) for k in range(14)])
    for x in (-W / 2 - .05, W / 2 + .05):
        box("Muro", (x, 0, -1.25), (.10, L, 2.5), conc, bevel=.004)
        box("Murete", (x, 0, .25), (.20, L + .1, .50), M("granito"), bevel=.01)
        for y in [-L / 2 + .1 + k * .55 for k in range(9)]:
            rod("Parante", (x, y, .50), (x, y, 1.10), .015, M("herreria_negra"), 8)
        rod("Baranda", (x, -L / 2 + .1, 1.10), (x, L / 2 - .1, 1.10), .025, M("herreria_negra"), 10)
    box("Murete de fondo", (0, L / 2 + .05, .25), (W + .3, .20, .50), M("granito"), bevel=.01)
    box("Muro de fondo", (0, L / 2 + .05, -1.25), (W, .10, 2.5), conc, bevel=.004)
    lathe("Columna", [(0, 0), (.10, 0), (.08, 3.2), (0, 3.2)], M("herreria_negra"), (W / 2 + .6, -L / 2 - .2, 0), segments=32)
    box("Cartel luminoso", (W / 2 + .6, -L / 2 - .2, 3.30), (.70, .14, .45), M("difusor"), bevel=.02)
    for s in (-1, 1):
        text_mesh("Leyenda", "SUBTE", (W / 2 + .6, -L / 2 - .2 + s * .072, 3.30), .16, M("esmalte_azul"), rotation=(math.pi / 2, 0, 0 if s < 0 else math.pi), depth=.003)
    box("Plano", (-W / 2 - .05, -L / 2 + .9, .80), (.02, .6, .45), M("esmalte_blanco"), bevel=.003)


BUILDERS = {
    270: parking_meter, 271: ev_charger, 272: fuel_dispenser, 274: bus_stop_shelter, 289: tower_crane, 290: site_fence,
    291: scaffold, 292: cement_mixer, 293: precast_pile, 294: portable_toilet, 295: site_office, 296: realty_sign,
    300: market_stall, 301: historic_monument, 302: equestrian_statue, 303: obelisk, 304: monumental_fountain,
    305: clock_tower, 308: traffic_camera, 309: speed_radar, 310: rail_signal, 311: level_crossing, 312: rail_barrier,
    315: rail_track, 316: rail_sleeper, 317: road_bridge, 318: footbridge, 319: tunnel_portal, 320: subway_entrance,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
