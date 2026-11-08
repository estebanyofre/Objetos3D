"""Primitivas comunes de modelado en metros (eje Z arriba) para los generadores del catálogo.

Todas reciben el material ya creado (pbr.get). El bisel queda como modificador: pbr.finalize_scene()
lo aplica, agrega normales ponderadas, UV a escala real y LOD.
"""
import math

import bpy
import bmesh
from mathutils import Vector, Matrix


def _link(obj, parent):
    if parent is not None:
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj


def _bevel(obj, width, segments=3, limit=False):
    if width:
        mod = obj.modifiers.new("Bisel", "BEVEL")
        mod.width = width
        mod.segments = segments
        mod.limit_method = "ANGLE" if limit else "NONE"
        mod.harden_normals = False
    return obj


def box(name, location, size, mat, bevel=.004, parent=None, segments=3):
    """Caja biselada. bevel se limita al 40 % de la dimensión más chica para no invertir geometría."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    _bevel(obj, min(bevel, min(size) * .4), segments)
    return _link(obj, parent)


def cylinder(name, location, radius, depth, mat, vertices=32, rotation=(0, 0, 0), bevel=.0015, parent=None, top_radius=None, open_top=False, wall=0.0):
    """Cilindro o tronco de cono (top_radius) con aristas de tapa biseladas.

    open_top quita la tapa superior (baldes, macetas) y wall le da espesor de chapa.
    """
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius, radius2=radius if top_radius is None else top_radius,
                                    depth=depth, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    if open_top:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        top = [f for f in bm.faces if f.normal.z > .99 and f.calc_center_median().z > 0]
        bmesh.ops.delete(bm, geom=top, context="FACES_ONLY")
        bm.to_mesh(obj.data)
        bm.free()
    if wall:
        solid = obj.modifiers.new("Espesor", "SOLIDIFY")
        solid.thickness = wall
        solid.offset = -1
    _bevel(obj, min(bevel, radius * .3, depth * .3), 2, limit=True)
    return _link(obj, parent)


def ring(name, center, radius, tube, mat, segments=48, parent=None):
    """Aro (borde enrollado de un balde, anillos)."""
    cx, cy, cz = center
    points = [(cx + radius * math.cos(t), cy + radius * math.sin(t), cz) for t in (i / segments * math.tau for i in range(segments + 1))]
    return tube_path(name, points, tube, mat, parent)


def _fold(over, radius):
    """Pliegue de tela sobre un canto redondeado: devuelve (avance horizontal, caída vertical)."""
    arc = radius * math.pi / 2
    if over <= arc:
        angle = over / radius
        return radius * math.sin(angle), radius * (1 - math.cos(angle))
    return radius, radius + (over - arc)


def drape(name, top_center, top_size, drop, mat, foot_drop=None, thickness=.02, parent=None, density=.025, radius=.04):
    """Tela que cubre una superficie rectangular y cae por los costados y los pies (acolchados, manteles).

    top_center es el centro de la cara superior. La cabecera (+Y) no cae; los costados (±X) y los pies (-Y) sí.
    """
    cx, cy, cz = top_center
    hx, hy = top_size[0] / 2, top_size[1] / 2
    foot = drop if foot_drop is None else foot_drop
    span_x = hx + drop
    nx = int(2 * span_x / density)
    ny = int((2 * hy + foot) / density)
    bm = bmesh.new()
    grid = []
    for j in range(ny + 1):
        t_y = hy - j * (2 * hy + foot) / ny       # coordenada desplegada desde la cabecera
        row = []
        for i in range(nx + 1):
            t_x = -span_x + i * 2 * span_x / nx
            x, y, z = t_x, t_y, 0.0
            over_x = abs(t_x) - hx
            over_y = -t_y - hy
            if over_x > 0 and over_y > 0:
                # Esquina: la tela cae en cono alrededor del canto, sin colapsar en una línea.
                d, phi = math.hypot(over_x, over_y), math.atan2(over_y, over_x)
                h, v = _fold(d, radius)
                x, y, z = math.copysign(hx + h * math.cos(phi), t_x), -(hy + h * math.sin(phi)), -v
            elif over_x > 0:
                h, v = _fold(over_x, radius)
                x, z = math.copysign(hx + h, t_x), -v
            elif over_y > 0:
                h, v = _fold(over_y, radius)
                y, z = -(hy + h), -v
            row.append(bm.verts.new((cx + x, cy + y, cz + z)))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    solid = obj.modifiers.new("Espesor", "SOLIDIFY")
    solid.thickness = thickness
    solid.offset = 1
    return _link(obj, parent)


def rod(name, start, end, radius, mat, vertices=20, parent=None, bevel=.001):
    a, b = Vector(start), Vector(end)
    obj = cylinder(name, (a + b) / 2, radius, (b - a).length, mat, vertices, bevel=bevel)
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return _link(obj, parent)


def _bend(points, bend, samples=10):
    """Reemplaza cada vértice interior por una curva de radio ~bend (caño curvado, no quebrado)."""
    pts = [Vector(p) for p in points]
    if bend <= 0 or len(pts) < 3:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        prev, cur, nxt = pts[i - 1], pts[i], pts[i + 1]
        d1, d2 = (cur - prev), (nxt - cur)
        l1, l2 = d1.length, d2.length
        if l1 < 1e-6 or l2 < 1e-6:
            continue
        d1.normalize()
        d2.normalize()
        angle = d1.angle(d2)
        if angle < 1e-3:
            out.append(cur)
            continue
        t = min(bend * math.tan(angle / 2), l1 * .5, l2 * .5)
        a, c = cur - d1 * t, cur + d2 * t
        # Bézier cuadrática con control en el vértice: aproxima el arco de curvado.
        for k in range(samples + 1):
            u = k / samples
            out.append(a * (1 - u) ** 2 + cur * 2 * u * (1 - u) + c * u * u)
    out.append(pts[-1])
    return out


def tube_path(name, points, radius, mat, parent=None, vertices=16, bend=None):
    """Caño que sigue una polilínea, curvado en cada vértice con radio de eje bend (por defecto 4 × radio, mínimo 3 cm)."""
    points = _bend(points, max(radius * 4, .03) if bend is None else bend)
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, co in zip(spline.points, points):
        p.co = (co[0], co[1], co[2], 1)
    curve.bevel_depth = radius
    curve.bevel_resolution = max(2, vertices // 4)
    curve.use_fill_caps = True
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.object
    obj.data.materials.append(mat)
    return _link(obj, parent)


def sphere(name, location, radius, mat, parent=None, segments=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=segments // 2, radius=radius, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return _link(obj, parent)


def cushion(name, location, size, mat, softness=.35, parent=None, sag=0.0):
    """Almohadón: caja subdividida y redondeada, con leve hundimiento central opcional (sag, en m)."""
    obj = box(name, location, size, mat, bevel=0)
    bpy.context.view_layer.objects.active = obj
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
    half = Vector(size) / 2
    for v in bm.verts:
        # Redondeo hacia una superelipse y abombado de las caras.
        nx, ny, nz = (v.co.x / half.x, v.co.y / half.y, v.co.z / half.z)
        bulge = 1 - softness * .5 * (abs(nx) ** 4 + abs(ny) ** 4 + abs(nz) ** 4) / 3
        v.co.x *= .5 + .5 * bulge
        v.co.y *= .5 + .5 * bulge
        if sag and nz > .5:
            v.co.z -= sag * (1 - nx * nx) * (1 - ny * ny)
    bm.to_mesh(obj.data)
    bm.free()
    sub = obj.modifiers.new("Subdivisión", "SUBSURF")
    sub.levels = sub.render_levels = 1
    return _link(obj, parent)


def welt(name, obj, axis, level, tube, mat, parent=None, band=.008, steps=96):
    """Vivo (cordón de tapicería) que sigue el contorno real de obj, ya subdividido y desplazado.

    axis: eje perpendicular al plano de la costura ("x", "y" o "z"); level: coordenada de mundo de ese plano.
    En cada dirección del plano toma el vértice más saliente dentro de la franja ±band y lo usa de contorno.
    """
    k = "xyz".index(axis)
    a, b = [i for i in range(3) if i != k]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    pts = [obj.matrix_world @ v.co for v in mesh.vertices]
    evaluated.to_mesh_clear()
    near = [p for p in pts if abs(p[k] - level) < band]
    if len(near) < 8:
        raise ValueError(f"{name}: sin vértices en la franja de costura ({axis}={level:.3f})")
    ca = sum(p[a] for p in near) / len(near)
    cb = sum(p[b] for p in near) / len(near)
    ring = []
    for i in range(steps + 1):
        t = i / steps * math.tau
        da, db = math.cos(t), math.sin(t)
        best = max(near, key=lambda p: (p[a] - ca) * da + (p[b] - cb) * db)
        # El punto es el propio vértice más saliente (no el radio de soporte, que dibuja lóbulos).
        co = [0.0, 0.0, 0.0]
        co[k], co[a], co[b] = level, best[a] + da * tube * .4, best[b] + db * tube * .4
        if not ring or (Vector(co) - Vector(ring[-1])).length > 1e-4:
            ring.append(tuple(co))
    return tube_path(name, ring, tube, mat, parent, vertices=8, bend=0)


def pillow(name, center, size, thickness, mat, parent=None, pinch=2.6, n=24):
    """Almohada real: dos caras cosidas en el perímetro, gruesa al centro y fina en las puntas.

    size = (largo X, ancho Y); thickness = espesor máximo al centro.
    """
    cx, cy, cz = 0.0, 0.0, 0.0  # malla local: el origen queda en el centro para poder inclinarla
    hx, hy = size[0] / 2, size[1] / 2
    bm = bmesh.new()
    def height(u, v):
        return thickness / 2 * max(0.0, (1 - abs(u) ** pinch)) ** .55 * max(0.0, (1 - abs(v) ** pinch)) ** .55
    top, bottom = {}, {}
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = -1 + 2 * i / n, -1 + 2 * j / n
            # Las puntas se recogen hacia adentro como en una funda llena.
            shrink = 1 - .06 * (abs(u) * abs(v)) ** 2
            x, y = cx + u * hx * shrink, cy + v * hy * shrink
            h = height(u, v)
            edge = i in (0, n) or j in (0, n)
            top[i, j] = bm.verts.new((x, y, cz + h))
            bottom[i, j] = top[i, j] if edge else bm.verts.new((x, y, cz - h))
    for j in range(n):
        for i in range(n):
            bm.faces.new((top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]))
            bm.faces.new((bottom[i, j + 1], bottom[i + 1, j + 1], bottom[i + 1, j], bottom[i, j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = center
    obj.data.materials.append(mat)
    sub = obj.modifiers.new("Subdivisión", "SUBSURF")
    sub.levels = sub.render_levels = 1
    return _link(obj, parent)


def wrinkle(obj, strength=.006, scale=.18, seed=0, mid=.5):
    """Arrugas de tela por desplazamiento con ruido (se aplica al exportar)."""
    tex = bpy.data.textures.new(obj.name + " arrugas", "CLOUDS")
    tex.noise_scale = scale
    tex.noise_depth = 2
    mod = obj.modifiers.new("Arrugas", "DISPLACE")
    mod.texture = tex
    mod.strength = strength
    mod.mid_level = mid  # mid=0: las arrugas solo empujan hacia afuera (no atraviesan lo que cubren)
    mod.texture_coords = "LOCAL"
    return obj


def chain(name, start, end, mat, link_length=.042, wire=.0045, parent=None):
    """Cadena de eslabones reales entre dos puntos (eslabones alternados a 90°)."""
    a, b = Vector(start), Vector(end)
    axis = (b - a)
    count = max(2, int(axis.length / (link_length - 2 * wire)))
    step = axis.length / count
    rot = axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bm = bmesh.new()
    for i in range(count):
        center = a + axis.normalized() * (step * (i + .5))
        # Eslabón ovalado: barrido de un círculo pequeño a lo largo de un óvalo.
        m = Matrix.Translation(center) @ rot @ Matrix.Rotation(math.pi / 2 * (i % 2), 4, "Z")
        _oval_link(bm, m, link_length / 2 - wire, (link_length * .36) / 2 - wire, wire)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return _link(obj, parent)


def _oval_link(bm, matrix, half_len, half_w, wire, seg=12, ring=5):
    rows = []
    for i in range(seg):
        t = i / seg * math.tau
        c = Vector((half_w * math.cos(t), 0, half_len * math.sin(t)))
        tangent = Vector((-half_w * math.sin(t), 0, half_len * math.cos(t))).normalized()
        normal = Vector((math.cos(t) * half_len, 0, math.sin(t) * half_w)).normalized()
        binormal = tangent.cross(normal)
        row = []
        for j in range(ring):
            s = j / ring * math.tau
            p = c + (normal * math.cos(s) + binormal * math.sin(s)) * wire
            row.append(bm.verts.new(matrix @ p))
        rows.append(row)
    for i in range(seg):
        for j in range(ring):
            a, b = rows[i][j], rows[(i + 1) % seg][j]
            c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
            bm.faces.new((a, b, c, d))


def taper(obj, axis=2, factor=.75):
    """Afina un objeto hacia el extremo negativo del eje (patas cónicas)."""
    mesh = obj.data
    coords = [v.co[axis] for v in mesh.vertices]
    lo, hi = min(coords), max(coords)
    others = [i for i in range(3) if i != axis]
    for v in mesh.vertices:
        t = (v.co[axis] - lo) / max(hi - lo, 1e-6)
        s = factor + (1 - factor) * t
        for i in others:
            v.co[i] *= s
    return obj


def pivot(name, location, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    bpy.context.view_layer.update()
    return _link(obj, parent)


def keyframes(obj, attribute, poses, action_name=None):
    for frame, value in poses:
        setattr(obj, attribute, value)
        obj.keyframe_insert(data_path=attribute, frame=frame)
    if action_name and obj.animation_data and obj.animation_data.action:
        obj.animation_data.action.name = action_name


def screw_heads(name, points, normal_axis, mat, radius=.004, parent=None):
    """Cabezas de tornillo (cilindros bajos) en las posiciones dadas, orientadas por eje."""
    rotation = {"x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0), "z": (0, 0, 0)}[normal_axis]
    return [cylinder(name, p, radius, radius * .6, mat, 12, rotation, bevel=radius * .3, parent=parent) for p in points]
