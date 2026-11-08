"""Muebles del piloto en metros, eje Z arriba, coordenadas de mundo.

Fotograma 1 cerrado, 30 abierto, 60 cerrado para placard y cómoda.
"""
import math

import bpy
from mathutils import Vector

import pbr
from bed_refinement import build_bed
from geo import box, cylinder, rod, cushion, wrinkle, taper, pivot, keyframes, tube_path


def palette():
    return {k: pbr.get(v) for k, v in {
        "wood": "roble_dorado", "dark": "nogal", "light": "roble_claro", "inside": "contrachapado",
        "metal": "acero_cepillado", "fabric": "tapizado_pizarra", "piping": "tapizado_vivo",
        "linen": "lino_blanco", "linen_dark": "lino_grafito",
    }.items()}


def bar_pull(name, center, length, m, axis="x", parent=None):
    """Tirador de barra con dos separadores, como los de herrajería real (Ø 12 mm)."""
    x, y, z = center
    half = length / 2
    if axis == "x":
        rod(name, (x - half, y - .032, z), (x + half, y - .032, z), .006, m, 16, parent)
        for dx in (-half + .02, half - .02):
            rod("Separador de tirador", (x + dx, y, z), (x + dx, y - .032, z), .0045, m, 12, parent)
    else:
        rod(name, (x, y - .032, z - half), (x, y - .032, z + half), .006, m, 16, parent)
        for dz in (-half + .02, half - .02):
            rod("Separador de tirador", (x, y, z + dz), (x, y - .032, z + dz), .0045, m, 12, parent)


def upholstered_pad(name, center, size, fabric, binding, *, rotation=0, compression=.024):
    """Cojín con fuelle cosido, hundimiento y pliegues cortos anclados a los laterales."""
    width, depth, thickness = size
    divisions = 32
    stride = divisions + 1
    vertices = []
    for face in (1, -1):
        for row in range(stride):
            v = 2 * row / divisions - 1
            for col in range(stride):
                u = 2 * col / divisions - 1
                radius = max(abs(u), abs(v))
                x = width * .5 * u * (1 - .105 * abs(v)**8)
                y = depth * .5 * v * (1 - .105 * abs(u)**8)
                z = face * thickness * (.50 - (.18 if face == 1 else .08) * radius**3)
                if face == 1:
                    z -= compression * math.exp(-((u + .19)/.55)**2 - ((v - .08)/.60)**2)
                    # La carga en el centro recoge tela hacia los bordes. Los pliegues
                    # cambian de dirección y se disipan hacia la costura y el relleno.
                    distance = 1 - abs(u)
                    taper_fold = (1 - math.exp(-distance*28)) * math.exp(-distance*5)
                    phase = (21 if u > 0 else 16)*v + (8 if u > 0 else -6)*distance + 1.2*math.sin(5*v)
                    z += .011 * taper_fold * math.sin(phase) * math.exp(-((v+.16)/.66)**2)
                    z += .005 * math.sin(18*u + 10*v) * math.exp(-((v+.75)/.18)**2) * (1-u*u)**2
                vertices.append((x, y, z))
    offset = stride * stride
    faces = []
    for row in range(divisions):
        for col in range(divisions):
            i = row * stride + col
            face = (i, i+1, i+stride+1, i+stride)
            faces += [face, tuple(offset + index for index in reversed(face))]
    rim = (list(range(divisions)) +
           [row*stride + divisions for row in range(divisions)] +
           [divisions*stride + col for col in range(divisions, 0, -1)] +
           [row*stride for row in range(divisions, 0, -1)])
    closed_rim = rim + [rim[0]]
    for a, b in zip(closed_rim, closed_rim[1:]):
        faces.append((b, a, a+offset, b+offset))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    pad = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(pad)
    pad.location = center
    pad.rotation_euler.x = rotation
    mesh.materials.append(fabric)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    bpy.context.view_layer.update()
    for suffix, layer in (("superior", 0), ("inferior", offset)):
        points = [pad.matrix_world @ Vector(vertices[index+layer]) for index in closed_rim]
        tube_path(f"Vivo {suffix} de {name}", points, .0022, binding, vertices=8, bend=0)
    return pad


def arm_front_seam(arm, material):
    """Proyecta el vivo sobre la cara curva del apoyabrazos."""
    bpy.context.view_layer.update()
    evaluated = arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
    radius = .017
    contour = []
    for corner, (cx, cz) in enumerate(((.04,.115),(-.04,.115),(-.04,-.115),(.04,-.115))):
        for step in range(7):
            angle = (corner + step / 6) * math.pi / 2
            contour.append(Vector((cx + radius*math.cos(angle), -1, cz + radius*math.sin(angle))))
    points = []
    for start, end in zip(contour, contour[1:] + contour[:1]):
        steps = max(1, math.ceil((end-start).length/.010))
        for step in range(steps):
            hit, point, normal, _ = evaluated.ray_cast(start.lerp(end, step/steps), Vector((0,1,0)))
            if not hit:
                raise ValueError("El vivo no cae sobre el panel frontal del apoyabrazos")
            points.append(arm.matrix_world @ (point + normal*.0009))
    tube_path("Vivo frontal del apoyabrazos", points + points[:1], .0019, material, vertices=8, bend=0)


def sofa(m):
    box("Bastidor tapizado", (0, .02, .23), (.89, .82, .22), m["fabric"], .036, segments=5)
    upholstered_pad("Almohadón de asiento", (0, -.065, .416), (.687, .669, .154),
                    m["fabric"], m["piping"], compression=.028)
    cushion("Respaldo estructural", (0, .332, .673), (.88, .18, .61), m["fabric"], .4)
    upholstered_pad("Almohadón de respaldo", (.004, .183, .705), (.673, .48, .166),
                    m["fabric"], m["piping"], rotation=math.radians(78), compression=.016)
    for side in (-1, 1):
        arm = cushion("Apoyabrazos", (side * .383, -.026, .495), (.145, .782, .328), m["fabric"], .45)
        for vertex in arm.data.vertices:
            # El relleno cae ligeramente hacia la cara interior al llegar al frente.
            vertex.co.z -= .014 * max(0, -vertex.co.y/.39)**2 * max(0, -side*vertex.co.x/.073)
        arm_front_seam(arm, m["piping"])
        for y in (-.32, .32):
            leg = box("Pata cónica", (side * .35, y, .06), (.05, .05, .12), m["dark"], .004)
            taper(leg, 2, .7)
            cylinder("Regatón", (side * .35, y, .003), .016, .006, m["metal"], 16)


def table(m):
    box("Tablero", (0, 0, .7475), (1.65, .90, .045), m["wood"], .006, segments=4)
    box("Canto inferior del tablero", (0, 0, .719), (1.60, .85, .012), m["wood"], .003)
    for x in (-.70, .70):
        for y in (-.34, .34):
            leg = box("Pata cónica", (x, y, .3565), (.07, .07, .713), m["dark"], .005)
            taper(leg, 2, .72)
            cylinder("Regatón", (x, y, .003), .022, .006, m["metal"], 16)
    for y in (-.33, .33):
        box("Faja larga", (0, y, .64), (1.33, .028, .14), m["wood"], .003)
    for x in (-.70, .70):
        box("Faja de cabecera", (x, 0, .64), (.028, .61, .14), m["wood"], .003)
    for x in (-.69, .69):
        for y in (-.33, .33):
            box("Escuadra de esquina", (x * .985, y * .97, .62), (.06, .06, .02), m["dark"], .002)


def chair(m):
    box("Bastidor del asiento", (0, 0, .43), (.46, .44, .05), m["dark"], .006)
    seat = cushion("Asiento tapizado", (0, -.005, .475), (.43, .41, .05), m["fabric"], .45, sag=.006)
    wrinkle(seat, .0015, .1, 3)
    for x in (-.19, .19):
        for y in (-.18, .18):
            height = .92 if y > 0 else .41
            leg = box("Pata", (x, y, height / 2), (.04, .04, height), m["dark"], .004)
            if y < 0:
                taper(leg, 2, .75)
            cylinder("Regatón", (x, y, .002), .012, .004, m["metal"], 12)
    box("Travesaño de respaldo superior", (0, .18, .86), (.34, .025, .09), m["wood"], .006)
    box("Travesaño de respaldo inferior", (0, .18, .62), (.34, .025, .05), m["wood"], .005)
    for x in (-.09, 0, .09):
        box("Varilla de respaldo", (x, .18, .74), (.022, .018, .19), m["wood"], .004)
    for y in (-.18, .18):
        box("Travesaño lateral", (0, y, .16), (.34, .022, .03), m["dark"], .003)


def cup_hinge(x, y, z, m, parent):
    """Bisagra de cazoleta de 35 mm con brazo y base."""
    cylinder("Cazoleta de bisagra", (x, y, z), .0175, .004, m, 24, (math.pi / 2, 0, 0), parent=parent)
    box("Brazo de bisagra", (x - math.copysign(.03, x), y + .006, z), (.05, .008, .016), m, .002, parent)


def wardrobe(m):
    width, depth, height = 1.45, .60, 2.05
    for side in (-1, 1):
        box("Lateral", (side * (width / 2 - .009), 0, height / 2), (.018, depth, height), m["light"], .0015)
    box("Fondo", (0, depth / 2 - .004, height / 2), (width - .036, .008, height - .04), m["inside"], .001)
    box("Techo", (0, 0, height - .009), (width - .036, depth, .018), m["light"], .0015)
    box("Base", (0, 0, .089), (width - .036, depth, .018), m["light"], .0015)
    box("Zócalo", (0, -depth / 2 + .05, .04), (width - .036, .018, .08), m["dark"], .0015)
    box("Estante", (0, .02, 1.72), (width - .04, depth - .05, .018), m["inside"], .0015)
    rod("Barral de colgar", (-.70, .02, 1.60), (.70, .02, 1.60), .0125, m["metal"], 20)
    for x in (-.70, .70):
        cylinder("Soporte de barral", (x, .02, 1.60), .02, .006, m["metal"], 16, (0, math.pi / 2, 0))
    gap = .003
    door_w = (width - 3 * gap) / 2
    for side in (-1, 1):
        hinge_x = side * (width / 2 - gap)
        root = pivot("Puerta izquierda" if side == -1 else "Puerta derecha", (hinge_x, -depth / 2 - .01, 1.08))
        cx = hinge_x - side * door_w / 2
        box("Puerta", (cx, -depth / 2 - .0095, 1.08), (door_w, .019, 1.94), m["light"], .0015, root)
        bar_pull("Tirador de barra", (cx - side * (door_w / 2 - .05), -depth / 2 - .019, 1.10), .32, m["metal"], "z", root)
        for z in (.25, 1.08, 1.90):
            cup_hinge(hinge_x - side * .035, -depth / 2 + .002, z, m["metal"], root)
        keyframes(root, "rotation_euler", [(1, (0, 0, 0)), (30, (0, 0, side * math.radians(95))), (60, (0, 0, 0))], root.name + "_AbrirCerrar")


def dresser(m):
    w, d, h = 1.16, .50, 1.0
    for side in (-1, 1):
        box("Lateral", (side * (w / 2 - .04 - .009), 0, .51), (.018, d - .02, .90), m["light"], .0015)
    box("Tapa", (0, 0, h - .0125), (w, d, .025), m["wood"], .004, segments=4)
    box("Fondo", (0, d / 2 - .014, .51), (w - .116, .006, .88), m["inside"], .001)
    box("Base", (0, 0, .07), (w - .08, d - .02, .018), m["light"], .0015)
    for x in (-.48, .48):
        for y in (-.17, .17):
            leg = box("Pata", (x, y, .03), (.05, .05, .06), m["dark"], .003)
            taper(leg, 2, .8)
    inner = w - .116
    for index, z in enumerate((.19, .41, .63, .85), start=1):
        root = pivot("Cajón %02d" % index, (0, 0, 0))
        for side in (-1, 1):
            box("Lateral de cajón", (side * (inner / 2 - .02), -.01, z), (.012, d - .08, .15), m["inside"], .001, root)
            box("Guía telescópica", (side * (inner / 2 - .008), -.01, z - .02), (.012, d - .09, .035), m["metal"], .001, root)
        box("Piso de cajón", (0, -.01, z - .068), (inner - .04, d - .08, .006), m["inside"], .0008, root)
        box("Contrafrente", (0, d / 2 - .055, z), (inner - .04, .012, .15), m["inside"], .001, root)
        box("Frente de cajón", (0, -d / 2 + .0095, z), (w - .084, .019, .212), m["light"], .0015, root)
        bar_pull("Tirador de barra", (0, -d / 2, z + .04), .22, m["metal"], "x", root)
        keyframes(root, "location", [(1, (0, 0, 0)), (30, (0, -.30, 0)), (60, (0, 0, 0))], root.name + "_AbrirCerrar")


BUILDERS = {29: sofa, 41: table, 42: chair, 64: build_bed, 66: wardrobe, 67: dresser}


def build(asset_id):
    BUILDERS[int(asset_id)](palette())
