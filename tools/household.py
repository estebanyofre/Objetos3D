"""Lotes PR-D (electrodomésticos y electrónica) y PR-E (baño y cocina): 40 IDs. Metros, Z arriba, frente hacia −Y.

Método del piloto: piezas con bisel real, materiales fotoescaneados de pbr.py (ambientCG 2K/4K, UV a escala real
≥1024 px/m), LOD por pbr.finalize_scene(). Los paneles impresos (perillas, displays, teclado, pantalla del kiosco)
salen del atlas propio paneles_electro (tools/appliance_atlas.py, 4096 px) como láminas con UV propia.
Medidas: estándares habituales (cocina de 56 cm, lavarropas de 60 × 60 × 85, rack de 19" con 1U = 44,45 mm,
módulos eléctricos de 50 × 100 mm, inodoro de 0,40 m de altura de asiento).
"""
import math

import bpy
import bmesh
from mathutils import Vector

import pbr
import appliance_atlas as atlas
from geo import box, cylinder, rod, tube_path, sphere

DESCRIPTIONS = {
    14: "Interruptor de embutir de dos teclas basculantes en placa de 80 × 125 mm, plástico blanco liso, con testigo luminoso.",
    15: "Tomacorriente doble de 10 A (norma IRAM 2073, patas planas en V y tierra) en placa de 80 × 125 mm.",
    16: "Termostato digital de pared de 86 × 86 mm con display LCD, temperatura ambiente y objetivo, y tres botones.",
    24: "Unidad interior de aire acondicionado split de 0,80 × 0,21 × 0,29 m con aleta deflectora, toma superior y display.",
    33: "Televisor LED de 55\" con marco fino, pantalla de vidrio negro, carcasa trasera y patas de aluminio grafito.",
    34: "Control remoto de 45 × 175 mm con teclado numérico, cruceta, volumen y canal, botones de color y leyendas impresas.",
    46: "Heladera con freezer inferior de 0,60 × 0,66 × 1,86 m, puertas de acero inoxidable, burletes y manijas de barra.",
    47: "Cocina a gas de 56 cm con cuatro hornallas, parrillas de hierro fundido, perillas, encendido eléctrico y horno con visor.",
    48: "Horno eléctrico de mesada de 42 L con puerta de vidrio, cavidad con rejilla y resistencias, y tres perillas con escala.",
    49: "Microondas de 25 L de acero inoxidable con puerta de vidrio negro, display y teclado de membrana.",
    50: "Campana extractora de pared de 60 cm en acero inoxidable con chimenea, filtros de aluminio, luces LED y botonera.",
    51: "Pileta de cocina de acero inoxidable de 0,80 × 0,50 m con bacha de 0,18 m de profundidad, escurridor estampado y sopapa.",
    52: "Grifería monocomando de cocina con caño alto curvo, aireador y palanca lateral, cromada.",
    53: "Lavavajillas de 60 cm con frente de acero inoxidable, panel táctil de vidrio negro y manija de barra.",
    54: "Tostadora de dos ranuras de acero inoxidable con palanca, perilla de dorado, botones y bandeja de migas.",
    55: "Pava eléctrica de 1,7 L de acero inoxidable con base giratoria, visor de agua, tapa y manija de plástico negro.",
    56: "Cafetera de filtro con jarra de vidrio, placa calefactora, portafiltro y panel con reloj.",
    57: "Licuadora con base de acero, jarra de vidrio facetada, tapa, manija y cuchillas de acero.",
    58: "Procesadora de alimentos con base blanca, bol transparente con manija, tapa con tubo de carga, empujador y disco.",
    70: "Computadora de escritorio: monitor de 24\", gabinete torre, teclado con leyendas en español y mouse.",
    79: "Lavarropas de carga frontal de 60 cm con puerta de vidrio, burlete y tambor visibles, panel de programas y cajón de jabón.",
    80: "Secarropas de carga frontal de 60 cm con puerta, tambor, panel de programas y depósito de agua.",
    150: "Terminal de autoservicio de 1,70 m con pantalla táctil de 27\", teclado PIN, lector de tarjetas, impresora y lector QR.",
    151: "Rack de comunicaciones de piso 42U (0,60 × 0,80 × 2,00 m) con puerta de vidrio, laterales, ruedas, patch panels, switches, router y cables.",
    152: "Switch de red de 1U y 19\" con 24 puertos RJ45, 4 jaulas SFP+, consola, testigos LED y orejas de rack.",
    153: "Router empresarial de 1U con 6 puertos RJ45, 2 SFP, consola, USB y testigos.",
    154: "Patch panel de 1U con 24 conectores RJ45 numerados y bloques de conexión traseros.",
    155: "Punto de acceso Wi-Fi de techo de 0,20 m de diámetro con anillo LED y soporte.",
    156: "Proyector de video con lente y anillo de foco, rejillas de ventilación, botonera y patas regulables.",
    60: "Escurridor de platos de alambre de acero inoxidable con bandeja, cubiertero, platos y taza.",
    61: "Alacena de 1,20 × 0,35 × 0,70 m laqueada blanca, puerta central de vidrio con estante y vajilla, y manijas de barra.",
    62: "Mesada de mármol de 1,80 m sobre bajo mesada con cajonera, tres puertas de roble, zócalo y alzada de mármol.",
    63: "Isla de cocina de 1,60 × 0,90 m con tapa de granito, voladizo para banquetas, cajones y puertas.",
    72: "Inodoro con mochila apoyada, asiento y tapa, botón de doble descarga y bisagras cromadas.",
    73: "Bidet de piso con bacha, monocomando cromado y sopapa.",
    74: "Lavamanos suspendido de 0,55 × 0,45 m con monocomando, sopapa y sifón de botella cromado.",
    75: "Bañera de 1,70 × 0,75 m esmaltada con faldón, desagüe, rebosadero y grifería de borde.",
    76: "Ducha con plato de 0,90 × 0,90 m, rejilla de desagüe, barral con mezcladora termostática, flor de lluvia y teléfono con flexible.",
    77: "Mampara corrediza de 1,20 × 2,00 m con vidrio templado, rieles, ruedas, perfiles y manija de barra.",
    78: "Botiquín de 0,60 × 0,70 m con dos puertas de espejo y luz LED inferior.",
}

M = pbr.get
CUTTERS = []
AXES = {"-y": (math.pi / 2, 0, 0), "+y": (-math.pi / 2, 0, 0), "+x": (0, math.pi / 2, 0), "-x": (0, -math.pi / 2, 0), "+z": (0, 0, 0), "-z": (math.pi, 0, 0)}
VEC = {"-y": Vector((0, -1, 0)), "+y": Vector((0, 1, 0)), "+x": Vector((1, 0, 0)), "-x": Vector((-1, 0, 0)), "+z": Vector((0, 0, 1)), "-z": Vector((0, 0, -1))}


# --------------------------------------------------------------------------- utilidades

def _mesh_obj(name, bm, mat):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def lathe(name, profile, mat, location=(0, 0, 0), axis="+z", segments=48, closed=False, bevel=0.0):
    """Sólido de revolución. profile = [(radio, altura)] recorrido en sentido antihorario en el plano (r, z)
    (subir por fuera, entrar por arriba): así las normales quedan hacia afuera. r = 0 cierra en un polo."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(t), r * math.sin(t), z)) for t in (i / segments * math.tau for i in range(segments))])
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        if len(a) == 1 and len(b) == 1:
            continue
        for k in range(segments):
            k2 = (k + 1) % segments
            if len(a) == 1:
                bm.faces.new((a[0], b[k2], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[k2], b[0]))
            else:
                bm.faces.new((a[k], a[k2], b[k2], b[k]))
    obj = _mesh_obj(name, bm, mat)
    _fix_winding(obj, profile)
    obj.location = location
    obj.rotation_euler = AXES[axis]
    if bevel:
        mod = obj.modifiers.new("Bisel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 2, "ANGLE"
    return obj


def _fix_winding(obj, profile):
    """Comprueba con el centro de la primera cara lateral que la normal apunte según el recorrido; si no, invierte todo."""
    mesh = obj.data
    pts = [Vector((r, 0, z)) for r, z in profile]
    for poly in mesh.polygons:
        c = poly.center
        if abs(c.length) < 1e-9:
            continue
        # La normal correcta es la del recorrido rotado −90° en el plano (r, z): (dz, −dr).
        rr = math.hypot(c.x, c.y)
        best = min(range(len(pts) - 1), key=lambda i: ((pts[i] + pts[i + 1]) / 2 - Vector((rr, 0, c.z))).length)
        d = pts[best + 1] - pts[best]
        expected = Vector((d.z, -d.x))
        radial = Vector((c.x, c.y, 0)).normalized() if rr > 1e-6 else Vector((1, 0, 0))
        got = Vector((poly.normal.dot(radial), poly.normal.z))
        if got.dot(expected) < 0:
            mesh.flip_normals()
        return


def superellipse(cx, cy, z, rx, ry, n=2.0, count=64):
    pts = []
    for i in range(count):
        t = i / count * math.tau
        c, s = math.cos(t), math.sin(t)
        x = rx * math.copysign(abs(c) ** (2 / n), c)
        y = ry * math.copysign(abs(s) ** (2 / n), s)
        pts.append((cx + x, cy + y, z))
    return pts


def loft(name, sections, mat, cap_bottom=True, cap_top=True, subsurf=0, count=64):
    """Superficie que une secciones superelípticas (cx, cy, z, rx, ry, exponente), de abajo hacia arriba."""
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in superellipse(*s, count=count)] for s in sections]
    for a, b in zip(rings, rings[1:]):
        for k in range(count):
            k2 = (k + 1) % count
            bm.faces.new((a[k], a[k2], b[k2], b[k]))
    def cap(ring, section, top):
        # Anillos concéntricos y abanico al centro (una n-gona con subdivisión deja estrías en el borde).
        cx, cy, z = section[:3]
        prev = ring
        for k in (.72, .42):
            inner = [bm.verts.new((cx + (v.co.x - cx) * k, cy + (v.co.y - cy) * k, z)) for v in ring]
            for i in range(count):
                i2 = (i + 1) % count
                quad = (prev[i], prev[i2], inner[i2], inner[i])
                bm.faces.new(quad if top else tuple(reversed(quad)))
            prev = inner
        center = bm.verts.new((cx, cy, z))
        for i in range(count):
            tri = (prev[i], prev[(i + 1) % count], center)
            bm.faces.new(tri if top else tuple(reversed(tri)))
    if cap_bottom:
        cap(rings[0], sections[0], False)
    if cap_top:
        cap(rings[-1], sections[-1], True)
    obj = _mesh_obj(name, bm, mat)
    if subsurf:
        mod = obj.modifiers.new("Suavizado", "SUBSURF")
        mod.levels = mod.render_levels = subsurf
    return obj


def prism_x(name, profile, length, mat, x=0.0, bevel=.004):
    """Extrusión de un perfil (y, z) a lo largo de X, centrada en x."""
    bm = bmesh.new()
    a = [bm.verts.new((x - length / 2, y, z)) for y, z in profile]
    b = [bm.verts.new((x + length / 2, y, z)) for y, z in profile]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(profile)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = _mesh_obj(name, bm, mat)
    if bevel:
        mod = obj.modifiers.new("Bisel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 3, "ANGLE"
    return obj


def poly(name, verts, faces, mat, bevel=.003):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Bisel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 3, "ANGLE"
    return obj


def cutter_box(location, size, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = "Cortador"
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    CUTTERS.append(obj)
    return obj


def cutter(obj):
    obj.name = "Cortador"
    CUTTERS.append(obj)
    return obj


def cut(obj, cutter_obj):
    """Resta cutter_obj; el bisel queda después para biselar también el corte."""
    mod = obj.modifiers.new("Corte", "BOOLEAN")
    mod.object, mod.operation, mod.solver = cutter_obj, "DIFFERENCE", "EXACT"
    mod.use_self = True
    for m in [m for m in obj.modifiers if m.type == "BEVEL"]:
        obj.modifiers.move(obj.modifiers.find(m.name), len(obj.modifiers) - 1)
        m.limit_method = "ANGLE"
    cutter_obj.hide_render = cutter_obj.hide_viewport = True
    return obj


def merge(name, objs):
    """Une piezas (con sus modificadores aplicados) en un solo objeto: menos objetos por LOD y por escena."""
    objs = [o for o in objs if o]
    for o in objs:
        pbr._bake_modifiers(o)
    keep = any(o.get("keep_uv") for o in objs)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.hide_viewport = False
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    if keep:
        obj["keep_uv"] = True
    return obj


def finish():
    """Aplica booleanos pendientes y borra los cortadores (no se exportan)."""
    for obj in [o for o in bpy.context.scene.objects if o.type == "MESH" and o not in CUTTERS]:
        if any(m.type == "BOOLEAN" for m in obj.modifiers):
            pbr._bake_modifiers(obj)
    for c in CUTTERS:
        if c.name in bpy.data.objects:
            bpy.data.objects.remove(c)
    CUTTERS.clear()


def decal(name, key, center, width, facing="-y", rect=None, tilt=0.0, height=None):
    """Lámina impresa del atlas paneles_electro: cuadrilátero con UV propia sobre el rectángulo indicado."""
    x0, y0, x1, y1 = rect or atlas.RECTS[key]
    h = height or width * (y1 - y0) / (x1 - x0)
    w2, h2 = width / 2, h / 2
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(-w2, 0, -h2), (w2, 0, -h2), (w2, 0, h2), (-w2, 0, h2)], [], [[0, 1, 2, 3]])
    uv = mesh.uv_layers.new(name="UVMap")
    for loop, (u, v) in zip(mesh.loops, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]):
        uv.data[loop.index].uv = (u / 4, v / 4)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(M("paneles_electro"))
    obj.location = center
    obj.rotation_euler = {"-y": (tilt, 0, 0), "+z": (-math.pi / 2, 0, 0), "+x": (0, 0, math.pi / 2), "-x": (0, 0, -math.pi / 2), "+y": (0, 0, math.pi)}[facing]
    obj["keep_uv"] = True
    return obj


def bar(name, p0, p1, width, height, mat, bevel=.0015):
    """Barra de sección rectangular entre dos puntos del plano XY (parrillas)."""
    a, b = Vector((*p0[:2], 0)), Vector((*p1[:2], 0))
    d = b - a
    obj = box(name, (a + b) / 2, (d.length + width, width, height), mat, bevel=bevel, segments=2)
    obj.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    return obj


def knob(name, loc, r, depth, mat, axis="-y", grip=True):
    """Perilla torneada con agarre transversal."""
    prof = [(0, 0), (r * .94, 0), (r, depth * .15), (r * .97, depth * .8), (r * .86, depth), (0, depth)]
    parts = [lathe(name, prof, mat, loc, axis, 40)]
    if grip:
        v = VEC[axis]
        c = Vector(loc) + v * depth * 1.35
        size = {"-y": (r * .34, depth * .8, r * 1.7), "+y": (r * .34, depth * .8, r * 1.7), "+x": (depth * .8, r * .34, r * 1.7),
                "-x": (depth * .8, r * .34, r * 1.7), "+z": (r * .34, r * 1.7, depth * .8)}[axis]
        parts.append(box(name + " agarre", c, size, mat, bevel=min(size) * .35, segments=2))
    return merge(name, parts)


def handle_bar(name, p0, p1, standoff, radius, mat, axis="-y", post_radius=None):
    """Manija de barra con dos soportes hacia la superficie (eje = dirección hacia afuera)."""
    v = VEC[axis] * standoff
    a, b = Vector(p0) + v, Vector(p1) + v
    pr = post_radius or radius * .7
    d = (b - a).normalized()
    inset = (b - a).length * .08
    parts = [rod(name, a, b, radius, mat, 24, bevel=radius * .3)]
    for p in (a + d * inset, b - d * inset):
        parts.append(rod(name + " soporte", p - v, p, pr, mat, 16))
    return merge(name, parts)


def feet(points, r, h, mat, z=0.0):
    return merge("Patas", [cylinder("Pata", (x, y, z + h / 2), r, h, mat, 24, bevel=r * .25) for x, y in points])


def slots(target, centers, size, rotation=(0, 0, 0)):
    """Ranuras de ventilación: un solo cortador unido."""
    cs = [cutter_box(c, size, rotation) for c in centers]
    for c in cs:
        CUTTERS.remove(c)
    joined = merge("Cortador ranuras", cs)
    CUTTERS.append(joined)
    cut(target, joined)
    return target


def on_panel(key, width, cx, cz, u, v):
    """Posición (x, z) de un punto (u, v) de un panel impreso centrado en (cx, cz)."""
    return cx + (u - .5) * width, cz + (v - .5) * width * atlas.aspect(key)


# --------------------------------------------------------------------------- PR-D: instalación eléctrica y pequeños equipos

def wall_plate(window_depth=.002):
    frame = box("Marco de placa", (0, .005, .0625), (.080, .010, .125), M("plastico_blanco_liso"), bevel=.003)
    cut(frame, cutter_box((0, -.002 + window_depth / 2 - .001, .0625), (.058, window_depth + .004, .100)))
    return frame


def switch():
    wall_plate()
    parts = []
    for i, x in enumerate((-.0142, .0142)):
        k = box("Tecla", (x, .0015, .0625), (.0268, .006, .096), M("plastico_blanco_liso"), bevel=.0018)
        k.rotation_euler = (math.radians(2.5 if i else -2.5), 0, 0)
        parts.append(k)
    merge("Teclas", parts)
    merge("Testigos", [cylinder("Testigo", (x, -.0022, .026), .0016, .0012, M("led_ambar"), 16, AXES["-y"], bevel=0) for x in (-.0142, .0142)])


def outlet():
    wall_plate()
    cover = box("Tapa del módulo", (0, .002, .0625), (.058, .006, .100), M("plastico_blanco_liso"), bevel=.0012)
    faces = []
    holes = []
    for z in (.040, .085):
        holes.append(cutter(lathe("Cortador", [(0, 0), (.0172, 0), (.0172, .01), (0, .01)], None, (0, -.005, z), "+y")))
        face = cylinder("Cara del toma", (0, .0005, z), .0170, .002, M("plastico_blanco_liso"), 48, AXES["-y"], bevel=.0003)
        # Patas planas en V (±30°) y tierra vertical, norma IRAM 2073.
        cs = [cutter_box((-.0058, 0, z + .0018), (.0019, .02, .0068), (0, math.radians(-30), 0)),
              cutter_box((.0058, 0, z + .0018), (.0019, .02, .0068), (0, math.radians(30), 0)),
              cutter_box((0, 0, z - .0072), (.0019, .02, .0068))]
        for c in cs:
            CUTTERS.remove(c)
        cj = merge("Cortador patas", cs)
        CUTTERS.append(cj)
        cut(face, cj)
        faces.append(face)
        faces.append(box("Fondo de pata", (0, .0035, z), (.022, .002, .022), M("plastico_negro"), bevel=0))
    for h in holes:
        CUTTERS.remove(h)
    hj = merge("Cortador alojamientos", holes)
    CUTTERS.append(hj)
    cut(cover, hj)
    merge("Contactos", faces)


def thermostat():
    box("Cuerpo", (0, .014, .043), (.086, .020, .086), M("plastico_blanco_liso"), bevel=.006)
    box("Frente", (0, .002, .043), (.086, .004, .086), M("plastico_blanco_liso"), bevel=.0012)
    decal("Panel", "termostato", (0, -.0003, .043), .086)
    merge("Botones", [cylinder("Botón", ((u - .5) * .086, -.0012, .043 + (v - .5) * .086), .0055, .0024, M("plastico_blanco_liso"), 32, AXES["-y"], bevel=.0008)
                      for u, v, _ in atlas.THERMO_BUTTONS])


def split_unit():
    white = M("plastico_blanco_liso")
    shell = box("Carcasa", (0, .105, .145), (.80, .21, .29), white, bevel=.02)
    cut(shell, cutter_box((0, .02, .03), (.70, .14, .08)))
    top = cutter_box((0, .11, .29), (.74, .15, .02))
    cut(shell, top)
    box("Frente", (0, -.002, .175), (.79, .012, .19), white, bevel=.004)
    box("Interior de salida", (0, .095, .055), (.70, .08, .06), M("plastico_negro"), bevel=0)
    merge("Álabes", [box("Álabe", (-.30 + i * .06, .05, .045), (.003, .06, .05), white, bevel=.001) for i in range(11)])
    flap = box("Aleta deflectora", (0, -.012, .052), (.70, .07, .006), white, bevel=.0025)
    flap.rotation_euler = (math.radians(-28), 0, 0)
    merge("Rejilla de toma", [box("Lama", (-.365 + i * .0093, .11, .2825), (.0035, .145, .006), white, bevel=.001) for i in range(79)])
    box("Fondo de toma", (0, .11, .2803), (.74, .15, .0006), M("plastico_negro"), bevel=0)
    decal("Display", "split", (.28, -.0083, .10), .10)


def television():
    z0 = .085
    box("Marco", (0, .014, z0 + .356), (1.232, .028, .712), M("plastico_negro"), bevel=.004)
    box("Pantalla", (0, -.0008, z0 + .358), (1.218, .002, .694), M("vidrio_negro"), bevel=.0006)
    box("Carcasa trasera", (0, .048, z0 + .30), (.90, .042, .42), M("plastico_negro"), bevel=.018)
    slots(bpy.data.objects["Carcasa trasera"], [(-.30 + i * .03, .07, z0 + .44) for i in range(21)], (.006, .02, .06))
    merge("Conectores", [box("Conector", (.38, .069, z0 + .16 + i * .03), (.016, .004, .008), M("acero_galvanizado"), bevel=.0006) for i in range(4)])
    feet_parts = []
    for x in (-.52, .52):
        feet_parts.append(box("Pie", (x, .02, .008), (.04, .26, .016), M("acero_grafito"), bevel=.005))
        feet_parts.append(box("Columna del pie", (x, .03, .05), (.03, .014, .085), M("acero_grafito"), bevel=.004))
    merge("Patas", feet_parts)
    cylinder("Testigo", (0, -.0006, z0 + .004), .002, .001, M("led_ambar"), 16, AXES["-y"], bevel=0)


def remote():
    box("Cuerpo", (0, 0, .009), (.045, .175, .017), M("plastico_negro"), bevel=.0065)
    box("Tapa superior", (0, 0, .0185), (.045, .175, .003), M("plastico_negro"), bevel=.0012)
    decal("Lámina", "remoto", (0, 0, .0202), .045, "+z")
    buttons, labels = [], []
    for u, v, wu, hv, label, red in atlas.REMOTE_BUTTONS:
        x, y = (u - .5) * .045, (v - .5) * .175
        sx, sy = wu * .045, hv * .175
        buttons.append(box("Botón", (x, y, .0212), (sx, sy, .0024), M("plastico_negro"), bevel=min(sx, sy) * .2, segments=2))
        labels.append(decal("Leyenda", "remoto", (x, y, .02245), sx * .86, "+z", rect=atlas.sub("remoto", u - wu * .43, v - hv * .43, u + wu * .43, v + hv * .43), height=sy * .86))
    merge("Botones", buttons)
    merge("Leyendas", labels)
    cylinder("Emisor IR", (0, .0875, .009), .004, .002, M("vidrio_negro"), 24, AXES["+y"], bevel=0)


def fridge():
    body, steel = M("acero_grafito"), M("inox_electro")
    box("Gabinete", (0, .36, .94), (.60, .60, 1.84), body, bevel=.006)
    grille = box("Zócalo", (0, .07, .055), (.56, .02, .07), M("plastico_negro"), bevel=.004)
    slots(grille, [(-.24 + i * .03, .06, .055) for i in range(17)], (.012, .02, .04))
    for name, z0, z1 in (("Puerta del freezer", .10, .796), ("Puerta de la heladera", .804, 1.86)):
        box(name, (0, .03, (z0 + z1) / 2), (.596, .058, z1 - z0), steel, bevel=.006)
        box(name + " burlete", (0, .064, (z0 + z1) / 2), (.57, .012, z1 - z0 - .02), M("caucho"), bevel=.003)
    handle_bar("Manija del freezer", (-.255, 0, .56), (-.255, 0, .78), .045, .011, steel)
    handle_bar("Manija de la heladera", (-.255, 0, .83), (-.255, 0, 1.26), .045, .011, steel)
    merge("Bisagras", [box("Bisagra", (.27, .03, z), (.05, .05, .018), M("plastico_negro"), bevel=.004) for z in (1.869, .091)])
    feet([(-.26, .1), (.26, .1), (-.26, .6), (.26, .6)], .018, .02, M("plastico_negro"))


def burner(x, y, r, z):
    base = lathe("Quemador", [(0, 0), (r * 1.28, 0), (r * 1.28, .006), (r * 1.08, .016), (r * .9, .019), (0, .019)], M("acero_galvanizado"), (x, y, z))
    cap = lathe("Tapa de quemador", [(0, .019), (r, .019), (r, .024), (r * .92, .028), (0, .029)], M("vidrio_negro"), (x, y, z))
    elec = rod("Bujía", (x + r * 1.15, y, z), (x + r * 1.15, y, z + .024), .0022, M("ceramica_sanitaria"))
    return [base, cap, elec]


def grate(x0, x1, y0, y1, centers, z):
    iron = M("fundicion")
    parts = [bar("Parrilla", (x0, y0), (x1, y0), .009, .011, iron), bar("Parrilla", (x0, y1), (x1, y1), .009, .011, iron),
             bar("Parrilla", (x0, y0), (x0, y1), .009, .011, iron), bar("Parrilla", (x1, y0), (x1, y1), .009, .011, iron)]
    for p in parts:
        p.location.z = z
    for cx, cy in centers:
        for a in range(5):
            t = a / 5 * math.tau + .3
            d = Vector((math.cos(t), math.sin(t)))
            start = Vector((cx, cy)) + d * .045
            # Prolonga el dedo hasta el marco.
            k = min(((x1 - cx) / d.x if d.x > 1e-6 else (x0 - cx) / d.x if d.x < -1e-6 else 9),
                    ((y1 - cy) / d.y if d.y > 1e-6 else (y0 - cy) / d.y if d.y < -1e-6 else 9))
            end = Vector((cx, cy)) + d * k
            b = bar("Dedo", start, end, .008, .010, iron)
            b.location.z = z + .001
            parts.append(b)
    for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        parts.append(box("Apoyo", (px, py, z - .02), (.012, .012, .03), iron, bevel=.003))
    return merge("Parrilla", parts)


def gas_stove():
    enamel, steel = M("esmalte_electro"), M("inox_electro")
    box("Zócalo", (0, .32, .045), (.53, .54, .07), M("plastico_negro"), bevel=.004)
    feet([(-.25, .06), (.25, .06), (-.25, .58), (.25, .58)], .016, .012, M("plastico_negro"))
    box("Cuerpo", (0, .31, .46), (.56, .58, .76), enamel, bevel=.004)
    box("Mesada", (0, .30, .8425), (.56, .60, .015), steel, bevel=.003)
    box("Panel", (0, .01, .785), (.56, .02, .0896), enamel, bevel=.002)
    decal("Panel impreso", "cocina", (0, -.0003, .785), .56)
    for i, u in enumerate(atlas.STOVE_KNOBS):
        x, z = on_panel("cocina", .56, 0, .785, u, .47)
        knob("Perilla", (x, -.001, z), .019, .021, M("plastico_negro"))
    x, z = on_panel("cocina", .56, 0, .785, atlas.STOVE_SPARK, .47)
    cylinder("Encendido", (x, -.003, z), .0085, .007, M("plastico_negro"), 32, AXES["-y"], bevel=.001)
    door = box("Puerta del horno", (0, .006, .445), (.552, .032, .56), enamel, bevel=.004)
    box("Visor", (0, -.0105, .43), (.50, .003, .40), M("vidrio_negro"), bevel=.001)
    handle_bar("Manija del horno", (-.23, -.010, .695), (.23, -.010, .695), .042, .0105, M("cromo"))
    box("Cajón", (0, .006, .118), (.552, .032, .07), enamel, bevel=.004)
    box("Ranura del cajón", (0, -.0102, .148), (.50, .002, .006), M("plastico_negro"), bevel=0)
    centers = [(-.125, .44, .036), (.125, .44, .028), (-.125, .19, .03), (.125, .19, .045)]
    parts = []
    for x, y, r in centers:
        parts += burner(x, y, r, .85)
    merge("Quemadores", parts)
    grate(-.27, -.005, .07, .56, [(c[0], c[1]) for c in centers[0::2]], .885)
    grate(.005, .27, .07, .56, [(c[0], c[1]) for c in centers[1::2]], .885)


def toaster_oven():
    body = M("acero_grafito")
    shell = box("Gabinete", (0, .21, .17), (.52, .38, .30), body, bevel=.008)
    cut(shell, cutter_box((-.075, .17, .165), (.34, .32, .21)))
    slots(shell, [(.26, .10 + i * .025, .24) for i in range(8)], (.02, .008, .07))
    box("Interior", (-.075, .32, .165), (.34, .02, .21), M("acero_galvanizado"), bevel=0)
    parts = [rod("Rejilla", (-.24, y, .12), (.09, y, .12), .0018, M("cromo")) for y in [.06 + i * .02 for i in range(13)]]
    parts += [rod("Rejilla", (x, .05, .12), (x, .31, .12), .0022, M("cromo")) for x in (-.235, .085)]
    merge("Rejilla", parts)
    for z in (.085, .25):
        pts = []
        for i in range(7):
            x = -.22 + i * .048
            pts += [(x, .07, z), (x, .29, z)] if i % 2 == 0 else [(x, .29, z), (x, .07, z)]
        tube_path("Resistencia", pts, .0035, M("acero_galvanizado"), bend=.02)
    frame = [box("Marco de puerta", (-.075, .006, .165 + s * .125), (.37, .014, .03), M("vidrio_negro"), bevel=.002) for s in (-1, 1)]
    frame += [box("Marco de puerta", (-.075 + s * .17, .006, .165), (.03, .014, .22), M("vidrio_negro"), bevel=.002) for s in (-1, 1)]
    merge("Marco de puerta", frame)
    box("Vidrio", (-.075, .008, .165), (.32, .004, .22), M("vidrio_gris"), bevel=.001)
    handle_bar("Manija", (-.22, -.001, .275), (.07, -.001, .275), .03, .007, M("cromo"))
    box("Panel", (.20, .018, .17), (.12, .004, .26), M("vidrio_negro"), bevel=.0015)
    decal("Panel impreso", "horno", (.20, .0157, .17), .12)
    for v in atlas.OVEN_KNOBS:
        knob("Perilla", (.20, .015, .17 + (v - .5) * .24), .017, .02, M("plastico_negro"))
    feet([(-.23, .06), (.23, .06), (-.23, .36), (.23, .36)], .013, .02, M("caucho"))


def microwave():
    shell = box("Gabinete", (0, .195, .145), (.48, .35, .27), M("inox_electro"), bevel=.006)
    slots(shell, [(-.24, .12 + i * .022, .19) for i in range(9)], (.02, .008, .08))
    box("Puerta", (-.055, .0075, .145), (.365, .025, .262), M("vidrio_negro"), bevel=.004)
    box("Visor", (-.065, -.0055, .145), (.26, .002, .17), M("plastico_negro"), bevel=.001)
    box("Panel", (.185, .0075, .145), (.10, .025, .262), M("vidrio_negro"), bevel=.003)
    decal("Panel impreso", "microondas", (.185, -.0055, .145), .10, height=.262)
    x, z = on_panel("microondas", .10, .185, .145, .5, .10)
    box("Botón de apertura", (x, -.007, z), (.06, .006, .018), M("plastico_negro"), bevel=.002)
    feet([(-.21, .05), (.21, .05), (-.21, .34), (.21, .34)], .012, .01, M("caucho"))


def hood():
    steel = M("inox_electro")
    canopy = box("Campana", (0, .24, .025), (.60, .48, .05), steel, bevel=.003)
    cut(canopy, cutter_box((0, .27, .0), (.56, .28, .012)))
    poly("Cuerpo inclinado", [(-.30, 0, .05), (.30, 0, .05), (.30, .48, .05), (-.30, .48, .05),
                              (-.13, .24, .22), (.13, .24, .22), (.13, .48, .22), (-.13, .48, .22)],
         [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], steel, bevel=.002)
    box("Chimenea inferior", (0, .36, .42), (.25, .23, .40), steel, bevel=.002)
    box("Chimenea superior", (0, .362, .80), (.26, .236, .36), steel, bevel=.002)
    filters = []
    for x in (-.14, .14):
        filters.append(box("Filtro", (x, .27, .007), (.27, .27, .006), M("acero_galvanizado"), bevel=.002))
        filters += [box("Lama de filtro", (x, .14 + i * .0125, .003), (.25, .005, .004), M("acero_galvanizado"), bevel=.001) for i in range(21)]
        filters.append(box("Tirador", (x, .14, .002), (.05, .012, .004), M("acero_galvanizado"), bevel=.001))
    merge("Filtros", filters)
    merge("Luces", [cylinder("Luz LED", (x, .065, .0005), .025, .003, M("difusor_frio"), 40, bevel=.0008) for x in (-.21, .21)])
    merge("Botonera", [cylinder("Botón", (.12 + i * .03, -.0015, .025), .006, .003, M("cromo"), 32, AXES["-y"], bevel=.0008) for i in range(4)])
    cylinder("Testigo", (.10, -.0005, .025), .0018, .001, M("led_azul"), 16, AXES["-y"], bevel=0)


def sink():
    steel = M("inox_electro")
    rim = box("Pileta", (0, 0, .186), (.80, .50, .012), steel, bevel=.004)
    bowl = loft("Bacha", [(-.15, 0, .0, .20, .18, 6), (-.15, 0, .03, .21, .19, 6), (-.15, 0, .186, .22, .20, 6)], steel, cap_top=False, count=96)
    solid = bowl.modifiers.new("Espesor", "SOLIDIFY")
    solid.thickness, solid.offset = .0012, 1
    cut(rim, cutter(loft("Cortador", [(-.15, 0, .17, .22, .20, 6), (-.15, 0, .21, .22, .20, 6)], None, count=96)))
    cut(rim, cutter(lathe("Cortador", [(0, 0), (.018, 0), (.018, .04), (0, .04)], None, (-.15, .225, .17))))
    merge("Nervios del escurridor", [box("Nervio", (.17 + i * .033, 0, .1935), (.007, .32, .003), steel, bevel=.0012) for i in range(7)])
    lathe("Sopapa", [(0, 0), (.044, 0), (.045, .003), (.04, .004), (.012, .002), (0, .002)], M("cromo"), (-.15, 0, .0))
    merge("Rejilla de sopapa", [cylinder("Agujero", (-.15 + .025 * math.cos(t), .025 * math.sin(t), .0046), .003, .0004, M("plastico_negro"), 12, bevel=0)
                                for t in (i / 10 * math.tau for i in range(10))])


def kitchen_tap():
    chrome = M("cromo")
    lathe("Roseta", [(0, 0), (.029, 0), (.029, .003), (.026, .007), (0, .007)], chrome)
    lathe("Cuerpo", [(0, .007), (.024, .007), (.024, .17), (.020, .19), (0, .193)], chrome)
    tube_path("Caño", [(0, 0, .17), (0, 0, .33), (0, -.20, .33), (0, -.20, .27)], .011, chrome, vertices=24, bend=.07)
    lathe("Aireador", [(0, 0), (.0125, 0), (.0125, .022), (0, .022)], chrome, (0, -.20, .262))
    cylinder("Rejilla del aireador", (0, -.20, .2615), .010, .001, M("plastico_negro"), 32, bevel=0)
    merge("Palanca", [rod("Palanca", (.022, 0, .135), (.075, 0, .155), .006, chrome), sphere("Remate", (.075, 0, .155), .0075, chrome)])


def dishwasher():
    box("Gabinete", (0, .31, .43), (.596, .56, .82), M("acero_grafito"), bevel=.004)
    box("Zócalo", (0, .07, .055), (.58, .02, .09), M("plastico_negro"), bevel=.003)
    box("Puerta", (0, .015, .445), (.596, .03, .69), M("inox_electro"), bevel=.004)
    box("Panel", (0, .015, .82), (.596, .03, .06), M("vidrio_negro"), bevel=.003)
    decal("Panel impreso", "lavavajillas", (0, -.0003, .82), .596)
    handle_bar("Manija", (-.21, 0, .755), (.21, 0, .755), .04, .009, M("inox_electro"))
    feet([(-.27, .1), (.27, .1), (-.27, .56), (.27, .56)], .016, .02, M("plastico_negro"))


def toaster():
    steel = M("inox_electro")
    box("Base", (0, 0, .008), (.29, .18, .016), M("plastico_negro"), bevel=.005)
    body = box("Cuerpo", (0, 0, .108), (.28, .17, .184), steel, bevel=.035)
    for y in (-.035, .035):
        cut(body, cutter_box((-.01, y, .19), (.14, .03, .20)))
        box("Fondo de ranura", (-.01, y, .105), (.14, .03, .004), M("plastico_negro"), bevel=0)
        box("Rejilla interior", (-.01, y - .0145, .15), (.14, .001, .09), M("acero_galvanizado"), bevel=0)
    cut(body, cutter_box((.14, 0, .12), (.02, .012, .11)))
    box("Palanca", (.154, 0, .165), (.03, .022, .014), M("plastico_negro"), bevel=.004)
    knob("Perilla de dorado", (.139, 0, .06), .014, .012, M("plastico_negro"), axis="+x")
    merge("Botones", [box("Botón", (.141, .045, .06 + i * .022), (.004, .016, .012), M("plastico_negro"), bevel=.0015) for i in range(2)])
    box("Bandeja de migas", (-.145, 0, .02), (.012, .12, .014), M("plastico_negro"), bevel=.003)
    feet([(-.12, -.07), (.12, -.07), (-.12, .07), (.12, .07)], .008, .004, M("caucho"))


def kettle():
    lathe("Base", [(0, 0), (.092, 0), (.095, .006), (.092, .018), (.08, .02), (0, .02)], M("plastico_negro"))
    lathe("Anillo luminoso", [(.0835, .019), (.0855, .019), (.0855, .023), (.0835, .023)], M("led_azul"), closed=True)
    lathe("Cuerpo", [(0, .02), (.078, .02), (.084, .03), (.084, .06), (.078, .14), (.068, .215), (.066, .228), (0, .228)], M("inox_electro"), segments=64)
    lathe("Tapa", [(0, .226), (.066, .226), (.064, .238), (.05, .25), (.02, .255), (0, .255)], M("plastico_negro"))
    box("Botón de tapa", (0, .05, .255), (.03, .02, .01), M("plastico_negro"), bevel=.004)
    spout = cylinder("Pico", (0, -.088, .19), .028, .085, M("inox_electro"), 40, bevel=.0015, top_radius=.012, open_top=True, wall=.0015)
    spout.rotation_euler = (math.radians(52), 0, 0)
    tube_path("Manija", [(0, .066, .225), (0, .125, .225), (0, .125, .07), (0, .08, .05)], .014, M("plastico_negro"), vertices=24, bend=.035)
    box("Interruptor", (0, .126, .055), (.012, .02, .018), M("plastico_negro"), bevel=.003)
    win = box("Visor de agua", (-.083, 0, .12), (.006, .022, .11), M("vidrio_gris"), bevel=.002)
    merge("Marcas del visor", [box("Marca", (-.0865, 0, .08 + i * .025), (.0008, .008, .0012), M("plastico_negro"), bevel=0) for i in range(4)])


def coffee_maker():
    black = M("plastico_negro")
    box("Base", (0, 0, .0175), (.22, .26, .035), black, bevel=.01)
    box("Torre", (0, .075, .18), (.22, .11, .30), black, bevel=.015)
    box("Cabezal", (0, .03, .33), (.22, .20, .06), black, bevel=.015)
    decal("Panel impreso", "cafetera", (0, -.0703, .33), .10)
    lathe("Portafiltro", [(0, .25), (.03, .25), (.06, .295), (.062, .30), (0, .30)], black, (0, -.02, 0))
    cylinder("Placa calefactora", (0, -.04, .038), .072, .006, M("inox_electro"), 48, bevel=.001)
    carafe = [(0, .041), (.068, .041), (.074, .06), (.075, .10), (.06, .155), (.056, .175), (.062, .19),
              (.059, .19), (.053, .175), (.057, .155), (.072, .10), (.071, .06), (.065, .044), (0, .044)]
    lathe("Jarra", carafe, M("vidrio"), (0, -.04, 0), segments=64)
    lathe("Café", [(0, .045), (.068, .045), (.071, .06), (.072, .09), (0, .09)], M("cafe"), (0, -.04, 0), segments=64)
    lathe("Tapa de jarra", [(0, .185), (.062, .185), (.064, .195), (.04, .205), (0, .207)], black, (0, -.04, 0))
    tube_path("Asa", [(.06, -.04, .17), (.11, -.04, .17), (.11, -.04, .07), (.072, -.04, .065)], .009, black, bend=.025)


def blender():
    box_parts = loft("Base", [(0, 0, 0, .09, .09, 4), (0, 0, .01, .092, .092, 4), (0, 0, .14, .075, .075, 4)], M("inox_electro"), subsurf=1, count=64)
    knob("Perilla", (0, -.083, .07), .022, .02, M("plastico_negro"))
    lathe("Acople", [(0, .14), (.068, .14), (.066, .17), (0, .17)], M("plastico_negro"))
    jar = loft("Jarra", [(0, 0, .17, .055, .055, 3.5), (0, 0, .20, .062, .062, 3.5), (0, 0, .40, .076, .076, 3.5)], M("vidrio"), cap_top=False, count=64)
    s = jar.modifiers.new("Espesor", "SOLIDIFY")
    s.thickness, s.offset = .004, -1
    loft("Tapa", [(0, 0, .398, .079, .079, 3.5), (0, 0, .418, .077, .077, 3.5)], M("plastico_negro"), count=64)
    cylinder("Tapón", (0, 0, .425), .025, .016, M("plastico_negro"), 32, bevel=.003)
    tube_path("Manija", [(.07, 0, .37), (.125, 0, .36), (.125, 0, .22), (.065, 0, .21)], .012, M("plastico_negro"), bend=.035)
    blades = [cylinder("Eje", (0, 0, .182), .008, .016, M("cromo"), 24, bevel=.001)]
    for i in range(4):
        b = box("Cuchilla", (0, 0, .19 + (i % 2) * .006), (.075, .012, .0015), M("cromo"), bevel=0)
        b.rotation_euler = (math.radians(15 if i % 2 else -15), 0, i * math.pi / 4)
        blades.append(b)
    merge("Cuchillas", blades)


def food_processor():
    white = M("plastico_blanco_liso")
    box("Base", (0, 0, .06), (.22, .17, .12), white, bevel=.025)
    merge("Botones", [cylinder("Botón", (-.04 + i * .04, -.086, .07), .009, .006, M("plastico_negro") if i == 1 else white, 32, AXES["-y"], bevel=.0015) for i in range(3)])
    lathe("Bol", [(0, .12), (.098, .12), (.102, .125), (.104, .24), (.101, .24), (.099, .128), (0, .126)], M("vidrio"), segments=64)
    tube_path("Manija del bol", [(.10, 0, .225), (.15, 0, .22), (.15, 0, .15), (.10, 0, .14)], .012, M("vidrio"), bend=.03)
    lathe("Tapa", [(0, .238), (.106, .238), (.106, .245), (.09, .256), (0, .258)], M("vidrio"), segments=64)
    lathe("Tubo de carga", [(.032, .25), (.037, .25), (.037, .35), (.032, .35)], M("vidrio"), (.03, 0, 0), closed=True)
    lathe("Empujador", [(0, .28), (.031, .28), (.031, .355), (.042, .355), (.042, .37), (0, .372)], white, (.03, 0, 0))
    cylinder("Disco", (0, 0, .2), .085, .002, M("cromo"), 64, bevel=0)
    cylinder("Eje", (0, 0, .165), .01, .07, white, 24, bevel=.002)


def computer():
    black, graphite = M("plastico_negro"), M("acero_grafito")
    # Monitor de 24" sobre pie.
    box("Base del pie", (-.05, .10, .006), (.22, .18, .012), graphite, bevel=.004)
    neck = box("Columna del pie", (-.05, .14, .13), (.045, .025, .24), graphite, bevel=.006)
    box("Marco del monitor", (-.05, .11, .32), (.54, .022, .32), black, bevel=.003)
    box("Pantalla", (-.05, .0985, .325), (.528, .002, .297), M("vidrio_negro"), bevel=.0004)
    box("Carcasa del monitor", (-.05, .13, .31), (.30, .03, .20), black, bevel=.012)
    cylinder("Testigo", (.20, .0985, .164), .0015, .001, M("led_azul"), 16, AXES["-y"], bevel=0)
    # Gabinete torre.
    tower = box("Gabinete", (.42, .13, .21), (.19, .40, .42), black, bevel=.006)
    box("Frente", (.42, -.073, .21), (.19, .006, .42), graphite, bevel=.002)
    merge("Rejilla frontal", [box("Lama", (.42, -.0765, .05 + i * .012), (.15, .002, .005), black, bevel=.0008) for i in range(26)])
    cylinder("Encendido", (.42, -.077, .385), .009, .004, graphite, 32, AXES["-y"], bevel=.001)
    lathe("Anillo de encendido", [(.0095, 0), (.011, 0), (.011, .001), (.0095, .001)], M("led_azul"), (.42, -.0765, .385), "-y", closed=True)
    usb = box("Panel USB", (.42, -.04, .4205), (.12, .05, .002), graphite, bevel=0)
    merge("Puertos USB", [box("USB", (.38 + i * .025, -.04, .4215), (.013, .006, .001), M("plastico_azul") if i < 2 else black, bevel=0) for i in range(3)])
    # Teclado (latinoamericano, 15 u por fila) con leyendas del atlas.
    kx, ky, unit = -.05, -.23, .019
    width = 15 * unit + .014
    base = box("Base del teclado", (kx, ky, .009), (width, 6 * unit + .014, .018), black, bevel=.004)
    caps, legends = [], []
    cells = atlas.keyboard_cells()
    for r, row in enumerate(atlas.KEYBOARD_ROWS):
        x = kx - 15 * unit / 2
        y = ky + (2.5 - r) * unit
        for label, w in row:
            cx = x + w * unit / 2
            caps.append(box("Tecla", (cx, y, .021), (w * unit - .0032, unit - .0032, .007), black, bevel=.0016, segments=2))
            if label:
                i = cells[label]
                col, rw = i % 16, i // 16
                vc, half = 1 - (rw + .5) / 8, (1 / 16 - .008) / 2
                rect = atlas.sub("teclado", col / 16 + .004, vc - half, (col + 1) / 16 - .004, vc + half)
                s = unit - .0056
                legends.append(decal("Leyenda", "teclado", (cx, y, .02465), s, "+z", rect=rect, height=s))
            x += w * unit
    merge("Teclas", caps)
    merge("Leyendas", legends)
    loft("Mouse", [(.22, -.22, 0, .031, .058, 2.3), (.22, -.22, .004, .032, .060, 2.3), (.22, -.218, .025, .028, .052, 2.2),
                   (.22, -.212, .036, .018, .034, 2), (.22, -.21, .039, .006, .012, 2)], black, subsurf=1, count=48)
    cylinder("Rueda", (.22, -.245, .036), .007, .006, M("caucho"), 24, AXES["+x"], bevel=.001)


def laundry(kind):
    enamel, white = M("esmalte_electro"), M("plastico_blanco_liso")
    body = box("Gabinete", (0, .29, .425), (.596, .56, .83), enamel, bevel=.008)
    cut(body, cutter(lathe("Cortador", [(0, -.01), (.185, -.01), (.185, .30), (0, .30)], None, (0, -.001, .42), "+y")))
    box("Tapa", (0, .29, .85), (.60, .58, .02), enamel, bevel=.004)
    box("Panel", (0, .0, .78), (.596, .012, .102), white, bevel=.003)
    decal("Panel impreso", kind, (0, -.0063, .78), .596)
    box("Cajón" if kind == "lavarropas" else "Depósito de agua", (-.19, -.008, .78), (.20, .016, .086), white, bevel=.004)
    box("Tirador del cajón", (-.19, -.0165, .745), (.08, .004, .012), M("plastico_negro"), bevel=.0015)
    x, z = on_panel(kind, .596, 0, .78, *atlas.WASHER_KNOB)
    knob("Selector de programas", (x, -.006, z), .028, .024, white)
    # Puerta circular con aro, vidrio y burlete; tambor visible.
    lathe("Aro de puerta", [(.17, 0), (.245, 0), (.248, .012), (.235, .042), (.19, .052), (.17, .048)], white if kind == "lavarropas" else M("acero_grafito"), (0, -.004, .42), "-y", 64, closed=True)
    lathe("Moldura cromada", [(.236, .040), (.240, .040), (.240, .045), (.236, .045)], M("cromo"), (0, -.004, .42), "-y", 64, closed=True)
    glass = [(0, -.035), (.175, -.03), (.178, .0), (.172, .048), (.12, .053), (0, .056)] if kind == "lavarropas" else [(0, .02), (.176, .02), (.176, .05), (0, .052)]
    lathe("Vidrio de puerta", glass, M("vidrio_gris"), (0, -.004, .42), "-y", 64)
    lathe("Burlete", [(.165, 0), (.188, 0), (.188, .02), (.17, .03), (.165, .02)], M("caucho"), (0, .008, .42), "+y", 64, closed=True)
    lathe("Tambor", [(0, .28), (.18, .28), (.18, .02)], M("inox_electro"), (0, 0, .42), "+y", 64)
    merge("Paletas del tambor", [box("Paleta", (.15 * math.cos(t), .15, .42 + .15 * math.sin(t)), (.03, .24, .025), M("inox_electro"), bevel=.006) for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)])
    box("Manija de puerta", (.235, -.03, .42), (.03, .03, .08), M("plastico_negro"), bevel=.006)
    box("Bisagra", (-.25, -.01, .42), (.03, .02, .10), white, bevel=.005)
    box("Tapa de servicio", (-.20, -.002, .06), (.15, .004, .06), enamel, bevel=.0015)
    if kind == "secarropas":
        merge("Rejilla de aire", [box("Lama", (.12 + i * .012, -.002, .06), (.004, .004, .05), M("plastico_negro"), bevel=.001) for i in range(12)])
    feet([(-.27, .05), (.27, .05), (-.27, .53), (.27, .53)], .016, .012, M("plastico_negro"))


# --------------------------------------------------------------------------- equipos de red y edificio

def ports(chassis, positions, y_front, size=(.0118, .0092), shield=(.0146, .0128), depth=.018, keyed=True):
    """Puertos RJ45: jaula metálica, hueco con muesca y fondo oscuro; un único cortador por equipo."""
    shields, cs, backs = [], [], []
    for x, z in positions:
        shields.append(box("Jaula", (x, y_front - .0007, z), (shield[0], .0016, shield[1]), M("acero_galvanizado"), bevel=.0004, segments=1))
        cs.append(cutter_box((x, y_front + depth / 2 - .003, z - .0006), (size[0], depth + .004, size[1])))
        if keyed:
            cs.append(cutter_box((x, y_front + depth / 2 - .003, z + size[1] / 2), (size[0] * .45, depth + .004, .004)))
        backs.append(box("Fondo de puerto", (x, y_front + depth - .002, z), (size[0] + .002, .002, size[1] + .004), M("plastico_negro"), bevel=0))
        backs.append(box("Contactos", (x, y_front + depth * .55, z + size[1] / 2 - .0012), (size[0] * .8, depth * .7, .0015), M("bronce"), bevel=0))
    for c in cs:
        CUTTERS.remove(c)
    joined = merge("Cortador de puertos", cs)
    CUTTERS.append(joined)
    sh = merge("Jaulas", shields)
    cut(sh, joined)
    cut(chassis, joined)
    merge("Interior de puertos", backs)


def rack_unit(kind, z=0.0, y_front=0.0, ears=True):
    """Equipo de 1U y 19": switch, router o patch panel. z = base del equipo; y_front = plano frontal."""
    depth = {"switch": .25, "router": .30, "patch": .10}[kind]
    w = .44
    chassis = box("Chasis " + kind, (0, y_front + depth / 2, z + .0222), (w, depth, .0435), M("pintura_equipo"), bevel=.0012)
    if ears:
        ear_parts = [box("Oreja", (s * (w / 2 + .0105), y_front + .0015, z + .0222), (.021, .003, .0435), M("pintura_equipo"), bevel=.0006) for s in (-1, 1)]
        ear = merge("Orejas", ear_parts)
        holes = [cutter(lathe("Cortador", [(0, 0), (.0032, 0), (.0032, .01), (0, .01)], None, (s * (w / 2 + .0105), y_front - .004, z + zz), "+y")) for s in (-1, 1) for zz in (.0095, .035)]
        for h in holes:
            CUTTERS.remove(h)
        hj = merge("Cortador orejas", holes)
        CUTTERS.append(hj)
        cut(ear, hj)
    leds = []
    if kind == "switch":
        cols = [-.155 + i * .0155 + (i // 6) * .008 for i in range(12)]
        ports(chassis, [(x, z + zz) for x in cols for zz in (.0085, .0215)], y_front)
        cages = [(.105 + c * .0175, z + .0085 + r * .013) for c in range(2) for r in range(2)]
        ports(chassis, cages, y_front, size=(.0138, .0090), shield=(.0158, .0118), depth=.03, keyed=False)
        ports(chassis, [(-.195, z + .015)], y_front)
        leds += [(x + s * .0045, z + .0378, "led_verde" if (i + s) % 3 else "led_ambar") for i, x in enumerate(cols) for s in (-1, 1) if (i * 7 + s) % 4]
        leds += [(.17 + i * .012, z + .015, "led_verde") for i in range(3)]
        decal("Leyenda", "switch", (0, y_front - .0002, z + .0358), w, rect=atlas.sub("switch", 0, .62, 1, .95))
    elif kind == "router":
        cols = [-.07 + i * .0175 for i in range(6)]
        ports(chassis, [(x, z + .016) for x in cols], y_front)
        ports(chassis, [(.06 + i * .0185, z + .016) for i in range(2)], y_front, size=(.0138, .0090), shield=(.0158, .0118), depth=.03, keyed=False)
        ports(chassis, [(-.18, z + .016)], y_front)
        box("USB", (-.155, y_front - .0005, z + .016), (.013, .002, .006), M("acero_galvanizado"), bevel=0)
        cylinder("Botón de encendido", (.19, y_front - .002, z + .016), .006, .004, M("plastico_negro"), 24, AXES["-y"], bevel=.001)
        leds += [(x, z + .029, "led_verde") for x in cols] + [(.14 + i * .012, z + .016, "led_verde" if i else "led_azul") for i in range(3)]
        decal("Leyenda", "router", (0, y_front - .0002, z + .0358), w, rect=atlas.sub("router", 0, .62, 1, .95))
    else:
        xs = [(.08 + i * .0365 + (i // 6) * .011 - .5) * w for i in range(24)]
        ports(chassis, [(x, z + .013) for x in xs], y_front)
        decal("Numeración", "patch", (0, y_front - .0002, z + .0315), w, rect=atlas.sub("patch", 0, .3, 1, .7), height=w * .1 * .4)
        merge("Bloques IDC", [box("Bloque IDC", (x, y_front + depth + .008, z + .022), (.014, .016, .03), M("plastico_blanco_liso"), bevel=.001) for x in xs])
    if leds:
        merge("Testigos", [box("LED", (x, y_front - .0004, zz), (.0022, .001, .0016), M(mat), bevel=0) for x, zz, mat in leds])
    return chassis


def kiosk():
    graphite, steel = M("pintura_equipo"), M("inox_electro")
    box("Zócalo", (0, .08, .03), (.50, .42, .06), steel, bevel=.006)
    prism_x("Cuerpo", [(.25, .06), (.25, 1.70), (.05, 1.70), (-.10, 1.08), (-.10, .95), (-.03, .88), (-.03, .06)], .46, graphite, bevel=.01)
    tilt = -math.atan2(.15, .62)
    mid = Vector((0, -.025, 1.39))
    normal = Vector((0, -math.cos(tilt), -math.sin(tilt)))
    bez = box("Marco de pantalla", mid + normal * .003, (.42, .006, .64), M("vidrio_negro"), bevel=.003)
    bez.rotation_euler = (tilt, 0, 0)
    decal("Pantalla", "kiosco", mid + normal * .0064, .36, tilt=tilt)
    # Teclado PIN y lector de tarjetas sobre el plano a 45°.
    pad_c = Vector((.08, -.065, .915))
    pad = box("Teclado PIN", pad_c, (.11, .07, .025), M("plastico_negro"), bevel=.004)
    pad.rotation_euler = (math.radians(45), 0, 0)
    keys = []
    for i in range(12):
        lx, ly = -.03 + (i % 3) * .03, .02 - (i // 3) * .015
        p = pad_c + Vector((lx, ly * math.cos(math.radians(45)), ly * math.sin(math.radians(45)))) + Vector((0, -.0095, .0095))
        k = box("Tecla PIN", p, (.022, .011, .004), M("cromo") if i < 9 or i == 10 else M("esmalte_rojo") if i == 9 else M("esmalte_amarillo"), bevel=.0012)
        k.rotation_euler = (math.radians(45), 0, 0)
        keys.append(k)
    merge("Teclas PIN", keys)
    reader = box("Lector de tarjetas", (-.12, -.06, .925), (.10, .06, .04), M("plastico_negro"), bevel=.006)
    reader.rotation_euler = (math.radians(45), 0, 0)
    cut(reader, cutter_box((-.12, -.075, .935), (.088, .006, .03), (math.radians(45), 0, 0)))
    box("Boca de impresora", (0, -.033, .74), (.14, .006, .035), M("plastico_negro"), bevel=.003)
    box("Ranura de ticket", (0, -.0365, .742), (.10, .002, .004), M("vidrio_negro"), bevel=0)
    box("Lector QR", (.15, -.0335, .80), (.07, .004, .05), M("vidrio_negro"), bevel=.002)


def rack():
    paint = M("pintura_equipo")
    posts = [box("Parante", (x, y, 1.0), (.04, .04, 1.90), paint, bevel=.003) for x in (-.28, .28) for y in (.02, .78)]
    merge("Estructura", posts + [box("Techo", (0, .40, 1.975), (.60, .80, .05), paint, bevel=.004),
                                 box("Base", (0, .40, .075), (.60, .80, .05), paint, bevel=.004)])
    sides = [box("Lateral", (s * .297, .40, 1.0), (.008, .72, 1.84), paint, bevel=.002) for s in (-1, 1)]
    sides += [box("Cerradura lateral", (s * .3015, .40, 1.6), (.002, .03, .06), M("cromo"), bevel=.0005) for s in (-1, 1)]
    merge("Laterales", sides + [box("Fondo", (0, .796, 1.0), (.58, .008, 1.84), paint, bevel=.002)])
    roof_slots = cutter_box((0, .55, 2.0), (.40, .12, .03))
    cut(bpy.data.objects["Estructura"], roof_slots)
    wheels = []
    for x in (-.24, .24):
        for y in (.08, .72):
            wheels.append(box("Soporte de rueda", (x, y, .045), (.04, .04, .012), M("acero_galvanizado"), bevel=.002))
            wheels.append(cylinder("Rueda", (x, y, .025), .025, .02, M("caucho"), 32, AXES["+x"], bevel=.003))
    merge("Ruedas", wheels)
    frame = [box("Marco de puerta", (s * .285, -.012, 1.0), (.03, .02, 1.88), paint, bevel=.003) for s in (-1, 1)]
    frame += [box("Marco de puerta", (0, -.012, z), (.60, .02, .04), paint, bevel=.003) for z in (.08, 1.92)]
    merge("Marco de puerta", frame)
    box("Vidrio de puerta", (0, -.012, 1.0), (.54, .005, 1.80), M("vidrio_gris"), bevel=.001)
    box("Manija de puerta", (.262, -.032, 1.0), (.022, .016, .16), M("plastico_negro"), bevel=.004)
    cylinder("Cerradura", (.262, -.041, 1.05), .006, .004, M("cromo"), 24, AXES["-y"], bevel=.0008)
    merge("Rieles", [box("Riel", (s * .2325, .07, 1.0), (.016, .002, 1.80), M("acero_galvanizado"), bevel=0) for s in (-1, 1)]
          + [box("Riel trasero", (s * .2325, .72, 1.0), (.016, .002, 1.80), M("acero_galvanizado"), bevel=0) for s in (-1, 1)])
    u = .04445
    base = 1.55
    layout = ["patch", "switch", "patch", "switch", "router"]
    for i, kind in enumerate(layout):
        rack_unit(kind, base - i * u * 1.0 - (i >= 4) * u, y_front=.0705)
    # Cables de parcheo entre patch panel y switch (azules, curvados).
    cables = []
    xs = [(.08 + i * .0365 + (i // 6) * .011 - .5) * .44 for i in range(24)]
    cols = [-.155 + i * .0155 + (i // 6) * .008 for i in range(12)]
    for n in range(12):
        for top in (0, 1):
            pz = base - (2 * top) * u + .013
            sz = base - (2 * top + 1) * u + .0085 + .013 * (n % 2)
            px = xs[n * 2 + (n % 2)]
            sx = cols[n]
            cables.append(tube_path("Cable", [(px, .055, pz), (px, .02, pz), ((px + sx) / 2, .005, (pz + sz) / 2), (sx, .02, sz), (sx, .055, sz)], .0028, M("plastico_azul"), vertices=8, bend=.012))
    merge("Cables de parcheo", cables)
    merge("Bandejas pasacables", [box("Bandeja pasacables", (0, .06, base - 5.5 * u - k * .2), (.44, .08, .03), paint, bevel=.002) for k in range(1)])


def access_point():
    lathe("Soporte", [(0, 0), (.065, 0), (.065, .006), (0, .006)], M("plastico_blanco_liso"))
    lathe("Cuerpo", [(0, .006), (.094, .006), (.10, .012), (.10, .03), (.092, .040), (0, .043)], M("plastico_blanco_liso"), segments=72)
    lathe("Anillo LED", [(.028, .0425), (.031, .0425), (.031, .044), (.028, .044)], M("led_azul"), closed=True)
    box("Puerto de red", (0, .099, .02), (.014, .004, .011), M("plastico_negro"), bevel=.0008)


def projector():
    white = M("plastico_blanco_liso")
    body = box("Cuerpo", (0, 0, .06), (.33, .25, .10), white, bevel=.02)
    slots(body, [(.04 + i * .012, -.125, .06) for i in range(9)], (.005, .02, .05))
    slots(body, [(.165, -.06 + i * .012, .06) for i in range(11)], (.02, .005, .05))
    box("Fondo de rejilla", (.088, -.11, .06), (.12, .004, .06), M("plastico_negro"), bevel=0)
    lathe("Barril de lente", [(.035, 0), (.042, 0), (.042, .018), (.044, .02), (.044, .03), (.036, .032), (.036, .034)], M("plastico_negro"), (-.08, -.122, .058), "-y", closed=True)
    lathe("Lente", [(0, .022), (.034, .022), (.032, .03), (.02, .034), (0, .035)], M("vidrio_negro"), (-.08, -.122, .058), "-y")
    merge("Anillo de foco", [box("Estría", (-.08 + .0445 * math.cos(t), -.145, .058 + .0445 * math.sin(t)), (.003, .008, .003), M("plastico_negro"), bevel=0) for t in (i / 36 * math.tau for i in range(36))])
    merge("Botonera", [cylinder("Botón", (.06 + i * .022, .07, .1105), .0065, .002, M("plastico_negro") if i else white, 24, bevel=.0008) for i in range(4)])
    merge("Testigos", [cylinder("Testigo", (.06 + i * .014, .095, .1102), .0016, .001, M("led_verde" if i else "led_ambar"), 12, bevel=0) for i in range(2)])
    feet([(-.13, -.09), (.13, -.09), (0, .10)], .012, .012, M("plastico_negro"))


# --------------------------------------------------------------------------- PR-E: cocina y baño

def plate_profile(r, h=.022):
    return [(0, 0), (r * .45, 0), (r * .5, .004), (r * .55, .005), (r * .97, h - .004), (r, h), (r * .985, h + .001),
            (r * .95, h - .003), (r * .53, .0075), (0, .0075)]


def dish_rack():
    steel = M("inox_electro")
    tray = box("Bandeja", (0, 0, .012), (.45, .30, .024), M("plastico_blanco_liso"), bevel=.007)
    cut(tray, cutter_box((0, 0, .022), (.43, .28, .012)))
    box("Pico de desagüe", (0, -.157, .012), (.04, .02, .012), M("plastico_blanco_liso"), bevel=.003)
    wire = []
    for y in (-.10, .03, .12):
        wire.append(rod("Larguero", (-.21, y, .03), (.21, y, .03), .0025, steel))
    for y, h in ((-.10, .11), (.03, .19)):
        for i in range(15):
            x = -.20 + i * .02
            wire.append(rod("Púa", (x, y, .03), (x, y, .03 + h), .0022, steel))
            wire.append(sphere("Remate", (x, y, .03 + h), .0028, steel, segments=10))
        wire.append(rod("Travesaño", (-.20, y, .03 + h * .55), (.08, y, .03 + h * .55), .0022, steel))
    for x in (-.205, .205):
        wire.append(tube_path("Pata", [(x, -.12, .024), (x, -.12, .03), (x, .14, .03), (x, .14, .024)], .0025, steel, vertices=8, bend=.01))
    merge("Alambre", wire)
    cylinder("Cubiertero", (.18, .06, .085), .035, .12, steel, 40, open_top=True, wall=.0015, bevel=.001)
    merge("Cubiertos", [rod("Cubierto", (.18 + .012 * math.cos(t), .06 + .012 * math.sin(t), .04), (.18 + .02 * math.cos(t), .06 + .02 * math.sin(t), .19), .003, steel) for t in (0, 2.1, 4.2)])
    for i, x in enumerate((-.15, -.09, -.03)):
        p = lathe("Plato", plate_profile(.115), M("ceramica_sanitaria"), (x, -.035, .03 + .115), "+x", 64)
        p.rotation_euler = (0, math.radians(90), math.radians(8 - i * 3))
        p.rotation_euler.x = math.radians(-12)
    lathe("Taza", [(0, 0), (.035, 0), (.04, .01), (.042, .085), (.039, .085), (.037, .012), (0, .01)], M("ceramica_sanitaria"), (.10, -.04, .115), "-z")
    tube_path("Asa de taza", [(.142, -.04, .095), (.162, -.04, .085), (.162, -.04, .05), (.142, -.04, .045)], .005, M("ceramica_sanitaria"), bend=.012)


def wall_cabinet():
    lac = M("laca_blanca")
    carcass = box("Mueble", (0, .185, .35), (1.20, .33, .70), lac, bevel=.002)
    cut(carcass, cutter_box((0, .17, .35), (.37, .30, .66)))
    box("Estante", (0, .18, .35), (.37, .28, .018), lac, bevel=.002)
    for x in (-.40, .40):
        box("Puerta", (x, .0095, .35), (.397, .019, .696), lac, bevel=.0015)
        handle_bar("Manija", (x - .08, 0, .06), (x + .08, 0, .06), .025, .006, M("inox_electro"))
    frame = [box("Marco de puerta vidriada", (s * .1855, .0095, .35), (.026, .019, .696), M("acero_grafito"), bevel=.0015) for s in (-1, 1)]
    frame += [box("Marco de puerta vidriada", (0, .0095, .35 + s * .335), (.397, .019, .026), M("acero_grafito"), bevel=.0015) for s in (-1, 1)]
    merge("Marco de puerta vidriada", frame)
    box("Vidrio", (0, .0095, .35), (.35, .004, .65), M("vidrio_gris"), bevel=.0008)
    handle_bar("Manija", (-.08, 0, .06), (.08, 0, .06), .025, .006, M("inox_electro"))
    for k in range(4):
        lathe("Plato", plate_profile(.12), M("ceramica_sanitaria"), (-.02, .19, .035 + k * .009))
    for i in range(3):
        lathe("Vaso", [(0, 0), (.032, 0), (.036, .12), (.033, .12), (.029, .006), (0, .006)], M("vidrio"), (-.12 + i * .1, .17, .359), segments=40)


def counter_unit(width, depth, top_mat, fronts, island=False):
    """Bajo mesada: zócalo, gabinete, frentes (lista de (x0, x1, [alturas de cajón] o None)) y manijas."""
    lac = M("laca_blanca") if not island else M("roble_natural")
    body_d = .60 if island else depth - .02
    box("Zócalo", (0, .36 if not island else .30, .05), (width - .04, body_d - .10, .10), M("pintura_equipo"), bevel=.002)
    box("Gabinete", (0, .02 + body_d / 2, .48), (width - .02, body_d, .76), lac, bevel=.002)
    for x0, x1, drawers in fronts:
        cx, w = (x0 + x1) / 2, x1 - x0 - .003
        if drawers:
            z = .10
            for h in drawers:
                box("Frente de cajón", (cx, .01, z + h / 2), (w, .02, h - .003), M("roble_claro") if not island else M("laca_blanca"), bevel=.0015)
                handle_bar("Manija", (cx - .08, 0, z + h - .04), (cx + .08, 0, z + h - .04), .028, .006, M("inox_electro"))
                z += h
        else:
            box("Puerta", (cx, .01, .48), (w, .02, .757), M("roble_claro") if not island else M("laca_blanca"), bevel=.0015)
            hx = x0 + .04 if (fronts.index((x0, x1, drawers)) % 2) else x1 - .04
            handle_bar("Manija", (hx, 0, .70), (hx, 0, .82), .028, .006, M("inox_electro"))


def countertop():
    fronts = [(-.89, -.44, [.19, .285, .285]), (-.44, .003, None), (.003, .446, None), (.446, .89, None)]
    counter_unit(1.80, .60, "marmol", fronts)
    box("Mesada de mármol", (0, .29, .875), (1.80, .62, .03), M("marmol"), bevel=.002)
    box("Alzada", (0, .59, .94), (1.80, .02, .10), M("marmol"), bevel=.0015)


def island():
    fronts = [(-.75, -.25, [.19, .285, .285]), (-.25, .25, None), (.25, .75, None)]
    counter_unit(1.52, .60, "granito", fronts, island=True)
    box("Panel trasero", (0, .615, .48), (1.50, .02, .76), M("roble_natural"), bevel=.0015)
    box("Tapa de granito", (0, .44, .88), (1.60, .92, .04), M("granito"), bevel=.003)


def toilet():
    cer = M("ceramica_sanitaria")
    loft("Pedestal", [(0, .07, 0, .125, .17, 2.6), (0, .065, .012, .13, .18, 2.6), (0, .04, .12, .14, .22, 2.5),
                      (0, .01, .26, .165, .28, 2.4), (0, 0, .37, .18, .31, 2.4), (0, 0, .40, .178, .305, 2.4)], cer, subsurf=2)
    loft("Aro del asiento", [(0, -.06, .400, .177, .232, 2.2), (0, -.06, .414, .178, .234, 2.2)], M("plastico_blanco_liso"), subsurf=1)
    loft("Tapa", [(0, -.058, .416, .178, .234, 2.2), (0, -.058, .428, .176, .231, 2.2), (0, -.058, .438, .165, .218, 2.2)], M("plastico_blanco_liso"), subsurf=1)
    merge("Bisagras", [cylinder("Bisagra", (x, .175, .422), .011, .03, M("cromo"), 24, AXES["+x"], bevel=.002) for x in (-.075, .075)])
    box("Mochila", (0, .262, .59), (.36, .16, .38), cer, bevel=.025)
    box("Tapa de mochila", (0, .262, .7925), (.37, .17, .025), cer, bevel=.008)
    lathe("Pulsador", [(0, 0), (.022, 0), (.022, .004), (.02, .006), (0, .006)], M("cromo"), (0, .262, .805))
    box("División del pulsador", (0, .262, .8105), (.0015, .04, .002), M("plastico_negro"), bevel=0)


def bidet():
    cer = M("ceramica_sanitaria")
    ped = loft("Pedestal", [(0, .06, 0, .125, .16, 2.6), (0, .055, .012, .13, .17, 2.6), (0, .03, .14, .14, .21, 2.5),
                            (0, .0, .30, .17, .265, 2.4), (0, -.005, .39, .18, .275, 2.4), (0, -.005, .40, .178, .27, 2.4)], cer, subsurf=2)
    bowl = sphere("Cortador", (0, -.06, .40), 1.0, cer, segments=48)
    bowl.scale = (.135, .19, .20)
    cut(ped, cutter(bowl))
    lathe("Sopapa", [(0, 0), (.02, 0), (.02, .003), (0, .004)], M("cromo"), (0, -.06, .20))
    chrome = M("cromo")
    lathe("Monocomando", [(0, 0), (.024, 0), (.024, .006), (.021, .008), (.021, .07), (.018, .08), (0, .08)], chrome, (0, .17, .40))
    rod("Pico", (0, .17, .45), (0, .10, .45), .009, chrome)
    lathe("Aireador", [(0, 0), (.0095, 0), (.0095, .014), (0, .014)], chrome, (0, .102, .438))
    box("Palanca", (0, .20, .485), (.014, .07, .008), chrome, bevel=.003)


def washbasin():
    cer, chrome = M("ceramica_sanitaria"), M("cromo")
    basin = box("Lavamanos", (0, 0, .375), (.55, .45, .15), cer, bevel=.03)
    bowl = sphere("Cortador", (0, -.03, .45), 1.0, cer, segments=48)
    bowl.scale = (.21, .15, .13)
    cut(basin, cutter(bowl))
    lathe("Sopapa", [(0, 0), (.02, 0), (.02, .003), (0, .004)], chrome, (0, -.03, .32))
    lathe("Monocomando", [(0, 0), (.025, 0), (.025, .006), (.022, .008), (.022, .12), (.019, .13), (0, .13)], chrome, (0, .16, .45))
    rod("Pico", (0, .16, .555), (0, .06, .545), .01, chrome)
    lathe("Aireador", [(0, 0), (.0105, 0), (.0105, .015), (0, .015)], chrome, (0, .062, .53))
    box("Palanca", (0, .19, .59), (.016, .08, .009), chrome, bevel=.0035)
    rod("Tubo de descarga", (0, -.03, .30), (0, -.03, .14), .016, chrome)
    lathe("Sifón de botella", [(0, 0), (.03, 0), (.032, .01), (.032, .13), (.026, .14), (0, .14)], chrome, (0, -.03, 0))
    rod("Salida a pared", (0, -.03, .11), (0, .22, .11), .016, chrome)
    lathe("Roseta", [(0, 0), (.035, 0), (.035, .006), (0, .008)], chrome, (0, .218, .11), "-y")


def bathtub():
    cer, chrome = M("ceramica_sanitaria"), M("cromo")
    tub = box("Bañera", (0, 0, .275), (1.70, .75, .55), cer, bevel=.03)
    inner = box("Cortador", (.03, 0, .35), (1.56, .63, .50), cer, bevel=.18, segments=6)
    CUTTERS.append(inner)
    cut(tub, inner)
    lathe("Desagüe", [(0, 0), (.035, 0), (.035, .003), (0, .004)], chrome, (-.65, 0, .10))
    lathe("Rebosadero", [(0, 0), (.04, 0), (.038, .006), (0, .008)], chrome, (-.749, 0, .44), "+x")
    lathe("Mezclador", [(0, 0), (.028, 0), (.028, .05), (.024, .06), (0, .06)], chrome, (-.81, 0, .55))
    rod("Caño", (-.81, 0, .59), (-.66, 0, .58), .013, chrome)
    lathe("Aireador", [(0, 0), (.014, 0), (.014, .016), (0, .016)], chrome, (-.665, 0, .562))
    for y in (-.07, .07):
        lathe("Volante", [(0, 0), (.02, 0), (.022, .01), (.018, .04), (0, .042)], chrome, (-.81, y, .55))


def shower():
    cer, chrome = M("ceramica_sanitaria"), M("cromo")
    tray = box("Plato de ducha", (0, 0, .02), (.90, .90, .04), cer, bevel=.006)
    cut(tray, cutter_box((0, 0, .04), (.84, .84, .03)))
    grate = box("Rejilla de desagüe", (0, 0, .0262), (.12, .12, .0025), chrome, bevel=.0008)
    slots(grate, [(0, -.045 + i * .01, .0262) for i in range(10)], (.09, .0035, .01))
    box("Fondo de desagüe", (0, 0, .0245), (.11, .11, .001), M("plastico_negro"), bevel=0)
    lathe("Mezcladora termostática", [(0, -.15), (.03, -.15), (.03, .15), (0, .15)], chrome, (0, .39, 1.05), "+x")
    for x in (-.17, .17):
        lathe("Volante", [(0, 0), (.032, 0), (.034, .012), (.03, .04), (0, .042)], chrome, (x * .88 + (.0 if x < 0 else 0), .39, 1.05), "+x" if x > 0 else "-x")
    merge("Soportes de pared", [box("Soporte", (x, .43, 1.05), (.03, .08, .03), chrome, bevel=.006) for x in (-.12, .12)]
          + [box("Soporte", (0, .43, 1.95), (.03, .07, .03), chrome, bevel=.006)])
    tube_path("Barral", [(0, .39, 1.08), (0, .39, 2.06), (0, .12, 2.06)], .011, chrome, vertices=24, bend=.06)
    lathe("Flor de lluvia", [(0, 0), (.125, 0), (.125, .008), (.11, .012), (.02, .016), (.015, .03), (0, .03)], chrome, (0, .12, 2.02), segments=72)
    lathe("Placa de rociadores", [(0, 0), (.11, 0), (.11, .001), (0, .001)], M("caucho"), (0, .12, 2.0195), "-z", 72)
    box("Deslizador", (0, .37, 1.55), (.035, .05, .06), chrome, bevel=.008)
    phone = rod("Teléfono", (0, .34, 1.48), (0, .31, 1.66), .013, chrome)
    lathe("Cabezal del teléfono", [(0, 0), (.045, 0), (.047, .012), (.04, .022), (0, .024)], chrome, (0, .30, 1.68), "-y")
    tube_path("Flexible", [(0, .385, 1.02), (0, .36, .75), (.05, .33, .62), (.06, .30, .75), (0, .34, 1.47)], .0075, M("inox_electro"), vertices=12, bend=.08)


def shower_screen():
    alu = M("inox_electro")
    box("Riel inferior", (0, 0, .012), (1.20, .045, .024), alu, bevel=.003)
    box("Riel superior", (0, 0, 1.985), (1.20, .045, .03), alu, bevel=.003)
    merge("Perfiles de pared", [box("Perfil de pared", (s * .59, 0, 1.0), (.02, .045, 1.95), alu, bevel=.003) for s in (-1, 1)])
    box("Vidrio fijo", (-.29, -.009, 1.0), (.58, .008, 1.94), M("vidrio"), bevel=.0015)
    box("Vidrio corredizo", (.27, .009, 1.0), (.62, .008, 1.94), M("vidrio"), bevel=.0015)
    merge("Ruedas", [cylinder("Rueda", (x, .02, 1.955), .018, .012, M("cromo"), 32, AXES["+y"], bevel=.002) for x in (.05, .49)]
          + [box("Soporte de rueda", (x, .014, 1.94), (.05, .008, .05), M("cromo"), bevel=.003) for x in (.05, .49)])
    handle_bar("Manija", (.53, .013, .85), (.53, .013, 1.15), .04, .01, M("cromo"), axis="+y")
    handle_bar("Manija interior", (.53, .005, .85), (.53, .005, 1.15), .04, .01, M("cromo"), axis="-y")
    merge("Burletes", [box("Burlete", (.578, .009, 1.0), (.006, .012, 1.92), M("vidrio_gris"), bevel=.001)])


def mirror_cabinet():
    lac = M("laca_blanca")
    box("Mueble", (0, .075, .355), (.60, .13, .69), lac, bevel=.003)
    for x in (-.15, .15):
        box("Puerta", (x, .0, .355), (.298, .018, .688), lac, bevel=.0015)
        box("Espejo", (x, -.0105, .355), (.29, .003, .68), M("espejo"), bevel=.0005)
    box("Luz LED", (0, .06, .006), (.56, .03, .006), M("difusor_frio"), bevel=0)


BUILDERS = {
    14: switch, 15: outlet, 16: thermostat, 24: split_unit, 33: television, 34: remote, 46: fridge, 47: gas_stove,
    48: toaster_oven, 49: microwave, 50: hood, 51: sink, 52: kitchen_tap, 53: dishwasher, 54: toaster, 55: kettle,
    56: coffee_maker, 57: blender, 58: food_processor, 70: computer, 79: lambda: laundry("lavarropas"),
    80: lambda: laundry("secarropas"), 150: kiosk, 151: rack, 152: lambda: rack_unit("switch"), 153: lambda: rack_unit("router"),
    154: lambda: rack_unit("patch"), 155: access_point, 156: projector,
    60: dish_rack, 61: wall_cabinet, 62: countertop, 63: island, 72: toilet, 73: bidet, 74: washbasin, 75: bathtub,
    76: shower, 77: shower_screen, 78: mirror_cabinet,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
