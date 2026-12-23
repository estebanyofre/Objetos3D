"""Modelado dedicado de vehículos a partir de las láminas de referencias/autos."""

import math
from collections import defaultdict

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

import pbr
from geo import box, cylinder, keyframes, pivot, rod
from vehicle_finish_specs import FINISHES, paint_slug
import vehicles as v


def base_paint(number):
    return paint_slug(number, FINISHES[number][0][0])


def prepare_finishes(number):
    for key, *_ in FINISHES[number]:
        slug = paint_slug(number, key)
        folder = pbr.TEXTURES / slug
        if not all((folder / f"{slug}_{name}.png").is_file() for name in pbr.MAPS):
            pbr.process(slug)


def enable_gltf_variants():
    # No guardamos preferencias globales. Blender registra las propiedades al activarlas.
    preferences = bpy.context.preferences.addons["io_scene_gltf2"].preferences
    if not preferences.KHR_materials_variants_ui:
        preferences.KHR_materials_variants_ui = True


def assign_finishes(number):
    enable_gltf_variants()
    variants = bpy.context.scene.gltf2_KHR_materials_variants_variants
    materials = []
    for i, (key, label, *_) in enumerate(FINISHES[number]):
        variant = variants.add()
        variant.variant_idx, variant.name = i, label
        materials.append(pbr.get(paint_slug(number, key)))
    seen = set()
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        if obj.data in seen:
            continue
        seen.add(obj.data)
        for index, slot in enumerate(obj.material_slots):
            if slot.material != materials[0]:
                continue
            default = obj.data.gltf2_variant_default_materials.add()
            default.material_slot_index, default.default_material = index, materials[0]
            for i, material in enumerate(materials):
                mapping = obj.data.gltf2_variant_mesh_data.add()
                mapping.material_slot_index, mapping.material = index, material
                mapping.variants.add().variant.variant_idx = i


def batch_opaque_details():
    """Agrupa detalles estáticos solo si comparten material y política de LOD."""
    protected = ("Carrocería", "Chapa estampada", "Rueda", "Panel curvo de techo", "Parabrisas",
                 "Luneta", "Ventanilla", "Acristalado", "Cristal", "Paso metálico", "Piso de caja",
                 "Faro", "Piloto", "Baliza", "Barra de luces", "Defensa", "Hoja posterior")
    groups = defaultdict(list)
    for obj in bpy.context.scene.objects:
        if (obj.type != "MESH" or obj.parent is not None or obj.get("keep_uv") or obj.get("soft")
                or obj.name.startswith(protected) or len(obj.material_slots) != 1):
            continue
        material = obj.material_slots[0].material
        slug = material.get("pbr_slug", "") if material else ""
        entry = pbr.PLAIN.get(slug) or pbr.LIBRARY.get(slug, {})
        if not slug or entry.get("alpha_blend") or entry.get("alpha_clip") or entry.get("emission") or entry.get("transmission"):
            continue
        groups[slug, obj.get("lod_drop", 3)].append(obj)
    for (slug, limit), parts in groups.items():
        if len(parts) > 1:
            v.merge("Detalles estáticos " + slug, parts)["lod_drop"] = limit


def smooth_stations(stations, step=.08):
    """Interpola radio y altura a lo largo de Y, sin sobrepasar las cotas de cada tramo."""
    result = []
    for i, (a, b) in enumerate(zip(stations, stations[1:])):
        prev, nxt = stations[max(0, i-1)], stations[min(len(stations)-1, i+2)]
        d = b[0]-a[0]
        n = max(2, math.ceil(d/step))
        for j in range(n):
            t = j/n
            row = [a[0]+t*d]
            for k in range(1, 4):
                ma = d*(b[k]-prev[k])/(b[0]-prev[0])
                mb = d*(nxt[k]-a[k])/(nxt[0]-a[0])
                value = (2*t**3-3*t*t+1)*a[k]+(t**3-2*t*t+t)*ma
                value += (-2*t**3+3*t*t)*b[k]+(t**3-t*t)*mb
                row.append(max(min(a[k], b[k]), min(max(a[k], b[k]), value)))
            result.append(tuple(row))
    return result+[stations[-1]]


def sculpt_compact_flanks(body):
    """Estampado del lateral: hombro tenso arriba y concavidad sobre el zócalo."""
    # _hull gira el loft −90° en X: su Z local es la Y mundial y su −Y local la altura.
    for vertex in body.data.vertices:
        x, local_y, length = vertex.co
        height = -local_y
        across = min(1, max(0, (abs(x)-.56)/.19))
        side = across*across*(3-2*across)
        fade = max(0, min(1, (length+1.37)/.49, (1.46-length)/.48))
        shoulder = .811+.020*length
        crease = .013*math.exp(-((height-shoulder)/.051)**2)
        inset = -.023*math.exp(-((height-.492-.028*length)/.124)**2)
        vertex.co.x += math.copysign(1, x)*side*fade*(crease+inset)
    body.data.update()


def _surface(body):
    bpy.context.view_layer.update()
    shell = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    world = shell.matrix_world.copy()
    local = world.inverted()

    def hit(origin, direction, clearance):
        direction = Vector(direction)
        ok, point, _, _ = shell.ray_cast(local @ Vector(origin), local.to_3x3() @ direction)
        if not ok:
            raise ValueError(f"No se encontró superficie en {origin} de {body.name}")
        return world @ point - direction*clearance
    return hit


def side_window(at, start, end, side, material):
    cols, rows = 16, 4

    def point(u, t):
        bottom = at(start+.014+(end-start-.031)*u, False)
        top = at(start+.024+(end-start-.052)*u, True)
        pos = bottom.lerp(top, t)
        pos.x += side*.018*math.sin(t*math.pi)*math.sin((start+(end-start)*u)*math.pi)
        return pos

    name = "Ventanilla lateral curva"
    points = [point(i/cols, j/rows) for j in range(rows+1) for i in range(cols+1)]
    faces = []
    for j in range(rows):
        for i in range(cols):
            k = j*(cols+1)+i
            face = (k, k+1, k+cols+2, k+cols+1)
            faces.append(face if side > 0 else face[::-1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj["soft"] = True
    obj.modifiers.new("Espesor laminado", "SOLIDIFY").thickness = .005
    outline = ([point(i/cols, 0) for i in range(cols)] + [point(1, j/rows) for j in range(rows)]
               + [point(1-i/cols, 1) for i in range(cols)] + [point(0, 1-j/rows) for j in range(rows)])
    v._seam("Marco del cristal", outline+[outline[0]], .010, 3)


def _projected_panel(name, material, outline, place, thickness, divisions):
    verts, faces, indices = [], [], {}
    for triangle in tessellate_polygon([outline]):
        a, b, c = (outline[index] for index in triangle)
        grid = {}
        for i in range(divisions+1):
            for j in range(divisions-i+1):
                p = a+(b-a)*(i/divisions)+(c-a)*(j/divisions)
                key = tuple(round(axis, 6) for axis in p)
                if key not in indices:
                    indices[key] = len(verts)
                    verts.append(place(p))
                grid[i, j] = indices[key]
        for i in range(divisions):
            for j in range(divisions-i):
                faces.append((grid[i, j], grid[i+1, j], grid[i, j+1]))
                if i+j < divisions-1:
                    faces.append((grid[i+1, j], grid[i+1, j+1], grid[i, j+1]))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material)
    obj["soft"] = True
    if thickness:
        obj.modifiers.new("Espesor real", "SOLIDIFY").thickness = thickness
    return obj


def _fascia(project, shape, end, side, name, material, offset, thickness=.004, divisions=8):
    outline = [Vector((side*x, 0, z)) for x, z in shape]
    normal_y = sum(a.z*b.x-a.x*b.z for a, b in zip(outline, outline[1:]+outline[:1]))
    if normal_y*end < 0:
        outline.reverse()
    def place(p):
        return project((p.x, end*4, p.z), (0, -end, 0), offset)
    _projected_panel(name, pbr.get(material), outline, place, thickness, divisions)
    return [place(a.lerp(b, i/8)) for a, b in zip(outline, outline[1:]+outline[:1]) for i in range(8)]


def compact_mirror(side, paint):
    x, y, z = side*.894, -.884, 1.015
    start = (side*.754, y+.045, z-.049)
    end = (side*.861, y-.01, z-.016)
    rod("Pedestal de espejo", start, end, .024, pbr.get("plastico_negro"), 12)
    housing = v._hull("Carcasa aerodinámica de espejo",
                      [(y-.087, .052, z-.033, z+.027), (y-.051, .088, z-.042, z+.044),
                       (y+.004, .105, z-.043, z+.047), (y+.043, .103, z-.037, z+.039)],
                      paint, n=3.4, count=40)
    housing.location.x = x
    outline = [(x+side*a, y+.045, z+b) for a, b in
               ((-.092, -.024), (.014, -.031), (.092, -.015), (.096, .023), (.052, .034), (-.088, .027))]
    v._seam("Marco de espejo", outline+[outline[0]], .005, 2)
    v._panel("Cristal de espejo", outline if side < 0 else outline[::-1], pbr.get("cromo"), .004)


def cabin_trim(steering, nose, belt, width):
    trim, gray, steel = (pbr.get(key) for key in ("plastico_negro", "pintura_antracita", "acero_cepillado"))
    x, y, z = steering
    hub = [(0, 0), (.056, 0), (.062, .012), (.050, .034), (0, .041)]
    center = v.lathe("Maza de volante", hub, gray, (x, y-.003, z), "+y", 28)
    spokes = [center]
    for phi in (0, math.pi, 3*math.pi/2):
        end = (x+.141*math.cos(phi), y, z+.141*math.sin(phi))
        spokes.append(rod("Brazo de volante", (x, y, z), end, .016, gray, 8))
    v.merge("Mandos del volante", spokes)["lod_drop"] = 2
    rod("Columna de dirección", (x, y-.014, z), (x, nose+.194, belt-.035), .026, trim, 12)
    box("Visera del cuadro de mandos", (x, nose+.282, belt+.091), (.359, .140, .082), trim, bevel=.03)
    for dx in (-.073, .073):
        cylinder("Bisel de instrumento", (x+dx, nose+.358, belt+.094), .056, .009,
                 steel, 24, v.AXES["+y"], bevel=.002)["lod_drop"] = 2
        cylinder("Fondo de instrumento", (x+dx, nose+.365, belt+.094), .048, .004,
                 trim, 24, v.AXES["+y"], bevel=.001)["lod_drop"] = 2
    box("Consola de infoentretenimiento", (0, nose+.301, belt+.081), (.227, .052, .124), gray, bevel=.014)
    box("Pantalla central", (0, nose+.33, belt+.089), (.187, .006, .086),
        pbr.get("vidrio_negro"), bevel=.002)["lod_drop"] = 2
    vents = []
    for vx in (-width*.325, -.16, .16, width*.325):
        for i in range(3):
            vents.append(box("Lama de ventilación", (vx, nose+.389, belt+.016+i*.013),
                             (.096, .012, .005), gray, bevel=.002))
    v.merge("Ventilas del tablero", vents)["lod_drop"] = 2


def _streetfox_projector(project, side, x, z, rx, rz, offset):
    # Mantener los anillos sobre la doble curvatura del paragolpes.
    for scale, depth, material in ((1, 0, "cromo"), (.84, .003, "vidrio_negro"),
                                   (.60, .006, "acero_cepillado"), (.44, .009, "difusor_frio")):
        shape = [(x+rx*scale*math.cos(i*math.tau/24), z+rz*scale*math.sin(i*math.tau/24))
                 for i in range(24)]
        _fascia(project, shape, -1, side, "Proyector lenticular", material,
                offset+depth, thickness=.003, divisions=2)


def streetfox_details(body, roof, plate):
    project = _surface(body)
    from vehicle_dirt import add_rocker_dirt
    add_rocker_dirt(project, -.80, .95, 2, .35, .35)
    on_roof = _surface(roof)
    outline = [Vector((x, y, 0)) for x, y in
               ((-.365, -.22), (.365, -.22), (.39, -.155), (.363, .555),
                (.318, .621), (-.318, .621), (-.363, .555), (-.39, -.155))]
    def cover(p):
        return on_roof((p.x, p.y, 3), (0, 0, -1), .004)
    _projected_panel("Techo solar", pbr.get("vidrio_negro"), outline, cover, .004, 10)
    edge = [cover(a.lerp(b, i/12)) for a, b in zip(outline, outline[1:]+outline[:1]) for i in range(12)]
    v._seam("Junta del techo solar", edge+[edge[0]], .0035, 3)
    for side in (-1, 1):
        rail = [on_roof((side*.523, y, 3), (0, 0, -1), h)
                for y, h in ((-.29, .004), (-.19, .036), (.28, .042), (.81, .035), (.99, .004))]
        v.tube_path("Riel longitudinal", rail, .016, pbr.get("acero_cepillado"), vertices=12, bend=.045)
        v._seam("Base de riel", [p-Vector((0, 0, .014)) for p in rail], .017, 2)
        pillar = [Vector((side*.745, -.98, .925)).lerp(Vector((side*.646, -.43, 1.433)), t)
                  for t in (0, .25, .5, .75, 1)]
        pillar.insert(0, project((side*.744, -1.003, 2), (0, 0, -1), -.035))
        pillar.append(on_roof((side*.605, -.36, 2), (0, 0, -1), -.033))
        v.tube_path("Montante A redondeado", pillar, .025, pbr.get(base_paint(226)), vertices=12, bend=0)
        v._seam("Junquillo interior", [p+Vector((-side*.024, -.009, .005)) for p in pillar], .007, 3)
        outline = ((.354, .730), (.435, .773), (.640, .806), (.723, .768),
                   (.698, .704), (.574, .673), (.389, .686))
        pts = _fascia(project, outline, -1, side, "Alojamiento de óptica", "plastico_negro", .008)
        v._seam("Contorno sellado", pts+[pts[0]], .007, 2)
        _fascia(project, ((.391, .712), (.466, .745), (.639, .776), (.674, .750),
                          (.648, .720), (.548, .704), (.418, .703)),
                -1, side, "Reflector facetado", "cromo", .013)
        led = [project((side*x, -4, z), (0, 1, 0), .020)
               for x, z in ((.393, .701), (.487, .695), (.621, .711), (.682, .748))]
        v.tube_path("Faro de firma LED", led, .008, pbr.get("difusor_frio"), vertices=8, bend=.015)
        _fascia(project, ((.551, .838), (.614, .900), (.746, .913), (.769, .866),
                          (.711, .803), (.561, .809)), 1, side, "Piloto envolvente", "led_rojo", .012)
        _fascia(project, ((.544, .479), (.71, .501), (.699, .421), (.568, .420)),
                -1, side, "Toma inferior", "plastico_negro", .011)
        _streetfox_projector(project, side, .556, .746, .052, .031, .021)
        _streetfox_projector(project, side, .626, .453, .034, .028, .016)
        _fascia(project, ((.413, .716), (.452, .720), (.466, .750), (.432, .738)),
                -1, side, "Señal de giro", "led_ambar", .022, divisions=3)
    grille = _fascia(project, ((-.369, .700), (-.314, .602), (-.218, .578),
                               (.218, .578), (.314, .602), (.369, .700)),
                     -1, 1, "Parrilla superior trapezoidal", "plastico_negro", .012)
    v.tube_path("Marco de parrilla", grille+[grille[0]], .008, pbr.get("cromo"), vertices=8, bend=0)
    _fascia(project, ((-.439, .506), (-.360, .416), (.360, .416), (.439, .506)),
            -1, 1, "Entrada de aire inferior", "plastico_negro", .013)
    for i in range(5):
        z = .594+i*.019
        pts = [project((x, -4, z), (0, 1, 0), .022) for x in (-.30, -.15, 0, .15, .30)]
        v.tube_path("Lama de parrilla", pts, .0035, pbr.get("cromo"), vertices=6, bend=0)["lod_drop"] = 2
    for end, z in ((-1, .535), (1, .625)):
        y = project((0, end*4, z), (0, -end, 0), .013).y
        v._plate(0, y, z, plate, facing=end)


def _pickup_front(steel, trim):
    bright = pbr.get("acero_cepillado")
    box("Fondo de radiador", (0, -2.644, .805), (1.08, .02, .314), trim, bevel=.009)
    for i in range(-15, 16):
        box("Aleta de radiador", (i*.032, -2.662, .805), (.008, .017, .27),
            steel, bevel=.002, segments=1)["lod_drop"] = 1
    for i in range(-3, 4):
        blade = box("Lama inclinada", (0, -2.688, .805+i*.040), (1.032, .052, .012),
                    steel, bevel=.004, segments=2)
        blade.rotation_euler.x = -.24
    for side in (-1, 1):
        box("Pilar de parrilla", (side*.523, -2.675, .805), (.038, .085, .33), trim, bevel=.013)
        box("Marco de parrilla", (0, -2.678, .805+side*.151), (1.05, .081, .029), trim, bevel=.012)
        box("Anclaje del cabrestante", (side*.218, -2.744, .49), (.054, .164, .182),
            steel, bevel=.014)
        for z in (.495, .553):
            cylinder("Perno hexagonal", (side*.218, -2.832, z), .013, .015,
                     bright, 6, v.AXES["+y"], bevel=.001)["lod_drop"] = 2
    box("Carcasa de cabrestante", (0, -2.748, .526), (.405, .143, .156), steel, bevel=.022)
    box("Guía del cable", (0, -2.823, .53), (.342, .024, .084), bright, bevel=.011)
    box("Ranura del cable", (0, -2.838, .53), (.27, .009, .032), trim, bevel=.004)
    v.tube_path("Gancho de remolque", [(0, -2.819, .53), (0, -2.887, .502),
                (0, -2.896, .446), (.041, -2.896, .426), (.062, -2.896, .462)],
                .011, bright, vertices=12, bend=.016)
    box("Soporte de patente", (.491, -2.71, .341), (.43, .068, .148), trim, bevel=.012)
    v._plate(.491, -2.749, .341, "AF 908 PL")


def rural_pickup_details(body):
    paint = pbr.get(base_paint(227))
    steel, trim = pbr.get("acero_grafito"), pbr.get("plastico_negro")
    project = _surface(body)
    from vehicle_dirt import add_rocker_dirt
    add_rocker_dirt(project, -1.18, 1.02, 2, .365, .41)
    _pickup_front(steel, trim)
    for y in (-.245, .49):
        box("Travesaño de techo", (0, y, 1.905), (1.47, .048, .035), steel, bevel=.012)
    for x in (-.37, 0, .37):
        box("Guía de portaequipajes", (x, .122, 1.922), (.026, .768, .022), steel, bevel=.007)
    for side in (-1, 1):
        for y in (-.245, .49):
            box("Pie de portaequipajes", (side*.617, y, 1.83), (.093, .127, .146), trim, bevel=.026)
        rod("Larguero de techo", (side*.687, -.31, 1.933), (side*.687, .556, 1.933),
            .021, steel, 12)
        # La junta sigue la curvatura de la chapa entre el habitáculo y la caja.
        joint = [project((side*2, .786, .397+i*.027), (-side, 0, 0), .002) for i in range(27)]
        v._seam("Separación de cabina y caja", joint, .009, 3)
        v._seam("Holgura de portón", [(side*.759, 2.636, 1.084),
                (side*.759, 2.646, .663), (0, 2.646, .657)], .007, 3)
        for y in (1.16, 2.20):
            box("Refuerzo de amarre", (side*.843, y, .813), (.072, .126, .177), steel, bevel=.012)
        box("Bisagra de portón", (side*.469, 2.654, .654), (.166, .034, .054), steel, bevel=.009)
        box("Cierre del baúl", (side*.515, 1.132, .901), (.091, .022, .064), trim, bevel=.009)
        for i in range(3):
            x = .622+i*.087
            _fascia(project, ((x-.033,.742), (x+.033,.742), (x+.033,.855), (x-.033,.855)),
                    -1, side, "Faro de pickup", "difusor_frio", .029, divisions=3)
        _fascia(project, ((.545, .655), (.902, .682), (.931, .888), (.852, .968), (.561, .941)),
                -1, side, "Alojamiento de faro de pickup", "plastico_negro", .012)
        _fascia(project, ((.578, .716), (.826, .721), (.861, .816), (.839, .890), (.578, .885)),
                -1, side, "Reflector de pickup", "acero_cepillado", .021)
        _fascia(project, ((.852, .716), (.887, .733), (.907, .838), (.876, .839)),
                -1, side, "Intermitente de pickup", "led_ambar", .019)
        _fascia(project, ((.776, .719), (.894, .745), (.908, .953), (.839, 1.005), (.779, .976)),
                1, side, "Piloto de caja", "led_rojo", .014)
        x = side*.825
        rod("Brazo de defensa", (x, -2.60, .41), (side*.72, -2.767, .43), .041, steel, 16)
        rod("Montante de defensa", (side*.506, -2.761, .39), (side*.506, -2.721, .775),
            .034, steel, 16)
        # Borde superior de la caja con labios de chapa doblada y puntos de amarre.
        box("Chapa interior de caja", (side*.887, 1.676, .982), (.069, 1.732, .238), paint, bevel=.013)
        box("Remate de caja", (side*.892, 1.676, 1.110), (.095, 1.755, .032), trim, bevel=.012)
        # El arco de la caja debe dejar libre el mismo radio que el corte exterior.
        well = box("Pasarruedas de caja", (side*.756, 1.51, .783),
                   (.244, .768, .224), trim, bevel=.043, segments=4)
        # Iniciar el corte a 706 mm del centro deja cerrada la cara que mira a la carga.
        clearance = cylinder("Cortador del pasarruedas", (side*.876, 1.51, .408),
                             .453, .34, trim, 48, v.AXES["+x"], bevel=0)
        v.CUTTERS.append(clearance)
        v.cut(well, clearance)
        for y in (1.16, 2.20):
            loc = (side*.816, y, .845)
            box("Placa de amarre", (loc[0], loc[1], loc[2]-.022), (.09, .118, .025), steel, bevel=.009)
            v.tube_path("Argolla de la caja", [(loc[0], y-.043, .829), (loc[0]-side*.025, y-.03, .868),
                        (loc[0]-side*.025, y+.03, .868), (loc[0], y+.043, .829)], .008,
                        steel, vertices=8, bend=.019)["lod_drop"] = 2
        for y in (-.74, .50):
            box("Superficie estriada de estribo", (side*1.025, y, .366),
                (.132, .30, .017), trim, bevel=.010)["lod_drop"] = 2
    v.tube_path("Defensa tubular frontal", [(-.87, -2.665, .43), (-.74, -2.770, .46),
                (.74, -2.770, .46), (.87, -2.665, .43)], .049,
                steel, vertices=20, bend=.074)
    v.tube_path("Travesaño delantero", [(-.50, -2.721, .764), (.50, -2.721, .764)], .028,
                steel, vertices=16, bend=0)
    box("Tapa estampada de caja", (0, 2.62, .875), (1.51, .061, .430), paint, bevel=.022)
    box("Pestillo del portón", (0, 2.656, .986), (.21, .032, .043), trim, bevel=.013)
    box("Caja de herramientas", (0, .98, .832), (1.50, .295, .216),
        pbr.get("acero_cepillado"), bevel=.014)
    box("Tapa de baúl", (0, .98, .951), (1.522, .306, .029), steel, bevel=.008)
    box("Tapa de herramientas", (0, .98, .951), (1.52, .31, .032), steel, bevel=.011)


def rescue_van(number=280):
    paint = pbr.get(base_paint(number))
    rescue, shuttle = number == 280, number == 675
    plate = {280: "AC 112 AM", 373: "AG 771 RP", 675: "AF 675 TR"}[number]
    trim, glass = pbr.get("plastico_negro"), pbr.get("vidrio_control_solar")
    steel, red = pbr.get("acero_cepillado"), pbr.get("esmalte_rojo_liso")
    white = pbr.get("esmalte_blanco")
    body = v._hull("Chapa estampada del furgón", smooth_stations([
        (-2.60, .774, .398, .865), (-2.55, .897, .355, .977),
        (-2.42, .967, .318, 1.075), (-2.14, .986, .303, 1.149),
        (-1.94, 1.008, .303, 1.234), (-1.82, 1.019, .298, 1.374),
        (-1.55, 1.023, .294, 1.915), (-1.37, 1.026, .289, 2.240),
        (-1.11, 1.027, .285, 2.496), (-.78, 1.035, .284, 2.608),
        (1.94, 1.041, .287, 2.617), (2.43, 1.029, .321, 2.588),
        (2.59, .960, .387, 2.475),
    ]), paint, n=8.3, count=64)
    axles = (-1.68, 1.56)
    arches = [cylinder("Paso de rueda", (s*1.05, y, .35), .411, .64, trim,
                          48, v.AXES["+x"], bevel=0) for s in (-1, 1) for y in axles]
    v.CUTTERS.extend(arches)
    v.cut(body, v.joined_cutter(arches))
    project = _surface(body)
    from vehicle_dirt import add_rocker_dirt
    add_rocker_dirt(project, -1.22, 1.10, 2, .39, .43)
    windscreen = ((-.826, 1.337), (-.775, 2.035), (-.67, 2.149), (.67, 2.149),
                  (.775, 2.035), (.826, 1.337), (.688, 1.275), (-.688, 1.275))
    points = _fascia(project, windscreen, -1, 1, "Parabrisas panorámico",
                     "vidrio_control_solar" if rescue else "vidrio_negro", .015, .009)
    v._seam("Junta de parabrisas", points+[points[0]], .015, 3)
    for s in (-1, 1):
        def flank(y, z, offset=.008):
            return project((s*2, y, z), (-s, 0, 0), offset)

        def patch(label, profile, material, offset=.006, thickness=.004, subdivisions=6):
            outline = [Vector((0, y, z)) for y, z in profile]
            area = sum(a.y*b.z-a.z*b.y for a, b in zip(outline, outline[1:]+outline[:1]))
            if area*s < 0:
                outline.reverse()
            return _projected_panel(label, material, outline, lambda p: flank(p.y, p.z, offset),
                                    thickness, subdivisions)

        windows = [((-1.70, 1.36), (-.75, 1.34), (-.75, 1.94), (-1.33, 1.94))]
        if rescue or shuttle:
            windows.append(((-.51, 1.34), (.88, 1.34), (.94, 1.42), (.94, 1.98),
                            (.87, 2.05), (-.51, 2.05), (-.57, 1.99), (-.57, 1.41)))
        if shuttle:
            windows.append(((1.13, 1.40), (2.23, 1.40), (2.30, 1.48), (2.30, 1.96),
                            (2.24, 2.05), (1.13, 2.05)))
        for profile in windows:
            patch("Cristal lateral de privacidad", profile, glass, .017)
            border = [flank(y, z, .017) for y, z in profile]
            v._seam("Burlete lateral", border+[border[0]], .011, 3)
        for y, top in ((-.655, 2.18), (1.10, 2.34), (2.30, 2.34)):
            v._seam("Holgura vertical de puerta", [flank(y, z) for z in (.865, 1.08, 1.34, 1.74, 2.06, top)], .0032)
        for y in (-.84, -.36, 1.02):
            box("Manija enclavada", flank(y, 1.18, .014), (.026, .160, .032), trim, bevel=.009)
        # Proyectar por tramos primero; unir después para evitar 48 renderers de rotulación.
        decals = []
        ink = red if rescue else pbr.get("esmalte_azul")
        if rescue:
            for i in range(10):
                y = -.75+i*.299
                decals.append(patch("Franja superior de emergencia", ((y, 2.246), (y+.299, 2.246),
                                     (y+.299, 2.338), (y, 2.338)), ink, .0025, 0, 10))
        for i in range(12 if rescue else 9):
            y = -1.87+i*.35
            decals.append(patch("Banda superior de flota", ((y, 1.055), (y+.35, 1.055),
                                (y+.35, 1.157), (y, 1.157)), ink, .0019, 0, 12))
            if rescue:
                decals.append(patch("Chevron reflectante", ((y, .875), (y+.18, .875),
                                    (y+.31, 1.035), (y+.13, 1.035)), ink, .0019, 0, 12))
        v.merge("Rotulación reflectante de flota", decals)
        label_y, label_z = (1.56, 1.51) if rescue else (.25, 1.26 if shuttle else 1.85)
        x, y, z = flank(label_y, label_z, .012)
        label = "AMBULANCIA" if rescue else "TRANSFER" if shuttle else "LOGÍSTICA NORTE"
        v._label(label, x, y, z, .117, "esmalte_rojo_liso" if rescue else "esmalte_azul", s)
        emblem = ((1.64, 1.73), (1.88, 1.73), (2.00, 1.94), (1.88, 2.15),
                  (1.64, 2.15), (1.52, 1.94))
        if rescue:
            patch("Emblema de servicio médico ficticio", emblem, red, .002, 0)
            patch("Símbolo de pulso", ((1.57, 1.91), (1.70, 1.91), (1.75, 2.035),
                  (1.80, 1.87), (1.83, 1.95), (1.95, 1.95), (1.95, 1.925),
                  (1.845, 1.925), (1.79, 1.815), (1.745, 1.96), (1.72, 1.885),
                  (1.57, 1.885)), white, .003, 0)
        v._mirror(s*.981, -1.68, 1.36, s, trim)
        for y in axles:
            v.wheel("Rueda reforzada", (s*.900, y, .35), .35, .235, spokes=8, outer=s)
        _fascia(project, ((.549, .711), (.596, .942), (.785, .989), (.868, .932),
                 (.801, .728)), -1, s, "Óptica integrada", "plastico_negro", .013)
        lens = ((.596, .759), (.631, .905), (.785, .952), (.826, .918), (.783, .781))
        _fascia(project, lens, -1, s, "Reflector de faro", "cromo", .018)
        for x, z in ((.653, .83), (.739, .852)):
            outline = tuple((x+.030*math.cos(i*math.tau/12), z+.026*math.sin(i*math.tau/12)) for i in range(12))
            _fascia(project, outline, -1, s, "Faro de proyección", "difusor_frio", .023, divisions=3)
            rim = [project((s*u,-4,h), (0,1,0), .024) for u,h in outline]
            v.tube_path("Bisel del proyector", rim+rim[:1], .004, pbr.get("acero_grafito"), vertices=8, bend=0)
        signature = [project((s*x, -4, z), (0, 1, 0), .022) for x, z in ((.605, .77), (.73, .788), (.794, .811))]
        v.tube_path("Faro de firma luminosa", signature, .006, pbr.get("difusor_frio"), vertices=8, bend=.012)
        _fascia(project, ((.579, .5), (.772, .51), (.819, .563), (.627, .568)),
                -1, s, "Zona negra de antiniebla", "plastico_negro", .014)
        if rescue:
            # La línea curva de estampado delimita el capó como pieza independiente.
            edge = [Vector((s*x, -4, z)) for x, z in
                    ((.576, .993), (.625, 1.015), (.651, 1.066),
                     (.665, 1.121), (.682, 1.159), (.684, 1.177))]
            line = [project(a.lerp(b, i/6), (0, 1, 0), .0028) for a, b in zip(edge, edge[1:]) for i in range(6)]
            line.append(project(edge[-1], (0, 1, 0), .0028))
            v._seam("Holgura lateral de capó", line, .0022)
        _fascia(project, ((.772, .733), (.876, .755), (.898, 1.205), (.810, 1.235)),
                1, s, "Piloto trasero vertical", "led_rojo", .016)
        if rescue:
            patch("Baliza lateral embutida", ((1.94, 2.34), (2.28, 2.34), (2.28, 2.43),
                       (1.94, 2.43)), pbr.get("led_rojo"), .016)
        v._plate(0, s*2.627, .525, plate, facing=s)
    wipers = []
    for x in (-.39, .25):
        for points in (((x-.19, 1.382), (x+.31, 1.47)), ((x-.02, 1.27), (x+.03, 1.414))):
            ends = [project((px, -4, z), (0, 1, 0), .026) for px, z in points]
            wipers.append(rod("Escobilla", *ends, .007, trim, 8))
    v.merge("Limpiaparabrisas gemelos", wipers)["lod_drop"] = 2
    grille = ((-.545, .773), (-.40, .588), (.40, .588), (.545, .773))
    rim = _fascia(project, grille, -1, 1, "Parrilla trapezoidal", "plastico_negro", .013)
    v.tube_path("Marco metálico de parrilla", rim+[rim[0]], .007, steel, vertices=8, bend=0)
    slats = []
    for i in range(6):
        z, span = .61+i*.026, .386+i*.018
        points = [project((span*k/3, -4, z), (0, 1, 0), .019) for k in range(-3, 4)]
        slats.append(v.tube_path("Lama de parrilla", points, .006, steel, vertices=8, bend=0))
    v.merge("Lamas de parrilla de servicio", slats)["lod_drop"] = 2
    _fascia(project, ((-.492, .525), (-.397, .448), (.397, .448), (.492, .525)),
            -1, 1, "Toma inferior de servicio", "plastico_negro", .015)
    if rescue:
        _fascia(project, ((-.715, .448), (-.639, .408), (.639, .408), (.715, .448),
                          (.663, .484), (-.663, .484)),
                -1, 1, "Labio de paragolpes delantero", "plastico_negro", .021)
        bonnet = [project((x, -4, 1.195-.018*(x/.684)**2), (0, 1, 0), .003)
                  for x in (-.684, -.55, -.41, -.27, -.13, 0, .13, .27, .41, .55, .684)]
        v._seam("Holgura de base del capó", bonnet, .0027)
        lettering = v.text_mesh("Nombre frontal de ambulancia", "AMBULANCIA", (0, 0, 2.26), .121, red, depth=0)
        bpy.context.view_layer.update()
        matrix = lettering.matrix_world.copy()
        inverse = matrix.inverted()
        for vertex in lettering.data.vertices:
            p = matrix @ vertex.co
            vertex.co = inverse @ project((p.x, -4, p.z), (0, 1, 0), .0029)
        lettering.data.update()
        lettering["lod_drop"] = 2
    v._hull("Paragolpes trasero de servicio", [(2.541, .898, .395, .55), (2.631, .883, .398, .535)],
            trim, n=5.7, count=48)
    box("Paso metálico trasero", (0, 2.587, .375), (1.67, .188, .102), steel, bevel=.019)
    _rear_van_compartment(body, paint, trim, glass, steel, number)
    box("Climatización de techo", (0, .22, 2.625), (.69, .68, .148), white, bevel=.042)
    for i in range(7):
        box("Rejilla de climatización", ((i-3)*.071, .238, 2.701), (.032, .37, .004), trim, bevel=.002)["lod_drop"] = 2
    if rescue:
        _rescue_cab(body, project, windscreen, trim)
        v._lightbar(0, -1.03, 2.594, 1.42)
        v._lightbar(0, 2.21, 2.642, 1.48)
    elif shuttle:
        box("Indicador de terminal", (0, -1.21, 2.50), (.79, .11, .169), trim, bevel=.023)
        v.text_mesh("Destino de transfer", "TERMINAL", (0, -1.27, 2.491), .085, pbr.get("led_ambar"),
                    rotation=(math.pi/2, 0, 0), depth=.001)
    else:
        for side in (-1, 1):
            rail = [(side*.64, y, z) for y, z in ((-.58, 2.579), (-.41, 2.71), (1.93, 2.71), (2.13, 2.569))]
            v.tube_path("Riel de portacargas", rail, .024, steel, vertices=12, bend=.08)
        for y in (-.33, .26, 1.08, 1.75):
            box("Travesaño de portacargas", (0, y, 2.702), (1.31, .049, .038), trim, bevel=.011)
        box("Panel solar de servicio", (0, 1.13, 2.747), (.71, 1.12, .041), pbr.get("vidrio_negro"), bevel=.012)


def _rescue_cab(body, project, outline, trim):
    """Recorta el hueco bajo el laminado y conserva un marco real alrededor."""
    center = (max(z for _, z in outline)+min(z for _, z in outline))/2
    inset = [(x*.978, center+(z-center)*.958) for x, z in outline]
    edge = []
    for (a, za), (b, zb) in zip(inset, inset[1:]+inset[:1]):
        for i in range(8):
            t = i/8
            edge.append((a+(b-a)*t, za+(zb-za)*t))
    near = [project((x, -4, z), (0, 1, 0), .05) for x, z in edge]
    far = [(x, -.59, z) for x, z in edge]
    n = len(edge)
    walls = [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)]
    mesh = bpy.data.meshes.new("Cortador de cabina")
    mesh.from_pydata(near+far, [], [tuple(reversed(range(n))), tuple(range(n, 2*n)), *walls])
    cutter_obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(cutter_obj)
    bpy.context.view_layer.update()
    v.CUTTERS.append(cutter_obj)
    v.cut(body, cutter_obj)

    gray = pbr.get("pintura_antracita")
    cloth = pbr.get("lino_grafito")
    box("Tablero del furgón", (0, -1.46, 1.308), (1.48, .42, .15), trim, bevel=.048)
    box("Centro multimedia de cabina", (0, -1.305, 1.394), (.31, .105, .083), gray, bevel=.021)
    box("Pantalla de cabina", (0, -1.248, 1.398), (.247, .009, .061),
        pbr.get("vidrio_negro"), bevel=.003)["lod_drop"] = 2
    steering = (-.415, -1.265, 1.474)
    v.torus("Aro de volante de furgón", steering, .151, .017, trim, "+y", 36, 10)
    cylinder("Maza de volante de furgón", steering, .051, .027, gray, 24, v.AXES["+y"], bevel=.007)
    for side in (-1, 1):
        rod("Brazo de volante de furgón", steering, (steering[0]+side*.142, steering[1], steering[2]),
            .014, gray, 10)
        x = side*.435
        box("Asiento de cabina", (x, -.845, 1.26), (.43, .42, .095), cloth, bevel=.037)
        box("Respaldo de cabina", (x, -.708, 1.496), (.414, .112, .474), cloth, bevel=.042)
        box("Apoyacabezas de cabina", (x, -.698, 1.801), (.258, .098, .139), cloth, bevel=.039)


def _rear_van_compartment(body, paint, trim, glass, steel, number):
    # La cámara interior es un hueco real: las hojas articuladas no abren contra chapa maciza.
    v.cut(body, v.cutter_box((0, 1.83, 1.478), (1.737, 1.76, 1.793)))
    lining = pbr.get("esmalte_blanco")
    box("Piso antideslizante de furgón", (0, 1.80, .607), (1.72, 1.59, .037), trim, bevel=.012)
    box("Mamparo de furgón", (0, 1.003, 1.48), (1.72, .071, 1.71), lining, bevel=.018)
    if number == 280:
        _rescue_interior(trim, steel, lining)
    elif number == 675:
        seats = pbr.get("lino_grafito")
        for x in (-.59, .59):
            for y in (1.30, 1.94):
                box("Butaca de transfer", (x, y, .962), (.432, .39, .115), seats, bevel=.036)
                box("Respaldo de transfer", (x, y+.198, 1.238), (.421, .093, .51), seats, bevel=.046)
                box("Anclaje de butaca", (x, y, .762), (.25, .28, .29), trim, bevel=.021)
    else:
        for x in (-.79, .79):
            for z in (.91, 1.49, 2.06):
                box("Carril ranurado de carga", (x, 1.77, z), (.034, 1.38, .043), steel, bevel=.006)
    for side in (-1, 1):
        hinge = pivot("Bisagra trasera izquierda" if side < 0 else "Bisagra trasera derecha",
                      (side*.856, 2.591, 1.48))
        box("Hoja posterior", (side*.432, 2.563, 1.478), (.853, .083, 1.773),
            paint, bevel=.023, parent=hinge)
        if number != 373:
            box("Acristalado de puerta trasera", (side*.432, 2.607, 1.775), (.672, .023, .493),
                glass, bevel=.027, parent=hinge)
        box("Manija trasera", (side*.16, 2.612, 1.383), (.123, .024, .033), trim, bevel=.007, parent=hinge)
        for z in (.765, 2.146):
            box("Herraje de bisagra exterior", (side*.839, 2.608, z), (.094, .034, .046),
                steel, bevel=.010, parent=hinge)
        keyframes(hinge, "rotation_euler",
                  [(1, (0, 0, 0)), (30, (0, 0, -side*math.radians(95))), (60, (0, 0, 0))],
                  "Puertas traseras de furgón")


def _rescue_interior(trim, steel, lining):
    box("Armario de insumos", (-.684, 1.43, 1.46), (.343, .77, 1.27), lining, bevel=.037)
    for z in (1.16, 1.56, 1.96):
        box("Junta de cajonera sanitaria", (-.508, 1.44, z), (.006, .715, .008), trim, bevel=.002)
        box("Tirador embutido", (-.499, 1.68, z-.057), (.024, .13, .032), steel, bevel=.007)
    for y in (1.22, 1.98):
        box("Difusor superior de ambulancia", (0, y, 2.355), (.16, .29, .018),
            pbr.get("difusor_frio"), bevel=.007)
    bed_y = 1.775
    support = []
    for x in (.067, .413):
        for dy, dz in ((-.48, .69), (.48, .69)):
            support.append(rod("Pata de bastidor", (x, bed_y+dy, dz), (x, bed_y-dy*.73, 1.00), .024, steel, 12))
            support.append(cylinder("Rodillo de camilla", (x, bed_y+dy, .683), .055, .036,
                                    trim, 16, v.AXES["+x"], bevel=.004))
        v.tube_path("Baranda lateral de camilla", [(x, bed_y-.40, 1.018), (x, bed_y-.33, 1.133),
                    (x, bed_y+.33, 1.133), (x, bed_y+.40, 1.018)], .017, steel, vertices=10, bend=.05)
    v.merge("Bastidor plegable de camilla", support)["lod_drop"] = 2
    box("Bandeja de camilla", (.24, bed_y, 1), (.48, 1.44, .055), steel, bevel=.018)
    box("Colchón de camilla", (.24, bed_y+.13, 1.058), (.49, 1.14, .082),
        pbr.get("pintura_antracita"), bevel=.034)
    bolster = box("Cabecero reclinable", (.24, bed_y-.48, 1.159), (.48, .36, .084),
                  pbr.get("pintura_antracita"), bevel=.034)
    bolster.rotation_euler.x = -.37
    for y in (bed_y-.15, bed_y+.34):
        box("Cincha de camilla", (.24, y, 1.103), (.455, .038, .007), trim, bevel=.002)
        box("Hebilla de cincha", (.24, y, 1.111), (.074, .048, .017), steel, bevel=.005)
