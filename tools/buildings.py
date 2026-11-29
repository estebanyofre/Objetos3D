"""Lote PR-I (edificios completos): viviendas del barrio y edificios públicos y comerciales de la ciudad
(34 IDs, 161–165 y 241–269). Paso 37: primera versión. Paso 44: fachadas con vanos reales (tools/facade.py).

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Son envolventes exteriores para escenario urbano: los muros
tienen huecos reales con mochetas del espesor del muro, carpinterías empotradas con hojas y vidrio de 6 mm,
alféizares con pendiente, dinteles, molduras, persianas y rejas, y detrás de cada vidrio un ambiente de poca
profundidad (piso, cielorraso, cortinas o estores, luminarias y muebles según el uso). Planta baja con acceso,
vidrieras y cartel; azotea con parapeto y equipos. Nombres y leyendas genéricos, sin instituciones ni marcas reales.
"""
import math
import random

import bpy
from mathutils import Vector, Matrix

import pbr
from geo import box, cylinder, rod, tube_path, sphere
from household import AXES, CUTTERS, lathe, loft, finish
from furniture import text_mesh
from neighborhood import extrude_y, torus, moved, fabric, shrub
from facade import Geo, Shell, SIDES, glass_pavilion

M = pbr.get
I4 = Matrix.Identity(4)

DESCRIPTIONS = {
    161: "Casa unifamiliar de una planta con techo a dos aguas de tejas, galería, ventanas de madera con postigos, chimenea y vereda.",
    162: "Dúplex de dos plantas apareado con balcones, persianas de enrollar, techo de chapa y accesos independientes.",
    163: "Edificio residencial de planta baja y tres pisos de ladrillo con balcones, persianas, losas vistas, hall de acceso y azotea.",
    164: "Garaje independiente de mampostería con portón seccional, puerta lateral y techo de losa.",
    165: "Cochera semicubierta de estructura metálica con techo de policarbonato y piso de hormigón.",
    241: "Municipalidad de tres plantas con pórtico de columnas, escalinata, ventanas enmarcadas, reloj, mástiles y cartel genérico.",
    242: "Hospital de cinco plantas con parasoles, guardia, marquesina de ambulancias, cruz roja, helipuerto y equipos.",
    243: "Clínica privada de cuatro plantas con muro cortina, acceso vidriado con marquesina y cartel genérico.",
    244: "Escuela de dos plantas con aulas visibles, patio cercado, galería, mástil y cartel de escuela.",
    245: "Universidad de cuatro plantas con hall vidriado de entrepisos, escalinata, aulas en fachada y cartel genérico.",
    246: "Biblioteca pública de dos plantas con ventanal de lectura, estanterías visibles, columnas y cartel genérico.",
    247: "Comisaría de dos plantas con acceso vidriado, rejas en planta baja, mástil, balizas y cartel.",
    248: "Cuartel de bomberos con tres portones seccionales, torre de prácticas y cartel.",
    249: "Estación de tren con edificio de pasajeros, ventanas enmarcadas, reloj, andén con techo y cartel de estación.",
    250: "Terminal de autobuses con nave de dársenas techada, edificio de boletería vidriado y cartel.",
    251: "Aeropuerto regional con terminal de muro cortina, accesos vidriados, torre de control, mangas y cartel.",
    252: "Museo de dos plantas con fachada de piedra, pórtico, escalinata, ventanas enmarcadas y banderolas.",
    253: "Teatro con fachada clásica, marquesina luminosa, columnas, puertas de madera y cartelera.",
    254: "Cine multisala con hall vidriado, marquesina iluminada, carteleras y boletería.",
    255: "Estadio de fútbol con tribunas en anillo, cancha, techos, torres de iluminación y accesos.",
    256: "Polideportivo con nave de techo curvo, acceso vidriado, bandas de policarbonato y cartel.",
    257: "Natatorio municipal con nave de bóveda traslúcida, ventanas altas, acceso y cartel.",
    258: "Centro comercial de dos plantas con muro cortina, vidrieras, accesos y estacionamiento en techo.",
    259: "Supermercado con fachada de chapa, vidrieras de acceso, marquesina y cartel.",
    260: "Farmacia en esquina con vidrieras, cruz verde luminosa y toldo.",
    261: "Sucursal bancaria con fachada de granito y muro cortina, acceso vidriado y cajeros.",
    262: "Cajero automático en gabinete exterior con pantalla, teclado, lector, visera y cartel.",
    263: "Oficina de correos con fachada de ladrillo, acceso vidriado, buzón y cartel.",
    264: "Hotel de diez plantas con marquesina de acceso, balcones vidriados, cartel en altura y equipos.",
    265: "Restaurante de una planta con ventanales, salón visible, toldo, terraza con mesas y cartel.",
    266: "Cafetería en planta baja con vidrieras, toldo, mesas en vereda y cartel.",
    267: "Estación de servicio con marquesina, islas de surtidores, tienda vidriada y pilón de precios.",
    268: "Taller mecánico con dos portones, oficina, cartel y elevador visible.",
    269: "Estacionamiento de cuatro niveles transitables con rampas alternadas, descansos, plazas señalizadas y escalera exterior.",
}

_STATE = {"geo": None, "shells": []}


# --------------------------------------------------------------------------- utilidades

def _geo():
    return _STATE["geo"]


def _shell(W, D, H, mat, **kw):
    sh = Shell(_STATE["geo"], W, D, H, mat, **kw)
    _STATE["shells"].append(sh)
    return sh


def _bay_u(i, n, spacing):
    return -(n - 1) * spacing / 2 + i * spacing


def _parapet(W, D, H, mat, h=.9, t=.20, center=(0.0, 0.0)):
    g = _geo()
    cx, cy = center
    x0, x1, y0, y1 = cx - W / 2, cx + W / 2, cy - D / 2, cy + D / 2
    for lo, hi in (((x0, y0, H), (x1, y0 + t, H + h)), ((x0, y1 - t, H), (x1, y1, H + h)),
                   ((x0, y0 + t, H), (x0 + t, y1 - t, H + h)), ((x1 - t, y0 + t, H), (x1, y1 - t, H + h))):
        g.box("Moldura", mat, I4, lo, hi)
    for lo, hi in (((x0 - .03, y0 - .03, H + h), (x1 + .03, y0 + t + .02, H + h + .05)),
                   ((x0 - .03, y1 - t - .02, H + h), (x1 + .03, y1 + .03, H + h + .05)),
                   ((x0 - .03, y0 + t + .02, H + h), (x0 + t + .02, y1 - t - .02, H + h + .05)),
                   ((x1 - t - .02, y0 + t + .02, H + h), (x1 + .03, y1 - t - .02, H + h + .05))):
        g.box("Alféizar", "granito", I4, lo, hi)
    g.box("Moldura", "asfalto", I4, (x0 + t, y0 + t, H), (x1 - t, y1 - t, H + .04))


def _rooftop(W, D, H, rng, units=3, tank=True):
    parts = []
    for k in range(units):
        x, y = rng.uniform(-W / 3, W / 3), rng.uniform(-D / 4, D / 3)
        parts.append(box("Equipo de aire", (x, y, H + .45), (1.2, .8, .9), M("esmalte_blanco"), bevel=.02))
        parts.append(cylinder("Ventilador", (x, y, H + .91), .32, .03, M("acero_grafito"), 32, bevel=.006))
    if tank:
        x, y = W / 2 - 2.0, D / 2 - 2.0
        parts.append(box("Sala de máquinas", (x, y, H + 1.4), (2.6, 2.6, 2.8), M("revoque"), bevel=.02))
        parts.append(lathe("Tanque", [(0, 0), (1.0, 0), (1.0, 1.4), (0, 1.5)], M("plastico_negro"), (x, y, H + 2.8), segments=32))
    from household import merge
    return merge("Azotea", parts) if parts else None


def _sign(text, x, y, z, w, h, bg="esmalte_azul", fg="esmalte_blanco", facing=-1, depth=.12):
    from household import merge
    rot = (math.pi / 2, 0, 0 if facing < 0 else math.pi)
    parts = [box("Cartel", (x, y + facing * depth / 2, z), (w, depth, h), M(bg), bevel=.02),
             text_mesh("Leyenda", text, (x, y + facing * (depth + .004), z), h * .45, M(fg), rotation=rot, depth=.01)]
    return merge("Cartel", parts)


def _sidewalk(W, D, margin=1.5):
    return box("Vereda", (0, -D / 2 - margin / 2, .05), (W + 2 * margin, margin, .10), M("hormigon_vereda"), bevel=.006)


def _flagpoles(xs, y, h=8.0):
    for x in xs:
        lathe("Mástil", [(0, 0), (.05, 0), (.03, h), (0, h)], M("acero_cepillado"), (x, y, 0), segments=16)
        sphere("Remate", (x, y, h + .05), .05, M("bronce"), segments=12)
        for k, m in enumerate(("esmalte_azul", "esmalte_blanco", "esmalte_azul")):
            fabric("Bandera", 16, 2, lambda u, v, k=k, x=x: Vector((x + .03 + u * 1.2, y + .05 * math.sin(u * 5) * u, h - .1 - (k + v) * .27)), M(m), .002, soft=False)


def _poster(x, y, z, w, h, title, bg, frame="acero_grafito"):
    """Cartelera con marco, afiche impreso (título, subtítulo y franja de créditos) y tubo de luz arriba."""
    g = _geo()
    g.box("Moldura", frame, I4, (x - w / 2 - .08, y - .14, z - h / 2 - .08), (x + w / 2 + .08, y + .01, z + h / 2 + .08))
    g.box("Moldura", bg, I4, (x - w / 2, y - .15, z - h / 2), (x + w / 2, y - .14, z + h / 2))
    g.box("Moldura", "pintura_antracita", I4, (x - w / 2 + .1, y - .155, z - h / 2 + .1), (x + w / 2 - .1, y - .15, z - h / 2 + .55))
    g.box("Vidrio", "vidrio_fachada", I4, (x - w / 2, y - .19, z - h / 2), (x + w / 2, y - .184, z + h / 2))
    g.box("Equipo", "acero_cepillado", I4, (x - w / 2 + .1, y - .30, z + h / 2 + .1), (x + w / 2 - .1, y - .2, z + h / 2 + .16))
    g.box("Equipo", "led_blanco", I4, (x - w / 2 + .15, y - .29, z + h / 2 + .085), (x + w / 2 - .15, y - .21, z + h / 2 + .1))
    text_mesh("Título", title, (x, y - .156, z + h * .18), w * .13, M("esmalte_blanco"), depth=.004)
    text_mesh("Subtítulo", "FUNCIONES DIARIAS", (x, y - .156, z - h * .12), w * .05, M("esmalte_blanco"), depth=.002)
    # Bloque de créditos: renglones impresos (a la distancia de juego se leen como texto chico).
    for r, frac in enumerate((.86, .74, .80)):
        zz = z - h / 2 + .42 - r * .09
        g.box("Moldura", "esmalte_blanco", I4, (x - (w - .4) * frac / 2, y - .157, zz - .018), (x + (w - .4) * frac / 2, y - .155, zz + .018))


def _balcony(cx, y, z, w, depth, glass=False):
    """Balcón en voladizo sobre la fachada frontal (cara en y): losa con goterón y baranda."""
    g = _geo()
    x0, x1, yf = cx - w / 2, cx + w / 2, y - depth
    g.box("Moldura", "hormigon", I4, (x0, yf, z - .18), (x1, y + .05, z))
    g.box("Moldura", "hormigon", I4, (x0 + .03, yf + .03, z - .2), (x1 - .03, yf + .06, z - .18))
    g.box("Alféizar", "granito", I4, (x0 + .02, yf + .02, z), (x1 - .02, y, z + .02))
    if glass:
        g.box("Vidrio", "vidrio_fachada", I4, (x0 + .05, yf + .035, z + .06), (x1 - .05, yf + .047, z + 1.0))
        g.box("Herrajes", "acero_cepillado", I4, (x0 + .03, yf + .02, z + 1.0), (x1 - .03, yf + .062, z + 1.045))
        for s in (-1, 1):
            x = cx + s * (w / 2 - .05)
            g.box("Vidrio", "vidrio_fachada", I4, (x - .006, yf + .06, z + .06), (x + .006, y - .03, z + 1.0))
            g.box("Herrajes", "acero_cepillado", I4, (x - .021, yf + .062, z + 1.0), (x + .021, y - .02, z + 1.045))
        for x in [x0 + .3 + k * (w - .6) / 3 for k in range(4)]:
            for zz in (z + .15, z + .85):
                g.box("Herrajes", "acero_cepillado", I4, (x - .03, yf + .022, zz - .03), (x + .03, yf + .06, zz + .03))
        return
    rail = "herreria_negra"
    g.box("Reja", rail, I4, (x0 + .02, yf + .02, z + .98), (x1 - .02, yf + .07, z + 1.03))
    g.box("Reja", rail, I4, (x0 + .02, yf + .03, z + .10), (x1 - .02, yf + .06, z + .13))
    n = int((w - .08) / .11)
    for k in range(n + 1):
        x = x0 + .04 + k * (w - .08) / n
        g.box("Reja", rail, I4, (x - .009, yf + .036, z + .02), (x + .009, yf + .054, z + .98))
    for s in (-1, 1):
        x = cx + s * (w / 2 - .045)
        g.box("Reja", rail, I4, (x - .025, yf + .02, z + .98), (x + .025, y, z + 1.03))
        m = int((depth - .1) / .11)
        for k in range(1, m + 1):
            yy = yf + .045 + k * (depth - .1) / m
            g.box("Reja", rail, I4, (x - .009, yy - .009, z + .02), (x + .009, yy + .009, z + .98))


def _ac_unit(sh, side, u, z):
    """Condensadora de aire acondicionado colgada de la fachada con ménsulas y caño a la pared."""
    g, T = _geo(), sh.T(side)
    g.box("Equipo", "esmalte_blanco", T, (u - .40, -.33, z), (u + .40, -.03, z + .55))
    g.box("Equipo", "acero_grafito", T, (u - .30, -.335, z + .07), (u + .10, -.325, z + .47))
    for k in range(6):
        zz = z + .1 + k * .065
        g.box("Equipo", "acero_grafito", T, (u + .14, -.336, zz), (u + .36, -.33, zz + .02))
    for s in (-.3, .3):
        g.box("Equipo", "acero_galvanizado", T, (u + s - .02, -.36, z - .05), (u + s + .02, .0, z - .01))
        g.box("Equipo", "acero_galvanizado", T, (u + s - .02, -.05, z - .40), (u + s + .02, .0, z - .01), rot=None)
    g.box("Equipo", "plastico_blanco", T, (u + .40, -.12, z + .1), (u + .55, -.0, z + .16))


def _downpipes(sh, corners=("back",)):
    """Caños de lluvia en las esquinas del lado indicado, con abrazaderas cada 1,5 m."""
    g = _geo()
    for side in corners:
        T, L = sh.T(side), sh.length(side)
        for u in (-L / 2 + .25, L / 2 - .25):
            g.box("Equipo", "acero_galvanizado", T, (u - .05, -.13, sh.z0), (u + .05, -.03, sh.z0 + sh.H + .1))
            z = sh.z0 + .8
            while z < sh.z0 + sh.H:
                g.box("Equipo", "acero_galvanizado", T, (u - .065, -.145, z), (u + .065, .0, z + .03))
                z += 1.5
            g.box("Equipo", "acero_galvanizado", T, (u - .06, -.25, sh.z0), (u + .06, -.03, sh.z0 + .1))


def _office_block(W, D, floors, fh, mat, name, sign_bg="esmalte_azul", seed=0, win=(1.4, 1.5, 2.4), frame="acero_grafito",
                  interior="oficina", grille=False, lintel=None, fins=False, sign_fg="esmalte_blanco"):
    """Bloque institucional: planta baja con acceso vidriado y pisos de ventanas en las cuatro caras."""
    w, h, spacing = win
    H = floors * fh
    sh = _shell(W, D, H, mat, seed=seed)
    sh.band(0, .6, "granito")
    st = dict(frame=frame, interior=interior, lintel=lintel, stool="laca_blanca")
    front = min(W * .55, 12.0)
    sh.storefront("front", 0, front, fh - .75, fh=fh, door=(0, 2.4), interior="hall", bay=1.8, frame=frame)
    sh.grid(("front",), [0], fh, spacing, w, h, sill=1.0, grille=grille,
            skip=lambda s, f, i, n: abs(_bay_u(i, n, spacing)) < front / 2 + w / 2 + .3, **st)
    sh.grid(("back", "left", "right"), [0], fh, spacing, w, h, sill=1.0, grille=grille, **st)
    sh.grid(SIDES, [fh * k for k in range(1, floors)], fh, spacing, w, h, sill=.95, **st)
    for k in range(1, floors + 1):
        if fins:
            sh.belt(fh * k - .95, .12, .45, "hormigon")
        elif k < floors:
            sh.belt(fh * k - .1, .2, .03, "hormigon")
    _downpipes(sh)
    _parapet(W, D, H, mat)
    _rooftop(W, D, H, random.Random(seed))
    _sign(name, 0, -D / 2, fh - .3, min(W * .6, len(name) * .55 + 1.0), .6, bg=sign_bg, fg=sign_fg)
    _sidewalk(W, D)
    return sh, H


# --------------------------------------------------------------------------- barrio

def _corrugated(name, mat, x0, x1, eave, ridge, pitch, amp, course=None, step=.028, cols_per=8, barrel=True):
    """Superficie ondulada (tejas o chapa) entre la línea de alero eave = (y, z) y la de cumbrera ridge = (y, z).

    barrel: tejas de canal (|sen|); si no, chapa sinusoidal. course: largo de hilada; cada hilada arranca levantada
    step metros sobre la anterior, lo que forma el escalón visible de la teja.
    """
    import bmesh
    ey, ez = eave
    ry, rz = ridge
    L = math.hypot(ry - ey, rz - ez)
    dy, dz = (ry - ey) / L, (rz - ez) / L
    ny, nz = (-dz, dy) if dy > 0 else (dz, -dy)
    rows = []
    if course:
        n = max(1, round(L / course))
        c = L / n
        for k in range(n):
            rows += [(k * c, step), ((k + 1) * c - .002, 0.0)]
    else:
        rows = [(0.0, 0.0), (L, 0.0)]
    cols = max(2, int((x1 - x0) / pitch * cols_per))
    bm = bmesh.new()
    grid = []
    for sv, lift in rows:
        row = []
        for i in range(cols + 1):
            x = x0 + (x1 - x0) * i / cols
            wave = abs(math.sin(math.pi * (x - x0) / pitch)) if barrel else .5 + .5 * math.sin(2 * math.pi * (x - x0) / pitch)
            off = amp * wave + lift
            row.append(bm.verts.new((x, ey + dy * sv + ny * off, ez + dz * sv + nz * off)))
        grid.append(row)
    flip = dy < 0
    for j in range(len(grid) - 1):
        for i in range(cols):
            quad = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
            bm.faces.new(quad[::-1] if flip else quad)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(M(mat))
    return obj


def _gable_roof(W, D, z, rise, mat, overhang=.4):
    run = D / 2 + overhang
    slope = math.atan2(rise, run)
    for s in (-1, 1):
        L = math.hypot(run, rise)
        # Entablonado del alero (se ve desde abajo) y tejas de canal con hiladas de 36 cm.
        r = box("Entablonado", (0, s * run / 2, z + rise / 2 - .06), (W + 2 * overhang, L, .04), M("madera_exterior"), bevel=.006)
        r.rotation_euler.x = -s * slope
        _corrugated("Tejas", mat, -W / 2 - overhang, W / 2 + overhang, (s * run, z - .035), (0, z + rise - .035), .21, .045, course=.36)
        box("Tabla de alero", (0, s * (run - .01), z - .06), (W + 2 * overhang, .03, .14), M("madera_exterior"), bevel=.004)
    rod("Cumbrera", (-W / 2 - overhang, 0, z + rise + .005), (W / 2 + overhang, 0, z + rise + .005), .11, M(mat), 16)
    for x in (-W / 2, W / 2):
        g = extrude_y("Hastial", [(-D / 2, 0), (D / 2, 0), (0, rise * D / 2 / (D / 2 + overhang))], -.15, .15, M("revoque"), bevel=.004)
        g.rotation_euler.z = math.pi / 2
        g.location = (x, 0, z)
    # Canaletas de chapa en los aleros.
    for s in (-1, 1):
        box("Canaleta", (0, s * (D / 2 + overhang + .05), z - .06), (W + 2 * overhang, .12, .10), M("acero_galvanizado"), bevel=.006)


def single_house():
    W, D, H, z0 = 10.0, 8.0, 2.9, .30
    house = dict(frame="madera_exterior", leaves=2, sliding=False, postigos="pintura_verde", interior="vivienda",
                 frame_y=.10, stool="marmol")
    sh = _shell(W, D, H, "revoque", z0=z0, wall=.30, seed=161)
    sh.belt(z0, .45, .025, "sillar_piedra")
    for x in (-3.3, 3.3):
        sh.window("front", x, z0, 1.5, 1.3, sill=.95, fh=H, **house)
    for u in (-2.5, 2.5):
        sh.window("back", u, z0, 1.2, 1.2, sill=1.0, fh=H, **house)
    for u in (-1.5, 1.5):
        sh.window("left", u, z0, 1.2, 1.2, sill=1.0, fh=H, **house)
    sh.window("right", 1.8, z0, .6, .5, sill=1.6, fh=H, **dict(house, postigos=None, leaves=1))
    sh.door("front", 0, 1.1, 2.25, zf=z0, leaf="madera", fh=H, interior="vivienda")
    box("Platea", (0, 0, .15), (W + .3, D + .3, .30), M("hormigon"), bevel=.01)
    _gable_roof(W, D, H + z0, 2.0, "terracota")
    box("Galería", (0, -D / 2 - 1.2, .15), (5.0, 2.4, .30), M("terrazo"), bevel=.01)
    for x in (-2.4, 2.4):
        box("Columna de galería", (x, -D / 2 - 2.3, 1.75), (.20, .20, 2.9), M("madera_exterior"), bevel=.01)
    roof = box("Entablonado de galería", (0, -D / 2 - 1.2, 3.20), (5.2, 2.6, .04), M("madera_exterior"), bevel=.006)
    roof.rotation_euler.x = math.radians(-6)
    _corrugated("Tejas de galería", "terracota", -2.6, 2.6, (-D / 2 - 2.5, 3.08), (-D / 2 + .05, 3.36), .21, .045, course=.36)
    box("Chimenea", (3.0, 1.5, 4.6), (.60, .60, 2.2), M("ladrillo_visto"), bevel=.01)
    box("Sombrerete", (3.0, 1.5, 5.75), (.75, .75, .06), M("hormigon"), bevel=.01)
    lathe("Aplique", [(0, 0), (.07, 0), (.07, .14), (0, .14)], M("difusor"), (.95, -D / 2 - .08, 2.75), "-y", 16)
    _sidewalk(W, D + 2.4, margin=1.2)
    moved(lambda: shrub(161, ground=0.0, scale=.6, outer=3500, tip_leaves=30, mains=7), Vector((-4.2, -D / 2 - 1.0, 0)))


def duplex():
    W, D, fh, z0 = 12.0, 9.0, 2.9, .15
    sh = _shell(W, D, 2 * fh, "revoque", z0=z0, wall=.28, seed=162)
    sh.belt(z0, .4, .02, "granito")
    st = dict(frame="esmalte_blanco", shutter=.9, interior="vivienda", frame_y=.12, stool="marmol")
    box("Platea", (0, 0, .075), (W + .3, D + .3, .15), M("hormigon"), bevel=.01)
    box("Medianera", (0, 0, fh + .2), (.25, D + .6, 2 * fh + .4), M("ladrillo_visto"), bevel=.01)
    # Chapa sinusoidal de 76 mm con 5° de pendiente hacia el fondo, sobre correas.
    zt = 2 * fh + .45
    rise = (D + .6) * math.tan(math.radians(5))
    _corrugated("Techo de chapa", "chapa_prepintada", -W / 2 - .3, W / 2 + .3, (D / 2 + .3, zt - rise / 2), (-D / 2 - .3, zt + rise / 2), .076, .018, barrel=False, cols_per=6)
    for k in range(5):
        y = -D / 2 + k * D / 4
        box("Correa", (0, y, zt - .06 - (y / (D + .6)) * rise), (W + .4, .08, .10), M("acero_galvanizado"), bevel=.004)
    box("Babeta", (0, -D / 2 - .3, zt + rise / 2 + .02), (W + .6, .25, .04), M("chapa_prepintada"), bevel=.004)
    for s in (-1, 1):
        cx = s * W / 4
        sh.window("front", cx + s * 1.3, z0, 1.6, 1.3, sill=1.0, fh=fh, **st)
        sh.door("front", cx - s * 1.3, 1.0, 2.1, zf=z0, leaf="madera", fh=fh, interior="vivienda")
        sh.balcony_door("front", cx + s * .2, z0 + fh, 2.4, 2.2, fh=fh, **dict(st, shutter=.7))
        _balcony(cx + s * .2, -D / 2, z0 + fh, 3.2, 1.2, glass=True)
        box("Cartel de número", (cx - s * 1.3, -D / 2 - .03, 2.62), (.30, .02, .15), M("esmalte_blanco"), bevel=.003)
        text_mesh("Número", "1240" if s < 0 else "1242", (cx - s * 1.3, -D / 2 - .042, 2.62), .07, M("pintura_antracita"), depth=.001)
        lathe("Aplique", [(0, 0), (.06, 0), (.06, .12), (0, .12)], M("difusor"), (cx - s * 1.3 + s * .75, -D / 2 - .07, 2.3), "-y", 16)
    sh.grid(("back",), [z0, z0 + fh], fh, 3.0, 1.2, 1.2, sill=1.0, **st)
    sh.grid(("left", "right"), [z0 + fh], fh, 4.0, .8, 1.0, sill=1.2, **dict(st, leaves=1))
    _ac_unit(sh, "back", -4.5, z0 + fh + .25)
    _downpipes(sh, ("front",))
    _sidewalk(W, D)


def lowrise_apartments():
    W, D, fh, floors = 18.0, 14.0, 3.0, 4
    H = fh * floors
    sh = _shell(W, D, H, "ladrillo_visto", seed=163)
    sh.band(0, 1.0, "granito")
    res = dict(frame="acero_grafito", lintel="hormigon", shutter=.85, interior="vivienda", frame_y=.12, stool="marmol")
    sh.door("front", 0, 2.0, 2.5, leaf="vidrio", interior="hall", fh=fh, frame="acero_grafito")
    for x in (-7.0, -4.0, 4.0, 7.0):
        sh.window("front", x, 0, 1.4, 1.4, sill=1.1, fh=fh, **dict(res, grille=True, shutter=.4))
    for f in range(1, floors):
        z = f * fh
        for x in (-6.0, 0, 6.0):
            sh.balcony_door("front", x, z, 2.4, 2.2, fh=fh, **dict(res, shutter=.6))
            _balcony(x, -D / 2, z, 3.4, 1.2)
        for x in (-3.0, 3.0):
            sh.window("front", x, z, 1.4, 1.4, sill=1.0, fh=fh, **res)
    sh.grid(("back", "left", "right"), [0], fh, 3.0, 1.5, 1.4, sill=1.1, **dict(res, grille=True, shutter=.4))
    sh.grid(("back", "left", "right"), [fh, 2 * fh, 3 * fh], fh, 3.0, 1.5, 1.4, sill=1.0, **res)
    for z in (fh, 2 * fh, 3 * fh):
        sh.belt(z - .1, .2, .03, "hormigon")
    rng = random.Random(1630)
    for f in range(1, floors):
        for u in (-7.5, -1.5, 4.5):
            if rng.random() < .55:
                _ac_unit(sh, "back", u, f * fh + .25)
        if rng.random() < .5:
            _ac_unit(sh, "right", rng.choice((-4.5, 1.5)), f * fh + .25)
    _downpipes(sh)
    g = _geo()
    g.box("Moldura", "hormigon", I4, (-1.7, -D / 2 - 1.6, 2.7), (1.7, -D / 2 + .05, 2.85))
    text_mesh("Número", "2550", (0, -D / 2 - 1.61, 2.775), .12, M("bronce"), depth=.003)
    _parapet(W, D, H, "ladrillo_visto")
    _rooftop(W, D, H, random.Random(163))
    _sidewalk(W, D)


def detached_garage():
    W, D, H = 3.6, 6.0, 2.8
    sh = _shell(W, D, H, "revoque", seed=164, wall=.2)
    sh.belt(0, .3, .015, "hormigon")
    sh.garage("front", 0, 2.5, 2.2, panel="esmalte_blanco")
    sh.door("right", 1.5, .9, 2.1, leaf="madera", interior="deposito", fh=H)
    sh.window("back", 0, 0, 1.0, .6, sill=1.5, fh=H, interior="deposito", leaves=1)
    box("Losa", (0, 0, H + .1), (W + .3, D + .3, .2), M("hormigon"), bevel=.01)
    box("Platea", (0, -1.0, .05), (W + .6, D + 2.0, .10), M("hormigon"), bevel=.01)
    lathe("Aplique", [(0, 0), (.08, 0), (.08, .12), (0, .12)], M("difusor"), (1.5, -D / 2 - .10, 2.5), "-y", 16)


def carport():
    steel = M("pintura_antracita")
    box("Piso", (0, 0, .05), (3.4, 5.6, .10), M("hormigon"), bevel=.01)
    for x in (-1.55, 1.55):
        for y in (-2.6, 0, 2.6):
            box("Columna", (x, y, 1.25), (.10, .10, 2.5), steel, bevel=.004)
        box("Viga", (x, 0, 2.55), (.10, 5.4, .15), steel, bevel=.004)
    for y in [-2.6 + k * .65 for k in range(9)]:
        box("Correa", (0, y, 2.66), (3.3, .05, .08), steel, bevel=.003)
    roof = box("Policarbonato", (0, 0, 2.72), (3.5, 5.6, .02), M("difusor_frio"), bevel=.002)
    roof.rotation_euler.x = math.radians(3)


# --------------------------------------------------------------------------- edificios públicos

def town_hall():
    W, D, fh = 32.0, 18.0, 4.0
    H = 13.6
    sh = _shell(W, D, H, "travertino", seed=241, wall=.45)
    sh.band(0, 1.0, "granito")
    cl = dict(frame="nogal", leaves=2, sliding=False, surround="travertino", interior="oficina", frame_y=.16,
              sill_mat="travertino", stool="marmol")
    sh.grid(SIDES, [1.0, 5.0, 9.0], fh, 3.6, 1.6, 2.4, sill=.9, skip=lambda side, f, i, n: side == "front" and abs(i - (n - 1) / 2) < 2, **cl)
    for z in (4.85, 8.85):
        sh.belt(z, .18, .05, "travertino")
    sh.belt(H - .6, .6, .25, "travertino")
    box("Podio", (0, -D / 2 - 2.6, .4), (13.0, 5.2, .8), M("granito"), bevel=.01)
    sh.door("front", 0, 2.6, 3.6, zf=.8, leaf="madera", frame="nogal", surround="travertino", interior="hall", fh=4.2)
    box("Pórtico", (0, -D / 2 - 2.5, H - .5), (12.0, 5.0, 1.2), M("travertino"), bevel=.02)
    for x in [-5.0 + k * 2.0 for k in range(6)]:
        lathe("Columna", [(0, 0), (.45, 0), (.42, .3), (.38, H - 2.4), (.48, H - 2.1), (.48, H - 1.9), (0, H - 1.9)], M("travertino"), (x, -D / 2 - 4.2, .8), segments=32)
    from household import merge
    merge("Escalinata", [box("Escalón", (0, -D / 2 - 5.2 - k * .35 - .175, .16 * (5 - k) / 2), (13.0, .35, .16 * (5 - k)), M("granito"), bevel=.006) for k in range(5)])
    box("Frontón", (0, -D / 2 - 4.6, H + 1.0), (12.0, .8, 1.8), M("travertino"), bevel=.02)
    cylinder("Reloj", (0, -D / 2 - 5.02, H + 1.0), .70, .05, M("esmalte_blanco"), 48, AXES["-y"], bevel=.01)
    torus("Aro del reloj", (0, -D / 2 - 5.04, H + 1.0), .70, .04, M("bronce"), "+y", 48, 8)
    for ang, l in ((0, .45), (math.radians(110), .60)):
        rod("Aguja", (0, -D / 2 - 5.07, H + 1.0), (l * math.sin(ang), -D / 2 - 5.07, H + 1.0 + l * math.cos(ang)), .02, M("pintura_antracita"), 6)
    _parapet(W, D, H, "travertino", h=1.2)
    text_mesh("Leyenda", "MUNICIPALIDAD", (0, -D / 2 - 5.025, H - .5), .60, M("bronce"), depth=.02)
    _flagpoles((-8.0, 8.0), -D / 2 - 6.5, 9.0)
    _sidewalk(W, D + 12.0, margin=1.5)


def hospital():
    W, D, fh, floors = 40.0, 22.0, 3.6, 5
    H = fh * floors
    sh = _shell(W, D, H, "revoque", seed=242, wall=.3)
    sh.band(0, .6, "granito")
    hst = dict(frame="acero_cepillado", interior="hospital", frame_y=.10, sill_mat="chapa_prepintada", stool="laca_blanca", leaves=2)
    sh.storefront("front", -2.0, 18.0, 2.9, fh=fh, door=(-2.0, 2.4), interior="hall", bay=1.8, frame="acero_cepillado")
    sh.grid(("front",), [0], fh, 2.6, 2.0, 1.6, sill=1.0, skip=lambda s, f, i, n: -12.0 < _bay_u(i, n, 2.6) < 8.0, **hst)
    sh.grid(("back", "left", "right"), [0], fh, 2.6, 2.0, 1.6, sill=1.0, **hst)
    sh.grid(SIDES, [fh * k for k in range(1, floors)], fh, 2.6, 2.0, 1.6, sill=.95, **hst)
    for k in range(1, floors + 1):
        sh.belt(fh * k - .95, .12, .45, "hormigon")
    _downpipes(sh)
    _parapet(W, D, H, "revoque")
    _rooftop(W, D, H, random.Random(242))
    _sign("HOSPITAL GENERAL", -2.0, -D / 2, fh - .25, 9.0, .70, bg="esmalte_rojo_liso")
    _sidewalk(W, D)
    box("Marquesina de guardia", (W / 2 - 6, -D / 2 - 3.5, 3.45), (8.0, 7.0, .30), M("esmalte_blanco"), bevel=.02)
    for x in (W / 2 - 9.5, W / 2 - 2.5):
        rod("Columna", (x, -D / 2 - 6.8, 0), (x, -D / 2 - 6.8, 3.3), .15, M("acero_cepillado"), 16)
    _sign("GUARDIA", W / 2 - 6, -D / 2 - 7.0, 3.85, 4.0, .6, bg="esmalte_rojo_liso")
    cx, cy = -W / 2 + 4, -D / 2 + .5
    for x in (cx - .7, cx + .7):
        rod("Soporte de cruz", (x, cy, H), (x, cy, H + 2.5), .05, M("acero_galvanizado"), 12)
    for k in ((1.5, .5), (.5, 1.5)):
        box("Cruz", (cx, cy - .12, H + 2.6), (k[0] * 1.2, .2, k[1] * 1.2), M("led_rojo"), bevel=.02)
    lathe("Helipuerto", [(0, 0), (6.0, 0), (6.0, .3), (0, .3)], M("hormigon"), (-W / 4 + 2, 1.0, H + .9), segments=64)
    torus("Marca del helipuerto", (-W / 4 + 2, 1.0, H + 1.21), 4.5, .12, M("esmalte_amarillo"), "+z", 64, 4)
    text_mesh("H", "H", (-W / 4 + 2, 1.0, H + 1.21), 4.0, M("esmalte_blanco"), rotation=(0, 0, 0), depth=.02)
    for x in (-W / 4 - 4, -W / 4 + 8):
        rod("Pata del helipuerto", (x, 1.0, H), (x, 1.0, H + .9), .2, M("acero_galvanizado"), 12)


def private_clinic():
    W, D, fh, floors = 22.0, 16.0, 3.5, 4
    H = fh * floors
    sh = _shell(W, D, H, "travertino", seed=243, wall=.32)
    sh.band(0, .6, "granito")
    sh.curtain("front", 0, W * .7, fh, H - .5, floors=[fh, 2 * fh, 3 * fh], fh=fh, interior="oficina", bay=1.54)
    sh.storefront("front", 0, 7.0, 2.9, fh=fh, door=(0, 2.4), interior="hall", frame="acero_cepillado")
    st = dict(frame="acero_cepillado", interior="hospital", stool="laca_blanca", sill_mat="travertino")
    sh.grid(("front",), [0], fh, 2.8, 1.4, 1.5, sill=1.0, skip=lambda s, f, i, n: abs(_bay_u(i, n, 2.8)) < 4.5, **st)
    sh.grid(("back", "left", "right"), [0, fh, 2 * fh, 3 * fh], fh, 2.8, 1.4, 1.5, sill=1.0, **st)
    box("Marquesina", (0, -D / 2 - 1.5, 3.15), (6.0, 3.0, .25), M("acero_cepillado"), bevel=.02)
    _sign("CLÍNICA DEL PARQUE", 0, -D / 2 - 3.0, 3.5, 5.8, .45, bg="esmalte_blanco", fg="esmalte_azul", depth=.05)
    _downpipes(sh)
    _parapet(W, D, H, "travertino")
    _rooftop(W, D, H, random.Random(243))
    _sidewalk(W, D + 3.0)


def school():
    W, D, fh = 30.0, 12.0, 3.6
    H = 2 * fh
    sh = _shell(W, D, H, "ladrillo_visto", seed=244)
    sh.band(0, .8, "hormigon")
    sc = dict(frame="esmalte_blanco", lintel="hormigon", interior="aula", sill_mat="hormigon", stool="laca_blanca", leaves=2)
    sh.door("front", 0, 2.4, 2.6, leaf="vidrio", interior="hall", fh=fh, frame="esmalte_blanco")
    sh.grid(SIDES, [0, fh], fh, 3.0, 2.0, 1.8, sill=.9, skip=lambda s, f, i, n: s == "front" and f == 0 and abs(i - (n - 1) / 2) < 1, **sc)
    sh.belt(fh - .1, .2, .03, "hormigon")
    _downpipes(sh)
    box("Galería", (0, -D / 2 - 1.5, 3.4), (W, 3.0, .20), M("hormigon"), bevel=.01)
    for x in [-W / 2 + 1 + k * 3.5 for k in range(9)]:
        box("Columna", (x, -D / 2 - 2.8, 1.7), (.25, .25, 3.4), M("hormigon"), bevel=.01)
    _sign("ESCUELA N.º 12", 0, -D / 2 - 3.0, 4.1, 7.0, .8, bg="esmalte_blanco", fg="esmalte_azul", depth=.06)
    box("Patio", (0, -D / 2 - 9.0, .03), (W, 12.0, .06), M("hormigon_vereda"), bevel=0)
    from household import merge
    bars = []
    for x in [-W / 2 + k * .15 for k in range(int(W / .15) + 1)]:
        if abs(x) > 1.5:
            bars.append(rod("Barrote", (x, -D / 2 - 15, 0), (x, -D / 2 - 15, 2.0), .012, M("herreria_negra"), 6))
    merge("Reja", bars)
    for z in (.15, 1.9):
        rod("Planchuela", (-W / 2, -D / 2 - 15, z), (W / 2, -D / 2 - 15, z), .02, M("herreria_negra"), 6)
    _flagpoles((W / 2 - 3.0,), -D / 2 - 12.0, 9.0)
    box("Techo", (0, 0, H + .15), (W + .5, D + .5, .30), M("hormigon"), bevel=.01)


def university():
    W, D, fh, floors = 44.0, 20.0, 3.8, 4
    H = fh * floors
    sh = _shell(W, D, H, "hormigon", seed=245, wall=.32)
    un = dict(frame="acero_cepillado", interior="aula", sill_mat="chapa_prepintada", stool="laca_blanca")
    sh.grid(SIDES, [0, fh, 2 * fh, 3 * fh], fh, 3.4, 2.2, 2.0, sill=.9,
            skip=lambda s, f, i, n: s == "front" and abs(_bay_u(i, n, 3.4)) < 7.4, **un)
    for k in range(1, floors):
        sh.belt(fh * k - .15, .3, .06, "hormigon")
    glass_pavilion(_geo(), 0, -D / 2 - 3.0, 12.0, 6.0, H, levels=(fh, 2 * fh, 3 * fh), doors=(("front", 0, 3.6),), seed=245)
    from household import merge
    merge("Escalinata", [box("Escalón", (0, -D / 2 - 6.0 - .2 - k * .4, .075 - k * .025), (14.0 + k * .8, .4, .15 - k * .05), M("granito"), bevel=.006) for k in range(3)])
    text_mesh("Leyenda", "UNIVERSIDAD NACIONAL", (0, -D / 2 - 6.2, H + .55), .9, M("pintura_antracita"), depth=.06)
    _downpipes(sh)
    _parapet(W, D, H, "hormigon")
    _rooftop(W, D, H, random.Random(245), units=5)
    _sidewalk(W, D + 8.0)


def public_library():
    W, D, fh = 26.0, 16.0, 4.5
    H = 2 * fh
    sh = _shell(W, D, H, "travertino", seed=246, wall=.4)
    sh.band(0, .6, "granito")
    sh.storefront("front", 0, W * .75, 3.4, fh=fh, door=(0, 2.4), bay=1.6, interior="biblioteca", frame="bronce")
    sh.curtain("front", 0, W * .75, fh, H - .8, floors=[fh], fh=fh, bay=1.6, frame="bronce", glass="vidrio_fachada",
               spandrel="travertino", interior="biblioteca")
    sh.grid(("back", "left", "right"), [0, fh], fh, 3.2, 1.2, 2.4, sill=.9, frame="bronce", interior="biblioteca", 
            sill_mat="travertino", stool="marmol", surround="travertino")
    from household import merge
    merge("Columnas", [box("Columna", (x, -D / 2 - .8, H / 2), (.6, .6, H), M("travertino"), bevel=.02) for x in [-W * .375 + k * W * .75 / 5 for k in range(6)]])
    box("Alero", (0, -D / 2 - .8, H + .2), (W + 1.0, 2.0, .40), M("travertino"), bevel=.02)
    text_mesh("Leyenda", "BIBLIOTECA PÚBLICA", (0, -D / 2 - 1.81, H + .2), .32, M("bronce"), depth=.01)
    _parapet(W, D, H, "travertino", h=.6)
    _sidewalk(W, D + 2.0)


def police_station():
    W, D, fh = 20.0, 14.0, 3.5
    _office_block(W, D, 2, fh, "revoque", "COMISARÍA 7.ª", sign_bg="esmalte_azul", seed=247, grille=True, lintel="hormigon")
    for x in (-3.0, 3.0):
        lathe("Baliza", [(0, 0), (.15, 0), (.15, .25), (0, .3)], M("led_azul"), (x, -D / 2 - .3, 3.3), "+z", 24)
    _flagpoles((-W / 2 + 1.5,), -D / 2 - 1.2, 8.0)


def fire_station():
    W, D, fh = 24.0, 18.0, 4.5
    H = 2 * fh
    sh = _shell(W, D, H, "ladrillo_visto", seed=248)
    sh.band(0, .5, "hormigon")
    fs = dict(frame="esmalte_blanco", lintel="hormigon", interior="oficina", stool="laca_blanca", sill_mat="hormigon")
    for k, x in enumerate((-7.0, 0, 7.0)):
        sh.garage("front", x, 5.0, 4.2, panel="esmalte_rojo_liso", vision=True, fh=fh, interior="deposito")
        text_mesh("Número", str(k + 1), (x, -D / 2 - .03, 4.75), .35, M("esmalte_blanco"), depth=.01)
    sh.grid(("front",), [fh], fh, 3.0, 1.6, 1.6, sill=1.7, **fs)
    sh.grid(("back", "left"), [0, fh], fh, 3.0, 1.6, 1.6, sill=1.2, **fs)
    sh.grid(("right",), [0, fh], fh, 3.0, 1.6, 1.6, sill=1.2, skip=lambda s, f, i, n: _bay_u(i, n, 3.0) > 3.4, **fs)
    _sign("BOMBEROS VOLUNTARIOS", 0, -D / 2, 5.4, 10.0, .9, bg="esmalte_rojo_liso")
    tower = _shell(4.0, 4.0, 16.0, "ladrillo_visto", center=(W / 2 + 2.0, D / 2 - 2.5), seed=2480, wall=.25)
    for f in range(4):
        for side in ("front", "right", "back"):
            tower.window(side, 0, 1.0 + f * 3.5, 1.2, 1.6, sill=.9, fh=3.5, **dict(fs, interior="deposito"))
    tower.belt(15.4, .3, .08, "hormigon")
    _parapet(4.0, 4.0, 16.0, "ladrillo_visto", h=.6, t=.15, center=(W / 2 + 2.0, D / 2 - 2.5))
    _downpipes(sh)
    _parapet(W, D, H, "ladrillo_visto")
    box("Playón", (0, -D / 2 - 5.0, .03), (W, 10.0, .06), M("hormigon"), bevel=0)


def train_station():
    W, D, fh = 36.0, 12.0, 5.0
    H = 2 * fh
    sh = _shell(W, D, H, "revoque", seed=249, wall=.5)
    sh.band(0, 1.0, "sillar_piedra")
    ts = dict(frame="nogal", leaves=2, sliding=False, surround="revoque", interior="hall", frame_y=.18, sill_mat="granito", stool="marmol")
    sh.grid(("front", "left", "right"), [0, fh], fh, 3.6, 1.6, 3.0, sill=1.0,
            skip=lambda s, f, i, n: s == "front" and abs(i - (n - 1) / 2) < 1, **ts)
    sh.door("front", 0, 3.0, 3.6, leaf="vidrio", frame="nogal", surround="revoque", interior="hall", fh=fh)
    sh.belt(fh - .1, .25, .06, "revoque")
    for x in (-10.8, 0, 10.8):
        sh.door("back", x, 2.4, 3.0, zf=1.1, leaf="vidrio", frame="nogal", interior="hall", fh=fh - 1.1)
    sh.grid(("back",), [fh], fh, 3.6, 1.6, 3.0, sill=1.0, **ts)
    box("Cornisa", (0, 0, H + .3), (W + .8, D + .8, .6), M("revoque"), bevel=.02)
    cylinder("Reloj", (0, -D / 2 - .06, H - 1.2), 1.0, .08, M("esmalte_blanco"), 48, AXES["-y"], bevel=.01)
    torus("Aro del reloj", (0, -D / 2 - .10, H - 1.2), 1.0, .06, M("bronce"), "+y", 48, 8)
    for ang, l in ((math.radians(40), .6), (math.radians(200), .8)):
        rod("Aguja", (0, -D / 2 - .13, H - 1.2), (l * math.sin(ang), -D / 2 - .13, H - 1.2 + l * math.cos(ang)), .025, M("pintura_antracita"), 6)
    text_mesh("Leyenda", "ESTACIÓN CENTRAL", (0, -D / 2 - .45, H + .3), .45, M("pintura_antracita"), depth=.01)
    box("Andén", (0, D / 2 + 3.0, .55), (W + 10.0, 6.0, 1.1), M("hormigon"), bevel=.02)
    box("Borde amarillo", (0, D / 2 + 5.8, 1.11), (W + 10.0, .4, .01), M("pintura_vial_amarilla"), bevel=0)
    for x in [-W / 2 - 4 + k * 5.0 for k in range(10)]:
        rod("Columna de andén", (x, D / 2 + 3.0, 1.1), (x, D / 2 + 3.0, 5.0), .12, M("herreria_negra"), 16)
    roof = box("Techo de andén", (0, D / 2 + 3.0, 5.1), (W + 10.0, 6.6, .15), M("chapa_prepintada"), bevel=.01)
    roof.rotation_euler.x = math.radians(-4)
    _sidewalk(W, D, margin=3.0)


def bus_terminal():
    W, D = 50.0, 30.0
    box("Playa de dársenas", (0, 0, .05), (W, D, .10), M("hormigon"), bevel=.01)
    for x in [-W / 2 + 2 + k * 6.0 for k in range(9)]:
        for y in (-D / 2 + 2, D / 2 - 2):
            lathe("Columna", [(0, 0), (.3, 0), (.25, 7.5), (0, 7.5)], M("pintura_antracita"), (x, y, 0), segments=24)
    roof = loft("Techo curvo", [(0, 0, -W / 2 - 1, 1.5, D / 2 + 1, 2.2), (0, 0, W / 2 + 1, 1.5, D / 2 + 1, 2.2)], M("chapa_prepintada"), count=64)
    roof.rotation_euler.y = math.pi / 2
    roof.location = (0, 0, 7.5)
    for x in [-W / 2 + 5 + k * 6.0 for k in range(8)]:
        box("Isla de dársena", (x, 0, .2), (1.2, D - 8, .30), M("hormigon_vereda"), bevel=.02)
    cy = -D / 2 - 5.0
    sh = _shell(30.0, 10.0, 6.0, "revoque", center=(0, cy), seed=250)
    sh.band(0, .5, "granito")
    sh.storefront("front", 0, 26.0, 4.4, fh=6.0, door=(0, 3.6), interior="hall", bay=2.0)
    sh.storefront("back", 0, 14.0, 3.0, fh=6.0, door=(0, 2.4), interior="hall", bay=2.0)
    sh.grid(("left", "right"), [0], 6.0, 3.0, 1.6, 1.4, sill=1.2, interior="oficina", stool="laca_blanca")
    _parapet(30.0, 10.0, 6.0, "revoque", h=.6, center=(0, cy))
    _sign("TERMINAL DE ÓMNIBUS", 0, -D / 2 - 10.0, 5.2, 14.0, 1.0, bg="esmalte_azul")


def airport():
    W, D, H = 80.0, 30.0, 14.0
    sh = _shell(W, D, H, "hormigon", seed=251, wall=.4)
    for x in (-25.0, 0, 25.0):
        sh.storefront("front", x, 12.0, 3.4, fh=4.0, door=(x, 3.6), interior="hall", bay=2.0, frame="acero_cepillado")
    sh.curtain("front", 0, W - 1.0, 4.2, H - .6, floors=[4.0], fh=10.0, bay=2.5, interior="hall")
    sh.curtain("back", 0, 60.0, 4.2, H - .6, floors=[4.0], fh=10.0, bay=2.5, interior="hall")
    sh.grid(("left", "right"), [0], 4.0, 4.0, 2.0, 1.6, sill=1.0, interior="oficina", frame="acero_cepillado", stool="laca_blanca")
    sh.belt(3.75, .3, .25, "hormigon")
    box("Cubierta", (0, 0, H + .4), (W + 6.0, D + 8.0, .8), M("acero_cepillado"), bevel=.04)
    box("Cordón de vereda", (0, -D / 2 - 6.0, .10), (W, 12.0, .20), M("hormigon_vereda"), bevel=.01)
    _sign("AEROPUERTO REGIONAL", 0, -D / 2 - 3.6, H + 1.6, 30.0, 2.0, bg="esmalte_azul")
    for x in (-25.0, 0, 25.0):
        tube_path("Manga", [(x, D / 2, 6.0), (x, D / 2 + 12.0, 5.0)], 1.6, M("chapa_prepintada"), vertices=12, bend=0)
    lathe("Fuste de torre", [(0, 0), (3.0, 0), (2.5, 32.0), (0, 32.0)], M("hormigon"), (W / 2 + 15.0, 10.0, 0), segments=40)
    lathe("Cabina de control", [(0, 0), (5.0, 0), (6.0, 4.0), (0, 4.0)], M("vidrio_control_solar"), (W / 2 + 15.0, 10.0, 32.0), segments=40)
    lathe("Techo de cabina", [(0, 0), (6.4, 0), (6.4, .6), (0, 1.0)], M("acero_cepillado"), (W / 2 + 15.0, 10.0, 36.0), segments=40)
    rod("Antena", (W / 2 + 15.0, 10.0, 37.0), (W / 2 + 15.0, 10.0, 42.0), .1, M("esmalte_rojo"), 8)


def museum():
    W, D, fh = 34.0, 20.0, 5.5
    H = 2 * fh
    sh = _shell(W, D, H, "sillar_piedra", seed=252, wall=.5)
    mu = dict(frame="bronce", surround="travertino", interior="hall", leaves=2, sliding=False, frame_y=.2, sill_mat="travertino", stool="marmol")
    sh.grid(("left", "right", "back"), [0, fh], fh, 4.0, 1.6, 3.2, sill=1.0, **mu)
    sh.grid(("front",), [fh], fh, 4.0, 1.6, 3.2, sill=1.0, skip=lambda s, f, i, n: abs(_bay_u(i, n, 4.0)) < 8.8, **mu)
    sh.belt(fh - .15, .25, .08, "travertino")
    sh.belt(H - .7, .7, .2, "travertino")
    box("Pórtico", (0, -D / 2 - 3.0, H - .6), (16.0, 6.0, 1.2), M("travertino"), bevel=.02)
    for x in [-7.0 + k * 2.8 for k in range(6)]:
        lathe("Columna", [(0, 0), (.6, 0), (.55, .4), (.5, H - 2.4), (.62, H - 1.8), (.62, H - 1.2), (0, H - 1.2)], M("travertino"), (x, -D / 2 - 5.5, .9), segments=32)
    from household import merge
    merge("Escalinata", [box("Escalón", (0, -D / 2 - 6.2 - k * .4, .9 - .15 * (k + .5)), (18.0, .4, .15), M("travertino"), bevel=.006) for k in range(6)])
    box("Podio", (0, -D / 2 - 3.0, .45), (16.0, 6.0, .9), M("travertino"), bevel=.01)
    sh.door("front", 0, 3.0, 3.4, zf=.9, leaf="vidrio", frame="bronce", surround="travertino", interior="hall", fh=fh)
    loft("Frontón", [(0, -D / 2 - 5.9, H, 8.2, .01, 20), (0, -D / 2 - 5.9, H + 2.4, .2, .01, 20)], M("travertino"), count=4)
    text_mesh("Leyenda", "MUSEO DE LA CIUDAD", (0, -D / 2 - 6.02, H - .6), .55, M("bronce"), depth=.02)
    for x in (-5.6, 5.6):
        fabric("Banderola", 6, 16, lambda u, v, x=x: Vector((x - .6 + u * 1.2, -D / 2 - 6.0, H - 1.6 - v * 4.0)), M("esmalte_rojo"), .003, soft=False)
    _parapet(W, D, H, "sillar_piedra", h=.5)
    _sidewalk(W, D + 11.0)


def theater():
    W, D, H = 26.0, 40.0, 16.0
    sh = _shell(W, D, H, "travertino", seed=253, wall=.5)
    sh.band(0, 1.0, "granito")
    for x in (-4.0, 0, 4.0):
        sh.door("front", x, 1.8, 3.2, leaf="madera", frame="nogal", interior="hall", fh=4.0)
    sh.grid(("front",), [6.0, 10.5], 4.5, 3.6, 1.6, 2.8, sill=.6, surround="travertino", frame="bronce", interior="hall",
            leaves=2, sliding=False, frame_y=.2, sill_ext=.05, stool="marmol", sill_mat="travertino")
    for side in ("left", "right"):
        for u in (-12.0, 8.0):
            sh.door(side, u, 1.6, 2.4, leaf="madera", frame="acero_grafito", interior="deposito", fh=3.5)
    box("Caja escénica", (0, D / 4, H + 4.0), (W - 4, D / 3, 8.0), M("revoque"), bevel=.02)
    for x in [-9.0 + k * 3.6 for k in range(6)]:
        lathe("Columna", [(0, 0), (.5, 0), (.45, 9.0), (.55, 9.4), (0, 9.4)], M("travertino"), (x, -D / 2 - 1.0, 5.0), segments=32)
    box("Entablamento", (0, -D / 2 - 1.0, 14.6), (W, 2.4, 1.2), M("travertino"), bevel=.02)
    box("Marquesina", (0, -D / 2 - 3.0, 4.4), (16.0, 6.0, .8), M("acero_grafito"), bevel=.02)
    from household import merge
    merge("Lámparas de marquesina", [sphere("Lámpara", (x, -D / 2 - 6.02, 4.0), .08, M("led_blanco"), segments=8) for x in [-7.5 + k * .5 for k in range(31)]])
    _sign("TEATRO MUNICIPAL", 0, -D / 2 - 6.0, 5.2, 12.0, 1.0, bg="pintura_antracita", fg="led_ambar")
    for k, x in enumerate((-10.5, 10.5)):
        _poster(x, -D / 2, 2.6, 2.6, 3.6, ("TEMPORADA\nDE ÓPERA", "BALLET\nCLÁSICO")[k], ("esmalte_rojo", "pintura_antracita")[k], frame="bronce")
    _parapet(W, D, H, "travertino", h=.6)
    _sidewalk(W, D, margin=7.0)


def cinema():
    W, D, H = 30.0, 36.0, 14.0
    sh = _shell(W, D, H, "pintura_antracita", seed=254)
    sh.pilasters(6.0, .5, .15, "hormigon", sides=("back", "left", "right"))
    for side in ("left", "right"):
        sh.door(side, -6.0, 1.8, 2.4, leaf="madera", frame="acero_grafito", interior="deposito", fh=3.5)
    glass_pavilion(_geo(), 0, -D / 2 - 2.0, W - 4, 4.0, 7.0, doors=(("front", -8.0, 3.0), ("front", 8.0, 3.0)), seed=254, frame="pintura_antracita")
    box("Marquesina", (0, -D / 2 - 4.5, 7.4), (W, 3.0, .8), M("pintura_antracita"), bevel=.02)
    box("Banda luminosa", (0, -D / 2 - 6.02, 7.4), (W, .02, .6), M("led_azul"), bevel=0)
    _sign("CINE · 8 SALAS", 0, -D / 2, 11.0, 14.0, 2.0, bg="esmalte_rojo", fg="esmalte_blanco", depth=.3)
    for k, x in enumerate((-11.0, -5.5, 5.5, 11.0)):
        _poster(x, -D / 2, 3.9, 2.4, 3.6, ("ESTRENO", "AVENTURA", "COMEDIA", "ANIMADA")[k],
                ("esmalte_azul", "esmalte_rojo", "esmalte_amarillo", "pintura_verde")[k], frame="pintura_antracita")
    box("Boletería", (0, -D / 2 - 3.0, 1.35), (6.0, 1.0, 2.4), M("esmalte_rojo"), bevel=.02)
    _parapet(W, D, H, "pintura_antracita", h=.6)
    _sidewalk(W, D, margin=6.0)


def stadium():
    R, r_in = 70.0, 45.0
    box("Cancha", (0, 0, .05), (105.0 / 1.2, 68.0 / 1.2, .1), M("cesped"), bevel=0)
    for y in (-60.0 / 2.4, 60.0 / 2.4):
        box("Línea", (0, y, .101), (105.0 / 1.2, .12, .002), M("pintura_vial"), bevel=0)
    box("Línea media", (0, 0, .101), (.12, 68.0 / 1.2, .002), M("pintura_vial"), bevel=0)
    torus("Círculo central", (0, 0, .101), 7.6, .06, M("pintura_vial"), "+z", 64, 4)
    prof = [(r_in, 0), (R, 0), (R, 22.0), (R - 2, 22.0), (r_in, 2.0)]
    stands = lathe("Tribunas", prof, M("hormigon"), (0, 0, 0), segments=96, closed=True)
    stands.scale = (1.0, .75, 1.0)
    seats = lathe("Butacas", [(r_in + .5, 2.1), (R - 2.5, 21.6), (R - 2.5, 21.7), (r_in + .5, 2.2)], M("plastico_azul"), segments=96, closed=True)
    seats.scale = (1.0, .75, 1.0)
    roof = lathe("Techo", [(R - 14.0, 26.0), (R + 1.0, 28.0), (R + 1.0, 28.4), (R - 14.0, 26.4)], M("chapa_prepintada"), segments=96, closed=True)
    roof.scale = (1.0, .75, 1.0)
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        x, y = (R + 4) * math.cos(t), (R + 4) * .75 * math.sin(t)
        lathe("Torre de iluminación", [(0, 0), (.8, 0), (.4, 45.0), (0, 45.0)], M("acero_galvanizado"), (x, y, 0), segments=16)
        b = box("Reflectores", (x, y, 46.0), (6.0, 1.0, 4.0), M("led_blanco"), bevel=.05)
        b.rotation_euler.z = t + math.pi / 2
    for k in range(8):
        t = k * math.tau / 8
        box("Acceso", ((R + .2) * math.cos(t), (R + .2) * .75 * math.sin(t), 2.0), (4.0, 1.0, 4.0), M("pintura_antracita"), bevel=.02).rotation_euler.z = t + math.pi / 2
    for s in (-1, 1):
        box("Arco", (s * 105 / 2.4, 0, 1.22), (.12, 7.32, .12), M("esmalte_blanco"), bevel=.01).location.z = 2.44
        for y in (-3.66, 3.66):
            rod("Palo", (s * 105 / 2.4, y, 0), (s * 105 / 2.4, y, 2.44), .06, M("esmalte_blanco"), 12)


def sports_center():
    W, D, H = 40.0, 30.0, 9.0
    sh = _shell(W, D, H, "chapa_prepintada", seed=256)
    sh.band(0, 2.5, "hormigon")
    sh.pilasters(5.0, .4, .15, "hormigon", sides=("left", "right"))
    for side in ("front", "back"):
        sh.louvre(side, 0, W - 4, H - 2.3, H - .7, bay=1.2)
    sh.door("front", 0, 4.0, 2.6, leaf="vidrio", interior="hall", fh=4.0)
    for side in ("left", "right"):
        sh.door(side, 0, 1.8, 2.4, leaf="madera", frame="acero_grafito", interior="deposito", fh=3.5)
    roof = loft("Techo curvo", [(0, 0, -W / 2 - .5, 3.0, D / 2 + .5, 2.2), (0, 0, W / 2 + .5, 3.0, D / 2 + .5, 2.2)], M("chapa_prepintada"), count=64)
    roof.rotation_euler.y = math.pi / 2
    roof.location = (0, 0, H)
    _sign("POLIDEPORTIVO MUNICIPAL", 0, -D / 2 - .0, 4.6, 16.0, 1.4, bg="esmalte_azul")
    _downpipes(sh, ("front", "back"))
    _sidewalk(W, D)


def natatorium():
    W, D, H = 50.0, 25.0, 6.0
    sh = _shell(W, D, H, "hormigon", seed=257)
    sh.door("front", 0, 4.0, 2.6, leaf="vidrio", interior="hall", fh=4.0)
    sh.grid(("front", "back"), [0], H, 5.0, 3.0, 1.6, sill=2.3, interior="hall", frame="acero_cepillado", sill_mat="chapa_prepintada",
            stool=None, skip=lambda s, f, i, n: s == "front" and abs(i - (n - 1) / 2) < 1)
    # Las tapas del tubo quedan 6 cm adentro, ocultas tras los tímpanos (antes coincidían con el muro y se veían negras).
    vault = loft("Bóveda traslúcida", [(0, 0, -W / 2 + .06, 6.0, D / 2, 2.0), (0, 0, W / 2 - .06, 6.0, D / 2, 2.0)], M("policarbonato"), count=64)
    vault.rotation_euler.y = math.pi / 2
    vault.location = (0, 0, H)
    arch = [(D / 2 * math.cos(t), 6.0 * math.sin(t)) for t in [math.pi * k / 32 for k in range(33)]]
    for x in (-W / 2 - .02, W / 2 + .02):
        tym = extrude_y("Tímpano", arch, -.14, .14, M("hormigon"), bevel=.004)
        tym.rotation_euler.z = math.pi / 2
        tym.location = (x, 0, H)
        for u in (-D / 4, 0, D / 4):
            hz = 6.0 * math.sqrt(max(0.0, 1 - (2 * u / D) ** 2)) - 1.0
            box("Paño de policarbonato", (x + (.15 if x > 0 else -.15), u, H + .4 + hz / 2), (.02, 2.2, hz - .4), M("policarbonato"), bevel=.004)
    for x in [-W / 2 + k * 5.0 for k in range(11)]:
        tube_path("Arco", [(x, D / 2 * math.cos(t), H + 6.0 * math.sin(t)) for t in [math.pi * k / 16 for k in range(17)]], .15, M("acero_cepillado"), vertices=8, bend=0)
    _sign("NATATORIO MUNICIPAL", 0, -D / 2, 4.6, 14.0, 1.2, bg="esmalte_azul")
    _sidewalk(W, D)


def shopping_mall():
    W, D, fh = 90.0, 50.0, 6.0
    H = 2 * fh
    sh = _shell(W, D, H, "chapa_prepintada", seed=258)
    sh.band(0, .8, "granito")
    sh.curtain("front", 0, 40.0, 4.4, H - .4, floors=[fh], fh=fh, bay=2.5, interior="local")
    sh.storefront("front", 0, 40.0, 3.8, fh=fh, door=(0, 3.0), interior="hall", bay=2.5, frame="acero_cepillado")
    for x in (-30.0, 30.0):
        sh.storefront("front", x, 8.0, 3.4, fh=fh, door=(x, 2.4), interior="local", bay=2.0)
    for side in ("left", "right"):
        sh.storefront(side, 0, 16.0, 3.4, fh=fh, door=(0, 2.4), interior="local", bay=2.0)
    sh.belt(4.0, .3, .2, "acero_cepillado")
    sh.pilasters(7.5, .6, .18, "hormigon")
    _sign("PASEO COMERCIAL", 0, -D / 2 - .2, H + 1.5, 24.0, 2.5, bg="esmalte_rojo")
    _parapet(W, D, H, "chapa_prepintada", h=1.1)
    from household import merge
    merge("Demarcación", [box("Línea", (x, y, H + .045), (.10, 5.0, .002), M("pintura_vial"), bevel=0) for x in [-40 + k * 2.6 for k in range(31)] for y in (-12.0, 12.0)])
    box("Rampa", (W / 2 + 4, 0, H / 2), (6.0, 40.0, .4), M("hormigon"), bevel=.02).rotation_euler.x = math.atan2(H, 40.0)
    _sidewalk(W, D, margin=4.0)


def supermarket():
    W, D, H = 50.0, 40.0, 7.0
    sh = _shell(W, D, H, "chapa_prepintada", seed=259)
    sh.band(0, .6, "hormigon")
    for x in (-12.0, -4.0):
        sh.storefront("front", x, 7.0, 3.2, fh=4.5, door=(x, 2.0), interior="local", bay=1.75)
    sh.garage("back", 12.0, 3.5, 3.6, panel="acero_galvanizado")
    sh.pilasters(6.0, .4, .12, "hormigon", sides=("back", "left", "right"))
    sh.door("back", 6.0, 1.0, 2.1, leaf="madera", frame="acero_grafito", interior="deposito", fh=3.5)
    box("Fachada", (0, -D / 2 - .1, 5.6), (W, .2, 3.8), M("esmalte_rojo"), bevel=.02)
    box("Marquesina", (-8.0, -D / 2 - 2.0, 3.6), (16.0, 3.6, .3), M("acero_cepillado"), bevel=.02)
    _sign("SUPERMERCADO", 6.0, -D / 2 - .2, 5.5, 18.0, 1.8, bg="esmalte_blanco", fg="esmalte_rojo")
    _parapet(W, D, H, "chapa_prepintada", h=.6)
    box("Playa de estacionamiento", (0, -D / 2 - 12.0, .03), (W, 20.0, .06), M("asfalto"), bevel=0)
    from household import merge
    merge("Demarcación", [box("Línea", (x, -D / 2 - 12.0, .061), (.10, 5.0, .002), M("pintura_vial"), bevel=0) for x in [-24 + k * 2.6 for k in range(19)]])


def pharmacy():
    W, D, H = 10.0, 12.0, 4.5
    sh = _shell(W, D, H, "revoque", seed=260)
    sh.band(0, .5, "granito")
    sh.storefront("front", 0, 8.8, 2.9, fh=H, door=(0, 1.6), interior="local", bay=1.4)
    sh.storefront("left", 3.4, 3.6, 2.9, fh=H, interior="local", bay=1.2)
    for k in ((1.0, .35), (.35, 1.0)):
        box("Cruz verde", (W / 2 - .2, -D / 2 - .7, 3.4), (.12, k[0], k[1]), M("led_verde"), bevel=.02)
    rod("Ménsula", (W / 2, -D / 2, 3.4), (W / 2, -D / 2 - .5, 3.4), .03, M("acero_grafito"), 8)
    _sign("FARMACIA", 0, -D / 2, 3.75, 6.0, .8, bg="pintura_verde")

    def p(u, v):
        return Vector((-W / 2 + u * W, -D / 2 - .1 - v * 1.2, 3.25 - v * .5))
    fabric("Toldo", 24, 6, p, M("lona_verde"), .003, soft=False)
    _parapet(W, D, H, "revoque", h=.6)
    _sidewalk(W, D)


def bank_branch():
    W, D, H = 16.0, 20.0, 8.0
    sh = _shell(W, D, H, "granito", seed=261, wall=.35)
    sh.storefront("front", -2.0, 9.0, 3.2, fh=3.6, door=(-2.0, 2.4), interior="hall", frame="acero_cepillado")
    sh.curtain("front", 0, 12.0, 3.7, H - 1.0, floors=[3.6], fh=4.4, interior="oficina", frame="acero_cepillado")
    box("Revestimiento de cajeros", (4.5, -D / 2 - .03, 1.4), (3.4, .06, 2.6), M("acero_cepillado"), bevel=.01)
    for x in (3.5, 5.5):
        box("Cajero", (x, -D / 2 - .2, 1.2), (1.0, .3, 2.0), M("acero_cepillado"), bevel=.02)
        box("Pantalla", (x, -D / 2 - .36, 1.45), (.40, .01, .30), M("vidrio_negro"), bevel=.004)
        box("Visera", (x, -D / 2 - .45, 2.15), (1.0, .3, .05), M("acero_grafito"), bevel=.01)
    _sign("BANCO DE LA CIUDAD", 0, -D / 2, H - .5, 10.0, .9, bg="esmalte_azul")
    _parapet(W, D, H, "granito")
    _sidewalk(W, D)


def atm_kiosk():
    from household import merge
    body = M("acero_cepillado")
    box("Base", (0, 0, .05), (1.0, .9, .10), M("hormigon"), bevel=.01)
    box("Gabinete", (0, 0, 1.0), (.85, .75, 1.80), M("esmalte_azul"), bevel=.03)
    box("Frente", (0, -.38, 1.05), (.70, .02, 1.20), body, bevel=.01)
    box("Pantalla", (0, -.395, 1.38), (.38, .01, .28), M("vidrio_negro"), bevel=.006)
    text_mesh("Mensaje", "BIENVENIDO", (0, -.401, 1.40), .03, M("led_blanco"), depth=.0006)
    merge("Teclado", [box("Tecla", (-.08 + (k % 3) * .06, -.40, 1.10 - (k // 3) * .04), (.05, .02, .03), M("acero_grafito"), bevel=.004) for k in range(12)])
    box("Lector de tarjetas", (.20, -.40, 1.14), (.10, .03, .05), M("plastico_negro"), bevel=.01)
    box("Dispensador", (0, -.40, .82), (.30, .03, .04), M("plastico_negro"), bevel=.01)
    box("Visera", (0, -.48, 1.75), (.85, .25, .04), M("esmalte_azul"), bevel=.01)
    box("Cartel", (0, -.38, 1.85), (.80, .02, .14), M("esmalte_blanco"), bevel=.004)
    text_mesh("Leyenda", "CAJERO 24 H", (0, -.392, 1.85), .06, M("esmalte_azul"), depth=.001)


def post_office():
    W, D = 18.0, 16.0
    _office_block(W, D, 2, 3.5, "ladrillo_visto", "CORREO", sign_bg="esmalte_amarillo", sign_fg="pintura_antracita", seed=263, lintel="hormigon")
    lathe("Buzón", [(0, 0), (.25, 0), (.25, 1.0), (.20, 1.15), (0, 1.2)], M("esmalte_amarillo"), (W / 2 - 2.0, -D / 2 - 1.0, 0), segments=32)
    box("Boca del buzón", (W / 2 - 2.0, -D / 2 - 1.25, .95), (.20, .02, .04), M("plastico_negro"), bevel=.004)


def hotel():
    W, D, fh, floors = 24.0, 16.0, 3.2, 10
    H = fh * floors
    sh = _shell(W, D, H, "revoque", seed=264, wall=.3)
    sh.band(0, fh, "travertino")
    ho = dict(frame="acero_grafito", interior="hotel", frame_y=.10, stool="marmol")
    sh.storefront("front", 0, W * .7, 2.7, fh=fh, door=(0, 2.4), interior="hall", bay=2.0)
    for f in range(1, floors):
        z = f * fh
        for x in [-W / 2 + 2.0 + k * 4.0 for k in range(6)]:
            sh.balcony_door("front", x, z, 2.6, 2.3, fh=fh, **ho)
            _balcony(x, -D / 2, z, 3.4, 1.2, glass=True)
    sh.grid(("back", "left", "right"), [f * fh for f in range(1, floors)], fh, 3.0, 1.4, 1.6, sill=.9, **ho)
    sh.grid(("back", "left", "right"), [0], fh, 3.0, 1.4, 1.6, sill=1.0, interior="oficina", stool="laca_blanca")
    rng = random.Random(2640)
    for f in range(1, floors):
        for u in (-7.5, 1.5):
            if rng.random() < .4:
                _ac_unit(sh, "back", u, f * fh + .25)
    _downpipes(sh)
    box("Marquesina", (0, -D / 2 - 3.0, 2.85), (8.0, 6.0, .2), M("acero_grafito"), bevel=.02)
    for x in (-3.8, 3.8):
        rod("Columna", (x, -D / 2 - 5.8, 0), (x, -D / 2 - 5.8, 2.75), .12, M("acero_cepillado"), 16)
    _sign("HOTEL CENTRAL", 0, -D / 2 - 6.0, 3.25, 7.0, .5, bg="pintura_antracita", fg="led_ambar")
    box("Cartel en altura", (0, -D / 2 - .2, H + 1.8), (10.0, .4, 2.4), M("pintura_antracita"), bevel=.03)
    text_mesh("Nombre", "HOTEL", (0, -D / 2 - .41, H + 1.8), 1.6, M("led_ambar"), depth=.02)
    _parapet(W, D, H, "revoque")
    _rooftop(W, D, H, random.Random(264), units=4)
    _sidewalk(W, D, margin=7.0)


def restaurant():
    W, D, H = 16.0, 14.0, 4.5
    sh = _shell(W, D, H, "ladrillo_visto", seed=265)
    sh.band(0, .5, "granito")
    sh.storefront("front", -1.0, 11.6, 2.8, fh=H, interior="restaurante", bay=1.9, frame="herreria_negra")
    sh.door("front", 6.3, 1.4, 2.4, leaf="vidrio", frame="herreria_negra", interior="restaurante", fh=H)
    sh.grid(("left", "right"), [0], H, 3.0, 1.4, 1.4, sill=1.0, interior="restaurante", frame="herreria_negra", lintel="hormigon")
    sh.door("back", 4.0, 1.0, 2.1, leaf="madera", frame="acero_grafito", interior="deposito", fh=H)
    _sign("RESTAURANTE", 0, -D / 2, 3.85, 7.0, .8, bg="pintura_antracita", fg="esmalte_amarillo")

    def p(u, v):
        return Vector((-W / 2 + u * W, -D / 2 - .1 - v * 2.0, 3.35 - v * .6))
    fabric("Toldo", 32, 6, p, M("esmalte_rojo"), .003, soft=False)
    box("Deck", (0, -D / 2 - 2.5, .08), (W, 5.0, .16), M("madera_exterior"), bevel=.01)
    from household import merge
    tables = []
    for x in (-5.0, -1.5, 2.0, 5.5):
        tables.append(lathe("Mesa", [(0, 0), (.25, 0), (.03, .05), (.03, .72), (.40, .72), (.40, .75), (0, .75)], M("acero_grafito"), (x, -D / 2 - 2.8, .16), segments=24))
        for s in (-1, 1):
            tables.append(box("Silla", (x + s * .6, -D / 2 - 2.8, .60), (.45, .45, .05), M("madera_exterior"), bevel=.01))
            tables.append(box("Respaldo", (x + s * .82, -D / 2 - 2.8, .85), (.05, .45, .45), M("madera_exterior"), bevel=.01))
    merge("Mesas", tables)
    _parapet(W, D, H, "ladrillo_visto", h=.6)
    _rooftop(W, D, H, random.Random(265), units=2, tank=False)


def cafe():
    W, D, H = 8.0, 12.0, 4.2
    sh = _shell(W, D, H, "revoque", seed=266)
    sh.band(0, .45, "granito")
    sh.storefront("front", 0, 7.2, 2.9, fh=H, door=(0, 1.2), interior="restaurante", bay=1.5, frame="nogal")
    sh.door("back", 2.0, .9, 2.1, leaf="madera", frame="acero_grafito", interior="deposito", fh=H)
    _sign("CAFÉ", 0, -D / 2, 3.65, 3.0, .7, bg="nogal", fg="esmalte_blanco")

    def p(u, v):
        return Vector((-W / 2 + u * W, -D / 2 - .1 - v * 1.4, 3.20 - v * .5))
    fabric("Toldo", 24, 6, p, M("lona_verde"), .003, soft=False)
    from household import merge
    tables = []
    for x in (-2.5, 0, 2.5):
        tables.append(lathe("Mesa", [(0, 0), (.22, 0), (.03, .04), (.03, .72), (.32, .72), (.32, .75), (0, .75)], M("acero_grafito"), (x, -D / 2 - 1.2, 0), segments=24))
        for s in (-1, 1):
            tables.append(box("Silla", (x + s * .5, -D / 2 - 1.2, .45), (.40, .40, .04), M("bambu"), bevel=.01))
    merge("Mesas", tables)
    _parapet(W, D, H, "revoque", h=.5)
    _sidewalk(W, D, margin=2.4)


def gas_station():
    W, D = 24.0, 14.0
    box("Playa", (0, -4.0, .05), (W + 16, D + 12, .10), M("hormigon"), bevel=.01)
    for x in (-8.0, 0, 8.0):
        for y in (-3.0, 3.0):
            lathe("Columna", [(0, 0), (.35, 0), (.35, 5.4), (0, 5.4)], M("esmalte_blanco"), (x, y - 4.0, 0), segments=24)
    box("Marquesina", (0, -4.0, 5.8), (W, D, .8), M("esmalte_blanco"), bevel=.04)
    box("Banda", (0, -4.0 - D / 2 - .01, 5.8), (W, .02, .5), M("esmalte_rojo"), bevel=0)
    text_mesh("Leyenda", "COMBUSTIBLES", (0, -4.0 - D / 2 - .03, 5.8), .35, M("esmalte_blanco"), depth=.01)
    from cityworks import fuel_dispenser
    for x in (-8.0, 0, 8.0):
        moved(fuel_dispenser, Vector((x, -4.0, 0)), rotation_z=math.pi / 2)
    sh = _shell(14.0, 7.0, 4.0, "esmalte_blanco", center=(0, 10.0), seed=267)
    sh.band(0, .5, "granito")
    sh.storefront("front", 0, 10.0, 2.7, fh=4.0, door=(0, 1.8), interior="local", bay=1.7)
    sh.door("back", 4.0, .9, 2.1, leaf="madera", frame="acero_grafito", interior="deposito", fh=4.0)
    _parapet(14.0, 7.0, 4.0, "esmalte_blanco", h=.4, t=.15, center=(0, 10.0))
    _sign("MINIMERCADO 24 H", 0, 6.5, 3.35, 8.0, .6, bg="esmalte_rojo")
    lathe("Pilón", [(0, 0), (.5, 0), (.5, .4), (0, .4)], M("hormigon"), (W / 2 + 4.0, -14.0, 0), segments=24)
    box("Pilón de precios", (W / 2 + 4.0, -14.0, 3.5), (2.0, .5, 6.0), M("esmalte_rojo"), bevel=.04)
    for k, (name, price) in enumerate((("SUPER", "1.050"), ("PREMIUM", "1.290"), ("DIESEL", "1.120"))):
        box("Precio", (W / 2 + 4.0, -14.26, 5.4 - k * 1.2), (1.8, .02, .9), M("pintura_antracita"), bevel=.004)
        text_mesh("Nombre", name, (W / 2 + 4.0, -14.28, 5.6 - k * 1.2), .2, M("esmalte_blanco"), depth=.003)
        text_mesh("Valor", price, (W / 2 + 4.0, -14.28, 5.25 - k * 1.2), .28, M("led_ambar"), depth=.003)


def car_workshop():
    W, D, H = 20.0, 16.0, 6.0
    sh = _shell(W, D, H, "chapa_prepintada", seed=268)
    sh.band(0, 1.2, "hormigon")
    sh.pilasters(5.0, .35, .12, "pintura_antracita", sides=("back", "left", "right"))
    sh.garage("front", -5.0, 4.5, 4.2, open_=True, fh=H, interior="deposito")
    sh.garage("front", 2.0, 4.5, 4.2, panel="acero_galvanizado", vision=True)
    sh.storefront("front", 7.6, 2.8, 2.6, fh=3.2, door=(7.6, 1.0), interior="oficina", bay=1.4)
    sh.louvre("left", 0, 10.0, 4.4, 5.6, bay=1.25)
    sh.louvre("right", 0, 10.0, 4.4, 5.6, bay=1.25)
    _sign("TALLER MECÁNICO", 0, -D / 2, 5.2, 12.0, .9, bg="esmalte_amarillo", fg="pintura_antracita")
    box("Playón", (0, -D / 2 - 4.0, .03), (W, 8.0, .06), M("hormigon"), bevel=0)
    from household import merge
    lift = []
    for s in (-1, 1):
        lift.append(box("Columna de elevador", (-5.0 + s * 1.6, -D / 2 + 2.6, 2.0), (.30, .40, 4.0), M("esmalte_rojo"), bevel=.02))
        lift.append(box("Brazo de elevador", (-5.0 + s * 1.0, -D / 2 + 2.6, 1.2), (1.0, .2, .12), M("esmalte_rojo"), bevel=.01))
    lift.append(box("Banco de trabajo", (-6.2, -D / 2 + 3.9, .45), (1.8, .6, .9), M("acero_grafito"), bevel=.01))
    merge("Elevador", lift)


def parking_garage():
    geo = Geo()
    T = Matrix.Identity(4)
    levels, rise, base, slab = 4, 3.0, .30, .30
    lanes = ((5.0, 12.5), (12.5, 20.0))

    def block(group, lo, hi, material="hormigon"):
        geo.box(group, material, T, lo, hi)

    def slab_at(group, x0, x1, y0, y1, z):
        block(group, (x0, y0, z - slab), (x1, y1, z))

    def barrier(x0, x1, y0, y1, z):
        block("Protecciones", (x0, y0, z), (x1, y1, z + 1.10))

    def grade_strip(group, material, x0, x1, stations, bottom, top):
        profile = [(y, z + bottom) for y, z in stations]
        profile += [(y, z + top) for y, z in reversed(stations)]
        geo.prism_u(group, material, T, x0, x1, profile)

    for k in range(levels):
        z = base + k * rise
        slab_at("Plantas", -20, 5, -18, 18, z)
        for end in (-1, 1):
            landing = sorted((end * 12, end * 18))
            slab_at("Descansos", 5, 20, *landing, z)
            for lane, (x0, x1) in enumerate(lanes):
                connected = (k < levels - 1 and lane == k % 2 and end == (-1 if lane == 0 else 1))
                connected |= (k > 0 and lane == (k - 1) % 2 and end == (1 if lane == 0 else -1))
                if not connected:
                    y0, y1 = sorted((end * 12, end * 12.20))
                    barrier(x0, x1, y0, y1, z)
        barrier(4.80, 5, -12, 12, z)
        if k:
            barrier(-20, 20, -18, -17.78, z)
        barrier(-20, 20, 17.78, 18, z)
        barrier(19.78, 20, -18, -12, z)
        barrier(19.78, 20, 12, 18, z)
        barrier(-20, -19.8, -18, -15, z)
        barrier(-20, -19.8, -11, 18, z)

        for x0, x1 in ((-19.0, -14.0), (-.7, 4.3)):
            for i in range(9):
                y = -10.40 + 2.60 * i
                block("Demarcación", (x0, y - .045, z), (x1, y + .045, z + .004), "esmalte_blanco")
            for i in range(8):
                y = -9.10 + 2.60 * i
                x = x0 + .33 if x0 < -10 else x1 - .33
                block("Topes", (x - .10, y - .70, z), (x + .10, y + .70, z + .13))
                block("Demarcación", (x - .102, y - .69, z + .129), (x + .102, y + .69, z + .135), "esmalte_amarillo")
        if k < levels - 1:
            for x in (-17.3, -7.8, 2.5):
                for y in (-12.0, -4.0, 4.0, 12.0):
                    block("Luminarias", (x - .72, y - .08, z + rise - slab - .09),
                          (x + .72, y + .08, z + rise - slab), "acero_galvanizado")
                    block("Difusores", (x - .68, y - .055, z + rise - slab - .095),
                          (x + .68, y + .055, z + rise - slab - .088), "difusor_frio")

        # Escalera exterior de dos tramos. Los descansos de planta se abren hacia el estacionamiento.
        slab_at("Escalera descansos", -24.7, -20, -15, -11, z)
        barrier(-24.7, -24.52, -15, -11, z)
        barrier(-24.7, -20, -11.18, -11, z)
        if k == 0:
            barrier(-24.7, -22.35, -15, -14.82, z)
        if k == levels - 1:
            barrier(-22.35, -20.05, -15, -14.82, z)
            continue
        mid = z + rise / 2
        slab_at("Escalera descansos", -24.7, -20, -19.2, -17.52, mid)
        barrier(-24.7, -24.52, -19.2, -17.52, mid)
        barrier(-24.7, -20, -19.2, -19.02, mid)
        barrier(-20.18, -20, -19.2, -17.52, mid)
        for i in range(9):
            y = -15 - i * .28
            low = z + (i + 1) * rise / 18
            high = mid + (9 - i) * rise / 18
            block("Escalera peldaños", (-22.22, y - .28, low - .27), (-20.05, y, low))
            block("Escalera peldaños", (-24.52, y - .28, high - .27), (-22.35, y, high))
        for x, start, finish_z in ((-20.07, z, mid), (-22.29, z, mid),
                                  (-22.29, z + rise, mid), (-24.50, z + rise, mid)):
            for j in range(3):
                t = j / 2
                y = -15 - 2.52 * t
                h = start + (finish_z - start) * t
                rod("Montante escalera", (x, y, h), (x, y, h + 1.05), .023, M("acero_galvanizado"), 8)
            rod("Pasamanos escalera", (x, -15, start + 1.05), (x, -17.52, finish_z + 1.05),
                .028, M("acero_galvanizado"), 10)

    for k in range(levels - 1):
        x0, x1 = lanes[k % 2]
        z = base + k * rise
        heights = (0, rise / 14, rise * 13 / 14, rise)
        if k % 2:
            heights = heights[::-1]
        stations = [(y, z + h) for y, h in zip((-12, -9, 9, 12), heights)]
        grade_strip("Rampas", "hormigon", x0, x1, stations, -slab, 0)
        for edge in (x0 + .12, x1 - .12):
            grade_strip("Defensas rampas", "hormigon", edge - .12, edge + .12, stations, 0, 1.10)
        for i in range(len(stations) - 1):
            y0, z0 = stations[i]
            y1, z1 = stations[i + 1]
            for y in range(math.ceil(y0), math.ceil(y1)):
                a, b = (y + .15 - y0) / (y1 - y0), (y + .65 - y0) / (y1 - y0)
                grade_strip("Demarcación", "esmalte_amarillo", (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05,
                            [(y + .15, z0 + a * (z1 - z0)), (y + .65, z0 + b * (z1 - z0))], 0, .004)

    for x in (-19.7, 4.7, 19.7):
        for y in (-17.7, -12.3, 12.3, 17.7):
            block("Estructura", (x - .25, y - .25, 0), (x + .25, y + .25, base + 3 * rise))
    for x in (-24.45, -20.28):
        block("Estructura", (x - .20, -19.02, 0), (x + .20, -18.62, base + 3 * rise + 1.10))
    slab_at("Acceso", -20, 20, -21, -18, base)
    geo.prism_u("Acceso", "hormigon", T, -20, 20, [(-24, 0), (-21, 0), (-21, base)])
    block("Fachada", (-24.7, -19.2, 0), (-20, -19.02, base + 3 * rise + 1.10))
    rng = random.Random(269)
    for k in range(levels):
        z = base + k * rise
        _sign(f"NIVEL {k}", -22.35, -19.2, z + .85, 2.70, .55, bg="esmalte_azul")
        geo.decal("Suciedad", "suciedad_fachada", T, -24.65, -20.05, z, z + .55, -19.203, 4, bool(k % 2))
        if k:
            for x in (-18, -12, -6, 0, 6, 12, 18):
                w = rng.uniform(.9, 2.4)
                geo.decal("Suciedad", "suciedad_fachada", T, x - w, x + w, z - .18,
                          z + rng.uniform(.45, .85), -18.003, rng.randrange(4), rng.random() < .5)
        color = ("esmalte_amarillo", "esmalte_azul", "esmalte_rojo", "esmalte_amarillo")[k]
        for x in (-19.7, 4.7):
            for y in (-12.3, 12.3):
                block("Demarcación", (x - .253, y - .253, z + .15), (x + .253, y + .253, z + .58), color)
    _sign("ESTACIONAMIENTO", -4, -18, base + rise + .55, 12, .88, bg="esmalte_azul")
    for x in (-8.9, -6.1):
        block("Luminarias", (x - .024, -18.075, base + 2.50), (x + .024, -18.041, base + rise), "acero_galvanizado")
        block("Luminarias", (x - .065, -18.08, base + rise - .25), (x + .065, -17.92, base + rise - .20), "acero_galvanizado")
    _sign("ACCESO  /  2,10 m", -7.5, -18, base + 2.35, 4.1, .38, bg="esmalte_amarillo", fg="pintura_antracita")
    for obj in geo.build():
        if obj.name.startswith("Suciedad"):
            continue
        if obj.name.startswith(("Demarcación", "Luminarias", "Difusores")):
            obj["lod_drop"] = 1 if obj.name.startswith("Difusores") else 2
            continue
        bevel = obj.modifiers.new("Bisel", "BEVEL")
        bevel.width, bevel.segments = .008, 1
        obj["lod_flat"] = True


BUILDERS = {
    161: single_house, 162: duplex, 163: lowrise_apartments, 164: detached_garage, 165: carport,
    241: town_hall, 242: hospital, 243: private_clinic, 244: school, 245: university, 246: public_library,
    247: police_station, 248: fire_station, 249: train_station, 250: bus_terminal, 251: airport, 252: museum,
    253: theater, 254: cinema, 255: stadium, 256: sports_center, 257: natatorium, 258: shopping_mall,
    259: supermarket, 260: pharmacy, 261: bank_branch, 262: atm_kiosk, 263: post_office, 264: hotel,
    265: restaurant, 266: cafe, 267: gas_station, 268: car_workshop, 269: parking_garage,
}


def build(number):
    CUTTERS.clear()
    _STATE["geo"], _STATE["shells"] = Geo(), []
    BUILDERS[number]()
    for sh in _STATE["shells"]:
        sh.build()
    _STATE["geo"].build()
    finish()
