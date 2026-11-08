"""Lote PR-C: vialidad y pavimentos (28 IDs). Metros, Z arriba, superficie terminada en z = 0, módulos de 4 m en X.

Pavimentos con texturas 4K (asfalto Asphalt033, hormigón Concrete049) y demarcación como geometría de 3 mm
de pintura termoplástica (Concrete049 teñido), con medidas de la normativa vial habitual (sendas de 0,50 m,
líneas de 0,12–0,15 m, línea de detención de 0,40 m, flechas de 3,6 m en módulos de 4 m).
"""
import math
import random

import bpy
import bmesh

import pbr
from geo import box, cylinder, rod, ring, screw_heads, sphere
from household import CUTTERS, cutter_box, cut, finish

PAINT_H = .003
DESCRIPTIONS = {
    321: "Módulo de calzada asfaltada de 4 × 4 m y 0,30 m de paquete, asfalto 4K con desgaste.",
    322: "Carril exclusivo para colectivos de 4 × 3,50 m con líneas continuas y leyenda SOLO BUS en pintura termoplástica.",
    323: "Ciclovía bidireccional de 4 × 2,00 m en pintura verde con pictograma de bicicleta, bordes blancos y separadores de hormigón.",
    324: "Carril de giro de 4 × 3,50 m con flecha de giro a la izquierda en pintura termoplástica.",
    325: "Separador central de 4 × 1,20 m con cordones de hormigón de 0,15 m y solado de hormigón.",
    326: "Cordón cuneta de hormigón de 4 m: cordón de 0,15 × 0,15 m con canto redondeado y cuneta de 0,45 m con pendiente.",
    327: "Vereda de 4 × 2,50 m con baldosas de hormigón de 0,40 m colocadas una a una, con juntas y leves desniveles.",
    328: "Rampa de cordón de 1,50 m de ancho con pendiente 8 %, alas laterales y franja táctil de alerta amarilla.",
    329: "Cruce peatonal pintado de 4 × 4 m: bandas de 0,50 m × 3 m separadas 0,50 m sobre asfalto.",
    330: "Línea de detención de 0,40 m × 3,50 m pintada sobre módulo de asfalto de 4 × 2 m.",
    331: "Flecha direccional recta de 3,60 m pintada sobre módulo de asfalto de 4 × 3,50 m.",
    332: "Línea discontinua de carril (tramo de 3 m × 0,12 m) sobre módulo de asfalto de 4 × 3,50 m.",
    333: "Tacha reflectante bidireccional de 10 × 10 × 2 cm con catadióptricos blancos y rojos.",
    334: "Delineador vertical flexible de 1,00 m con bandas naranjas retrorreflectivas y base atornillada.",
    335: "Cono de tránsito de 0,75 m de polietileno naranja con dos bandas blancas y base de caucho de 0,38 m.",
    336: "Barril de contención vial de 0,55 × 1,00 m, naranja con bandas blancas y base lastrable.",
    337: "Guardarraíl metálico de doble onda de 4 m con postes C cada 2 m, separadores y bulones, galvanizado.",
    339: "Bolardo retráctil de acero de 0,27 m de diámetro y 0,80 m de altura, con banda reflectiva y anillo LED.",
    235: "Loma reductora de velocidad de asfalto de 4 × 3,70 m y 0,10 m de alto, con perfil sinusoidal.",
    236: "Senda peatonal elevada de 4 × 4 m: meseta de 0,10 m con rampas y bandas peatonales.",
    240: "Badén de hormigón de 4 × 2 m con sección en V de 0,08 m de profundidad y juntas.",
    384: "Rejilla pluvial urbana de hierro fundido de 0,60 × 0,40 m con marco, a nivel de calzada.",
    385: "Boca de tormenta de hormigón en cordón: abertura de 1,00 × 0,15 m, rejilla de fundición y tapa de inspección.",
    386: "Boca de inspección de servicios con tapa redonda de fundición de 0,60 m y marco cuadrado.",
    387: "Toma de agua para bomberos de pared: doble boca de bronce con tapas encadenadas en gabinete rojo.",
    389: "Válvula de red de agua: caja con tapa de fundición de 0,20 × 0,20 m sobre losa de hormigón.",
    399: "Reductor de velocidad modular de caucho de 4 m: ocho módulos negros y amarillos atornillados.",
    400: "Isleta de refugio peatonal de 4 × 2 m con cordones, solado de hormigón y dos bolardos.",
}


# --------------------------------------------------------------------------- utilidades

def prism(name, profile, length, mat, bevel=.004, axis="x", origin=(0, 0, 0)):
    """Extrusión de un perfil (lista de (u, z)) a lo largo de X (u = Y) o de Y (u = X)."""
    bm = bmesh.new()
    half = length / 2
    front, back = [], []
    for u, z in profile:
        p0 = (-half, u, z) if axis == "x" else (u, -half, z)
        p1 = (half, u, z) if axis == "x" else (u, half, z)
        front.append(bm.verts.new(p0))
        back.append(bm.verts.new(p1))
    n = len(profile)
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = origin
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Bisel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 2, "ANGLE"
    return obj


def paint(name, polygon, mat, z=0.0):
    """Demarcación: polígono (x, y) extruido 3 mm sobre la superficie."""
    bm = bmesh.new()
    verts = [bm.verts.new((x, y, z)) for x, y in polygon]
    face = bm.faces.new(verts)
    if face.normal.z < 0:
        face.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += PAINT_H
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("Bisel", "BEVEL")
    mod.width, mod.segments, mod.limit_method = .001, 1, "ANGLE"
    return obj


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def paint_text(body, location, size, mat, rotation=0.0, stretch=1.0, font_path="C:/Windows/Fonts/arialbd.ttf"):
    """Leyenda pintada: texto convertido en malla y extruido; stretch alarga en Y (leyendas viales elongadas)."""
    curve = bpy.data.curves.new("Leyenda", "FONT")
    curve.body, curve.size = body, size
    curve.font = bpy.data.fonts.load(font_path, check_existing=True)
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.extrude = PAINT_H / 2
    obj = bpy.data.objects.new("Leyenda pintada", curve)
    bpy.context.collection.objects.link(obj)
    obj.location = (location[0], location[1], location[2] + PAINT_H / 2)
    obj.rotation_euler = (0, 0, rotation)
    obj.scale = (1, stretch, 1)
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.object
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def asphalt(w, d, x=0.0, y=0.0):
    return box("Calzada de asfalto", (x, y, -.15), (w, d, .30), pbr.get("asfalto"), .01)


def arrow(length, shaft=.20, head=.60, head_len=1.2, turn=0.0):
    """Polígono de flecha a lo largo de +Y centrada en el origen; turn > 0 dobla la punta a la izquierda."""
    y0, y1 = -length / 2, length / 2 - head_len
    if not turn:
        return [(-shaft / 2, y0), (shaft / 2, y0), (shaft / 2, y1), (head / 2, y1), (0, length / 2), (-head / 2, y1), (-shaft / 2, y1)]
    # Flecha de giro: fuste recto y curva de 90° a la izquierda con punta.
    pts_r, pts_l = [], []
    r_in, r_out = .5, .5 + shaft
    for k in range(13):
        a = math.radians(k * 90 / 12)
        pts_r.append((-r_in + r_out * math.cos(a) - shaft + .0, y1 - .9 + r_out * math.sin(a)))
        pts_l.append((-r_in + r_in * math.cos(a) - shaft + .0, y1 - .9 + r_in * math.sin(a)))
    tip_y = y1 - .9 + (r_in + r_out) / 2
    out = [(-shaft / 2, y0), (shaft / 2, y0), (shaft / 2, y1 - .9)]
    out += [(x + shaft / 2 + r_in, y) for x, y in pts_r]
    out += [(-1.25, tip_y + head / 2 - shaft / 2 + .0), (-1.25 - .9, tip_y), (-1.25, tip_y - head / 2 + shaft / 2 - .0)]
    out += [(x + shaft / 2 + r_in, y) for x, y in reversed(pts_l)]
    out += [(-shaft / 2, y1 - .9)]
    return out


def tactile(x0, y0, w, d, z, mat):
    """Franja táctil de alerta: placa con domos de 25 mm cada 60 mm."""
    box("Placa táctil", (x0 + w / 2, y0 + d / 2, z + .002), (w, d, .004), mat, .001)
    nx, ny = int(w / .06), int(d / .06)
    for i in range(nx):
        for j in range(ny):
            cylinder("Domo táctil", (x0 + .03 + i * .06, y0 + .03 + j * .06, z + .0065), .0125, .005, mat, 12, bevel=.002, top_radius=.009)


# --------------------------------------------------------------------------- piezas

def calzada():
    asphalt(4, 4)


def bus_lane():
    white = pbr.get("pintura_vial")
    asphalt(4, 3.5)
    for y in (-1.6, 1.6):
        paint("Línea continua", rect(-2, y - .075, 2, y + .075), white)
    paint_text("SOLO", (-.9, 0, 0), .55, white, rotation=math.pi / 2, stretch=2.2)
    paint_text("BUS", (.9, 0, 0), .55, white, rotation=math.pi / 2, stretch=2.2)


def bike_lane():
    green, white, concrete = pbr.get("pintura_vial_verde"), pbr.get("pintura_vial"), pbr.get("hormigon")
    asphalt(4, 2.6)
    paint("Superficie de ciclovía", rect(-2, -1.0, 2, 1.0), green)
    for y in (-1.0, 1.0):
        paint("Borde blanco", rect(-2, y - .05, 2, y + .05), white, z=PAINT_H)
    for x in (-1.6, .2):
        paint("Eje discontinuo", rect(x, -.05, x + 1.0, .05), white, z=PAINT_H)
    paint_text("\U0001F6B2", (1.3, -.45, PAINT_H), .8, white, font_path="C:/Windows/Fonts/seguisym.ttf")
    for x in (-1.5, 0, 1.5):
        box("Separador de hormigón", (x, -1.18, .06), (.8, .18, .12), concrete, .02)


def turn_lane():
    white = pbr.get("pintura_vial")
    asphalt(4, 3.5)
    rot = lambda pts: [(y, -x) for x, y in pts]  # la flecha se dibuja a lo largo de +Y y se gira al eje del carril (X)
    paint("Fuste de flecha", rot(rect(-.1, -1.8, .1, .25)), white)
    cx, cy, r0, r1 = -.4, .25, .3, .5
    band = [(cx + r1 * math.cos(math.radians(a)), cy + r1 * math.sin(math.radians(a))) for a in range(0, 91, 6)]
    band += [(cx + r0 * math.cos(math.radians(a)), cy + r0 * math.sin(math.radians(a))) for a in range(90, -1, -6)]
    paint("Curva de flecha", rot(band), white, z=.0002)
    paint("Punta de flecha", rot([(-.4, .45), (-.4, 1.05), (-1.3, .75)]), white, z=.0004)
    paint("Línea de carril", rect(-2, -1.76, 2, -1.64), white)


def curb_profile():
    # Cordón de 0,15 × 0,15 con canto superior redondeado de 2 cm.
    pts = [(0, -.25), (.15, -.25), (.15, .13)]
    for k in range(1, 6):
        a = math.radians(k * 90 / 5)
        pts.append((.13 + .02 * math.cos(a), .13 + .02 * math.sin(a)))
    pts.append((0, .15))
    return pts


def median():
    concrete, paving = pbr.get("hormigon"), pbr.get("hormigon_vereda")
    for side in (-1, 1):
        prof = [(side * (.60 - u), z) for u, z in curb_profile()]
        if side > 0:
            prof = list(reversed(prof))
        prism("Cordón de hormigón", prof, 4, concrete, .004)
    box("Relleno del separador", (0, 0, -.06), (4, .90, .38), concrete, .002)
    box("Solado del separador", (0, 0, .135), (4, .90, .03), paving, .004)


def curb_gutter():
    concrete = pbr.get("hormigon")
    prism("Cordón", [(-u, z) for u, z in curb_profile()][::-1], 4, concrete, .004)
    prism("Cuneta", [(0, -.15), (0, 0), (.45, -.02), (.45, -.15)][::-1], 4, concrete, .004)
    for x in (-2, 0):
        box("Junta de dilatación", (x + 1, .22, -.0005), (.008, .44, .002), pbr.get("caucho"), .0005)


def sidewalk():
    tile, mortar = pbr.get("hormigon_vereda"), pbr.get("hormigon")
    rng = random.Random(327)
    box("Contrapiso", (0, 0, -.06), (4, 2.5, .10), mortar, .004)
    size, joint = .40, .004
    nx, ny = 10, 6
    for i in range(nx):
        for j in range(ny):
            x = -2 + size / 2 + i * size
            y = -1.25 + size / 2 + j * size + .05
            dz = rng.uniform(-.0015, .0015)
            t = box("Baldosa de hormigón", (x, y, -.0125 + dz), (size - joint, size - joint, .025), tile, .003)
            t.rotation_euler = (rng.uniform(-.002, .002), rng.uniform(-.002, .002), 0)


def curb_ramp():
    concrete, yellow = pbr.get("hormigon_vereda"), pbr.get("pintura_vial_amarilla")
    w, run, rise = 1.50, 1.90, .15
    v = [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, run, rise), (-w / 2, run, rise), (-w / 2, 0, -.10), (w / 2, 0, -.10), (w / 2, run, -.10), (-w / 2, run, -.10)]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    mesh = bpy.data.meshes.new("Rampa")
    mesh.from_pydata(v, [], faces)
    obj = bpy.data.objects.new("Rampa de hormigón", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(concrete)
    mod = obj.modifiers.new("Bisel", "BEVEL")
    mod.width, mod.segments, mod.limit_method = .006, 2, "ANGLE"
    for side in (-1, 1):  # alas laterales en cuña
        x0 = side * w / 2
        wv = [(x0, 0, 0), (x0 + side * .6, 0, rise), (x0 + side * .6, run, rise), (x0, run, rise), (x0, 0, -.1), (x0 + side * .6, 0, -.1), (x0 + side * .6, run, -.1), (x0, run, -.1)]
        m = bpy.data.meshes.new("Ala")
        m.from_pydata(wv, [], faces if side > 0 else [tuple(reversed(f)) for f in faces])
        o = bpy.data.objects.new("Ala de rampa", m)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(concrete)
        mo = o.modifiers.new("Bisel", "BEVEL")
        mo.width, mo.segments, mo.limit_method = .006, 2, "ANGLE"
    # Franja táctil al pie de la rampa, apoyada sobre la pendiente.
    before = set(bpy.context.scene.objects)
    tactile(-.6, .05, 1.2, .42, 0, yellow)
    slope = math.atan2(rise, run)
    from mathutils import Matrix
    turn = Matrix.Rotation(slope, 4, "X")
    for o in set(bpy.context.scene.objects) - before:
        o.matrix_world = turn @ o.matrix_world


def crosswalk(elevated=False):
    white = pbr.get("pintura_vial")
    if elevated:
        concrete = pbr.get("asfalto")
        top = .10
        box("Meseta", (0, 0, top / 2 - .15), (4, 3.0, .30 + top), concrete, .01)
        for side in (-1, 1):
            prism("Rampa de acceso", [(side * 1.5, -.15), (side * 1.5, top), (side * 2.0, 0), (side * 2.0, -.15)] if side < 0 else
                  [(side * 1.5, -.15), (side * 2.0, -.15), (side * 2.0, 0), (side * 1.5, top)], 4, concrete, .006)
        z = top
        for y in (-1.95, 1.95):
            paint("Triángulo de rampa", [(-1.5, y - .15), (-1.2, y), (-1.5, y + .15)], white, z=0)
    else:
        asphalt(4, 4)
        z = 0.0
    for x in (-1.75, -.75, .25, 1.25):
        paint("Banda peatonal", rect(x, -1.5, x + .5, 1.5), white, z=z)


def stop_line():
    asphalt(4, 2)
    paint("Línea de detención", rect(-1.75, -.2, 1.75, .2), pbr.get("pintura_vial"))


def direction_arrow():
    asphalt(4, 3.5)
    paint("Flecha recta", [(y, -x) for x, y in arrow(3.6)], pbr.get("pintura_vial"))


def dashed_line():
    asphalt(4, 3.5)
    paint("Línea discontinua", rect(-1.5, -.06, 1.5, .06), pbr.get("pintura_vial"))


def road_stud():
    body, glass_w, glass_r = pbr.get("plastico_blanco"), pbr.get("vidrio"), pbr.get("esmalte_rojo")
    prism("Cuerpo de tacha", [(-.05, 0), (.05, 0), (.035, .02), (-.035, .02)], .10, body, .002)
    for side, mat in ((-1, glass_w), (1, glass_r)):
        r = box("Catadióptrico", (0, side * .043, .009), (.07, .004, .012), mat, .0008)
        r.rotation_euler = (side * math.radians(-50), 0, 0)


def delineator():
    white, band, rubber = pbr.get("plastico_blanco"), pbr.get("plastico_naranja"), pbr.get("caucho")
    cylinder("Base atornillada", (0, 0, .015), .11, .03, rubber, 32, bevel=.006)
    screw_heads("Tornillo de anclaje", [(math.cos(a) * .08, math.sin(a) * .08, .03) for a in (0, math.pi * 2 / 3, math.pi * 4 / 3)], "z", pbr.get("acero_galvanizado"), radius=.008)
    cylinder("Poste flexible", (0, 0, .53), .04, .96, white, 32, bevel=.004)
    for z in (.78, .90):
        cylinder("Banda retrorreflectiva", (0, 0, z), .0405, .07, band, 32, bevel=.001)
    cylinder("Tapa", (0, 0, 1.012), .04, .01, white, 32, bevel=.004)


def cone():
    orange, white, rubber = pbr.get("plastico_naranja"), pbr.get("pintura_vial"), pbr.get("caucho")
    box("Base de caucho", (0, 0, .02), (.38, .38, .04), rubber, .015)
    cylinder("Cono", (0, 0, .395), .14, .71, orange, 48, top_radius=.03, bevel=.004)
    for z, h in ((.48, .15), (.66, .10)):
        r0 = .14 - (z - .04) / .71 * .11
        cylinder("Banda blanca", (0, 0, z), r0 + .002, h, white, 48, top_radius=r0 + .002 - h / .71 * .11, bevel=0)


def barrel():
    orange, white, rubber = pbr.get("plastico_naranja"), pbr.get("pintura_vial"), pbr.get("caucho")
    cylinder("Base lastrable", (0, 0, .05), .34, .10, rubber, 48, bevel=.01)
    cylinder("Barril", (0, 0, .55), .275, .90, orange, 48, top_radius=.25, bevel=.01)
    for z in (.42, .74):
        r0 = .275 - (z - .1) / .9 * .025
        cylinder("Banda blanca", (0, 0, z), r0 + .003, .13, white, 48, bevel=.001)
    cylinder("Asa superior", (0, 0, 1.02), .07, .04, orange, 24, bevel=.01)


def guardrail():
    galv = pbr.get("acero_galvanizado")
    # Perfil de doble onda (W) de 0,31 m, chapa de 3 mm.
    prof_out, prof_in = [], []
    for k in range(33):
        t = k / 32
        z = .55 + t * .31
        u = -.04 * (1 - math.cos(4 * math.pi * t)) / 2 - .03  # dos ondas
        prof_out.append((u - .0015, z))
        prof_in.append((u + .0015, z))
    prism("Baranda de doble onda", prof_out + list(reversed(prof_in)), 4, galv, 0)
    for x in (-1.5, .5):
        box("Poste C", (x, .12, .375), (.10, .05, .75 + .0), galv, .002)
        box("Separador", (x, .03, .70), (.06, .14, .20), galv, .002)
        screw_heads("Bulón de baranda", [(x, -.072, .70)], "y", galv, radius=.011)
    for x in (-1.98, 1.98):
        screw_heads("Bulón de empalme", [(x, -.072, z) for z in (.62, .78)], "y", galv, radius=.009)


def bollard_retractable():
    steel, dark, led = pbr.get("acero_cepillado"), pbr.get("pintura_antracita"), pbr.get("difusor")
    box("Placa de base", (0, 0, .004), (.50, .50, .008), steel, .003)
    cylinder("Anillo de guía", (0, 0, .012), .16, .012, steel, 48, bevel=.003)
    cylinder("Cilindro retráctil", (0, 0, .41), .135, .80, dark, 64, bevel=.004)
    cylinder("Banda reflectiva", (0, 0, .70), .1355, .08, pbr.get("pintura_vial_amarilla"), 64, bevel=.001)
    cylinder("Tapa de acero", (0, 0, .815), .135, .012, steel, 64, bevel=.004)
    ring("Anillo LED", (0, 0, .822), .11, .006, led, 48)
    screw_heads("Bulón de placa", [(x, y, .008) for x in (-.21, .21) for y in (-.21, .21)], "z", steel, radius=.012)


def speed_hump():
    asphalt_m = pbr.get("asfalto")
    prof = [(-1.85, 0)]
    for k in range(1, 20):
        t = k / 20
        prof.append((-1.85 + 3.7 * t, .10 * math.sin(math.pi * t) ** 1.2))
    prof += [(1.85, 0), (1.85, -.05), (-1.85, -.05)]
    prism("Loma de asfalto", prof, 4, asphalt_m, 0)
    box("Base de calzada", (0, 0, -.175), (4, 3.7, .25), asphalt_m, .006)


def dip():
    concrete = pbr.get("hormigon")
    prism("Badén de hormigón", [(-1.0, 0), (0, -.08), (1.0, 0), (1.0, -.25), (-1.0, -.25)][::-1], 4, concrete, .004, axis="x")
    for x in (-1, 0, 1):
        box("Junta", (x, 0, -.04), (.008, 2.0, .002), pbr.get("caucho"), .0005)


def grate(w=.60, d=.40, z=0.0, frame=True):
    iron = pbr.get("fundicion")
    if frame:
        for y in (-d / 2 - .02, d / 2 + .02):
            box("Marco de fundición", (0, y, z - .03), (w + .08, .04, .06), iron, .003)
        for x in (-w / 2 - .02, w / 2 + .02):
            box("Marco de fundición", (x, 0, z - .03), (.04, d, .06), iron, .003)
    for i in range(int(w / .04)):
        x = -w / 2 + .02 + i * .04
        box("Barra de rejilla", (x, 0, z - .025), (.022, d - .01, .05), iron, .003)
    for y in (-d / 4, d / 4):
        box("Travesaño", (0, y, z - .035), (w - .01, .02, .03), iron, .002)
    box("Fondo de cámara", (0, 0, z - .45), (w, d, .02), pbr.get("hormigon"), .002)


def gutter_grate():
    """Rejilla en su vano: la calzada tiene el hueco del marco y debajo hay una cámara de hormigón (revisión humana, paso 30)."""
    w, d = .60, .40
    road = asphalt(1.2, 1.0)
    cut(road, cutter_box((0, 0, -.15), (w + .08, d + .08, .50)))
    concrete = pbr.get("hormigon")
    for y in (-d / 2 - .02, d / 2 + .02):
        box("Pared de cámara", (0, y, -.26), (w + .08, .04, .40), concrete, .002)
    for x in (-w / 2 - .02, w / 2 + .02):
        box("Pared de cámara", (x, 0, -.26), (.04, d, .40), concrete, .002)
    grate(w, d)


def storm_drain():
    """Boca de tormenta vista desde la calle: cordón con abertura, losa de vereda, cuneta y rejilla (la cámara queda enterrada)."""
    concrete, iron = pbr.get("hormigon"), pbr.get("fundicion")
    for x in (-.75, .75):  # cordón a ambos lados de la abertura de 1,00 m
        prism("Cordón", [(-u, z) for u, z in curb_profile()][::-1], .5, concrete, .004, origin=(x, 0, 0))
    box("Dintel de la abertura", (0, -.075, .135), (1.0, .15, .03), concrete, .004)
    # Garganta abierta: el agua entra por la abertura del cordón a una cámara hueca bajo la vereda (revisión humana, paso 30).
    box("Umbral de la garganta", (0, -.075, -.20), (1.0, .15, .40), concrete, .002)
    box("Fondo de cámara", (0, -.60, -.41), (1.20, .90, .02), concrete, .002)
    box("Pared trasera de cámara", (0, -1.0, -.185), (1.20, .10, .43), concrete, .002)
    for s in (-1, 1):
        box("Pared lateral de cámara", (s * .55, -.55, -.185), (.10, .80, .43), concrete, .002)
        box("Relleno bajo la vereda", (s * .80, -.60, -.11), (.40, .90, .28), concrete, .002)
    box("Losa de vereda sobre la cámara", (0, -.60, .09), (2.0, .90, .12), concrete, .006)
    box("Tapa de inspección", (0, -.60, .153), (.6, .6, .008), iron, .002)
    # Cuneta con el vano de la rejilla y su pozo; la rejilla queda 2 mm por debajo del borde (sin caras coplanares).
    gutter = box("Cuneta", (0, .225, -.05), (2.0, .45, .10), concrete, .004)
    cut(gutter, cutter_box((0, .225, -.05), (.92, .37, .30)))
    for y in (.0375, .4125):
        box("Pared del pozo", (0, y, -.20), (1.0, .045, .20), concrete, .002)
    for x in (-.4825, .4825):
        box("Pared del pozo", (x, .225, -.20), (.045, .33, .20), concrete, .002)
    box("Fondo del pozo", (0, .225, -.31), (1.0, .42, .02), concrete, .002)
    for y in (.055, .395):
        box("Marco de rejilla", (0, y, -.022), (.92, .03, .036), iron, .002)
    for x in (-.445, .445):
        box("Marco de rejilla", (x, .225, -.022), (.03, .31, .036), iron, .002)
    for i in range(21):
        box("Barra de rejilla", (-.40 + i * .04, .225, -.016), (.022, .31, .024), iron, .002)


def manhole():
    iron, concrete = pbr.get("fundicion"), pbr.get("hormigon")
    box("Marco cuadrado", (0, 0, -.04), (.80, .80, .08), iron, .004)
    cylinder("Tapa redonda", (0, 0, -.006), .30, .012, iron, 96, bevel=.003)
    for r in (.08, .16, .24):
        ring("Nervio de tapa", (0, 0, .0005), r, .006, iron, 64)
    for k in range(8):
        a = k * math.pi / 4
        box("Nervio radial", (math.cos(a) * .16, math.sin(a) * .16, .0005), (.16, .012, .008), iron, .002).rotation_euler = (0, 0, a)
    box("Losa de asiento", (0, 0, -.13), (1.1, 1.1, .10), concrete, .006)
    screw_heads("Ojo de izado", [(.22, 0, .0)], "z", iron, radius=.012)


def fire_inlet():
    red, brass, steel = pbr.get("esmalte_rojo"), pbr.get("bronce"), pbr.get("acero_cepillado")
    box("Gabinete", (0, .04, .70), (.60, .08, .40), red, .006)
    for z in (.495, .905):
        box("Marco", (0, -.002, z), (.62, .006, .012), steel, .002)
    for x in (-.305, .305):
        box("Marco", (x, -.002, .70), (.012, .006, .42), steel, .002)
    for x in (-.14, .14):
        cylinder("Boca de bronce", (x, -.05, .70), .045, .10, brass, 48, rotation=(math.pi / 2, 0, 0), bevel=.004)
        cylinder("Tapa con cadena", (x, -.105, .70), .052, .02, brass, 48, rotation=(math.pi / 2, 0, 0), bevel=.004)
        cylinder("Aro de acople", (x, -.085, .70), .056, .012, brass, 48, rotation=(math.pi / 2, 0, 0), bevel=.003)
    paint_text("BOMBEROS", (0, -.003, .86), .045, pbr.get("pintura_vial")).rotation_euler = (math.pi / 2, 0, 0)


def valve_box():
    iron, concrete = pbr.get("fundicion"), pbr.get("hormigon")
    box("Losa de hormigón", (0, 0, -.05), (.50, .50, .10), concrete, .006)
    box("Marco", (0, 0, -.01), (.24, .24, .02), iron, .003)
    box("Tapa de válvula", (0, 0, -.001), (.20, .20, .012), iron, .002)
    paint_text("AGUA", (0, 0, .004), .05, iron)


def modular_bump():
    rubber, yellow = pbr.get("caucho"), pbr.get("pintura_vial_amarilla")
    for k in range(8):
        x = -1.75 + k * .5
        prism("Módulo de reductor", [(-.25, 0), (-.2, .04), (.2, .04), (.25, 0)], .48, rubber if k % 2 == 0 else yellow, .004, axis="y", origin=(x, 0, 0))
        screw_heads("Tirafondo", [(x + dx, dy, .041) for dx in (-.1, .1) for dy in (-.12, .12)], "z", pbr.get("acero_galvanizado"), radius=.009)


def refuge():
    concrete, paving = pbr.get("hormigon"), pbr.get("hormigon_vereda")
    for side in (-1, 1):
        prof = [(side * (1.0 - u), z) for u, z in curb_profile()]
        if side > 0:
            prof = list(reversed(prof))
        prism("Cordón", prof, 4, concrete, .004)
    box("Solado", (0, 0, .135), (4, 1.70, .03), paving, .004)
    box("Relleno", (0, 0, -.06), (4, 1.70, .38), concrete, .002)
    steel = pbr.get("pintura_antracita")
    for x in (-1.6, 1.6):
        cylinder("Bolardo", (x, 0, .15 + .45), .07, .90, steel, 48, bevel=.006)
        sphere("Remate de bolardo", (x, 0, 1.05), .07, steel)
        cylinder("Banda reflectiva", (x, 0, .95), .071, .05, pbr.get("pintura_vial"), 48, bevel=.001)


BUILDERS = {321: calzada, 322: bus_lane, 323: bike_lane, 324: turn_lane, 325: median, 326: curb_gutter, 327: sidewalk,
            328: curb_ramp, 329: crosswalk, 330: stop_line, 331: direction_arrow, 332: dashed_line, 333: road_stud,
            334: delineator, 335: cone, 336: barrel, 337: guardrail, 339: bollard_retractable, 235: speed_hump,
            236: lambda: crosswalk(elevated=True), 240: dip, 384: gutter_grate, 385: storm_drain, 386: manhole,
            387: fire_inlet, 389: valve_box, 399: modular_bump, 400: refuge}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
    for obj in [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.data.polygons]:
        bpy.data.objects.remove(obj)
