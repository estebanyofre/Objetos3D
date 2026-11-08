"""Lotes PR-H1 (paso 24: cercos, servicios domiciliarios, techos y plantas, 22 IDs) y PR-H2 (paso 25: patio,
pileta, mascotas, residuos y seguridad, 27 IDs) del barrio.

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
from furniture import text_mesh, frame_rect, square_tube, caster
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
    # PR-H2 (paso 25).
    200: "Pileta de natación de 6,00 × 3,00 × 1,40 m revestida en venecitas, con escalera romana, escalera de acero, skimmer, retorno, luz, borde atérmico y agua.",
    201: "Equipo de filtrado de pileta: filtro de arena con válvula selectora y manómetro, bomba con prefiltro transparente y cañerías de PVC.",
    202: "Enrollador de cobertor de pileta de 3,60 m con caballetes con ruedas, manivela y cobertor térmico enrollado y desplegado.",
    203: "Parrilla de ladrillo con leñero, mesada, parrilla de hierros en V, brasero, brasas, campana revocada y chimenea con sombrerete.",
    204: "Horno de barro sobre base de ladrillo con leñero: cúpula hueca, boca en arco, solera, chimenea de terracota y puerta de chapa.",
    206: "Reposera de aluminio con lona azul en asiento y respaldo reclinado, patas, regatones y ruedas.",
    207: "Sombrilla de patio de 2,70 m de lona cruda con ocho varillas, tirantes, faldón, mástil de madera y base.",
    208: "Hamaca paraguaya de lona verde con cordones, colgada de un soporte de caño curvado con pies.",
    209: "Pérgola de madera de 3,00 × 3,00 m con postes, escuadras, vigas, cabios y listones.",
    210: "Gazebo hexagonal de madera de 3,20 m con plataforma, barandas con balaustres y techo piramidal de tejas asfálticas.",
    211: "Casita infantil de madera con tablas solapadas, puerta abierta, ventanas con postigos, jardinera y techo rojo a dos aguas.",
    212: "Cucha para perro de madera con puerta en arco, techo a dos aguas con tejas asfálticas y plaquita con nombre.",
    213: "Comedero doble para mascotas: soporte plástico con dos platos de acero inoxidable, uno con alimento balanceado y otro con agua.",
    214: "Bebedero por gravedad para mascotas con bidón transparente con agua sobre bandeja.",
    215: "Jaula para aves de alambre con techo en arco, bandeja, puerta, perchas, comederos, columpio y argolla.",
    216: "Tendedero plegable de alas con cuerdas plastificadas y patas en X.",
    217: "Soga para tender ropa de 4 m con dos postes en T galvanizados, tres sogas, ropa colgada y broches.",
    218: "Cesto de basura domiciliario elevado de varilla con tapa, sobre poste, con una bolsa de residuos.",
    219: "Contenedor barrial de reciclables de 1100 L de polietileno verde con tapa con boca, asas, ruedas con freno y leyenda.",
    220: "Compostera doméstica de plástico negro con ranuras de ventilación, tapa con manija y compuerta inferior.",
    221: "Macetón de cemento de 0,66 m con tierra y un pitosporo.",
    229: "Carrito de supermercado de alambre cromado con manija roja, asiento rebatible, bandeja inferior y ruedas giratorias.",
    231: "Garita de vigilancia de 1,60 × 1,60 m con antepecho revocado, vidriado perimetral, puerta, losa, cartel, mesada, monitor y banqueta.",
    232: "Barrera de acceso vehicular con gabinete, baliza, brazo de 4 m con franjas rojas y blancas, goma y apoyo en horquilla.",
    233: "Teléfono público vecinal con capuchón acústico, aparato con display, teclado, ranura de tarjeta, tubo y cordón espiralado.",
    234: "Bolardo residencial de acero de 0,90 m con bandas reflectivas, placa base y bulones.",
    237: "Espejo convexo de esquina de 0,60 m con marco y visera naranja, en poste galvanizado de 2,70 m.",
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
    # Puerta con bisagras a la derecha: cerrada en reposo y animada (abre 105° hacia afuera y vuelve). En la
    # revisión humana se marcó que giraba hacia adentro del muro; ahora abre hacia quien la mira (−Y).
    from geo import pivot, keyframes
    hinge = Vector((.285, -.016, .50))
    cx = hinge.x - .28
    door = box("Puerta", (cx, hinge.y, .50), (.56, .012, .62), M("acero_galvanizado"), bevel=.002)
    slots(door, [(cx, hinge.y, z) for z in (.26, .30, .34, .66, .70, .74)], (.30, .03, .012))
    pbr._bake_modifiers(door)
    sign = box("Cartel", (cx, hinge.y - .007, .46), (.16, .002, .05), M("esmalte_amarillo"), bevel=0)
    label = text_mesh("Leyenda", "GAS", (cx, hinge.y - .0085, .46), .03, M("plastico_negro"), depth=.001)
    latch = box("Manija", (cx - .24, hinge.y - .016, .50), (.02, .02, .07), M("acero_galvanizado"), bevel=.004)
    root = pivot("Puerta móvil", tuple(hinge))
    bpy.context.view_layer.update()
    for o in (door, sign, label, latch):
        world = o.matrix_world.copy()
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
        o.matrix_world = world
    keyframes(root, "rotation_euler", [(1, (0, 0, 0)), (30, (0, 0, math.radians(105))), (60, (0, 0, 0))], "AbrirCerrar")
    bpy.context.scene.frame_set(1)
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

def shrub(seed, ground=0.0, scale=1.0, outer=10500, tip_leaves=45, mains=9):
    """Arbusto de pitosporo: ramas con corteza, hojas en las ramitas y una capa exterior ondulada que cierra la
    silueta. scale = 1 es el arbusto de 1,20 m de diámetro (city-195); ground es la cota de la tierra."""
    rng = random.Random(seed)
    g, s = ground, scale
    center, rad = Vector((0, 0, g + .56 * s)), Vector((.60, .56, .50)) * s
    bumps = [(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(), rng.uniform(.05, .09)) for _ in range(14)]

    def surface(v):
        """Radio del arbusto en la dirección v: elipsoide con mechones (lóbulos suaves)."""
        k = 1.0 + sum(h * max(0.0, v.dot(d)) ** 6 for d, h in bumps) - .04
        return center + Vector((v.x * rad.x, v.y * rad.y, v.z * rad.z)) * k

    def direction(zmin=.10):
        while True:
            v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            if surface(v).z > g + zmin * s:
                return v

    segs, tips = [], []
    for m in range(mains):
        base = Vector((rng.uniform(-.05, .05) * s, rng.uniform(-.05, .05) * s, g + .03 * s))
        mid = center.lerp(surface(direction(.22)), rng.uniform(.38, .55))
        segs.append((base, mid, .022 * s, .014 * s))
        for _ in range(3):
            p2 = mid.lerp(center.lerp(surface(direction()), .80), .75)
            segs.append((mid, p2, .012 * s, .007 * s))
            for _ in range(3):
                p3 = p2.lerp(center.lerp(surface(direction()), rng.uniform(.90, .97)), .85)
                segs.append((p2, p3, .006 * s, .002))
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
        for _ in range(tip_leaves):
            p = a_.lerp(b_, rng.uniform(.3, 1.0)) + Vector((rng.gauss(0, .04), rng.gauss(0, .04), rng.gauss(0, .035))) * s
            leaves.append(leaf(p, (p - center).normalized()))
    # Capa exterior: cierra la silueta; más rala abajo, donde el arbusto se apoya.
    for _ in range(outer):
        v = direction(.06)
        p = surface(v)
        out = (p - center).normalized()
        p = p - out * abs(rng.gauss(0, .035))
        if p.z < g + .22 * s and rng.random() > (p.z - g - .06 * s) / (.16 * s):
            continue
        leaves.append(leaf(p, out))
    leaf_cloud("Hojas", leaves, PITOSPORO, M("hoja_pitosporo"))
    lathe("Follaje interior", [(r * s, g + z * s) for r, z in [(0, .18), (.38, .22), (.48, .50), (.40, .80), (.20, .93), (0, .96)]],
          M("follaje_sombra"), (0, 0, 0), segments=24)


def ornamental_shrub():
    _soil("Tierra", .52, .50, 0.0, .045)
    shrub(195)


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


# --------------------------------------------------------------------------- PR-H2: patio, pileta, mascotas, residuos y seguridad

def fabric(name, nu, nv, point, mat, thickness=.002, soft=True):
    """Tela como grilla (nu × nv) con point(u, v) → Vector, u y v en [0, 1], con espesor real (solidify)."""
    bm = bmesh.new()
    grid = [[bm.verts.new(point(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    obj = _mesh_obj(name, bm, mat)
    mod = obj.modifiers.new("Espesor", "SOLIDIFY")
    mod.thickness, mod.offset = thickness, 0
    if soft:
        obj["soft"] = True
    return obj


def joined_cutter(objs):
    """Une varios cortadores en uno solo (un único booleano)."""
    for o in objs:
        if o in CUTTERS:
            CUTTERS.remove(o)
    obj = merge("Cortador", objs)
    CUTTERS.append(obj)
    return obj


def pool():
    L, W, top, fl = 6.0, 3.0, 1.50, .10
    earth = box("Terreno", (0, 0, .70), (L + 1.6, W + 1.6, 1.40), M("tierra"), bevel=.01)
    cut(earth, cutter_box((0, 0, .06 + .9), (L + .04, W + .04, 1.8)))
    tub = box("Vaso", (0, 0, (.08 + 1.47) / 2), (L + .04, W + .04, 1.47 - .08), M("venecita"), bevel=.003)
    cut(tub, cutter_box((0, 0, fl + 1.0), (L, W, 2.0)))
    deck = box("Solado atérmico", (0, 0, 1.45), (L + 1.6, W + 1.6, .10), M("travertino"), bevel=.004)
    cut(deck, cutter_box((0, 0, 1.45), (L + .04, W + .04, .3)))
    cope = []
    for s in (-1, 1):
        cope.append(box("Borde atérmico", (0, s * (W / 2 + .135), 1.505), (L + .60, .33, .05), M("hormigon"), bevel=.012))
        cope.append(box("Borde atérmico", (s * (L / 2 + .135), 0, 1.505), (.33, W - .06, .05), M("hormigon"), bevel=.012))
    merge("Borde atérmico", cope)
    # Escalera romana en un extremo y agua.
    for k, (depth, ztop) in enumerate(((1.05, .50), (.70, .80), (.35, 1.10))):
        box("Escalón", (-L / 2 + depth / 2, 0, (fl + ztop) / 2), (depth, W, ztop - fl), M("venecita"), bevel=.006)
    # Lámina de agua (no un volumen): con un volumen de 1,30 m la refracción oscurecía todo el vaso.
    box("Agua", (0, 0, 1.385), (L - .004, W - .004, .03), M("agua"), bevel=0)
    # Escalera de acero inoxidable con escudos.
    inox = M("cromo")
    for y in (-.25, .25):
        tube_path("Pasamanos", [(3.45, y, 1.50), (3.45, y, 2.15), (3.32, y, 2.36), (3.08, y, 2.32), (2.92, y, 2.05), (2.90, y, .70), (2.97, y, .45)], .019, inox, vertices=16, bend=.12)
        lathe("Escudo", [(0, 0), (.035, 0), (.03, .012), (0, .015)], inox, (3.45, y, 1.50))
    for z in (.62, .92, 1.22):
        box("Peldaño", (2.90, 0, z), (.07, .50, .02), M("inox_electro"), bevel=.003)
    # Skimmer, retorno y luz subacuática.
    box("Boca de skimmer", (1.5, -W / 2 + .006, 1.36), (.26, .012, .16), M("plastico_blanco_liso"), bevel=.004)
    box("Garganta de skimmer", (1.5, -W / 2 + .004, 1.36), (.22, .012, .12), M("plastico_negro"), bevel=.002)
    cylinder("Tapa de skimmer", (1.5, -W / 2 - .30, 1.505), .14, .012, M("plastico_blanco_liso"), 40, bevel=.003)
    lathe("Retorno", [(0, 0), (.04, 0), (.035, .02), (.015, .03), (0, .03)], M("plastico_blanco_liso"), (-1.0, W / 2, 1.10), "-y", 24)
    lathe("Aro de luz", [(.12, 0), (.15, 0), (.15, .01), (.12, .012)], M("inox_electro"), (0, W / 2, .80), "-y", 40, closed=True)
    lathe("Lente de luz", [(0, 0), (.12, 0), (.11, .012), (0, .016)], M("difusor_frio"), (0, W / 2, .80), "-y", 40)


def pool_pump():
    box("Base", (0, 0, .04), (1.10, .60, .08), M("hormigon"), bevel=.008)
    # Filtro de arena con válvula selectora de seis vías y manómetro.
    lathe("Tanque del filtro", [(0, .08), (.20, .08), (.25, .14), (.25, .62), (.21, .74), (.10, .79), (0, .79)], M("plastico_azul"), (-.25, 0, 0), segments=56)
    lathe("Válvula selectora", [(0, .79), (.12, .79), (.12, .86), (.10, .88), (0, .88)], M("plastico_negro"), (-.25, 0, 0), segments=40)
    box("Manija de la válvula", (-.25, 0, .905), (.20, .03, .025), M("plastico_negro"), bevel=.008)
    lathe("Manómetro", [(0, 0), (.028, 0), (.028, .018), (0, .02)], M("cromo"), (-.25, -.12, .84), "-y")
    cylinder("Esfera del manómetro", (-.25, -.141, .84), .024, .001, M("plastico_blanco_liso"), 24, AXES["-y"], bevel=0)
    for t in (math.pi / 2, -math.pi / 2, math.pi):
        rod("Boca de la válvula", (-.25 + .11 * math.cos(t), .11 * math.sin(t), .83), (-.25 + .17 * math.cos(t), .17 * math.sin(t), .83), .026, M("plastico_negro"), 20)
    # Bomba con prefiltro de tapa transparente y motor aletado.
    lathe("Motor", [(0, 0), (.085, 0), (.085, .22), (.07, .25), (0, .25)], M("chapa_prepintada"), (.18, 0, .21), "+x", 40)
    merge("Aletas del motor", [lathe("Aleta", [(.085, 0), (.093, 0), (.093, .004), (.085, .004)], M("chapa_prepintada"), (.20 + k * .022, 0, .21), "+x", 40, closed=True) for k in range(9)])
    lathe("Tapa del ventilador", [(0, 0), (.09, 0), (.09, .04), (0, .05)], M("plastico_negro"), (.43, 0, .21), "+x", 40)
    lathe("Cuerpo de bomba", [(0, 0), (.10, 0), (.105, .03), (.10, .10), (0, .11)], M("plastico_negro"), (.18, 0, .21), "-x", 40)
    lathe("Prefiltro", [(0, .08), (.085, .08), (.09, .30), (0, .30)], M("plastico_negro"), (0, 0, 0), segments=40)
    lathe("Tapa transparente", [(0, .30), (.09, .30), (.09, .36), (.07, .38), (0, .38)], M("vidrio"), (0, 0, 0), segments=40)
    lathe("Canasto", [(.06, .12), (.065, .12), (.065, .33), (.06, .33)], M("plastico_blanco"), (0, 0, 0), segments=32, closed=True)
    box("Patas de bomba", (.25, 0, .10), (.30, .18, .04), M("plastico_negro"), bevel=.006)
    pvc = M("plastico_blanco_liso")
    tube_path("Succión", [(0, -.10, .22), (0, -.32, .22), (0, -.32, .10), (0, -.32, .0)], .025, pvc, vertices=16, bend=.05)
    tube_path("Impulsión", [(.13, 0, .31), (.13, 0, .50), (.13, .22, .50), (-.25, .22, .50), (-.25, .22, .83), (-.25, .17, .83)], .025, pvc, vertices=16, bend=.06)
    tube_path("Retorno a pileta", [(-.25, -.17, .83), (-.25, -.24, .83), (-.25, -.24, .0)], .025, pvc, vertices=16, bend=.06)
    tube_path("Desagote", [(-.42, 0, .83), (-.48, 0, .83), (-.48, 0, .0)], .025, pvc, vertices=16, bend=.06)
    tube_path("Cable de la bomba", [(.33, .08, .30), (.40, .15, .25), (.48, .26, .08), (.55, .30, .02)], .004, M("plastico_negro"), vertices=8, bend=.04)


def pool_cover_reel():
    alu = M("acero_cepillado")
    for x in (-1.80, 1.80):
        for y in (-.30, .30):
            rod("Pata", (x, y, .06), (x, 0, .78), .018, alu, 12)
        rod("Travesaño", (x, -.30, .06), (x, .30, .06), .016, alu, 12)
        for y in (-.30, .30):
            cylinder("Rueda", (x, y, .06), .06, .03, M("caucho"), 28, AXES["+x"], bevel=.006)
        box("Buje", (x, 0, .78), (.06, .08, .08), M("plastico_negro"), bevel=.01)
    rod("Eje", (-1.86, 0, .78), (1.86, 0, .78), .05, alu, 24)
    lathe("Cobertor enrollado", [(0, 0), (.20, 0), (.24, .02), (.24, 3.26), (.20, 3.28), (0, 3.28)], M("plastico_azul"), (-1.64, 0, .78), "+x", 56)
    merge("Vueltas", [torus("Vuelta", (x, 0, .78), .241, .004, M("plastico_azul"), "+x", 56, 6) for x in [-1.5 + k * .25 for k in range(13)]])
    for s in (-1, 1):
        lathe("Disco", [(0, 0), (.27, 0), (.27, .012), (0, .012)], alu, (s * 1.66, 0, .78), "+x" if s < 0 else "-x", 40)
    tube_path("Manivela", [(1.86, 0, .78), (1.92, 0, .78), (1.92, 0, .55), (2.02, 0, .55)], .012, alu, vertices=10, bend=.02)
    lathe("Mango", [(0, 0), (.018, 0), (.018, .10), (0, .10)], M("plastico_negro"), (2.02, 0, .55), "+x", 16)
    # Paño desplegado: baja tangente al rollo y se apoya en el piso.
    fabric("Cobertor desplegado", 40, 2, lambda u, v: Vector((-1.62 + v * 3.24, -.24 - .2 * math.sin(u * math.pi / 2) - u * .9,
                                                              .78 - .2 * (1 - math.cos(u * math.pi / 2)) - .58 * min(1, u * 1.4) ** 1.5 + .004)), M("plastico_azul"), .003)


def brick_grill():
    brick = M("ladrillo_visto")
    base = box("Base", (0, 0, .45), (1.60, .80, .90), brick, bevel=.004)
    cut(base, cutter_box((0, -.12, .40), (1.20, .70, .55)))
    box("Mesada", (0, -.02, .93), (1.70, .86, .06), M("hormigon"), bevel=.006)
    for s in (-1, 1):
        box("Muro lateral", (s * .725, .03, 1.31), (.15, .74, .70), brick, bevel=.004)
    box("Muro de fondo", (0, .325, 1.31), (1.30, .15, .70), brick, bevel=.004)
    hood = loft("Campana", [(0, .03, 1.66, .80, .43, 8), (0, .06, 1.78, .72, .40, 8), (0, .14, 2.20, .26, .21, 8)], M("revoque"), count=48)
    box("Dintel", (0, -.37, 1.70), (1.60, .08, .10), M("hormigon"), bevel=.004)
    box("Chimenea", (0, .14, 2.50), (.50, .40, .62), M("revoque"), bevel=.006)
    prism_x("Sombrerete", [(-.28, 0), (.28, 0), (0, .16)], .64, M("acero_galvanizado"), bevel=.002).location = (0, .14, 2.92)
    for s in (-1, 1):
        rod("Soporte de sombrerete", (s * .22, .14, 2.81), (s * .22, .14, 2.92), .008, M("acero_galvanizado"), 8)
    # Parrilla en V con marco y riel; brasero a la izquierda.
    iron = M("herreria_negra")
    merge("Marco de parrilla", [box("Marco", (.12, y, 1.20), (1.04, .02, .02), iron, bevel=.002) for y in (-.29, .26)]
          + [box("Marco", (x, -.015, 1.20), (.02, .57, .02), iron, bevel=.002) for x in (-.39, .63)])
    bars = [prism_x("Hierro en V", [(-.006, .012), (0, 0), (.006, .012), (.004, .012), (0, .004), (-.004, .012)], 1.00, iron, x=.11, bevel=0) for _ in range(15)]
    for k, b in enumerate(bars):
        b.location = (0, -.27 + k * .037, 1.192)
    merge("Hierros en V", bars)
    for s in (-1, 1):
        box("Riel", (.11 + s * .52, -.02, 1.19), (.04, .60, .02), iron, bevel=.002)
    cage = [rod("Barrote de brasero", (-.62 + i * .05, -.18, .97), (-.62 + i * .05, -.18, 1.40), .006, iron, 8) for i in range(5)]
    cage += [rod("Barrote de brasero", (-.62 + i * .05, .12, .97), (-.62 + i * .05, .12, 1.40), .006, iron, 8) for i in range(5)]
    cage += [rod("Aro de brasero", (-.62, y, z), (-.42, y, z), .006, iron, 8) for y in (-.18, .12) for z in (1.10, 1.38)]
    merge("Brasero", cage)
    rng = random.Random(203)
    box("Lecho de ceniza", (0, -.02, .965), (1.28, .58, .012), M("ceniza"), bevel=.004)
    coals, embers = [], []
    # Montículos de brasas bajo la parrilla y carbón en el brasero.
    piles = [((-.20, -.05), .16, 70), ((.30, .02), .14, 55), ((-.52, -.03), .09, 40)]
    for (px, py), spread, count in piles:
        for _ in range(count):
            r = spread * math.sqrt(rng.random())
            t = rng.uniform(0, math.tau)
            x, y = px + r * math.cos(t), py + r * math.sin(t) * .8
            z = .975 + (1 - r / spread) * .05 * rng.random()
            c = sphere("Carbón", (x, y, z), rng.uniform(.014, .026), M("pintura_equipo"), segments=8)
            c.scale = (rng.uniform(.8, 1.3), rng.uniform(.6, 1.0), rng.uniform(.5, .8))
            c.rotation_euler.z = rng.uniform(0, math.tau)
            hot = r / spread < .7 and rng.random() < .45
            (embers if hot else coals).append(c)
    merge("Carbón", coals)
    for e in embers:
        e.data.materials[0] = M("brasas")
    merge("Brasas", embers)
    logs = [rod("Leña", (rng.uniform(-.5, -.3), -.25 + k * .09, .14 + (k % 2) * .09), (rng.uniform(.3, .5), -.25 + k * .09, .14 + (k % 2) * .09), .04, M("corteza"), 8) for k in range(5)]
    merge("Leña", logs)


def mud_oven():
    """Horno de barro: cúpula hueca sobre losa y base de ladrillo con leñero; boca en arco con portal de barro y
    puerta de chapa colocada; chimenea con collarín y sombrerete."""
    brick = M("ladrillo_visto")
    base = box("Base", (0, 0, .425), (1.30, 1.30, .85), brick, bevel=.004)
    cut(base, cutter_box((0, -.35, .40), (.90, .70, .50)))
    box("Losa", (0, 0, .89), (1.40, 1.40, .08), M("hormigon"), bevel=.006)

    def arc(r, h, a0, a1, step):
        return [(r * math.cos(math.radians(a)), .93 + h * math.sin(math.radians(a))) for a in range(a0, a1, step)]
    prof = [(.50, .93), (.62, .93)] + arc(.62, .58, 10, 90, 10) + [(0, 1.51), (0, 1.39)] + arc(.50, .46, 80, 0, -10)
    dome = lathe("Cúpula de barro", prof, M("barro"), segments=48, closed=True)
    # Boca en arco: el corte y el portal comparten el mismo contorno (arco de medio punto de 0,40 m).
    def arch(r, z0, n=16):
        return [(r, z0)] + [(r * math.cos(math.pi * k / n), z0 + .12 + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-r, z0)]
    inner = arch(.20, .935)
    cut(dome, cutter(extrude_y("Cortador", list(reversed(inner)), -.80, -.30, M("barro"), bevel=0)))
    outer = arch(.28, .935)
    portal = extrude_y("Portal de la boca", list(reversed(outer)), -.68, -.50, M("barro"), bevel=.008)
    cut(portal, cutter(extrude_y("Cortador", list(reversed(inner)), -.80, -.40, M("barro"), bevel=0)))
    box("Umbral", (0, -.62, .94), (.48, .16, .02), M("ladrillo_viejo"), bevel=.003)
    box("Solera", (0, 0, .935), (.98, .98, .01), M("ladrillo_viejo"), bevel=.002)
    door = extrude_y("Puerta", list(reversed(arch(.195, .951))), -.668, -.662, M("herreria_negra"), bevel=.001)
    handle_bar("Manija de la puerta", (-.08, -.668, 1.07), (.08, -.668, 1.07), .035, .008, M("herreria_negra"))
    # Chimenea de terracota asentada en la cúpula, con collarín de barro y sombrerete de chapa.
    zc = .93 + .58 * math.sqrt(1 - (.26 / .62) ** 2)
    lathe("Collarín", [(.10, zc - .06), (.13, zc - .06), (.08, zc + .06), (.06, zc + .06)], M("barro"), (0, -.26, 0), segments=32, closed=True)
    lathe("Chimenea", [(.045, zc - .05), (.058, zc - .05), (.058, zc + .30), (.045, zc + .30)], M("terracota"), (0, -.26, 0), segments=24, closed=True)
    lathe("Sombrerete", [(0, zc + .40), (.10, zc + .34), (.105, zc + .33), (.0, zc + .385)], M("acero_galvanizado"), (0, -.26, 0), segments=24, closed=True)
    for k in range(3):
        t = k * math.tau / 3
        rod("Patita", (.05 * math.cos(t), -.26 + .05 * math.sin(t), zc + .29), (.07 * math.cos(t), -.26 + .07 * math.sin(t), zc + .345), .004, M("acero_galvanizado"), 6)
    merge("Leña", [rod("Leña", (-.38, -.62 + k * .11, .10 + (k % 2) * .08), (.38, -.62 + k * .11, .10 + (k % 2) * .08), .045, M("corteza"), 8) for k in range(5)])


def sun_lounger():
    alu = M("acero_cepillado")
    for s in (-1, 1):
        y = s * .30
        tube_path("Larguero", [(.95, y, .30), (-.25, y, .30)], .016, alu, vertices=12, bend=0)
        tube_path("Respaldo", [(-.25, y, .30), (-.25 - .78 * math.cos(math.radians(50)), y, .30 + .78 * math.sin(math.radians(50)))], .016, alu, vertices=12, bend=0)
        rod("Pata delantera", (.88, y, .30), (.88, y, .015), .016, alu, 12)
        lathe("Regatón", [(0, 0), (.02, 0), (.02, .02), (0, .02)], M("plastico_negro"), (.88, y, 0))
        rod("Pata trasera", (-.20, y, .30), (-.55, y, .07), .016, alu, 12)
        cylinder("Rueda", (-.55, y + s * .02, .07), .07, .025, M("plastico_negro"), 28, AXES["+y"], bevel=.006)
        rod("Puntal del respaldo", (-.40, y, .30), (-.55, y, .62), .012, alu, 10)
    for x in (.95, -.25):
        rod("Travesaño", (x, -.30, .30), (x, .30, .30), .014, alu, 10)
    xb, zb = -.25 - .78 * math.cos(math.radians(50)), .30 + .78 * math.sin(math.radians(50))
    rod("Travesaño", (xb, -.30, zb), (xb, .30, zb), .014, alu, 10)
    fabric("Lona del asiento", 24, 8, lambda u, v: Vector((-.23 + u * 1.16, -.285 + v * .57, .312 - .025 * math.sin(math.pi * u) * math.sin(math.pi * v))), M("lona_azul"), .003)
    a = math.radians(50)
    fabric("Lona del respaldo", 16, 8, lambda u, v: Vector((-.26 - u * .74 * math.cos(a) + .02 * math.sin(math.pi * u) * math.sin(math.pi * v) * math.sin(a),
                                                           -.285 + v * .57, .315 + u * .74 * math.sin(a) + .02 * math.sin(math.pi * u) * math.sin(math.pi * v) * math.cos(a))), M("lona_azul"), .003)


def patio_umbrella():
    box("Base", (0, 0, .03), (.50, .50, .06), M("hormigon"), bevel=.01)
    lathe("Base de anclaje", [(0, .06), (.08, .06), (.04, .14), (.035, .30), (0, .30)], M("plastico_negro"), segments=32)
    rod("Mástil", (0, 0, .10), (0, 0, 2.42), .022, M("madera_exterior"), 20)
    lathe("Corredera", [(.024, 0), (.04, 0), (.04, .08), (.024, .08)], M("plastico_negro"), (0, 0, 1.86), segments=24, closed=True)
    lathe("Remate", [(0, 0), (.035, 0), (.04, .03), (.02, .07), (0, .08)], M("madera_exterior"), (0, 0, 2.44), segments=24)
    n, R, apex, edge = 8, 1.35, 2.44, 2.10
    ribs = []
    for k in range(n):
        t = k * math.tau / n
        d = Vector((math.cos(t), math.sin(t), 0))
        pts = [Vector((0, 0, apex)) + d * R * f + Vector((0, 0, -(apex - edge) * f - .10 * math.sin(math.pi * f) * 0)) for f in (0, .35, .7, 1.0)]
        ribs.append(tube_path("Varilla", [p - Vector((0, 0, .008)) for p in pts], .006, M("madera_exterior"), vertices=8, bend=0))
        ribs.append(rod("Tirante", (0, 0, 1.94), Vector((0, 0, apex)) + d * R * .45 - Vector((0, 0, (apex - edge) * .45 + .01)), .005, M("madera_exterior"), 8))
    merge("Varillaje", ribs)
    panels = []
    for k in range(n):
        t0, t1 = k * math.tau / n, (k + 1) * math.tau / n

        def p(u, v, t0=t0, t1=t1):
            a = Vector((math.cos(t0), math.sin(t0), 0)).lerp(Vector((math.cos(t1), math.sin(t1), 0)), v) * u * R
            sag = .05 * u * math.sin(math.pi * v)
            return Vector((a.x, a.y, apex - (apex - edge) * u - sag))
        panels.append(fabric("Paño", 12, 6, p, M("lona_cruda"), .002))
        def flap(u, v, t0=t0, t1=t1):
            a = Vector((math.cos(t0), math.sin(t0), 0)).lerp(Vector((math.cos(t1), math.sin(t1), 0)), v) * R
            return Vector((a.x, a.y, edge - .005 - .13 * u + .03 * math.sin(math.pi * v) * (1 - u) * 0))
        panels.append(fabric("Faldón", 2, 6, flap, M("lona_cruda"), .002))
    merge("Lona", panels)


def hammock():
    iron = M("herreria_negra")
    tube_path("Soporte", [(-1.65, 0, 1.30), (-1.45, 0, .60), (-1.15, 0, .05), (1.15, 0, .05), (1.45, 0, .60), (1.65, 0, 1.30)], .03, iron, vertices=16, bend=.45)
    for x in (-1.0, 1.0):
        rod("Pie", (x, -.45, .05), (x, .45, .05), .025, iron, 12)
        for y in (-.45, .45):
            lathe("Regatón", [(0, 0), (.03, 0), (.03, .02), (0, .02)], M("plastico_negro"), (x, y, 0))
    for s in (-1, 1):
        torus("Gancho", (s * 1.62, 0, 1.24), .03, .006, M("acero_galvanizado"), "+y", 20, 6)
    xe = 1.05
    def surf(u, v):
        x = -xe + 2 * xe * u
        w = .05 + .42 * math.sin(math.pi * u) ** .7
        y = (v * 2 - 1) * w
        z = 1.00 - .48 * math.sin(math.pi * u) + .10 * (v * 2 - 1) ** 2 * math.sin(math.pi * u) ** .5
        return Vector((x, y, z))
    fabric("Paño de hamaca", 40, 16, surf, M("lona_verde"), .004)
    strings = []
    for s in (-1, 1):
        for j in range(9):
            v = j / 8
            p = surf(0 if s < 0 else 1, v)
            strings.append(rod("Cordón", p, (s * 1.60, 0, 1.22), .003, M("lona_cruda"), 6))
        lathe("Atadura", [(0, 0), (.02, 0), (.02, .06), (0, .06)], M("lona_cruda"), (s * xe, 0, 1.00), "+x" if s > 0 else "-x", 12)
    merge("Cordones", strings)


def pergola():
    wood = M("madera_exterior")
    for x in (-1.44, 1.44):
        for y in (-1.44, 1.44):
            box("Poste", (x, y, 1.20), (.12, .12, 2.40), wood, bevel=.004)
            box("Base de poste", (x, y, .05), (.14, .14, .10), M("acero_galvanizado"), bevel=.002)
            rod("Escuadra", (x, y, 2.05), (x - math.copysign(.38, x), y, 2.42), .03, wood, 4)
    for y in (-1.44, 1.44):
        box("Viga", (0, y, 2.50), (3.60, .075, .20), wood, bevel=.004)
    merge("Cabios", [box("Cabio", (-1.50 + k * .50, 0, 2.675), (.05, 3.60, .15), wood, bevel=.003) for k in range(7)])
    merge("Listones", [box("Listón", (0, -1.65 + k * .30, 2.7725), (3.40, .045, .045), wood, bevel=.002) for k in range(12)])


def gazebo():
    wood = M("madera_exterior")
    R = 1.60
    corners = [Vector((R * math.cos(k * math.tau / 6), R * math.sin(k * math.tau / 6), 0)) for k in range(6)]
    poly("Plataforma", [(c.x, c.y, 0) for c in corners] + [(c.x, c.y, .15) for c in corners],
         [list(range(6))[::-1], list(range(6, 12))] + [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)], wood, bevel=.004)
    posts, rails, bal = [], [], []
    for k, c in enumerate(corners):
        p = c * .94
        posts.append(box("Poste", (p.x, p.y, 1.29), (.10, .10, 2.28), wood, bevel=.004))
        posts[-1].rotation_euler.z = k * math.tau / 6
        q = corners[(k + 1) % 6] * .94
        rails.append(rod("Viga perimetral", (p.x, p.y, 2.40), (q.x, q.y, 2.40), .06, wood, 4))
        if k == 4:
            continue  # acceso
        for z in (.30, .95):
            rails.append(rod("Baranda", (p.x, p.y, z), (q.x, q.y, z), .035, wood, 4))
        for i in range(1, 12):
            m = p.lerp(q, i / 12)
            bal.append(box("Balaustre", (m.x, m.y, .625), (.035, .035, .65), wood, bevel=.002))
    merge("Postes", posts)
    merge("Vigas y barandas", rails)
    merge("Balaustres", bal)
    # Techo piramidal: entablonado, cabios y hiladas de tejas asfálticas (cada hilada monta sobre la anterior).
    Ro, z0, apex = 1.93, 2.20, 3.35
    ring = [Vector((Ro * math.cos(k * math.tau / 6), Ro * math.sin(k * math.tau / 6), z0)) for k in range(6)]
    top = Vector((0, 0, apex))
    bm = bmesh.new()
    for k in range(6):
        a, b = ring[k], ring[(k + 1) % 6]
        n0 = (b - a).cross(top - a).normalized()
        if n0.z < 0:
            n0 = -n0
        for i in range(10):
            f0, f1 = i / 10, min(1, (i + 1.35) / 10)
            quad = [a.lerp(top, f0) + n0 * .02, b.lerp(top, f0) + n0 * .02, b.lerp(top, f1) + n0 * .008, a.lerp(top, f1) + n0 * .008]
            face = bm.faces.new([bm.verts.new(q) for q in quad])
            face.normal_update()
            if face.normal.dot(n0) < 0:
                face.normal_flip()
    shingles = _mesh_obj("Tejas asfálticas", bm, M("asfalto"))
    mod = shingles.modifiers.new("Espesor", "SOLIDIFY")
    mod.thickness, mod.offset = .008, 1
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ring] + [bm.verts.new(top)]
    for k in range(6):
        bm.faces.new((vs[k], vs[(k + 1) % 6], vs[6]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    deck = _mesh_obj("Entablonado del techo", bm, wood)
    deck.modifiers.new("Espesor", "SOLIDIFY").thickness = .02
    rafters = []
    for k in range(6):
        p = corners[k] * .94 + Vector((0, 0, 2.42))
        t = top - Vector((0, 0, .07))
        d = (p - t).normalized()
        rafters.append(rod("Cabio", t, t + d * ((p - t).length + .45), .035, wood, 4))
    merge("Cabios del techo", rafters)
    lathe("Remate", [(0, 0), (.08, 0), (.06, .10), (.02, .25), (0, .27)], M("acero_galvanizado"), (0, 0, apex - .02), segments=24)


def kids_playhouse():
    wood = M("madera_exterior")
    box("Plataforma", (0, 0, .05), (1.40, 1.20, .10), wood, bevel=.004)
    W, D, H, z0 = 1.20, 1.00, 1.20, .10
    walls = []
    for k in range(10):
        z = z0 + .06 + k * .12
        for s in (-1, 1):
            walls.append(box("Tabla", (0, s * D / 2, z), (W, .025, .125), wood, bevel=.003))
            walls.append(box("Tabla", (s * W / 2, 0, z), (.025, D, .125), wood, bevel=.003))
    wall = merge("Paredes", walls)
    cut(wall, joined_cutter([cutter_box((-.20, -D / 2, z0 + .45), (.45, .2, .90)), cutter_box((W / 2, .05, z0 + .75), (.2, .40, .35)),
                             cutter_box((.30, -D / 2, z0 + .75), (.35, .2, .30))]))
    trim = M("chapa_prepintada")
    x, y, w, h = W / 2 + .013, .05, .40, .35
    for dy in (-1, 1):
        box("Marco de ventana", (x, y + dy * (w / 2 + .02), z0 + .75), (.03, .04, h + .08), trim, bevel=.003)
        box("Postigo", (x + .02, y + dy * (w / 2 + .14), z0 + .75), (.02, .20, h + .04), M("esmalte_azul"), bevel=.003)
    for dz in (-1, 1):
        box("Marco de ventana", (x, y, z0 + .75 + dz * (h / 2 + .02)), (.03, w + .08, .04), trim, bevel=.003)
    box("Parteluz", (x - .01, y, z0 + .75), (.02, .025, h), trim, bevel=.002)
    x, y, w, h = .30, -D / 2 - .013, .35, .30
    for dx in (-1, 1):
        box("Marco de ventana", (x + dx * (w / 2 + .02), y, z0 + .75), (.04, .03, h + .08), trim, bevel=.003)
    for dz in (-1, 1):
        box("Marco de ventana", (x, y, z0 + .75 + dz * (h / 2 + .02)), (w + .08, .03, .04), trim, bevel=.003)
    box("Parteluz", (x, y + .01, z0 + .75), (.025, .02, h), trim, bevel=.002)
    box("Jardinera", (x, y - .08, z0 + .55), (w + .10, .14, .10), wood, bevel=.004)
    frame_rect("Marco de puerta", -.445, .045, z0, z0 + .92, -D / 2 - .015, .04, trim, depth=.03)
    door = box("Puerta", (0, 0, 0), (.44, .03, .86), M("esmalte_azul"), bevel=.004)
    knob = lathe("Pomo", [(0, 0), (.02, 0), (.02, .03), (0, .035)], M("cromo"), (.17, -.015, 0), "-y", 16)
    bpy.context.view_layer.update()
    turn = Matrix.Translation((-.42, -D / 2 - .02, z0 + .45)) @ Matrix.Rotation(math.radians(-60), 4, "Z") @ Matrix.Translation((.22, 0, 0))
    for o in (door, knob):
        o.matrix_world = turn @ o.matrix_world
    # Techo a dos aguas rojo con cumbrera; hastiales de madera.
    ridge, eave = z0 + H + .52, z0 + H
    pitch = math.atan(.52 / .60)
    for s in (-1, 1):
        b = box("Faldón", (0, s * .30, (ridge + eave) / 2 + .03), (W + .30, .84, .03), M("esmalte_rojo_liso"), bevel=.004)
        b.rotation_euler.x = -s * pitch
    rod("Cumbrera", (-(W + .30) / 2, 0, ridge + .05), ((W + .30) / 2, 0, ridge + .05), .03, M("esmalte_rojo_liso"), 12)
    for s in (-1, 1):
        g = extrude_y("Hastial", [(-D / 2, eave), (D / 2, eave), (0, ridge)], -.0125, .0125, wood, bevel=.002)
        g.rotation_euler.z = math.pi / 2
        g.location.x = s * W / 2


def doghouse():
    wood = M("madera_exterior")
    for y in (-.25, .25):
        box("Listón de apoyo", (0, y, .03), (.90, .06, .06), wood, bevel=.003)
    box("Piso", (0, 0, .075), (.90, .70, .03), wood, bevel=.003)
    W, D, H = .90, .70, .55
    eave, ridge = .09 + H, .09 + H + .28
    walls = [box("Pared", (0, s * (D / 2 - .01), .09 + H / 2), (W, .02, H), wood, bevel=.002) for s in (-1, 1)]
    walls += [box("Pared", (s * (W / 2 - .01), 0, .09 + H / 2), (.02, D, H), wood, bevel=.002) for s in (-1, 1)]
    for s in (-1, 1):
        g = extrude_y("Hastial", [(-D / 2, eave), (D / 2, eave), (0, ridge)], -.01, .01, wood, bevel=.002)
        g.rotation_euler.z = math.pi / 2
        g.location.x = s * (W / 2 - .01)
        walls.append(g)
    shell = merge("Paredes", walls)
    cut(shell, joined_cutter([cutter_box((-W / 2, 0, .09 + .17), (.1, .30, .34)), lathe("c", [(0, 0), (.15, 0), (.15, .1), (0, .1)], None, (-W / 2 - .05, 0, .43), "+x", 32)]))
    merge("Juntas de tablas", [box("Junta", (x, s * (D / 2 + .001), .09 + H / 2), (.004, .002, H), M("pintura_equipo"), bevel=0)
                               for x in [-.36 + k * .12 for k in range(7)] for s in (-1, 1)])
    # Techo a dos aguas con hiladas de tejas asfálticas.
    run = D / 2 + .08
    pitch = math.atan(.28 / (D / 2))
    slope = run / math.cos(pitch)

    def on_roof(s, t, h):
        """Punto a la fracción t de la pendiente (0 alero, 1 cumbrera) y h sobre el plano del techo."""
        y = s * run * (1 - t)
        z = eave - .08 * math.tan(pitch) + run * t * math.tan(pitch)
        return Vector((0, y + s * h * math.sin(pitch), z + h * math.cos(pitch)))
    for s in (-1, 1):
        b = box("Faldón", on_roof(s, .5, .012), (W + .16, slope, .02), wood, bevel=.003)
        b.rotation_euler.x = -s * pitch
        rows = []
        for i in range(6):
            c = box("Hilada", on_roof(s, (i + .5) / 6, .025 + .004 * (i % 2)), (W + .18, slope / 6 + .03, .006), M("asfalto"), bevel=.001)
            c.rotation_euler.x = -s * pitch
            rows.append(c)
        merge("Tejas asfálticas", rows)
    box("Cumbrera", (0, 0, ridge + .04), (W + .18, .08, .02), M("asfalto"), bevel=.004)
    box("Plaquita", (-W / 2 - .005, .22, .55), (.003, .14, .05), M("bronce"), bevel=.001)
    text_mesh("Nombre", "TOBY", (-W / 2 - .008, .22, .55), .03, M("plastico_negro"), rotation=(math.pi / 2, 0, -math.pi / 2), depth=.002)


def pet_feeder():
    stand = loft("Soporte", [(0, 0, 0, .21, .12, 6), (0, 0, .07, .20, .11, 6), (0, 0, .075, .19, .10, 6)], M("plastico_negro"), count=48)
    for x in (-.10, .10):
        cut(stand, cutter(lathe("Cortador", [(0, 0), (.072, 0), (.072, .2), (0, .2)], None, (x, 0, .03), segments=40)))
        lathe("Plato", [(0, .02), (.055, .02), (.075, .07), (.085, .085), (.087, .083), (.078, .07), (.058, .026), (0, .026)], M("inox_electro"), (x, 0, 0), segments=48)
    rng = random.Random(213)
    pellets = []
    for _ in range(140):
        r = .06 * math.sqrt(rng.random())
        t = rng.uniform(0, math.tau)
        z = .03 + (.045 - r * .4) * rng.random()
        p = cylinder("Croqueta", (-.10 + r * math.cos(t), r * math.sin(t), z), .0065, .008, M("alimento"), 7, bevel=0)
        p.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), 0)
        pellets.append(p)
    merge("Alimento", pellets)
    lathe("Agua", [(0, .04), (.066, .04), (.066, .06), (0, .06)], M("agua"), (.10, 0, 0), segments=40)


def pet_waterer():
    lathe("Base", [(0, 0), (.14, 0), (.15, .02), (.15, .06), (.145, .065), (.13, .03), (0, .03)], M("plastico_blanco_liso"), segments=48)
    lathe("Agua de la bandeja", [(0, .03), (.135, .03), (.14, .05), (0, .05)], M("agua"), segments=48)
    lathe("Torre", [(0, .03), (.095, .03), (.095, .10), (.06, .12), (0, .12)], M("plastico_blanco_liso"), (0, .03, 0), segments=40)
    prof = [(.03, .11), (.05, .14), (.09, .16), (.10, .19), (.10, .40), (.09, .44), (.06, .46), (0, .465)]
    lathe("Botella", [(0, .11)] + prof, M("vidrio"), (0, .03, 0), segments=48)
    lathe("Agua de la botella", [(0, .12), (.028, .12), (.045, .14), (.085, .16), (.093, .19), (.093, .34), (0, .34)], M("agua"), (0, .03, 0), segments=40)


def bird_cage():
    base = loft("Bandeja", [(0, 0, 0, .25, .17, 8), (0, 0, .10, .24, .16, 8), (0, 0, .105, .235, .155, 8)], M("plastico_blanco_liso"), count=48)
    wire = M("cromo")
    W, D, z0, z1, arch = .44, .28, .105, .50, .08
    wires = []
    for i in range(31):
        x = -W / 2 + i * W / 30
        for s in (-1, 1):
            wires.append(rod("Alambre", (x, s * D / 2, z0), (x, s * D / 2, z1), .0016, wire, 6))
        wires.append(tube_path("Alambre de arco", [(x, D / 2 * math.cos(t), z1 + arch * math.sin(t)) for t in [k * math.pi / 12 for k in range(13)]], .0016, wire, vertices=6, bend=0))
    for i in range(1, 20):
        y = -D / 2 + i * D / 20
        for s in (-1, 1):
            zt = z1 + arch * math.sqrt(max(0, 1 - (y / (D / 2)) ** 2))
            wires.append(rod("Alambre", (s * W / 2, y, z0), (s * W / 2, y, zt), .0016, wire, 6))
    for z in (z0 + .005, .30, z1):
        wires.append(tube_path("Aro", [(-W / 2, -D / 2, z), (W / 2, -D / 2, z), (W / 2, D / 2, z), (-W / 2, D / 2, z), (-W / 2, -D / 2, z)], .0025, wire, vertices=6, bend=0))
    for s in (-1, 1):
        wires.append(tube_path("Arco lateral", [(s * W / 2, D / 2 * math.cos(t), z1 + arch * math.sin(t)) for t in [k * math.pi / 16 for k in range(17)]], .0025, wire, vertices=6, bend=0))
    merge("Alambrado", wires)
    frame_rect("Puerta", -.07, .07, z0 + .03, z0 + .19, -D / 2 - .004, .006, wire, depth=.004)
    for x in (-.12, .10):
        rod("Percha", (x, -D / 2, .24 + (.05 if x > 0 else 0)), (x, D / 2, .24 + (.05 if x > 0 else 0)), .007, M("madera_exterior"), 10)
    for x in (-.17, .17):
        box("Comedero", (x, -D / 2 + .03, .20), (.06, .05, .05), M("plastico_naranja"), bevel=.006)
    torus("Columpio", (0, 0, .42), .07, .002, wire, "+y", 32, 6)
    rod("Palito del columpio", (-.06, 0, .36), (.06, 0, .36), .005, M("madera_exterior"), 8)
    torus("Argolla", (0, 0, z1 + arch + .035), .03, .004, wire, "+y", 24, 6)


def folding_airer():
    white = M("chapa_prepintada")
    L, Wc, z = 1.10, .52, .92
    for s in (-1, 1):
        rod("Larguero", (-L / 2, s * Wc / 2, z), (L / 2, s * Wc / 2, z), .011, white, 12)
    for x in (-L / 2, L / 2):
        rod("Cabezal", (x, -Wc / 2, z), (x, Wc / 2, z), .011, white, 12)
    wires = [rod("Cuerda", (-L / 2, -Wc / 2 + k * Wc / 7, z + .004), (L / 2, -Wc / 2 + k * Wc / 7, z + .004), .0025, M("plastico_blanco"), 6) for k in range(1, 7)]
    a = math.radians(40)
    for s in (-1, 1):
        y0 = s * Wc / 2
        y1, z1 = y0 + s * .45 * math.cos(a), z + .45 * math.sin(a)
        for x in (-L / 2, L / 2):
            rod("Ala", (x, y0, z), (x, y1, z1), .009, white, 10)
        rod("Ala", (-L / 2, y1, z1), (L / 2, y1, z1), .009, white, 10)
        for k in range(1, 5):
            f = k / 5
            wires.append(rod("Cuerda", (-L / 2, y0 + (y1 - y0) * f, z + (z1 - z) * f + .003), (L / 2, y0 + (y1 - y0) * f, z + (z1 - z) * f + .003), .0025, M("plastico_blanco"), 6))
    merge("Cuerdas", wires)
    for x in (-L / 2 + .06, L / 2 - .06):
        for s in (-1, 1):
            rod("Pata", (x, s * Wc / 2 * .8, z - .01), (x, -s * .34, .02), .011, white, 12)
            lathe("Regatón", [(0, 0), (.016, 0), (.016, .025), (0, .025)], M("plastico_blanco"), (x, -s * .34, 0))
        rod("Traba", (x, -.15, .45), (x, .15, .45), .006, white, 8)


def clothesline():
    galv = M("acero_galvanizado")
    span = 4.0
    for x in (-span / 2, span / 2):
        rod("Poste", (x, 0, 0), (x, 0, 2.00), .03, galv, 16)
        rod("Travesaño", (x, -.38, 1.95), (x, .38, 1.95), .02, galv, 12)
        lathe("Tapón", [(0, 0), (.032, 0), (.032, .02), (0, .03)], M("plastico_negro"), (x, 0, 2.00))
        box("Dado", (x, 0, .03), (.18, .18, .06), M("hormigon"), bevel=.008)
    lines = []
    sag = .10
    def rope(y, x):
        return 1.95 - sag * (1 - (2 * x / span) ** 2)
    for y in (-.32, 0, .32):
        lines.append(tube_path("Soga", [(x, y, rope(y, x)) for x in [-span / 2 + span * k / 30 for k in range(31)]], .003, M("lino_blanco"), vertices=6, bend=0))
    merge("Sogas", lines)
    rng = random.Random(217)
    pins = []
    for (x0, w, h, y, mat) in ((-1.20, .50, .90, -.32, "lona_azul"), (-.30, .70, .55, -.32, "lino_blanco"), (.55, .40, .60, 0, "lona_verde"), (1.15, .45, .80, .32, "tapizado_pizarra")):
        def drape(u, v, x0=x0, w=w, h=h, y=y):
            x = x0 + u * w
            zr = rope(y, x)
            t = (v * 2 - 1) * h
            side = math.copysign(1, t) if abs(t) > 1e-9 else 0
            fold = min(abs(t), .015)
            return Vector((x, y + side * (fold + .004 * abs(t) / h) + .01 * math.sin(u * 9 + v * 3) * abs(t) / h, zr + .004 - max(0, abs(t) - fold)))
        fabric("Prenda", 16, 24, drape, M(mat), .003)
        for xp in (x0 + .05, x0 + w - .05):
            zp = rope(y, xp)
            pins.append(box("Broche", (xp, y, zp - .02), (.012, .02, .07), M("madera_exterior"), bevel=.003))
    for x in (1.7, 1.75, -1.75):
        pins.append(box("Broche", (x, 0, rope(0, x) - .02), (.012, .02, .07), M("madera_exterior"), bevel=.003))
    merge("Broches", pins)


def household_bin():
    iron = M("herreria_negra")
    box("Placa", (0, .10, .006), (.18, .18, .012), iron, bevel=.002)
    box("Poste", (0, .10, .50), (.05, .05, .98), iron, bevel=.003)
    W, D, z0, z1 = .55, .40, .98, 1.32
    edges = []
    for z in (z0, z1):
        edges.append(tube_path("Marco", [(-W / 2, -D / 2, z), (W / 2, -D / 2, z), (W / 2, D / 2, z), (-W / 2, D / 2, z), (-W / 2, -D / 2, z)], .009, iron, vertices=6, bend=0))
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2):
            edges.append(rod("Esquinero", (x, y, z0), (x, y, z1), .009, iron, 6))
    mesh = []
    for i in range(1, 11):
        x = -W / 2 + i * W / 11
        for y in (-D / 2, D / 2):
            mesh.append(rod("Varilla", (x, y, z0), (x, y, z1), .0035, iron, 6))
        mesh.append(rod("Varilla", (x, -D / 2, z0), (x, D / 2, z0), .0035, iron, 6))
    for j in range(1, 8):
        y = -D / 2 + j * D / 8
        for x in (-W / 2, W / 2):
            mesh.append(rod("Varilla", (x, y, z0), (x, y, z1), .0035, iron, 6))
        mesh.append(rod("Varilla", (-W / 2, y, z0), (W / 2, y, z0), .0035, iron, 6))
    for z in [z0 + k * (z1 - z0) / 5 for k in range(1, 5)]:
        mesh.append(tube_path("Varilla", [(-W / 2, -D / 2, z), (W / 2, -D / 2, z), (W / 2, D / 2, z), (-W / 2, D / 2, z), (-W / 2, -D / 2, z)], .0035, iron, vertices=6, bend=0))
    merge("Canasto", edges + mesh)
    lid = [tube_path("Tapa", [(-W / 2, -D / 2, z1 + .012), (W / 2, -D / 2, z1 + .012), (W / 2, D / 2, z1 + .012), (-W / 2, D / 2, z1 + .012), (-W / 2, -D / 2, z1 + .012)], .008, iron, vertices=6, bend=0)]
    lid += [rod("Varilla de tapa", (x, -D / 2, z1 + .012), (x, D / 2, z1 + .012), .0035, iron, 6) for x in [-W / 2 + i * W / 11 for i in range(1, 11)]]
    merge("Tapa", lid)
    for x in (-.15, .15):
        cylinder("Bisagra", (x, D / 2, z1 + .006), .008, .04, M("acero_galvanizado"), 10, AXES["+x"], bevel=.001)
    bag = sphere("Bolsa de residuos", (.02, 0, z0 + .14), .2, M("bolsa_residuos"), segments=48)
    bag.scale = (1.05, .78, .70)
    tex = bpy.data.textures.new("Arrugas", "VORONOI")
    tex.noise_scale = .06
    disp = bag.modifiers.new("Arrugas", "DISPLACE")
    disp.texture, disp.strength, disp.mid_level = tex, .035, .5
    lathe("Nudo", [(0, 0), (.025, 0), (.035, .03), (.01, .07), (0, .075)], M("plastico_negro"), (.05, .02, z0 + .27), segments=12)


def recycling_bin():
    green = M("plastico_verde")
    body = loft("Cuerpo", [(0, 0, .26, .58, .40, 8), (0, 0, 1.18, .66, .48, 8), (0, 0, 1.22, .69, .51, 8)], green, count=64)
    ribs = merge("Nervios", [box("Nervio", (x, 0, .75), (.05, .03, .82), green, bevel=.008) for x in (-.35, 0, .35)])
    for v in ribs.data.vertices:
        v.co.y += -(.415 + (v.co.z - .26) * .087)
    ribs.data.update()
    box("Borde superior", (0, 0, 1.245), (1.40, 1.04, .05), green, bevel=.012)
    lid = loft("Tapa", [(0, 0, 1.27, .70, .52, 8), (0, 0, 1.30, .69, .51, 8), (0, 0, 1.33, .64, .46, 6)], green, count=64)
    cut(lid, cutter_box((0, -.20, 1.32), (.42, .12, .2)))
    box("Boca", (0, -.20, 1.31), (.44, .14, .02), M("plastico_negro"), bevel=.004)
    for s in (-1, 1):
        handle_bar("Asa lateral", (s * .70, -.20, 1.05), (s * .70, .20, 1.05), .05, .016, green, axis="+x" if s > 0 else "-x")
    handle_bar("Asa de tapa", (-.25, -.53, 1.30), (.25, -.53, 1.30), .04, .014, green)
    for x in (-.48, .48):
        for y in (-.32, .32):
            box("Soporte de rueda", (x, y, .24), (.12, .12, .04), green, bevel=.006)
            box("Horquilla", (x, y, .17), (.06, .08, .12), M("acero_galvanizado"), bevel=.006)
            cylinder("Rueda", (x, y, .10), .10, .05, M("caucho"), 32, AXES["+x"], bevel=.008)
    box("Freno", (-.48, -.44, .20), (.08, .06, .02), M("esmalte_rojo_liso"), bevel=.004)
    lean = math.atan(.087)
    box("Etiqueta", (.17, -.471, .82), (.24, .002, .22), M("chapa_prepintada"), bevel=0).rotation_euler.x = lean
    text_mesh("Leyenda", "RECICLABLES", (0, -.48, 1.08), .055, M("chapa_prepintada"), rotation=(math.pi / 2 + lean, 0, 0), depth=.002)
    text_mesh("Detalle", "PAPEL\nCARTÓN\nPLÁSTICO\nVIDRIO\nMETAL", (.17, -.4735, .82), .02, M("plastico_negro"), rotation=(math.pi / 2 + lean, 0, 0), depth=.001)


def compost_bin():
    black = M("plastico_negro")
    body = lathe("Cuerpo", [(.38, 0), (.40, 0), (.31, .82), (.29, .82)], black, segments=64, closed=True)
    vents = []
    for z in (.20, .40, .60):
        r = .40 - (.09 / .82) * z
        for k in range(16):
            t = k * math.tau / 16 + z * 3
            vents.append(cutter_box((r * math.cos(t), r * math.sin(t), z), (.07, .09, .012), (0, 0, t)))
    cut(body, joined_cutter(vents + [cutter_box((0, -.38, .13), (.30, .2, .20))]))
    door = box("Compuerta", (0, -.395, .13), (.32, .015, .22), black, bevel=.004)
    door.rotation_euler.x = -math.atan(.09 / .82)
    for x in (-.10, .10):
        box("Traba", (x, -.41, .23), (.04, .02, .02), black, bevel=.004)
    lathe("Tapa", [(0, .80), (.33, .80), (.33, .84), (.25, .90), (.08, .93), (0, .93)], black, segments=64)
    handle_bar("Manija de tapa", (-.06, 0, .93), (.06, 0, .93), .03, .01, black, axis="+z")
    _soil("Compost", .33, .33, 0, .02)


def concrete_planter():
    outer = loft("Macetón", [(0, 0, 0, .28, .28, 8), (0, 0, .52, .32, .32, 8), (0, 0, .60, .33, .33, 8)], M("hormigon"), count=48)
    cut(outer, cutter(loft("Cortador", [(0, 0, .12, .25, .25, 8), (0, 0, .70, .29, .29, 8)], None, count=48)))
    _soil("Tierra", .27, .27, .50, .04)
    shrub(221, ground=.54, scale=.52, outer=3600, tip_leaves=30, mains=7)


def shopping_cart():
    wire, red = M("cromo"), M("esmalte_rojo_liso")
    def frame(x, z, w):
        return [(x, -w / 2, z), (x, w / 2, z)]
    # Canasto: trapecio de .90 de largo, más angosto y bajo adelante.
    back = (.40, .44, .98, .56)   # x, z0, z1, ancho
    front = (-.50, .50, .90, .44)
    rails = []
    def at(f, k):  # interpolación entre frente y fondo
        return tuple(front[i] + (back[i] - front[i]) * f for i in range(4))
    for k in range(19):
        f = k / 18
        x, z0, z1, w = at(f, 0)
        for s in (-1, 1):
            rails.append(rod("Varilla lateral", (x, s * w / 2, z0), (x, s * w / 2, z1), .0025, wire, 6))
        rails.append(rod("Varilla de fondo", (x, -w / 2, z0), (x, w / 2, z0), .0025, wire, 6))
    for j in range(13):
        g = j / 12
        for x, z0, z1, w in (front, back):
            rails.append(rod("Varilla frontal", (x, -w / 2 + g * w, z0), (x, -w / 2 + g * w, z1), .0025, wire, 6))
    for h in (0, .25, .5, .75, 1.0):
        fz = lambda e: e[1] + (e[2] - e[1]) * h
        r = .006 if h in (0, 1.0) else .003
        rails.append(tube_path("Aro", [(front[0], -front[3] / 2, fz(front)), (back[0], -back[3] / 2, fz(back)), (back[0], back[3] / 2, fz(back)), (front[0], front[3] / 2, fz(front)), (front[0], -front[3] / 2, fz(front))], r, wire, vertices=6, bend=0))
    merge("Canasto", rails)
    # Manija con empuñadura plástica y asiento rebatible.
    for s in (-1, 1):
        tube_path("Brazo de manija", [(.40, s * .28, .98), (.50, s * .27, 1.02)], .009, wire, vertices=8, bend=0)
    rod("Manija", (.50, -.30, 1.02), (.50, .30, 1.02), .016, red, 16)
    box("Asiento rebatible", (.36, 0, .90), (.02, .40, .14), M("plastico_negro"), bevel=.004)
    # Chasis y ruedas giratorias.
    for s in (-1, 1):
        tube_path("Chasis", [(.40, s * .26, .44), (.30, s * .24, .14), (-.45, s * .22, .14), (-.50, s * .22, .50)], .011, wire, vertices=10, bend=.06)
    rod("Travesaño", (.30, -.24, .14), (.30, .24, .14), .009, wire, 8)
    rod("Travesaño", (-.45, -.22, .14), (-.45, .22, .14), .009, wire, 8)
    merge("Bandeja inferior", [rod("Varilla de bandeja", (-.40 + k * .06, -.20, .17), (-.40 + k * .06, .20, .17), .0025, wire, 6) for k in range(12)])
    for x in (-.42, .26):
        for s in (-1, 1):
            parts = caster(x, s * .22, r=.055)
            for p in parts:
                p.location.z -= .005
    box("Paragolpes", (-.53, 0, .52), (.03, .40, .04), M("plastico_negro"), bevel=.008)


def guard_booth():
    S, H = 1.60, 2.55
    box("Platea", (0, 0, .05), (S + .20, S + .20, .10), M("hormigon"), bevel=.006)
    low = box("Antepecho", (0, 0, .10 + .45), (S, S, .90), M("revoque"), bevel=.006)
    cut(low, cutter_box((0, 0, .60), (S - .24, S - .24, 1.2)))
    cut(low, cutter_box((S / 2, .20, .60), (.4, .80, 1.2)))
    sill = box("Alféizar", (0, 0, 1.015), (S + .04, S + .04, .03), M("hormigon"), bevel=.004)
    cut(sill, cutter_box((0, 0, 1.015), (S - .24, S - .24, .1)))  # marco perimetral sobre el antepecho, no una losa
    alu = M("acero_grafito")
    top = 2.35
    posts = []
    for x in (-S / 2 + .03, S / 2 - .03):
        for y in (-S / 2 + .03, S / 2 - .03):
            posts.append(box("Parante", (x, y, (1.03 + top) / 2), (.06, .06, top - 1.03), alu, bevel=.003))
    for s in (-1, 1):
        posts.append(box("Travesaño", (0, s * (S / 2 - .03), top - .03), (S, .06, .06), alu, bevel=.003))
        posts.append(box("Travesaño", (s * (S / 2 - .03), 0, top - .03), (.06, S, .06), alu, bevel=.003))
        posts.append(box("Travesaño", (0, s * (S / 2 - .03), 1.06), (S, .05, .05), alu, bevel=.003))
    posts.append(box("Travesaño", (-S / 2 + .03, 0, 1.06), (.05, S, .05), alu, bevel=.003))
    posts.append(box("Parante medio", (0, -S / 2 + .03, (1.03 + top) / 2), (.05, .05, top - 1.03), alu, bevel=.003))
    merge("Perfilería", posts)
    for (cx, cy, sx, sy) in ((-.39, -S / 2 + .03, .72, .01), (.39, -S / 2 + .03, .72, .01), (0, S / 2 - .03, S - .1, .01), (-S / 2 + .03, 0, .01, S - .1), (S / 2 - .03, -.50, .01, .50)):
        box("Vidrio", (cx, cy, (1.09 + top - .06) / 2), (sx, sy, top - .06 - 1.09), M("vidrio"), bevel=0)
    # Puerta de aluminio y vidrio en el lado +X.
    frame = box("Puerta", (S / 2 - .03, .20, (.10 + top - .06) / 2), (.05, .76, top - .06 - .10), alu, bevel=.003)
    cut(frame, cutter_box((S / 2 - .03, .20, 1.25), (.2, .62, 1.9)))
    box("Vidrio de puerta", (S / 2 - .03, .20, 1.25), (.01, .64, 1.92), M("vidrio"), bevel=0)
    handle_bar("Manija", (S / 2 + .0, -.10, 1.10), (S / 2 + .0, -.10, 1.25), .04, .01, M("acero_cepillado"), axis="+x")
    box("Losa", (0, 0, top + .08), (S + .50, S + .50, .16), M("revoque"), bevel=.008)
    box("Babeta", (0, 0, top + .175), (S + .54, S + .54, .03), M("acero_galvanizado"), bevel=.004)
    box("Cartel", (0, -S / 2 - .26, top + .08), (.80, .02, .14), M("chapa_prepintada"), bevel=.003)
    text_mesh("Leyenda", "SEGURIDAD", (0, -S / 2 - .272, top + .08), .08, M("esmalte_azul"), depth=.003)
    cylinder("Aplique", (.60, -S / 2 - .26, top - .05), .06, .03, M("difusor_frio"), 24, bevel=.005)
    # Interior: mesada, monitor y banqueta.
    box("Mesada", (0, -.55, 1.04), (1.20, .40, .04), M("laca_blanca"), bevel=.004)
    box("Monitor", (-.30, -.45, 1.25), (.40, .03, .26), M("plastico_negro"), bevel=.006)
    box("Pantalla", (-.30, -.466, 1.25), (.37, .002, .22), M("vidrio_negro"), bevel=0)
    box("Pie del monitor", (-.30, -.42, 1.10), (.12, .10, .08), M("plastico_negro"), bevel=.006)
    lathe("Asiento", [(0, 0), (.17, 0), (.17, .05), (0, .055)], M("tapizado_pizarra"), (.20, .0, .62))
    rod("Columna", (.20, 0, .10), (.20, 0, .62), .022, M("cromo"), 16)
    lathe("Base de banqueta", [(0, 0), (.22, 0), (.20, .02), (0, .03)], M("plastico_negro"), (.20, 0, .10))


def access_barrier():
    cab = M("esmalte_amarillo")
    box("Placa de anclaje", (0, 0, .01), (.40, .34, .02), M("acero_galvanizado"), bevel=.003)
    body = box("Gabinete", (0, 0, .55), (.32, .28, 1.06), cab, bevel=.012)
    box("Puerta", (0, -.142, .50), (.24, .006, .70), cab, bevel=.004)
    cylinder("Cerradura", (.08, -.147, .78), .009, .005, M("cromo"), 16, AXES["-y"], bevel=.001)
    lathe("Tapa del motor", [(0, 0), (.13, 0), (.13, .04), (.10, .07), (0, .075)], cab, (0, 0, 1.08), segments=40)
    cylinder("Baliza", (0, 0, 1.17), .045, .06, M("plastico_naranja"), 24, bevel=.008)
    box("Brida del brazo", (.17, 0, .92), (.04, .16, .16), M("acero_galvanizado"), bevel=.004)
    # Brazo de 4 m con franjas rojas y blancas, goma inferior y apoyo.
    segs = []
    for k in range(10):
        x0 = .19 + k * .40
        segs.append(box("Franja", (x0 + .20, 0, .92), (.40, .05, .10), M("esmalte_rojo_liso") if k % 2 == 0 else M("chapa_prepintada"), bevel=.003))
    merge("Brazo", segs)
    box("Goma inferior", (2.19, 0, .862), (4.0, .03, .018), M("caucho"), bevel=.004)
    lathe("Tapa del brazo", [(0, 0), (.04, 0), (.04, .02), (0, .02)], M("plastico_negro"), (4.19, 0, .92), "+x", 4).rotation_euler.x = math.radians(45)
    box("Placa del apoyo", (4.05, 0, .01), (.20, .20, .02), M("acero_galvanizado"), bevel=.003)
    rod("Poste de apoyo", (4.05, 0, .02), (4.05, 0, .80), .03, cab, 16)
    for s in (-1, 1):
        rod("Horquilla", (4.05, s * .02, .80), (4.05, s * .07, .90), .01, cab, 8)
    box("Calco reflectivo", (0, -.146, .98), (.20, .002, .06), M("plastico_blanco_liso"), bevel=0)
    text_mesh("Aviso", "PARE", (0, -.148, .98), .035, M("esmalte_rojo_liso"), depth=.001)


def phone_booth():
    gray, blue = M("acero_grafito"), M("plastico_azul")
    box("Placa de anclaje", (0, 0, .01), (.40, .40, .02), M("acero_galvanizado"), bevel=.003)
    box("Pedestal", (0, .05, .55), (.24, .16, 1.06), gray, bevel=.008)
    # Capuchón acústico: casquete de medio cilindro con techo.
    shell = []
    for s in (-1, 1):
        shell.append(box("Lateral del capuchón", (s * .34, -.12, 1.62), (.02, .52, .90), M("plastico_blanco"), bevel=.006))
    shell.append(box("Fondo del capuchón", (0, .13, 1.62), (.70, .02, .90), M("plastico_blanco"), bevel=.006))
    shell.append(box("Techo del capuchón", (0, -.13, 2.085), (.74, .56, .03), M("plastico_blanco"), bevel=.008))
    merge("Capuchón", shell)
    box("Franja", (0, -.13, 2.115), (.70, .54, .03), blue, bevel=.006)
    box("Frente del techo", (0, -.40, 2.05), (.74, .02, .10), blue, bevel=.004)
    text_mesh("Leyenda", "TELÉFONO", (0, -.412, 2.05), .05, M("plastico_blanco_liso"), depth=.002)
    rod("Columna", (0, .08, 1.08), (0, .08, 1.21), .04, gray, 16)
    # Aparato: carcasa, display, teclado, ranura de tarjeta, monedero y tubo con cordón espiralado.
    box("Aparato", (0, .07, 1.45), (.24, .10, .50), gray, bevel=.012)
    box("Display", (0, .018, 1.62), (.14, .004, .05), M("vidrio_negro"), bevel=0)
    text_mesh("Mensaje", "INSERTE TARJETA", (0, .0155, 1.62), .011, M("led_verde"), depth=.0008)
    keys = []
    for r in range(4):
        for c in range(3):
            keys.append(box("Tecla", (-.04 + c * .04, .016, 1.52 - r * .04), (.03, .008, .03), M("inox_electro"), bevel=.004))
    merge("Teclado", keys)
    box("Ranura de tarjeta", (.08, .017, 1.40), (.06, .006, .012), M("plastico_negro"), bevel=.002)
    box("Monedero", (-.07, .017, 1.38), (.05, .008, .03), M("inox_electro"), bevel=.003)
    box("Horquilla del tubo", (-.13, .07, 1.56), (.02, .05, .16), gray, bevel=.004)
    handset = merge("Tubo", [box("Mango", (-.145, .04, 1.56), (.035, .045, .20), M("plastico_negro"), bevel=.012),
                             box("Auricular", (-.145, .05, 1.665), (.05, .06, .06), M("plastico_negro"), bevel=.016),
                             box("Micrófono", (-.145, .05, 1.455), (.05, .06, .06), M("plastico_negro"), bevel=.016)])
    coil = [(-.145 + .012 * math.cos(t), .04 + .012 * math.sin(t), 1.44 - t / math.tau * .008) for t in [i * math.tau / 10 for i in range(10 * 18)]]
    tube_path("Cordón espiralado", coil + [(-.10, .06, 1.27)], .0025, M("acero_cepillado"), vertices=6, bend=0)


def residential_bollard():
    iron = M("herreria_negra")
    box("Placa base", (0, 0, .008), (.22, .22, .016), iron, bevel=.003)
    for x in (-.08, .08):
        for y in (-.08, .08):
            lathe("Bulón", [(0, 0), (.011, 0), (.011, .012), (0, .014)], M("acero_galvanizado"), (x, y, .016), segments=6)
    lathe("Bolardo", [(0, .016), (.057, .016), (.057, .86), (.05, .88), (.03, .895), (0, .90)], iron, segments=48)
    for z in (.70, .78):
        lathe("Banda reflectiva", [(.0572, z), (.0585, z), (.0585, z + .05), (.0572, z + .05)], M("chapa_prepintada"), segments=48, closed=True)


def convex_mirror():
    galv = M("acero_galvanizado")
    box("Placa base", (0, 0, .01), (.25, .25, .02), galv, bevel=.003)
    rod("Poste", (0, 0, .02), (0, 0, 2.70), .038, galv, 20)
    lathe("Tapón", [(0, 0), (.04, 0), (.04, .02), (0, .03)], M("plastico_negro"), (0, 0, 2.70))
    for z in (2.30, 2.55):
        lathe("Abrazadera", [(.039, 0), (.045, 0), (.045, .04), (.039, .04)], galv, (0, 0, z), segments=24, closed=True)
    rod("Brazo", (0, -.04, 2.45), (0, -.22, 2.45), .02, galv, 12)
    cx, cz = -.30, 2.45
    # Espejo de 0,60 m: casquete esférico (radio de curvatura 0,80 m) con marco y visera naranja.
    Rm, rc = .30, .80
    h = rc - math.sqrt(rc * rc - Rm * Rm)
    prof = [(0, h)] + [(Rm * f, h - (rc - math.sqrt(rc * rc - (Rm * f) ** 2))) for f in (.25, .5, .75, 1.0)] + [(Rm, -.002), (0, -.002)]
    lathe("Espejo", list(reversed(prof)), M("espejo"), (0, cx - .03, cz), "-y", 64)
    lathe("Marco", [(Rm - .01, -.01), (Rm + .03, -.01), (Rm + .035, .03), (Rm - .005, .02)], M("plastico_naranja"), (0, cx - .03, cz), "-y", 64, closed=True)
    lathe("Carcasa trasera", [(0, 0), (Rm + .025, 0), (Rm + .02, .05), (.10, .08), (0, .085)], M("plastico_naranja"), (0, cx - .02, cz), "+y", 64)
    visor = lathe("Visera", [(Rm + .03, 0), (Rm + .04, 0), (Rm + .04, .10), (Rm + .03, .10)], M("plastico_naranja"), (0, cx - .03, cz), "-y", 64, closed=True)
    cut(visor, cutter_box((0, cx - .10, cz - .25), (.9, .3, .55)))


BUILDERS = {
    166: sliding_gate, 167: up_and_over, 168: wooden_fence, 170: brick_wall, 171: party_wall, 172: power_pillar,
    173: gas_meter, 174: mailbox, 178: led_streetlight, 180: fiber_aerial, 181: nap_box, 184: tv_antenna,
    185: satellite_dish, 186: raised_tank, 187: zinc_roof, 188: tile_roof, 190: rain_downpipe, 191: perimeter_railing,
    192: sidewalk_planter, 194: tree_pit, 195: ornamental_shrub, 196: privet_hedge,
    # PR-H2 (paso 25).
    200: pool, 201: pool_pump, 202: pool_cover_reel, 203: brick_grill, 204: mud_oven, 206: sun_lounger, 207: patio_umbrella,
    208: hammock, 209: pergola, 210: gazebo, 211: kids_playhouse, 212: doghouse, 213: pet_feeder, 214: pet_waterer,
    215: bird_cage, 216: folding_airer, 217: clothesline, 218: household_bin, 219: recycling_bin, 220: compost_bin,
    221: concrete_planter, 229: shopping_cart, 231: guard_booth, 232: access_barrier, 233: phone_booth,
    234: residential_bollard, 237: convex_mirror,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
