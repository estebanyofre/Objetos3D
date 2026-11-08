"""Árbol de vereda procedural. Paso 38: jacarandá (city-193), que reemplaza el fotoescaneo de Poly Haven de
3,86 millones de triángulos por ramas cónicas y hojas y flores en atlas con recorte alfa (≈70 000 triángulos).

Metros, Z arriba, apoyado en z = 0. Reutiliza branches() y leaf_cloud() de neighborhood.py.
"""
import math
import random

from mathutils import Vector

import pbr
from geo import box
from household import CUTTERS, cutter_box, cut, merge, finish
from neighborhood import leaf_cloud, branches, _soil, LIGUSTRINA, PITOSPORO

M = pbr.get

DESCRIPTIONS = {
    193: "Jacarandá de vereda de 7 m con tronco, copa aparasolada de ramas cónicas, follaje y racimos de flores lilas en atlas con recorte alfa, y cantero.",
}


def _grow(rng, p, d, length, radius, depth, segs, tips):
    """Rama recursiva: segmentos levemente curvos; al final se divide en 2–3 ramas más finas."""
    n = 3
    q = Vector(p)
    for k in range(n):
        d = (d + Vector((rng.uniform(-.15, .15), rng.uniform(-.15, .15), rng.uniform(-.05, .10)))).normalized()
        q2 = q + d * length / n
        r0 = radius * (1 - .25 * k / n)
        segs.append((q.copy(), q2.copy(), r0, radius * (1 - .25 * (k + 1) / n)))
        q = q2
    if depth == 0:
        tips.append((q, d))
        return
    for j in range(rng.choice((2, 2, 3))):
        a = rng.uniform(0, math.tau)
        side = Vector((math.cos(a), math.sin(a), 0))
        nd = (d * .65 + side * .55 + Vector((0, 0, .18))).normalized()
        _grow(rng, q, nd, length * rng.uniform(.62, .78), radius * .62, depth - 1, segs, tips)


def jacaranda():
    rng = random.Random(193)
    curb = box("Cantero", (0, 0, .08), (1.4, 1.4, .16), M("hormigon"), bevel=.01)
    cut(curb, cutter_box((0, 0, .1), (1.2, 1.2, .4)))
    _soil("Tierra", .58, .58, 0.0, .10)
    segs, tips = [], []
    trunk_top = Vector((.05, -.03, 2.4))
    # Anillo intermedio a 0,70 m: la física de Unity toma la sección del tronco entre 0,55 y 0,85 m.
    segs.append((Vector((0, 0, -.05)), Vector((.01, -.005, .70)), .24, .22))
    segs.append((Vector((.01, -.005, .70)), Vector((.02, -.01, 1.2)), .22, .20))
    segs.append((Vector((.02, -.01, 1.2)), trunk_top, .20, .17))
    for k in range(5):
        a = k * math.tau / 5 + rng.uniform(-.25, .25)
        d = Vector((math.cos(a) * .75, math.sin(a) * .75, .70)).normalized()
        _grow(rng, trunk_top, d, 2.1, .13, 3, segs, tips)
    branches("Ramas", segs, M("corteza"), sides=8)
    leaves, flowers = [], []
    for tip, d in tips:
        for k in range(150):
            u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(.3, .6))).normalized()
            base = tip + u * rng.uniform(.05, .85) * Vector((1, 1, .55))
            out = (base - tip).normalized() if (base - tip).length > 1e-3 else d
            droop = (out * .6 + Vector((0, 0, -.6)) + Vector((rng.uniform(-.3, .3), rng.uniform(-.3, .3), 0))).normalized()
            nrm = Vector((rng.uniform(-.4, .4), rng.uniform(-.4, .4), 1)).normalized()
            if rng.random() < .55:
                flowers.append((base, droop, nrm, rng.uniform(.16, .24), rng.randrange(len(LIGUSTRINA))))
            else:
                leaves.append((base, droop, nrm, rng.uniform(.18, .28), rng.randrange(len(PITOSPORO))))
    leaf_cloud("Follaje", leaves, PITOSPORO, M("hoja_pitosporo"))
    leaf_cloud("Flores", flowers, LIGUSTRINA, M("flor_jacaranda"))
    # Flores caídas en el cantero.
    fallen = [(Vector((rng.uniform(-.55, .55), rng.uniform(-.55, .55), .105)), Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)), Vector((0, 0, 1)), .10, rng.randrange(len(LIGUSTRINA))) for _ in range(120)]
    leaf_cloud("Flores caídas", fallen, LIGUSTRINA, M("flor_jacaranda"))


BUILDERS = {193: jacaranda}


def build(number):
    CUTTERS.clear()
    BUILDERS[number]()
    finish()
