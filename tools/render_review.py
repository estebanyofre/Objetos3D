"""Renders de revisión de calidad por asset (evidencia).

Uso: blender -b --factory-startup --python tools/render_review.py -- <salida_dir> <id> [<id> ...]
Para cada asset abre Catalogo/assets/<id>/model.blend y genera:
  <id>-general.png  vista en perspectiva 3/4 (lente 35 mm)
  <id>-cerca.png    primer plano en primera persona: cámara a 1,65 m de altura (o a la altura del objeto)
                    y a 0,9 m del punto más interesante (frente del objeto), lente 35 mm.
  Para sillón y cama también guarda vistas cercanas de costuras y fundas.
Solo se renderiza LOD0. Iluminación: cielo físico de Blender con sol a 40°.
"""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbr
from vegetation_specs import PLANTS, TREES
from vehicles import BUILDERS as VEHICLES
from vehicle_road_specs import NEW_ROAD
from measure_dimensions import world_bounds

ROOT = Path(__file__).resolve().parent.parent / "Catalogo"
MODEL_ROOT = Path(os.getenv("CITY_REVIEW_MODELS", ROOT / "assets")).resolve()
# Punto de interés del primer plano (coordenadas de mundo, m): lo que un jugador mira de cerca.
FOCUS = {
    "city-001": (.38, -.03, 1.0), "city-017": (0, -.05, .62), "city-029": (0, -.35, .5), "city-041": (.7, -.4, .7),
    "city-042": (0, -.2, .47), "city-064": (.7, -1.0, .5), "city-066": (0, -.32, 1.1), "city-067": (0, -.26, .6),
    "city-176": (0, -.06, 2.62), "city-177": (0, -.1, .4), "city-273": (0, .2, .55), "city-297": (0, -.7, 1.2),
    "city-298": (0, -.2, 1.25), "city-474": (-.56, 0, .5), "city-477": (.6, -.3, .6), "city-481": (.5, -2, 0),
    "city-482": (0, -.13, .5), "city-483": (0, -2, .25), "city-484": (.8, -.13, .5), "city-485": (0, -.13, .9),
    "city-486": (0, -1.5, 1.0),
    # Paso 16: arquitectura modular.
    "city-487": (.5, -.62, 1.44), "city-488": (0, -.15, 1.4), "city-489": (.3, -.125, .3), "city-490": (0, -.13, 2.35),
    "city-491": (.0, .0, 1.5), "city-492": (0, -.05, 1.05), "city-493": (.3, -.17, .03), "city-494": (.6, -1.0, .6),
    "city-495": (.45, -.6, .35),
    # Paso 17: señalética (centro de la cara impresa).
    "city-353": (0, -.05, 2.5), "city-352": (0, -.05, 2.52), "city-346": (0, -.05, 2.47), "city-347": (0, -.05, 2.47),
    "city-348": (0, -.05, 2.47), "city-349": (0, -.05, 2.52), "city-350": (0, -.05, 2.47), "city-351": (0, -.05, 2.47),
    "city-238": (0, -.05, 2.4), "city-239": (0, -.05, 2.4), "city-354": (0, -.05, 2.55), "city-345": (0, -.02, 3.05),
    "city-095": (0, -.005, 2.2), "city-135": (0, -.005, 1.6), "city-175": (0, -.005, 1.8), "city-230": (0, -.05, 2.8),
    "city-306": (0, -.05, 2.9), "city-307": (0, -.05, 1.4), "city-402": (0, -.01, 1.4), "city-403": (0, -.1, .95),
    "city-424": (0, -.01, .58), "city-425": (0, -.2, .62),
    # Paso 20: cocina, baño y electrodomésticos grandes.
    "city-033": (0, 0, .45), "city-046": (0, 0, 1.0), "city-047": (0, .2, .82), "city-051": (-.15, 0, .1),
    "city-053": (0, 0, .78), "city-062": (0, .2, .88), "city-063": (0, .2, .88), "city-072": (0, -.1, .42),
    "city-073": (0, -.06, .32), "city-074": (0, 0, .42), "city-075": (-.5, 0, .35), "city-076": (0, .3, 1.1),
    "city-077": (.5, 0, 1.0), "city-079": (0, 0, .6), "city-080": (0, 0, .6), "city-150": (0, -.1, 1.25),
    # Paso 21: mobiliario interior.
    "city-008": (0, 0, 1.55), "city-010": (0, -.1, .72), "city-019": (0, 0, 1.4), "city-021": (.3, 0, .7),
    "city-022": (.2, 0, .8), "city-026": (0, .1, .7), "city-027": (0, 0, .5), "city-028": (0, -.1, .45),
    "city-045": (0, 0, 1.35), "city-069": (0, 0, .5), "city-146": (0, 0, .5), "city-158": (0, 0, .75),
    "city-159": (0, 0, .6), "city-511": (0, 0, .7), "city-512": (.5, .4, .95), "city-513": (0, 0, 1.2),
    "city-514": (0, -.2, .7), "city-515": (.2, 0, .7), "city-516": (0, 0, 1.0), "city-517": (.1, 0, 1.8),
    "city-520": (0, .4, 1.1), "city-521": (0, 0, .9), "city-522": (0, -.1, 1.15), "city-523": (-.4, -.1, .9),
    "city-524": (0, 0, 1.2),
    # Paso 22: acceso, circulación e incendio.
    "city-081": (0, -.6, 1.2), "city-082": (0, -.5, .8), "city-083": (0, 0, 1.0), "city-084": (0, 0, 1.2),
    "city-088": (0, .6, 1.2), "city-090": (0, 1.0, .9), "city-091": (0, 0, .7), "city-092": (0, 0, .9),
    "city-093": (0, 0, .5), "city-094": (.3, .4, .6), "city-098": (0, 0, .5),
    # Paso 23: servicios, envolvente y equipamiento.
    "city-110": (0, -.3, .9), "city-112": (0, -.1, .6), "city-113": (0, -.3, .8), "city-122": (0, 0, .35),
    "city-123": (0, 0, .7), "city-124": (0, 0, 1.5), "city-125": (0, 0, 1.5), "city-127": (0, 0, 1.2),
    "city-128": (0, 0, 1.4), "city-130": (1.9, 0, .1), "city-132": (.5, 0, 1.0), "city-133": (0, 0, 1.1),
    "city-136": (0, 0, .5), "city-137": (0, 0, 1.2), "city-139": (0, 0, .9), "city-148": (0, 0, 1.1),
    "city-160": (0, -.15, 2.3),
}
# Objetos chicos o que en el juego van montados en pared o en mesada: cámara (posición, objetivo) a 0,3–0,7 m.
CLOSE = {
    "city-014": ((.12, -.25, .14), (0, 0, .0625)), "city-015": ((.12, -.25, .14), (0, 0, .0625)),
    "city-016": ((.10, -.22, .10), (0, 0, .043)), "city-024": ((.35, -.6, .35), (.15, 0, .14)),
    "city-034": ((.10, -.20, .20), (0, 0, .02)), "city-048": ((.20, -.55, .40), (0, 0, .17)),
    "city-049": ((.15, -.55, .35), (.1, 0, .15)), "city-050": ((.35, -.7, .45), (0, .1, .2)),
    "city-052": ((.25, -.45, .45), (0, -.08, .22)), "city-054": ((.30, -.40, .35), (0, 0, .12)),
    "city-055": ((.25, -.40, .35), (0, 0, .13)), "city-056": ((.25, -.45, .40), (0, -.03, .18)),
    "city-057": ((.25, -.45, .45), (0, 0, .22)), "city-058": ((.25, -.45, .45), (0, 0, .20)),
    "city-060": ((.25, -.55, .45), (0, 0, .1)), "city-061": ((.3, -.9, .6), (0, .1, .4)),
    "city-070": ((.15, -.55, .35), (-.05, -.23, .02)), "city-078": ((.3, -.9, .6), (0, 0, .4)),
    "city-151": ((.3, -.6, 1.6), (0, .07, 1.48)), "city-152": ((.12, -.22, .10), (-.05, 0, .022)),
    "city-153": ((.12, -.22, .10), (0, 0, .022)), "city-154": ((.10, -.22, .10), (-.05, 0, .02)),
    "city-155": ((.15, -.25, .22), (0, 0, .03)), "city-156": ((.20, -.40, .25), (-.05, -.1, .06)),
    "city-009": ((.30, -.55, .75), (0, 0, .45)), "city-020": ((.80, -.50, .35), (.95, 0, .06)),
    "city-025": ((.35, -.70, .70), (.2, 0, .35)), "city-036": ((.6, -1.2, .9), (0, 0, 0)),
    "city-518": ((.30, -.70, .70), (0, -.2, .4)), "city-519": ((.40, -.80, .70), (0, 0, .35)),
    "city-085": ((.12, -.35, .25), (0, 0, .16)), "city-086": ((.15, -.30, .20), (0, 0, .06)),
    "city-087": ((.08, -.20, .10), (0, 0, .06)), "city-089": ((.15, -.45, .40), (0, 0, .30)),
    "city-096": ((.20, -.45, .10), (0, 0, .05)), "city-097": ((.25, -.60, .55), (0, 0, .30)),
    "city-099": ((.30, -.80, .60), (0, -.1, .03)), "city-100": ((.10, -.20, .12), (0, 0, .04)),
    "city-101": ((.12, -.20, .12), (0, 0, .02)), "city-102": ((.15, -.35, .15), (0, 0, .09)),
    "city-103": ((.20, -.55, .25), (0, 0, .15)),
    "city-104": ((.12, -.40, .20), (0, 0, .12)), "city-105": ((.30, -.80, .55), (0, 0, .30)),
    "city-109": ((.15, -.45, .35), (0, 0, .25)), "city-114": ((.30, -.50, .40), (.05, 0, .15)),
    "city-116": ((.10, -.20, .12), (0, 0, .04)), "city-117": ((.30, -.90, .70), (0, 0, .45)),
    "city-118": ((.12, -.25, .15), (0, 0, .07)), "city-119": ((.35, -.60, .60), (0, 0, .30)),
    "city-120": ((.15, -.30, .30), (0, 0, .01)), "city-121": ((.25, -.45, .40), (0, 0, .08)),
    "city-129": ((.80, -1.4, .90), (0, 0, .30)), "city-131": ((.35, -.60, .50), (0, 0, .15)),
    "city-134": ((.15, -.40, .25), (0, 0, .10)), "city-140": ((.40, -.90, .90), (0, 0, .50)),
    "city-141": ((.40, -.80, .70), (0, 0, .30)), "city-142": ((.12, -.35, .20), (0, 0, .12)),
    "city-143": ((.12, -.30, .15), (0, 0, .10)), "city-144": ((.15, -.40, .25), (0, 0, .15)),
    "city-145": ((.30, -.70, 1.30), (0, 0, .95)), "city-149": ((.20, -.50, 1.20), (0, 0, 1.05)),
    # Paso 24 (PR-H1).
    "city-166": ((-1.2, -1.0, 1.0), (-1.6, 0, .55)), "city-167": ((.6, -1.2, 1.3), (0, 0, 1.05)),
    "city-172": ((.35, -.9, 1.3), (0, 0, .85)), "city-173": ((.30, -.75, .75), (0, .1, .50)),
    "city-174": ((.30, -.75, 1.45), (0, 0, 1.25)), "city-178": ((.5, -1.2, .7), (0, -1.55, 1.0)),
    "city-180": ((3.5, -.5, .55), (3.9, 0, .45)), "city-181": ((.25, -.55, .75), (0, 0, .62)),
    "city-185": ((.45, -.8, .55), (0, -.1, .45)), "city-186": ((1.0, -1.6, 1.1), (.3, -.4, .9)),
    "city-187": ((-1.0, -1.6, 1.0), (-.6, -.6, .40)), "city-188": ((.5, -1.0, .9), (0, .3, .45)),
    "city-190": ((.35, -.70, .40), (0, 0, .15)), "city-194": ((.35, -.70, .60), (0, 0, .05)),
    "city-195": ((.6, -1.3, 1.1), (0, 0, .55)), "city-196": ((.5, -1.3, 1.1), (0, -.3, .9)),
    "city-192": ((.4, -1.0, .80), (0, 0, .22)), "city-170": ((.8, -1.6, 1.8), (1.1, 0, 1.6)),
    "city-171": ((.2, -1.6, 1.65), (-.9, -.15, 2.6)), "city-184": ((.7, -1.3, 1.95), (0, -.3, 1.85)),
    # Paso 25 (PR-H2).
    "city-200": ((1.5, -3.2, 2.6), (0, -.5, 1.2)), "city-201": ((.6, -1.0, 1.0), (-.1, 0, .5)),
    "city-202": ((1.5, -1.4, 1.2), (1.2, -.2, .7)), "city-203": ((.5, -1.3, 1.5), (0, 0, 1.15)),
    "city-204": ((.6, -1.6, 1.4), (0, -.4, 1.05)), "city-206": ((.9, -1.2, .9), (0, 0, .35)),
    "city-207": ((.8, -1.5, 1.65), (0, 0, 2.2)), "city-208": ((.8, -1.6, 1.4), (0, 0, .7)),
    "city-209": ((1.2, -2.2, 1.65), (.5, 0, 2.4)), "city-210": ((1.0, -2.8, 1.65), (0, 0, 1.5)),
    "city-211": ((.8, -1.8, 1.2), (0, -.3, .8)), "city-212": ((-1.6, -.8, .8), (-.4, 0, .4)),
    "city-213": ((.25, -.45, .40), (0, 0, .05)), "city-214": ((.25, -.55, .45), (0, 0, .2)),
    "city-215": ((.35, -.80, .65), (0, 0, .32)), "city-216": ((.9, -1.4, 1.3), (0, 0, .8)),
    "city-217": ((1.0, -2.0, 1.65), (0, 0, 1.6)), "city-218": ((.4, -.9, 1.5), (0, 0, 1.15)),
    "city-219": ((.6, -1.6, 1.3), (0, -.3, .9)), "city-220": ((.5, -1.1, .8), (0, 0, .45)),
    "city-221": ((.5, -1.0, 1.1), (0, 0, .75)), "city-229": ((.9, -1.0, 1.3), (0, 0, .7)),
    "city-231": ((.8, -2.2, 1.65), (0, 0, 1.4)), "city-232": ((.6, -1.2, 1.3), (.4, 0, .8)),
    "city-233": ((.4, -1.0, 1.6), (0, 0, 1.5)), "city-234": ((.3, -.7, .9), (0, 0, .7)),
    "city-237": ((.4, -1.6, 2.2), (0, -.3, 2.45)),
    # Paso 26 (PR-K1).
    "city-401": ((1.0, -3.2, 1.8), (0, 0, 2.4)), "city-404": ((.6, -1.6, 1.2), (0, 0, .05)),
    "city-405": ((.6, -1.6, 1.2), (0, 0, .1)), "city-407": ((1.2, -2.2, 1.65), (0, 0, .7)),
    "city-408": ((1.2, -2.4, 1.65), (0, -.2, .4)), "city-409": ((.8, -1.4, 1.2), (0, 0, .65)),
    "city-410": ((.7, -1.3, 1.0), (0, 0, .45)), "city-412": ((.5, -1.0, 1.5), (0, 0, .95)),
    "city-413": ((.4, -.9, 1.2), (0, 0, .7)), "city-414": ((.5, -1.2, 1.1), (0, 0, .7)),
    "city-415": ((.5, -1.0, 1.3), (0, 0, .85)), "city-416": ((.4, -.9, 1.3), (0, 0, 1.0)),
    "city-417": ((1.2, -3.2, 1.65), (0, -1, 1.4)), "city-418": ((.4, -1.1, 1.2), (0, -.3, .85)),
    "city-419": ((.5, -2.6, 1.65), (0, 0, 1.8)), "city-420": ((1.0, -2.8, 1.65), (0, 0, 1.2)),
    "city-421": ((.6, 1.8, 1.4), (0, 0, 1.25)), "city-422": ((2.0, -3.5, 1.65), (0, 0, 2.5)),
    "city-423": ((.4, -.9, 1.4), (0, 0, 1.2)),
    # Paso 28 (revisión humana).
    "city-022": ((.75, .45, 1.0), (.50, .03, .65)), "city-139": ((.9, -2.0, 1.65), (0, .3, 1.3)),
    "city-140": ((.6, -1.0, 1.0), (.1, 0, .5)), "city-522": ((.5, 1.0, 1.6), (0, 0, 1.15)),
    "city-523": ((-1.2, -1.3, 1.4), (-.3, -.1, .85)), "city-542": ((.3, -.8, 1.3), (-.35, 0, 1.0)),
    "city-544": ((.2, -1.0, 1.3), (0, 0, 1.0)), "city-545": ((.2, -1.0, 1.3), (0, 0, 1.0)),
    "city-548": ((.3, -.8, 1.3), (-.35, 0, 1.0)),
    "city-094": ((1.6, -2.2, 1.4), (.3, -.4, .5)), "city-098": ((.30, -.85, .75), (0, .1, .45)),
    "city-110": ((.9, -1.6, 1.9), (.2, -.2, 1.45)), "city-204": ((.6, -1.6, 1.4), (0, -.5, 1.1)),
    "city-231": ((1.4, -.3, 1.65), (0, 0, 1.0)),
    # Paso 29 (PR-K2).
    "city-426": ((1.2, -2.0, 1.65), (0, 0, 1.3)), "city-427": ((.45, -.75, 1.35), (0, 0, .95)),
    "city-428": ((.6, -1.6, 1.65), (0, 0, 1.4)), "city-429": ((.9, -1.9, 1.4), (0, 0, .2)),
    "city-430": ((.8, -1.7, 1.3), (0, 0, .5)), "city-431": ((1.0, -2.2, 1.5), (0, 0, .15)),
    "city-432": ((.5, -1.0, .9), (0, 0, .05)), "city-433": ((1.5, -2.6, 1.6), (0, 0, .6)),
    "city-434": ((.9, -2.2, 1.4), (0, 0, .8)), "city-435": ((1.0, -2.2, 1.5), (0, 0, .1)),
    "city-436": ((2.4, -3.0, 1.65), (0, 0, .8)), "city-440": ((.4, -.8, 1.65), (0, -.05, 1.55)),
    "city-441": ((.5, -1.2, 1.3), (0, 0, 1.0)), "city-442": ((.7, -1.4, 1.3), (0, 0, .7)),
    "city-443": ((.6, -.9, 1.6), (.33, 0, 1.45)), "city-444": ((.35, -.7, 1.1), (0, 0, .68)),
    "city-445": ((.4, -.9, 1.2), (0, 0, .68)), "city-446": ((1.4, -4.0, 1.65), (0, -1.5, 1.4)),
    "city-447": ((.9, -2.4, 1.65), (0, 0, 1.0)), "city-448": ((.6, -1.0, 1.1), (0, 0, .6)),
    "city-449": ((.9, -1.2, 1.1), (0, 0, .5)),
    # Paso 32 (PR-L1) y paso 33 (PR-L2).
    "city-013": ((.25, -.55, .40), (0, -.08, .24)), "city-498": ((.45, -.75, .65), (0, 0, .2)),
    "city-286": ((3.2, 7.3, 3.3), (0, 4.32, 1.04)),
    "city-299": ((3.45, -.40, 1.65), (1.0, .42, 1.77)),
    "city-374": ((1.47, -.41, 1.62), (0, -.49, .57)),
    "city-500": ((.35, -.65, .55), (0, 0, .25)), "city-509": ((.33, -.62, .47), (0, 0, .24)),
    "city-534": ((.40, -1.07, .91), (0, -.23, .68)),
    "city-536": ((.56, -.94, .84), (-.12, .0, .57)),
    "city-525": ((.35, -.90, 1.40), (0, -.1, 1.15)), "city-497": ((.6, -1.4, 1.3), (0, 0, .9)),
    "city-496": ((.45, -1.3, 1.5), (0, 0, 1.1)), "city-503": ((.5, -1.2, 1.4), (0, 0, .95)),
    "city-535": ((.45, -.9, .80), (0, 0, .45)), "city-529": ((.4, -1.1, 1.3), (0, 0, .9)),
    # Piezas de fachada colgadas (el piso de referencia queda a su altura): cámara por encima de su base.
    "city-357": ((1.0, -1.7, 2.95), (0, -.45, 2.6)), "city-359": ((1.6, -3.6, 3.7), (0, -.75, 2.85)),
    "city-360": ((2.2, -4.8, 3.4), (0, -1.2, 2.5)), "city-362": ((1.2, -3.2, 1.9), (0, 0, 1.5)),
    "city-366": ((1.4, -2.2, 4.4), (.5, 0, 3.6)), "city-368": ((1.2, -3.0, 3.2), (0, -1.2, 3.0)),
    # Paso 31: revisión humana, vistas desde la calzada hacia la boca y la rejilla.
    "city-384": ((.35, -.75, .55), (0, 0, -.08)), "city-385": ((.45, 1.05, .45), (0, -.05, .02)),
    # Paso 30 (PR-K3).
    "city-451": ((-.15, -.45, .40), (.15, 0, .06)), "city-452": ((-.15, -.40, .35), (.12, 0, .05)),
    "city-453": ((.02, -.17, .16), (-.04, 0, .01)), "city-454": ((.7, -1.0, .9), (0, 0, .3)),
    "city-455": ((.45, -.9, .55), (0, -.3, .15)), "city-458": ((.6, -1.4, 1.3), (0, 0, .9)),
    "city-459": ((.25, -.45, 1.1), (0, -.06, .97)), "city-460": ((.5, -1.0, .6), (0, -.2, .07)),
    "city-461": ((.25, -.45, .40), (0, 0, .25)), "city-462": ((.25, -.45, .65), (0, 0, .45)),
    "city-463": ((.3, -.55, .80), (0, 0, .5)), "city-465": ((.25, -.6, 1.25), (0, -.18, 1.1)),
    "city-466": ((1.2, -2.2, 1.65), (0, 0, .5)), "city-479": ((1.4, -2.2, 1.65), (0, 0, .25)),
    "city-464": ((1.4, -1.5, 1.9), (1.2, 0, 2.3)), "city-467": ((1.0, -1.5, 1.4), (0, .1, .6)),
    "city-468": ((.9, -2.0, 1.65), (0, 0, 1.5)), "city-469": ((.8, -1.3, 1.3), (0, 0, .65)),
    "city-470": ((1.0, -1.4, 1.5), (0, .1, .8)), "city-471": ((.9, -1.4, 1.3), (0, .1, .7)),
    "city-472": ((.7, -1.5, 1.65), (0, 0, 1.4)), "city-473": ((.7, -2.0, 1.6), (0, 0, 1.0)),
    "city-475": ((2.4, -2.8, 2.2), (.8, 0, 1.0)), "city-476": ((.9, -1.8, 1.1), (0, 0, .45)),
    "city-478": ((1.6, -3.4, 2.0), (0, 0, 1.4)), "city-480": ((7.0, -2.0, 1.8), (6.9, 0, .9)),
    "city-169": ((.8, -1.4, 1.3), (0, 0, 1.0)), "city-035": ((.4, -.8, .5), (0, 0, .25)),
}
args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0]).resolve()
out.mkdir(parents=True, exist_ok=True)


def setup(scene):
    scene.render.engine = "CYCLES"
    print("Dispositivo de render:", pbr.enable_gpu(scene))
    scene.cycles.samples = 64
    scene.cycles.adaptive_threshold = .02
    scene.cycles.use_denoising = True
    # Vidrio en cantidad (botellas, vitrinas): sin límite de rebotes un render tardaba ~7 min (paso 32).
    scene.cycles.max_bounces, scene.cycles.transmission_bounces, scene.cycles.glossy_bounces = 6, 6, 3
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.caustics_reflective = scene.cycles.caustics_refractive = False
    scene.view_settings.view_transform = "AgX"
    scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
    world = bpy.data.worlds.new("Cielo de revisión")
    world.use_nodes = True
    sky = world.node_tree.nodes.new("ShaderNodeTexSky")
    sky.sun_elevation, sky.sun_rotation = math.radians(40), math.radians(150)
    world.node_tree.links.new(sky.outputs["Color"], world.node_tree.nodes["Background"].inputs["Color"])
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = .045
    scene.world = world


def camera(scene, location, target, lens=35):
    data = bpy.data.cameras.new("Cámara de revisión")
    data.lens = lens
    data.clip_start = .01
    cam = bpy.data.objects.new("Cámara de revisión", data)
    scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    return cam


for asset_id in args[1:]:
    bpy.ops.wm.open_mainfile(filepath=str(MODEL_ROOT / asset_id / "model.blend"))
    scene = bpy.context.scene
    scene.frame_set(1)
    for obj in scene.objects:
        if obj.type == "MESH":
            obj.hide_render = obj.name.endswith(("_LOD1", "_LOD2"))
        if obj.type in {"CAMERA", "LIGHT"}:
            bpy.data.objects.remove(obj, do_unlink=True)
    meshes = [o for o in scene.objects if o.type == "MESH" and not o.hide_render]
    bounds = world_bounds(meshes, bpy.context.evaluated_depsgraph_get())
    lo, hi = (Vector(values.tolist()) for values in bounds)
    center, size = (lo + hi) / 2, hi - lo
    # Piso de referencia de hormigón si existe en la biblioteca; si no, gris neutro.
    bpy.ops.mesh.primitive_plane_add(size=max(size.x, size.y) * 4 + 4, location=(center.x, center.y, lo.z - .001))
    floor = bpy.context.object
    floor_mat = bpy.data.materials.new("Piso neutro")
    floor_mat.use_nodes = True
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.18, .18, .18, 1)
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .8
    floor.data.materials.append(floor_mat)
    setup(scene)
    number = int(asset_id.split("-")[1])
    if number in PLANTS or number in TREES or 595 <= number <= 670:
        scene.render.resolution_x, scene.render.resolution_y = 1120, 700
        scene.cycles.samples = 40
        scene.cycles.transparent_max_bounces = 16
    if number == 269:
        scene.render.resolution_x, scene.render.resolution_y = 1200, 750
        scene.cycles.samples = 24
    if number in VEHICLES or number in NEW_ROAD:
        scene.render.resolution_x, scene.render.resolution_y = 960, 600
        scene.cycles.samples = 20
        scene.cycles.transparent_max_bounces = 12
    # Vista general: la esfera que envuelve el objeto entra completa en el encuadre vertical (lente 35 mm, 16:10).
    radius = max(size.length / 2, .25)
    fov = 2 * math.atan(18 / 35 / 1.6)
    distance = radius / math.sin(fov / 2) * 1.08
    direction = Vector((.55, -.8, .38)).normalized()
    camera(scene, center + direction * distance, center)
    scene.render.filepath = str(out / f"{asset_id}-general.png")
    bpy.ops.render.render(write_still=True)
    if number == 299:
        scene.frame_set(30)
    # Primer plano en primera persona: ojos a 1,65 m, a 0,9 m por delante del punto de interés.
    focus = Vector(FOCUS.get(asset_id, (center.x, lo.y, center.z)))
    if number in TREES:
        radius = TREES[number].trunk
        camera(scene, (.42, -radius - 1.0, 1.65), (0, -radius * .7, 1.51))
    elif number in PLANTS:
        focus = Vector((center.x, center.y - size.y * .15, hi.z - size.z * .31))
        camera(scene, (focus.x + .40, focus.y - .78, 1.65), focus)
    elif number == 269:
        camera(scene, (-2.0, -25, 1.65), (-6, -11, 1.65), lens=27)
    elif 595 <= number <= 670 and not 641 <= number <= 646:
        reach = max(.18,min(.8,max(size.x,size.y)*.65))
        camera(scene, center+Vector((reach*.35,-reach,reach*.9)),center)
    elif asset_id in CLOSE:
        camera(scene, Vector(CLOSE[asset_id][0]), Vector(CLOSE[asset_id][1]))
    elif number in VEHICLES or number in NEW_ROAD:
        reach = min(1.48,max(.46,size.x*.68))
        focus = Vector((hi.x*.6,lo.y+min(size.y*.36,1.22),min(1.16,center.z)))
        camera(scene, (hi.x+reach,focus.y-reach*1.17,1.65), focus, lens=38)
    else:
        camera(scene, Vector((focus.x + .35, focus.y - .9, 1.65)), focus)
    scene.render.filepath = str(out / f"{asset_id}-cerca.png")
    bpy.ops.render.render(write_still=True)
    if number == 671:
        views = (
            ("frente", (0, -8, .95), (0, 0, .74), 57),
            ("perfil", (-8, 0, 1.05), (0, 0, .74), 53),
            ("planta", (0, 0, 8), (0, 0, 0), 48),
            ("trasera", (-4.9, 6.2, 2.2), (0, 0, .76), 52),
        )
        for label, eye, aim, lens in views:
            camera(scene, eye, aim, lens)
            scene.render.filepath = str(out / f"{asset_id}-{label}.png")
            bpy.ops.render.render(write_still=True)
        for corner in ("FrontLeft", "RearLeft", "FrontRight", "RearRight"):
            door = scene.objects["AetherDoor" + corner]
            door.rotation_euler.z = math.radians(64 if corner.endswith("Left") else -64)
        camera(scene, (-4.8, -.48, 2.37), (-.18, .03, .69), 36)
        scene.render.filepath = str(out / f"{asset_id}-puertas.png")
        bpy.ops.render.render(write_still=True)
    if number == 227:
        for label, eye, target, lens in (
            ("parrilla", (.72, -4.28, 1.14), (0, -2.62, .76), 34),
            ("caja", (1.78, 4.26, 2.57), (0, 1.62, .91), 36),
            ("perfil", (8.6, 0, 1.35), (0, 0, .93), 46),
        ):
            camera(scene, eye, target, lens=lens)
            scene.render.filepath = str(out / f"{asset_id}-{label}.png")
            bpy.ops.render.render(write_still=True)
    if number == 280 and scene.frame_end >= 30:
        for view, position, target, lens in (
            ("frente", (0, -7.8, 1.52), (0, -1.85, 1.43), 52),
            ("lateral", (8.6, 0, 1.58), (0, 0, 1.35), 48),
        ):
            camera(scene, position, target, lens=lens)
            scene.render.filepath = str(out / f"{asset_id}-{view}.png")
            bpy.ops.render.render(write_still=True)
        scene.frame_set(30)
        camera(scene, (1.2, 4.25, 1.65), (0, 2.1, 1.35), lens=32)
        scene.render.filepath = str(out / f"{asset_id}-puertas.png")
        bpy.ops.render.render(write_still=True)
    if number == 269:
        for x in (-17.3, -7.8, 2.5):
            for y in (-12, -4, 4, 12):
                data = bpy.data.lights.new("Luz de inspección interior", "AREA")
                data.energy, data.shape, data.size = 110, "DISK", .55
                light = bpy.data.objects.new(data.name, data)
                scene.collection.objects.link(light)
                light.location = (x, y, 5.87)
        views = {
            "descanso": ((16.6, 15.9, 4.95), (10, 9, 3.65), 22),
            "plazas": ((-9.3, 8, 4.95), (-7.5, -6, 4.65), 24),
            "cubierta": ((34, 23, 24), (6, 0, 4), 30),
        }
        for view, (position, target, lens) in views.items():
            camera(scene, position, target, lens)
            scene.render.filepath = str(out / f"{asset_id}-{view}.png")
            bpy.ops.render.render(write_still=True)
    if 655 <= number <= 658:
        floor.hide_render = True
        focus = Vector((center.x, center.y, lo.z * .5))
        under = Vector((center.x + size.x * .28, center.y - size.x * .98, lo.z - size.x * .13))
        camera(scene, under, focus)
        scene.render.filepath = str(out / f"{asset_id}-casco.png")
        bpy.ops.render.render(write_still=True)
    if asset_id == "city-029":
        light = bpy.data.lights.new("Relleno para inspeccionar costuras", "AREA")
        light.energy = 120
        light.shape = "DISK"
        light.size = 1.2
        lamp = bpy.data.objects.new(light.name, light)
        scene.collection.objects.link(lamp)
        lamp.location = (1.25, -.75, 1.4)
        lamp.rotation_euler = (Vector((.33, -.23, .48))-lamp.location).to_track_quat("-Z", "Y").to_euler()
        camera(scene, (.78, -.90, 1.43), (.25, -.20, .51))
        scene.render.filepath = str(out / f"{asset_id}-costura.png")
        bpy.ops.render.render(write_still=True)
    elif asset_id == "city-064":
        camera(scene, (.48, -.31, 1.65), (0, .64, .63))
        scene.render.filepath = str(out / f"{asset_id}-fundas.png")
        bpy.ops.render.render(write_still=True)
    print("REVISION", asset_id, "medidas", [round(v, 3) for v in size])
