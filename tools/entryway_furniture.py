"""Felpudo y zapatero para el catálogo; metros, eje Z vertical."""
import math

import bpy
import pbr
from geo import box, cylinder, pivot, keyframes

SPECS = {
    6: {"description": "Felpudo textil de entrada con respaldo antideslizante y borde reforzado.", "interactive": False},
    7: {"description": "Zapatero de roble con estantes, puertas y cajón extraíble con guías.", "interactive": True},
}


def _mat():
    textile = pbr.get("lino_grafito")
    rubber = pbr.get("caucho")
    # Las estrías retienen barro y agua. La textura de lino aporta el detalle de fibra.
    box("Respaldo de caucho", (0, 0, .004), (.80, .50, .008), rubber, .003)
    vertices = []
    for row in range(97):
        v = row / 96
        for column in range(13):
            u = column / 12
            ridge = .0016 * (.5+.5*math.cos(math.tau * (16*v + .045*math.sin(u*9))))
            ridge *= min(1, 18*u, 18*(1-u))
            vertices.append((.756*(u-.5), .456*(v-.5), .015+ridge))
    faces = []
    for row in range(96):
        for column in range(12):
            i = row*13+column
            faces.append((i, i+1, i+14, i+13))
    mesh = bpy.data.meshes.new("Tejido con nervaduras")
    mesh.from_pydata(vertices, [], faces)
    surface = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(surface)
    mesh.materials.append(textile)
    thickness = surface.modifiers.new("Respaldo textil", "SOLIDIFY")
    thickness.thickness = .008
    for x in (-.389, .389):
        box("Borde lateral de caucho", (x, 0, .010), (.022, .50, .012), rubber, .002)
    for y in (-.239, .239):
        box("Borde frontal de caucho", (0, y, .010), (.756, .022, .012), rubber, .002)


def _cabinet():
    wood = pbr.get("roble_claro")
    inside = pbr.get("contrachapado")
    metal = pbr.get("acero_cepillado")
    black = pbr.get("caucho")
    # Frente en -Y, carcasa de 90 x 35 x 105 cm con zócalo retranqueado.
    box("Zócalo", (0, .015, .035), (.84, .29, .07), wood, .003)
    for x in (-.441, .441):
        box("Costado", (x, 0, .555), (.018, .35, .99), wood, .002)
    for z in (.079, 1.041):
        box("Tablero superior o inferior", (0, 0, z), (.864, .35, .018), wood, .002)
    box("Trasera", (0, .169, .56), (.864, .006, .952), inside, .001)
    for z in (.34, .59, .81):
        box("Estante interior", (0, .015, z), (.862, .31, .018), inside, .002)
    # Dos puertas superiores cerradas, con ranura entre hojas y herrajes visibles.
    for x in (-.219, .219):
        box("Puerta de zapatero", (x, -.179, .715), (.428, .018, .625), wood, .002)
        gripx = x + (.16 if x < 0 else -.16)
        box("Base de tirador", (gripx, -.191, .76), (.026, .009, .13), metal, .002)
        box("Tirador", (gripx, -.207, .76), (.016, .032, .095), metal, .003)
    # Cajón bajo con caja separada del frente y guías telescópicas ancladas al mueble.
    drawer = pivot("Cajón extraíble", (0, 0, 0))
    box("Frente de cajón", (0, -.179, .21), (.864, .018, .236), wood, .002, drawer)
    box("Fondo de cajón", (0, -.005, .105), (.81, .285, .012), inside, .002, drawer)
    for x in (-.401, .401):
        box("Lateral de cajón", (x, -.005, .175), (.012, .285, .15), inside, .002, drawer)
        box("Corredera móvil", (x + (.007 if x > 0 else -.007), -.005, .15), (.006, .26, .025), metal, .001, drawer)
        box("Corredera fija", (x + (.018 if x > 0 else -.018), 0, .15), (.008, .28, .032), metal, .001)
    box("Trasera de cajón", (0, .132, .175), (.79, .012, .15), inside, .002, drawer)
    box("Base de tirador del cajón", (0, -.192, .225), (.16, .009, .025), metal, .002, drawer)
    box("Tirador del cajón", (0, -.207, .225), (.13, .03, .015), metal, .003, drawer)
    for x in (-.36, .36):
        for y in (-.10, .10):
            cylinder("Apoyo antideslizante", (x, y, .004), .018, .008, black, 16, bevel=.001)
    keyframes(drawer, "location", [(1, (0, 0, 0)), (30, (0, -.24, 0)), (60, (0, 0, 0))], "Cajon_AbrirCerrar")


def build(asset_id):
    if asset_id == 6:
        _mat()
    elif asset_id == 7:
        _cabinet()
    else:
        raise ValueError(asset_id)
