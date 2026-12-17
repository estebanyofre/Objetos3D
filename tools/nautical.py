"""Marina modular. Metros, Z arriba, lámina de agua en Z=0."""
import math
import random

import bmesh
import bpy

import pbr
from geo import box, cylinder, keyframes, pivot, ring, rod, screw_heads, sphere, tube_path
from household import lathe
from roads import prism

TAU = math.tau
MATERIALS = {
    "mar_kayak": ("Polietileno náutico ámbar", "plastico_naranja", 4096, {}),
    "mar_canoa": ("Polietileno náutico verde", "plastico_naranja", 4096, {"tint": (.09, .29, .15)}),
    "mar_boya_verde": ("Polietileno de baliza verde", "plastico_naranja", 2048, {"tint": (.046, .26, .12)}),
    "mar_boya_roja": ("Polietileno de baliza rojo", "plastico_naranja", 2048, {"tint": (.62, .041, .028)}),
    "mar_peatonal": ("Pino tratado de marina", "madera_exterior", 4096, {}),
    "mar_botadero": ("Polietileno recuperado de pontón", "plastico_negro", 4096, {"rough_mean": .68}),
    "mar_gelcoat": ("Gelcoat marfil", "plastico_blanco_liso", 4096, {"rough_mean": .32}),
    "mar_aluminio": ("Aluminio marino cepillado", "acero_cepillado", 4096, {"metallic": 1.0}),
    "mar_tubo": ("Tejido engomado de flotador", "caucho", 4096, {
        "tint": (.19, .22, .24), "ratio_min": .84, "ratio_max": 1.16, "normal_strength": .25}),
    "mar_mojado": ("Hormigón con verdín salobre", "hormigon", 4096, {"tint": (.20, .24, .17), "rough_mean": .54}),
    "mar_roca": ("Roca gris de escollera", "roca", 4096, {"rough_mean": .88, "normal_strength": 1.1}),
    "mar_roca_humeda": ("Roca de escollera húmeda", "roca", 4096, {
        "tint": (.20, .191, .172), "rough_mean": .63, "normal_strength": 1.1}),
}


def register_materials():
    for slug, (name, base, resolution, options) in MATERIALS.items():
        pbr.LIBRARY[slug] = {**pbr.LIBRARY[base], "name": name, "res": resolution,
                             "source_resolution": f"{resolution // 1024}K", **options}


def mat(slug):
    if slug in MATERIALS:
        folder = pbr.TEXTURES / slug
        stamp = folder / "fuente-nativa"
        entry = pbr.LIBRARY[slug]
        source = repr(entry)
        if not stamp.exists() or stamp.read_text(encoding="utf-8") != source or not all(
                (folder / f"{slug}_{key}.png").exists() for key in pbr.MAPS):
            if not all(pbr._source(entry, key) for key in ("Color", "NormalGL", "Roughness")):
                raise FileNotFoundError(f"Descargá {entry['src']} a {entry['source_resolution']} para {slug}")
            pbr.process(slug)
            stamp.write_text(source, encoding="utf-8")
    return pbr.get(slug)


def mesh(name, vertices, faces, material, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(data)
    bm.free()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(material)
    for face in data.polygons:
        face.use_smooth = smooth
    return obj


def strips(name, sections, material, cap=False):
    count = len(sections[0])
    faces = [(j*count+i, j*count+(i+1)%count, (j+1)*count+(i+1)%count, (j+1)*count+i)
             for j in range(len(sections)-1) for i in range(count)]
    if cap:
        faces.extend([tuple(reversed(range(count))),
                      tuple(range((len(sections)-1)*count, len(sections)*count))])
    return mesh(name, [point for section in sections for point in section], faces, material)


def sheer(length, beam, z, rake=0, flare=.45):
    points = []
    for index in range(96):
        a = TAU * index / 96
        x = math.cos(a)
        y = math.copysign(abs(math.sin(a)) ** (1 + flare), math.sin(a))
        points.append((length*x/2, beam*y/2, z + rake*x*x))
    return points


def hull(length, beam, low, high, rake, skin, bottom=.22):
    rim = sheer(length, beam, high, rake)
    levels = [rim]
    for progress in (.9, .68, .43, .18, 0):
        width = bottom + (1-bottom) * progress ** .52
        levels.append([(x*(.85+.15*progress), y*width,
                        low+(z-low)*progress+rake*.48*(x/(length/2))**2*(1-progress))
                       for x, y, z in rim])
    inside = [[(x*.998, y*.98, z+.007) for x, y, z in row] for row in levels]
    rows = list(reversed(levels)) + inside
    shell = strips("Casco", rows, skin, cap=True)
    shell["soft"] = True
    return rim


def opening(obj, cutter):
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new("Vano real", "BOOLEAN")
    modifier.operation = "DIFFERENCE"
    modifier.object = cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def ellipsoid(name, location, radii, material, segments=32):
    obj = sphere(name, location, 1, material, segments=segments)
    for vertex in obj.data.vertices:
        for axis, radius in enumerate(radii):
            vertex.co[axis] *= radius
    return obj


def eye(name, center, axes, radii, thickness, material):
    points = []
    for index in range(49):
        a = TAU * index / 48
        point = list(center)
        point[axes[0]] += radii[0] * math.cos(a)
        point[axes[1]] += radii[1] * math.sin(a)
        points.append(tuple(point))
    return tube_path(name, points, thickness, material, vertices=10)


def hatch(x, z, length, width, circular=False):
    rubber = mat("caucho")
    hinge = pivot("BisagraEscotilla", (x-length/2, 0, z))
    if circular:
        cover = cylinder("Tapa móvil", (x, 0, z+.021), width/2, .031, rubber, parent=hinge)
        cover.scale.x = length/width
        eye("Junta de tambucho", (x, 0, z+.005), (0,1), (length/2,width/2), .011, rubber)
    else:
        box("Tapa móvil", (x, 0, z+.026), (length, width, .041), mat("mar_gelcoat"), .012, hinge)
        rod("Tirador", (x+.20, -.11, z+.057), (x+.20, .11, z+.057), .014, mat("acero_cepillado"), parent=hinge)
    keyframes(hinge, "rotation_euler", [(1, (0, 0, 0)), (30, (0, -1.38, 0)),
                                        (60, (0, 0, 0))], "Apertura")


def kayak():
    skin = mat("mar_kayak")
    rim = hull(3.81, .787, -.15, .19, .13, skin)
    cockpit = [(x-.12, y, z) for x, y, z in sheer(.94, .48, .29)]
    deck = strips("Cubierta con bañera", [rim, [(x*.95, y*.94, z+.037) for x, y, z in rim],
                                            cockpit], skin)
    deck["soft"] = True
    deck["lod_keep"] = True
    deck.modifiers.new("Espesor de cubierta", "SOLIDIFY").thickness = .007
    cutter = cylinder("Vano", (-.96, 0, .274), .132, .29, skin, vertices=64, bevel=0)
    cutter.scale.x = 1.60
    opening(deck, cutter)
    tube_path("Borde de bañera", cockpit + cockpit[:1], .012, mat("caucho"), vertices=8)
    box("Banqueta", (-.24, 0, .025), (.29, .40, .069), mat("caucho"), .024)
    box("Respaldo", (-.42, 0, .16), (.072, .36, .25), mat("plastico_negro"), .03)
    for i in range(-3, 4):
        box("Canal acolchado de respaldo", (-.382, i*.044, .164), (.019,.038,.192),
            mat("caucho"), .008)["lod_drop"] = 2
    for side in (-1, 1):
        rod("Guía de pedal", (.22, side*.21, .012), (.64, side*.16, .062), .012, mat("acero_cepillado"))
        box("Pedal", (.43, side*.165, .06), (.085, .085, .065), mat("caucho"))
    for x in (-1.60, 1.62):
        tube_path("Asa de transporte", [(x-.085, 0, .30), (x-.045, 0, .344),
                                        (x+.055, 0, .344), (x+.085, 0, .30)], .011, mat("caucho"), bend=.018)
    for x in (.63, .93, 1.22):
        half_width = .25-.10*x
        for side in (-1, 1):
            cylinder("Anclaje de elástico", (x, side*half_width, .275), .022, .018, mat("plastico_negro"))
        rod("Cabo elástico", (x, -half_width, .285), (x+.12, half_width, .287), .006, mat("caucho"))
    for side in (-1,1):
        rod("Cable de ajuste de asiento", (-.44,side*.153,.143),(-.21,side*.209,.05),.006,mat("caucho"))
        box("Hebilla de asiento", (-.29,side*.193,.082), (.052,.026,.018),mat("plastico_negro"),.005)
    box("Protector de quilla en popa", (-1.65,0,.067), (.24,.062,.022), mat("caucho"), .009)
    hatch(-.96, .264, .46, .30, True)
    pivot("BoardingPoint", (-.20, 0, .068))


def canoe():
    rim = hull(4.8, .902, -.16, .185, .195, mat("mar_canoa"), bottom=.32)
    # Move the rail inwards so the finished beam remains 0.902 m.
    rail = [(x*.995, y*.958, z) for x, y, z in rim]
    tube_path("Borda", rail+rail[:1], .018, mat("plastico_negro"), vertices=10)
    for x in (-1.12, 1.02):
        for dx in (-.115, .115):
            box("Bastidor asiento", (x+dx, 0, .128), (.037, .55, .038), mat("roble_natural"))
        for i in range(-5, 6):
            box("Cincha longitudinal", (x, i*.047, .152), (.23, .036, .004), mat("lino_grafito"), .001)
        for dx in (-.067, 0, .067):
            box("Cincha transversal", (x+dx, 0, .155), (.036, .52, .004), mat("lino_grafito"), .001)
        for dx in (-.113,.113):
            for side in (-1,1):
                rod("Tirante de asiento", (x+dx,side*.265,.125),(x+dx,side*.356,.219),
                    .012,mat("roble_natural"),vertices=10)
                cylinder("Cabeza de tornillo", (x+dx,side*.356,.226), .012,.009,mat("acero_cepillado"))
    box("Travesaño de transporte", (0, 0, .184), (.092, .87, .045), mat("roble_natural"), .018)
    for side in (-1, 1):
        box("Escuadra de travesaño", (0, side*.387, .160), (.124,.084,.012), mat("acero_cepillado"), .004)
        for y in (.366, .406):
            cylinder("Arandela embutida", (0,side*y,.207), .013,.003,mat("acero_cepillado"),20)
            cylinder("Perno hexagonal", (0,side*y,.211), .007,.006,mat("acero_grafito"),6)
    for x in (-2.05, 2.05):
        rod("Asa", (x, -.12, .334), (x, .12, .334), .017, mat("roble_natural"))
    pivot("BoardingPoint", (-1.12, 0, .164))


def rib():
    aluminum = mat("mar_aluminio")
    fabric = mat("mar_tubo")
    rim = hull(3.15, 1.37, -.28, .25, .09, aluminum, bottom=.14)
    # Collar continuo en U, unido al casco por la banda de fijación.
    route = [(-1.41, -.62, .35), (-.60, -.64, .34), (.49, -.59, .35),
             (1.02, -.43, .42), (1.45, -.17, .48), (1.49, .0, .50),
             (1.45, .17, .48), (1.02, .43, .42), (.49, .59, .35),
             (-.60, .64, .34), (-1.41, .62, .35)]
    tube_path("Collar inflable", route, .21, fabric, vertices=32, bend=.18)
    for side in (-1, 1):
        sphere("Contera de flotador", (-1.47, side*.62, .35), .21, fabric)
        cylinder("Válvula", (-.74, side*.63, .55), .033, .021, mat("plastico_negro"))
        tube_path("Defensa longitudinal", [(-1.47, side*.815, .37), (-.65, side*.827, .36),
                  (.43, side*.789, .37), (1.03, side*.612, .43)], .023, mat("caucho"), bend=.09)
        tube_path("Banda de fijación al casco", [(-1.25, side*.465, .243), (-.68, side*.585, .244),
                  (.48, side*.540, .255), (1.06, side*.358, .287), (1.46, side*.080, .326)],
                  .044, fabric, bend=.10)
        anchors = [(-1.19, side*.625, .566), (-.66, side*.635, .560),
                   (-.06, side*.615, .567), (.56, side*.565, .580)]
        for x, y, z in anchors:
            box("Base de línea de vida", (x, y, z-.020), (.097, .085, .046),
                mat("plastico_negro"), .014)
        for a, b in zip(anchors, anchors[1:]):
            mid = ((a[0]+b[0])/2, (a[1]+b[1])/2+side*.043, (a[2]+b[2])/2+.004)
            tube_path("Tramo de línea de vida", [a, mid, b], .009, mat("caucho"), bend=.085)
    floor = [(x*.77, y*.62, .12) for x, y, _ in rim]
    strips("Piso antideslizante", [[(x, y, z-.018) for x,y,z in floor], floor], mat("caucho"), cap=True)
    box("Espejo de popa", (-1.26, 0, .22), (.10, .91, .40), aluminum, .012)
    for y in (-.29, .29):
        rod("Cartabón de espejo", (-1.24, y, .34), (-.93, y, .117), .032, aluminum, 16)
    box("Consola", (.20, .07, .34), (.40, .38, .44), mat("mar_gelcoat"), .046)
    box("Zócalo de parabrisas", (.349, .07, .555), (.066, .35, .034), aluminum, .008)
    box("Parabrisas", (.330, .07, .642), (.012, .325, .178), mat("vidrio_negro"), .004).rotation_euler.y = -.21
    tube_path("Asa de consola", [(.36,-.10,.55),(.34,-.10,.76),(.34,.24,.76),(.36,.24,.55)],
              .014, aluminum, bend=.055)
    for y in (.017,.126):
        cylinder("Reloj de consola", (.002, y, .491), .026, .026, mat("plastico_negro"),
                 rotation=(0,math.pi/2,0))
        eye("Bisel de instrumento", (-.011,y,.491), (1,2), (.024,.024), .002, aluminum)
        rod("Aguja de instrumento", (-.012,y,.491), (-.012,y+.011,.504),
            .0014,mat("esmalte_rojo_liso"),8)["lod_drop"] = 2
    box("Apoyo de volante", (.023, .07, .428), (.078, .12, .10), aluminum, .017)
    rod("Columna de volante", (.039, .07, .423), (-.067, .07, .53), .022, aluminum, 18)
    eye("Volante", (-.068, .07, .53), (1,2), (.107,.107), .014, mat("caucho"))
    for angle in (TAU/12, 5*TAU/12, 9*TAU/12):
        rod("Radio de volante", (-.068, .07, .53),
            (-.068, .07+.104*math.cos(angle), .53+.104*math.sin(angle)), .009, aluminum, 10)
    cylinder("Base de asiento", (-.46, .07, .136), .109, .031, aluminum, 32)
    cylinder("Pedestal de asiento", (-.46, .07, .224), .043, .193, aluminum, 32)
    box("Soporte de asiento", (-.46, .07, .299), (.239, .24, .034), aluminum, .012)
    box("Asiento de piloto", (-.46, .07, .36), (.33, .43, .12), mat("plastico_blanco"), .039)
    for y in (-.103, .103):
        box("Garra del fueraborda", (-1.378, y, .399), (.273, .077, .089), aluminum, .016)
        rod("Perno de montaje", (-1.46, y, .34), (-1.177, y, .34), .018, aluminum, 16)
    tube_path("Manguera de combustible", [(-1.48,-.115,.51),(-1.28,-.247,.451),
              (-1.18,-.299,.182),(-.92,-.294,.143),(-.69,-.297,.168)],
              .013,mat("caucho"),vertices=10,bend=.065)["lod_drop"] = 2
    box("Depósito de combustible portátil", (-.82,-.27,.227), (.245,.248,.181),
        mat("esmalte_rojo_liso"), .032)
    cylinder("Tapa de depósito", (-.77,-.292,.326), .031,.022,mat("plastico_negro"))
    tube_path("Cabo de arrastre", [(1.44,0,.322),(1.51,0,.302),(1.496,0,.259),(1.448,0,.254)],
              .017,mat("acero_cepillado"),vertices=12,bend=.025)
    box("Carcasa del motor", (-1.54, 0, .54), (.30, .34, .32), mat("plastico_negro"), .065)
    for y in (-.171,.171):
        box("Franja de carenado", (-1.54,y,.56), (.20,.003,.024), mat("plastico_blanco"), .002)
    box("Placa anticavitación", (-1.56,0,-.17), (.235,.23,.015), aluminum, .006)
    rod("Pata del fueraborda", (-1.54, 0, .42), (-1.57, 0, -.31), .067, aluminum)
    rod("Cubo de hélice", (-1.665, 0, -.28), (-1.536, 0, -.28), .046, aluminum, 24)
    for turn in range(3):
        angle = turn * TAU/3
        blade = box("Pala de hélice", (-1.59, .085*math.cos(angle), -.28+.085*math.sin(angle)),
                    (.035, .077, .144), aluminum, .014)
        blade.rotation_euler.x = angle-math.pi/2


def sailboat():
    skin = mat("mar_gelcoat")
    metal = mat("mar_aluminio")
    rim = hull(7.29, 2.50, -.34, .61, .24, skin, bottom=.24)
    well = [(-1.84+x, y, .66) for x, y, _ in sheer(2.32, 1.21, 0, flare=-.45)]
    deck = strips("Cubierta con bañera", [rim, well, [(x, y, .27) for x, y, _ in well]], skin)
    deck["lod_keep"] = True
    deck["soft"] = True
    strips("Piso bañera", [[(x, y, .248) for x,y,_ in well], [(x, y, .27) for x,y,_ in well]],
           mat("madera_exterior"), cap=True)
    for side in (-1, 1):
        box("Banco de bañera", (-1.85, side*.44, .49), (1.67, .32, .068), mat("madera_exterior"), .032)
        for i in (-2,-1,0,1,2):
            box("Calafateado de banco", (-1.85,side*.44+i*.05,.524), (1.60,.004,.002),
                mat("caucho"), .0007)["lod_drop"] = 2
        for x in (-2.58,-1.12):
            for offset in (-.115,.115):
                cylinder("Fijación de banco", (x,side*.44+offset,.524), .009,.003,metal,16)["lod_drop"] = 2
        positions = [(x, side*y, z) for x,y,z in [(-3.12,.43,.77),(-2.25,.86,.71),
                     (-1.13,1.15,.65),(0,1.21,.65),(1.22,1.05,.67),(2.42,.70,.76),(3.32,.24,.82)]]
        for i, (x,y,z) in enumerate(positions):
            rod("Candelero", (x,y,z), (x,y,z+.51), .014, metal)["lod_drop"] = 2 if i%2 else 3
        for height in (.28, .5):
            tube_path("Guardamancebo", [(x,y,z+height) for x,y,z in positions],
                      .006, mat("acero_cepillado"), vertices=8)
    cabin = box("Sobrecabina", (.04, 0, .77), (2.00, 1.38, .29), skin, .12)
    opening(cabin, box("Vano", (-.63, 0, .90), (.54, .49, .44), skin, .034))
    cabin["lod_keep"] = True
    for side in (-1, 1):
        box("Portillo", (-.06, side*.672, .80), (1.06, .026, .12), mat("vidrio_negro"), .027)
    hatch(-.63, .925, .59, .56)
    for x, y, z in ((2.95,0,.80),(-2.89,-.55,.735),(-2.89,.55,.735),(.21,-.98,.672),(.21,.98,.672)):
        box("Pie de cornamusa", (x,y,z), (.155,.054,.021), metal, .009)
        for dx in (-.046,.046):
            cylinder("Cuello de cornamusa", (x+dx,y,z+.026), .016,.041,metal)
        rod("Cornamusa", (x-.082,y,z+.046), (x+.082,y,z+.046), .016,metal)
    for side in (-1,1):
        cylinder("Winche", (-1.11,side*.72,.727), .069,.106,metal)
        cylinder("Tope de winche", (-1.11,side*.72,.784), .079,.023,mat("plastico_negro"))
        box("Guía de escota", (-.73,side*.70,.710), (.62,.031,.036), metal)
        tube_path("Escota de foque en cubierta", [(2.77,side*.17,.814),(1.39,side*.39,.736),
                  (.55,side*.64,.721),(-.50,side*.71,.738),(-1.11,side*.72,.776)],
                  .008,mat("lona_azul"),vertices=9,bend=.042)["lod_drop"] = 2
        for x,z in ((-2.72,.82),(2.83,.85)):
            box("Luz de navegación", (x,side*.29,z), (.075,.034,.038),
                mat("led_rojo" if side > 0 else "led_verde"), .009)
    rod("Mástil", (.51, 0, .91), (.25, 0, 8.75), .059, metal)
    rod("Botavara", (.45, 0, 1.85), (-2.84, 0, 1.85), .044, metal)
    tube_path("Vela plegada", [(.31, 0, 1.94), (-.54, .02, 1.96), (-1.79, -.025, 1.96),
                              (-2.73, 0, 1.91)], .10, mat("lona_azul"), bend=.18)
    for end in ((3.28, 0, .85), (-3.25, 0, .83), (.35, .99, .72), (.35, -.99, .72)):
        rod("Jarcia fija", (.26, 0, 8.64), end, .007, mat("acero_cepillado"), vertices=8)
    rod("Caña del timón", (-2.98, 0, .80), (-2.19, 0, .83), .025, mat("roble_natural"))
    rod("Mecha de timón", (-2.98,0,.80),(-2.98,0,-.49), .036,metal,20)
    prism("Pala del timón", [(-.25,-.17),(.04,-.17),(.038,-.63),(-.19,-.57)], .074,
          skin,.012,axis="y",origin=(-2.98,0,0))
    prism("Quilla", [(-.35,-.28), (.27,-.28), (.17,-.94), (-.25,-.94)], .12,
          mat("mar_gelcoat"), .011, axis="y", origin=(.13,0,0))


def buoy(port):
    body = mat("mar_boya_verde" if port else "mar_boya_roja")
    metal = mat("acero_cepillado")
    # (radius, elevation), waterline at zero.
    lathe("Flotador rotomoldeado", [(0,-.55),(.24,-.55),(.40,-.39),(.57,-.21),
          (.625,-.04),(.625,.13),(.59,.25),(.48,.335),(0,.335)], body, segments=64)
    ring("Línea de molde", (0,0,.11), .614, .012, body)
    eye("Ojo de fondeo", (0,0,-.58), (0,2), (.091,.091), .021, metal)
    for i in range(4):
        angle = i*TAU/4
        x, y = math.cos(angle), math.sin(angle)
        rod("Puntal", (.38*x,.38*y,.30), (.16*x,.16*y,.91), .031, body)
        cylinder("Placa de fijación", (.38*x,.38*y,.33), .065, .046, body)
    cylinder("Plataforma de linterna", (0,0,.92), .19, .048, metal)
    cylinder("Pie linterna", (0,0,1.04), .102, .19, mat("plastico_negro"))
    cylinder("LinternaLente", (0,0,1.18), .086, .09, body, vertices=40)
    for z in (1.151,1.173,1.195,1.216):
        ring("Estría de lente", (0,0,z), .084, .0032, body, segments=32)["lod_drop"] = 2
    cylinder("Tapa linterna", (0,0,1.247), .101, .044, mat("plastico_negro"))
    rod("Soporte de marca", (0,0,1.25), (0,0,1.46), .023, metal)
    cylinder("Marca de tope", (0,0,1.55), .138, .23, body, top_radius=.138 if port else .008)


def pontoon():
    concrete = mat("hormigon")
    wood = mat("madera_exterior")
    metal = mat("acero_galvanizado")
    box("Casco de hormigón", (0,0,-.105), (9.95,2.40,.79), concrete, .041)
    box("Losa de cubierta", (0,0,.392), (9.95,2.40,.205), mat("hormigon_vereda"), .025)
    for side in (-1,1):
        box("Franja húmeda", (0,side*1.197,-.045), (9.85,.015,.24), mat("mar_mojado"), .007)
        for x in (-3.331,0,3.331):
            box("Defensa de pino", (x,side*1.269,.285), (3.28,.112,.145), wood, .012)
        screw_heads("Fijaciones de defensa", [(x,side*1.322,.285) for x in range(-4,5)], "y", metal, .014)
        box("Canal de servicio", (0,side*1.045,.496), (9.59,.064,.018), metal)
    for x in (-4.60,4.60):
        for side in (-1,1):
            box("Caja de unión", (x,side*.71,.497), (.31,.18,.023), metal, .016)


def gangway():
    metal = mat("mar_aluminio")
    wood = mat("mar_peatonal")
    for side in (-1,1):
        y = side*.559
        box("Larguero soldado", (0,y,-.078), (6,.05,.15), metal)
        for x in (-2.91,-1.48,0,1.48,2.91):
            rod("Montante de baranda", (x,y,-.045), (x,y,.99), .022, metal)
        for z in (.48,.98):
            rod("Pasamanos", (-2.95,y,z), (2.95,y,z), .025, metal)
        cylinder("Rodillo", (2.865,y,-.153), .072, .076, mat("caucho"), rotation=(math.pi/2,0,0))
        cylinder("Bisagra", (-2.93,y,-.067), .045, .093, mat("acero_cepillado"), rotation=(math.pi/2,0,0))
    for i in range(42):
        box("Listón ranurado", ((i-20.5)*.14,0,.015), (.135,1.20,.051), wood, .003)
    for x in (-2.95,2.95):
        box("Umbral", (x,0,.04), (.10,1.20,.013), metal)


def launch():
    plastic = mat("mar_botadero")
    rubber = mat("caucho")
    profile = [(-.745,-.32),(.745,-.32),(.745,.32),(.47,.32),(.30,.21),
               (.10,-.13),(-.10,-.13),(-.30,.21),(-.47,.32),(-.745,.32)]
    prism("Flotador con canal", profile, 4.27, plastic, .028)
    for side in (-1,1):
        for i in range(14):
            box("Banda antideslizante", ((i-6.5)*.29,side*.60,.326), (.245,.23,.014), rubber)
        for x in (-1.65,0,1.65):
            tube_path("Asidero", [(x-.14,side*.62,.32),(x-.12,side*.62,.47),
                                  (x+.12,side*.62,.47),(x+.14,side*.62,.32)],
                      .018, mat("acero_cepillado"), bend=.044)
        for x in (-1.94,1.94):
            box("Lengüeta de unión", (x,side*.72,.18), (.20,.07,.11), mat("acero_cepillado"))
    for x in (-1.57,-.81,0,.81,1.57):
        cylinder("Rodillo de quilla", (x,0,-.099), .049, .20, rubber, rotation=(math.pi/2,0,0))


def bollard():
    iron = mat("fundicion")
    box("Placa de anclaje", (0,0,.026), (.36,.32,.052), iron, .017)
    lathe("Cuerpo de noray", [(0,.04),(.112,.04),(.109,.095),(.081,.15),(.076,.24),
          (.094,.30),(.127,.34),(.123,.37),(.078,.39),(0,.39)], iron, segments=48)
    rod("Cuernos redondeados", (0,-.164,.30), (0,.164,.30), .046, iron, bevel=.012)
    screw_heads("Pernos de anclaje", [(x,y,.055) for x in (-.133,.133) for y in (-.112,.112)],
                "z", mat("acero_galvanizado"), .018)


def fender():
    orange = mat("plastico_naranja")
    ellipsoid("Defensa inflable", (0,0,.177), (.184,.184,.177), orange, segments=40)
    ring("Soldadura ecuatorial", (0,0,.177), .1825, .0015, orange)
    cylinder("Cuello reforzado", (0,0,.373), .072, .08, mat("plastico_azul"))
    eye("Ojal de cabo", (0,0,.438), (0,2), (.041,.041), .016, mat("plastico_azul"))
    cylinder("Tapón de válvula", (.051,0,.391), .018, .013, mat("plastico_negro"), rotation=(0,math.pi/2,0))


def wall(corner=False):
    # Tierra en +Y. La esquina prolonga ese mismo perfil hacia +Y.
    concrete = mat("hormigon")
    wet = mat("mar_mojado")
    profile = [(0,-1.5),(1,-1.5),(.85,.68),(.15,.68),(.06,-.60)]
    if not corner:
        prism("Cuerpo del muro", profile, 4, concrete, .015, origin=(2,0,0))
        box("Coronamiento", (2,.48,.76), (4,.97,.16), mat("hormigon_vereda"), .018)
        splash_strip(4)
        for x in (.69,1.96,3.31):
            cylinder("Anclaje de encofrado", (x,.127,.41), .017,.012, wet, rotation=(math.pi/2,0,0))
    else:
        def corner_sweep(name, cross_section, material, bevel):
            rows = []
            for index in range(9):
                a = index*math.pi/16
                rows.append([((2-u)*math.sin(a), 2-(2-u)*math.cos(a), z) for u,z in cross_section])
            obj = strips(name, rows, material, cap=True)
            if bevel:
                edge = obj.modifiers.new("Bisel de encofrado", "BEVEL")
                edge.width, edge.segments, edge.limit_method = bevel, 2, "ANGLE"
        corner_sweep("Cuerpo de esquina", profile, concrete, .015)
        corner_sweep("Coronamiento curvo", [(-.005,.68),(.965,.68),(.965,.84),(-.005,.84)],
                     mat("hormigon_vereda"), .018)
        corner_sweep("Franja húmeda curva", [(.064,-.51),(.092,-.51),(.092,-.13),(.064,-.13)], wet, 0)


def splash_strip(length):
    # Follow the sloped seaward face with an irregular mineral deposit edge.
    rng = random.Random(666)
    lower, upper = [], []
    for i in range(49):
        x = i*length/48
        wave = math.sin(i*.56)*.045 + math.sin(i*.17)*.035
        for edge, height in ((lower,-.44), (upper,-.14)):
            z = height + wave + rng.uniform(-.027,.027)
            y = .06 + .09*(z+.60)/1.28 - .0015
            edge.append((x,y,z))
    band = mesh("Franja de salpicadura", lower+upper,
                [(i,i+49,i+50,i+1) for i in range(48)], mat("mar_mojado"), False)
    band["soft"] = True
    band["lod_keep"] = True


def breakwater():
    rock = mat("mar_roca")
    damp = mat("mar_roca_humeda")
    rng = random.Random(668)
    prism("Filtro de la escollera", [(0,-1.3),(7.32,-1.3),(7.32,1.32),(5.46,1.30),(.42,-.97)],
          4, mat("grava"), .021, origin=(2,0,0))
    for row in range(8):
        for i in range(4):
            x = .41 + i*1.03 + (.18 if row % 2 else -.09) + rng.uniform(-.19,.19)
            y = .49 + row*.88 + rng.uniform(-.26,.26)
            z = -.97 + y*.43 + rng.uniform(-.26,.20)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, location=(x,y,z))
            obj = bpy.context.object
            obj.name = "Bloque irregular de escollera"
            obj.data.materials.append(damp if z < .40 or rng.random() < .18 else rock)
            dimensions = (rng.uniform(.43,.65), rng.uniform(.60,.89), rng.uniform(.40,.61))
            for vertex in obj.data.vertices:
                scale = rng.uniform(.81,1.16)
                for axis, dimension in enumerate(dimensions):
                    vertex.co[axis] *= scale*dimension
            obj.rotation_euler = (rng.uniform(-.27,.27), rng.uniform(-.25,.25), rng.uniform(-math.pi,math.pi))
            rotation = obj.rotation_euler.to_matrix()
            edges = [(rotation @ vertex.co).x for vertex in obj.data.vertices]
            obj.location.x = max(-min(edges), min(4-max(edges), x))
            edge = obj.modifiers.new("Aristas de roca erosionadas", "BEVEL")
            edge.width, edge.segments, edge.limit_method = .014, 2, "ANGLE"
            edge.angle_limit = .44


def paddle(double):
    wood = mat("roble_natural")
    shaft = mat("acero_cepillado") if double else wood
    blade_mat = mat("plastico_azul") if double else wood
    half = 1.10 if double else .76
    root = half-.33
    rod("Eje", (-root-.048 if double else -.732, 0, .032), (root+.048, 0, .032),
        .0145, shaft, vertices=24)
    for side in ((-1,1) if double else (1,)):
        blade = [(.33,.018),(.275,.053),(.13,.089),(.031,.082),(0,.038),
                 (.023,-.062 if double else -.083),(.13,-.079),(.29,-.042),(.33,-.018)]
        outline = [(side*(half-x), y, .026+.071*y) for x,y in blade]
        obj = strips("Hoja curvada", [outline, [(x,y,z+.008) for x,y,z in outline]],
                     blade_mat, cap=True)
        bevel = obj.modifiers.new("Bisel de pala", "BEVEL")
        bevel.width, bevel.segments = .003, 3
        rod("Cuello de pala", (side*(root-.032), 0, .032), (side*(root+.080), 0, .032),
            .016 if double else .017, blade_mat, vertices=24)
    if double:
        rod("Manguito central", (-.084,0,.032), (.084,0,.032), .017, mat("plastico_negro"))
        cylinder("Botón de ajuste", (.067,0,.05), .006, .007, shaft)
    else:
        ellipsoid("Empuñadura", (-.726,0,.034), (.034,.049,.022), wood)


BUILDERS = {655:kayak, 656:canoe, 657:rib, 658:sailboat, 659:lambda:buoy(True),
            660:lambda:buoy(False), 661:pontoon, 662:gangway, 663:launch, 664:bollard,
            665:fender, 666:wall, 667:lambda:wall(True), 668:breakwater,
            669:lambda:paddle(False), 670:lambda:paddle(True)}


def build(number):
    register_materials()
    BUILDERS[number]()
