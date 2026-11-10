"""Genera vegetación en metros, con mallas específicas para los tres LOD."""
import math
import random
from dataclasses import dataclass

import bpy
from mathutils import Vector

import pbr
import vegetation_materials as materials
from geo import cylinder
from household import lathe
from vegetation_specs import PLANTS, SPECS

UP = Vector((0, 0, 1))
TAU = math.tau
GOLDEN = math.pi * (3 - math.sqrt(5))


@dataclass
class Leaf:
    base: Vector
    direction: Vector
    normal: Vector
    length: float
    width: float
    bend: float
    tile: int
    priority: bool = False


def azimuth(angle):
    return Vector((math.cos(angle), math.sin(angle), 0))


def frame(direction, normal):
    direction = direction.normalized()
    side = direction.cross(normal)
    if side.length_squared < .001:
        side = direction.cross(Vector((1, 0, 0)))
    side.normalize()
    return direction, side, side.cross(direction)


def leaf(base, direction, length, aspect, bend, tile, rng, priority=False):
    normal = UP + Vector((rng.uniform(-.40, .40), rng.uniform(-.40, .40), 0))
    return Leaf(base, direction.normalized(), normal, length, length * aspect, bend, tile, priority)


def foliage(name, leaves, material, rows, columns):
    vertices, faces, texcoords = [], [], []
    stride = columns + 1
    for item in leaves:
        direction, side, normal = frame(item.direction, item.normal)
        # El inicio de la silueta en el atlas está a v=.08, donde termina el pecíolo.
        start = len(vertices)
        for j in range(rows + 1):
            v = j / rows
            t = (v - .08) / .84
            for i in range(stride):
                u = i / columns
                s = 2 * u - 1
                cupping = .065 * s * s * math.sin(math.pi * v)
                pos = (item.base + direction * item.length * t + side * (item.width * s * .5) +
                       normal * (item.length * (item.bend * t * t + cupping)))
                vertices.append(pos)
                texcoords.append(((u * .998 + .001 + item.tile % 2) / 2, (v * .998 + .001 + item.tile // 2) / 2))
        for j in range(rows):
            for i in range(columns):
                a = start + j * stride + i
                faces.append((a, a + 1, a + stride + 1, a + stride))
    if not faces:
        return
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        for loop in poly.loop_indices:
            uv.data[loop].uv = texcoords[mesh.loops[loop].vertex_index]
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    obj["keep_uv"] = True


def tubes(name, paths, material, sides, grounded=False):
    vertices, faces, coords = [], [], []
    size_x, size_y = pbr.LIBRARY[material["pbr_slug"]]["size"]
    for path in paths:
        start = len(vertices)
        distance = 0
        for i, (center, radius) in enumerate(path):
            if i:
                distance += (center - path[i - 1][0]).length
            axis = path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]
            if grounded and i == 0:
                axis = UP
            axis, side, normal = frame(axis, Vector((.27, .41, 1)) if abs(axis.normalized().z) < .86 else Vector((0, 1, 0)))
            for k in range(sides + 1):
                angle = k / sides * TAU
                ridge = 1 + .064 * math.sin(5 * angle + i * .24) + .035 * math.cos(3 * angle - i * .13)
                vertices.append(center + (side * math.cos(angle) + normal * math.sin(angle)) * radius * ridge)
                coords.append((k / sides * TAU * path[0][1] / size_x, distance / size_y))
        stride = sides + 1
        for i in range(len(path) - 1):
            for k in range(sides):
                a = start + i * stride + k
                faces.append((a, a + stride, a + stride + 1, a + 1))
    if not faces:
        return
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        for loop in poly.loop_indices:
            uv.data[loop].uv = coords[mesh.loops[loop].vertex_index]
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    obj["keep_uv"] = True
    return obj


def pot(spec, level):
    diameter, height, material = spec.pot
    radius = diameter * .5
    lip = min(.013, height * .055)
    belly = 1.04 if material == "ceramica_sanitaria" else .98
    foot = .72 if material == "terracota" else .86
    profile = [(0, 0), (radius * foot * .96, 0), (radius * foot, lip), (radius * belly, height * .84),
               (radius, height - lip), (radius * 1.016, height - lip * .4), (radius, height),
               (radius - lip, height), (radius - lip * 1.30, height - lip),
               (radius * foot - lip, lip * 1.65), (0, lip * 1.65)]
    lathe(f"Maceta_LOD{level}", profile, pbr.get(material), segments=(64, 32, 16)[level])
    cylinder(f"Tierra_LOD{level}", (0, 0, height - lip * 2.8), radius - lip * 1.66,
             lip * 1.42, pbr.get("tierra"), vertices=(48, 24, 12)[level], bevel=0)


def stem(start, end, radius, arch=0):
    return [(start, radius), (start.lerp(end, .52) + UP * arch, radius * .78), (end, radius * .43)]


def axis_at(path, height):
    for (a, _), (b, _) in zip(path, path[1:]):
        if height <= b.z:
            return a.lerp(b, (height - a.z) / (b.z - a.z))
    return path[-1][0].copy()


def plant_form(spec, rng):
    _, height, _ = spec.pot
    ground = height - .025
    reach = spec.height - ground
    radius = spec.spread * .5
    stems, leaves, old = [], [], []
    habit = spec.habit
    center = UP * ground
    if habit in ("trepadora", "arbolito"):
        main = [(center, .020), (center + Vector((.031, 0, reach * .36)), .016),
                (center + Vector((-.033, .02, reach * .72)), .011),
                (center + Vector((-.015, .03, reach * .90)), .006)]
        old.append(main)
    for i in range(spec.count):
        side = azimuth(i * GOLDEN + rng.uniform(-.31, .31))
        tile = rng.choice((0, 0, 1))
        prominent = i % 3 == 0
        factor = rng.uniform(.72, 1.04)
        if habit == "compuesta":
            top = center + side * radius * .80 * factor + UP * reach * factor
            stalk = stem(center + side * .035, top, .011, reach * .06)
            stems.append(stalk)
            across = azimuth(math.atan2(side.y, side.x) + math.pi / 2)
            for j in range(1, 7):
                t = j / 7
                start = center.lerp(top, .20 + t * .79) + UP * (reach * .06 * math.sin(t * math.pi))
                for sign in (-1, 1):
                    leaves.append(leaf(start, across * sign + side * .32 + UP * .32,
                                       radius * (.56 - t * .19), .75, -.12, tile, rng, prominent))
        elif habit == "colgante":
            start = center + side * .040
            path = [(start, .005)]
            for j in range(1, 10):
                t = j / 9
                end = start + side * (.08 * t + radius * .48 * math.sin(t * 1.7)) + UP * (.25 * t - .98 * t * t) * factor
                end += azimuth(i * GOLDEN + math.pi / 2) * (.035 * math.sin(t * 8))
                path.append((end, .005 - t * .0035))
                angle = (1 if j % 2 else -1) * .96 + i * GOLDEN
                leaves.append(leaf(end, azimuth(angle) - UP * (.26 + t), .145 * (1 - .42 * t), 1.04, -.19, tile, rng, j in (2, 5, 9)))
            stems.append(path)
        elif habit in ("espadas", "cinta") or spec.shape == "helecho":
            start = center + side * spec.pot[0] * rng.uniform(.01, .27)
            vertical = 2.8 if habit == "espadas" else rng.uniform(.55, 1.7)
            length = (reach if habit == "espadas" else spec.spread * .66) * factor
            aspect = .21 if habit == "espadas" else .13 if habit == "cinta" else .45
            bend = -.19 if habit == "espadas" else -.62 if habit == "cinta" else -.53
            leaves.append(leaf(start, side + UP * vertical, length, aspect, bend, tile, rng, prominent))
        else:
            t = i / max(1, spec.count - 1)
            start = center + side * .042
            if habit in ("trepadora", "arbolito"):
                start = axis_at(main, ground + reach * (.11 + t * .76))
            if habit == "abanico":
                side = Vector((math.cos(i * math.pi + .10), .30 * math.sin(i * GOLDEN), 0))
            size = {
                "trepadora": .52, "arbolito": .41, "abanico": .85, "roseta": spec.spread * .49,
            }[habit] * factor
            spread = {"trepadora": .53, "arbolito": .35, "abanico": .32, "roseta": .56}[habit]
            rise = {"trepadora": .27, "arbolito": .06, "abanico": .68, "roseta": .61}[habit]
            end = start + side * (radius * spread * factor) + UP * (reach * rise * factor)
            stems.append(stem(start, end, .009 if habit != "abanico" else .014, -size * .10))
            aspect = {"monstera": .99, "lira": .79, "banana": .49, "orbifolia": 1.18, "corazon": .98, "lanza": .60}[spec.shape]
            direction = side + UP * (1.15 if habit == "abanico" else rng.uniform(-.05, .48))
            leaves.append(leaf(end, direction, size, aspect, -.21, tile, rng, prominent))
            if habit == "trepadora" and i % 3 == 0:
                root = start + side * .065 - UP * (start.z - ground) * (1 if i < 7 else .69)
                old.append(stem(start, root, .005))
    if spec.flower:
        for i in range(5):
            side = azimuth(.9 + i * GOLDEN)
            end = center + side * radius * (.25 + i * .09) + UP * reach * rng.uniform(.71, .96)
            stems.append(stem(center + side * .035, end, .006))
            leaves.append(leaf(end, UP + side * .58, radius * .62, .92, -.22, 3, rng, True))
            stalk = end + UP * (radius * .20) + side * radius * .17
            old.append(stem(end, stalk, radius * .020))
    return stems, leaves, old


def build_plant(number, spec, rng):
    atlas = materials.atlas(number, spec, False)
    stems, leaves, old = plant_form(spec, rng)
    wood = pbr.get("corteza")
    green = pbr.get("follaje_sombra")
    detail, rachises = fern_detail(leaves, rng) if spec.shape == "helecho" else ([], [])
    for level in range(3):
        pot(spec, level)
        # En interiores las hojas grandes son parte de la silueta; primero se reduce su curvatura.
        blades = leaves if level < 2 else [item for i, item in enumerate(leaves) if item.priority or i % 2 == 0]
        if level == 0 and detail:
            foliage("Hojas_LOD0", detail, atlas, 2, 1)
            tubes("Raquis_LOD0", rachises, green, 5)
        else:
            foliage(f"Hojas_LOD{level}", blades, atlas, (8, 4, 1)[level], (4, 2, 1)[level])
        tubes(f"Tallos_LOD{level}", stems, green, (8, 5, 4)[level])
        tubes(f"Leño_LOD{level}", old, wood, (8, 5, 4)[level])


def fern_detail(fronds, rng):
    blades, rachises = [], []
    for frond in fronds:
        direction, side, normal = frame(frond.direction, frond.normal)
        path = []
        for j in range(25):
            t = j / 24
            anchor = frond.base + frond.length * (direction * t + normal * (frond.bend * t * t))
            path.append((anchor, .004 * (1 - t) + .0007))
            if 2 <= j <= 23:
                width = math.sin(t * math.pi) ** .60 * frond.length
                for sign in (-1, 1):
                    growth = side * sign + direction * (.46 + .34 * t) - normal * .17
                    blades.append(leaf(anchor, growth, width * rng.uniform(.12, .17),
                                       .33, -.19, 2, rng))
        rachises.append(path[::3])
    return blades, rachises


def trunk_form(spec, rng):
    if spec.habit == "palmera":
        levels = [(0, 1.35), (.04, 1.04), (.21, .88), (.48, .84), (.71, .83), (.88, .98), (1, .96)]
        limit = spec.clear + spec.height * .105
    elif spec.habit == "botella":
        levels = [(0, 1.12), (.05, 1.16), (.18, 1.28), (.39, 1.20), (.59, .89), (.79, .58), (1, .27)]
        limit = spec.height * .58
    else:
        levels = [(0, 1.34), (.035, 1.0), (.12, .89), (.26, .80), (.46, .66), (.68, .48), (.84, .29), (1, .105)]
        limit = spec.height * (.92 if spec.habit == "conica" else .73)
    offset = azimuth(rng.uniform(0, TAU))
    return [(offset * (math.sin(t * 2.8) * spec.trunk * 1.2) + UP * (t * limit), r * spec.trunk)
            for t, r in levels]


def twig(start, end, radius, arc, turn):
    return [(start, radius), (start.lerp(end, .34) + UP * arc + turn * arc * .21, radius * .76),
            (start.lerp(end, .70) + UP * arc * .64, radius * .46), (end, radius * .20)]


def build_crown(spec, rng, trunk):
    limbs, minor, tips, flowers = [], [], [], []
    width = spec.crown * .5
    tiers = 12 if spec.habit == "conica" else 9
    if spec.habit == "multitronco":
        tiers = 6
    if spec.shape == "aciculas":
        tiers = 17
    first = spec.clear
    for i in range(tiers):
        t = i / (tiers - 1)
        side = azimuth(i * GOLDEN + rng.uniform(-.35, .35))
        start = axis_at(trunk, first + (trunk[-1][0].z - first) * t * .90)
        shape = {
            "sombrilla": .83 + .17 * math.sin(t * math.pi), "redonda": .66 + .34 * math.sin(t * math.pi),
            "conica": 1 - .76 * t, "abierta": .68 + .26 * math.sin(t * math.pi * .83),
            "botella": .67 + .33 * math.sin(t * math.pi), "pendula": .62 + .38 * math.sin(t * math.pi),
            "multitronco": .53 + .47 * math.sin(t * math.pi), "oval": .63 + .37 * math.sin(t * math.pi),
        }[spec.habit]
        spread = width * shape * rng.uniform(.67, .92)
        lift = (spec.height - start.z) * (.54 if spec.habit != "conica" else .22)
        end = start + side * (spread * .64) + UP * (lift * .65)
        if spec.habit == "multitronco":
            start = azimuth(i * GOLDEN) * spec.trunk * .58 + UP * (first * .10)
            end.z = first + (spec.height - first) * (.58 + .24 * t)
        path = twig(start, end, spec.trunk * (.50 if spec.habit != "multitronco" else .72) * (1 - .48 * t),
                    -lift * .075, side)
        limbs.append(path)
        for j in range(5):
            progress = (j + 1) / 5
            across = azimuth(i * GOLDEN + (1 if j % 2 else -1) * rng.uniform(.48, 1.53))
            base = path[1][0].lerp(end, progress * .97)
            terminal = base + across * spread * (.52 - .13 * progress) + UP * lift * rng.uniform(.36, .68)
            radius = path[1][1] * (.29 - progress * .16)
            limb = twig(base, terminal, radius, lift * .12, across)
            limbs.append(limb)
            shoots = 5 if spec.shape == "aciculas" else 7
            for k in range(shoots):
                t2 = (k + 1) / shoots
                shoot = azimuth(i * GOLDEN + k * GOLDEN + j * .8)
                junction = limb[1][0].lerp(terminal, t2)
                dz = lift * rng.uniform(-.20, .33)
                if spec.habit == "pendula":
                    dz -= rng.uniform(.44, 1.28)
                tip = junction + shoot * (spread * rng.uniform(.085, .22)) + UP * dz
                minor.append(twig(junction, tip, radius * .37, abs(dz) * .17, shoot))
                length = (tip - junction).length
                tips.append((junction, tip, length, i, j, k))
                if spec.flower and (k + i + j) % 3 != 0:
                    flowers.append((tip, shoot, min(.46, spec.leaf * 1.40), (i + k) % 3))
    return limbs, minor, tips, flowers


def tree_leaves(spec, tips, blooms, rng):
    detail, medium, distant = [], [], []
    for start, tip, length, i, j, k in tips:
        growth = (tip - start).normalized()
        branch_count = max(7, min(20, round(length / spec.leaf * 4.8)))
        if spec.name.startswith("Lapacho") and (j + k) % 5 != 0:
            continue
        for n in range(branch_count):
            t = .16 + .83 * (n + .5) / branch_count
            radial = azimuth(n * GOLDEN + i * .73 + j + k)
            base = start.lerp(tip, t) + radial * (spec.leaf * rng.uniform(.0, .34))
            direction = growth * .38 + radial * .90 + UP * rng.uniform(-.51, .21)
            detail.append(leaf(base, direction, spec.leaf * rng.uniform(.67, 1.36), .97, -.16, n % 2, rng))
        for n in range(3):
            radial = azimuth(n * 2.09 + k + i * .40)
            base = start.lerp(tip, .24 + .31 * n)
            medium.append(leaf(base, growth * .48 + radial * .65, spec.leaf * rng.uniform(2.1, 2.9), 1.04, -.13, 2, rng))
        for n in range(2):
            radial = azimuth(n * 2.7 + k + i * .40)
            base = start.lerp(tip, .37 + .35 * n)
            distant.append(leaf(base, growth * .48 + radial * .65, spec.leaf * rng.uniform(2.9, 3.45), 1.16, -.08, 2, rng))
    for tip, direction, length, priority in blooms:
        item = leaf(tip, direction + UP * .10, length, 1.13, -.12, 3, rng)
        detail.append(item)
        medium.append(item)
        distant.append(item)
        if priority == 0:
            detail.append(leaf(tip - direction * length * .44, UP + direction * .32, length * .87, 1.13, -.11, 3, rng))
    return detail, medium, distant


def palm_leaves(spec, rng, trunk):
    leaves, leaflets, rachises = [], [], []
    base = trunk[-1][0]
    for i in range(38):
        side = azimuth(i * GOLDEN)
        fraction = i / 37
        direction = side * (.85 - fraction * .28) + UP * (-.12 + fraction * 1.28)
        leaves.append(leaf(base + side * .11, direction, spec.leaf * rng.uniform(.70, 1.08),
                           .56, -.54, i % 2, rng, i % 3 == 0))
        frond = leaves[-1]
        direction, side, normal = frame(frond.direction, frond.normal)
        path = []
        for j in range(35):
            t = j / 34
            anchor = frond.base + frond.length * (direction * t + normal * (frond.bend * t * t))
            path.append((anchor, .022 * (1 - t) + .003))
            if 0 < j < 34:
                width = math.sin(t * math.pi) ** .75 * frond.length
                for sign in (-1, 1):
                    growth = side * sign + direction * .60 - normal * (.39 + t * .30)
                    length = width * rng.uniform(.22, .31)
                    leaflets.append(leaf(anchor, growth, length, .15, -.26, 2, rng))
        rachises.append(path[::3] + [path[-1]])
    return (leaflets, leaves, [item for item in leaves if item.priority]), rachises


def build_tree(number, spec, rng):
    atlas = materials.atlas(number, spec, True)
    bark = materials.bark(spec.bark)
    trunk = trunk_form(spec, rng)
    roots, limbs, minor, prickles, rachises = [], [], [], [], []
    if spec.habit == "palmera":
        leaves, rachises = palm_leaves(spec, rng, trunk)
    else:
        limbs, minor, tips, blooms = build_crown(spec, rng, trunk)
        leaves = tree_leaves(spec, tips, blooms, rng)
        for i in range(7):
            side = azimuth(i * GOLDEN)
            r = spec.trunk * rng.uniform(.65, 1.16)
            roots.append([(UP * (r * .85), r * .42), (side * r * 1.13 + UP * r * .43, r * .27),
                          (side * r * 1.95 + UP * .025, .018)])
    if spec.habit == "botella":
        for i in range(182):
            t = rng.uniform(.05, .94)
            segment = min(len(trunk) - 2, int(t * (len(trunk) - 1)))
            a, b = trunk[segment:segment + 2]
            f = t * (len(trunk) - 1) - segment
            side = azimuth(i * GOLDEN)
            radius = a[1] + (b[1] - a[1]) * f
            base = a[0].lerp(b[0], f) + side * radius * .93
            tip = base + side * rng.uniform(.05, .115) + UP * rng.uniform(.02, .06)
            prickles.append([(base, .018), (tip, .002)])
    for level in range(3):
        tubes(f"Tronco_LOD{level}", [trunk], bark, (24, 14, 9)[level], grounded=True)
        paths = roots + limbs + minor if level == 0 else roots + limbs if level == 1 else limbs[::2]
        tubes(f"Ramas_LOD{level}", paths, bark, (7, 5, 4)[level])
        tubes(f"Espinas_LOD{level}", prickles[::2 ** level] if level < 2 else [], bark, 5)
        if rachises and level == 0:
            tubes("Raquis_LOD0", rachises, pbr.get("follaje_sombra"), 5)
        rows = (3, 6, 3)[level] if spec.habit == "palmera" else (2, 1, 1)[level]
        foliage(f"Copa_LOD{level}", leaves[level], atlas, rows, 1)


def build(number):
    materials.register()
    spec = SPECS[number]
    rng = random.Random(number)
    if number in PLANTS:
        build_plant(number, spec, rng)
    else:
        build_tree(number, spec, rng)
