"""Lote PR-H1: barrio, cercos, servicios domiciliarios, techos y plantas (22 IDs). Paso 24.

Metros, Z arriba, frente hacia −Y, apoyado en z = 0. Reutiliza las primitivas de household.py, furniture.py,
building.py y building_services.py. Agrega:
- sweep(): barrido de una sección cerrada por una polilínea con ingletes reales (caños rectangulares, canaletas).
- extrude_y(): contorno en el plano XZ con espesor (tablas con punta, revoques recortados).
- leaf_cloud(): hojas como cuadriláteros sueltos con UV del atlas (LeafSet de ambientCG, recorte alfa); el LOD
  de follaje (pbr._thin_foliage) conserva una fracción de hojas en vez de decimar.
- branches(): ramas como troncos de cono encadenados, con corteza.
Las plantas son procedurales porque Poly Haven no tiene un arbusto ornamental ni un cerco podado (paso 15).
"""
import math
import random

import bpy
import bmesh
from mathutils import Vector, Matrix

import pbr
from geo import box, cylinder, rod, tube_path, sphere, ring
from household import AXES, CUTTERS, _mesh_obj, lathe, loft, prism_x, poly, cutter_box, cutter, cut, merge, finish, handle_bar, slots
from furniture import text_mesh, frame_rect, square_tube
import building_services

M = pbr.get

DESCRIPTIONS = {
    166: "Portón corredizo de herrería de 3,60 × 1,80 m con barrotes, riel en V, ruedas, guía superior de rodillos, cremallera y motor.",
    167: "Portón levadizo de garaje de 2,40 × 2,10 m de chapa prepintada nervada, marco, manija con cerradura, brazos y resortes.",
    168: "Cerco de madera de 2,40 × 1,80 m con postes con capuchón, dos largueros y tablas con punta clavadas.",
    170: "Muro perimetral de ladrillo visto de 3,00 × 2,00 m con pilares, zócalo de hormigón y coronamiento con goterón.",
    171: "Pared medianera de 4,00 × 5,00 m de ladrillo común con encadenados de hormigón y la huella revocada de una casa demolida.",
    172: "Pilar de luz domiciliario con gabinete de medidor, tablero de corte, caño de bajada con pipeta, acometida y caja de puesta a tierra.",
    173: "Medidor de gas domiciliario de membrana con regulador, llave de paso y cañería epoxi amarilla en nicho con puerta ventilada.",
    174: "Buzón postal individual de chapa sobre poste, con boca con tapa, puerta con cerradura, portadiarios y número.",
    178: "Luminaria LED vial residencial de 60 W con cuerpo de aluminio inyectado, óptica de lentes, brazo de 1,20 m y abrazaderas para poste.",
    180: "Tramo de 8 m de cable aéreo de fibra óptica en ocho con mensajero, catenaria, retenciones preformadas y reserva en cruz.",
    181: "Caja de distribución de fibra óptica (NAP) de exterior con tapa abisagrada, trabas, prensacables y acometidas.",
    184: "Antena de televisión UHF tipo Yagi con directores, reflector, dipolo, mástil de 2 m, base trípode y cable coaxial.",
    185: "Antena satelital offset de 0,60 m con brazo, LNB, montura de elevación, soporte de pared y cable coaxial.",
    186: "Tanque de agua tricapa de 1000 L sobre torre de perfiles de 2 m con arriostramiento, plataforma, flotante y bajada con llave.",
    187: "Techo de chapa sinusoidal galvanizada de 3,00 × 2,50 m al 10 % sobre clavaderas y tirantes de madera, con tornillos y arandelas.",
    188: "Techo de tejas coloniales de 2,00 × 2,00 m a 27° con canales y cobijas de terracota sobre entablonado y cabios.",
    190: "Bajada pluvial de chapa prepintada de 100 × 70 mm con embudo de canaleta, cuello de cisne, grampas y zapata.",
    191: "Reja perimetral de 2,50 m de barrotes con lanzas, planchuelas y aros sobre murete revocado con coronamiento.",
    192: "Cantero de vereda de 1,60 × 0,60 m con cordón de ladrillo, tierra y plantas florales fotoescaneadas.",
    194: "Cazuela para árbol de 1,00 × 1,00 m con cordón de hormigón, rejilla de fundición radial y tierra, en paño de vereda.",
    195: "Arbusto ornamental (pitosporo) de 1,20 m de diámetro con ramas leñosas y unas 9000 hojas, sobre tierra.",
    196: "Cerco vivo de ligustrina podado de 2,00 × 0,60 × 1,50 m con tallos visibles en la base, sobre tierra.",
}


# --------------------------------------------------------------------------- utilidades

def sweep(name, path, section, mat, up=(0, 0, 1), caps=True):
    """Barre una sección cerrada (a, b) por la polilínea path. La sección se orienta con (lado, arriba) y se
    transporta en paralelo; en cada vértice del recorrido se corta a inglete sobre el plano bisector."""
    P = [Vector(p) for p in path]
    T = [(b - a).normalized() for a, b in zip(P, P[1:])]
    upv = Vector(up)
    if abs(T[0].dot(upv)) > .99:
        upv = Vector((0, 1, 0)) if abs(T[0].y) < .9 else Vector((1, 0, 0))
    side = T[0].cross(upv).normalized()
    upv = side.cross(T[0]).normalized()
    frames = []
    for i, t in enumerate(T):
        if i:
            q = T[i - 1].rotation_difference(t)
            side, upv = q @ side, q @ upv
        frames.append((side, upv))
    bm = bmesh.new()
    loops = []
    for i, p in enumerate(P):
        if i == 0 or i == len(P) - 1:
            s, u = frames[0 if i == 0 else -1]
            pts = [p + s * a + u * b for a, b in section]
        else:
            tin, tout = T[i - 1], T[i]
            nb = (tin + tout).normalized()
            s, u = frames[i - 1]
            pts = []
            for a, b in section:
                o = s * a + u * b
                pts.append(p + o + tin * (-o.dot(nb) / tin.dot(nb)))
        loops.append([bm.verts.new(v) for v in pts])
    n = len(section)
    for la, lb in zip(loops, loops[1:]):
        for k in range(n):
            bm.faces.new((la[k], la[(k + 1) % n], lb[(k + 1) % n], lb[k]))
    if caps:
        bm.faces.new(list(reversed(loops[0])))
        bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_obj(name, bm, mat)


def rect_section(w, h, r=0.0, n=3):
    """Sección rectangular centrada (w en el eje lateral, h en el vertical) con esquinas redondeadas de radio r."""
    if r <= 0:
        return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    pts = []
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for k in range(n + 1):
            t = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts


def extrude_y(name, outline, y0, y1, mat, bevel=.002):
    """Contorno (x, z) en sentido antihorario visto desde −Y, con espesor entre y0 e y1."""
    n = len(outline)
    verts = [(x, y0, z) for x, z in outline] + [(x, y1, z) for x, z in outline]
    faces = [list(range(n)), [n + i for i in reversed(range(n))]]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return poly(name, verts, faces, mat, bevel=bevel)


def angle_bar(name, x, y, z0, z1, a, t, mat, turn=0.0):
    """Perfil L vertical de alas a × a y espesor t; el vértice del ángulo en (x, y), alas hacia +X y +Y girado turn."""
    obj = prism_x(name, [(0, 0), (a, 0), (a, t), (t, t), (t, a), (0, a)], z1 - z0, mat, x=0, bevel=.0015)
    for v in obj.data.vertices:
        v.co = Vector((v.co.y, v.co.z, v.co.x + (z1 - z0) / 2))  # alas en X/Y, largo en Z
    obj.data.update()
    obj.rotation_euler = (0, 0, turn)
    obj.location = (x, y, z0)
    return obj


def moved(fn, offset, rotation_z=0.0, scale=1.0, rotation=None):
    """Construye un sub-objeto con otra función del catálogo y lo traslada/gira como un bloque (cortadores incluidos)."""
    before = set(bpy.data.objects)
    fn()
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    rot = rotation if rotation is not None else Matrix.Rotation(rotation_z, 4, "Z")
    for o in new:
        if o.parent is None:
            o.matrix_world = Matrix.Translation(offset) @ rot @ Matrix.Scale(scale, 4) @ o.matrix_world
    return new


def torus(name, center, radius, tube, mat, axis="+z", segments=48, sides=10):
    """Aro torneado (toro). Evita ring(), cuyo suavizado de esquinas multiplica los vértices de un aro."""
    prof = [(radius + tube * math.cos(t), tube * math.sin(t)) for t in (k / sides * math.tau for k in range(sides))]
    return lathe(name, prof, mat, center, axis, segments, closed=True)


def leaf_cloud(name, leaves, rects, mat):
    """Hojas sueltas: leaves = [(base, dirección, normal, largo, índice de rect)]. Cada hoja es un cuadrilátero con
    el pecíolo en base, orientado según dirección y mirando a normal, con la UV de su recorte del atlas."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for base, d, nrm, length, index in leaves:
        u0, v0, u1, v1 = rects[index]
        d = d.normalized()
        side = d.cross(nrm)
        if side.length < 1e-6:
            continue
        side.normalize()
        w = length * (u1 - u0) / (v1 - v0) / 2
        corners = (base - side * w, base + side * w, base + d * length + side * w, base + d * length - side * w)
        face = bm.faces.new([bm.verts.new(c) for c in corners])
        for loop, coord in zip(face.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
            loop[uv].uv = coord
    obj = _mesh_obj(name, bm, mat)
    obj["keep_uv"] = True
    obj["foliage"] = True
    return obj


def branches(name, segments, mat, sides=6):
    """Ramas: segments = [(p0, p1, r0, r1)], troncos de cono abiertos que se solapan en las uniones."""
    bm = bmesh.new()
    for p0, p1, r0, r1 in segments:
        p0, p1 = Vector(p0), Vector(p1)
        axis = (p1 - p0).normalized()
        ref = Vector((0, 0, 1)) if abs(axis.z) < .9 else Vector((1, 0, 0))
        s = axis.cross(ref).normalized()
        u = s.cross(axis)
        rings = []
        for p, r in ((p0 - axis * r0 * .5, r0), (p1, r1)):
            rings.append([bm.verts.new(p + (s * math.cos(t) + u * math.sin(t)) * r) for t in (k / sides * math.tau for k in range(sides))])
        for k in range(sides):
            bm.faces.new((rings[0][k], rings[0][(k + 1) % sides], rings[1][(k + 1) % sides], rings[1][k]))
        tip = bm.verts.new(p1 + axis * r1)
        for k in range(sides):
            bm.faces.new((rings[1][k], rings[1][(k + 1) % sides], tip))
    return _mesh_obj(name, bm, mat)


def _rects(top, bottom, columns):
    """Rectángulos UV de las hojas del atlas (medidos sobre el mapa de opacidad; pecíolo abajo)."""
    return [(u0, v0, u1, v1) for u0, u1 in columns for v0, v1 in zip(bottom, top)]


# LeafSet022: 3 columnas × 2 filas de hojas lanceoladas (2:1). LeafSet024: 3 × 3 hojas redondeadas.
LIGUSTRINA = _rects([.4658, .9697], [.0361, .5444], [(.0684, .2847), (.4072, .5898), (.7153, .9062)])
PITOSPORO = _rects([.3257, .6602, .9961], [.0078, .3384, .6724], [(.0464, .2905), (.3823, .6152), (.7168, .9497)])


def _soil(name, rx, ry, z, height=.04):
    """Lomo de tierra con borde redondeado."""
    return loft(name, [(0, 0, 0, rx, ry, 2.2), (0, 0, z + height * .7, rx * .97, ry * .97, 2.2), (0, 0, z + height, rx * .8, ry * .8, 2.2)], M("tierra"), count=48)


# --------------------------------------------------------------------------- portones y cercos

def sliding_gate():
    iron = M("herreria_negra")
    box("Viga de fundación", (0, 0, .015), (4.30, .30, .03), M("hormigon_vereda"), bevel=.006)
    rail = prism_x("Riel en V", [(-.02, .03), (.02, .03), (.02, .036), (.004, .036), (0, .056), (-.004, .036), (-.02, .036)], 4.20, M("acero_galvanizado"), bevel=.001)
    rail.location.x = .05
    for x in (-1.92, 1.98):
        box("Columna", (x, 0, 1.0), (.12, .12, 2.0), iron, bevel=.004)
        box("Placa de base", (x, 0, .036), (.22, .22, .012), iron, bevel=.002)
        box("Tapa de columna", (x, 0, 2.003), (.13, .13, .006), iron, bevel=.002)
    # Hoja: bastidor de tubo 60 × 40, travesaño medio y barrotes de 20 × 20 cada 12 cm.
    x0, x1, zb, zt = -1.84, 1.84, .17, 1.90
    frame = [box("Bastidor inferior", (0, 0, zb), (x1 - x0, .04, .08), iron, bevel=.003),
             box("Bastidor superior", (0, 0, zt), (x1 - x0, .04, .06), iron, bevel=.003),
             box("Travesaño medio", (0, 0, 1.05), (x1 - x0 - .12, .04, .04), iron, bevel=.003)]
    for x in (x0 + .03, x1 - .03):
        frame.append(box("Montante", (x, 0, (zb + zt) / 2), (.06, .04, zt - zb), iron, bevel=.003))
    merge("Bastidor", frame)
    n = int((x1 - x0 - .12) / .12)
    merge("Barrotes", [box("Barrote", (x0 + .06 + (k + .5) * (x1 - x0 - .12) / n, 0, (zb + zt) / 2), (.02, .02, zt - zb - .04), iron, bevel=.002) for k in range(n)])
    merge("Cremallera", [box("Cremallera", (0, .03, .145), (3.60, .02, .03), M("plastico_negro"), bevel=.002)]
          + [box("Diente", (-1.79 + k * .0126, .03, .163), (.006, .02, .008), M("plastico_negro"), bevel=0) for k in range(285)])
    for x in (-1.35, 1.35):
        cylinder("Rueda en V", (x, 0, .1), .055, .03, M("acero_galvanizado"), 40, AXES["+y"], bevel=.004)
        box("Soporte de rueda", (x, 0, .14), (.16, .07, .04), iron, bevel=.003)
        rod("Eje de rueda", (x, -.04, .1), (x, .04, .1), .008, M("cromo"), 12)
    # Guía superior de rodillos en la columna de guía.
    box("Ménsula de guía", (1.98, 0, 1.97), (.12, .20, .05), iron, bevel=.003)
    for y in (-.035, .035):
        cylinder("Rodillo de nailon", (1.95, y, 1.90), .022, .07, M("plastico_blanco_liso"), 24, bevel=.003)
    # Motor con piñón sobre losa, del lado interno.
    box("Losa del motor", (1.50, .24, .035), (.40, .30, .07), M("hormigon"), bevel=.006)
    loft("Motor", [(1.50, .24, .07, .14, .10, 4), (1.50, .24, .36, .14, .10, 4), (1.50, .24, .40, .11, .08, 3)], M("plastico_negro"), count=48)
    box("Tapa de destrabe", (1.50, .135, .24), (.07, .012, .05), M("plastico_blanco_liso"), bevel=.003)
    cylinder("Piñón", (1.50, .045, .17), .03, .02, M("acero_galvanizado"), 18, AXES["+y"], bevel=.002)
    # Cerradura y tope del lado de cierre.
    box("Cerradura", (-1.79, -.03, 1.05), (.08, .02, .16), iron, bevel=.003)
    cylinder("Bocallave", (-1.79, -.041, 1.10), .009, .004, M("cromo"), 20, AXES["-y"], bevel=.001)
    box("Tope", (-1.88, 0, 1.05), (.05, .06, .10), iron, bevel=.003)


def up_and_over():
    sheet = M("chapa_prepintada")
    w, h = 2.40, 2.10
    box("Dintel", (0, .03, h + .05), (w + .20, .06, .10), sheet, bevel=.003)
    for x in (-w / 2 - .05, w / 2 + .05):
        box("Jamba", (x, .03, h / 2), (.10, .06, h), sheet, bevel=.003)
    # Hoja de chapa nervada: perfil trapezoidal cada 0,10 m en la cara exterior.
    prof = [(0, .02)]
    for k in range(int((h - .06) / .10)):
        z = .04 + k * .10
        prof += [(-.004, z + .02), (-.012, z + .03), (-.012, z + .07), (-.004, z + .08)]
    prof += [(0, h - .02), (.006, h - .02), (.006, .02)]
    leaf = prism_x("Hoja", [(y, z) for y, z in prof], w - .04, sheet, bevel=0)
    leaf.location.y = -.008
    frame = [box("Bastidor", (0, .03, z), (w - .06, .04, .04), M("pintura_equipo"), bevel=.003) for z in (.05, h / 2, h - .05)]
    frame += [box("Bastidor", (x, .03, h / 2), (.04, .04, h - .06), M("pintura_equipo"), bevel=.003) for x in (-w / 2 + .05, w / 2 - .05)]
    merge("Bastidor de hoja", frame)
    lathe("Roseta", [(0, 0), (.035, 0), (.035, .006), (0, .008)], M("cromo"), (0, -.02, 1.05), "-y")
    handle_bar("Manija", (-.10, -.02, 1.05), (.10, -.02, 1.05), .03, .009, M("cromo"))
    cylinder("Bocallave", (0, -.027, 1.05), .007, .002, M("plastico_negro"), 16, AXES["-y"], bevel=0)
    slots(leaf, [(-.80 + k * .12, -.01, .16) for k in range(14)], (.07, .05, .012))
    # Herrajes internos: rieles horizontales, brazos y resortes de compensación.
    for s in (-1, 1):
        x = s * (w / 2 - .02)
        box("Riel superior", (x, .70, h - .02), (.05, 1.30, .05), M("acero_galvanizado"), bevel=.002)
        rod("Brazo", (x, .06, 1.05), (x, .45, h - .05), .012, M("pintura_equipo"), 12)
        tube_path("Resorte", [(x - s * .05 + .016 * math.cos(t), .08 + .016 * math.sin(t), .45 + t / math.tau * .012) for t in [i * math.tau / 12 for i in range(12 * 45 + 1)]], .003, M("acero_galvanizado"), vertices=6, bend=0)
        rod("Tensor", (x - s * .05, .08, .30), (x - s * .05, .08, .45), .004, M("acero_galvanizado"), 8)
        rod("Tensor", (x - s * .05, .08, .99), (x, .06, 1.05), .004, M("acero_galvanizado"), 8)


def wooden_fence():
    wood = M("madera_exterior")
    for x in (-1.20, 1.20):
        box("Poste", (x, .06, .925), (.10, .10, 1.85), wood, bevel=.004)
        poly("Capuchón", [(x - .06, .0, 1.85), (x + .06, .0, 1.85), (x + .06, .12, 1.85), (x - .06, .12, 1.85), (x, .06, 1.90)],
             [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], M("acero_galvanizado"), bevel=.001)
        lathe("Dado de hormigón", [(0, 0), (.13, 0), (.12, .06), (0, .07)], M("hormigon"), (x, .06, 0), segments=32)
    for z in (.35, 1.50):
        box("Larguero", (0, .025, z), (2.30, .04, .075), wood, bevel=.003)
    pickets, nails = [], []
    k, x = 0, -1.14
    rng = random.Random(168)
    while x < 1.14:
        top = 1.80 + rng.uniform(-.006, .006)
        pickets.append(extrude_y("Tabla", [(x - .045, .05), (x + .045, .05), (x + .045, top - .03), (x, top), (x - .045, top - .03)], -.015, .005, wood, bevel=.0015))
        for z in (.35, 1.50):
            for dx in (-.02, .02):
                nails.append(cylinder("Clavo", (x + dx, -.0165, z + rng.uniform(-.015, .015)), .0035, .003, M("acero_galvanizado"), 10, AXES["-y"], bevel=.0008))
        x += .11
        k += 1
    merge("Tablas", pickets)
    merge("Clavos", nails)


def brick_wall():
    box("Zócalo", (0, 0, .10), (3.10, .34, .20), M("hormigon"), bevel=.006)
    box("Paño", (0, 0, 1.06), (2.50, .30, 1.72), M("ladrillo_visto"), bevel=.002)
    for x in (-1.275, 1.275):
        box("Pilar", (x, 0, 1.06), (.45, .45, 1.72), M("ladrillo_visto"), bevel=.002)
        cap = prism_x("Coronamiento de pilar", [(-.27, 0), (.27, 0), (.27, .03), (0, .08), (-.27, .03)], .54, M("hormigon"), bevel=.004)
        cap.location = (x, 0, 1.92)
    prism_x("Coronamiento", [(-.19, 0), (-.17, -.015), (-.165, 0), (.165, 0), (.17, -.015), (.19, 0), (.19, .03), (0, .06), (-.19, .03)], 2.10, M("hormigon"), bevel=.003).location.z = 1.92
    box("Junta de dilatación", (0, -.151, 1.06), (.012, .004, 1.70), M("caucho"), bevel=0)


def party_wall():
    W, H = 4.0, 5.0
    box("Muro de ladrillo común", (0, 0, H / 2), (W, .30, H), M("ladrillo_viejo"), bevel=.004)
    for z in (.10, 2.95, H - .10):
        box("Encadenado", (0, 0, z), (W + .002, .302, .20), M("hormigon"), bevel=.004)
    # Huella de la casa demolida: revoque con el contorno del techo a dos aguas y el cielorraso.
    outline = [(-1.70, .20), (1.70, .20), (1.70, 2.60), (0, 3.70), (-1.70, 2.60)]
    extrude_y("Revoque remanente", outline, -.165, -.149, M("revoque"), bevel=.004)
    for x0, x1 in ((-1.70, 0), (0, 1.70)):
        z0, z1 = (2.60, 3.70) if x0 < 0 else (3.70, 2.60)
        a, b = Vector((x0, -.17, z0)), Vector((x1, -.17, z1))
        rod("Babeta", a, b, .012, M("acero_galvanizado"), 12)
    box("Marca de cielorraso", (0, -.168, 2.45), (3.38, .006, .025), M("hormigon"), bevel=.001)
    box("Marca de tabique", (.55, -.168, 1.30), (.12, .006, 2.20), M("revoque"), bevel=.001)
    for x, z in ((-.9, 1.6), (1.1, .9), (-.2, 3.1)):
        box("Taco de madera", (x, -.166, z), (.06, .02, .04), M("madera_exterior"), bevel=.002)
    prism_x("Coronamiento", [(-.17, 0), (.17, 0), (.17, .03), (0, .05), (-.17, .03)], W, M("hormigon"), bevel=.003).location.z = H


# --------------------------------------------------------------------------- servicios domiciliarios

def power_pillar():
    pillar = box("Pilar", (0, .175, .80), (.60, .35, 1.60), M("revoque"), bevel=.008)
    cut(pillar, cutter_box((0, .07, 1.10), (.32, .16, .47)))
    cut(pillar, cutter_box((0, .05, .45), (.24, .12, .30)))
    box("Base", (0, .175, .04), (.66, .41, .08), M("hormigon"), bevel=.006)
    prism_x("Sombrerete", [(-.02, 0), (.37, 0), (.37, .03), (.17, .07), (-.02, .03)], .66, M("hormigon"), bevel=.004).location.z = 1.60
    moved(building_services.electricity_meter, Vector((0, .002, .875)))
    # Tablero de corte: caja con tapa de chapa y visor.
    box("Caja de tablero", (0, .07, .45), (.22, .02, .28), M("acero_galvanizado"), bevel=.002)
    door = box("Tapa de tablero", (0, -.004, .45), (.24, .008, .30), M("acero_galvanizado"), bevel=.002)
    cut(door, cutter_box((0, -.004, .47), (.14, .02, .05)))
    box("Visor de tablero", (0, -.002, .47), (.15, .002, .06), M("vidrio"), bevel=0)
    box("Térmica general", (0, .03, .47), (.072, .06, .09), M("plastico_blanco_liso"), bevel=.004)
    cylinder("Traba", (.09, -.01, .45), .008, .008, M("cromo"), 16, AXES["-y"], bevel=.002)
    # Caño de bajada de 2" con pipeta, grampas y acometida.
    galv = M("acero_galvanizado")
    tube_path("Caño de bajada", [(0, .40, .30), (0, .40, 4.10), (0, .40, 4.22), (0, .30, 4.30), (0, .22, 4.24)], .03, galv, vertices=20, bend=.06)
    lathe("Pipeta", [(0, 0), (.038, 0), (.045, .03), (.038, .07), (0, .08)], M("plastico_negro"), (0, .22, 4.24), "-z")
    for z in (.70, 1.40):
        box("Grampa", (0, .38, z), (.09, .04, .03), galv, bevel=.003)
    tube_path("Acometida", [(0, .22, 4.16), (0, .20, 4.05), (0, -.30, 4.08), (0, -1.40, 4.20)], .008, M("plastico_negro"), vertices=10, bend=.08)
    box("Caja de puesta a tierra", (.20, -.16, .04), (.15, .15, .08), M("hormigon"), bevel=.004)
    box("Tapa de puesta a tierra", (.20, -.16, .082), (.12, .12, .006), M("fundicion"), bevel=.001)
    text_mesh("Rótulo PAT", "PAT", (.20, -.16, .086), .025, M("fundicion"), rotation=(0, 0, 0), depth=.002)
    tube_path("Cable de tierra", [(.22, -.002, .30), (.22, -.03, .12), (.20, -.12, .09), (.20, -.15, .09)], .004, M("esmalte_amarillo"), vertices=8, bend=.03)
    text_mesh("Número", "1450", (0, -.002, 1.42), .07, M("plastico_negro"), depth=.004)


def gas_meter():
    wall = box("Muestra de muro", (0, .12, .50), (.90, .24, 1.00), M("revoque"), bevel=.006)
    cut(wall, cutter_box((0, .09, .50), (.56, .22, .62)))
    box("Fondo del nicho", (0, .195, .50), (.56, .01, .62), M("acero_galvanizado"), bevel=0)
    frame_rect("Marco del nicho", -.29, .29, .18, .82, .0, .025, M("acero_galvanizado"), depth=.03)
    # Puerta abierta 105° sobre bisagras a la derecha (se calan las rejillas antes de girarla).
    door = box("Puerta", (0, 0, 0), (.56, .012, .62), M("acero_galvanizado"), bevel=.002)
    slots(door, [(0, 0, z) for z in (-.24, -.20, -.16, .16, .20, .24)], (.30, .03, .012))
    pbr._bake_modifiers(door)
    sign = box("Cartel", (0, -.007, -.04), (.16, .002, .05), M("esmalte_amarillo"), bevel=0)
    label = text_mesh("Leyenda", "GAS", (0, -.0085, -.04), .03, M("plastico_negro"), depth=.001)
    hinge = Vector((.285, -.016, .50))
    turn = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-105), 4, "Z") @ Matrix.Translation((-.28, 0, 0))
    bpy.context.view_layer.update()
    for o in (door, sign, label):
        o.matrix_world = turn @ o.matrix_world
    for z in (.30, .70):
        cylinder("Bisagra", (hinge.x, hinge.y, z), .007, .05, M("acero_galvanizado"), 12, bevel=.001)
    # Medidor de membrana G4.
    box("Cuerpo del medidor", (0, .11, .50), (.30, .16, .26), M("esmalte_blanco"), bevel=.012)
    box("Cabezal", (0, .11, .645), (.30, .16, .03), M("pintura_equipo"), bevel=.006)
    box("Totalizador", (0, .026, .56), (.12, .012, .05), M("plastico_negro"), bevel=.003)
    box("Visor", (0, .019, .56), (.11, .002, .04), M("vidrio"), bevel=0)
    text_mesh("Lectura", "03871,24 m³", (0, .0185, .565), .011, M("plastico_blanco_liso"), depth=.0008)
    box("Placa de datos", (0, .0295, .44), (.16, .001, .06), M("acero_cepillado"), bevel=0)
    text_mesh("Rótulo", "G4  Qmax 6 m³/h", (0, .0287, .45), .012, M("plastico_negro"), depth=.0008)
    yellow = M("esmalte_amarillo")
    for x in (-.10, .10):
        rod("Cupla", (x, .11, .66), (x, .11, .70), .016, M("bronce"), 16)
    tube_path("Entrada", [(-.10, .11, .70), (-.10, .11, .74), (-.22, .11, .74), (-.22, .11, .20), (-.22, .19, .20)], .0135, yellow, vertices=14, bend=.035)
    tube_path("Salida", [(.10, .11, .70), (.10, .11, .74), (.22, .11, .74), (.22, .19, .74)], .0135, yellow, vertices=14, bend=.035)
    # Regulador de presión en la entrada y llave de paso.
    lathe("Regulador", [(0, 0), (.06, 0), (.065, .02), (.06, .05), (0, .055)], M("esmalte_azul"), (-.22, .11, .40), "-y")
    lathe("Cuerpo del regulador", [(0, 0), (.022, 0), (.022, .08), (0, .08)], M("fundicion"), (-.22, .15, .40), "-y")
    moved(building_services.ball_valve, Vector((-.22, .11, .29)), rotation=Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -.03)))


def mailbox():
    iron = M("herreria_negra")
    box("Placa de base", (0, 0, .006), (.20, .20, .012), iron, bevel=.002)
    box("Poste", (0, 0, .55), (.07, .07, 1.08), iron, bevel=.004)
    for x in (-.07, .07):
        for y in (-.07, .07):
            cylinder("Bulón", (x, y, .016), .009, .008, M("acero_galvanizado"), 6, bevel=.001)
    body = box("Caja", (0, .0, 1.27), (.32, .14, .38), iron, bevel=.006)
    cut(body, cutter_box((0, -.03, 1.415), (.24, .20, .025)))
    roof = prism_x("Techito", [(-.09, 0), (.09, 0), (.09, .012), (0, .04), (-.09, .012)], .36, iron, bevel=.003)
    roof.location.z = 1.46
    flap = box("Tapa de la boca", (0, -.074, 1.425), (.26, .004, .04), M("bronce"), bevel=.001)
    flap.rotation_euler.x = math.radians(-12)
    text_mesh("Leyenda", "CARTAS", (0, -.0705, 1.385), .022, M("bronce"), depth=.002)
    box("Puerta", (0, -.072, 1.20), (.28, .006, .20), iron, bevel=.002)
    cylinder("Cerradura", (.10, -.077, 1.25), .011, .006, M("cromo"), 20, AXES["-y"], bevel=.001)
    for z in (1.12, 1.28):
        cylinder("Bisagra", (-.14, -.074, z), .005, .04, M("cromo"), 12, bevel=.001)
    lathe("Portadiarios", [(.045, 0), (.05, 0), (.05, .26), (.045, .26)], iron, (.045, .0, .99), "+x", 40, closed=True)
    box("Ménsula del portadiarios", (.05, 0, 1.04), (.03, .03, .03), iron, bevel=.003)
    box("Placa de número", (0, -.0725, 1.05), (.16, .006, .06), M("bronce"), bevel=.002)
    text_mesh("Número", "1450", (0, -.077, 1.05), .04, M("plastico_negro"), depth=.002)


def led_streetlight():
    alu = M("acero_grafito")
    for z in (0, .30):
        lathe("Abrazadera", [(.11, 0), (.12, 0), (.12, .05), (.11, .05)], M("acero_galvanizado"), (0, 0, z), segments=40, closed=True)
        box("Oreja de abrazadera", (0, -.13, z + .025), (.06, .03, .05), M("acero_galvanizado"), bevel=.003)
        for x in (-.02, .02):
            rod("Bulón", (x, -.15, z + .025), (x, -.11, z + .025), .006, M("cromo"), 8)
    box("Placa del brazo", (0, -.15, .19), (.10, .015, .38), M("acero_galvanizado"), bevel=.003)
    tube_path("Brazo", [(0, -.16, .05), (0, -.16, .55), (0, -.40, .85), (0, -1.10, 1.00), (0, -1.30, 1.02)], .024, M("acero_galvanizado"), vertices=20, bend=.25)
    rod("Riostra", (0, -.16, .30), (0, -.55, .87), .014, M("acero_galvanizado"), 12)
    # Cabezal LED: carcasa de aluminio inyectado con aletas, óptica de lentes y vidrio plano.
    y0 = -1.28
    loft("Carcasa", [(0, y0 - .30, .972, .175, .31, 4), (0, y0 - .30, 1.02, .178, .315, 4), (0, y0 - .30, 1.055, .15, .27, 3)], alu, cap_bottom=False, count=64)
    merge("Aletas", [box("Aleta", (x, y0 - .32, 1.062), (.006, .40, .03), alu, bevel=.0015) for x in [-.12 + k * .024 for k in range(11)]])
    box("Placa LED", (0, y0 - .30, .99), (.34, .60, .008), M("pintura_equipo"), bevel=.002)
    leds = []
    for i in range(5):
        for j in range(9):
            leds.append(lathe("Lente", [(0, 0), (.012, 0), (.010, .008), (0, .010)], M("difusor_frio"), (-.11 + i * .055, y0 - .52 + j * .0275 * 2, .986), "-z", 16))
    merge("Óptica de lentes", leds)
    bezel = loft("Bisel", [(0, y0 - .30, .964, .176, .312, 4), (0, y0 - .30, .976, .176, .312, 4)], alu, count=64)
    cut(bezel, cutter(loft("Cortador", [(0, y0 - .30, .95, .158, .286, 4), (0, y0 - .30, .99, .158, .286, 4)], None, count=64)))
    loft("Vidrio", [(0, y0 - .30, .968, .166, .296, 4), (0, y0 - .30, .972, .166, .296, 4)], M("vidrio"), count=64)
    box("Fotocontrol", (0, y0 - .14, 1.075), (.07, .07, .02), alu, bevel=.004)
    lathe("Fotocélula", [(0, 0), (.04, 0), (.04, .035), (.03, .05), (0, .052)], M("plastico_negro"), (0, y0 - .14, 1.085))


def fiber_aerial():
    span, sag, z = 8.0, .22, .50
    pts = []
    for k in range(41):
        x = -span / 2 + span * k / 40
        pts.append((x, 0, z - sag * (1 - (2 * x / span) ** 2)))
    tube_path("Mensajero", pts, .0035, M("plastico_negro"), vertices=10, bend=0)
    tube_path("Cable de fibra", [(x, 0, zz - .012) for x, _, zz in pts], .005, M("plastico_negro"), vertices=12, bend=0)
    merge("Alma de unión", [box("Unión", (x, 0, zz - .006), (span / 40 * .9, .002, .008), M("plastico_negro"), bevel=0) for x, _, zz in pts[1:-1]])
    for s in (-1, 1):
        xe = s * (span / 2 + .25)
        lathe("Abrazadera de poste", [(.12, 0), (.13, 0), (.13, .06), (.12, .06)], M("acero_galvanizado"), (xe + s * .13, 0, z - .03), segments=40, closed=True)
        box("Ojal", (xe, 0, z), (.05, .02, .03), M("acero_galvanizado"), bevel=.004)
        # Retención preformada helicoidal.
        helix = [(xe - s * (.02 + t * .40), .008 * math.cos(t * 60), z - .002 + .008 * math.sin(t * 60)) for t in [k / 200 for k in range(201)]]
        tube_path("Retención preformada", helix, .0022, M("acero_galvanizado"), vertices=6, bend=0)
        tube_path("Lazo", [(xe - s * .02, 0, z + .004), (xe + s * .01, 0, z + .012), (xe + s * .02, 0, z), (xe + s * .01, 0, z - .012), (xe - s * .02, 0, z - .004)], .0025, M("acero_galvanizado"), vertices=6, bend=.01)
    # Reserva en cruz con el cable enrollado.
    cx, cz = 1.6, z - sag * (1 - (2 * 1.6 / span) ** 2) - .22
    for a in (math.radians(45), math.radians(-45)):
        b = box("Cruz de reserva", (cx, .02, cz), (.62, .012, .035), M("plastico_negro"), bevel=.003)
        b.rotation_euler.y = a
    coil = []
    for k in range(4):
        r = .25 + k * .006
        coil += [(cx + r * math.cos(t), .036 + k * .006, cz + r * math.sin(t)) for t in [i / 64 * math.tau for i in range(65)]]
    tube_path("Rulo de reserva", coil, .005, M("plastico_negro"), vertices=10, bend=0)
    rod("Bajada a la reserva", (cx - .05, 0, z - sag * (1 - (2 * 1.55 / span) ** 2) - .012), (cx - .24, .03, cz + .08), .005, M("plastico_negro"), 10)
    rod("Subida de la reserva", (cx + .24, .03, cz + .08), (cx + .05, 0, z - sag * (1 - (2 * 1.65 / span) ** 2) - .012), .005, M("plastico_negro"), 10)
    box("Etiqueta", (cx, .05, cz + .28), (.08, .002, .03), M("esmalte_amarillo"), bevel=0)


def nap_box():
    box("Soporte", (0, .045, .20), (.14, .01, .46), M("acero_galvanizado"), bevel=.002)
    body = box("Base", (0, .0, .20), (.26, .08, .36), M("plastico_negro"), bevel=.012)
    lid = box("Tapa", (0, -.055, .20), (.27, .03, .37), M("plastico_negro"), bevel=.012)
    merge("Nervios de tapa", [box("Nervio", (x, -.071, .20), (.012, .004, .30), M("plastico_negro"), bevel=.002) for x in (-.07, .07)])
    for z in (.10, .30):
        box("Traba", (.138, -.045, z), (.012, .05, .04), M("plastico_negro"), bevel=.003)
    box("Etiqueta", (0, -.0735, .32), (.12, .002, .06), M("esmalte_amarillo"), bevel=0)
    text_mesh("Leyenda", "FTTH NAP-07", (0, -.0748, .33), .013, M("plastico_negro"), depth=.0008)
    text_mesh("Aviso", "RADIACIÓN LÁSER", (0, -.0748, .305), .009, M("plastico_negro"), depth=.0008)
    glands, drops = [], []
    for k in range(8):
        x = -.105 + k * .03
        glands.append(lathe("Prensacables", [(0, 0), (.009, 0), (.009, .012), (.006, .02), (0, .02)], M("plastico_negro"), (x, -.01, .02), "-z", 12))
        drops.append(tube_path("Acometida", [(x, -.01, .0), (x, -.01, -.06), (x * 1.6, -.04 - k * .01, -.25), (x * 2.6, -.10, -.45)], .0025,
                               M("plastico_blanco_liso") if k % 3 else M("plastico_negro"), vertices=8, bend=.06))
    merge("Prensacables", glands)
    merge("Acometidas", drops)
    tube_path("Cable troncal", [(-.06, .01, .40), (-.06, .01, .45), (-.06, .065, .47), (-.06, .065, .40), (-.06, .065, -.40)], .006, M("plastico_negro"), vertices=10, bend=.025)
    lathe("Prensacables troncal", [(0, 0), (.012, 0), (.012, .016), (0, .016)], M("plastico_negro"), (-.06, .01, .38))
    # Se apoya en el suelo de la escena con la acometida: se sube todo 0,45 m.
    for o in bpy.context.scene.objects:
        if o.parent is None:
            o.location.z += .45


def tv_antenna():
    galv = M("acero_galvanizado")
    for k in range(3):
        a = k * math.tau / 3
        foot = Vector((.45 * math.cos(a), .45 * math.sin(a), .0))
        rod("Pata del trípode", foot + Vector((0, 0, .02)), (0, 0, .60), .012, galv, 12)
        box("Pie", foot + Vector((0, 0, .004)), (.06, .06, .008), galv, bevel=.002)
        rod("Riostra", foot * .5 + Vector((0, 0, .31)), (0, 0, .31), .006, galv, 8)
    rod("Mástil", (0, 0, .02), (0, 0, 2.0), .019, galv, 20)
    lathe("Tapón", [(0, 0), (.021, 0), (.021, .02), (0, .025)], M("plastico_negro"), (0, 0, 2.0))
    # Yagi UHF: botalón, 14 directores, reflector en V y dipolo plegado.
    zb = 1.85
    box("Botalón", (0, -.30, zb), (.018, 1.30, .018), M("acero_cepillado"), bevel=.002)
    box("Grampa en U", (0, .0, zb), (.05, .05, .05), galv, bevel=.004)
    dirs = []
    for k in range(14):
        y = -.15 - k * .07
        half = .115 - k * .0035
        dirs.append(rod("Director", (-half, y, zb + .012), (half, y, zb + .012), .0035, M("acero_cepillado"), 8))
        dirs.append(box("Aislador de director", (0, y, zb + .012), (.02, .012, .012), M("plastico_negro"), bevel=.002))
    merge("Directores", dirs)
    refl = []
    for side in (-1, 1):
        for k in range(5):
            z = zb - .16 + k * .08
            refl.append(rod("Varilla de reflector", (-.24, .30 + side * .05, z), (.24, .30 + side * .05, z), .003, M("acero_cepillado"), 8))
        refl.append(rod("Soporte de reflector", (0, .30 + side * .05, zb - .17), (0, .30 + side * .05, zb + .17), .006, M("acero_cepillado"), 8))
    refl.append(rod("Brazo de reflector", (0, .25, zb), (0, .35, zb), .006, M("acero_cepillado"), 8))
    merge("Reflector", refl)
    box("Caja del dipolo", (0, .06, zb + .02), (.07, .05, .05), M("plastico_negro"), bevel=.006)
    tube_path("Dipolo plegado", [(-.12, .06, zb + .02), (-.13, .06, zb + .035), (.13, .06, zb + .035), (.12, .06, zb + .02), (-.12, .06, zb + .02)], .003, M("acero_cepillado"), vertices=8, bend=.008)
    tube_path("Cable coaxial", [(0, .06, zb - .005), (0, .04, zb - .06), (.03, .02, zb - .15), (.025, .0, 1.5), (.025, 0, .70), (.10, .05, .40), (.30, .30, .02)], .0035, M("plastico_negro"), vertices=8, bend=.08)
    merge("Precintos", [lathe("Precinto", [(.02, 0), (.024, 0), (.024, .006), (.02, .006)], M("plastico_negro"), (0, 0, z), segments=16, closed=True) for z in (.80, 1.15, 1.50)])


def satellite_dish():
    paint = M("chapa_prepintada")
    # Plato offset elíptico 0,60 × 0,55 m con flecha de 6 cm y borde enrollado.
    bm = bmesh.new()
    rings, nr, ns = [], 14, 64
    for i in range(nr + 1):
        f = i / nr
        ring_v = []
        for k in range(ns):
            t = k / ns * math.tau
            x, z = .30 * f * math.cos(t), .275 * f * math.sin(t)
            y = .06 * (f ** 2)
            ring_v.append(bm.verts.new((x, y, z)))
        rings.append(ring_v)
    center = bm.verts.new((0, 0, 0))
    for k in range(ns):
        bm.faces.new((center, rings[1][k], rings[1][(k + 1) % ns]))
    for a, b in zip(rings[1:], rings[2:]):
        for k in range(ns):
            bm.faces.new((a[k], b[k], b[(k + 1) % ns], a[(k + 1) % ns]))
    bmesh.ops.delete(bm, geom=[rings[0][k] for k in range(ns)], context="VERTS")
    dish = _mesh_obj("Plato", bm, paint)
    mod = dish.modifiers.new("Espesor", "SOLIDIFY")
    mod.thickness, mod.offset = .0015, 1
    dish.rotation_euler = (math.radians(-22), 0, 0)
    dish.location = (0, -.05, .55)
    rim = torus("Borde enrollado", (0, 0, 0), .30, .004, paint, segments=96, sides=8)
    rim.scale = (1, .917, 1)
    rim.rotation_euler = (math.radians(90 - 22), 0, 0)
    rim.location = (0, -.05 + .06 * math.cos(math.radians(22)), .55 - .06 * math.sin(math.radians(22)))
    # Brazo del LNB, horquilla y LNB.
    tube_path("Brazo del LNB", [(0, .02, .30), (0, -.20, .28), (0, -.42, .26)], .012, paint, vertices=12, bend=.05)
    lathe("LNB", [(0, 0), (.022, 0), (.022, .09), (.03, .10), (.03, .13), (0, .13)], M("plastico_blanco_liso"), (0, -.42, .26), "-y", 32)
    lathe("Bocina", [(.018, 0), (.03, 0), (.04, .04), (.036, .042), (.018, .004)], M("plastico_negro"), (0, -.55, .26), "+y", 32, closed=True)
    lathe("Conector F", [(0, 0), (.007, 0), (.007, .03), (0, .03)], M("cromo"), (0, -.44, .24), "-z", 12)
    # Montura de elevación y soporte de pared.
    box("Placa de montura", (0, .05, .55), (.12, .02, .16), M("acero_galvanizado"), bevel=.003)
    for x in (-.05, .05):
        box("Oreja de elevación", (x, .10, .52), (.006, .10, .14), M("acero_galvanizado"), bevel=.002)
    rod("Eje de elevación", (-.06, .12, .52), (.06, .12, .52), .007, M("cromo"), 12)
    lathe("Caño de montura", [(.024, 0), (.026, 0), (.026, .20), (.024, .20)], M("acero_galvanizado"), (0, .16, .38), segments=24, closed=True)
    rod("Brazo de pared", (0, .16, .42), (0, .50, .42), .02, M("acero_galvanizado"), 16)
    rod("Riostra de pared", (0, .16, .32), (0, .50, .18), .012, M("acero_galvanizado"), 12)
    box("Placa de pared", (0, .51, .30), (.14, .012, .30), M("acero_galvanizado"), bevel=.003)
    for z in (.18, .42):
        for x in (-.045, .045):
            cylinder("Tarugo", (x, .504, z), .008, .006, M("cromo"), 6, AXES["-y"], bevel=.001)
    tube_path("Cable coaxial", [(0, -.44, .225), (0, -.40, .20), (0, -.20, .26), (0, .02, .29), (.02, .20, .30), (.03, .50, .14), (.03, .50, .02)], .0035, M("plastico_negro"), vertices=8, bend=.05)


def raised_tank():
    iron = M("herreria_negra")
    H, a = 2.0, .55
    for sx in (-1, 1):
        for sy in (-1, 1):
            angle_bar("Pata", sx * a, sy * a, .01, H, .05, .005, iron, turn={(1, 1): math.pi, (-1, 1): -math.pi / 2, (1, -1): math.pi / 2, (-1, -1): 0}[(sx, sy)])
            box("Placa de anclaje", (sx * (a - .02), sy * (a - .02), .005), (.12, .12, .01), iron, bevel=.002)
    brace = []
    for s in (-1, 1):
        for z0, z1 in ((.15, 1.05), (1.05, 1.95)):
            for flip in (0, 1):
                ya, yb = (-a, a) if not flip else (a, -a)
                brace.append(rod("Cruz", (s * (a + .004), ya, z0), (s * (a + .004), yb, z1), .006, iron, 6))
                brace.append(rod("Cruz", (ya, s * (a + .004), z0), (yb, s * (a + .004), z1), .006, iron, 6))
        for z in (.15, 1.05):
            brace.append(box("Travesaño", (s * (a + .004), 0, z), (.01, 2 * a, .04), iron, bevel=.002))
            brace.append(box("Travesaño", (0, s * (a + .004), z), (2 * a, .01, .04), iron, bevel=.002))
    merge("Arriostramiento", brace)
    plat = [box("Marco de plataforma", (0, s * (a + .02), H + .025), (2 * a + .08, .05, .05), iron, bevel=.003) for s in (-1, 1)]
    plat += [box("Marco de plataforma", (s * (a + .02), 0, H + .025), (.05, 2 * a + .08, .05), iron, bevel=.003) for s in (-1, 1)]
    plat += [box("Planchuela de apoyo", (0, -a + k * .157, H + .055), (2 * a + .04, .04, .01), iron, bevel=.002) for k in range(8)]
    merge("Plataforma", plat)
    # Tanque tricapa de 1000 L: cilindro con nervios suaves y domo.
    zb = H + .06
    prof = [(0, zb), (.50, zb), (.53, zb + .03)]
    for z in (.35, .65, .95):
        prof += [(.53, zb + z - .03), (.545, zb + z), (.53, zb + z + .03)]
    prof += [(.53, zb + 1.10), (.50, zb + 1.20), (.36, zb + 1.27), (.24, zb + 1.29), (0, zb + 1.29)]
    lathe("Tanque tricapa", prof, M("plastico_beige"), segments=72)
    lathe("Tapa a rosca", [(0, zb + 1.29), (.24, zb + 1.29), (.245, zb + 1.33), (.23, zb + 1.35), (0, zb + 1.355)], M("plastico_beige"), segments=48)
    merge("Estrías de tapa", [box("Estría", (.243 * math.cos(t), .243 * math.sin(t), zb + 1.31), (.008, .008, .03), M("plastico_beige"), bevel=.002) for t in [k * math.tau / 24 for k in range(24)]])
    text_mesh("Rótulo", "1000 L", (0, -.532, zb + .80), .07, M("plastico_negro"), depth=.003)
    # Entrada con flotante y salida con llave de paso por la pata.
    rod("Entrada", (.53, -.20, zb + 1.10), (.75, -.20, zb + 1.10), .014, M("bronce"), 16)
    tube_path("Caño de entrada", [(.75, -.20, zb + 1.10), (.80, -.20, zb + 1.10), (.80, -.20, .80)], .0125, M("acero_galvanizado"), vertices=12, bend=.04)
    lathe("Tuerca del flotante", [(.014, 0), (.024, 0), (.024, .015), (.014, .015)], M("bronce"), (.53, -.20, zb + 1.10), "+x", 6, closed=True)
    rod("Salida", (.10, -.20, zb + .004), (.10, -.20, zb - .10), .02, M("bronce"), 16)
    tube_path("Bajada", [(.10, -.20, zb - .10), (.10, -.20, zb - .20), (.50, -.59, zb - .20), (.50, -.59, .30)], .0135, M("acero_galvanizado"), vertices=14, bend=.05)
    moved(building_services.ball_valve, Vector((.50, -.59, .80)), rotation=Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -.03)))
    rod("Ventilación", (-.20, .20, zb + 1.27), (-.20, .20, zb + 1.40), .012, M("plastico_blanco"), 12)


def zinc_roof():
    slope = math.atan(.10)
    c, sn = math.cos(slope), math.sin(slope)
    L, Wd = 2.50, 3.00
    wood = M("madera_exterior")

    def world(x, s, h):
        """Punto a s metros sobre la pendiente y h sobre el eje de los tirantes."""
        return Vector((x, s * c - h * sn, .30 + s * sn + h * c))

    # Tirantes 3" × 6" cada 0,95 m y clavaderas 2" × 3" cada 0,73 m.
    for x in (-1.40, -.45, .50, 1.40):
        b = box("Tirante", world(x, 0, 0), (.075, L + .30, .15), wood, bevel=.003)
        b.rotation_euler.x = slope
    purlins = []
    for k in range(4):
        s = -L / 2 + .15 + k * .73
        p = box("Clavadera", world(0, s, .075 + .025), (Wd + .10, .075, .05), wood, bevel=.003)
        p.rotation_euler.x = slope
        purlins.append(p)
    merge("Clavaderas", purlins)
    # Chapa sinusoidal calibre 25: onda de 76 mm y 18 mm; tres chapas solapadas una onda (13 ondas de paso).
    pitch, amp, t = .0762, .009, .0012
    sheets, screws = [], []
    for j, x0 in enumerate((-1.49, -1.49 + 13 * pitch, -1.49 + 26 * pitch)):
        n = 14
        top = [(x0 + i * pitch / 8, amp * (1 - math.cos(i * math.tau / 8))) for i in range(n * 8 + 1)]
        prof = top + [(x, z - t) for x, z in reversed(top)]
        sheet = prism_x("Chapa", prof, L, M("acero_galvanizado"), bevel=0)
        for v in sheet.data.vertices:
            v.co = world(v.co.y, v.co.x, .125 + .0012 + v.co.z + j * .0016)
        sheet.data.update()
        sheets.append(sheet)
        for k in range(4):
            s = -L / 2 + .15 + k * .73
            for i in range(1, n, 3):
                p = world(x0 + i * pitch + pitch / 2, s, .125 + .0012 + 2 * amp + j * .0016)
                w = lathe("Arandela", [(0, 0), (.009, 0), (.009, .002), (.006, .003), (0, .003)], M("caucho"), p, segments=16)
                h = lathe("Cabeza de tornillo", [(0, .003), (.0055, .003), (.0055, .009), (0, .009)], M("acero_galvanizado"), p, segments=6)
                w.rotation_euler.x = h.rotation_euler.x = slope
                screws += [w, h]
    merge("Chapas", sheets)
    merge("Tornillos", screws)


def _tile(name, length, r_lo, r_hi, t, convex, mat, segs=10, rows=6):
    """Teja colonial: medio cono de terracota con espesor; convex = cobija (arco hacia arriba)."""
    bm = bmesh.new()
    sign = 1 if convex else -1
    outer, inner = [], []
    for i in range(rows + 1):
        u = i / rows
        r = r_lo + (r_hi - r_lo) * u
        y = u * length
        outer.append([bm.verts.new((r * math.cos(a), y, sign * r * math.sin(a))) for a in (k / segs * math.pi for k in range(segs + 1))])
        inner.append([bm.verts.new(((r - t) * math.cos(a), y, sign * (r - t) * math.sin(a))) for a in (k / segs * math.pi for k in range(segs + 1))])
    for i in range(rows):
        for k in range(segs):
            bm.faces.new((outer[i][k], outer[i + 1][k], outer[i + 1][k + 1], outer[i][k + 1]))
            bm.faces.new((inner[i][k], inner[i][k + 1], inner[i + 1][k + 1], inner[i + 1][k]))
        for k in (0, segs):
            bm.faces.new((outer[i][k], inner[i][k], inner[i + 1][k], outer[i + 1][k]))
    for i in (0, rows):
        for k in range(segs):
            bm.faces.new((outer[i][k], outer[i][k + 1], inner[i][k + 1], inner[i][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_obj(name, bm, mat)


def tile_roof():
    pitch = math.radians(27)
    size, rows_pitch, length = 2.0, .36, .46
    rot = Matrix.Rotation(pitch, 4, "X")

    def place(obj, x, s, h):
        bpy.context.view_layer.update()
        obj.matrix_world = Matrix.Translation((0, 0, .30)) @ rot @ Matrix.Translation((x, s, h)) @ obj.matrix_world

    wood = M("madera_exterior")
    for x in (-.80, 0, .80):
        place(box("Cabio", (x, size / 2, -.10), (.07, size + .20, .14), wood, bevel=.003), 0, 0, 0)
    place(merge("Entablonado", [box("Tabla", (0, .05 + k * .10, -.0125), (size + .10, .098, .025), wood, bevel=.002) for k in range(20)]), 0, 0, 0)
    place(box("Capa de concreto", (0, size / 2, .006), (size + .06, size, .012), M("hormigon"), bevel=.002), 0, 0, 0)
    rng = random.Random(188)
    canals, covers = [], []
    nrows = int(size / rows_pitch)
    for row in range(nrows):
        s = row * rows_pitch
        for c in range(6):
            x = -.80 + c * .32
            t = _tile("Canal", length, .085, .105, .014, False, M("terracota"))
            jitter = Matrix.Rotation(rng.uniform(-.012, .012), 4, "Z") @ Matrix.Rotation(-math.atan(.018 / length), 4, "X")
            t.matrix_world = Matrix.Translation((x + rng.uniform(-.006, .006), s, .118)) @ jitter
            place(t, 0, 0, 0)
            canals.append(t)
        for c in range(5):
            x = -.64 + c * .32
            t = _tile("Cobija", length, .10, .085, .014, True, M("terracota"))
            jitter = Matrix.Rotation(rng.uniform(-.012, .012), 4, "Z") @ Matrix.Rotation(-math.atan(.018 / length), 4, "X")
            t.matrix_world = Matrix.Translation((x + rng.uniform(-.006, .006), s, .112)) @ jitter
            place(t, 0, 0, 0)
            covers.append(t)
    merge("Canales", canals)
    merge("Cobijas", covers)
    # Mortero de asiento bajo las cobijas y cierre de alero (boca de teja).
    place(merge("Mortero", [box("Mortero", (-.64 + c * .32, size / 2 - .05, .05), (.08, size - .12, .07), M("hormigon"), bevel=.004) for c in range(5)]), 0, 0, 0)
    place(box("Frente de alero", (0, -.012, .02), (size + .10, .025, .16), wood, bevel=.003), 0, 0, 0)


def rain_downpipe():
    paint = M("chapa_prepintada")
    sec = rect_section(.10, .07, .006)
    path = [(0, -.02, .03), (0, .0, .12), (0, .0, 2.20), (0, -.18, 2.40), (0, -.18, 2.62)]
    sweep("Caño", [(0, .0, .12), (0, .0, 2.20), (0, -.18, 2.40), (0, -.18, 2.62)], sec, paint, up=(0, -1, 0))
    sweep("Zapata", [(0, .0, .14), (0, .0, .07), (0, -.16, .03)], rect_section(.106, .076, .006), paint, up=(0, -1, 0))
    # Embudo y tramo de canaleta.
    lathe("Embudo", [(.045, 0), (.05, 0), (.09, .09), (.085, .09), (.04, .005)], paint, (0, -.18, 2.62), segments=4, closed=True).rotation_euler.z = math.radians(45)
    gutter = [(-.07, .0), (.07, .0), (.09, .12), (.084, .12), (.066, .006), (-.066, .006), (-.084, .12), (-.09, .12)]
    g = prism_x("Canaleta", gutter, 1.20, paint, bevel=.001)
    g.location = (0, -.18, 2.70)
    for x in (-.60, .60):
        box("Tapa de canaleta", (x, -.18, 2.76), (.004, .18, .12), paint, bevel=.001)
    for x in (-.40, .40):
        tube_path("Gancho", [(x, -.27, 2.82), (x, -.27, 2.70), (x, -.18, 2.68), (x, -.09, 2.70), (x, -.09, 2.83), (x, .0, 2.83)], .003, M("acero_galvanizado"), vertices=6, bend=.02)
    for z in (.70, 1.50):
        box("Grampa", (0, -.0, z), (.12, .09, .025), M("acero_galvanizado"), bevel=.002)
        box("Pata de grampa", (0, .06, z), (.16, .02, .025), M("acero_galvanizado"), bevel=.002)
        for x in (-.065, .065):
            cylinder("Tornillo", (x, .052, z), .005, .004, M("cromo"), 6, AXES["-y"], bevel=.001)


def perimeter_railing():
    iron = M("herreria_negra")
    L = 2.50
    box("Murete", (0, 0, .25), (L + .30, .25, .50), M("revoque"), bevel=.006)
    prism_x("Coronamiento", [(-.15, 0), (-.13, -.015), (-.125, 0), (.125, 0), (.13, -.015), (.15, 0), (.15, .025), (0, .045), (-.15, .025)], L + .36, M("hormigon"), bevel=.003).location.z = .50
    for x in (-L / 2, L / 2):
        box("Poste", (x, 0, 1.15), (.06, .06, 1.25), iron, bevel=.003)
        lathe("Remate", [(0, 0), (.04, 0), (.04, .015), (.025, .03), (.035, .06), (0, .10)], iron, (x, 0, 1.775), segments=24)
    rails = [box("Planchuela", (0, 0, z), (L, .012, .04), iron, bevel=.002) for z in (.62, 1.42, 1.56)]
    merge("Planchuelas", rails)
    bars, spears, rings = [], [], []
    n = 20
    for k in range(n):
        x = -L / 2 + (k + .5) * L / n
        bars.append(box("Barrote", (x, 0, 1.10), (.016, .016, 1.06), iron, bevel=.002))
        spears.append(poly("Lanza", [(x - .022, -.004, 1.62), (x + .022, -.004, 1.62), (x, -.004, 1.70), (x - .022, .004, 1.62), (x + .022, .004, 1.62), (x, .004, 1.70), (x, 0, 1.63)],
                           [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], iron, bevel=.0015))
        if k < n - 1:
            rings.append(torus("Aro", (x + L / n / 2, 0, 1.49), .045, .005, iron, "+y", 32, 8))
    merge("Barrotes", bars)
    merge("Lanzas", spears)
    merge("Aros", rings)


def sidewalk_planter():
    import urban
    brick = M("ladrillo_visto")
    L, W = 1.60, .60
    for s in (-1, 1):
        box("Cordón", (0, s * (W / 2 + .06), .13), (L + .24, .12, .26), brick, bevel=.004)
        box("Cordón", (s * (L / 2 + .06), 0, .13), (.12, W, .26), brick, bevel=.004)
    for s in (-1, 1):
        box("Ladrillo de remate", (0, s * (W / 2 + .06), .275), (L + .26, .13, .03), M("hormigon"), bevel=.004)
        box("Ladrillo de remate", (s * (L / 2 + .06), 0, .275), (.13, W, .03), M("hormigon"), bevel=.004)
    _soil("Tierra", L / 2, W / 2, .17, .05)
    plants = [("planta_gazania", "flower_gazania", "flower_gazania_c"), ("planta_vinca", "periwinkle_plant", "periwinkle_plant_04"),
              ("planta_ursinia", "flower_ursinia", "flower_ursinia_c"), ("planta_gazania", "flower_gazania", "flower_gazania_d"),
              ("planta_vinca", "periwinkle_plant", "periwinkle_plant_03"), ("planta_ursinia", "flower_ursinia", "flower_ursinia_d")]
    rng = random.Random(192)
    k = 0
    for row, y in enumerate((-.17, 0, .17)):
        for col in range(7):
            x = -.66 + col * .22 + (.11 if row == 1 else 0) + rng.uniform(-.03, .03)
            if x > .70:
                continue
            slug, asset, part = plants[k % len(plants)]
            urban._plant(slug, asset, part, (x, y + rng.uniform(-.03, .03), .205), rng.uniform(0, math.tau))
            k += 1
    box("Paño de vereda", (0, 0, .015), (L + .80, W + .80, .03), M("hormigon_vereda"), bevel=.004)


def tree_pit():
    S = 1.0
    slab = box("Paño de vereda", (0, 0, .03), (S + .80, S + .80, .06), M("hormigon_vereda"), bevel=.004)
    cut(slab, cutter_box((0, 0, .03), (S + .20, S + .20, .10)))
    curb = box("Cordón", (0, 0, .045), (S + .20, S + .20, .09), M("hormigon"), bevel=.006)
    cut(curb, cutter_box((0, 0, .05), (S, S, .12)))
    box("Tierra", (0, 0, .03), (S, S, .02), M("tierra"), bevel=.002)
    _soil("Montículo de tierra", .21, .21, .035, .02)
    frame = box("Marco de rejilla", (0, 0, .075), (S, S, .01), M("fundicion"), bevel=.002)
    cut(frame, cutter_box((0, 0, .075), (S - .04, S - .04, .04)))
    grate = box("Rejilla", (0, 0, .0775), (S - .03, S - .03, .025), M("fundicion"), bevel=.003)
    cut(grate, cutter(lathe("Cortador", [(0, 0), (.22, 0), (.22, .1), (0, .1)], None, (0, 0, .03), segments=48)))
    centers = []
    for ring_r, count in ((.28, 24), (.36, 32), (.44, 40)):
        for k in range(count):
            t = k * math.tau / count
            centers.append(((ring_r * math.cos(t), ring_r * math.sin(t), .0775), (0, 0, t)))
    cs = []
    for c, r in centers:
        cb = cutter_box(c, (.055, .014, .05), r)
        CUTTERS.remove(cb)
        cs.append(cb)
    joined = merge("Cortador ranuras", cs)
    CUTTERS.append(joined)
    cut(grate, joined)
    cut(grate, cutter_box((0, 0, .0775), (.006, S, .05)))  # junta entre las dos mitades
    for x in (-.45, .45):
        for y in (-.45, .45):
            cylinder("Tornillo de rejilla", (x, y, .091), .01, .004, M("fundicion"), 6, bevel=.001)


# --------------------------------------------------------------------------- plantas

def ornamental_shrub():
    rng = random.Random(195)
    _soil("Tierra", .52, .50, 0.0, .045)
    center, rad = Vector((0, 0, .56)), Vector((.60, .56, .50))
    bumps = [(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(), rng.uniform(.05, .09)) for _ in range(14)]

    def surface(v):
        """Radio del arbusto en la dirección v: elipsoide con mechones (lóbulos suaves)."""
        k = 1.0 + sum(h * max(0.0, v.dot(d)) ** 6 for d, h in bumps) - .04
        return center + Vector((v.x * rad.x, v.y * rad.y, v.z * rad.z)) * k

    def direction(zmin=.10):
        while True:
            v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            if surface(v).z > zmin:
                return v

    segs, tips = [], []
    for m in range(9):
        base = Vector((rng.uniform(-.05, .05), rng.uniform(-.05, .05), .03))
        mid = center.lerp(surface(direction(.22)), rng.uniform(.38, .55))
        segs.append((base, mid, .022, .014))
        for _ in range(3):
            p2 = mid.lerp(center.lerp(surface(direction()), .80), .75)
            segs.append((mid, p2, .012, .007))
            for _ in range(3):
                p3 = p2.lerp(center.lerp(surface(direction()), rng.uniform(.90, .97)), .85)
                segs.append((p2, p3, .006, .002))
                tips.append((p2, p3))
    branches("Ramas", segs, M("corteza"), sides=6)

    def leaf(p, out):
        d = (out * .55 + Vector((rng.gauss(0, .45), rng.gauss(0, .45), rng.gauss(0, .35) + .2))).normalized()
        nrm = (out * .7 + Vector((0, 0, .5)) + Vector((rng.gauss(0, .35), rng.gauss(0, .35), rng.gauss(0, .2)))).normalized()
        nrm = (nrm - d * nrm.dot(d)).normalized()
        return (p - d * .01, d, nrm, rng.uniform(.050, .068), rng.randrange(len(PITOSPORO)))

    leaves = []
    # Hojas de las ramitas, hacia adentro de la copa.
    for a_, b_ in tips:
        for _ in range(45):
            p = a_.lerp(b_, rng.uniform(.3, 1.0)) + Vector((rng.gauss(0, .04), rng.gauss(0, .04), rng.gauss(0, .035)))
            leaves.append(leaf(p, (p - center).normalized()))
    # Capa exterior: cierra la silueta; más rala abajo, donde el arbusto se apoya.
    for _ in range(10500):
        v = direction(.06)
        p = surface(v)
        out = (p - center).normalized()
        p = p - out * abs(rng.gauss(0, .035))
        if p.z < .22 and rng.random() > (p.z - .06) / .16:
            continue
        leaves.append(leaf(p, out))
    leaf_cloud("Hojas", leaves, PITOSPORO, M("hoja_pitosporo"))
    lathe("Follaje interior", [(0, .18), (.38, .22), (.48, .50), (.40, .80), (.20, .93), (0, .96)], M("follaje_sombra"), (0, 0, 0), segments=24)


def privet_hedge():
    rng = random.Random(196)
    L, W, H, z0 = 2.0, .60, 1.50, .22
    box("Tierra", (0, 0, .02), (L + .10, W + .14, .04), M("tierra"), bevel=.015)
    # Tallos leñosos visibles en la base, que se pierden en la masa.
    segs = []
    for k in range(9):
        x = -L / 2 + .12 + k * (L - .24) / 8 + rng.uniform(-.04, .04)
        for j in range(rng.choice((2, 3))):
            p0 = Vector((x + rng.uniform(-.03, .03), rng.uniform(-.08, .08), .03))
            p1 = Vector((p0.x + rng.uniform(-.12, .12), p0.y + rng.uniform(-.14, .14), .55))
            segs.append((p0, p1, .016, .010))
            for _ in range(2):
                segs.append((p1.lerp(p0, .3), Vector((p1.x + rng.uniform(-.2, .2), rng.uniform(-.2, .2), rng.uniform(.75, 1.2))), .008, .004))
    branches("Tallos", segs, M("corteza"), sides=6)
    r = .09
    core = box("Masa interior", (0, 0, (z0 + H) / 2 + .03), (L - .14, W - .14, H - z0 - .10), M("follaje_sombra"), bevel=.05, segments=3)
    # Hojas sobre la superficie podada (caja con aristas redondeadas), con profundidad aleatoria.
    hx, hy = L / 2, W / 2
    faces = [("x", 1, W * (H - z0)), ("x", -1, W * (H - z0)), ("y", 1, L * (H - z0)), ("y", -1, L * (H - z0)), ("z", 1, L * W)]
    total = sum(a for *_, a in faces)
    count = 24000
    leaves = []
    for axis, s, area in faces:
        for _ in range(int(count * area / total)):
            if axis == "z":
                p = Vector((rng.uniform(-hx, hx), rng.uniform(-hy, hy), H))
            elif axis == "y":
                p = Vector((rng.uniform(-hx, hx), s * hy, rng.uniform(z0, H)))
            else:
                p = Vector((s * hx, rng.uniform(-hy, hy), rng.uniform(z0, H)))
            # Aristas redondeadas: se proyecta sobre la caja interior y se sale radio r.
            inner = Vector((max(-hx + r, min(hx - r, p.x)), max(-hy + r, min(hy - r, p.y)), min(H - r, p.z)))
            n = p - inner
            if n.length < 1e-6:
                continue
            n.normalize()
            depth = abs(rng.gauss(0, .025))
            p = inner + n * (r - depth)
            # La base ralea: menos hojas abajo, donde el cerco deja ver los tallos.
            if p.z < .45 and rng.random() > (p.z - z0) / (.45 - z0) * .9 + .1:
                continue
            p.x += rng.gauss(0, .006)
            p.y += rng.gauss(0, .006)
            d = (Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) + .6)) + n * .9).normalized()
            nrm = (n * .8 + Vector((0, 0, .45)) + Vector((rng.gauss(0, .4), rng.gauss(0, .4), rng.gauss(0, .3)))).normalized()
            nrm = (nrm - d * nrm.dot(d)).normalized()
            leaves.append((p - d * .01, d, nrm, rng.uniform(.042, .058), rng.randrange(len(LIGUSTRINA))))
    leaf_cloud("Hojas", leaves, LIGUSTRINA, M("hoja_ligustrina"))


BUILDERS = {
    166: sliding_gate, 167: up_and_over, 168: wooden_fence, 170: brick_wall, 171: party_wall, 172: power_pillar,
    173: gas_meter, 174: mailbox, 178: led_streetlight, 180: fiber_aerial, 181: nap_box, 184: tv_antenna,
    185: satellite_dish, 186: raised_tank, 187: zinc_roof, 188: tile_roof, 190: rain_downpipe, 191: perimeter_railing,
    192: sidewalk_planter, 194: tree_pit, 195: ornamental_shrub, 196: privet_hedge,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
