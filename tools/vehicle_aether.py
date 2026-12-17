"""Piezas móviles y ópticas del sedán Aether (metros, frente hacia -Y)."""

import math

import bpy
from mathutils import Vector

import pbr
import vehicles as v
from geo import box, cylinder, pivot, rod, tube_path
from household import cut
from vehicle_reference import _fascia, _projected_panel, compact_mirror, side_window


DOOR_START, DOOR_SPLIT, DOOR_END = -1.02, .135, 1.08
SILL = .385


def _aperture_edge(y, z):
    taper = max(0, (.67-z)/(.67-SILL))
    if y < DOOR_START+.04:
        return y + .152*taper
    if y > DOOR_END-.04:
        return y - .158*taper
    return y


def _attach(parts, parent):
    for part in parts:
        part.parent = parent
        part.matrix_parent_inverse = parent.matrix_world.inverted()


def _door_panel(name, snap, side, start, end, material, clearance, inset=0):
    outline = [Vector((0, _aperture_edge(y, z), z)) for y, z in (
        (start+inset, SILL+.005+inset), (end-inset, SILL+.005+inset),
        (end-inset, .67), (end-inset, .930-inset), (start+inset, .912-inset), (start+inset, .67),
    )]
    if side < 0:
        outline.reverse()
    return _projected_panel(name, material, outline,
                            lambda p: snap((2*side, p.y, p.z), (-side, 0, 0), clearance), .006, 20)


def flank(side, snap, spec, paint, trim, steel):
    lower, upper = spec["cabin"]
    side_name = "Left" if side < 0 else "Right"

    def at(t, top):
        a, b = upper if top else lower
        crown = math.sin(t*math.pi)
        return Vector((side*(a[1]+t*(b[1]-a[1])+.029*crown),
                       a[0]+t*(b[0]-a[0]), a[2]+t*(b[2]-a[2])+.026*crown))

    for axle, start, end, glass_start, glass_end in (
        ("Front", DOOR_START, DOOR_SPLIT-.004, .022, .468),
        ("Rear", DOOR_SPLIT+.004, DOOR_END, .512, .833),
    ):
        name = axle + side_name
        hinge_point = snap((side*2, start+.007, .65), (-side, 0, 0), -.015)
        hinge = pivot("AetherDoor" + name, hinge_point)
        previous = set(bpy.context.scene.objects)
        skin = _door_panel("AetherDoorSkin" + name, snap, side, start+.006, end-.006, paint, .003)
        skin.modifiers[0].thickness = .022
        liner = _door_panel("Panel interior de puerta", snap, side, start, end, trim, -.031, .018)
        liner.modifiers[0].thickness = .030
        side_window(at, glass_start, glass_end, side, pbr.get("vidrio_control_solar"))
        border = [at(glass_start, False), at(glass_end, False), at(glass_end, True), at(glass_start, True)]
        tube_path("Marco estampado de puerta", border + border[:1], .010, paint, vertices=10, bend=.016)
        rail = [at(glass_start+(glass_end-glass_start)*i/16, False) for i in range(17)]
        tube_path("Burlete inferior del cristal", rail, .014, trim, vertices=10, bend=0)
        tube_path("Moldura de cintura", [p+Vector((side*.014,0,-.003)) for p in rail],
                  .004, steel, vertices=8, bend=0)
        belt = [snap((side*2, start+.025+(end-start-.05)*i/12, .871), (-side, 0, 0), .005)
                for i in range(13)]
        tube_path("Resalte de cintura", belt, .005, paint, vertices=8, bend=0)
        position = snap((side*2, end-.13, .839), (-side, 0, 0), .008)
        box("Manija exterior", position, (.025, .131, .027), paint, bevel=.009)
        box("Apoyabrazos interior", (side*.818, (start+end)/2, .683), (.08, .50, .071), trim, bevel=.024)
        box("Manija interior", (side*.81, start+.23, .785), (.031, .112, .026), steel, bevel=.008)
        cylinder("Altavoz de puerta", (side*.826, start+.20, .515), .068, .021, trim, 28, v.AXES["+x"])
        for z in (.53, .79):
            cylinder("Bisagra de puerta", (hinge_point.x-side*.031, _aperture_edge(start, z)+.029, z),
                     .012, .049, steel, 16)["lod_drop"] = 2
        if axle == "Front":
            compact_mirror(side, paint)
        trim_parts = [obj for obj in bpy.context.scene.objects if obj not in previous]
        _attach(trim_parts, hinge)

    for t, bottom in ((.015, .89), (.49, SILL), (.86, .90)):
        lower_point = at(t, False)
        lower_point.z = bottom
        rod("Montante fijo", lower_point, at(t, True), .031, paint, 16)
    side_window(at, .848, 1, side, pbr.get("vidrio_control_solar"))


def cabin(body, trim, steel):
    outline = [(_aperture_edge(y, z), z) for y, z in (
        (DOOR_START, SILL), (DOOR_END, SILL), (DOOR_END, .67), (DOOR_END, 1.65),
        (DOOR_START, 1.65), (DOOR_START, .67),
    )]
    vertices = [(x, y, z) for x in (-1.15, 1.15) for y, z in outline]
    count = len(outline)
    faces = [tuple(reversed(range(count))), tuple(range(count, 2*count))]
    for i in range(count):
        following = (i+1) % count
        faces.append((i, following, following+count, i+count))
    mesh = bpy.data.meshes.new("Vano de cabina")
    mesh.from_pydata(vertices, [], faces)
    opening = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(opening)
    cut(body, v.cutter(opening))
    cloth = pbr.get("lino_grafito")
    box("Piso alfombrado", (0, .018, .414), (1.52, 2.03, .066), cloth, bevel=.025)
    for side in (-1, 1):
        box("Umbral de puerta", (side*.797, .021, .411), (.17, 2.07, .062), trim, bevel=.018)
        box("Moldura de umbral", (side*.819, .021, .446), (.058, 1.82, .014), steel, bevel=.004)
    box("Tablero de instrumentos", (0, -.884, .832), (1.50, .335, .205), trim, bevel=.055)
    box("Moldura del tablero", (0, -.711, .87), (1.37, .025, .030), steel, bevel=.008)
    box("Consola central", (0, -.35, .52), (.26, .91, .19), trim, bevel=.030)
    box("Pantalla central", (0, -.725, .917), (.29, .033, .148), trim, bevel=.011)
    box("Selector de marchas", (0, -.544, .656), (.065, .09, .11), steel, bevel=.016)
    box("Banqueta trasera", (0, .738, .512), (1.40, .48, .151), cloth, bevel=.051)
    back = box("Respaldo trasero", (0, .987, .727), (1.40, .155, .525), cloth, bevel=.044)
    back.rotation_euler.x = -.16
    for x in (-.47, 0, .47):
        box("Apoyacabezas trasero", (x, .991, 1.007), (.19, .11, .14), cloth, bevel=.032)
    for x in (-.399, .399):
        box("Banqueta delantera", (x, -.363, .533), (.48, .48, .15), cloth, bevel=.051)
        for side in (-1, 1):
            box("Refuerzo lateral de butaca", (x+side*.186, -.353, .596), (.085, .43, .115), cloth, bevel=.028)
        back = box("Respaldo delantero", (x, -.160, .783), (.45, .13, .54), cloth, bevel=.046)
        back.rotation_euler.x = -.15
        box("Apoyacabezas delantero", (x, -.11, 1.097), (.23, .13, .155), cloth, bevel=.036)
    steering = (-.41, -.662, .864)
    v.torus("Volante", steering, .150, .017, trim, "+y", 40, 10)
    box("Centro del volante", steering, (.155, .041, .095), trim, bevel=.024)
    for x in (-.51, -.31):
        box("Radio del volante", (x, -.661, .858), (.09, .026, .028), steel, bevel=.008)


def wheel(center, side, front, spec):
    suffix = ("Front" if front else "Rear") + ("Left" if side < 0 else "Right")
    steer = pivot("AetherSteer" + suffix, center) if front else None
    roll = pivot("AetherWheel" + suffix, center, parent=steer)
    v.wheel("Rueda " + suffix, center, spec["radius"], spec["tire"], spokes=spec["spokes"], outer=side, parent=roll)
    x, y, z = center
    caliper = box("Pinza de freno " + suffix, (x-side*.020, y+.105, z+.060),
                  (.070, .087, .108), pbr.get("acero_grafito"), bevel=.015, parent=steer)
    caliper.rotation_euler.x = -.28


def grille(snap, paint, steel):
    contour = ((-.407,.708), (-.521,.642), (-.468,.453), (-.416,.429),
               (.416,.429), (.468,.453), (.521,.642), (.407,.708))
    points = _fascia(snap, contour, -1, 1, "Fondo de parrilla", "plastico_negro", .009)
    tube_path("Cerco pulido de parrilla", points + points[:1], .008, steel, vertices=10, bend=0)
    for row in range(8):
        h = .460 + row*.031
        width = .455 + .048 * math.sin(math.pi*(row + .6)/9)
        samples = [snap((width*i/6, -4, h), (0, 1, 0), .013) for i in range(-6, 7)]
        tube_path("Lama satinada de parrilla", samples, .0042, steel, vertices=8, bend=0)
    graphite = pbr.get("acero_grafito")
    for side in (-1, 1):
        intake = ((.548,.445), (.712,.502), (.779,.474), (.754,.382), (.578,.380))
        rim = _fascia(snap, intake, -1, side, "Fondo de toma lateral", "plastico_negro", .009)
        tube_path("Bisel pintado de toma", rim + rim[:1], .0055, paint, vertices=8, bend=0)
        for row, h in enumerate((.404, .426, .448, .470)):
            a, b = .583+.026*row, .736-.004*row
            points = [snap((side*(a+(b-a)*i/6), -4, h), (0, 1, 0), .014) for i in range(7)]
            tube_path("Lama de toma lateral", points, .003, graphite, vertices=8, bend=0)


def rear_trim(snap, steel):
    outline = ((-.317,.683), (.317,.683), (.290,.548), (-.290,.548))
    _fascia(snap, outline, 1, 1, "Moldura del nicho de patente", "plastico_negro", .007)
    deck = [snap((.476*i/15, 4, .768), (0, -1, 0), .002) for i in range(-15, 16)]
    tube_path("Junta transversal del baúl", deck, .0028, pbr.get("plastico_negro"), vertices=8, bend=0)
    edge = [snap((.338*i/12, 4, .696), (0, -1, 0), .014) for i in range(-12, 13)]
    tube_path("Moldura satinada del baúl", edge, .004, steel, vertices=9, bend=0)


def optics(snap, side, spec):
    suffix = "Left" if side < 0 else "Right"
    front = spec["lamp"]
    perimeter = _fascia(snap, front, -1, side, "Cazoleta del faro", "plastico_negro", .012, .014, 16)
    tube_path("Junta estanca del faro", perimeter+perimeter[:1], .0045,
              pbr.get("caucho"), vertices=8, bend=0)
    _fascia(snap, ((.517,.734), (.640,.770), (.797,.781), (.818,.753), (.755,.697), (.562,.702)),
            -1, side, "Reflector del faro", "acero_grafito", .018, divisions=14)
    _fascia(snap, ((.527,.724), (.614,.754), (.697,.763), (.680,.733), (.607,.714), (.557,.706)),
            -1, side, "AetherHead" + suffix, "difusor_frio", .025, divisions=12)
    for x,z in ((.601,.734), (.665,.748)):
        rim = [snap((side*(x+.022*math.cos(i*math.tau/20)), -4, z+.015*math.sin(i*math.tau/20)),
                    (0,1,0), .028) for i in range(20)]
        tube_path("Anillo del proyector", rim+rim[:1], .003, pbr.get("cromo"), vertices=7, bend=0)
    _fascia(snap, ((.723,.743), (.795,.766), (.809,.746), (.767,.715), (.729,.710)),
            -1, side, "AetherTurnFront" + suffix, "led_ambar", .021)

    hood_line = [(side*.29, -2.30), (side*.35, -2.09), (side*.43, -1.68), (side*.55, -1.20)]
    contour = [snap((x0+(x1-x0)*i/8, y0+(y1-y0)*i/8, 2), (0, 0, -1), .002)
               for (x0, y0), (x1, y1) in zip(hood_line, hood_line[1:]) for i in range(8)]
    tube_path("Junta lateral de capó", contour, .0014, pbr.get("acero_grafito"), vertices=7, bend=.007)
    lower_trim = ((.54,.427), (.74,.447), (.75,.410), (.55,.392))
    _fascia(snap, lower_trim, 1, side, "Difusor del paragolpes trasero", "plastico_negro", .010)
    _fascia(snap, ((.595,.421), (.719,.435), (.712,.414), (.593,.402)),
            1, side, "Embellecedor de escape", "cromo", .014)

    _fascia(snap, spec["tail"], 1, side, "Cazoleta trasera", "plastico_negro", .007)
    for channel, outline, material in (
        ("Tail", ((.514,.815), (.642,.880), (.774,.870), (.783,.846), (.649,.849), (.520,.793)), "led_rojo"),
        ("Brake", ((.559,.805), (.651,.838), (.780,.833), (.782,.806), (.643,.806), (.560,.787)), "led_rojo"),
        ("TurnRear", ((.636,.797), (.782,.797), (.752,.775), (.636,.774)), "led_ambar"),
        ("Reverse", ((.519,.782), (.624,.784), (.624,.763), (.519,.765)), "led_blanco"),
    ):
        _fascia(snap, outline, 1, side, "Aether" + channel + suffix, material, .022)
