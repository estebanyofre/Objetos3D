"""Lote PR-J (vehículos). Paso 36: bicicletas, motos, autos, utilitarios, camiones, colectivos, máquinas viales,
ferrocarril y tranvía (33 IDs, incluye el food truck 299).

Metros, Z arriba, frente hacia −Y, ruedas apoyadas en z = 0. Carrocerías genéricas modeladas por estaciones
(secciones superelípticas a lo largo del largo), sin marcas, logos ni diseños de fabricantes reales.
Patentes y leyendas inventadas.
"""
import math

import bpy
from mathutils import Vector, Matrix

import pbr
from geo import box, cylinder, rod, tube_path, pivot, keyframes
from household import AXES, CUTTERS, lathe, loft, cutter_box, cutter, cut, merge, finish, handle_bar
from furniture import text_mesh
from neighborhood import extrude_y, torus, joined_cutter

M = pbr.get

DESCRIPTIONS = {
    222: "Bicicleta infantil rodado 16 con cuadro pintado, rueditas, guardabarros, canasto, asiento y pedales.",
    223: "Monopatín infantil de aluminio con plataforma, manubrio en T, puños, ruedas de poliuretano y freno trasero.",
    224: "Triciclo infantil con cuadro, rueda delantera con pedales, dos ruedas traseras, asiento y canasto.",
    225: "Motocicleta de calle de 150 cc estacionada sobre el pie lateral, con tanque, motor, escape, horquilla y espejos.",
    226: "Streetfox S5, compacto de cinco puertas con faros envolventes, cristales curvos y llantas multirradio.",
    227: "Pickup rústica de doble cabina con defensa tubular, cabrestante, portaequipajes y caja abierta con piso nervado y baúl de herramientas.",
    228: "Remolque de carga liviano de un eje con caja de chapa, guardabarros, lanza, enganche, rueda de apoyo y luces.",
    275: "Autobús urbano de 12 m de piso bajo con puertas dobles, ventanillas, cartel de destino, espejos y patente.",
    276: "Colectivo articulado de 18 m con dos módulos, fuelle de articulación, tres puertas y cartel de destino.",
    277: "Taxi híbrido urbano de cinco puertas con perfil aerodinámico y letrero luminoso de techo.",
    278: "Patrullero sedán genérico blanco y azul con barra de luces, leyenda POLICÍA y número de móvil.",
    279: "Autobomba urbana con cabina doble, cajoneras, panel de bomba, escalera de techo, mangueras y balizas.",
    280: "Ambulancia en furgón alto con franjas, balizas, leyenda AMBULANCIA y puertas traseras.",
    281: "Camión recolector de basura con caja compactadora, tolva trasera, estribos y balizas.",
    282: "Camión repartidor con furgón térmico, cortina trasera, cabina y leyenda genérica.",
    283: "Camión cisterna con tanque de 3 ejes, válvulas, escalera, pasarela y rombos de seguridad.",
    284: "Grúa móvil sobre camión de tres ejes con pluma telescópica, cabina de grúa y estabilizadores desplegados.",
    285: "Excavadora sobre orugas de 20 t con superestructura, cabina, pluma, brazo, balde y contrapeso.",
    286: "Retroexcavadora con pala cargadora delantera, brazo retro trasero, cabina ROPS y estabilizadores.",
    287: "Camión hormigonera con trompo de 8 m³, canaleta, escalera, tanque de agua y tres ejes.",
    288: "Apisonadora vibratoria con rodillo delantero, ruedas traseras, cabina ROPS y baliza.",
    299: "Food truck sobre chasis de furgón, con vano de atención abierto, tapa elevable, mostrador y cocina de acero.",
    313: "Vagón de pasajeros de 20 m con ventanillas, puertas, fuelles de intercomunicación y bogies.",
    314: "Locomotora diésel de 18 m con cabina, capó, ventilaciones, barandas, bogies de tres ejes y faros.",
    371: "Patinete eléctrico compartido con plataforma, manubrio con display, ruedas de 10″, batería y código.",
    372: "Motocicleta de delivery de 110 cc con caja térmica trasera, parabrisas y pie lateral.",
    373: "Furgoneta de reparto urbano con techo alto, puerta corrediza, puertas traseras y leyenda genérica.",
    374: "Bicicleta de carga de dos ruedas con caja delantera de madera, pie doble y asistencia eléctrica.",
    375: "Triciclo de reparto con caja trasera cerrada, cuadro reforzado y asiento.",
    376: "Motocicleta policial con baliza, sirena, maletas laterales, parabrisas y leyenda POLICÍA.",
    377: "Camión de bomberos con escalera mecánica giratoria sobre torreta, estabilizadores y cajoneras.",
    378: "Autobús turístico de dos pisos con piso superior descubierto, barandas y escalera.",
    379: "Tranvía de piso bajo de dos módulos, pantógrafo, puertas dobles y cartel de destino.",
}


# --------------------------------------------------------------------------- piezas comunes

def _hull(name, stations, mat, n=4.0, count=48):
    """Carrocería por estaciones a lo largo de Y: [(y, semiancho, z inferior, z superior)], de adelante (−Y) hacia atrás."""
    stations = sorted(stations)
    secs = [(0, -(zb + zt) / 2, y, hw, (zt - zb) / 2, n) for y, hw, zb, zt in stations]
    obj = loft(name, secs, mat, count=count)
    obj.rotation_euler.x = -math.pi / 2
    return obj


def _tread(c, r, w, rows=3):
    """Tacos con hombros biselados, escalonados entre las ranuras de drenaje."""
    x, y, z = c
    vertices, faces = [], []
    count = max(28, min(64, round(math.tau * r / .041)))
    pitch = math.tau / count
    for index in range(count):
        for row in range(rows):
            a = w * (-.38 + .76 * row / rows)
            b = a + w * .76 / rows
            phase = (index + .33 * (row % 2)) * pitch
            start = len(vertices)
            for scale, radius in ((1, r - .008), (.87, r)):
                for axial, angular in ((-.5, -.39), (.5, -.28), (.5, .49), (-.5, .38)):
                    t = phase + angular * scale * pitch
                    vertices.append((x + (a+b)/2 + axial*(b-a)*scale,
                                     y + radius*math.cos(t), z + radius*math.sin(t)))
            faces.append(tuple(start+k for k in (4, 5, 6, 7)))
            for k in range(4):
                nxt = (k+1) % 4
                faces.append((start+k, start+nxt, start+nxt+4, start+k+4))
    mesh = bpy.data.meshes.new("Banda de rodadura")
    mesh.from_pydata(vertices, [], [tuple(reversed(face)) for face in faces])
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(M("caucho"))
    obj["lod_drop"] = 1
    return obj


def wheel(name, c, r, w, rim="acero_cepillado", spokes=5, hub=.6, outer=1, parent=None):
    """Rueda con cubierta, llanta y rayos, eje X. outer = ±1 indica el lado visible de la llanta."""
    x, y, z = c
    rr = r * hub
    tread = min(.006, r*.016)
    prof = [(rr, -.43*w), (.79*r, -.51*w), (.9*r, -.49*w), (.965*r, -.42*w),
            (r-tread, -.29*w), (r-tread, .29*w), (.965*r, .42*w),
            (.9*r, .49*w), (.79*r, .51*w), (rr, .43*w)]
    parts = [lathe(name, prof, M("caucho"), c, "+x", 64, closed=True)]
    tread_mesh = _tread(c, r, w)
    parts.append(lathe("Aro con garganta", [(rr*.88, -.44*w), (rr*1.024, -.44*w),
                      (rr*1.024, .44*w), (rr*.88, .44*w), (rr*.91, .29*w),
                      (rr*.91, -.29*w)], M(rim), c, "+x", 48, closed=True))
    axis = "+x" if outer > 0 else "-x"
    parts.append(lathe("Disco de freno", [(0, 0), (rr*.79, 0), (rr*.79, .009), (0, .009)],
                       M("acero_grafito"), (x-outer*w*.13, y, z), axis, 40))
    parts.append(lathe("Maza", [(0, 0), (r*.24, 0), (r*.20, .06*w), (0, .075*w)],
                      M(rim), (x + outer*w*.36, y, z), axis, 24))
    fasteners = []
    for k in range(spokes):
        t = k * math.tau / spokes
        p = (x + outer*w*.34, y + rr*.57*math.cos(t), z + rr*.57*math.sin(t))
        if r < .41 and spokes >= 5:
            # Brazos bifurcados con garganta oscura y caras mecanizadas.
            for branch in (-1, 1):
                end = t + branch * math.pi / (spokes * 2.4)
                root = (x+outer*w*.36, y+rr*.29*math.cos(t), z+rr*.29*math.sin(t))
                tip = (x+outer*w*.39, y+rr*.94*math.cos(end), z+rr*.94*math.sin(end))
                parts.append(rod("Brazo de aleación", root, tip, r*.038, M(rim), 7))
        else:
            b = box("Rayo de llanta", p, (w*.10, rr*.83, r*.13), M(rim), bevel=min(.006, r*.012))
            b.rotation_euler.x = t
            parts.append(b)
    for k in range(5 if r < .41 else 8):
        t = k * math.tau / (5 if r < .41 else 8)
        fasteners.append(cylinder("Tuerca", (x+outer*(w*.435+r*.015), y+r*.158*math.cos(t), z+r*.158*math.sin(t)),
                                  r*.029, r*.037, M("acero_grafito"), 6, AXES["+x"], bevel=.0007))
    parts.append(lathe("Tapacubo", [(0,0), (.115*r,0), (.102*r,.015*r), (0,.015*r)],
                       M("acero_grafito"), (x+outer*w*.435,y,z), axis, 24))
    parts.append(torus("Labio torneado", (x+outer*w*.439,y,z), rr*.974, r*.012,
                       M("acero_cepillado"), "+x", 56, 6))
    for band in (.76, .91):
        fasteners.append(torus("Nervio del flanco", (x+outer*w*(.505 if band < .8 else .481),y,z),
                               r*band, r*.005, M("caucho"), "+x", 52, 5))
    nuts = merge("Tuercas de rueda", fasteners)
    nuts["lod_drop"] = 2
    wheel_mesh = merge(name, parts)
    if parent is not None:
        for mesh in (wheel_mesh, tread_mesh, nuts):
            mesh.parent = parent
            mesh.matrix_parent_inverse = parent.matrix_world.inverted()
    return wheel_mesh


def spoke_wheel(name, c, r, w=.035, rim="cromo", n=24):
    """Rueda de bicicleta o moto: cubierta, aro y rayos, eje X."""
    x, y, z = c
    depth = min(w*.56, r*.14)
    profile = [(r-depth, -.36*w), (r-depth*.55, -.50*w), (r-depth*.14, -.37*w),
               (r, -.19*w), (r, .19*w), (r-depth*.14, .37*w),
               (r-depth*.55, .50*w), (r-depth, .36*w)]
    parts = [lathe(name, profile, M("caucho"), c, "+x", 64, closed=True),
             torus("Aro", c, r-depth, w*.22, M(rim), "+x", 56, 8),
             lathe("Maza", [(0, -w), (w * .7, -w), (w * .7, w), (0, w)], M(rim), c, "+x", 16)]
    if w >= .04:
        _tread(c, r+.001, w*.87, rows=2)
    for k in range(n):
        t = k * math.tau / n
        side = w * .8 * (1 if k % 2 else -1)
        hub_angle = t + (.36 if k % 4 < 2 else -.36)
        a = (x+side, y+w*.48*math.cos(hub_angle), z+w*.48*math.sin(hub_angle))
        b = (x, y+(r-depth)*math.cos(t), z+(r-depth)*math.sin(t))
        parts.append(rod("Rayo", a, b, .0015 if n > 8 else .006, M(rim), 5))
    for side in (-1, 1):
        parts.append(cylinder("Tuerca de eje", (x+side*w,y,z), w*.31, w*.29,
                              M("acero_cepillado"), 6, AXES["+x"], bevel=.0008))
        parts.append(torus("Pista de frenado", (x+side*w*.14,y,z), r-depth, w*.105,
                           M("acero_cepillado"), "+x", 48, 6))
    return merge(name, parts)


def _plate(x, y, z, text, facing=-1, w=.40, h=.13):
    rot = (math.pi / 2, 0, 0 if facing < 0 else math.pi)
    parts = [box("Patente", (x, y, z), (w, .006, h), M("esmalte_blanco"), bevel=.004),
             box("Franja de patente", (x, y + facing * .0032, z + h * .38), (w, .001, h * .22), M("esmalte_azul"), bevel=0),
             text_mesh("Número", text, (x, y + facing * .0035, z - .01), h * .38, M("pintura_antracita"), rotation=rot, depth=.0008)]
    return merge("Patente", parts)


def _label(text, x, y, z, size, mat, side, depth=.002):
    """Leyenda sobre un lateral: side = −1 (lado −X) o +1 (lado +X); se lee desde afuera."""
    return text_mesh("Leyenda", text, (x, y, z), size, M(mat), rotation=(math.pi / 2, 0, side * math.pi / 2), depth=depth)


def _mirror(x, y, z, side, mat):
    parts = [rod("Brazo de espejo", (x, y, z), (x + side * .12, y + .02, z + .04), .012, M("plastico_negro"), 8),
             box("Espejo", (x + side * .17, y + .02, z + .06), (.10, .05, .09), mat, bevel=.015)]
    return merge("Espejo", parts)


def _lightbar(cx, cy, z, w, colors=("led_azul", "led_rojo")):
    parts = [box("Barra de luces", (cx, cy, z), (w, .28, .10), M("pintura_antracita"), bevel=.02)]
    for k in range(4):
        parts.append(box("Luz", (cx - w * .375 + k * w * .25, cy, z + .01), (w * .22, .26, .08), M(colors[k % 2 if k < 2 else 1 - k % 2]), bevel=.015))
    return merge("Barra de luces", parts)


def _panel(name, points, mat, thickness=.004):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], [tuple(range(len(points)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(mat)
    solid = obj.modifiers.new("Espesor real", "SOLIDIFY")
    solid.thickness = thickness
    solid.offset = 0
    return obj


def _seam(name, points, radius=.003, keep=2):
    obj = tube_path(name, points, radius, M("plastico_negro"), vertices=6, bend=0)
    obj["lod_drop"] = keep
    return obj


def _front_grille(y, z, width, height, rows, front=-1):
    box("Marco de parrilla", (0, y, z), (width, .04, height), M("plastico_negro"), bevel=.018)
    slats = []
    for k in range(rows):
        zz = z + height*.78*((k+.5)/rows-.5)
        slats.append(box("Lama", (0, y+front*.024, zz), (width*.91, .015, height*.05),
                         M("acero_grafito"), bevel=.003))
    merge("Lamas de parrilla", slats)["lod_drop"] = 2


def _wipers(x, y, z, width, rise=.065, slope=.32):
    parts = []
    for side in (-1, 1):
        root = (x+side*width*.23, y, z)
        blade = (root[0]+width*.16, y+rise*slope, z+rise)
        parts.append(rod("Brazo de limpiaparabrisas", root, blade, .006, M("acero_grafito"), 8))
        parts.append(rod("Escobilla", (blade[0]-width*.095, blade[1]-.013*slope, blade[2]-.013),
                         (blade[0]+width*.15, blade[1]+.023*slope, blade[2]+.023),
                         .007, M("caucho"), 8))
    merge("Limpiaparabrisas", parts)["lod_drop"] = 2


def _car_window(name, lower, upper, end, material):
    def edge(r, u, crown):
        return Vector((r[1]*u,r[0]+end*crown*(1-u*u),r[2]+.018*(1-u*u)))

    vertices, faces = [], []
    for j in range(5):
        v = j/4
        for i in range(17):
            u = (i-8)/8
            bottom = edge(lower,u,.050)
            top = edge(upper,u,.029)
            p = bottom.lerp(top,v)
            p.y += end*.018*(1-u*u)*math.sin(math.pi*v)
            vertices.append(p)
    for j in range(4):
        for i in range(16):
            k = j*17+i
            face = (k,k+1,k+18,k+17)
            faces.append(face if end < 0 else face[::-1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    solid = obj.modifiers.new("Espesor laminado","SOLIDIFY")
    solid.thickness = .005
    obj["soft"] = True
    outline = vertices[:17]+[vertices[i] for i in (33,50,67)]+vertices[68:85][::-1]
    outline += [vertices[i] for i in (51,34,17,0)]
    _seam("Burlete de " + name.lower(), outline,.014,3)


def _car_cabin(lower, upper, paint, roof_paint, width, streetfox=False, open_sides=False):
    """Paños independientes con montantes y un interior visible detrás del vidrio."""
    trim = M("plastico_negro")
    glass = M("vidrio_control_solar")
    _car_window("Parabrisas laminado",lower[0],upper[0],-1,glass)
    _car_window("Luneta térmica",lower[1],upper[1],1,glass)
    _wipers(0, lower[0][0]-.053, lower[0][2]+.05, width*.78,
            slope=(upper[0][0]-lower[0][0])/(upper[0][2]-lower[0][2]))
    for side in (() if open_sides else (-1, 1)):
        def at(t, top):
            a, b = upper if top else lower
            crown = math.sin(t*math.pi) if streetfox else 0
            return Vector((side*(a[1]+t*(b[1]-a[1])+.029*crown),
                           a[0]+t*(b[0]-a[0]), a[2]+t*(b[2]-a[2])+.026*crown))

        for i, (a, b) in enumerate(((0, .49), (.49, 1))):
            if streetfox:
                from vehicle_reference import side_window
                side_window(at, a, b, side, glass)
            else:
                corners = [at(a, False), at(b, False), at(b, True), at(a, True)]
                _panel("Ventanilla lateral", corners if side > 0 else corners[::-1], glass)
                _seam("Marco lateral", corners+[corners[0]], .013, 3)
        mount = [at(.466, False), at(.507, False), at(.521, True), at(.466, True)]
        _panel("Parante central", mount if side > 0 else mount[::-1], trim, .018)
        for t in (0, 1):
            if streetfox:
                edge = .033 if t == 0 else .067
                q = t + (edge if t == 0 else -edge)
                points = [at(t, False), at(q, False), at(q, True), at(t, True)]
                _panel("Pilar estampado de carrocería", points if side > 0 else points[::-1], M(paint), .015)
            else:
                rod("Pilar de carrocería", at(t, False), at(t, True), .034, M(paint), 12)
        _seam("Moldura bajo ventanillas", [at(t,False) for t in (0,.33,.67,1)], .021,3)
    ya,xa,za = upper[0]
    yb,xb,zb = upper[1]
    roof = [(ya-.024,xa*.95,za-.014,za+.030),(ya+.073,xa+.009,za-.027,za+.061),
            ((ya+yb)/2,(xa+xb)/2+.017,(za+zb)/2-.024,(za+zb)/2+.075),
             (yb-.054,xb+.008,zb-.019,zb+.058),(yb+.024,xb*.95,zb-.015,zb+.030)]
    if streetfox:
        from vehicle_reference import smooth_stations
        roof = smooth_stations([(ya-.026, xa*.965, za-.025, za+.018),
                                 (ya+.079, xa*1.013, za-.025, za+.065),
                                 ((ya+yb)/2, (xa+xb)/2+.026, za-.018, za+.092),
                                 (yb-.077, xb*1.018, zb-.024, zb+.052),
                                 (yb+.029, xb*.962, zb-.027, zb+.018)])
    roof_panel = _hull("Panel curvo de techo", roof, M(roof_paint), n=3.1 if streetfox else 4.1,count=64)
    if open_sides:
        return roof_panel
    middle = (lower[0][0]+lower[1][0])/2
    belt = (lower[0][2]+lower[1][2])/2
    box("Plataforma interior", (0,middle,belt-.024),
        (width*.80,lower[1][0]-lower[0][0]-.15,.082),M("lino_grafito"),bevel=.032)
    box("Tablero de instrumentos", (0, lower[0][0]+.24, belt+.006),
        (width*.77, .28, .10), trim, bevel=.038)
    box("Consola central", (0, middle-.22, belt-.04), (.18, .54, .15), trim, bevel=.023)
    for y in (middle-.17, middle+.57):
        for x in (-width*.215, width*.215):
            box("Banqueta de asiento", (x, y, belt-.018), (.42, .39, .09), M("lino_grafito"), bevel=.034)
            back = box("Respaldo de asiento", (x, y+.195, belt+.14), (.41, .095, .37), M("lino_grafito"), bevel=.042)
            back.rotation_euler.x = -.12
            box("Apoyacabezas", (x, y+.22, belt+.354), (.225, .10, .125), trim, bevel=.036)["lod_drop"] = 2
    steering = (-width*.22, lower[0][0]+.44, belt+.145)
    torus("Volante", steering, .157, .016, trim, "+y", 36, 10)
    if streetfox:
        from vehicle_reference import cabin_trim
        cabin_trim(steering, lower[0][0], belt, width)
    return roof_panel


# --------------------------------------------------------------------------- autos

def _car(paint, L=4.4, W=1.78, kind="sedan", trim="cromo", plate="AB 123 CD",
         roof_paint=None, livery=None, streetfox=False):
    hw = W / 2
    r, tw = (.408, .268) if kind == "pickup" else (.31, .205)
    wheelbase = {"hatch": 2.55, "sedan": 2.68, "pickup": 3.22}[kind]
    front_axle = -L/2 + (.93 if kind == "pickup" else .76 if kind == "hatch" else .88)
    wy = (front_axle, front_axle + wheelbase)
    stations = [(-L/2, hw*.83, .36, .70), (-L/2+.08, hw*.91, .31, .79),
                (-L/2+.22, hw*.963, .28, .84), (wy[0], hw, .25, .89),
                (wy[0]+.40, hw*.984, .25, .93), (wy[1]-.42, hw*.99, .25, .965),
                (wy[1], hw, .25, 1.02 if kind == "pickup" else .97),
                (L/2-.13, hw*.962, .29, 1.01 if kind == "pickup" else .94),
                (L/2, hw*.88, .37, .86)]
    if streetfox:
        from vehicle_reference import smooth_stations
        stations = smooth_stations([
            (-1.97, .59, .375, .694), (-1.94, .695, .323, .755),
            (-1.84, .755, .297, .802), (-1.62, .805, .277, .856),
            (-1.24, .861, .274, .904), (-.83, .849, .269, .937),
            (-.19, .835, .267, .952), (.50, .855, .273, .978),
            (1.32, .865, .292, 1.001), (1.68, .834, .308, 1.006),
            (1.88, .789, .355, .957), (1.97, .699, .410, .865),
        ])
    elif kind == "pickup":
        from vehicle_reference import smooth_stations
        stations = smooth_stations([
            (-L/2, hw*.90, .394, .988), (-L/2+.072, hw*.962, .366, 1.07),
            (-L/2+.31, hw*.993, .341, 1.12), (wy[0], hw, .337, 1.148),
            (-1.12, hw*.982, .332, 1.158), (-.41, hw*.97, .335, 1.157),
            (.58, hw*.985, .342, 1.143), (wy[1], hw, .345, 1.153),
            (L/2-.092, hw*.975, .362, 1.116), (L/2, hw*.917, .399, 1.066),
        ])
    body = _hull("Carrocería", stations, M(paint), n=4.9, count=64)
    if streetfox:
        from vehicle_reference import sculpt_compact_flanks
        sculpt_compact_flanks(body)
    arches = [cylinder("Cortador", (s * (hw + .05), y, r), r + .045, .55, M(paint), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in wy]
    for a in arches:
        CUTTERS.append(a)
    cut(body, joined_cutter(arches))
    rear_base, rear_top, height = {
        "hatch": (L/2-.15, L/2-.49, 1.46),
        "sedan": (L/2-.57, L/2-1.30, 1.42),
        "pickup": (.78, .66, 1.78),
    }[kind]
    belt = .916 if kind != "pickup" else .947
    lower = [(wy[0]+.39, hw*.88, belt), (rear_base, hw*.872, belt+.024)]
    upper = [(wy[0]+1.06, hw*.735, height-.015), (rear_top, hw*.738, height)]
    if streetfox:
        lower = [(-.98, .745, .925), (1.78, .725, .989)]
        upper = [(-.43, .646, 1.433), (1.12, .615, 1.465)]
    elif kind == "pickup":
        lower = [(-1.16, hw*.90, 1.117), (.82, hw*.892, 1.12)]
        upper = [(-.72, hw*.812, 1.745), (.68, hw*.827, 1.78)]
        belt = lower[0][2]
    roof = _car_cabin(lower, upper, paint, roof_paint or paint, W, streetfox or kind == "pickup")

    depsgraph = bpy.context.evaluated_depsgraph_get()
    shell = body.evaluated_get(depsgraph)
    world = shell.matrix_world.copy()
    local = world.inverted()
    to_local = local.to_3x3()

    def projected(origin, direction, offset):
        direction = Vector(direction)
        hit, position, _, _ = shell.ray_cast(local @ Vector(origin), to_local @ direction, distance=.46)
        return world @ position-direction*offset if hit else None

    def flank(y, z, side, offset=.004):
        hit = projected((side*(hw+.17),y,z),(-side,0,0),offset)
        return hit if hit is not None else Vector((side*(hw+offset),y,z))

    def door_seam(points, side):
        curve = []
        for (y0,z0),(y1,z1) in zip(points,points[1:]):
            steps = max(1,math.ceil(math.hypot(y1-y0,z1-z0)/.055))
            for index in range(steps):
                t = index/steps
                curve.append(flank(y0+(y1-y0)*t,z0+(z1-z0)*t,side,.0028))
        curve.append(flank(*points[-1],side,.0028))
        return curve

    hood = []
    for side in (-1,1):
        points = []
        for i in range(13):
            y = -L/2+.18+(lower[0][0]+L/2-.23)*i/12
            hit = projected((side*hw*(.64+.07*i/12), y, 1.31 if kind == "pickup" else 1.055),
                            (0,0,-1),.002)
            if hit is not None:
                points.append(hit)
        hood.append(points)
    if all(len(points) > 1 for points in hood):
        front = []
        if streetfox or kind == "pickup":
            for i in range(-15, 16):
                u = i/16
                height = 1.31 if kind == "pickup" else 1.055
                hit = projected((hw*.64*u, hood[0][0].y-.067*(1-u*u), height), (0,0,-1), .002)
                if hit is not None:
                    front.append(hit)
        _seam("Perímetro de capó",hood[0][::-1]+front+hood[1],.0035)

    for s in (-1, 1):
        a, c = wy[0]+.43, min(wy[1]-.31, rear_base)
        b = (a+c)/2
        low, high = (.38, 1.081) if kind == "pickup" else (.34, .858)
        _seam("Junta de puertas", door_seam(((a,high),(a+.075,.69),(a+.12,low),
               (b,low),(c-.14,low),(c-.04,.67),(c,high)),s), .004)
        _seam("Separación de puertas", door_seam(((b,low),(b,high)),s), .0035)
        _seam("Moldura de zócalo", [flank(y, low, s) for y in (a+.08,b,c-.1)], .014, 3)
        for y in (b-.14, c-.15):
            box("Manija", flank(y, high-.041, s, .009), (.025, .123, .027), M(trim), bevel=.008)
        if livery:
            color, label, ink = livery
            for left, right in zip((a,b+.01), (b-.006,c)):
                points = [flank(y,z,s,.012) for y,z in ((left,.54),(right,.54),(right,.738),(left,.738))]
                _panel("Librea", points, M(color), .002)
            x, y, z = flank(b, .645, s, .026)
            _label(label, x, y, z, .073, ink, s, .0005)
        if streetfox:
            from vehicle_reference import compact_mirror
            compact_mirror(s, M(paint))
        elif kind == "pickup":
            for axle in wy:
                angles = [-.05+(math.pi+.10)*i/32 for i in range(33)]
                lip = [flank(axle+.469*math.cos(t), r+.469*math.sin(t), s, .004) for t in angles]
                _seam("Protector de guardabarros", lip, .018, 3)
            rod("Brazo de retrovisor", (s*.864, -1.02, 1.125), (s*1.026, -.99, 1.206),
                .022, M("plastico_negro"), 12)
            box("Retrovisor de trabajo", (s*1.054, -.99, 1.22), (.187, .102, .146),
                M("plastico_negro"), bevel=.033)
            box("Cristal de espejo", (s*1.054, -.939, 1.22), (.153, .008, .112), M("cromo"), bevel=.004)
        else:
            _mirror(s*hw*.88, lower[0][0]+.11, belt+.035, s, M(paint))
    for s in (-1, 1):
        for y in wy:
            wheel("Rueda", (s*(hw-.115), y, r), r, tw, spokes=10 if streetfox else 5,
                  rim="acero_cepillado" if kind != "pickup" else "acero_grafito", outer=s)
    if streetfox:
        from vehicle_reference import streetfox_details
        streetfox_details(body, roof, plate)
        box("Bajo", (0, 0, .225), (W - .28, L - .68, .06), M("plastico_negro"), bevel=.015)
        return body
    # Frente y cola.
    for s in (() if kind == "pickup" else (-1, 1)):
        head = box("Óptica delantera", (s*hw*.69, -L/2+.015, .695), (.35,.105,.127),
                   M("plastico_negro"), bevel=.028)
        head.rotation_euler.z = s*.17
        lens = box("Cristal de óptica", (s*hw*.69,-L/2-.034,.695), (.317,.022,.097),
                   M("difusor_frio"), bevel=.018)
        lens.rotation_euler.z = s*.17
        box("Intermitente", (s*hw*.855,-L/2-.017,.695), (.062,.036,.072),
            M("led_ambar"), bevel=.014)
        box("Piloto trasero", (s*hw*.76,L/2-.010,.786), (.28,.085,.115), M("led_rojo"), bevel=.021)
        box("Luz de marcha atrás", (s*hw*.735,L/2+.034,.772), (.122,.014,.026), M("difusor"), bevel=.006)
    if kind != "pickup":
        _front_grille(-L/2-.013, .559, W*.42, .139, 4)
    for end in (-1,1):
        y = end*L/2
        _hull("Paragolpes envolvente",[(y-end*.17,hw*.955,.345,.51),
              (y+end*.001,hw*.91,.34,.51),(y+end*.071,hw*.776,.378,.49)],
              M("plastico_negro"),n=4.4)
    if kind != "pickup":
        _plate(0, -L / 2 - .075, .42, plate)
    _plate(0, L / 2 + .075, .48, plate, facing=1)
    if kind == "pickup":
        for side in (-1, 1):
            box("Larguero de chasis", (side*.458, 0, .285), (.114, L-.92, .139),
                M("acero_grafito"), bevel=.015)
        for y in wy:
            rod("Eje de transmisión", (-.85, y, r), (.85, y, r), .068, M("acero_grafito"), 16)
    else:
        box("Bajo", (0, 0, .22), (W - .25, L - .6, .06), M("plastico_negro"), bevel=.01)
    if kind == "pickup":
        start, end = .823, L/2-.126
        cy, length = (start+end)/2, end-start
        cut(body, cutter_box((0, cy, 1.105), (W-.27, length, .79)))
        floor = box("Piso de caja", (0,cy,.712), (W-.29,length-.01,.022), M("plastico_negro"), bevel=.007)
        for s in (-1, 1):
            cut(floor, cutter_box((s*.787, wy[1], .712), (.25, .72, .08)))
        rails = [box("Nervadura del piso", (k*.126,cy,.728), (.032,length-.10,.016),
                     M("plastico_negro"), bevel=.005) for k in range(-5,6)]
        merge("Nervaduras estampadas", rails)["lod_drop"] = 2
        tube_path("Barra antivuelco", [(-hw+.12,start,1.0),(-hw+.15,start,1.58),
                  (hw-.15,start,1.58),(hw-.12,start,1.0)], .031, M("acero_grafito"), vertices=16, bend=.12)
        for s in (-1, 1):
            box("Estribo", (s*(hw+.027),-.30,.333), (.145,1.94,.057), M("acero_grafito"), bevel=.02)
    return body


def compact_car():
    from vehicle_reference import base_paint
    _car(base_paint(226), L=3.94, W=1.74, kind="hatch", plate="AE 512 KT", streetfox=True)


def pickup_truck():
    from vehicle_reference import base_paint, rural_pickup_details
    body = _car(base_paint(227), L=5.28, W=1.99, kind="pickup", plate="AF 908 PL")
    rural_pickup_details(body)


def taxi():
    import vehicle_road
    vehicle_road.build(277)


def patrol_car():
    _car("esmalte_blanco", L=4.60, W=1.80, plate="AA 000 PO",
         livery=("esmalte_azul", "POLICÍA 204", "esmalte_blanco"))
    for s in (-1,1):
        box("Anclaje de baliza", (s*.39,.05,1.469), (.19,.16,.038), M("plastico_negro"), bevel=.008)
        _seam("Soporte de defensa", [(s*.33,-2.31,.42),(s*.33,-2.435,.43),
              (s*.41,-2.435,.58),(s*.41,-2.37,.63)], .026, 3)
    tube_path("Defensa tubular", [(-.48,-2.375,.6),(-.38,-2.435,.64),(.38,-2.435,.64),
              (.48,-2.375,.6)], .023, M("acero_grafito"), vertices=12, bend=.045)
    _lightbar(0, .05, 1.529, 1.17)


# --------------------------------------------------------------------------- furgones

def _van(paint, L=5.2, W=2.0, H=2.55, plate="AG 456 VN", glass="vidrio_negro", high=True):
    hw = W / 2
    r, tw = .34, .22
    wy = (-L / 2 + .85, L / 2 - .95)
    body = _hull("Carrocería", [(-L / 2, hw * .86, .38, .78), (-L / 2 + .12, hw * .95, .30, .95), (-L / 2 + .70, hw, .28, 1.12),
                                (-L / 2 + 1.20, hw, .28, H - .02), (L / 2 - .05, hw, .28, H), (L / 2, hw * .97, .30, H - .04)], M(paint), n=5)
    arches = [cylinder("Cortador", (s * (hw + .05), y, r), r + .05, .55, M(paint), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in wy]
    CUTTERS.extend(arches)
    cut(body, joined_cutter(arches))
    roof_start = -L/2+1.20
    nose = -L/2+.70
    # Este plano sigue el capó y la pendiente de la estación delantera de techo.
    windshield = [(-W*.415,nose-.031,1.12),(W*.415,nose-.031,1.12),
                  (W*.385,roof_start-.155,H-.49),(-W*.385,roof_start-.155,H-.49)]
    _panel("Parabrisas laminado", windshield, M(glass), .008)
    _seam("Burlete de parabrisas", windshield+[windshield[0]], .018, 3)
    _wipers(0,nose-.053,1.169,W*.89, slope=.24)
    for s in (-1, 1):
        frame = [(s*(hw+.006),-L/2+y,z) for y,z in
                 ((1.03,1.32),(1.91,1.32),(1.91,1.91),(1.27,1.93))]
        _panel("Ventanilla de conductor", frame, M(glass))
        _seam("Junta de ventanilla", frame+[frame[0]], .009, 3)
        for y in (-L/2+1.94,L/2-.24):
            _seam("Junta de puerta lateral", [(s*(hw+.002),y,.52),
                  (s*(hw+.008),y,1.62),(s*(hw-.013),y,H-.24)], .004)
        _mirror(s * hw * .95, -L / 2 + 1.05, 1.40, s, M("plastico_negro"))
        box("Manija", (s * (hw + .004), -L / 2 + 1.75, 1.10), (.012, .14, .03), M("plastico_negro"), bevel=.006)
        box("Riel de puerta", (s * (hw + .004), .40, 1.55), (.012, 1.6, .03), M("plastico_negro"), bevel=.004)
        for y in wy:
            wheel("Rueda", (s * (hw - .12), y, r), r, tw, outer=s)
        box("Óptica", (s*hw*.70,-L/2+.025,.753), (.344,.12,.16), M("plastico_negro"), bevel=.025)
        box("Faro", (s*hw*.70,-L/2-.036,.759), (.29,.025,.12), M("difusor_frio"), bevel=.022)
        box("Intermitente", (s*hw*.831,-L/2-.036,.763), (.055,.027,.099), M("led_ambar"), bevel=.01)
        box("Luz trasera", (s * (hw - .06), L / 2 + .005, 1.10), (.10, .04, .40), M("led_rojo"), bevel=.01)
        box("Bisagra de puerta", (s*hw*.835,L/2+.023,1.62), (.13,.054,.076),
            M("acero_grafito"), bevel=.012)
    box("Junta de puertas traseras", (0, L / 2 + .002, 1.40), (.008, .006, H - .55), M("plastico_negro"), bevel=0)
    _front_grille(-L/2-.003,.625,W*.48,.194,5)
    box("Paragolpes", (0, -L / 2 - .01, .45), (W * .96, .12, .16), M("plastico_negro"), bevel=.03)
    box("Paragolpes", (0, L / 2 + .02, .45), (W * .96, .10, .16), M("plastico_negro"), bevel=.03)
    _plate(0, -L / 2 - .075, .45, plate)
    _plate(0, L / 2 + .075, .62, plate, facing=1)
    box("Bajo", (0, 0, .24), (W - .3, L - .6, .06), M("plastico_negro"), bevel=.01)
    return body


def delivery_van():
    from vehicle_reference import rescue_van
    rescue_van(373)


def ambulance():
    from vehicle_reference import rescue_van
    rescue_van()


def food_truck():
    paint, trim, steel = M("pintura_verde"), M("pintura_antracita"), M("acero_cepillado")
    glass = M("vidrio_negro")
    front = _hull("Carrocería de cabina", [
        (-3.16, .94, .58, 1.89), (-3.01, 1.04, .50, 2.43),
        (-2.55, 1.10, .50, 2.73), (-1.69, 1.10, .52, 2.73),
    ], paint, n=8, count=64)
    body = box("Módulo de cocina", (0, .74, 1.69), (2.20, 4.86, 2.16), paint, bevel=.055)
    cut(body, cutter_box((0, .76, 1.68), (2.08, 4.73, 1.99)))
    cut(body, cutter_box((1.11, .36, 1.82), (.28, 1.85, .92)))
    for section, y in ((front, -2.16), (body, 1.79)):
        arches = [cylinder("Cortador", (s * 1.03, y, .40), .475, .64, trim,
                           48, AXES["+x"], bevel=0) for s in (-1, 1)]
        CUTTERS.extend(arches)
        cut(section, joined_cutter(arches))
        for s in (-1, 1):
            wheel("Rueda", (s * .95, y, .40), .40, .24, rim="acero_grafito", outer=s)
        rod("Eje", (-.96, y, .40), (.96, y, .40), .06, trim, 12)
    for x in (-.47, .47):
        box("Larguero", (x, 0, .49), (.15, 5.86, .18), trim, bevel=.018)
        # El parabrisas sigue el plano inclinado entre las dos estaciones del frente.
        surround = box("Junta de parabrisas", (x, -3.106, 2.10), (.921, .106, .495), trim, bevel=.026)
        windshield = box("Parabrisas", (x, -3.161, 2.106), (.872, .020, .450), glass, bevel=.020)
        surround.rotation_euler.x = windshield.rotation_euler.x = math.radians(-16)
        rod("Limpiaparabrisas", (x-.32, -3.224, 1.912), (x+.20, -3.205, 1.984), .009, trim, 8)
    for s in (-1, 1):
        box("Ventanilla de cabina", (s*1.097, -2.20, 2.04), (.035, .68, .54), glass, bevel=.034)
        _mirror(s*1.07, -2.83, 1.99, s, trim)
        box("Manija de cabina", (s*1.103, -2.03, 1.47), (.031, .15, .036), steel, bevel=.009)
        box("Estribo de cabina", (s*1.037, -2.69, .457), (.31, .70, .092), trim, bevel=.017)
        for i in range(8):
            box("Estría de estribo", (s*1.145,-2.965+i*.078,.505), (.079,.019,.008),
                steel, bevel=.003)["lod_drop"] = 2
        box("Faro", (s*.74, -3.156, 1.12), (.28, .055, .16), M("difusor_frio"), bevel=.020)
        box("Luz de giro", (s*.925, -3.137, 1.106), (.071, .040, .115), M("led_ambar"), bevel=.011)
        box("Luz trasera", (s*.94, 3.169, 1.06), (.115, .055, .27), M("led_rojo"), bevel=.016)
        box("Puerta trasera", (s*.45, 3.163, 1.62), (.88, .050, 1.84), paint, bevel=.022)
        for z in (.86, 1.64, 2.41):
            box("Bisagra trasera", (s*.87, 3.195, z), (.15, .045, .065), steel, bevel=.007)
    box("Parrilla", (0, -3.16, 1.12), (1.15, .055, .34), trim, bevel=.030)
    for z in (1.02, 1.09, 1.16, 1.23):
        box("Lama de parrilla", (0, -3.19, z), (1.03, .026, .013), steel, bevel=.004)
    box("Paragolpes delantero", (0, -3.17, .62), (2.02, .21, .17), trim, bevel=.034)
    box("Paragolpes con estribo", (0, 3.19, .56), (2.10, .28, .15), trim, bevel=.026)
    _plate(0, 3.335, .58, "AH 300 FT", facing=1)
    for y in (-.57, 1.29):
        box("Jamba de servicio", (1.10, y, 1.82), (.080, .040, .94), steel, bevel=.007)
        cylinder("Bisagra de tapa", (1.111,y,2.291), .023,.126,steel,24,AXES["+y"],bevel=.003)
    for z in (1.36, 2.28):
        box("Marco horizontal", (1.10, .36, z), (.084, 1.89, .048), steel, bevel=.006)
    hatch = pivot("Bisagra de tapa de servicio", (1.10,.36,2.29))
    box("Tapa de servicio", (1.56,.36,2.29), (.92,1.92,.044), paint, bevel=.018, parent=hatch)
    for y in (-.42,1.14):
        box("Nervio interior de tapa", (1.53,y,2.255), (.62,.034,.025), steel, bevel=.006, parent=hatch)
    keyframes(hatch, "rotation_euler", [(1,(0,math.pi/2,0)),(30,(0,-.07,0)),(60,(0,math.pi/2,0))],
              "Tapa de servicio")
    box("Mostrador", (1.18, .36, 1.355), (.37, 1.95, .040), steel, bevel=.012)
    for y in (-.34, .36, 1.06):
        box("Luz bajo tapa", (1.23, y, 2.294), (.074, .13, .018), M("difusor_frio"), bevel=.004)
    box("Mesada interior", (-.69, .58, 1.32), (.64, 2.65, .060), steel, bevel=.016)
    box("Mueble bajo mesada", (-.71, .58, 1.025), (.56, 2.53, .56), steel, bevel=.021)
    box("Plancha", (-.69, .74, 1.405), (.52, .65, .12), trim, bevel=.016)
    box("Campana", (-.70, .87, 2.27), (.66, 1.48, .24), steel, bevel=.036)
    box("Conducto de extracción", (-.73, 1.11, 2.61), (.28, .32, .50), steel, bevel=.025)
    box("Sombrerete", (-.73, 1.11, 2.87), (.37, .42, .065), steel, bevel=.015)
    box("Menú", (1.107, 1.77, 1.83), (.034, .62, .71), trim, bevel=.015)
    _label("MENÚ\nSÁNDWICHES\nPAPAS\nLIMONADA", 1.127, 1.77, 1.86, .067, "esmalte_blanco", 1)
    _label("COMIDA AL PASO", -1.102, .47, 1.89, .22, "esmalte_blanco", -1)
    box("Tapa técnica", (-1.101, 2.64, 1.02), (.035, .62, .44), steel, bevel=.012)
    for z in (.92, .99, 1.06, 1.13):
        box("Celosía de ventilación", (-1.122, 2.64, z), (.014, .49, .022), trim, bevel=.006)


# --------------------------------------------------------------------------- camiones

def _truck_cab(paint, W=2.40, y0=-4.0, H=2.90, crew=False, axle=1.0, radius=.50):
    """Cabina avanzada; y0 = frente. Devuelve el y de la espalda de la cabina."""
    depth = 2.6 if crew else 1.9
    hw = W / 2
    cab = _hull("Cabina", [(y0,hw*.93,.71,1.71),(y0+.11,hw,.67,H-.11),
                (y0+.28,hw,.65,H-.024),(y0+depth-.09,hw,.65,H),
                (y0+depth,hw*.964,.71,H-.05)], M(paint), n=7)
    arches = [cylinder("Vano de rueda de cabina", (s*(hw-.17),y0+axle,radius), radius+.085, .70,
                       M(paint), 48, AXES["+x"], bevel=0) for s in (-1,1)]
    CUTTERS.extend(arches)
    cut(cab, joined_cutter(arches))
    windshield = [(-W*.418,y0-.015,1.69),(W*.418,y0-.015,1.69),
                  (W*.404,y0+.076,H-.28),(-W*.404,y0+.076,H-.28)]
    _panel("Parabrisas de cabina", windshield, M("vidrio_negro"), .012)
    _seam("Burlete de parabrisas", windshield+[windshield[0]], .021, 3)
    _wipers(0,y0-.038,1.77,W*.88, slope=.094)
    box("Visera de parabrisas", (0,y0+.053,H-.248), (W*.848,.214,.062),
        M("pintura_antracita"), bevel=.021).rotation_euler.x = .14
    for i in (-2,-1,0,1,2):
        box("Marcador de gálibo", (i*W*.178,y0-.054,H-.259), (.096,.019,.024),
            M("led_ambar"), bevel=.007)
    for s in (-1, 1):
        _fender("Arco protector de cabina", (s*(hw-.073),y0+axle,radius),
                radius+.081,.158,M("pintura_antracita"),18,162)
        tube_path("Soporte inferior de espejo", [(s*hw,y0+.30,1.86),(s*(hw+.28),y0+.30,1.86),
                  (s*(hw+.28),y0+.30,1.96)], .017, M("acero_grafito"), vertices=12, bend=.042)
        box("Rejilla auxiliar", (s*hw*.738,y0-.14,.65), (.442,.024,.154),
            M("plastico_negro"), bevel=.011)
        for z in (.605,.65,.695):
            box("Lama auxiliar", (s*hw*.738,y0-.157,z), (.387,.018,.014),
                M("acero_grafito"), bevel=.005)
        for y in ((y0+.76,y0+1.91) if crew else (y0+.76,)):
            box("Burlete de ventanilla", (s*(hw+.002),y,2.12), (.026,.974,.681),
                M("plastico_negro"), bevel=.039)
            box("Ventanilla", (s*(hw+.017),y,2.12), (.012,.918,.627),
                M("vidrio_negro"), bevel=.024)
            box("Manija de cabina", (s*(hw+.01),y+.29,1.67), (.036,.15,.042),
                M("plastico_negro"), bevel=.011)
            _seam("Junta estampada", [(s*(hw-.004),y-.52,1.14),
                  (s*(hw+.008),y-.50,2.48),(s*(hw+.008),y+.51,2.48),
                  (s*(hw+.007),y+.51,1.16)], .006)
        rod("Brazo de espejo", (s * hw, y0 + .30, 2.30), (s * (hw + .25), y0 + .30, 2.30), .015, M("acero_grafito"), 8)
        box("Espejo", (s * (hw + .28), y0 + .30, 2.10), (.06, .22, .40), M("plastico_negro"), bevel=.02)
        lamp_x = s*hw*.75
        box("Cazoleta de ópticas", (lamp_x,y0-.014,1.00), (.389,.072,.197), M("plastico_negro"), bevel=.026)
        for offset in (-.075,.075):
            center = (lamp_x+offset,y0-.054,1.01)
            torus("Cerco de reflector", center, .057,.008,M("cromo"),"+y",32,8)
            cylinder("Faro proyector", center,.050,.017,M("difusor_frio"),32,AXES["+y"],bevel=.005)
        box("Piloto de giro", (lamp_x+s*.158,y0-.052,1.01), (.033,.018,.128), M("led_ambar"), bevel=.007)
        box("Cristal de retrovisor", (s*(hw+.28),y0+.412,2.10), (.048,.008,.363), M("cromo"), bevel=.003)
        for z in (.55,.90):
            for i in range(6):
                box("Relieve antideslizante", (s*(hw-.05),y0+.44+i*.063,z+.016),
                    (.097,.014,.005), M("caucho"), bevel=.002)["lod_drop"] = 2
        merge("Estribos", [box("Estribo", (s * (hw - .05), y0 + .60, z), (.12, .45, .03), M("acero_cepillado"), bevel=.004) for z in (.55, .90)])
    _front_grille(y0-.012,1.296,W*.61,.497,7)
    box("Paragolpes", (0, y0 - .06, .65), (W, .16, .28), M("pintura_antracita"), bevel=.03)
    _plate(0, y0 - .145, .65, "AB 777 CM")
    lathe("Baliza", [(0, 0), (.08, 0), (.08, .10), (0, .13)], M("led_ambar"), (0, y0 + .5, H), segments=24)
    return y0 + depth


def _chassis(y0, y1, axles, W=2.40, r=.50, paint="pintura_antracita"):
    for x in (-.45, .45):
        box("Larguero", (x, (y0 + y1) / 2, .85), (.12, y1 - y0, .25), M(paint), bevel=.01)
    for y, dual in axles:
        for s in (-1, 1):
            wheel("Rueda", (s * (W / 2 - .30), y, r), r, .30, rim="acero_cepillado", spokes=8, outer=s)
            if dual:
                wheel("Rueda gemela", (s * (W / 2 - .62), y, r), r, .30, rim="acero_cepillado", spokes=8, outer=s)
        rod("Eje", (-W / 2 + .3, y, r), (W / 2 - .3, y, r), .06, M("acero_grafito"), 12)
        cylinder("Diferencial", (0,y,r), r*.24, .32, M("acero_grafito"), 24, AXES["+x"], bevel=.019)
        for x in (-.45,.45):
            tube_path("Ballesta", [(x,y-.47,r+.22),(x,y,r+.07),(x,y+.47,r+.22)],
                      .034, M("acero_grafito"), vertices=8, bend=.14)["lod_drop"] = 2
    for s in (-1, 1):
        for y, _ in axles:
            box("Guardabarros", (s*(W/2-.30),y,r*2+.12), (.40,1.15,.04), M("plastico_negro"), bevel=.01)
            box("Faldón de goma", (s*(W/2-.30),y+r+.115,r*.95), (.36,.027,r*.85),
                M("caucho"), bevel=.007)
    gap = axles[1][0]-axles[0][0]
    if gap > 2.4:
        cy = (axles[0][0]+axles[1][0])/2
        cylinder("Depósito de combustible", (.72,cy,.765), .238, min(1.36,gap-1.35),
                 M("acero_cepillado"), 32, AXES["+y"], bevel=.033)
        for y in (cy-.41,cy+.41):
            torus("Abrazadera de depósito", (.72,y,.765), .237,.017,M("acero_grafito"),"+y",28,6)["lod_drop"] = 2
        box("Caja de baterías", (-.715,cy,.768), (.431,.76,.328), M("plastico_negro"), bevel=.028)
        box("Protección lateral inferior", (-W/2+.16,cy,.61), (.069,min(1.35,gap-1.40),.19),
            M("acero_grafito"), bevel=.019)
    box("Paragolpes trasero", (0, y1 + .05, .55), (W - .2, .10, .14), M("esmalte_amarillo"), bevel=.01)
    for s in (-1, 1):
        box("Luz trasera", (s * (W / 2 - .25), y1 + .10, .60), (.25, .03, .10), M("led_rojo"), bevel=.01)


def delivery_truck():
    back = _truck_cab("esmalte_blanco", y0=-3.6)
    _chassis(-3.0, 3.6, [(-2.6, False), (2.2, True)])
    box("Furgón", (0, (back + .1 + 3.6) / 2, 2.15), (2.48, 3.6 - back - .1, 2.50), M("esmalte_blanco"), bevel=.02)
    box("Cortina trasera", (0, 3.60 + .002, 2.05), (2.20, .01, 2.20), M("acero_galvanizado"), bevel=.002)
    merge("Lamas de cortina", [box("Lama", (0, 3.61, 1.0 + k * .10), (2.20, .006, .012), M("acero_grafito"), bevel=0) for k in range(22)])
    for s in (-1, 1):
        _label("DISTRIBUCIÓN\nY LOGÍSTICA", s * 1.245, 1.3, 2.4, .28, "esmalte_azul", s)
    box("Equipo de frío", (0, back + .05, 3.20), (1.6, .25, .55), M("plastico_blanco_liso"), bevel=.03)
    for i in range(8):
        box("Rejilla de condensador", (0,back-.079,3.045+i*.043), (1.29,.012,.021),
            M("acero_grafito"), bevel=.004)["lod_drop"] = 2
    for side in (-1,1):
        box("Guía de cortina", (side*1.112,3.617,2.043), (.061,.056,2.235),
            M("acero_galvanizado"), bevel=.009)
        box("Reflector de gálibo", (side*1.218,3.608,3.30), (.051,.039,.079), M("led_rojo"), bevel=.008)
    handle_bar("Tirador de cortina", (-.19,3.652,1.022),(.19,3.652,1.022),
               .051,.017,M("plastico_negro"),axis="+y")


def garbage_truck():
    back = _truck_cab("esmalte_blanco", y0=-4.6)
    _chassis(-4.0, 4.0, [(-3.6, False), (1.6, True), (2.9, True)])
    box("Caja compactadora", (0, (back + 2.6) / 2, 2.05), (2.50, 2.6 - back, 2.40), M("pintura_verde"), bevel=.04)
    hopper = _hull("Tolva trasera", [(2.6, 1.25, .70, 3.20), (3.6, 1.25, .80, 2.90), (4.1, 1.20, .65, 1.80)], M("pintura_verde"), n=6)
    cut(hopper,cutter_box((0,3.96,1.196),(1.91,.74,.69)))
    box("Fondo oscuro de tolva", (0,3.594,1.192), (1.89,.078,.684), M("acero_grafito"), bevel=.016)
    lip = box("Labio de tolva", (0,3.96,.877), (1.99,.482,.085), M("acero_grafito"), bevel=.02)
    lip.rotation_euler.x = -.1
    rod("Barra de levante de contenedores", (-.91,4.153,1.018),(.91,4.153,1.018),
        .043,M("acero_cepillado"),20)
    for s in (-1, 1):
        box("Estribo trasero", (s * .80, 4.25, .55), (.50, .30, .04), M("acero_cepillado"), bevel=.004)
        tube_path("Agarradera", [(s * 1.10, 4.10, 1.40), (s * 1.15, 4.25, 1.50), (s * 1.15, 4.25, 2.40), (s * 1.10, 4.10, 2.50)], .02, M("acero_cepillado"), vertices=10, bend=.05)
        _label("RECOLECCIÓN\nDE RESIDUOS", s * 1.255, .2, 2.20, .26, "esmalte_blanco", s)
        rod("Cilindro hidráulico", (s * 1.28, 2.7, 2.9), (s * 1.28, 3.8, 2.3), .05, M("cromo"), 12)
    for y in (2.8, 3.9):
        lathe("Baliza", [(0, 0), (.08, 0), (.08, .10), (0, .13)], M("led_ambar"), (0, y, 3.22 if y < 3 else 2.92), segments=24)


def tanker_truck():
    back = _truck_cab("esmalte_rojo", y0=-5.0)
    _chassis(-4.4, 4.6, [(-4.0, False), (2.4, True), (3.7, True)])
    tank = _hull("Tanque", [(back + .3, 1.15, 1.10, 2.90), (back + .5, 1.20, 1.05, 2.95), (4.4, 1.20, 1.05, 2.95), (4.6, 1.15, 1.10, 2.90)], M("acero_cepillado"), n=2.4, count=64)
    for y in [back + .8 + k * 1.6 for k in range(4)]:
        band = _hull("Zuncho de cisterna", [(y-.029,1.212,1.043,2.957),(y+.029,1.212,1.043,2.957)],
                     M("acero_grafito"), n=2.4, count=64)
        band["lod_drop"] = 2
        lathe("Boca de carga", [(0, 0), (.25, 0), (.25, .08), (0, .10)], M("acero_cepillado"), (0, y, 2.93), segments=32)
    box("Pasarela", (0, 1.3, 3.05), (.60, 6.0, .03), M("acero_galvanizado"), bevel=.004)
    for k in range(5):
        rod("Escalón", (.90, 4.75, 1.0 + k * .40), (1.10, 4.75, 1.0 + k * .40), .015, M("acero_galvanizado"), 8)
    for s in (-1, 1):
        rod("Larguero de escalera", (s * .10 + 1.0, 4.75, .9), (s * .10 + 1.0, 4.75, 3.0), .02, M("acero_galvanizado"), 8)
        rhomb = box("Rombo", (s * 1.205, 4.0, 2.0), (.004, .30, .30), M("esmalte_rojo"), bevel=0)
        rhomb.rotation_euler.x = math.pi / 4
        text_mesh("Número", "1203", (s * 1.208, 3.2, 2.0), .12, M("pintura_antracita"), rotation=(math.pi / 2, 0, s * math.pi / 2), depth=.002)
        box("Placa naranja", (s * 1.205, 3.2, 2.0), (.004, .45, .20), M("plastico_naranja"), bevel=0)
    for y in (0, 1.6, 3.2):
        tube_path("Válvula", [(0, y, 1.05), (0, y, .85), (.6, y, .85)], .04, M("acero_grafito"), vertices=10, bend=.05)
        cylinder("Boca de descarga", (.655,y,.85),.075,.155,M("acero_cepillado"),24,AXES["+x"],bevel=.014)
        rod("Palanca de cierre", (.56,y,.91),(.56,y-.15,.95),.018,M("esmalte_rojo"),12)
    for y in (-1.42,.82,3.08):
        box("Cuna de cisterna", (0,y,1.045),(1.81,.23,.29),M("acero_grafito"),bevel=.027)
    for side in (-1,1):
        rod("Barandilla de pasarela", (side*.294,-1.33,3.36),(side*.294,4.28,3.36),
            .022,M("acero_cepillado"),12)
        for y in (-1.31,.07,1.47,2.86,4.25):
            rod("Pie de barandilla", (side*.289,y,3.05),(side*.294,y,3.36),
                .016,M("acero_cepillado"),10)


def mixer_truck():
    back = _truck_cab("esmalte_blanco", y0=-4.6)
    _chassis(-4.0, 4.2, [(-3.6, False), (1.8, True), (3.1, True)])
    tilt = math.radians(-78)
    base = Vector((0,back+.26,1.96))
    axis = Matrix.Rotation(tilt,3,"X") @ Vector((0,0,1))
    drum = lathe("Trompo", [(0,0),(.738,0),(.815,.12),(1.13,1.63),
                 (1.15,2.10),(1.14,2.88),(.59,4.82),(.401,5.48),
                 (.342,5.48),(.329,5.32),(0,5.30)],
                 M("esmalte_blanco"),base,"+z",64)
    drum.rotation_euler.x = tilt
    for local, radius in ((1.79,1.139),(2.10,1.151),(2.41,1.147)):
        ring = torus("Aro pintado de trompo",base+axis*local,radius,.016,M("esmalte_rojo"),"+z",64,8)
        ring.rotation_euler.x = tilt
    box("Soporte del trompo", (0,back+.39,1.44), (1.60,.51,1.10), M("pintura_antracita"), bevel=.064)
    box("Pedestal de carga", (0,3.14,1.82), (1.22,.48,1.55), M("pintura_antracita"), bevel=.042)
    collar = torus("Collar de la boca de tambor",base+axis*5.42,.395,.023,M("acero_grafito"),"+z",56,8)
    collar.rotation_euler.x = tilt
    for x in (-.45,.45):
        rod("Soporte de embudo", (x,3.17,2.52),(x*.89,3.54,3.24),
            .049,M("acero_grafito"),12)
    lathe("Embudo", [(.245,0),(.48,.46),(.444,.48),(.214,.025)], M("pintura_antracita"),
          (0,3.41,3.03),segments=44,closed=True)
    chute_a,chute_b = Vector((0,3.52,2.969)),Vector((.61,4.91,1.548))
    profile = [(.13*math.cos(math.pi+i*math.pi/12),.13*math.sin(math.pi+i*math.pi/12)) for i in range(13)]
    direction = (chute_b-chute_a).normalized()
    across = direction.cross(Vector((0,0,1))).normalized()
    up = across.cross(direction).normalized()
    for a,b in zip(profile,profile[1:]):
        offsets = [p[0]*across+p[1]*up for p in (a,b)]
        _panel("Canaleta abierta",[chute_a+offsets[0],chute_b+offsets[0],
               chute_b+offsets[1],chute_a+offsets[1]],M("acero_galvanizado"),.007)
    for offset in (-.135,.135):
        rod("Borde reforzado de canaleta", chute_a+across*offset,chute_b+across*offset,
            .011,M("acero_galvanizado"),10)
    lathe("Tanque de agua", [(0, 0), (.30, 0), (.30, 1.0), (0, 1.0)], M("esmalte_blanco"), (0, back + .2, 1.0), "+x", 32).location.x = -.5
    for x in (.87,1.14):
        tube_path("Larguero de escalera", [(x,4.15,.75),(x,4.15,2.91),(x,3.95,3.19)],
                  .021,M("acero_galvanizado"),vertices=10,bend=.046)
    for k in range(7):
        rod("Peldaño", (.87,4.15,1.0+k*.30),(1.14,4.15,1.0+k*.30),
            .015,M("acero_galvanizado"),8)


def _lattice_box(y0, y1, z, w, h, mat):
    parts = []
    for x in (-w / 2, w / 2):
        for zz in (z, z + h):
            parts.append(rod("Cordón", (x, y0, zz), (x, y1, zz), .04, mat, 8))
    n = int((y1 - y0) / .6)
    for k in range(n + 1):
        y = y0 + (y1 - y0) * k / n
        for x in (-w / 2, w / 2):
            parts.append(rod("Montante", (x, y, z), (x, y, z + h), .025, mat, 6))
            if k < n:
                parts.append(rod("Diagonal", (x, y, z), (x, y + (y1 - y0) / n, z + h), .02, mat, 6))
    return merge("Celosía", parts)


def mobile_crane():
    _truck_cab("esmalte_amarillo", y0=-5.6, W=2.5, radius=.55)
    _chassis(-5.0,5.0,[(-4.6,False),(2.6,False),(4.0,False)],W=2.5,r=.55,paint="esmalte_amarillo")
    box("Plataforma", (0, 0, 1.30), (2.5, 9.0, .40), M("esmalte_amarillo"), bevel=.03)
    for y in (-2.0, 3.3):
        for s in (-1, 1):
            box("Brazo estabilizador", (s * 1.90, y, 1.15), (1.4, .25, .20), M("esmalte_amarillo"), bevel=.02)
            rod("Gato", (s * 2.55, y, 1.15), (s * 2.55, y, .10), .08, M("cromo"), 12)
            box("Zapata", (s * 2.55, y, .05), (.50, .50, .10), M("acero_grafito"), bevel=.01)
    lathe("Corona", [(0, 0), (1.0, 0), (1.0, .30), (0, .30)], M("pintura_antracita"), (0, 2.6, 1.50), segments=48)
    box("Superestructura", (0, 2.9, 2.20), (2.3, 2.6, 1.10), M("esmalte_amarillo"), bevel=.04)
    box("Contrapeso", (0, 4.3, 2.20), (2.2, .6, 1.0), M("pintura_antracita"), bevel=.04)
    box("Cabina de grúa", (-.85, 1.8, 2.50), (.75, 1.1, 1.50), M("esmalte_amarillo"), bevel=.04)
    box("Vidrio", (-.85, 1.24, 2.65), (.65, .01, 1.0), M("vidrio_negro"), bevel=.004)
    tilt = math.radians(32)
    d = Vector((0, -math.cos(tilt), math.sin(tilt)))
    base = Vector((0, 3.4, 2.6))
    for start, L, w in ((0,7.0,.80),(5.0,6.0,.66),(9.2,5.0,.52)):
        p = base+d*(start+L/2)
        sec = box("Pluma", tuple(p), (w, L, w), M("esmalte_amarillo"), bevel=.03)
        sec.rotation_euler.x = -tilt
        collar = box("Collar de guía telescópica", base+d*(start+L-.107),
                     (w+.075,.19,w+.075),M("acero_grafito"),bevel=.022)
        collar.rotation_euler.x = -tilt
    tip = base+d*14.2
    rod("Cable sobre pluma",base+d*1.20+Vector((0,0,.45)),tip+Vector((0,0,.16)),
        .011,M("acero_grafito"),10)
    rod("Cilindro de elevación", (0, 2.2, 1.8), tuple(base + d * 3.0 - Vector((0, 0, .3))), .14, M("cromo"), 16)
    cylinder("Polea", tuple(tip), .25, .20, M("acero_grafito"), 32, AXES["+x"], bevel=.02)
    rod("Cable", tuple(tip), (0, tip.y, 3.0), .012, M("acero_grafito"), 6)
    box("Aparejo", (0, tip.y, 2.8), (.4, .25, .5), M("esmalte_rojo"), bevel=.03)
    tube_path("Gancho", [(0, tip.y, 2.55), (0, tip.y, 2.30), (.15, tip.y, 2.22), (.22, tip.y, 2.35)], .04, M("acero_grafito"), vertices=10, bend=.06)


def fire_engine():
    red = "esmalte_rojo_liso"
    back = _truck_cab(red, y0=-4.4, crew=True, H=3.0, axle=1.1)
    _chassis(-3.8, 4.4, [(-3.3, False), (2.9, True)])
    box("Carrozado", (0, (back + .05 + 4.3) / 2, 1.85), (2.50, 4.3 - back - .05, 2.10), M(red), bevel=.03)
    doors = []
    for s in (-1, 1):
        for k in range(3):
            y = back + .55 + k * 1.2
            doors.append(box("Persiana de cajonera", (s * 1.253, y, 1.70), (.01, 1.05, 1.50), M("acero_cepillado"), bevel=.004))
            for j in range(10):
                doors.append(box("Lama", (s * 1.259, y, 1.0 + j * .15), (.004, 1.03, .012), M("acero_grafito"), bevel=0))
        _label("BOMBEROS", s * 1.262, -2.9, 1.65, .20, "esmalte_blanco", s)
        box("Franja reflectiva", (s * 1.255, -2.0, .90), (.006, 4.5, .10), M("esmalte_amarillo"), bevel=0)
    merge("Cajoneras", doors)
    box("Panel de bomba", (0, 4.35, 1.6), (2.2, .10, 1.2), M("acero_cepillado"), bevel=.01)
    for k in range(4):
        x = -.75+k*.5
        cylinder("Boca", (x,4.42,1.4), .07,.08, M("bronce"),24,AXES["+y"],bevel=.01)
        cylinder("Tapa roscada", (x,4.48,1.4), .066,.04,M("acero_grafito"),12,AXES["+y"],bevel=.005)
        rod("Palanca de válvula", (x,4.41,1.63),(x+.093,4.48,1.68),.013,M("esmalte_rojo_liso"),10)
        cylinder("Manómetro", (-.75 + k * .5, 4.405, 1.95), .06, .02, M("esmalte_blanco"), 24, AXES["+y"], bevel=.005)
        torus("Aro de manómetro", (x,4.416,1.95), .056,.006,M("acero_grafito"),"+y",32,8)
        angle = .55+k*.52
        rod("Aguja de manómetro", (x,4.418,1.95), (x+.041*math.cos(angle),4.418,1.95+.041*math.sin(angle)),
            .003,M("pintura_antracita"),8)["lod_drop"] = 2
    for y in (back + .5, 3.8):
        for s in (-1, 1):
            rod("Soporte de escalera", (s * .5, y, 2.9), (s * .5, y, 3.1), .03, M("acero_cepillado"), 8)
    for s in (-1, 1):
        rod("Larguero", (s * .25, back + .2, 3.15), (s * .25, 4.2, 3.15), .03, M("acero_cepillado"), 8)
    merge("Peldaños", [rod("Peldaño", (-.25, y, 3.15), (.25, y, 3.15), .015, M("acero_cepillado"), 8) for y in [back + .4 + k * .30 for k in range(12)]])
    torus("Manguera enrollada", (0, back + 1.0, 3.10), .40, .045, M("plastico_naranja"), "+z", 48, 8)
    _lightbar(0, -4.0, 3.06, 1.80, ("led_rojo", "led_rojo"))


def ladder_truck():
    red = "esmalte_rojo_liso"
    back = _truck_cab(red, y0=-5.4, crew=True, H=3.0, axle=1.2)
    _chassis(-4.8, 5.0, [(-4.2, False), (2.6, True), (3.9, True)])
    box("Carrozado", (0, (back + 5.0) / 2, 1.65), (2.50, 5.0 - back, 1.70), M(red), bevel=.03)
    for s in (-1, 1):
        _label("BOMBEROS", s * 1.262, -3.9, 1.65, .20, "esmalte_blanco", s)
        for y in (-.4, 4.4):
            box("Estabilizador", (s * 1.70, y, .90), (1.0, .30, .25), M(red), bevel=.02)
            rod("Gato", (s * 2.15, y, .90), (s * 2.15, y, .08), .07, M("cromo"), 12)
            box("Zapata", (s * 2.15, y, .04), (.45, .45, .08), M("acero_grafito"), bevel=.01)
    lathe("Torreta", [(0, 0), (.90, 0), (.90, .40), (.70, .55), (0, .55)], M("acero_cepillado"), (0, 3.6, 2.50), segments=48)
    tilt = math.radians(12)
    d = Vector((0, -math.cos(tilt), math.sin(tilt)))
    base = Vector((0, 3.6, 3.20))
    for k, (L, w) in enumerate(((8.5, 1.00), (8.0, .85))):
        p0 = base + d * (k * 1.0)
        p1 = p0 + d * L
        for s in (-1, 1):
            rod("Larguero de escalera", tuple(p0 + Vector((s * w / 2, 0, k * .12))), tuple(p1 + Vector((s * w / 2, 0, k * .12))), .045, M("acero_cepillado"), 10)
        n = int(L / .35)
        merge("Peldaños", [rod("Peldaño", tuple(p0 + d * (L * j / n) + Vector((-w / 2, 0, k * .12))), tuple(p0 + d * (L * j / n) + Vector((w / 2, 0, k * .12))), .018, M("acero_cepillado"), 6) for j in range(1, n)])
        for side in (-1,1):
            rail = Vector((side*w/2,0,k*.12+.28))
            rod("Cordón superior de escalera", p0+rail,p1+rail,.025,M("acero_cepillado"),10)
            diagonals = []
            for i in range(10):
                a = p0+d*(i*L/10)+rail-Vector((0,0,.28))
                b = p0+d*((i+1)*L/10)+rail
                diagonals.append(rod("Diagonal", a,b,.017,M("acero_cepillado"),8))
            merge("Celosía de escalera", diagonals)
    basket_center = base+d*9.05+Vector((0,-.39,.20))
    basket = box("Canasto portapersonas", basket_center, (1.16,.87,.82), M(red), bevel=.037)
    cut(basket,cutter_box(basket_center+Vector((0,0,.11)), (1.035,.75,.925)))
    box("Apoyo bajo canasto", basket_center+Vector((0,.20,-.33)), (.64,.75,.16),
        M("acero_grafito"), bevel=.024)
    _lightbar(0, -5.0, 3.06, 1.80, ("led_rojo", "led_rojo"))


# --------------------------------------------------------------------------- colectivos, tren y tranvía

def _bus_body(y0, y1, paint, H=3.0, W=2.55, zb=.30, front=True, rear=True, windows=True, doors=(), name="Carrocería", stripe="esmalte_blanco"):
    hw = W / 2
    st = []
    if front:
        st += [(y0, hw * .94, zb + .05, H - .25), (y0 + .12, hw, zb, H - .05)]
    else:
        st += [(y0, hw * .98, zb, H)]
    if rear:
        st += [(y1 - .12, hw, zb, H - .05), (y1, hw * .94, zb + .05, H - .20)]
    else:
        st += [(y1, hw * .98, zb, H)]
    body = _hull(name, st, M(paint), n=8, count=64)
    span = y1-y0
    rail = zb >= .9
    dark = M("plastico_negro")
    glass = M("vidrio_control_solar")
    belt, top = H-1.19, H-.43
    if windows:
        roof_inside = H-.274
        cut(body, cutter_box((0,(y0+y1)/2,(zb+.135+roof_inside)/2),
                            (W-.29,span-.34,roof_inside-zb-.135)))
        floor = zb+.16
        box("Piso antideslizante", (0,(y0+y1)/2,floor), (W-.22,span-.37,.055),
            M("caucho"), bevel=.012)
        seats, openings = [], []
        for i in range(max(1, int((span-2.6)/.86))):
            y = y0+1.60+i*.86
            for side in (-1, 1):
                if any(abs(y-dy) < .71 and side == ds for dy, ds in doors):
                    continue
                x = side*(hw-.39)
                seats.append(box("Banqueta", (x,y,floor+.46), (.62,.39,.105),
                                 M("lino_grafito"), bevel=.034))
                seats.append(box("Respaldo", (x,y+.21,floor+.70), (.62,.083,.54),
                                 M("lino_grafito"), bevel=.041))
        if seats:
            merge("Asientos inferiores", seats)["lod_drop"] = 2
        for side in (-1, 1):
            lo, hi = y0+(.96 if front else .25), y1-(.58 if rear else .24)
            edges = [lo]
            for door_y in sorted(y for y, s in doors if s == side):
                edges.extend((max(lo,door_y-.685),min(hi,door_y+.685)))
            edges.append(hi)
            for a,b in zip(edges[::2],edges[1::2]):
                if b-a < .33:
                    continue
                count = max(1, round((b-a)/(1.46 if rail else 1.30)))
                for i in range(count):
                    length = (b-a)/count
                    y = a+(i+.5)*length
                    height = top-belt
                    z = (top+belt)/2
                    openings.append(cutter_box((side*(hw-.038),y,z), (.33,length-.075,height-.072)))
                    box("Ventanilla laminada", (side*(hw-.021),y,z), (.012,length-.081,height-.077),
                        glass, bevel=.006)
                    p = [(side*(hw+.004),y+dy,z+dz) for dy,dz in
                         ((-length/2+.035,-height/2+.032),(length/2-.035,-height/2+.032),
                          (length/2-.035,height/2-.032),(-length/2+.035,height/2-.032))]
                    _seam("Burlete de ventanilla", p+[p[0]], .014, 3)
            box("Franja lateral", (side*(hw+.002),(y0+y1)/2,belt-.215),
                (.009,span-.65,.10), M(stripe), bevel=.003)
        if openings:
            cut(body, joined_cutter(openings))
    for y, s in doors:
        bottom, upper = zb+.20, H-.39
        zone = (bottom+upper)/2
        cut(body, cutter_box((s*(hw-.04),y,zone), (.36,1.26,upper-bottom)))
        for leaf in (-1,1):
            center = y+leaf*.315
            box("Zócalo de hoja", (s*(hw-.005),center,bottom+.16), (.042,.607,.32),
                M(paint), bevel=.009)
            window_bottom = bottom+.32
            box("Vidrio de puerta", (s*(hw-.012),center,(window_bottom+upper)/2),
                (.013,.575,upper-window_bottom), glass, bevel=.006)
        for yy in (y-.625,y,y+.625):
            box("Parante de puerta", (s*(hw+.002),yy,zone), (.038,.046,upper-bottom), dark, bevel=.009)
        for z in (bottom,upper):
            box("Umbral de puerta", (s*(hw-.001),y,z), (.078,1.28,.043), dark, bevel=.008)
    if front:
        base = H-1.62
        cap = H-.55
        cut(body,cutter_box((0,y0+.08,(base+cap)/2), (W*.84,.51,cap-base)))
        pane = [(-W*.417,y0-.018,base),(W*.417,y0-.018,base),
                (W*.417,y0+.040,cap),(-W*.417,y0+.040,cap)]
        _panel("Parabrisas",pane,glass,.009)
        _seam("Burlete frontal",pane+[pane[0]],.029,3)
        _wipers(0,y0-.039,base+.06,W*.89,slope=.056)
        box("Tablero de conductor", (0,y0+.245,base-.062), (W*.82,.391,.17), dark, bevel=.034)
        box("Asiento de conductor", (.61,y0+.72,base-.18), (.44,.43,.12), M("lino_grafito"), bevel=.022)
        box("Respaldo de conductor", (.61,y0+.90,base+.02), (.41,.1,.47), M("lino_grafito"), bevel=.029)
        torus("Volante de conductor", (.61,y0+.44,base+.15), .205,.02,dark,"+z",32,8)
        box("Cartel de destino", (0,y0-.018,H-.18), (W*.80,.079,.225), M("vidrio_negro"), bevel=.017)
        for sd in (-1, 1):
            box("Cuerpo de óptica", (sd*hw*.78,y0-.013,zb+.42), (.39,.064,.179), dark, bevel=.027)
            for offset in (-.061,.061):
                center = (sd*hw*.757+offset,y0-.049,zb+.427)
                torus("Cerco de óptica", center,.051,.006,M("cromo"),"+y",28,6)
                cylinder("Faro de colectivo", center,.045,.018,M("difusor_frio"),24,AXES["+y"],bevel=.004)
            box("Piloto de giro", (sd*hw*.893,y0-.045,zb+.427), (.065,.021,.108), M("led_ambar"), bevel=.012)
            tube_path("Brazo de espejo", [(sd * hw * .9, y0 + .2, H - .4), (sd * (hw + .30), y0 - .25, H - .5), (sd * (hw + .30), y0 - .35, H - .9)], .02, M("pintura_antracita"), vertices=8, bend=.1)
            box("Espejo", (sd * (hw + .30), y0 - .38, H - 1.11), (.191, .091, .465), M("plastico_negro"), bevel=.033)
            for dz, height in ((.07,.28),(-.142,.116)):
                box("Cristal convexo", (sd*(hw+.30), y0-.332, H-1.11+dz), (.158,.012,height), M("cromo"), bevel=.005)
        box("Paragolpes", (0, y0 - .03, .45), (W, .10, .25), M("pintura_antracita"), bevel=.03)
    if rear:
        for sd in (-1, 1):
            box("Luz trasera", (sd * hw * .82, y1 + .005, .90), (.15, .03, .45), M("led_rojo"), bevel=.01)
            box("Luz de reversa", (sd*hw*.82,y1+.023,.81), (.114,.014,.06), M("difusor"), bevel=.008)
        box("Paragolpes", (0, y1 + .03, .45), (W, .10, .25), M("pintura_antracita"), bevel=.03)
        box("Ventana trasera", (0, y1 + .002, H - .9), (W * .7, .01, .8), M("vidrio_negro"), bevel=.01)
        _front_grille(y1+.021,zb+.56,W*.45,.40,7,front=1)
    return body


def _bus_wheels(ys, W=2.55, r=.50):
    for y in ys:
        for s in (-1, 1):
            wheel("Rueda", (s * (W / 2 - .30), y, r), r, .30, rim="acero_cepillado", spokes=8, outer=s)
            box("Faldón de rueda", (s*(W/2-.30),y+r+.12,r*.89), (.37,.029,.39), M("caucho"), bevel=.008)
        rod("Eje", (-W/2+.30,y,r),(W/2-.30,y,r), .072, M("acero_grafito"), 16)


def city_bus():
    L = 12.12
    body = _bus_body(-L / 2, L / 2, "esmalte_azul", doors=((-L / 2 + 1.1, -1), (-.5, -1)))
    arches = [cylinder("Cortador", (s * 1.30, y, .50), .56, .60, M("esmalte_azul"), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in (-L / 2 + 2.6, L / 2 - 3.0)]
    CUTTERS.extend(arches)
    cut(body, joined_cutter(arches))
    _bus_wheels((-L / 2 + 2.6, L / 2 - 3.0))
    text_mesh("Destino", "152  CENTRO", (0, -L / 2 - .033, 2.82), .12, M("led_ambar"), rotation=(math.pi / 2, 0, 0), depth=.001)
    _plate(0, -L / 2 - .085, .45, "AA 152 CL")
    _plate(0, L / 2 + .085, .45, "AA 152 CL", facing=1)
    box("Carcasa HVAC", (0, 1.0, 3.10), (2.0, 3.0, .248), M("esmalte_blanco"), bevel=.069)
    for y in (.35,1.06,1.77):
        cylinder("Ventilador de techo", (0,y,3.222), .293,.029,M("acero_grafito"),36,bevel=.007)
        for radius in (.086,.15,.214,.274):
            torus("Rejilla concéntrica", (0,y,3.242), radius,.006,M("acero_cepillado"),"+z",36,6)["lod_drop"] = 2
        for angle in (0,math.pi/3,2*math.pi/3):
            dx,dy = .29*math.cos(angle), .29*math.sin(angle)
            rod("Protector del ventilador", (-dx,y-dy,3.24), (dx,y+dy,3.24), .007,M("acero_cepillado"),8)


def articulated_bus():
    body1 = _bus_body(-9.0, -.6, "pintura_verde", rear=False, doors=((-7.9, -1), (-3.4, -1)), name="Módulo delantero")
    body2 = _bus_body(.6, 9.0, "pintura_verde", front=False, doors=((3.0, -1),), name="Módulo trasero")
    arches = [cylinder("Cortador", (s * 1.30, y, .50), .56, .60, M("pintura_verde"), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in (-6.4, -1.8)]
    CUTTERS.extend(arches)
    cut(body1, joined_cutter(arches))
    arches = [cylinder("Cortador", (s * 1.30, y, .50), .56, .60, M("pintura_verde"), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in (6.0,)]
    CUTTERS.extend(arches)
    cut(body2, joined_cutter(arches))
    _bus_wheels((-6.4, -1.8, 6.0))
    bellows = [loft("Fuelle", [(0, -1.55, -.6, 1.22, 1.30, 8), (0, -1.55, .6, 1.22, 1.30, 8)], M("caucho"), count=64)]
    bellows[0].rotation_euler.x = -math.pi / 2
    bellows[0].location = (0, 0, 0)
    for k in range(9):
        ring = loft("Pliegue", [(0, -1.55, -.6 + k * .15 - .015, 1.25, 1.33, 8), (0, -1.55, -.6 + k * .15 + .015, 1.25, 1.33, 8)], M("caucho"), count=64)
        ring.rotation_euler.x = -math.pi / 2
    text_mesh("Destino", "METROBÚS  60", (0, -9.033, 2.82), .12, M("led_ambar"), rotation=(math.pi / 2, 0, 0), depth=.001)
    _plate(0, -9.085, .45, "AA 600 MB")


def double_decker():
    L, H = 11.0, 4.20
    body = _bus_body(-L / 2, L / 2, "esmalte_rojo", H=2.60, doors=((-L / 2 + 1.1, -1),), name="Planta baja")
    arches = [cylinder("Cortador", (s * 1.30, y, .50), .56, .60, M("esmalte_rojo"), 48, AXES["+x"], bevel=0) for s in (-1, 1) for y in (-L / 2 + 2.4, L / 2 - 2.6)]
    CUTTERS.extend(arches)
    cut(body, joined_cutter(arches))
    _bus_wheels((-L / 2 + 2.4, L / 2 - 2.6))
    upper = box("Piso superior", (0, 0, 3.05), (2.55, L, .90), M("esmalte_rojo"), bevel=.04)
    cut(upper, cutter_box((0, 0, 3.40), (2.40, L - .15, .80)))
    cut(upper, cutter_box((-.71,4.17,2.79), (.79,2.03,.60)))
    cut(body, cutter_box((-.71,4.17,2.53), (.79,2.03,.38)))
    for i in range(12):
        z = .55+(i+1)*.195
        box("Peldaño antideslizante", (-.71,5.06-i*.169,z), (.70,.183,.071), M("acero_grafito"), bevel=.008)
    tube_path("Pasamanos de escalera", [(-.30,5.08,1.49),(-.30,3.24,3.67),
              (-.30,2.87,3.67)], .028, M("acero_cepillado"), vertices=12, bend=.06)
    for s in (-1, 1):
        rod("Pasamanos", (s * 1.22, -L / 2 + .2, 3.75), (s * 1.22, L / 2 - .2, 3.75), .025, M("cromo"), 10)
        for y in [-L / 2 + .3 + k * 1.0 for k in range(11)]:
            rod("Parante", (s * 1.22, y, 3.50), (s * 1.22, y, 3.75), .02, M("cromo"), 8)
        _label("CITY TOUR", s * 1.28, 0, 3.0, .32, "esmalte_amarillo", s)
    seats = []
    for y in [-L / 2 + 1.0 + k * .80 for k in range(12)]:
        for x in (-.75, -.30, .30, .75):
            if x < 0 and y > 2.91:
                continue
            seats.append(box("Asiento", (x, y, 3.0), (.42, .45, .08), M("plastico_azul"), bevel=.02))
            seats.append(box("Respaldo", (x, y + .20, 3.30), (.42, .06, .50), M("plastico_azul"), bevel=.02))
    merge("Asientos", seats)
    text_mesh("Destino", "PASEO TURÍSTICO", (0, -L / 2 - .033, 2.42), .10, M("led_ambar"), rotation=(math.pi / 2, 0, 0), depth=.001)
    _plate(0, -L / 2 - .085, .45, "AB 200 TR")


def _bogie(y, gauge=1.435, r=.46, axles=2, span=2.5):
    parts = [box("Bastidor central de bogie", (0,y,r+.19), (gauge+.17,span+.64,.22),
                 M("pintura_antracita"), bevel=.038)]
    for k in range(axles):
        yy = y - span / 2 + k * span / max(1, axles - 1)
        for s in (-1, 1):
            axis = "+x" if s > 0 else "-x"
            parts.append(lathe("Rueda con pestaña interior", [(0,-.072),(r+.028,-.072),(r+.028,-.046),
                         (r,-.027),(r*.993,.071),(r*.91,.075),(r*.83,.045),(0,.045)],
                         M("acero_grafito"), (s*gauge/2,yy,r), axis, 52))
            parts.append(cylinder("Caja de grasa de eje", (s*(gauge/2+.16),yy,r), .153,.132,
                                  M("acero_cepillado"), 28, AXES["+x"], bevel=.018))
            parts.append(box("Guía de caja de grasa", (s*(gauge/2+.121),yy,r+.13), (.13,.43,.19),
                             M("acero_grafito"), bevel=.019))
            parts.append(cylinder("Tapa de inspección", (s*(gauge/2+.232),yy,r), .109,.021,
                                  M("pintura_antracita"), 28, AXES["+x"], bevel=.004))
            for angle in range(0, 360, 60):
                t = math.radians(angle)
                parts.append(cylinder("Perno de caja", (s*(gauge/2+.244), yy+.083*math.cos(t), r+.083*math.sin(t)),
                                      .013,.016,M("acero_cepillado"),6,AXES["+x"],bevel=0))
        parts.append(rod("Eje", (-gauge / 2, yy, r), (gauge / 2, yy, r), .08, M("acero_grafito"), 12))
    for s in (-1, 1):
        x = s*(gauge/2+.083)
        parts.append(box("Larguero de bogie", (x,y,r+.285), (.19,span+.52,.198),
                         M("acero_grafito"), bevel=.034))
        spring = [(x+.087*math.cos(i*math.tau/12),y+.087*math.sin(i*math.tau/12),r+.37+i*.0038)
                  for i in range(73)]
        tube_path("Resorte de suspensión", spring,.014,M("acero_grafito"),vertices=8,bend=0)["lod_drop"] = 2
        rod("Amortiguador", (x,y+.31,r+.365),(x,y+.37,r+.65), .036, M("acero_cepillado"), 16)
    return merge("Bogie", parts)


def rail_coach():
    L, W, H = 20.0, 2.90, 4.0
    body = _bus_body(-L / 2 + .3, L / 2 - .3, "chapa_prepintada", H=H, W=W, zb=1.10, front=False, rear=False, doors=((-L / 2 + 1.5, -1), (-L / 2 + 1.5, 1), (L / 2 - 1.5, -1), (L / 2 - 1.5, 1)), stripe="esmalte_azul")
    roof = _hull("Techo", [(-L / 2 + .3, W / 2 * .9, H - .1, H + .25), (L / 2 - .3, W / 2 * .9, H - .1, H + .25)], M("acero_galvanizado"), n=2.5)
    for y in (-L / 2 + 3.5, L / 2 - 3.5):
        _bogie(y)
    for s in (-1, 1):
        z0, z1 = sorted((s * (L / 2 - .3), s * (L / 2 + .1)))
        loft("Fuelle", [(0, -2.4, z0, 1.1, 1.3, 6), (0, -2.4, z1, 1.1, 1.3, 6)], M("caucho"), count=48).rotation_euler.x = -math.pi / 2
        box("Enganche", (0, s * (L / 2 + .1), 1.05), (.30, .40, .30), M("acero_grafito"), bevel=.02)
        _label("2104", s * (W / 2 + .006), 0, 1.6, .20, "esmalte_blanco", s)


def locomotive():
    L, W = 18.0, 3.0
    box("Bastidor", (0, 0, 1.35), (W, L, .40), M("pintura_antracita"), bevel=.03)
    for y in (-L / 2 + 3.2, L / 2 - 3.2):
        _bogie(y, axles=3, span=3.6, r=.52)
    cab = _hull("Cabina", [(-L / 2 + .2, W / 2 * .92, 1.55, 3.6), (-L / 2 + .7, W / 2, 1.55, 4.1), (-L / 2 + 3.3, W / 2, 1.55, 4.15)], M("esmalte_amarillo"), n=8)
    for x in (-.625,.625):
        pane = [(x-.59,-8.838,3.055),(x+.59,-8.838,3.055),
                (x+.59,-8.605,3.737),(x-.59,-8.605,3.737)]
        _panel("Parabrisas de locomotora",pane,M("vidrio_negro"),.009)
        _seam("Junta de parabrisas",pane+[pane[0]],.022,3)
    _wipers(0,-8.862,3.11,2.4,slope=.32)
    hood = box("Capó", (0, 1.9, 2.75), (W - .70, L - 6.4, 2.40), M("esmalte_azul"), bevel=.06)
    for s in (-1, 1):
        merge("Ventilaciones", [box("Rejilla", (s * (W / 2 - .348), y, 3.0), (.01, .80, 1.2), M("acero_grafito"), bevel=.003) for y in (-2.0, 0.0, 2.0, 4.0)])
        louvres = [box("Celosía", (s*(W/2-.334),y,z), (.025,.745,.023),
                       M("esmalte_azul"), bevel=.004) for y in (-2,0,2,4)
                   for z in (2.55,2.67,2.79,2.91,3.03,3.15,3.27,3.39)]
        merge("Lamas laterales",louvres)["lod_drop"] = 2
        rod("Baranda", (s * (W / 2 - .05), -L / 2 + 3.4, 2.65), (s * (W / 2 - .05), L / 2 - .3, 2.65), .02, M("esmalte_amarillo"), 8)
        for y in [-L / 2 + 3.4 + k * 1.6 for k in range(10)]:
            rod("Parante", (s * (W / 2 - .05), y, 1.55), (s * (W / 2 - .05), y, 2.65), .018, M("esmalte_amarillo"), 8)
        box("Ventanilla", (s * (W / 2 + .001), -L / 2 + 1.8, 3.30), (.012, 1.0, .70), M("vidrio_negro"), bevel=.01)
        box("Faro", (s * .9, -L / 2 + .2, 2.0), (.25, .04, .20), M("difusor_frio"), bevel=.02)
        _label("6020", s * (W / 2 - .34), 2.0, 2.0, .30, "esmalte_amarillo", s)
    box("Faro superior", (0, -L / 2 + .25, 3.95), (.40, .04, .15), M("difusor_frio"), bevel=.02)
    for k in range(3):
        cylinder("Ventilador", (0, 2.0 + k * 2.0, 3.97), .55, .05, M("acero_grafito"), 40, bevel=.01)
    for s in (-1, 1):
        box("Enganche", (0, s * (L / 2 + .15), 1.05), (.30, .40, .30), M("acero_grafito"), bevel=.02)
        box("Quitapiedras", (0, s * (L / 2 + .05), .55), (W - .3, .10, .45), M("pintura_antracita"), bevel=.02)


def tram():
    L1 = 13.0
    doors = [(y,side) for y in (-10,-5.5,4.5,9.0) for side in (-1,1)]
    b1 = _bus_body(-L1,-.4,"esmalte_blanco",H=3.40,zb=.35,front=False,rear=False,
                   doors=tuple(d for d in doors if d[0] < 0),name="Módulo 1",stripe="esmalte_rojo")
    b2 = _bus_body(.4,L1,"esmalte_blanco",H=3.40,zb=.35,front=False,rear=False,
                   doors=tuple(d for d in doors if d[0] > 0),name="Módulo 2",stripe="esmalte_rojo")
    for y in (-L1 + 2.0, -3.0, 3.0, L1 - 2.0):
        _bogie(y, axles=2, span=1.8, r=.33)
    for body, y, end in ((b1,-L1,-1),(b2,L1,1)):
        cut(body,cutter_box((0,y-end*.133,2.117),(2.02,.46,1.27)))
        pane = [(-1.0,y+end*.088,1.481),(1.0,y+end*.088,1.481),
                (.934,y-end*.011,2.746),(-.934,y-end*.011,2.746)]
        _panel("Parabrisas de tranvía",pane,M("vidrio_control_solar"),.011)
        _seam("Burlete de tranvía",pane+[pane[0]],.042,3)
        box("Tablero frontal", (0,y-end*.34,1.49),(2.04,.42,.134),M("plastico_negro"),bevel=.032)
        box("Letrero de ruta", (0,y+end*.031,2.972),(1.60,.084,.214),M("vidrio_negro"),bevel=.024)
        text_mesh("Itinerario","T2  CENTRO", (0,y+end*.074,2.97), .112, M("led_ambar"),
                  rotation=(math.pi/2,0,0 if end < 0 else math.pi),depth=.001)
        _plate(0,y+end*.081,.59,"T 021",facing=end,w=.34,h=.11)
        for side in (-1,1):
            box("Faro", (side*.94,y+end*.038,1.039),(.236,.071,.147),M("difusor_frio"),bevel=.026)
            box("Piloto de señal ferroviaria", (side*.90,y+end*.033,.827), (.19,.043,.087),
                M("led_rojo"), bevel=.015)
    for y, body in ((-11,b1),(-3,b1),(3,b2),(11,b2)):
        cut(body,cutter_box((0,y,.40),(1.76,2.54,.96)))
    loft("Fuelle", [(0, -1.75, -.4, 1.2, 1.45, 8), (0, -1.75, .4, 1.2, 1.45, 8)], M("caucho"), count=48).rotation_euler.x = -math.pi / 2
    box("Equipos de techo", (0, -6.0, 3.55), (1.8, 4.0, .30), M("esmalte_blanco"), bevel=.04)
    base = Vector((0, -6.0, 3.70))
    rod("Brazo inferior", tuple(base), tuple(base + Vector((0, .8, .9))), .03, M("acero_grafito"), 8)
    rod("Brazo superior", tuple(base + Vector((0, .8, .9))), tuple(base + Vector((0, 0, 1.7))), .025, M("acero_grafito"), 8)
    box("Frotador", tuple(base + Vector((0, 0, 1.72))), (1.4, .06, .04), M("acero_grafito"), bevel=.01)
    for x in (-.31,.31):
        for dz in (0,.04,.08):
            cylinder("Disco aislante", (x,-6.0,3.72+dz), .085,.024,
                     M("plastico_blanco_liso"), 24, bevel=.006)
    for y in (-7.28,-4.74):
        for x in (-.85,.85):
            box("Rejilla de climatización", (x,y,3.706), (.39,.53,.021), M("acero_grafito"), bevel=.011)
    text_mesh("Destino", "TRANVÍA  ESTE", (0, -L1 - .033, 3.22), .12, M("led_ambar"), rotation=(math.pi / 2, 0, 0), depth=.001)


# --------------------------------------------------------------------------- bicicletas, patinetes y motos

def _bike_frame(rear, front, seat_h, mat, bb=None, r=.33):
    """Cuadro diamante: rear/front = (y, z) de los ejes; devuelve posiciones útiles."""
    ry, rz = rear
    fy, fz = front
    bb = bb or (ry - (ry - fy) * .42, r * .9)
    st = (bb[0] + .10, seat_h)
    ht = (fy + .12, seat_h + .05)
    htb = (fy + .08, seat_h - .18)
    parts = [rod("Tubo", (0, *bb), (0, *st), .016, mat, 10), rod("Tubo", (0, *st), (0, *ht), .016, mat, 10),
             rod("Tubo", (0, *bb), (0, *htb), .019, mat, 10), rod("Tubo", (0, *ht), (0, *htb), .02, mat, 10)]
    for s in (-1, 1):
        parts.append(rod("Vaina", (s * .05, ry, rz), (s * .02, *bb), .010, mat, 8))
        parts.append(rod("Tirante", (s * .05, ry, rz), (s * .02, *st), .009, mat, 8))
        parts.append(rod("Horquilla", (s * .05, fy, fz), (s * .02, *htb), .012, mat, 8))
    return merge("Cuadro", parts), bb, st, ht


def _cranks(bb, mat, rear):
    y, z = bb
    parts = [torus("Plato", (.06, y, z), .09, .006, M("acero_grafito"), "+x", 32, 6)]
    parts.append(rod("Eje de pedalier", (-.083,y,z), (.083,y,z), .016, M("acero_cepillado"), 16))
    for i in range(5):
        t = math.tau*i/5
        parts.append(rod("Araña del plato", (.06,y,z), (.06,y+.09*math.cos(t),z+.09*math.sin(t)),
                         .007, mat, 8))
    ry, rz = rear
    parts.append(cylinder("Piñón", (.06,ry,rz), .044,.009,M("acero_cepillado"),32,AXES["+x"]))
    parts.append(rod("Eje de piñón", (0,ry,rz), (.069,ry,rz), .009,M("acero_grafito"),12))
    for side in (-1,1):
        parts.append(rod("Cadena", (.06,y,z+side*.092), (.06,ry,rz+side*.044), .004,M("acero_grafito"),8))
    for s in (-1, 1):
        p = Vector((s * .08, y + s * .14, z - s * .05))
        parts.append(rod("Biela", (s * .08, y, z), tuple(p), .010, M("acero_grafito"), 8))
        parts.append(box("Pedal", tuple(p + Vector((s * .05, 0, 0))), (.09, .06, .02), M("plastico_negro"), bevel=.006))
    return merge("Bielas", parts)


def _saddle(y, z, mat="plastico_negro"):
    s = loft("Asiento", [(0, y, z, .07, .13, 2.5), (0, y, z + .04, .08, .14, 2.5), (0, y, z + .055, .05, .12, 2)], M(mat), count=24)
    return s


def _handlebar(y, z, w, mat):
    parts = [rod("Manubrio", (-w / 2, y, z), (w / 2, y, z), .011, mat, 10)]
    for s in (-1, 1):
        profile = [(0,0), (.019,0), (.019,.006), (.015,.008)]
        for i in range(10):
            d = .009+i*.008
            profile.extend([(.016,d), (.016,d+.004), (.0148,d+.005)])
        profile.extend([(.016,.091), (.018,.095), (.017,.10), (0,.10)])
        parts.append(lathe("Puño estriado", profile, M("caucho"), (s*w/2,y,z), "+x" if s > 0 else "-x", 16))
        parts.append(cylinder("Anillo de cierre", (s*(w/2-.004),y,z), .015,.009,
                              M("acero_cepillado"),16,AXES["+x"],bevel=.001))
    return merge("Manubrio", parts)


def _fender(name, c, radius, width, material, start=38, end=154):
    x,y,z=c
    vertices, faces = [], []
    for i in range(19):
        t = math.radians(start+(end-start)*i/18)
        for j in range(7):
            u = (j-3)/3
            rr = radius-abs(u)**3*width*.17
            vertices.append((x+u*width/2,y+rr*math.cos(t),z+rr*math.sin(t)))
    for i in range(18):
        for j in range(6):
            k = i*7+j
            faces.append((k,k+7,k+8,k+1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material)
    solid = obj.modifiers.new("Espesor de guardabarros","SOLIDIFY")
    solid.thickness = .0035
    obj["soft"] = True
    return obj


def _brake_cable(points):
    tube_path("Funda de cable de freno", points,.004,M("caucho"),
              vertices=8,bend=.04)["lod_drop"] = 2


def kids_bike():
    r = .21
    color = M("esmalte_azul")
    rear, front = (.34, r), (-.38, r)
    spoke_wheel("Rueda trasera", (0, rear[0], r), r, .045, n=20)
    spoke_wheel("Rueda delantera", (0, front[0], r), r, .045, n=20)
    frame, bb, st, ht = _bike_frame(rear, front, .52, color, bb=(.0, .17))
    _cranks(bb, color, rear)
    _saddle(st[0] + .02, .56)
    rod("Caño de asiento", (0, st[0], st[1]), (0, st[0] + .02, .56), .012, M("cromo"), 8)
    rod("Potencia", (0, ht[0], ht[1]), (0, ht[0] - .02, .66), .012, M("cromo"), 8)
    _handlebar(ht[0] - .04, .66, .48, M("cromo"))
    for s in (-1, 1):
        y = rear[0]+.03
        tube_path("Soporte de rueditas", [(s*.05,rear[0],r),(s*.15,rear[0]+.012,.16),
                  (s*.17,y,.07)], .009, M("acero_grafito"), vertices=10, bend=.026)
        spoke_wheel("Rueditas", (s*.20,y,.07), .07,.03,n=8)
        rod("Pasador de ruedita", (s*.158,y,.07),(s*.228,y,.07), .008,M("acero_cepillado"),12)
    for y in (rear[0],front[0]):
        _fender("Guardabarros", (0,y,r), r+.019,.066,M("plastico_blanco_liso"))
    basket = M("plastico_blanco_liso")
    lathe("Fondo de canasto", [(0,0),(.091,0),(.091,.014),(0,.014)],
          basket, (0,front[0]-.06,.584), segments=32)
    torus("Borde de canasto", (0,front[0]-.06,.715), .119,.009,basket,"+z",44,8)
    bars = []
    for k in range(24):
        t = k*math.tau/24
        bars.append(rod("Varilla", (.09*math.cos(t),front[0]-.06+.09*math.sin(t),.588),
                        (.119*math.cos(t),front[0]-.06+.119*math.sin(t),.714),.004,basket,6))
    merge("Varillas de canasto", bars)["lod_drop"] = 2
    for z, radius in ((.628,.098),(.669,.109)):
        torus("Aro de canasto", (0,front[0]-.06,z),radius,.005,basket,"+z",40,6)
    rod("Soporte del canasto", (0,ht[0],ht[1]), (0,front[0]+.022,.609), .009,M("acero_grafito"),10)
    _brake_cable([(-.17,ht[0]-.061,.656),(-.045,ht[0]-.12,.581),
                  (-.022,ht[0]-.031,.47),(-.027,front[0]+.02,.36)])


def kick_scooter():
    alu = M("acero_cepillado")
    box("Plataforma", (0, 0, .09), (.12, .55, .025), alu, bevel=.006)
    box("Lija", (0, .02, .1035), (.11, .45, .002), M("caucho"), bevel=0)
    for y in (-.33, .33):
        torus("Banda de poliuretano", (0,y,.06), .053,.007,M("caucho"),"+x",44,8)
        cylinder("Rueda", (0, y, .06), .06, .025, M("plastico_azul"), 32, AXES["+x"], bevel=.006)
        cylinder("Rulemán", (0, y, .06), .02, .03, M("cromo"), 16, AXES["+x"], bevel=.002)
    tube_path("Cuello", [(0, -.27, .09), (0, -.33, .12), (0, -.36, .20)], .015, alu, vertices=8, bend=.03)
    rod("Columna", (0, -.36, .20), (0, -.38, .78), .016, alu, 12)
    _handlebar(-.38, .78, .36, alu)
    for s in (-1, 1):
        rod("Horquilla", (s * .02, -.36, .20), (s * .02, -.33, .06), .007, alu, 6)
    _fender("Freno de pie", (0,.33,.06), .073,.047,M("plastico_negro"),22,153)
    box("Abrazadera de plegado", (0,-.315,.148),(.056,.078,.073),M("acero_grafito"),bevel=.009)
    cylinder("Perno de plegado", (0,-.316,.152),.013,.068,M("acero_cepillado"),16,AXES["+x"],bevel=.003)
    box("Pestaña de retén", (.037,-.313,.170),(.018,.045,.023),M("plastico_azul"),bevel=.006)
    for y in (-.207,.223):
        cylinder("Tornillo avellanado", (0,y,.105),.0065,.0025,M("acero_grafito"),12,bevel=0)


def tricycle():
    red = M("esmalte_rojo")
    spoke_wheel("Rueda delantera", (0, -.30, .22), .22, .04, n=16)
    for s in (-1, 1):
        cylinder("Rueda trasera", (s * .25, .30, .13), .13, .05, M("caucho"), 32, AXES["+x"], bevel=.01)
        cylinder("Llanta", (s * .25, .30, .13), .08, .055, M("plastico_blanco_liso"), 24, AXES["+x"], bevel=.004)
    rod("Eje trasero", (-.25, .30, .13), (.25, .30, .13), .012, M("cromo"), 8)
    tube_path("Cuadro", [(0, .30, .20), (0, .05, .30), (0, -.22, .45)], .022, red, vertices=10, bend=.08)
    for s in (-1, 1):
        rod("Horquilla", (s * .03, -.30, .22), (s * .02, -.22, .45), .011, red, 8)
        p = Vector((s * .08, -.30 + s * .05, .22 - s * .07))
        rod("Biela", (s * .05, -.30, .22), tuple(p), .009, M("cromo"), 6)
        box("Pedal", tuple(p + Vector((s * .03, 0, 0))), (.05, .04, .015), M("plastico_negro"), bevel=.004)
    _saddle(.10, .36)
    rod("Potencia", (0, -.22, .45), (0, -.24, .58), .012, red, 8)
    _handlebar(-.24, .58, .36, red)
    basket = box("Canasto trasero", (0,.38,.30), (.30,.18,.12), M("plastico_blanco_liso"), bevel=.019)
    cut(basket,cutter_box((0,.38,.329),(.268,.148,.116)))
    for x in (-.104,.104):
        rod("Soporte de canasto", (0,.24,.216),(x,.39,.248), .012,red,10)
    _fender("Guardabarros delantero", (0,-.30,.22),.241,.066,red,48,149)
    box("Reflector trasero", (0,.472,.325), (.058,.011,.035), M("led_rojo"), bevel=.006)


def _moto(paint, kind="calle"):
    r = .30
    rear, front = .65, -.72
    spoke_wheel("Rueda trasera", (0, rear, r), r, .10, rim="acero_grafito", n=6)
    spoke_wheel("Rueda delantera", (0, front, r), r, .085, rim="acero_grafito", n=6)
    lathe("Disco de freno", [(.06, 0), (.13, 0), (.13, .005), (.06, .005)], M("cromo"), (.05, front, r), "+x", 32, closed=True)
    for s in (-1, 1):
        rod("Barral", (s * .09, front + .02, r), (s * .09, front + .22, .92), .022, M("cromo"), 12)
        rod("Basculante", (s * .10, rear, r), (s * .10, .10, .42), .022, M("pintura_antracita"), 10)
        box("Estribo de motorista", (s*.188,.023,.384), (.101,.054,.028), M("caucho"), bevel=.007)
        box("Soporte de estribo", (s*.134,.035,.394), (.073,.052,.046), M("acero_grafito"), bevel=.010)
    box("Pinza de freno", (.064,front-.094,r+.079), (.043,.067,.078), M("acero_grafito"), bevel=.012)
    rod("Amortiguador", (.10, .50, .40), (.08, .30, .72), .025, M("esmalte_rojo"), 10)
    box("Motor", (0, -.05, .42), (.28, .45, .30), M("acero_grafito"), bevel=.05)
    box("Tapa de motor", (.15, -.05, .42), (.02, .30, .22), M("acero_cepillado"), bevel=.03)
    cylinder("Cárter circular", (.165,-.05,.42), .098,.026,M("acero_grafito"),36,AXES["+x"],bevel=.007)
    for i in range(8):
        angle = math.tau*i/8
        cylinder("Tornillo de cárter", (.179,-.05+.08*math.cos(angle),.42+.08*math.sin(angle)),
                 .006,.007,M("acero_cepillado"),6,AXES["+x"],bevel=.001)["lod_drop"] = 2
    block = box("Cilindro del motor", (0,-.135,.553), (.22,.21,.255),M("acero_grafito"),bevel=.016)
    block.rotation_euler.x = -.17
    fins = [box("Aleta de refrigeración", (0,-.125-.004*i,.478+.025*i), (.243,.238,.010),
                M("acero_cepillado"),bevel=.003) for i in range(7)]
    merge("Aletas de cilindro",fins)["lod_drop"] = 2
    tube_path("Cuadro", [(0, -.52, .98), (0, -.10, .78), (0, .30, .72), (0, .55, .80)], .03, M("pintura_antracita"), vertices=10, bend=.15)
    tube_path("Cuadro inferior", [(0, -.52, .95), (0, -.30, .45), (0, .05, .30)], .025, M("pintura_antracita"), vertices=10, bend=.12)
    tank = loft("Tanque", [(0, 0, 0, .14, .22, 2.4), (0, -.02, .14, .16, .24, 2.4), (0, -.04, .22, .12, .18, 2.2)], M(paint), count=32)
    tank.location = (0, -.28, .80)
    cylinder("Tapón de combustible", (0,-.32,1.027), .038,.015, M("acero_cepillado"),24,bevel=.004)
    _hull("Asiento", [(-.05, .14, .82, .92), (.20, .15, .82, .93), (.55, .11, .84, .95), (.70, .08, .86, .93)], M("plastico_negro"), n=2.6, count=32)
    _hull("Cola", [(.50, .11, .78, .86), (.85, .07, .82, .90)], M(paint), n=3, count=24)
    box("Luz trasera", (0, .86, .86), (.10, .03, .05), M("led_rojo"), bevel=.01)
    tube_path("Escape", [(-.12, -.20, .30), (-.15, .10, .30), (-.16, .60, .45)], .04, M("cromo"), vertices=12, bend=.1)
    lathe("Silenciador", [(0, 0), (.06, 0), (.06, .35), (.045, .40), (0, .40)], M("cromo"), (-.16, .45, .42), "+y", 24).rotation_euler.x = math.radians(-80)
    rod("Potencia", (0, front + .22, .92), (0, front + .24, 1.02), .03, M("acero_grafito"), 10)
    _handlebar(front + .26, 1.05, .70, M("acero_grafito"))
    lathe("Faro", [(0, 0), (.09, 0), (.10, .08), (0, .09)], M("cromo"), (0, front + .10, .98), "-y", 32)
    lathe("Vidrio de faro", [(0, 0), (.085, 0), (.085, .004), (0, .006)], M("difusor_frio"), (0, front + .01, .98), "-y", 32)
    for s in (-1, 1):
        tube_path("Espejo", [(s * .25, front + .26, 1.05), (s * .30, front + .26, 1.25)], .007, M("acero_grafito"), vertices=6, bend=.02)
        cylinder("Luna", (s * .30, front + .26, 1.30), .05, .02, M("espejo"), 24, AXES["-y"], bevel=.006)
    _fender("Guardabarros delantero", (0,front,r),.344,.13,M(paint),29,153)
    _fender("Guardabarros trasero", (0,rear,r),.328,.136,M("plastico_negro"),20,140)
    for s in (-1,1):
        cylinder("Intermitente delantero", (s*.159,front+.055,.944), .027,.022,
                 M("led_ambar"),24,AXES["+y"],bevel=.005)
        cylinder("Intermitente trasero", (s*.123,.869,.851), .024,.027,
                 M("led_ambar"),24,AXES["+y"],bevel=.005)
    _brake_cable([(-.258,front+.243,1.053),(-.111,front+.306,.971),
                  (.103,front+.169,.708),(.072,front-.087,r+.083)])
    tube_path("Pie lateral", [(-.10, .10, .40), (-.30, .05, .02)], .015, M("acero_grafito"), vertices=6, bend=0)
    _plate(0, .90, .70, "A 123 BCD", facing=1, w=.20, h=.14)


def _lean(angle_deg):
    """Inclina toda la escena sobre el pie lateral (eje Y, apoyo en las ruedas)."""
    bpy.context.view_layer.update()
    m = Matrix.Rotation(math.radians(angle_deg), 4, "Y")
    parts = [o for o in bpy.context.scene.objects if o.type == "MESH" and o not in CUTTERS]
    for o in parts:
        o.matrix_world = m @ o.matrix_world
    bpy.context.view_layer.update()
    ground = min((o.matrix_world @ v.co).z for o in parts for v in o.data.vertices)
    for o in parts:
        o.location.z -= ground


def motorcycle():
    _moto("esmalte_rojo")
    _lean(-8)


def delivery_moto():
    _moto("esmalte_negro" if False else "pintura_antracita")
    box("Parrilla", (0, .70, .98), (.35, .35, .03), M("acero_grafito"), bevel=.004)
    box("Caja térmica", (0, .70, 1.23), (.45, .42, .45), M("esmalte_rojo"), bevel=.04)
    _label("DELIVERY", .227, .70, 1.25, .07, "esmalte_blanco", 1)
    _label("DELIVERY", -.227, .70, 1.25, .07, "esmalte_blanco", -1)
    box("Parabrisas", (0, -.56, 1.22), (.40, .01, .35), M("vidrio"), bevel=.02).rotation_euler.x = math.radians(-20)
    _lean(-8)


def police_moto():
    _moto("esmalte_blanco")
    box("Parabrisas", (0, -.58, 1.30), (.50, .01, .45), M("vidrio"), bevel=.02).rotation_euler.x = math.radians(-20)
    for s in (-1, 1):
        box("Maleta", (s * .28, .55, .70), (.20, .45, .35), M("esmalte_blanco"), bevel=.04)
        _label("POLICÍA", s * .382, .55, .70, .06, "esmalte_azul", s)
        lathe("Baliza", [(0, 0), (.035, 0), (.035, .06), (0, .07)], M("led_azul" if s < 0 else "led_rojo"), (s * .12, -.60, 1.10), segments=16)
    rod("Mástil de baliza", (0, .80, .95), (0, .80, 1.45), .012, M("acero_grafito"), 8)
    lathe("Baliza", [(0, 0), (.05, 0), (.05, .10), (0, .12)], M("led_azul"), (0, .80, 1.45), segments=24)
    box("Sirena", (0, -.45, .55), (.12, .12, .10), M("pintura_antracita"), bevel=.02)
    _lean(-8)


def e_scooter():
    green = M("pintura_verde")
    box("Plataforma", (0, 0, .13), (.17, .70, .05), M("pintura_antracita"), bevel=.015)
    box("Batería", (0, 0, .095), (.14, .55, .03), green, bevel=.006)
    box("Goma de plataforma", (0, .005, .156), (.145,.625,.006), M("caucho"), bevel=.002)
    for i in range(-4,5):
        box("Estría de plataforma", (i*.014,.005,.160), (.005,.592,.003),
            M("caucho"), bevel=.001)["lod_drop"] = 2
    for y, rr in ((-.42, .13), (.40, .13)):
        cylinder("Rueda", (0, y, rr), rr, .06, M("caucho"), 40, AXES["+x"], bevel=.015)
        cylinder("Llanta", (0, y, rr), rr * .6, .065, M("acero_grafito"), 24, AXES["+x"], bevel=.004)
        _tread((0,y,rr),rr+.002,.055,rows=2)
    _fender("Guardabarros", (0,.40,.13),.151,.075,M("pintura_antracita"),12,146)
    tube_path("Cuello", [(0, -.32, .13), (0, -.40, .20), (0, -.44, .30)], .025, green, vertices=10, bend=.04)
    rod("Columna", (0, -.44, .30), (0, -.48, 1.10), .022, green, 12)
    _handlebar(-.48, 1.12, .50, M("pintura_antracita"))
    box("Display", (0, -.48, 1.14), (.08, .06, .02), M("vidrio_negro"), bevel=.006)
    box("Acelerador de pulgar", (-.119,-.456,1.101), (.029,.042,.033), M("caucho"), bevel=.008)
    box("Piloto trasero", (0,.525,.231), (.043,.023,.021), M("led_rojo"), bevel=.005)
    cylinder("Tapa de carga", (.086,.16,.133), .011,.008,M("caucho"),14,AXES["+x"],bevel=.002)
    _brake_cable([(.14,-.47,1.105),(.065,-.42,.95),(.031,-.377,.34),(.029,-.41,.17)])
    box("Código", (0, -.452, .85), (.06, .004, .08), M("esmalte_blanco"), bevel=.001)
    lathe("Faro", [(0, 0), (.03, 0), (.03, .02), (0, .025)], M("difusor_frio"), (0, -.50, .95), "-y", 20)
    tube_path("Pie", [(.06, .10, .10), (.10, .20, .01)], .008, M("acero_grafito"), vertices=6, bend=0)
    _lean(-4)


def cargo_bike():
    rear, front = (.83, .33), (-1.24, .25)
    spoke_wheel("Rueda trasera", (0, *rear), rear[1], .05, n=32)
    spoke_wheel("Rueda delantera", (0, *front), front[1], .05, n=28)
    mat = M("pintura_antracita")
    crank = (0, .40, .32)
    steering = (0, .015, .87)
    tube_path("Viga de carga", [crank, (0, -.07, .31), (0, -.92, .32), (0, -1.16, .52)],
              .036, mat, vertices=16, bend=.075)
    rod("Tubo de sillín", crank, (0, .58, .90), .025, mat, 16)
    rod("Tubo de dirección", (0, .14, .34), steering, .028, mat, 16)
    rod("Potencia", steering, (0, -.035, 1.10), .019, mat, 16)
    _handlebar(-.035, 1.10, .52, mat)
    for s in (-1, 1):
        rod("Vaina", (s*.053, *rear), (s*.025, .40, .32), .013, mat, 12)
        rod("Tirante", (s*.053, *rear), (s*.017, .57, .86), .012, mat, 12)
        rod("Horquilla", (s*.053, *front), (s*.023, -1.16, .54), .017, mat, 12)
    cylinder("Corona de horquilla", (0, -1.16, .533), .043, .06, mat, 24)
    rod("Brazo de mando", (0, .107, .445), (.15, .074, .432), .014, mat, 12)
    rod("Brazo de horquilla", (0, -1.16, .483), (.15, -1.12, .43), .014, mat, 12)
    rod("Barra de dirección bajo la caja", (.15, .074, .432), (.15, -1.12, .43), .009, M("cromo"), 12)
    _cranks((.40, .32), mat, rear)
    _saddle(.58, .98)
    rod("Tija", (0, .58, .88), (0, .58, .951), .017, M("cromo"), 14)
    crate = box("Caja de carga", (0, -.60, .567), (.62, .86, .32), M("contrachapado"), bevel=.020)
    cut(crate, cutter_box((0, -.60, .62), (.571, .808, .375)))
    for y in (-.89, -.30):
        box("Travesaño bajo plataforma", (0, y, .377), (.57, .056, .061), mat, bevel=.009)
    box("Motor central", (0, .40, .337), (.18, .22, .20), mat, bevel=.028)
    box("Batería", (0, .52, .65), (.094, .148, .28), M("plastico_negro"), bevel=.015).rotation_euler.x = -.25
    tube_path("Pie doble", [(-.24, -.20, .016), (-.16, -.26, .31), (.16, -.26, .31), (.24, -.20, .016)],
              .016, mat, vertices=12, bend=.044)
    steel = M("acero_cepillado")
    for side in (-1,1):
        box("Pletina de refuerzo de caja", (side*.305,-.60,.422), (.025,.81,.054), steel, bevel=.005)
    _fender("Guardabarros trasero", (0,*rear),.349,.072,mat,27,155)
    _fender("Guardabarros delantero", (0,*front),.270,.072,mat,35,148)
    _brake_cable([(-.205,-.041,1.096),(-.07,-.165,1.010),(-.048,-.092,.817),
                  (-.062,-.191,.399),(-.069,-.969,.39),(-.073,-1.223,.344)])
    box("Piloto trasero", (0,.908,.69), (.074,.022,.029), M("led_rojo"), bevel=.007)


def delivery_trike():
    r = .30
    spoke_wheel("Rueda delantera", (0, -.85, r), r, .045, n=28)
    for s in (-1, 1):
        spoke_wheel("Rueda trasera", (s * .45, .55, r), r, .045, n=28)
    rod("Eje trasero", (-.45, .55, r), (.45, .55, r), .02, M("acero_grafito"), 10)
    mat = M("esmalte_azul")
    rod("Tubo", (0, -.10, .30), (0, -.70, .95), .028, mat, 10)
    rod("Tubo", (0, -.10, .30), (0, .10, .90), .022, mat, 10)
    rod("Tubo", (0, -.10, .30), (0, .45, .45), .03, mat, 10)
    for s in (-1, 1):
        rod("Horquilla", (s * .05, -.85, r), (s * .02, -.70, .95), .012, mat, 8)
    _cranks((-.10, .30), mat, (.55,.30))
    _saddle(.12, .95)
    _handlebar(-.72, 1.08, .55, mat)
    rod("Potencia", (0, -.70, .95), (0, -.72, 1.08), .015, mat, 8)
    box("Base de caja", (0, .65, .62), (1.0, .70, .04), M("acero_galvanizado"), bevel=.004)
    box("Caja", (0, .65, 1.02), (.96, .66, .76), M("esmalte_blanco"), bevel=.02)
    for s in (-1, 1):
        _label("REPARTO", s * .482, .65, 1.05, .10, "esmalte_azul", s)
    box("Puerta de caja", (0, .985, 1.02), (.80, .01, .66), M("esmalte_blanco"), bevel=.006)
    handle_bar("Manija", (.30, .995, .95), (.30, .995, 1.10), .02, .008, M("acero_grafito"), axis="+y")
    for z in (.80,1.22):
        box("Bisagra de caja", (-.375,.999,z), (.057,.026,.074), M("acero_galvanizado"), bevel=.008)
    for x in (-.405,.405):
        box("Piloto de caja", (x,1.002,.704), (.087,.022,.049), M("led_rojo"), bevel=.009)
        rod("Tirante de plataforma", (x,.55,.59),(x,.81,.35),.012,mat,10)
    _brake_cable([(-.17,-.72,1.078),(-.057,-.81,.94),(-.033,-.745,.702),(-.039,-.846,.48)])


# --------------------------------------------------------------------------- remolque y máquinas

def cargo_trailer():
    r = .30
    caja = box("Caja", (0, .3, .80), (1.40, 2.40, .50), M("acero_galvanizado"), bevel=.01)
    cut(caja, cutter_box((0, .3, .86), (1.34, 2.34, .56)))
    for i in range(-3, 4):
        box("Tabla de piso", (i*.19, .3, .594), (.187, 2.335, .03), M("contrachapado"), bevel=.002)
    for s in (-1, 1):
        for y in (-.84, -.16, .76, 1.44):
            box("Refuerzo lateral", (s*.71,y,.81), (.028,.068,.48), M("acero_grafito"), bevel=.006)
            for z in (.63, .99):
                cylinder("Bulón de caja", (s*.726,y,z), .012,.009, M("acero_galvanizado"),6,AXES["+x"],bevel=.001)
        box("Perfil superior", (s*.69,.30,1.052), (.07,2.41,.034), M("acero_galvanizado"), bevel=.005)
        wheel("Rueda", (s * .85, .30, r), r, .18, outer=s)
        _fender("Guardabarros", (s*.85,.30,r),.36,.205,M("acero_galvanizado"),12,168)
        box("Luz trasera", (s * .55, 1.51, .70), (.15, .02, .08), M("led_rojo"), bevel=.01)
        box("Cierre de portón", (s*.646,1.523,.925), (.057,.036,.152), M("acero_grafito"), bevel=.01)
        cylinder("Bisagra de portón", (s*.463,1.519,.567), .019,.17, M("acero_galvanizado"),20,AXES["+x"],bevel=.004)
        box("Reflector triangular", (s*.58,1.523,.814), (.10,.022,.078), M("led_rojo"), bevel=.009)
    rod("Eje", (-.85, .30, r), (.85, .30, r), .03, M("acero_grafito"), 10)
    for s in (-1, 1):
        rod("Lanza", (s * .60, -.85, .55), (0, -1.95, .48), .035, M("pintura_antracita"), 10)
    lathe("Enganche", [(0, 0), (.04, 0), (.05, .03), (.04, .14), (0, .15)], M("acero_grafito"), (0, -2.0, .48), "-y", 24)
    rod("Rueda de apoyo", (0, -1.55, .55), (0, -1.55, .12), .025, M("acero_grafito"), 10)
    cylinder("Ruedita", (0, -1.55, .08), .08, .05, M("caucho"), 24, AXES["+x"], bevel=.01)
    _plate(0, 1.52, .55, "AA 456 RM", facing=1)


def excavator():
    yellow = M("esmalte_amarillo")
    for s in (-1, 1):
        x = s*1.15
        track = M("acero_grafito")
        box("Bastidor de oruga", (x,0,.412), (.462,3.57,.47),track,bevel=.066)
        for y in (-1.84,1.84):
            cylinder("Rueda guía de oruga", (x,y,.44), .356,.402,track,48,AXES["+x"],bevel=.025)
            cylinder("Maza motriz de oruga", (x+s*.207,y,.44), .205,.061,
                     M("acero_cepillado"),36,AXES["+x"],bevel=.014)
            torus("Retén de maza", (x+s*.239,y,.44), .165,.009,track,"+x",40,8)
            for i in range(10):
                t = math.tau*i/10
                cylinder("Bulón de oruga", (x+s*.242,y+.136*math.cos(t),.44+.136*math.sin(t)),
                         .021,.019,track,6,AXES["+x"],bevel=.002)["lod_drop"] = 2
        for i in range(8):
            cylinder("Rodillo inferior de oruga", (x,-1.50+i*.43,.267), .163,.379,
                     track,32,AXES["+x"],bevel=.016)
        shoes = []
        for index in range(21):
            y = (index-10)*.176
            for z in (.034,.846):
                shoes.append(box("Zapata", (x,y,z), (.616,.169,.068),track,bevel=.008))
        for end in (-1,1):
            for i in range(8):
                a = (-.5+(i+.5)/8)*math.pi
                shoe = box("Zapata de retorno", (x,end*(1.84+.405*math.cos(a)),.440+.405*math.sin(a)),
                           (.616,.173,.064),track,bevel=.008)
                shoe.rotation_euler.x = (math.pi/2-a)*end
                shoes.append(shoe)
        merge("Zapatas articuladas de oruga", shoes)
    box("Bastidor inferior", (0, 0, .70), (1.8, 3.2, .45), M("pintura_antracita"), bevel=.04)
    lathe("Corona", [(0, 0), (.9, 0), (.9, .20), (0, .20)], M("pintura_antracita"), (0, 0, .92), segments=48)
    box("Superestructura", (0,.50,1.62), (2.49,2.91,1.22), yellow, bevel=.092)
    _hull("Contrapeso curvo", [(1.85,1.24,1.065,2.24),(2.09,1.18,1.07,2.23),
          (2.21,.93,1.15,2.19),(2.25,.68,1.20,2.15)], yellow, n=4.9,count=64)
    box("Tapa de motor", (.29,.93,2.251), (1.68,1.39,.091), yellow, bevel=.029)
    for side in (-1,1):
        box("Marco de acceso a motor", (side*1.247,1.032,1.754), (.032,1.07,.68),
            M("acero_grafito"), bevel=.037)
        louvers = [box("Persiana de ventilación", (side*1.27,1.032,1.50+i*.083), (.032,.96,.044),
                       yellow, bevel=.008) for i in range(7)]
        merge("Lamas de motor",louvers)["lod_drop"] = 2
    box("Cabina", (-.75,-.65,2.30), (.95,1.10,1.50), yellow, bevel=.073)
    front = [(-1.18,-1.216,2.10),(-.32,-1.216,2.10),
             (-.35,-1.207,2.923),(-1.15,-1.207,2.923)]
    _panel("Vidrio frontal",front,M("vidrio_negro"),.013)
    _seam("Burlete frontal",front+[front[0]],.019,3)
    _wipers(-.75,-1.237,2.157,.85)
    box("Vidrio lateral", (-1.225,-.65,2.51), (.021,.947,.817), M("vidrio_negro"), bevel=.032)
    box("Manija de cabina", (-1.242,-.345,2.067), (.049,.124,.038),
        M("plastico_negro"), bevel=.010)
    tube_path("Pasamanos de acceso", [(-1.223,-.998,1.51),(-1.306,-.997,1.62),
              (-1.306,-.997,2.03),(-1.223,-.997,2.11)],
              .021,M("acero_cepillado"),vertices=10,bend=.069)
    box("Escape", (.8, 1.4, 2.50), (.10, .10, .40), M("acero_grafito"), bevel=.02)
    p0 = Vector((.35, -.80, 1.90))
    p1 = Vector((.35, -3.40, 3.80))
    p2 = Vector((.35, -5.00, 1.40))
    def beam(a, b, w, h, name):
        d = b - a
        o = box(name, tuple((a + b) / 2), (w, d.length, h), yellow, bevel=.05)
        o.rotation_euler.x = math.atan2(d.z, -d.y) * -1 if False else -math.atan2(d.z, -d.y)
        return o
    pluma = beam(p0, p1, .45, .55, "Pluma")
    brazo = beam(p1, p2, .38, .42, "Brazo")
    rod("Cilindro de pluma", (.35, -1.30, 1.40), tuple(p0.lerp(p1, .55) - Vector((0, 0, .3))), .09, M("cromo"), 16)
    rod("Cilindro de brazo", tuple(p0.lerp(p1, .7) + Vector((0, 0, .35))), tuple(p1 + Vector((0, .3, .4))), .08, M("cromo"), 16)
    _backhoe_bucket("Cuchara de excavadora", -5.13,.50,1.13,1.04,.79,-1,M("acero_grafito"),6,x_center=.35)
    for x in (.139,.561):
        box("Oreja de cuchara", (x,-5.01,1.238), (.085,.27,.369),M("acero_grafito"),bevel=.025)
    rod("Pasador de cuchara", (.066,*p2[1:]),(.634,*p2[1:]),.052,M("acero_cepillado"),24)
    tube_path("Manguera hidráulica de pluma", [(p.x+.26,p.y,p.z+.20) for p in (p0,p1,p2)],
              .024,M("caucho"),vertices=10,bend=.22)


def _backhoe_bucket(name, y, z, width, depth, height, direction, finish_mat, teeth, x_center=0):
    """Sección en Y/Z de una cuchara abierta, con laterales y filo separados."""
    def section(label, profile, x0, x1, material, bevel):
        piece = extrude_y(label, [(direction*y_local, z_local) for y_local, z_local in profile],
                          x0, x1, material, bevel=bevel)
        piece.rotation_euler.z = math.pi / 2
        piece.location = (x_center,y,z)

    shell = [(-.25*depth, height), (-.37*depth, .61*height), (-.28*depth, .21*height),
             (-.06*depth, 0), (.58*depth, 0), (.58*depth, .036),
             (-.05*depth, .036), (-.23*depth, .24*height), (-.31*depth, .61*height),
             (-.20*depth, height)]
    section(name, shell, -width/2, width/2, finish_mat, .008)
    cheek = shell[:5] + [(.36*depth, .32*height), (-.17*depth, height)]
    for side in (-1, 1):
        x = side*(width/2-.018)
        section("Lateral de " + name.lower(), cheek, x-.017, x+.017, finish_mat, .006)
    edge = M("acero_grafito")
    box("Filo de desgaste", (x_center,y+direction*.559*depth,z+.024), (width,.085,.053),edge,bevel=.009)
    for index in range(teeth):
        x = width*((index+.5)/teeth-.5)
        tooth = [(.52*depth, .022), (.52*depth+.12, .013),
                 (.52*depth+.145, .041), (.52*depth+.022, .085)]
        section("Diente de excavación", tooth, x-.045, x+.045, edge, .007)


def backhoe():
    yellow = M("esmalte_amarillo")
    for s in (-1, 1):
        wheel("Rueda delantera", (s * .95, -1.20, .55), .55, .40, rim="esmalte_amarillo", spokes=6, outer=s)
        wheel("Rueda trasera", (s * 1.00, 1.10, .78), .78, .50, rim="esmalte_amarillo", spokes=6, outer=s)
    box("Chasis", (0, 0, 1.00), (1.4, 4.0, .60), yellow, bevel=.06)
    box("Capó", (0, -1.20, 1.55), (1.1, 1.6, .70), yellow, bevel=.08)
    _front_grille(-2.005, 1.58, .88, .46, 9)
    for side in (-1, 1):
        for i in range(8):
            box("Lama de ventilación", (side*.55,-1.78+i*.083,1.68),
                (.024,.044,.26), M("acero_grafito"), bevel=.009).rotation_euler.x = -.24
        box("Junta de puerta", (side*.85,.7,2.14), (.025,1.49,.056), M("caucho"), bevel=.008)
        tube_path("Asidero de cabina", [(side*.85,1.28,2.21),(side*.92,1.28,2.21),
                  (side*.92,1.28,2.54),(side*.85,1.28,2.54)],
                  .015, M("acero_grafito"), vertices=12, bend=.032)
    box("Cabina", (0, .70, 2.20), (1.70, 1.60, 1.80), M("vidrio_negro"), bevel=.04)
    box("Techo", (0, .70, 3.12), (1.85, 1.75, .10), yellow, bevel=.03)
    for x in (-.82, .82):
        for y in (-.07, 1.47):
            box("Parante ROPS", (x, y, 2.20), (.08, .08, 1.80), yellow, bevel=.01)
    rod("Escape", (.45, -1.40, 1.85), (.45, -1.40, 2.60), .05, M("acero_grafito"), 12)
    _backhoe_bucket("Cuchara cargadora", -2.76, .043, 2.30, 1.02, .72, -1, yellow, 0)
    steel = M("acero_grafito")
    for s in (-1, 1):
        x = s*.74
        support, elbow, pin = (x, .12, 1.51), (x, -1.58, .95), (x, -2.43, .41)
        box("Anclaje de cargadora", (x, .12, 1.36), (.19, .39, .48), yellow, bevel=.026)
        tube_path("Brazo de cargadora", [support, elbow, pin], .092, yellow, vertices=16, bend=.18)
        top = (x, -2.48, .65)
        box("Oreja de acople", (x, -2.44, .48), (.16, .22, .43), steel, bevel=.021)
        rod("Pasador inferior", (x-.11, pin[1], pin[2]), (x+.11, pin[1], pin[2]), .038, steel, 20)
        rod("Cuerpo de cilindro", (x, -.63, 1.52), (x, -1.75, 1.07), .057, yellow, 16)
        rod("Vástago de vuelco", (x, -1.70, 1.09), top, .032, M("cromo"), 16)
    for s in (-1, 1):
        rod("Estabilizador", (s * .70, 1.90, 1.10), (s * 1.30, 2.30, .10), .07, yellow, 12)
        box("Zapata", (s * 1.30, 2.30, .05), (.40, .40, .10), M("acero_grafito"), bevel=.01)
    p0 = Vector((0, 2.10, 1.50))
    p1 = Vector((0, 3.60, 3.00))
    p2 = Vector((0, 4.60, 1.20))
    for a, b, w in ((p0, p1, .30), (p1, p2, .26)):
        d = b - a
        o = box("Brazo retro", tuple((a + b) / 2), (w, d.length, w * 1.2), yellow, bevel=.04)
        o.rotation_euler.x = math.atan2(d.z, d.y)
    _backhoe_bucket("Cuchara de excavación", 4.87, .58, .65, .73, .65, 1, steel, 5)
    box("Torre de giro trasera", (0, 1.98, 1.38), (.51, .40, .66), yellow, bevel=.047)
    for x in (-.17, .17):
        box("Oreja de cuchara trasera", (x, 4.645, 1.10), (.076, .26, .29), steel, bevel=.020)
    rod("Pasador de cuchara trasera", (-.23, *p2[1:]), (.23, *p2[1:]), .042, M("cromo"), 20)
    rod("Cilindro del brazo retro", (0, 3.35, 2.59), (0, 4.16, 1.96), .07, yellow, 16)
    rod("Vástago trasero", (0, 4.06, 2.04), (0, 4.52, 1.34), .038, M("cromo"), 16)


def road_roller():
    yellow = M("esmalte_amarillo")
    cylinder("Rodillo", (0, -1.60, .75), .75, 1.70, M("acero_grafito"), 64, AXES["+x"], bevel=.02)
    box("Bastidor del rodillo", (0, -1.60, 1.25), (2.0, 1.0, .40), yellow, bevel=.05)
    for s in (-1, 1):
        box("Horquilla", (s * .95, -1.60, 1.0), (.10, .80, .60), yellow, bevel=.03)
        cylinder("Brida de vibrador", (s*1.01,-1.60,.75), .23,.048,yellow,36,AXES["+x"],bevel=.009)
        for i in range(8):
            angle = math.pi*i/4
            cylinder("Bulón de brida", (s*1.043,-1.60+.176*math.cos(angle),.75+.176*math.sin(angle)),
                     .026,.024,M("acero_grafito"),6,AXES["+x"],bevel=.003)
        tube_path("Baranda de operador", [(s*.81,-.22,1.93),(s*.81,-.22,2.56),
                  (s*.81,.35,2.56),(s*.81,.35,1.93)], .023, M("acero_grafito"), vertices=12, bend=.085)
        cylinder("Tapa de motor vibratorio", (s*.91,-1.60,.75),.325,.17,
                 M("acero_grafito"),44,AXES["+x"],bevel=.024)
        box("Bisagra de raspador", (s*.76,-2.101,1.31), (.159,.215,.075),yellow,bevel=.014)
        wheel("Rueda", (s * .80, 1.20, .65), .65, .55, rim="esmalte_amarillo", spokes=6, outer=s)
    box("Barra raspadora", (0,-2.14,1.263), (1.65,.08,.123),M("acero_grafito"),bevel=.017)
    tube_path("Manguera de accionamiento", [(.47,-.49,1.24),(.62,-.81,1.13),(.89,-1.24,1.02),
              (.96,-1.60,.86)], .025,M("caucho"),vertices=10,bend=.08)
    box("Cuerpo", (0, .70, 1.30), (1.6, 2.6, 1.10), yellow, bevel=.08)
    box("Articulación", (0, -.80, 1.0), (.6, .5, .5), M("pintura_antracita"), bevel=.04)
    box("Plataforma", (0, .30, 1.90), (1.8, 1.4, .08), M("pintura_antracita"), bevel=.02)
    box("Asiento", (0, .55, 2.20), (.50, .45, .12), M("plastico_negro"), bevel=.04)
    box("Suspensión de asiento", (0,.55,2.04), (.32,.31,.21), M("caucho"), bevel=.025)
    rod("Columna de dirección", (0,-.06,2.47), (0,.05,2.61), .034, M("acero_grafito"), 16)
    rod("Radio de volante", (-.17,.055,2.608), (.17,.055,2.608), .014, M("plastico_negro"), 12)
    box("Respaldo", (0, .76, 2.45), (.50, .08, .45), M("plastico_negro"), bevel=.03)
    box("Consola", (0, -.05, 2.25), (.60, .25, .60), M("pintura_antracita"), bevel=.04)
    lathe("Volante", [(.16, 0), (.18, 0), (.18, .02), (.16, .02)], M("plastico_negro"), (0, .05, 2.60), segments=32, closed=True).rotation_euler.x = math.radians(-50)
    for x in (-.85, .85):
        for y in (-.30, .90):
            box("Parante ROPS", (x, y, 2.75), (.08, .08, 1.70), yellow, bevel=.01)
    box("Techo", (0, .30, 3.62), (1.9, 1.5, .08), yellow, bevel=.03)
    lathe("Baliza", [(0, 0), (.08, 0), (.08, .12), (0, .15)], M("led_ambar"), (0, .30, 3.66), segments=24)


BUILDERS = {
    222: kids_bike, 223: kick_scooter, 224: tricycle, 225: motorcycle, 226: compact_car, 227: pickup_truck, 228: cargo_trailer,
    275: city_bus, 276: articulated_bus, 277: taxi, 278: patrol_car, 279: fire_engine, 280: ambulance, 281: garbage_truck,
    282: delivery_truck, 283: tanker_truck, 284: mobile_crane, 285: excavator, 286: backhoe, 287: mixer_truck,
    288: road_roller, 299: food_truck, 313: rail_coach, 314: locomotive, 371: e_scooter, 372: delivery_moto,
    373: delivery_van, 374: cargo_bike, 375: delivery_trike, 376: police_moto, 377: ladder_truck, 378: double_decker,
    379: tram,
}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
