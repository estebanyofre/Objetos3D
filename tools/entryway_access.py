"""Herrajes pequeños de acceso: medidas en metros, Z arriba y frente hacia -Y."""
import math
import bpy
import pbr
from geo import box, cylinder, pivot, keyframes, sphere

SPECS = {
    4: dict(description="Mirilla de puerta con barrilete roscado, lentes y embellecedores metálicos.", interactive=False),
    5: dict(description="Timbre de pared con placa metálica, tornillos y pulsador con recorrido.", interactive=True),
}


def _sleeve(name, z, profile, mat, parent=None, segments=48):
    """Perfil cerrado (radio, Y) revolcado alrededor del eje de la mirilla."""
    vertices = []
    for radius, y in profile:
        for i in range(segments):
            a = 2 * math.pi * i / segments
            vertices.append((radius * math.cos(a), y, z + radius * math.sin(a)))
    faces = []
    uv_corners = []
    tile_width, tile_depth = pbr.LIBRARY[mat["pbr_slug"]]["size"]
    distance = 0
    for j in range(len(profile)):
        k = (j + 1) % len(profile)
        radius, y = profile[j]
        next_radius, next_y = profile[k]
        next_distance = distance + math.hypot(next_radius-radius, next_y-y)
        perimeter = math.tau * max(radius, next_radius)
        for i in range(segments):
            n = (i + 1) % segments
            faces.append((j * segments + i, j * segments + n, k * segments + n, k * segments + i))
            u0, u1 = (perimeter * step / segments / tile_width for step in (i, i+1))
            v0, v1 = distance / tile_depth, next_distance / tile_depth
            uv_corners.extend(((u0,v0), (u1,v0), (u1,v1), (u0,v1)))
        distance = next_distance
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    for corner, coords in zip(uv.data, uv_corners):
        corner.uv = coords
    obj = bpy.data.objects.new(name, mesh)
    obj["keep_uv"] = True
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj


def _lens(name, z, y, radius, depth, glass):
    obj = sphere(name, (0, y, z), radius, glass, segments=32)
    obj.scale.y = depth / (2 * radius)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def _mirilla():
    metal = pbr.get("acero_cepillado")
    dark = pbr.get("caucho")
    glass = pbr.get("vidrio")
    z = .014
    # Cuerpo hueco que atraviesa una puerta de 45 mm: cada extremo deja ver su lente.
    _sleeve("Barrilete roscado", z, [(.009, -.023), (.009, .023), (.0072, .023), (.0072, -.023)], metal)
    # Rosca visible en el tramo posterior ajustable; diez crestas reales.
    for i in range(10):
        y = .007 + i * .0015
        _sleeve("Filete de rosca", z, [(.009, y), (.0097, y + .0005), (.009, y + .001)], metal, segments=32)
    _sleeve("Aro frontal", z, [(.009, -.023), (.0133, -.023), (.014, -.024), (.014, -.026), (.013, -.027), (.0075, -.027), (.0075, -.023)], metal)
    _sleeve("Aro ocular posterior", z, [(.009, .023), (.012, .023), (.0125, .024), (.0125, .027), (.0115, .028), (.0065, .028), (.0065, .023)], metal)
    _sleeve("Junta del objetivo", z, [(.0074, -.0271), (.0083, -.0271), (.0083, -.026), (.0074, -.026)], dark)
    _sleeve("Junta del ocular", z, [(.0062, .026), (.0071, .026), (.0071, .0281), (.0062, .0281)], dark)
    _lens("Lente exterior convexa", z, -.0258, .0073, .003, glass)
    _lens("Lente interior", z, .0264, .0061, .0025, glass)
    # Ranuras diametralmente opuestas para apretar el ocular.
    for x in (-.0094, .0094):
        box("Ranura de ajuste", (x, .02805, z), (.0025, .0004, .0007), dark, .0001)


def _timbre():
    metal = pbr.get("acero_cepillado")
    dark = pbr.get("caucho")
    frame = pbr.get("acero_grafito")
    # Placa de 42 × 100 mm; cara visible hacia -Y, montaje sobre Y positivo.
    box("Junta posterior", (0, .001, .050), (.040, .004, .098), dark, .003)
    box("Placa de timbre", (0, -.003, .050), (.042, .008, .100), metal, .003)
    for z in (.012, .088):
        cylinder("Tornillo de fijación", (0, -.0076, z), .0035, .0018, metal, 24, (math.pi / 2, 0, 0), .0004)
        box("Ranura de tornillo", (0, -.0087, z), (.0045, .0003, .0006), dark, .0001)
    # Aro hueco y junta: el botón tiene una holgura radial de 0,5 mm.
    _sleeve("Aro del pulsador", .050, [(.0115, -.007), (.014, -.007), (.014, -.010), (.013, -.011), (.0115, -.011)], frame)
    _sleeve("Junta del pulsador", .050, [(.0108, -.010), (.0115, -.010), (.0115, -.0115), (.0108, -.0115)], dark)
    button = pivot("Pulsador", (0, 0, 0))
    cylinder("Botón", (0, -.012, .050), .0103, .004, metal, 40, (math.pi / 2, 0, 0), .0007, parent=button)
    keyframes(button, "location", [(1, (0, 0, 0)), (30, (0, .0025, 0)), (60, (0, 0, 0))], "Timbre_Pulsar")


def build(asset_id):
    if asset_id == 4:
        _mirilla()
    elif asset_id == 5:
        _timbre()
    else:
        raise ValueError(asset_id)
