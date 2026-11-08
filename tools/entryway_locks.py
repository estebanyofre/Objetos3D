"""Herrajes de acceso a escala real, Z vertical y Y de profundidad."""
import math

import pbr
from geo import box, cylinder, tube_path, pivot, keyframes

SPECS = {
    2: {"description": "Picaporte de palanca doble con rosetas, eje y tornillos de fijación; palancas animadas.", "interactive": True},
    3: {"description": "Cerradura de embutir con frente atornillado, cilindro y pestillo retráctil animado.", "interactive": True},
}


def _screw_y(x, y, z, metal, dark):
    cylinder("Cabeza de tornillo", (x, y, z), .0035, .0018, metal, 16,
             (math.pi / 2, 0, 0), .0004)
    box("Ranura de tornillo", (x, y - .0011, z), (.0045, .00035, .0006), dark, .00015)


def _lever():
    steel, dark = pbr.get("acero_cepillado"), pbr.get("acero_grafito")
    z = .047
    # Montaje para una hoja de unos 45 mm: rosetas por ambas caras y cuadradillo central.
    box("Cuadradillo de transmisión", (0, 0, z), (.008, .064, .008), steel, .0006)
    for face in (-1, 1):
        y = face * .025
        cylinder("Base de roseta", (0, y, z), .027, .006, dark, 32,
                 (math.pi / 2, 0, 0), .001)
        cylinder("Tapa de roseta", (0, y + face * .004, z), .025, .004, steel, 32,
                 (math.pi / 2, 0, 0), .001)
        if face < 0:
            for x in (-.019, .019):
                _screw_y(x, y - .007, z, steel, dark)
        spindle = pivot("Palanca móvil %s" % ("frontal" if face < 0 else "posterior"), (0, y + face * .006, z))
        yy = y + face * .006
        cylinder("Collarín", (0, yy + face * .004, z), .013, .009, steel, 24,
                 (math.pi / 2, 0, 0), .001, parent=spindle)
        tube_path("Manija de palanca", [(0, yy + face * .008, z),
                  (0, yy + face * .045, z), (.014, yy + face * .055, z),
                  (.103, yy + face * .055, z), (.112, yy + face * .050, z)],
                  .009, steel, spindle, vertices=28, bend=.015)
        keyframes(spindle, "rotation_euler", [(1, (0, 0, 0)),
                  (30, (0, math.radians(30), 0)), (60, (0, 0, 0))], "Accionar picaporte")


def _lock():
    steel, dark, brass = pbr.get("acero_cepillado"), pbr.get("acero_grafito"), pbr.get("bronce")
    # Caja de embutir y placa del canto: la ranura deja pasar el pestillo de verdad.
    box("Caja de cerradura", (-.009, 0, .075), (.078, .016, .135), dark, .002)
    box("Tapa de caja", (-.009, -.009, .075), (.074, .002, .131), steel, .001)
    x = .032
    for z, height in ((.025, .05), (.123, .054)):
        box("Frente de cerradura", (x, 0, z), (.003, .024, height), steel, .001)
    for y in (-.010, .010):
        box("Borde de ranura", (x, y, .074), (.003, .004, .048), steel, .0006)
    # Tornillos con eje normal al canto (X).
    for z in (.013, .139):
        cylinder("Tornillo del frente", (.034, 0, z), .003, .0015, steel, 16,
                 (0, math.pi / 2, 0), .0004)
        box("Ranura de tornillo", (.0349, 0, z), (.0003, .004, .0006), dark, .0001)
    for y in (-.0105, .0105):
        cylinder("Cilindro de llave", (-.020, y, .050), .011, .005, brass, 24,
                 (math.pi / 2, 0, 0), .0007)
        box("Bocallave", (-.020, y + (-.0028 if y < 0 else .0028), .049), (.002, .0005, .009), dark, .0002)
    cylinder("Alojamiento del cuadradillo", (-.016, -.011, .103), .009, .004, steel, 24,
             (math.pi / 2, 0, 0), .0006)
    box("Hueco cuadrado", (-.016, -.0132, .103), (.006, .0005, .006), dark, .0003)
    latch = pivot("Pestillo móvil", (0, 0, 0))
    box("Pestillo", (.041, 0, .074), (.024, .012, .027), steel, .002, latch)
    keyframes(latch, "location", [(1, (0, 0, 0)), (30, (-.018, 0, 0)),
              (60, (0, 0, 0))], "Retraer pestillo")


def build(asset_id):
    if asset_id == 2:
        _lever()
    elif asset_id == 3:
        _lock()
    else:
        raise ValueError(asset_id)

