"""Cama doble con ropa de cama modelada, en metros y con eje Z arriba.

build_bed recibe la paleta de interior.py. Los mapas de tela y madera son los
materiales PBR compartidos del catálogo. El llamador conserva la exportación,
UV, LOD y preparación de escena habituales.
"""

import math

import bpy
import pbr

from geo import box, cushion, drape, pillow, taper, tube_path, welt


def _cloth_uv(obj, width, depth, drop, foot_drop, spacing):
    """Mantiene la trama en una sola pieza, del plano superior al borde que cae."""
    nx = int((width + 2 * drop) / spacing)
    ny = int((depth + foot_drop) / spacing)
    tile_w, tile_h = pbr.LIBRARY[obj.data.materials[0]["pbr_slug"]]["size"]
    uv = obj.data.uv_layers.new(name="UVMap")
    for loop in obj.data.loops:
        row, col = divmod(loop.vertex_index, nx + 1)
        uv.data[loop.index].uv = (col / nx * (width + 2 * drop) / tile_w,
                                  row / ny * (depth + foot_drop) / tile_h)
    obj["keep_uv"] = True


def _finish_cloth(obj):
    """Despliega también el canto que genera el modificador de espesor."""
    with bpy.context.temp_override(object=obj):
        bpy.ops.object.modifier_apply(modifier="Espesor")
    mesh = obj.data
    uv = mesh.uv_layers.active.data
    tile_w, tile_h = pbr.LIBRARY[mesh.materials[0]["pbr_slug"]]["size"]
    for face in mesh.polygons:
        loops = list(face.loop_indices)
        pairs = list(zip(loops, loops[1:] + loops[:1]))
        area = sum(uv[a].uv.x*uv[b].uv.y - uv[a].uv.y*uv[b].uv.x for a,b in pairs)
        if abs(area) > 1e-9:
            continue
        points = [mesh.vertices[mesh.loops[index].vertex_index].co for index in loops]
        edges = [b-a for a,b in zip(points,points[1:] + points[:1])]
        tangent = max(edges,key=lambda edge: edge.length_squared).normalized()
        bitangent = face.normal.cross(tangent)
        for index, point in zip(loops,points):
            uv[index].uv = (point.dot(tangent)/tile_w, point.dot(bitangent)/tile_h)


def _ridge(x, y, center, slope, width, length, amplitude, curve=0):
    """Pliegue localizado con una cresta y un valle, suavizado en sus extremos."""
    distance = y - center - slope * x - curve * x*x
    along = (x + 0.15) / length
    envelope = math.exp(-along * along)
    u = distance / width
    return amplitude * (1.0 - 2.0 * u * u) * math.exp(-u * u) * envelope


def _shape_duvet(obj):
    # Los pliegues parten de tensiones oblicuas, con amplitudes y longitudes
    # diferentes para evitar una superficie de ruido uniforme.
    for vertex in obj.data.vertices:
        x, y, z = vertex.co
        top = max(0.0, min(1.0, (z - .34) / .20))
        fullness = .008 * math.exp(-((x + .12) / .65) ** 2 - ((y + .16) / .9) ** 2)
        folds = (
            _ridge(x, y, -.50, .21, .085, .70, .029, .17)
            + _ridge(x, y, -.12, -.18, .070, .72, .023, -.24)
            + _ridge(x, y, .18, .09, .065, .55, .016, .13)
            + _ridge(x - .40, y, -.72, -.16, .055, .35, .017)
        )
        # La caída tiene una pequeña irregularidad vertical, continua con la
        # parte superior y más intensa junto a las esquinas de los pies.
        fall = (1.0 - top)**2
        side_folds = .010 * fall * math.sin(y * 16 + x * 4)
        if abs(x) > .77:
            vertex.co.x += math.copysign(1, x) * fall * (.005 + .012 * math.sin(20*y + 3*x))
        if y < -1:
            vertex.co.y -= fall * (.005 + .009 * math.sin(17*x + .6))
        vertex.co.z += top * (fullness + folds) + side_folds


def _duvet_hem(obj, material):
    # drape usa una grilla regular: la última fila es el borde inferior de los
    # pies y la primera y la última columna son las caídas laterales.
    nx = int(2 * (.77 + .25) / .026)
    ny = int((2 * .76 + .25) / .026)
    stride = nx + 1
    verts = obj.data.vertices
    indices = ([j * stride for j in range(0, ny + 1, 2)]
               + [ny * stride + i for i in range(2, nx + 1, 2)]
               + [j * stride + nx for j in range(ny - 2, -1, -2)])
    points = [(verts[i].co.x, verts[i].co.y, verts[i].co.z + .002) for i in indices]
    tube_path("Costura del borde del acolchado", points, .0022, material, vertices=8, bend=0)


def _pillow_case(name, center, angle, variant, material):
    obj = pillow(name, center, (.67, .46), .16, material, pinch=4.0, n=24)
    # Compresión central y arrugas que nacen en los bordes cosidos; las dos
    # almohadas usan centros y fases distintos para evitar una copia simétrica.
    for vertex in obj.data.vertices:
        x, y, z = vertex.co
        u, v = x / .335, y / .23
        central = math.exp(-((u - .12 * variant) / .58) ** 2 - ((v + .05) / .70) ** 2)
        edge_x = math.exp(-((abs(u) - .84) / .16) ** 2)
        edge_y = math.exp(-((abs(v) - .83) / .16) ** 2)
        creases = .0048 * (edge_x * math.cos(y * 42 + variant)
                           + edge_y * math.cos(x * 38 - variant * 1.4))
        if z > 0:
            seam_channel = .0055 * math.exp(-((max(abs(u),abs(v)) - .91)/.06)**2)
            vertex.co.z += -.019 * central + creases - seam_channel
        elif z < 0:
            vertex.co.z -= .35 * creases
    obj.rotation_euler = (math.radians(15), 0, angle)

def build_bed(m):
    """Construye el asset city-064 usando la paleta existente de interior.py."""
    box("Bastidor de cama", (0, 0, .25), (1.66, 2.12, .20), m["dark"], .008)
    for x in (-.70, .70):
        for y in (-.92, .92):
            leg = box("Pata de cama", (x, y, .075), (.07, .07, .15), m["dark"], .005)
            taper(leg, 2, .75)
    box("Cabecera", (0, 1.03, .70), (1.66, .06, 1.00), m["wood"], .008)
    cushion("Panel tapizado de cabecera", (0, .985, .78), (1.50, .04, .56), m["linen_dark"], .3)

    mattress = cushion("Colchón", (0, -.02, .445), (1.58, 2.00, .19), m["linen"], .28)
    welt("Vivo superior del colchón", mattress, "z", .510, .003, m["linen"], band=.025)

    duvet = drape("Acolchado con pliegues", (0, -.24, .56), (1.54, 1.52), .25,
                  m["linen_dark"], thickness=.018, radius=.035, density=.026)
    _cloth_uv(duvet, 1.54, 1.52, .25, .25, .026)
    _shape_duvet(duvet)
    _duvet_hem(duvet, m["linen_dark"])
    _finish_cloth(duvet)

    sheet = drape("Sábana doblada", (0, .41, .586), (1.56, .26), .22,
                  m["linen"], foot_drop=.012, thickness=.008, radius=.035, density=.026)
    _cloth_uv(sheet, 1.56, .26, .22, .012, .026)
    for vertex in sheet.data.vertices:
        x, y, z = vertex.co
        vertex.co.z += _ridge(x, y, .40, -.045, .04, .75, .007)
    _finish_cloth(sheet)
    for index, (x, y, angle) in enumerate(((-.41, .75, -.07), (.40, .73, .09))):
        _pillow_case("Funda de almohada %d" % (index + 1), (x, y, .64), angle, index + 1, m["linen"])
