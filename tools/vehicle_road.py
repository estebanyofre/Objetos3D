"""Carrocerías civiles nuevas, con estaciones independientes por referencia."""

import math

import pbr
import vehicles as v
import vehicle_aether
from geo import box, cylinder, tube_path
from vehicle_dirt import add_rocker_dirt
from vehicle_reference import _fascia, _surface, base_paint, smooth_stations


# Todas las dimensiones están en metros. Las cotas incluyen variantes entre clases,
# no se leen de las cifras generadas de la lámina. Frente -Y.
BODIES = {
    277: dict(w=1.78, radius=.318, tire=.207, axles=(-1.35, 1.35), lip=.366,
              stations=[(-2.25, .71, .329, .713), (-2.18, .799, .286, .771), (-1.90, .858, .255, .853),
                        (-1.35, .887, .245, .906), (-.65, .878, .249, .948), (.50, .879, .251, .972),
                        (1.35, .889, .257, 1.017), (1.99, .854, .298, 1.021), (2.24, .77, .363, .958)],
              cabin=([(-1.128, .737, .902), (1.68, .744, 1.0)], [(-.398, .639, 1.446), (.992, .631, 1.415)]),
              grille=[(-.367, .658), (-.47, .481), (.47, .481), (.367, .658)],
              lamp=[(.408, .701), (.53, .773), (.76, .794), (.823, .764), (.777, .688), (.503, .656)],
              tail=[(.628, .879), (.681, .967), (.752, .946), (.799, .892), (.779, .782), (.672, .797)],
              badge="HÍBRIDO", plate="AD 437 TX", door_top=.899, spokes=8),
    671: dict(w=1.82, radius=.333, tire=.219, axles=(-1.38, 1.37), lip=.382,
              stations=[(-2.34, .75, .337, .749), (-2.27, .827, .297, .81), (-2.01, .879, .266, .858),
                        (-1.38, .910, .254, .905), (-.98, .891, .251, .957), (.44, .896, .257, .968),
                        (1.37, .910, .259, .973), (2.06, .878, .295, .936), (2.30, .781, .367, .869)],
              cabin=([(-1.065, .767, .918), (1.51, .753, .947)], [(-.49, .669, 1.392), (.85, .642, 1.390)]),
              grille=[(-.526, .711), (-.429, .497), (.429, .497), (.526, .711)],
              lamp=[(.48, .737), (.63, .778), (.799, .79), (.85, .73), (.777, .682), (.552, .687)],
              tail=[(.50, .800), (.64, .894), (.79, .882), (.797, .798), (.708, .751), (.51, .755)],
              badge="AETHER", plate="AE 114 TH", door_top=.905, spokes=10),
    672: dict(w=1.84, radius=.363, tire=.232, axles=(-1.33, 1.29), lip=.447,
              stations=[(-2.23, .74, .426, .861), (-2.16, .829, .375, .938), (-1.90, .891, .342, 1.018),
                        (-1.33, .92, .317, 1.069), (-.77, .901, .314, 1.119), (.40, .91, .318, 1.12),
                        (1.29, .920, .324, 1.161), (1.96, .898, .369, 1.151), (2.22, .810, .425, 1.051)],
              cabin=([(-1.00, .784, 1.066), (2.048, .747, 1.144)], [(-.50, .692, 1.592), (1.47, .675, 1.589)]),
              grille=[(-.491, .806), (-.295, .571), (.295, .571), (.491, .806)],
              lamp=[(.437, .860), (.596, .927), (.804, .955), (.851, .91), (.77, .826), (.532, .820)],
              tail=[(.521, .937), (.69, 1.03), (.832, 1.03), (.867, .944), (.77, .895), (.522, .891)],
              badge="AETERNA", plate="AE 572 RN", door_top=1.029, spokes=7),
    673: dict(w=1.88, radius=.334, tire=.254, axles=(-1.31, 1.34), lip=.325,
              stations=[(-2.29, .75, .315, .691), (-2.22, .84, .266, .773), (-1.99, .895, .225, .817),
                        (-1.31, .932, .215, .866), (-.89, .902, .204, .905), (.35, .903, .203, .919),
                        (1.34, .94, .233, .936), (2.06, .887, .285, .906), (2.26, .793, .323, .827)],
              cabin=([(-.982, .762, .886), (1.84, .735, .904)], [(-.365, .663, 1.274), (.74, .644, 1.303)]),
              grille=[(-.478, .623), (-.336, .482), (.336, .482), (.478, .623)],
              lamp=[(.459, .656), (.603, .736), (.791, .761), (.856, .7), (.784, .638), (.536, .623)],
              tail=[(.548, .770), (.67, .862), (.804, .861), (.835, .796), (.763, .735), (.550, .729)],
              badge="VULCAN", plate="AE 739 VL", door_top=.876, spokes=9, coupe=True),
    674: dict(w=1.51, radius=.292, tire=.169, axles=(-1.01, 1.0), lip=.350,
              stations=[(-1.49, .677, .320, .943), (-1.44, .718, .286, 1.01), (-1.31, .744, .26, 1.047),
                        (-1.01, .757, .248, 1.064), (-.52, .741, .242, 1.081), (.39, .742, .247, 1.117),
                        (1.0, .758, .26, 1.119), (1.38, .732, .284, 1.107), (1.49, .683, .325, 1.051)],
              cabin=([(-1.05, .639, 1.028), (1.40, .616, 1.068)], [(-.73, .583, 1.601), (1.19, .55, 1.623)]),
              grille=[(-.351, .883), (-.335, .746), (.335, .746), (.351, .883)],
              lamp=[(.381, .755), (.398, .894), (.456, .928), (.584, .920), (.627, .869), (.609, .758)],
              tail=[(.441, .945), (.52, 1.05), (.625, 1.042), (.663, .973), (.612, .897), (.461, .900)],
              badge="CITY EV", plate="AE 402 EV", door_top=1.003, spokes=6, coupe=True),
}


def build(number):
    v.CUTTERS.clear()
    if number == 675:
        from vehicle_reference import rescue_van
        rescue_van(number)
        v.finish()
        return
    spec = BODIES[number]
    slug = base_paint(number)
    paint = pbr.get(slug)
    trim = pbr.get("plastico_negro")
    steel = pbr.get("cromo" if number == 671 else "acero_grafito")
    body = v._hull("Carrocería", smooth_stations(spec["stations"]), paint, n=4.7, count=72)
    hw, radius, tire = spec["w"]/2, spec["radius"], spec["tire"]
    axles = spec["axles"]
    arches = [cylinder("Cortador", (side*(hw+.047), y, radius), radius+.044, .62, trim,
                       56, v.AXES["+x"], bevel=0) for side in (-1, 1) for y in axles]
    v.CUTTERS.extend(arches)
    v.cut(body, v.joined_cutter(arches))
    lower, upper = spec["cabin"]
    aether = number == 671
    roof = v._car_cabin(lower, upper, slug, slug, spec["w"], streetfox=True, open_sides=aether)
    if not aether:
        y, w, z = lower[1]
        box("Bandeja tras luneta", (0, y-.18, z+.016), (w*1.92,.36,.044),
            pbr.get("lino_grafito"), bevel=.018)
        for i in range(1, 10):
            t = i/11
            line = []
            for j in range(-8, 9):
                u = j*.112
                curve = 1-u*u
                line.append(((w+(upper[1][1]-w)*t)*u,
                             y+(upper[1][0]-y)*t+curve*(.05-.021*t+.018*math.sin(math.pi*t)),
                             z+(upper[1][2]-z)*t+.018*curve))
            v._seam("Filamento térmico de luneta", line, .0008, 1)
    snap = _surface(body)
    add_rocker_dirt(snap, axles[0]+.49, axles[1]-.49, 2, .36, .37)
    low = spec["lip"]
    if aether:
        vehicle_aether.grille(snap, paint, steel)
        vehicle_aether.rear_trim(snap, steel)
    else:
        _fascia(snap, spec["grille"], -1, 1, "Parrilla principal", "plastico_negro", .011)
        _fascia(snap, ((-.42, low+.069), (-.37, low), (.37, low), (.42, low+.069)),
                -1, 1, "Toma inferior del paragolpes", "plastico_negro", .013)
        edges = []
        slat_count = 4 if number == 673 else 7
        bottom, top = min(z for _, z in spec["grille"]), max(z for _, z in spec["grille"])
        low_width, high_width = spec["grille"][2][0], spec["grille"][3][0]
        for i in range(slat_count):
            t = .14+.72*i/(slat_count-1)
            h = bottom+(top-bottom)*t
            width = (low_width+(high_width-low_width)*t)*.91
            pts = [snap((width*x, -4, h), (0, 1, 0), .018) for x in (-1, -.50, 0, .50, 1)]
            edges.append(tube_path("Lama de parrilla", pts, .004, steel, vertices=6, bend=0))
        v.merge("Lamas de parrilla", edges)["lod_drop"] = 2
    for side in (-1, 1):
        if aether:
            vehicle_aether.optics(snap, side, spec)
        else:
            lamp = spec["lamp"]
            _fascia(snap, lamp, -1, side, "Cazoleta frontal", "plastico_negro", .007)
            cx, cz = (sum(p[i] for p in lamp)/len(lamp) for i in range(2))
            lens = [(cx+(x-cx)*.87, cz+(z-cz)*.75) for x, z in lamp]
            _fascia(snap, lens, -1, side, "Reflector interior", "cromo", .014)
            for offset in (-.038, .038):
                ring = [(cx+offset+.027*math.cos(i*math.tau/16), cz+.019*math.sin(i*math.tau/16))
                        for i in range(16)]
                _fascia(snap, ring, -1, side, "Faro lenticular", "difusor_frio", .023, divisions=2)
                rim = [snap((side*x, -4, z), (0, 1, 0), .022) for x,z in ring]
                tube_path("Bisel óptico", rim+rim[:1], .0035, trim, vertices=7, bend=0)
            points = [snap((side*x, -4, z+.008), (0, 1, 0), .019) for x, z in lens[3:]+lens[:1]]
            tube_path("Faro de firma LED", points, .008, pbr.get("difusor_frio"), vertices=10, bend=.022)
            _fascia(snap, spec["tail"], 1, side, "Piloto suspendido", "led_rojo", .012)
        if aether:
            vehicle_aether.flank(side, snap, spec, paint, trim, steel)
        else:
            vent_width = min(1, hw/.92)
            _fascia(snap, ((.49*vent_width, low+.094), (.735*vent_width, low+.165),
                           (.75*vent_width, low+.073), (.55*vent_width, low+.031)),
                    -1, side, "Toma lateral", "plastico_negro", .010)
            _flank_details(side, number, spec, snap, roof, trim, steel, paint)
        for y in axles:
            center = (side*(hw-.117), y, radius)
            if aether:
                vehicle_aether.wheel(center, side, y < 0, spec)
            else:
                width = tire if y < 0 or number != 673 else tire+.019
                v.wheel("Rueda", center, radius, width, rim="acero_grafito", spokes=spec["spokes"], outer=side)
    for end in (-1, 1):
        z = (spec["lip"]+.08 if number == 671 else spec["lip"]+.12) if end < 0 else spec["lip"]+.185
        clearance = .037 if aether and end < 0 else .012
        pos = snap((0, end*4, z), (0, -end, 0), clearance)
        if aether and end < 0:
            box("Soporte de patente delantera", (0, pos.y+.017, z), (.414, .026, .141), trim, bevel=.005)
        v._plate(0, pos.y, z, spec["plate"], facing=end)
    z = max(z for _, z in spec["tail"])-.057
    y = snap((0, 4, z), (0, -1, 0), .019).y
    v.text_mesh("Nombre de serie en portón", spec["badge"], (0, y, z), .044, steel,
                rotation=(math.pi/2, 0, math.pi), depth=.0005)["lod_drop"] = 2
    box("Bajo", (0, sum(axles)/2, .219), (spec["w"]-.34, axles[1]-axles[0]+.7, .078), trim, bevel=.022)
    if number == 277:
        _taxi_details(snap, roof)
    if aether:
        vehicle_aether.cabin(body, trim, steel)
    v.finish()


def _flank_details(side, number, spec, snap, roof, trim, steel, paint):
    a, b = spec["axles"]
    front, rear = a+.48, b-.44
    top = spec["door_top"]

    def point(y, z, offset=.004):
        return snap((side*2, y, z), (-side, 0, 0), offset)

    pts = ((front, top), (front+.075, top-.24), (front+.14, .36),
           (rear-.11, .36), (rear-.045, top-.27), (rear, top))
    gap = []
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        gap.extend(point(y0+(y1-y0)*i/10, z0+(z1-z0)*i/10) for i in range(10))
    gap.append(point(*pts[-1]))
    v._seam("Perímetro de puertas", gap, .0027)
    if not spec.get("coupe"):
        middle = front+(rear-front)*.48
        v._seam("Junta de puertas laterales", [point(middle, .36+(top-.36)*i/12) for i in range(13)], .0027)
        box("Tirador delantero", point(middle-.135, top-.057, .009), (.024, .125, .026), steel, bevel=.008)
    box("Tirador de carrocería", point(rear-.135, top-.057, .009), (.024, .125, .026), steel, bevel=.008)
    v._mirror(side*spec["w"]*.41, spec["cabin"][0][0][0]+.102, top+.095, side, paint)
    if number == 672:
        on_roof = _surface(roof)
        z0 = on_roof((side*.48, -.22, 3), (0, 0, -1), .025).z
        z1 = on_roof((side*.48, 1.25, 3), (0, 0, -1), .025).z
        tube_path("Riel de techo", [(side*.48, -.37, z0), (side*.48, -.23, z0+.045),
                  (side*.48, 1.18, z1+.045), (side*.48, 1.33, z1)], .022, steel, vertices=16, bend=.075)
        points = [point(front+(rear-front)*i/20, .389, .013) for i in range(21)]
        tube_path("Protección baja de crossover", points, .026, trim, vertices=10, bend=.02)


def _taxi_details(snap, roof):
    on_roof = _surface(roof)
    z = on_roof((0, .075, 3), (0, 0, -1), 0).z
    box("Base de cartel de taxi", (0, .075, z+.015), (.54, .22, .039), pbr.get("plastico_negro"), bevel=.014)
    box("Cartel de taxi", (0, .075, z+.117), (.51, .174, .17), pbr.get("difusor"), bevel=.026)
    for side in (-1, 1):
        v.text_mesh("TAXI teatina", "TAXI", (0, .075+side*.092, z+.11), .082, pbr.get("plastico_negro"),
                    rotation=(math.pi/2, 0, 0 if side < 0 else math.pi), depth=.0006)
        point = snap((side*2, -.04, .729), (-side, 0, 0), .015)
        v._label("TAXI   ·   MÓVIL 437", *point, .071, "plastico_negro", side, depth=.0006)
