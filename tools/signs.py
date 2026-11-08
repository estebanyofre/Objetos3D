"""Lote PR-B: señalética (22 IDs). Metros, Z arriba, frente de la señal hacia −Y (igual que el piloto).

La cara impresa es una malla aparte con UV asignadas a mano sobre los atlas de tools/signs_atlas.py
(senales_viales y senales_info, 1024 px por celda: ≥1024 px/m en todas las caras). Chapas, postes,
abrazaderas, tornillos, maderas y piedras usan la biblioteca fotoescaneada de pbr.py con UV a escala real.
"""
import math

import bpy
import bmesh

import pbr
from geo import box, cylinder, rod, ring, screw_heads

FACE_GAP = .0012  # la lámina impresa queda 1,2 mm delante de la chapa


def _o(cell):
    col, row = cell % 4, cell // 4
    return col, 3 - row


def _rect(cell, a0, b0, a1, b1):
    x, y = _o(cell)
    return [(x + a0, y + b0), (x + a1, y + b0), (x + a1, y + b1), (x + a0, y + b1)]


def _ngon(cell, r, sides, rot=0.0, cx=.5, cy=.5):
    x, y = _o(cell)
    return [(x + cx + r * math.cos(rot + t * math.tau / sides), y + cy + r * math.sin(rot + t * math.tau / sides)) for t in range(sides)]


def _tri(cell):
    x, y = _o(cell)
    return [(x + .5 + .56 * math.cos(math.radians(90 + 120 * k) + math.pi), y + .64 + .56 * math.sin(math.radians(90 + 120 * k) + math.pi)) for k in range(3)]


MAP_BLOCK = [(2.25, 0.0), (3.75, 0.0), (3.75, 2.0), (2.25, 2.0)]  # celdas 10, 11, 14 y 15 del atlas de información

# id: (atlas, contorno en unidades de atlas, ancho real en metros, montaje, descripción)
SIGNS = {
    353: ("senales_viales", _ngon(0, .5, 8, math.pi / 8), .812, "poste", "Señal de PARE octogonal de 0,75 m entre lados, lámina retrorreflectiva sobre chapa de aluminio, en poste galvanizado de 60 mm."),
    352: ("senales_viales", _tri(1), .90, "poste", "Señal de ceda el paso triangular de 0,90 m de lado, lámina retrorreflectiva, en poste galvanizado."),
    346: ("senales_viales", _ngon(2, .47, 64), .75, "poste", "Señal de prohibido estacionar de 0,75 m de diámetro, en poste galvanizado con abrazaderas."),
    347: ("senales_viales", _ngon(3, .49, 64), .75, "poste", "Señal de contramano (prohibido el paso) de 0,75 m, en poste galvanizado."),
    348: ("senales_viales", _ngon(4, .49, 64), .75, "poste", "Señal de giro obligatorio a la derecha de 0,75 m, en poste galvanizado."),
    349: ("senales_viales", _ngon(5, .5, 4), .85, "poste", "Señal preventiva de zona escolar en rombo de 0,60 m de lado, en poste galvanizado."),
    350: ("senales_viales", _ngon(6, .47, 64), .75, "poste", "Señal de altura máxima 3,5 m de 0,75 m de diámetro, en poste galvanizado."),
    351: ("senales_viales", _ngon(7, .47, 64), .75, "poste", "Señal de prohibido el paso de camiones de 0,75 m, en poste galvanizado."),
    238: ("senales_viales", _ngon(8, .47, 64), .60, "poste", "Cartel de velocidad máxima 30 km/h de 0,60 m para calles de barrio, en poste galvanizado."),
    239: ("senales_viales", _rect(9, .01, .01, .99, .99), .60, "poste", "Cartel de calle sin salida de 0,60 × 0,60 m, en poste galvanizado."),
    354: ("senales_viales", _rect(10, .1667, 0, .8333, 1), .60, "poste", "Cartel de estacionamiento medido de 0,60 × 0,90 m con horarios, en poste galvanizado."),
    345: ("senales_viales", _rect(11, 0, .375, 1, .625), 1.00, "nomenclador", "Cartel nomenclador de avenida: dos placas de 1,00 × 0,25 m a doble faz en cruz sobre poste de 3,2 m."),
    95: ("senales_viales", _rect(12, 0, .25, 1, .75), .40, "pared", "Cartel fotoluminiscente de salida de emergencia de 0,40 × 0,20 m, atornillado a la pared."),
    135: ("senales_viales", _rect(13, 0, 0, 1, 1), .25, "pared", "Cartel de numeración de piso de 0,25 × 0,25 m en aluminio antracita, atornillado."),
    175: ("senales_viales", _rect(14, 0, .2, 1, .8), .20, "pared", "Placa de numeración domiciliaria esmaltada de 0,20 × 0,12 m con dos tornillos."),
    230: ("senales_viales", _rect(15, 0, .1667, 1, .8333), .60, "poste", "Cartel de alerta vecinal de 0,60 × 0,40 m en poste galvanizado."),
    306: ("senales_info", _rect(0, 0, .1667, 1, .8333), .90, "poste", "Cartel turístico de 0,90 × 0,60 m con destinos y distancias, en poste galvanizado."),
    307: ("senales_info", MAP_BLOCK, 1.20, "totem", "Mapa urbano público de 1,20 × 1,60 m a doble faz en tótem de acero antracita con vidrio protector."),
    402: ("senales_info", _rect(1, .125, 0, .875, 1), .60, "madera", "Cartel de horarios del parque de 0,60 × 0,80 m sobre dos postes de madera tratada."),
    403: ("senales_info", _rect(2, 0, .15, 1, .85), 1.00, "atril", "Plano de senderos de 1,00 × 0,70 m en atril de madera inclinado 30°."),
    424: ("senales_info", _rect(3, 0, .1667, 1, .8333), .30, "estaca", "Señal de identificación botánica de 0,30 × 0,20 m en estaca de acero, inclinada para lectura."),
    425: ("senales_info", _rect(4, 0, .1667, 1, .8333), .60, "bronce", "Placa conmemorativa de bronce de 0,60 × 0,40 m sobre bloque de granito con cara inclinada."),
}
DESCRIPTIONS = {k: v[4] for k, v in SIGNS.items()}


def _atlas(slug):
    if slug not in pbr.LIBRARY:
        pbr.LIBRARY[slug] = dict(name={"senales_viales": "Láminas de señalización vial", "senales_info": "Láminas de cartelería informativa"}[slug],
                                 generated=True, res=4096, size=(4, 4))
    return pbr.get(slug)


def _outline_m(points, width):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    scale = width / (max(xs) - min(xs))
    return [((x - cx) * scale, (y - cy) * scale) for x, y in points], scale, (max(ys) - min(ys)) * scale


def printed_face(name, points, width, center, mat, back=False, tilt=0.0):
    """Lámina impresa: polígono en el plano XZ con UV sobre el atlas (u = x/4, v = y/4)."""
    local, _, _ = _outline_m(points, width)
    mesh = bpy.data.meshes.new(name)
    verts = [((-x if back else x), 0, z) for x, z in local]
    mesh.from_pydata(verts, [], [list(range(len(verts)))])
    uv = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        px, py = points[loop.vertex_index]
        uv.data[loop.index].uv = (px / 4, py / 4)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.location = center
    obj.rotation_euler = (tilt, 0, 0)
    obj["keep_uv"] = True
    return obj


def plate(name, points, width, center, depth, mat, tilt=0.0):
    """Chapa con el contorno de la señal, extruida hacia +Y (atrás), con canto biselado."""
    local, _, _ = _outline_m(points, width)
    bm = bmesh.new()
    verts = [bm.verts.new((x, 0, z)) for x, z in local]
    face = bm.faces.new(verts)
    if face.normal.y > 0:
        face.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.location = center
    obj.rotation_euler = (tilt, 0, 0)
    mod = obj.modifiers.new("Bisel", "BEVEL")
    mod.width, mod.segments, mod.limit_method = min(.0012, depth * .4), 2, "ANGLE"
    return obj


def _pole(height, galv, radius=.0302):
    rod("Poste galvanizado", (0, 0, 0), (0, 0, height), radius, galv, 32, bevel=.002)
    cylinder("Tapa de poste", (0, 0, height + .006), radius + .002, .012, pbr.get("caucho"), 32, bevel=.003)
    cylinder("Collar de hormigón", (0, 0, .01), .13, .02, pbr.get("hormigon_vereda"), 48, bevel=.004)


def _clamp(z, y_plate, galv, half=.06):
    """Abrazadera: aro alrededor del poste y planchuela atornillada al refuerzo de la chapa."""
    ring("Abrazadera", (0, 0, z), .034, .004, galv, 32)
    box("Riel de refuerzo", (0, y_plate + .006, z), (half * 2, .012, .03), galv, .002)
    screw_heads("Bulón", [(x, y_plate - .0005, z) for x in (-.02, .02)], "y", galv, radius=.006)


def pole_sign(atlas, points, width, height_bottom=2.1, pole_top=None):
    galv = pbr.get("acero_galvanizado")
    mat = _atlas(atlas)
    _, _, h = _outline_m(points, width)
    zc = height_bottom + h / 2
    y_plate = -.045
    _pole(pole_top or zc + h / 2 + .05, galv)
    plate("Chapa de aluminio", points, width, (0, y_plate, zc), .002, galv)
    printed_face("Lámina retrorreflectiva", points, width, (0, y_plate - FACE_GAP, zc), mat)
    for dz in (-h * .3, h * .3):
        _clamp(zc + dz, y_plate + .002, galv, half=min(width * .35, .25))


def street_name(atlas, points, width):
    galv, dark = pbr.get("acero_galvanizado"), pbr.get("pintura_antracita")
    mat = _atlas(atlas)
    _pole(3.2, galv)
    for k, angle in enumerate((0, math.pi / 2)):
        z = 3.05 - k * .29
        holder = box("Soporte de placa", (0, 0, z), (width + .04, .03, .27), dark, .003)
        holder.rotation_euler = (0, 0, angle)
        for back in (False, True):
            side = 1 if back else -1
            d = side * (.015 + FACE_GAP)
            f = printed_face("Placa nomencladora", points, width, (-math.sin(angle) * d, math.cos(angle) * d, z), mat, back=back)
            f.rotation_euler = (0, 0, angle)
    box("Cabezal de fijación", (0, 0, 3.2 + .03), (.09, .09, .06), dark, .004)


def wall_sign(atlas, points, width, z, finish):
    mat = _atlas(atlas)
    _, _, h = _outline_m(points, width)
    plate("Chapa", points, width, (0, -.003, z), .003, finish)
    printed_face("Lámina", points, width, (0, -.003 - FACE_GAP, z), mat)
    inset = min(.015, width * .08)
    pts = [(x, -.003 - FACE_GAP - .0004, z + dz) for x in (-width / 2 + inset, width / 2 - inset) for dz in ((-h / 2 + inset, h / 2 - inset) if h > .15 else (0,))]
    screw_heads("Tornillo", pts, "y", pbr.get("acero_cepillado"), radius=.0035)


def totem(atlas, points, width):
    dark, glass = pbr.get("pintura_antracita"), pbr.get("vidrio")
    mat = _atlas(atlas)
    _, _, h = _outline_m(points, width)
    W, D, H = width + .10, .14, h + .70
    for x in (-W / 2 + .04, W / 2 - .04):
        box("Parante del tótem", (x, 0, H / 2), (.08, D, H), dark, .006)
    box("Cabezal", (0, 0, H - .04), (W, D, .08), dark, .006)
    box("Travesaño inferior", (0, 0, .55), (W, D, .08), dark, .006)
    box("Placa base", (0, 0, .01), (W + .1, D + .2, .02), dark, .004)
    zc = .59 + h / 2 + .02
    box("Panel interior", (0, 0, zc), (width, .02, h), dark, .002)
    for back in (False, True):
        side = 1 if back else -1
        printed_face("Mapa impreso", points, width, (0, side * (.01 + FACE_GAP), zc), mat, back=back)
        box("Vidrio protector", (0, side * .03, zc), (width, .006, h), glass, .001)


def wood_sign(atlas, points, width):
    wood = pbr.get("madera_exterior")
    mat = _atlas(atlas)
    _, _, h = _outline_m(points, width)
    zc = 1.0 + h / 2
    for x in (-width / 2 - .06, width / 2 + .06):
        box("Poste de madera", (x, 0, (zc + h / 2 + .12) / 2), (.09, .09, zc + h / 2 + .12), wood, .006)
        box("Remate del poste", (x, 0, zc + h / 2 + .13), (.11, .11, .02), wood, .004)
    box("Tablero de fondo", (0, .012, zc), (width + .06, .024, h + .06), wood, .004)
    plate("Chapa", points, width, (0, -.0015, zc), .003, pbr.get("pintura_antracita"))
    printed_face("Lámina", points, width, (0, -.0015 - FACE_GAP, zc), mat)
    screw_heads("Tirafondo", [(x * (width / 2 + .06), -.012, z) for x in (-1, 1) for z in (zc - h / 3, zc + h / 3)], "y", pbr.get("acero_galvanizado"), radius=.008)


def lectern(atlas, points, width):
    wood = pbr.get("madera_exterior")
    mat = _atlas(atlas)
    _, _, h = _outline_m(points, width)
    tilt = math.radians(60)  # tablero a 30° de la horizontal
    zc = .95
    for x in (-width / 2 + .08, width / 2 - .08):
        box("Poste de madera", (x, .05, zc / 2), (.10, .10, zc), wood, .006)
    board = box("Tablero inclinado", (0, .02, zc), (width + .08, .03, h + .08), wood, .004)
    board.rotation_euler = (-tilt, 0, 0)
    d = .015 + FACE_GAP  # cara superior del tablero, normal (0, −cos 60°, sen 60°)
    printed_face("Lámina", points, width, (0, .02 - d * math.cos(tilt), zc + d * math.sin(tilt)), mat, tilt=-tilt)
    box("Alero de madera", (0, .02 + (h / 2 + .06) * math.sin(math.radians(60)), zc + (h / 2 + .06) * math.cos(math.radians(60))),
        (width + .12, .12, .025), wood, .004)


def stake(atlas, points, width):
    galv = pbr.get("pintura_antracita")
    mat = _atlas(atlas)
    _, _, h = _outline_m(points, width)
    rod("Estaca", (0, .02, 0), (0, .02, .55), .009, galv, 16)
    zc = .58
    plate("Chapa", points, width, (0, 0, zc), .003, galv, tilt=math.radians(-45))
    printed_face("Lámina", points, width, (0, -FACE_GAP * .7, zc + FACE_GAP * .7), mat, tilt=math.radians(-45))
    box("Soporte", (0, .02, zc - .02), (.04, .04, .04), galv, .003)


def bronze_plaque(atlas, points, width):
    granite = pbr.get("granito")
    mat = _atlas(atlas)
    _, _, h = _outline_m(points, width)
    W, D, H_front, H_back = .80, .45, .55, .70
    verts = [(-W / 2, -D / 2, 0), (W / 2, -D / 2, 0), (W / 2, D / 2, 0), (-W / 2, D / 2, 0),
             (-W / 2, -D / 2, H_front), (W / 2, -D / 2, H_front), (W / 2, D / 2, H_back), (-W / 2, D / 2, H_back)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh = bpy.data.meshes.new("Bloque de granito")
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new("Bloque de granito", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(granite)
    mod = obj.modifiers.new("Bisel", "BEVEL")
    mod.width, mod.segments, mod.limit_method = .01, 3, "ANGLE"
    slope = math.atan2(H_back - H_front, D)
    tilt = -(math.pi / 2 - slope)
    zc = (H_front + H_back) / 2
    off = .004  # espesor de la placa sobre la cara inclinada, normal (0, −sen s, cos s)
    plate("Placa de bronce", points, width, (0, -off * math.sin(slope), zc + off * math.cos(slope)), .004, pbr.get("bronce"), tilt=tilt)
    printed_face("Relieve de bronce", points, width, (0, -(off + .0045) * math.sin(slope), zc + (off + .0045) * math.cos(slope)), mat, tilt=tilt)


MOUNTS = {"poste": pole_sign, "nomenclador": street_name, "totem": totem, "madera": wood_sign, "atril": lectern, "estaca": stake, "bronce": bronze_plaque}


def build(number):
    atlas, points, width, mount, _ = SIGNS[number]
    if mount == "pared":
        finish = pbr.get("pintura_antracita") if number == 135 else pbr.get("esmalte_blanco")
        wall_sign(atlas, points, width, {95: 2.2, 135: 1.6, 175: 1.8}[number], finish)
    elif mount == "poste":
        pole_sign(atlas, points, width, 2.6 if number in (230, 306) else 2.1)
    else:
        MOUNTS[mount](atlas, points, width)
