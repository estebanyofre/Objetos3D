"""Mobiliario urbano del piloto en metros (Z arriba, coordenadas de mundo)."""
import math

import bpy
from mathutils import Vector

import pbr
from geo import box, cylinder, rod, tube_path, sphere, pivot, keyframes, screw_heads, taper, ring

def palette():
    return {k: pbr.get(v) for k, v in {
        "steel": "pintura_antracita", "galv": "acero_galvanizado", "glass": "vidrio_gris", "white": "esmalte_blanco",
        "wood": "madera_exterior", "red": "esmalte_rojo", "blue": "esmalte_azul", "yellow": "esmalte_amarillo",
        "light": "difusor", "rubber": "caucho", "inox": "acero_cepillado", "concrete": "hormigon",
    }.items()}


def nut(location, m, size=.024, axis="z"):
    """Tuerca hexagonal con arandela, para anclajes y bulones."""
    rot = {"z": (0, 0, 0), "x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0)}[axis]
    cylinder("Arandela", location, size * .9, size * .12, m, 24, rot, .0008)
    offset = Vector({"z": (0, 0, 1), "x": (1, 0, 0), "y": (0, 1, 0)}[axis]) * size * .45
    cylinder("Tuerca", Vector(location) + offset, size * .55, size * .7, m, 6, rot, .0015)
    cylinder("Espárrago", Vector(location) + offset * 1.9, size * .3, size * .7, m, 12, rot, .0008)


def street_lamp(m):
    box("Placa base", (0, 0, .01), (.36, .36, .02), m["galv"], .003)
    for x in (-.13, .13):
        for y in (-.13, .13):
            nut((x, y, .02), m["galv"], .026)
    cylinder("Base de columna", (0, 0, .32), .10, .60, m["steel"], 40, bevel=.004, top_radius=.085)
    box("Tapa de registro", (0, -.093, .33), (.07, .012, .22), m["steel"], .003)
    for z in (.24, .42):
        cylinder("Tornillo de registro", (0, -.1, z), .005, .004, m["inox"], 12, (math.pi / 2, 0, 0))
    cylinder("Columna cónica", (0, 0, 2.0), .075, 2.8, m["steel"], 40, bevel=0, top_radius=.05)
    cylinder("Collarín", (0, 0, 3.42), .062, .06, m["galv"], 32, bevel=.003)
    tube_path("Brazo curvo", [(0, 0, 3.40), (0, 0, 3.55), (.08, 0, 3.66), (.30, 0, 3.70), (.55, 0, 3.70)], .035, m["steel"])
    # Luminaria LED vial: carcasa de aluminio inyectado, aletas de disipación, manguito al brazo,
    # módulo de 4 × 10 LED con lentes y vidrio templado. Horizontal (0°), a 3,70 m.
    hz = 3.70
    cylinder("Manguito de entrada", (.53, 0, hz), .042, .12, m["steel"], 32, (0, math.pi / 2, 0), .004)
    box("Carcasa de luminaria", (.86, 0, hz), (.60, .30, .07), m["steel"], .022, segments=5)
    box("Tapa superior", (.86, 0, hz + .04), (.50, .24, .02), m["steel"], .008, segments=3)
    for i in range(9):
        box("Aleta de disipación", (.86, -.10 + i * .025, hz + .062), (.44, .004, .026), m["steel"], .0015)
    box("Marco del módulo", (.88, 0, hz - .036), (.48, .22, .008), m["steel"], .003)
    box("Placa LED", (.88, 0, hz - .041), (.44, .18, .003), pbr.get("acero_grafito"), .001)
    for i in range(10):
        for j in range(4):
            cylinder("Lente LED", (.70 + i * .04, -.06 + j * .04, hz - .044), .009, .005, m["light"], 16, bevel=.002)
    box("Vidrio templado", (.88, 0, hz - .0485), (.45, .19, .003), pbr.get("vidrio"), 0)
    for x in (.65, 1.11):
        for y in (-.1, .1):
            cylinder("Tornillo de marco", (x, y, hz - .041), .005, .004, m["inox"], 12)
    cylinder("Fotocélula", (1.0, 0, hz + .07), .025, .03, m["white"], 24, bevel=.006)


def street_sign(m):
    cylinder("Dado de anclaje", (0, 0, .04), .14, .08, m["concrete"], 32, bevel=.006)
    cylinder("Poste", (0, 0, 1.54), .030, 3.0, m["galv"], 32, bevel=.002)
    cylinder("Tapa de poste", (0, 0, 3.045), .031, .01, m["steel"], 24, bevel=.003)
    box("Chapa de señal", (0, -.045, 2.62), (.80, .012, .26), m["white"], .004)
    box("Cara azul", (0, -.0518, 2.62), (.77, .0015, .23), m["blue"], .0005)
    bpy.ops.object.text_add(location=(0, -.0535, 2.618), rotation=(math.pi / 2, 0, 0))
    label = bpy.context.object
    label.name = "Nombre de calle"
    label.data.body = "CALLE CENTRAL"
    label.data.align_x = "CENTER"
    label.data.align_y = "CENTER"
    label.data.size = .095
    label.data.extrude = .0004
    label.data.materials.append(m["white"])
    bpy.ops.object.convert(target="MESH")
    for z in (2.54, 2.70):
        cylinder("Abrazadera", (0, 0, z), .036, .03, m["galv"], 24, bevel=.002)
        box("Brazo de abrazadera", (0, -.034, z), (.05, .03, .03), m["galv"], .003)
        nut((.03, -.034, z), m["inox"], .012, "x")


def bus_shelter(m):
    # Frente abierto hacia -Y.
    for x in (-1.40, 1.40):
        for y in (-.55, .55):
            box("Columna", (x, y, 1.28), (.08, .08, 2.56), m["steel"], .004)
            box("Placa de base", (x, y, .006), (.2, .2, .012), m["galv"], .002)
            for dx in (-.07, .07):
                nut((x + dx, y + .07, .012), m["galv"], .018)
    box("Cubierta", (0, 0, 2.60), (2.95, 1.32, .06), m["steel"], .01)
    box("Canaleta", (0, .66, 2.56), (2.95, .05, .07), m["steel"], .004)
    box("Faja frontal", (0, -.67, 2.56), (2.95, .02, .16), m["white"], .004)
    box("Vidrio de cubierta", (0, 0, 2.638), (2.80, 1.18, .012), m["glass"], .002)
    box("Vidrio trasero", (0, .55, 1.40), (2.70, .012, 1.80), m["glass"], .002)
    for x in (-1.40, 1.40):
        box("Vidrio lateral", (x, 0, 1.40), (.012, 1.0, 1.80), m["glass"], .002)
    for x in (-1.30, -.45, .45, 1.30):
        for z in (.55, 2.25):
            cylinder("Fijación de vidrio", (x, .538, z), .018, .03, m["inox"], 24, (math.pi / 2, 0, 0), .003)
    for z in (.47, 2.33):
        box("Larguero trasero", (0, .57, z), (2.72, .04, .04), m["steel"], .003)
    # Banco de listones sobre ménsulas.
    for i in range(5):
        box("Listón de asiento", (0, .07 + i * .075, .47), (1.80, .065, .035), m["wood"], .004)
    for i in range(3):
        box("Listón de respaldo", (0, .47, .62 + i * .11), (1.80, .03, .085), m["wood"], .004)
    for x in (-.80, 0, .80):
        box("Ménsula", (x, .26, .44), (.04, .40, .03), m["steel"], .003)
        box("Pata de banco", (x, .30, .22), (.04, .04, .44), m["steel"], .003)
    box("Marco de recorridos", (1.15, .52, 1.55), (.36, .04, .80), m["inox"], .004)
    box("Cartel de recorridos", (1.15, .499, 1.55), (.31, .004, .73), m["white"], .001)
    for i, z in enumerate((1.80, 1.70, 1.60, 1.50, 1.40, 1.30)):
        box("Línea de recorrido", (1.10, .496, z), (.18 if i % 2 else .22, .002, .014), m["blue"], .0005)
        box("Número de línea", (1.25, .496, z), (.04, .002, .03), m["red"], .0005)


def _plant(slug, asset, part, location, rotation=0.0, scale_xy=1.0):
    """Importa una planta fotoescaneada de Poly Haven (glTF) a tamaño real y la apoya en location.

    part es el prefijo de los objetos a conservar; si hay varios (maceta, tierra y planta) se unen.
    scale_xy solo se usa para el disco de tierra, que se adapta al diámetro del balde.
    """
    path = pbr.POLYHAVEN / asset / f"{asset}_2k.gltf"
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    keep = [o for o in new if o.type == "MESH" and o.name.startswith(part) and not o.name.endswith("_ground")]
    for obj in new:
        if obj not in keep:
            bpy.data.objects.remove(obj, do_unlink=True)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for obj in keep:
        world = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = world
        obj.select_set(True)
    bpy.context.view_layer.objects.active = keep[0]
    if len(keep) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    pts = [Vector(v.co) for v in obj.data.vertices]
    center = Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2, (min(p.y for p in pts) + max(p.y for p in pts)) / 2, min(p.z for p in pts)))
    for v in obj.data.vertices:
        v.co = Vector(((v.co.x - center.x) * scale_xy, (v.co.y - center.y) * scale_xy, v.co.z - center.z))
    obj.location = location
    obj.rotation_euler[2] = rotation
    obj.data.materials.clear()
    obj.data.materials.append(pbr.get(slug))
    obj["keep_uv"] = True
    obj["fuente"] = f"Poly Haven {asset} ({part}), CC0"
    obj.name = "Planta " + part if scale_xy == 1.0 else "Tierra"
    return obj


def flower_stand(m):
    for x in (-.95, .95):
        for y in (-.48, .48):
            box("Poste de madera", (x, y, 1.15), (.08, .08, 2.30), m["wood"], .004)
    for i in range(9):
        box("Tabla del frente", (0, -.50, .10 + i * .095), (1.82, .022, .09), m["wood"], .003)
    for i in range(7):
        box("Tabla de mesada", (0, -.45 + i * .15, .95), (2.06, .145, .035), m["wood"], .003)
    box("Estante trasero", (0, .41, 1.28), (1.86, .2, .03), m["wood"], .003)
    for x in (-.8, 0, .8):
        box("Ménsula de estante", (x, .45, 1.24), (.03, .12, .06), m["steel"], .002)
    box("Toldo", (0, -.05, 2.33), (2.24, 1.30, .02), m["white"], .004)
    for i in range(6):
        box("Franja de toldo", (-.933 + i * .373, -.05, 2.345), (.186, 1.30, .004), m["red"], .001)
    box("Faldón del toldo", (0, -.70, 2.27), (2.24, .012, .12), m["red"], .002)
    box("Cartel", (0, .47, 2.06), (1.35, .04, .28), m["steel"], .004)
    box("Fondo del cartel", (0, .448, 2.06), (1.24, .004, .19), m["white"], .001)
    plants = [("planta_gazania", "flower_gazania", "flower_gazania_c"), ("planta_vinca", "periwinkle_plant", "periwinkle_plant_04"),
              ("planta_ursinia", "flower_ursinia", "flower_ursinia_c"), ("planta_gazania", "flower_gazania", "flower_gazania_d"),
              ("planta_vinca", "periwinkle_plant", "periwinkle_plant_03"), ("planta_gazania", "flower_gazania", "flower_gazania_e"),
              ("planta_ursinia", "flower_ursinia", "flower_ursinia_d"), ("planta_vinca", "periwinkle_plant", "periwinkle_plant_05")]
    index = 0
    for y in (-.20, .20):
        for x in (-.72, -.24, .24, .72):
            cylinder("Balde", (x, y, 1.088), .12, .24, m["galv"], 40, bevel=.002, top_radius=.145, open_top=True, wall=.0012)
            ring("Borde del balde", (x, y, 1.207), .146, .004, m["galv"])
            _plant("planta_suculenta", "potted_plant_04", "potted_plant_04_dirt", (x, y, 1.16), index * .7, scale_xy=1.75)
            slug, asset, part = plants[index]
            _plant(slug, asset, part, (x, y, 1.165), index * 1.3)
            index += 1
    for x in (-.66, -.22, .22, .66):
        _plant("planta_suculenta", "potted_plant_04", "potted_plant_04", (x, .41, 1.295), x * 2)



def _cell_rect(index, cover=True):
    """Rectángulo UV (u0, v0, u1, v1) de una celda del atlas de impresos (4 × 4, fila 0 arriba)."""
    col, row = index % 4, index // 4
    u0, v0 = col / 4, 1 - (row + 1) / 4
    return (u0, v0, u0 + (.75 if cover else 1) / 4, v0 + 1 / 4)


def printed(name, location, size, front, cell, mat, parent=None, rotation=(0, 0, 0)):
    """Caja de papel (revista o pila de diarios) con UV asignadas a mano sobre el atlas de impresos.

    front: eje local de la cara impresa ("-y" revista parada, "+z" pila vista desde arriba).
    La cara impresa usa la celda cell; las caras laterales, los cantos de papel (celda 14); el resto, papel liso (15).
    """
    obj = box(name, location, size, mat, bevel=0, parent=parent)
    obj.rotation_euler = rotation
    mesh = obj.data
    uv = mesh.uv_layers.active or mesh.uv_layers.new(name="UVMap")
    co = [v.co for v in mesh.vertices]
    lo = [min(c[i] for c in co) for i in range(3)]
    hi = [max(c[i] for c in co) for i in range(3)]
    norm = lambda c, i: (c[i] - lo[i]) / max(hi[i] - lo[i], 1e-6)
    axis = "xyz".index(front[1])
    sign = 1 if front[0] == "+" else -1
    for poly in mesh.polygons:
        n = poly.normal
        dominant = max(range(3), key=lambda i: abs(n[i]))
        if dominant == axis and n[axis] * sign > 0:
            u0, v0, u1, v1 = _cell_rect(cell)
            a, b = [i for i in range(3) if i != axis]
            if axis == 1:
                a, b = 0, 2          # revista parada: X a lo ancho, Z a lo alto
        elif dominant != 2 and axis == 2:
            u0, v0, u1, v1 = _cell_rect(14, cover=False)   # cantos de la pila
            a, b = (0 if dominant == 1 else 1), 2
            v1 = v0 + (v1 - v0) * .25
        else:
            u0, v0, u1, v1 = _cell_rect(15, cover=False)
            u0, v0, u1, v1 = u0 + .05, v0 + .05, u0 + .1, v0 + .1
            a, b = [i for i in range(3) if i != dominant]
        for li in poly.loop_indices:
            c = co[mesh.loops[li].vertex_index]
            uv.data[li].uv = (u0 + (u1 - u0) * norm(c, a), v0 + (v1 - v0) * norm(c, b))
    if uv.name != "UVMap":
        uv.name = "UVMap"
    obj["keep_uv"] = True
    return obj


def kiosk(m):
    box("Piso", (0, 0, .09), (2.45, 1.90, .18), m["concrete"], .006)
    box("Pared trasera", (0, .89, 1.36), (2.35, .06, 2.55), m["blue"], .004)
    for x in (-1.15, 1.15):
        box("Pared lateral", (x, 0, 1.36), (.06, 1.75, 2.55), m["blue"], .004)
        box("Cantonera", (x, -.86, 1.40), (.08, .08, 2.55), m["inox"], .004)
    for x in (-.9, -.45, 0, .45, .9):
        box("Junta de panel", (x, .858, 1.36), (.02, .006, 2.5), m["steel"], .001)
    for y in (-.45, 0, .45):
        for x in (-1.181, 1.181):
            box("Junta de panel", (x, y, 1.36), (.006, .02, 2.5), m["steel"], .001)
    box("Frente inferior", (0, -.85, .52), (2.22, .06, .80), m["blue"], .004)
    box("Mostrador", (0, -.78, .94), (2.30, .36, .04), m["wood"], .004)
    box("Persiana enrollada", (0, -.86, 2.18), (2.15, .16, .16), m["steel"], .03)
    box("Techo", (0, 0, 2.70), (2.65, 2.05, .08), m["steel"], .01)
    box("Faja frontal", (0, -.99, 2.56), (2.55, .03, .28), m["white"], .004)
    # Exhibidor: tres estantes con tope delantero y revistas paradas, inclinadas 15° contra la pared.
    paper = pbr.get("impresos")
    cell = 0
    for z in (1.08, 1.43, 1.78):
        box("Estante exhibidor", (0, .70, z), (2.0, .30, .02), m["wood"], .003)
        box("Tope del estante", (0, .56, z + .03), (2.0, .012, .04), m["wood"], .002)
        for n in range(8):
            x = -.84 + n * .24
            printed("Revista", (x, .66, z + .01 + .135), (.21, .006, .28), "-y", cell % 12, paper,
                    rotation=(-math.radians(15), 0, (n % 3 - 1) * .02))
            cell += 1
    # Pilas de diarios sobre el mostrador, con la portada hacia arriba.
    for k, x in enumerate((-.75, -.35, .45)):
        printed("Pila de diarios", (x, -.79, .96 + .03 + k * .005), (.38, .29, .06 + k * .01), "+z", 12 + k % 2, paper,
                rotation=(0, 0, (k - 1) * .04))
    box("Puerta de servicio", (1.185, .20, 1.20), (.02, .74, 2.05), m["steel"], .003)
    cylinder("Manija de servicio", (1.2, -.10, 1.05), .012, .03, m["inox"], 16, (0, math.pi / 2, 0))


def carousel(m):
    """Calesita de plaza: plataforma giratoria de 2,4 m, seis marcos de pasamanos en L invertida y bancos entre marcos."""
    cylinder("Base fija", (0, 0, .03), .32, .06, m["concrete"], 48, bevel=.006)
    cylinder("Rodamiento", (0, 0, .12), .14, .12, m["galv"], 40, bevel=.004)
    spinner = pivot("Calesita_Giratoria", (0, 0, 0))
    deck = .28
    cylinder("Plataforma", (0, 0, .24), 1.20, .08, m["blue"], 96, bevel=.006, parent=spinner)
    cylinder("Piso antideslizante", (0, 0, deck + .002), 1.16, .006, m["galv"], 96, bevel=.002, parent=spinner)
    cylinder("Columna central", (0, 0, deck + .45), .075, .90, m["steel"], 40, bevel=.003, parent=spinner)
    cylinder("Tapa central", (0, 0, deck + .92), .12, .05, m["yellow"], 40, bevel=.008, parent=spinner)
    for index in range(6):
        angle = index * math.tau / 6
        d = Vector((math.cos(angle), math.sin(angle), 0))
        z = Vector((0, 0, 1))
        # Marco: sale de la columna a 0,85 m sobre la plataforma, llega a r=1,0 y baja a la plataforma.
        tube_path("Marco de pasamanos", [tuple(d * .07 + z * (deck + .85)), tuple(d * .92 + z * (deck + .85)),
                                         tuple(d * 1.0 + z * (deck + .77)), tuple(d * 1.0 + z * (deck + .01))], .021, m["yellow"], spinner)
        cylinder("Base de marco", tuple(d * 1.0 + z * (deck + .006)), .04, .012, m["galv"], 24, bevel=.002, parent=spinner)
        for s in (-1, 1):
            nut(tuple(d * 1.0 + Vector((-d.y, d.x, 0)) * s * .028 + z * (deck + .012)), m["galv"], .012)
        # Banco entre este marco y el siguiente.
        mid = (index + .5) * math.tau / 6
        b = Vector((math.cos(mid), math.sin(mid), 0))
        # Banco de tres listones sobre bastidor de caño redondo de 32 mm.
        side = Vector((-b.y, b.x, 0))
        for k in (-1, 0, 1):
            slat = box("Listón de banco", tuple(b * (.74 + k * .085) + z * (deck + .345)), (.50, .075, .028), m["wood"], .004, spinner)
            slat.rotation_euler[2] = mid + math.pi / 2
        for t in (-1, 1):
            at = b * .74 + side * t * .20
            tube_path("Bastidor de banco", [tuple(at - b * .11 + z * deck), tuple(at - b * .11 + z * (deck + .33)),
                                            tuple(at + b * .11 + z * (deck + .33)), tuple(at + b * .11 + z * deck)], .016, m["steel"], spinner)
            for k in (-1, 1):
                cylinder("Bulón de listón", tuple(at + b * k * .085 + z * (deck + .3605)), .006, .003, m["galv"], 12, bevel=.001, parent=spinner)
    keyframes(spinner, "rotation_euler", [(1, (0, 0, 0)), (30, (0, 0, math.pi)), (60, (0, 0, math.tau))], "Calesita_Girar")


BUILDERS = {177: street_lamp, 176: street_sign, 273: bus_shelter, 297: kiosk, 298: flower_stand, 477: carousel}


def build(asset_id):
    BUILDERS[int(asset_id)](palette())
