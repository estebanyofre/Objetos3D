"""Lote PR-A: arquitectura modular (city-487 a city-495). Metros, Z arriba, pivote abajo al centro.

Mismo método que el piloto: piezas con bisel real, materiales fotoescaneados de pbr.py con UV a escala
real (≥1024 px/m) y LOD generados por pbr.finalize_scene(). Se encaja con los módulos del piloto:
paredes de 4 × 3 m y 0,25 m de espesor (482–485) y escalera de 1,25 m de ancho con contrahuella de 0,18 m (486).
"""
import math

import bpy
import bmesh
from mathutils import Vector

import pbr
from geo import box, cylinder, rod, tube_path

DESCRIPTIONS = {
    487: "Descanso de escalera de 1,25 × 1,25 m a 1,44 m (8 contrahuellas de 0,18 m), losa de hormigón sobre dos columnas, nariz antideslizante y baranda a 0,90 m.",
    488: "Columna estructural de hormigón visto de 0,30 × 0,30 × 2,80 m con chaflanes de 15 mm y conos de encofrado.",
    489: "Viga vista de hormigón de 4,00 × 0,25 × 0,45 m con chaflanes y conos de encofrado en ambas caras.",
    490: "Muro exterior de ladrillo visto de 4 × 3 m con vano en arco de medio punto de 1,40 m de luz y 2,60 m de alto, y remate de hormigón con goterón.",
    491: "Esquina exterior de ladrillo visto en L de 2 + 2 m y 3 m de alto, espesor 0,25 m, con remate de hormigón.",
    492: "Panel divisor interior de 4 × 3 m con perfilería de aluminio grafito, parantes cada 1 m y vidrio laminado.",
    493: "Umbral de granito pulido para salida a patio, 1,10 × 0,35 × 0,03 m, con canto redondeado y goterón inferior.",
    494: "Rampa interior accesible de 1,20 m de ancho libre y pendiente 8,33 % para salvar 0,18 m, con guardarruedas y doble pasamanos de acero inoxidable.",
    495: "Lucernario para techo plano de 1,20 × 1,20 m: zócalo de hormigón de 0,30 m, babeta galvanizada, marco de aluminio y doble vidrio con 5° de pendiente.",
}


def poly(name, verts, faces, mat, bevel=.003, segments=2):
    """Malla a partir de vértices y caras (cuñas, rampas), con bisel por ángulo."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Bisel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, segments, "ANGLE"
    return obj


def cut(obj, cutter):
    """Resta cutter de obj con un booleano y deja el bisel después, para biselar también las aristas del corte."""
    mod = obj.modifiers.new("Corte", "BOOLEAN")
    mod.object, mod.operation, mod.solver = cutter, "DIFFERENCE", "EXACT"
    bevels = [m.name for m in obj.modifiers if m.type == "BEVEL"]
    for name in bevels:
        obj.modifiers.move(obj.modifiers.find(name), len(obj.modifiers) - 1)
        obj.modifiers[name].limit_method = "ANGLE"
    cutter.hide_render = True
    cutter.hide_viewport = True
    return obj


def _apply_and_remove_cutters():
    """Aplica booleanos y borra los cortadores antes de finalize_scene (que no debe exportarlos)."""
    cutters = {m.object for o in bpy.context.scene.objects if o.type == "MESH" for m in o.modifiers if m.type == "BOOLEAN"}
    for obj in [o for o in bpy.context.scene.objects if o.type == "MESH" and o not in cutters]:
        for mod in [m for m in obj.modifiers if m.type == "BOOLEAN"]:
            bpy.context.view_layer.objects.active = obj
            with bpy.context.temp_override(object=obj):
                bpy.ops.object.modifier_apply(modifier=mod.name)
    for c in cutters:
        bpy.data.objects.remove(c)


def tie_holes(obj, points, normal_axis, depth=.012, radius=.011):
    """Conos de encofrado: hoyos cilíndricos poco profundos en la cara indicada."""
    rot = {"x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0)}[normal_axis]
    for i, p in enumerate(points):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=radius, depth=depth * 2, location=p, rotation=rot)
        c = bpy.context.object
        c.name = f"Cortador cono {i}"
        cut(obj, c)


# --------------------------------------------------------------------------- piezas

def landing():
    concrete, galv, steel = pbr.get("hormigon"), pbr.get("acero_galvanizado"), pbr.get("acero_galvanizado")
    w, top, slab = 1.25, 1.44, .20
    box("Losa de descanso", (0, 0, top - slab / 2), (w, w, slab), concrete, .012)
    for x, y in ((-w / 2 + .14, w / 2 - .14), (w / 2 - .14, w / 2 - .14)):
        box("Columna de apoyo", (x, y, (top - slab) / 2), (.25, .25, top - slab), concrete, .012)
    # Nariz antideslizante en el borde de llegada de la escalera (lado −Y).
    box("Nariz antideslizante", (0, -w / 2 + .02, top - .002), (w - .1, .035, .006), galv, .001)
    box("Ángulo de borde", (0, -w / 2 + .004, top - .03), (w, .008, .06), galv, .001)
    # Baranda en los dos lados abiertos (+X y +Y), parantes cada 0,6 m y pasamanos a 0,90 m.
    x0 = w / 2 - .05
    rail = [(x0, -w / 2 + .05, top + .9), (x0, w / 2 - .05, top + .9), (-w / 2 + .05, w / 2 - .05, top + .9)]
    for (ax, ay, _), (bx, by, _) in zip(rail, rail[1:]):
        n = max(2, round(math.hypot(bx - ax, by - ay) / .6) + 1)
        for k in range(n):
            t = k / (n - 1)
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            rod("Parante", (px, py, top), (px, py, top + .9), .02, steel, 16)
            cylinder("Base de parante", (px, py, top + .004), .045, .008, steel, 24, bevel=.002)
        rod("Travesaño intermedio", (ax, ay, top + .45), (bx, by, top + .45), .012, steel, 12)
    tube_path("Pasamanos", rail, .024, steel)


def column():
    concrete = pbr.get("hormigon")
    s, h = .30, 2.80
    col = box("Columna de hormigón", (0, 0, h / 2), (s, s, h), concrete, .015, segments=1)
    holes = []
    for z in (.45, 1.40, 2.35):
        for d in (-1, 1):
            holes.append(((d * s / 2, -.075, z), "x"))
            holes.append(((d * s / 2, .075, z), "x"))
    for p, axis in holes:
        tie_holes(col, [p], axis)


def beam():
    concrete = pbr.get("hormigon")
    L, w, h = 4.0, .25, .45
    b = box("Viga de hormigón", (0, 0, h / 2), (L, w, h), concrete, .015, segments=1)
    pts = [(x, d * w / 2, h / 2) for x in (-1.8, -1.2, -.6, 0, .6, 1.2, 1.8) for d in (-1, 1)]
    for p in pts:
        tie_holes(b, [p], "y")


def _coping(length, center, axis="x"):
    concrete = pbr.get("hormigon")
    size = (length, .32, .06) if axis == "x" else (.32, length, .06)
    box("Remate de hormigón", (center[0], center[1], 3.03), size, concrete, .006)
    # Goterón: canal bajo el vuelo de ambos lados.
    for d in (-1, 1):
        off = (0, d * .145, 2.997) if axis == "x" else (d * .145, 0, 2.997)
        gsize = (length, .012, .006) if axis == "x" else (.012, length, .006)
        box("Goterón", (center[0] + off[0], center[1] + off[1], off[2]), gsize, concrete, .001)


def arch_wall():
    brick = pbr.get("ladrillo_visto")
    wall = box("Muro de ladrillo", (0, 0, 1.5), (4.0, .25, 3.0), brick, .006)
    span, spring = 1.40, 1.90
    r = span / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, spring / 2 - .05))
    jamb = bpy.context.object
    jamb.dimensions = (span, .6, spring + .1)
    jamb.name = "Cortador vano"
    cut(wall, jamb)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=.6, location=(0, 0, spring), rotation=(math.pi / 2, 0, 0))
    arc = bpy.context.object
    arc.name = "Cortador arco"
    cut(wall, arc)
    _coping(4.02, (0, 0))


def brick_corner():
    brick = pbr.get("ladrillo_visto")
    t, L, h = .25, 2.0, 3.0
    box("Muro de ladrillo (tramo X)", (L / 2, t / 2, h / 2), (L, t, h), brick, .006)
    box("Muro de ladrillo (tramo Y)", (t / 2, L / 2 + t / 2, h / 2), (t, L - t, h), brick, .006)
    _coping(L + .04, (L / 2 - .02, t / 2), "x")
    _coping(L - t + .04, (t / 2, L / 2 + t / 2), "y")


def glass_partition():
    alu, glass, rubber = pbr.get("acero_grafito"), pbr.get("vidrio"), pbr.get("caucho")
    W, H, d = 4.0, 3.0, .10
    box("Solera inferior", (0, 0, .05), (W, d, .10), alu, .003)
    box("Cabezal superior", (0, 0, H - .03), (W, d, .06), alu, .003)
    for x in (-2, -1, 0, 1, 2):
        w = .05 if abs(x) < 2 else .06
        box("Parante de aluminio", (x - math.copysign(w / 2, x) if abs(x) == 2 else x, 0, H / 2), (w, d, H - .16), alu, .003)
    box("Travesaño", (0, 0, 1.05), (W, d * .8, .05), alu, .003)
    for x in (-1.5, -.5, .5, 1.5):
        for z0, z1 in ((.10, 1.025), (1.075, H - .06)):
            zc, hz = (z0 + z1) / 2, z1 - z0 - .01
            box("Vidrio laminado", (x, 0, zc), (.95, .010, hz), glass, .001)
            for side in (-1, 1):  # burletes perimetrales a ambos lados del vidrio
                for dx in (-.47, .47):
                    box("Burlete", (x + dx, side * .008, zc), (.012, .004, hz), rubber, .0008)
                for dz in (-hz / 2 + .006, hz / 2 - .006):
                    box("Burlete", (x, side * .008, zc + dz), (.93, .004, .012), rubber, .0008)


def threshold():
    granite = pbr.get("granito")
    slab = box("Umbral de granito", (0, 0, .015), (1.10, .35, .03), granite, .006, segments=4)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.15, 0))
    groove = bpy.context.object
    groove.dimensions = (1.2, .008, .012)
    groove.name = "Cortador goterón"
    cut(slab, groove)
    box("Mortero de asiento", (0, .01, -.006), (1.08, .31, .012), pbr.get("hormigon"), .002)


def ramp():
    concrete, steel = pbr.get("hormigon"), pbr.get("acero_cepillado")
    clear, rise = 1.20, .18
    run = rise / .0833
    W = clear + 2 * .10
    y0, y1 = -run / 2, run / 2
    v = [(-W / 2, y0, 0), (W / 2, y0, 0), (W / 2, y1, 0), (-W / 2, y1, 0), (-W / 2, y1, rise), (W / 2, y1, rise)]
    poly("Rampa de hormigón", v, [(0, 1, 2, 3), (3, 2, 5, 4), (0, 4, 5, 1), (0, 3, 4), (1, 5, 2)], concrete, .006)
    box("Descanso superior", (0, y1 + .75, rise / 2), (W, 1.5, rise), concrete, .006)
    # Guardarruedas de 0,10 m de alto a ambos lados.
    for side in (-1, 1):
        x = side * (clear / 2 + .05)
        g = [(x - .05, y0, .0), (x + .05, y0, .0), (x + .05, y1, rise), (x - .05, y1, rise),
             (x - .05, y0, .10), (x + .05, y0, .10), (x + .05, y1, rise + .10), (x - .05, y1, rise + .10)]
        poly("Guardarruedas", g, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], concrete, .004)
        box("Guardarruedas del descanso", (x, y1 + .75, rise + .05), (.10, 1.5, .10), concrete, .004)
        # Doble pasamanos (0,90 y 0,75 m) con prolongación de 0,30 m en los extremos.
        for hgt in (.90, .75):
            pts = [(x, y0 - .30, hgt), (x, y0, hgt), (x, y1, rise + hgt), (x, y1 + 1.5, rise + hgt)]
            tube_path("Pasamanos", pts, .022, steel, bend=.12)
        for y in (y0 + .05, y0 + run / 2, y1 - .05, y1 + .75, y1 + 1.45):
            z = max(0, min(rise, (y - y0) / run * rise))
            rod("Parante de pasamanos", (x, y, z + .10), (x, y, z + .90), .02, steel, 16)
            cylinder("Base de parante", (x, y, z + .104), .04, .008, steel, 24, bevel=.002)


def skylight():
    concrete, galv, alu, glass, rubber = (pbr.get("hormigon"), pbr.get("acero_galvanizado"), pbr.get("acero_grafito"),
                                          pbr.get("vidrio"), pbr.get("caucho"))
    S, t, h = 1.20, .15, .30
    for x, y, sx, sy in ((0, -(S - t) / 2, S, t), (0, (S - t) / 2, S, t), (-(S - t) / 2, 0, t, S - 2 * t), ((S - t) / 2, 0, t, S - 2 * t)):
        box("Zócalo de hormigón", (x, y, h / 2), (sx, sy, h), concrete, .008)
    for x, y, sx, sy in ((0, -(S / 2 + .005), S + .03, .012), (0, S / 2 + .005, S + .03, .012), (-(S / 2 + .005), 0, .012, S), (S / 2 + .005, 0, .012, S)):
        box("Babeta galvanizada", (x, y, h - .06), (sx, sy, .14), galv, .001)
    slope = math.radians(5)
    frame_z = h + .03
    for x, y, sx, sy in ((0, -(S - .06) / 2, S + .02, .06), (0, (S - .06) / 2, S + .02, .06), (-(S - .06) / 2, 0, .06, S - .1), ((S - .06) / 2, 0, .06, S - .1)):
        obj = box("Marco de aluminio", (x, y, frame_z + y * math.tan(slope)), (sx, sy, .06), alu, .003)
        obj.rotation_euler = (slope, 0, 0)
    for k, dz in enumerate((.035, .055)):
        g = box("Doble vidrio", (0, 0, frame_z + dz), (S - .10, S - .10, .008), glass, .001)
        g.rotation_euler = (slope, 0, 0)


BUILDERS = {487: landing, 488: column, 489: beam, 490: arch_wall, 491: brick_corner, 492: glass_partition,
            493: threshold, 494: ramp, 495: skylight}


def build(number):
    BUILDERS[number]()
    _apply_and_remove_cutters()
