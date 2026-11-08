"""Puertas interactivas del catálogo, modeladas en metros con Z vertical."""
import math

import pbr
from geo import box, cylinder, tube_path, pivot, keyframes

VARIANTS = {
    541: dict(name="Puerta clásica de roble", description="Hoja de madera con dos paneles y herrajes satinados.", opening="batiente izquierda", frameWidth=1.00, frameHeight=2.18, leafWidths=[.88], interactive=True),
    542: dict(name="Puerta moderna de nogal", description="Hoja lisa de nogal con líneas horizontales y manija metálica.", opening="batiente derecha", frameWidth=1.04, frameHeight=2.20, leafWidths=[.92], interactive=True),
    543: dict(name="Puerta vidriada industrial", description="Bastidor oscuro con vidrio dividido y tirador vertical.", opening="batiente izquierda", frameWidth=1.02, frameHeight=2.24, leafWidths=[.90], interactive=True),
    544: dict(name="Puerta doble francesa", description="Dos hojas vidriadas con perfiles claros y montantes.", opening="doble batiente", frameWidth=1.92, frameHeight=2.24, leafWidths=[.90, .90], interactive=True),
    545: dict(name="Puerta doble de madera", description="Dos hojas de roble con tableros y manijas enfrentadas.", opening="doble batiente", frameWidth=1.84, frameHeight=2.18, leafWidths=[.86, .86], interactive=True),
    546: dict(name="Puerta corrediza de granero", description="Puerta de madera sobre riel exterior con herrajes vistos.", opening="corrediza exterior", frameWidth=1.06, frameHeight=2.24, leafWidths=[1.00], interactive=True),
    547: dict(name="Puerta corrediza embutida", description="Hoja lisa de madera clara con guía superior y tirador embutido.", opening="corrediza embutida", frameWidth=1.02, frameHeight=2.20, leafWidths=[.96], interactive=True),
    548: dict(name="Puerta de servicio metálica", description="Puerta de acero con placa de protección y manija de palanca.", opening="batiente derecha", frameWidth=1.00, frameHeight=2.18, leafWidths=[.88], interactive=True),
    549: dict(name="Puerta de entrada roja", description="Puerta roja con paneles y mirilla metálica.", opening="batiente izquierda", frameWidth=.94, frameHeight=2.16, leafWidths=[.82], interactive=True),
    550: dict(name="Puerta doble industrial", description="Dos hojas metálicas con ventanillas y barras de empuje.", opening="doble batiente", frameWidth=1.88, frameHeight=2.24, leafWidths=[.88, .88], interactive=True),
}


def _frame(w, h, mat, sliding=False, pocket=False):
    jamb = .05 if not sliding else .03
    for side in (-1, 1):
        x = side * (w / 2 - jamb / 2)
        if pocket and side == 1:
            for y in (-.0525, .0525):
                box("Jamba partida", (x, y, h / 2), (jamb, .035, h), mat, .003)
        else:
            box("Jamba", (x, 0, h / 2), (jamb, .14, h), mat, .003)
    box("Cabezal", (0, 0, h - .025), (w - 2 * jamb, .14, .05), mat, .003)
    if not sliding:
        for side in (-1, 1):
            box("Tope de jamba", (side * (w / 2 - jamb - .006), .040, (h - .05) / 2), (.012, .025, h - .05), mat, .0015)
        box("Tope superior", (0, .040, h - .059), (w - 2 * jamb, .025, .018), mat, .0015)


def _leaf(root, cx, width, height, style, material, metal, glass, y=0):
    before = set(root.children)
    bottom, thickness = .015, .045
    zmid = bottom + height / 2
    if style in ("glass", "french", "industrial"):
        stile, rail = .075, .12
        for s in (-1, 1):
            box("Larguero", (cx + s * (width / 2 - stile / 2), y, zmid), (stile, thickness, height), material, .003, root)
        box("Travesaño inferior", (cx, y, bottom + rail / 2), (width - 2 * stile, thickness, rail), material, .003, root)
        box("Travesaño superior", (cx, y, bottom + height - rail / 2), (width - 2 * stile, thickness, rail), material, .003, root)
        if style == "industrial":
            box("Panel inferior", (cx, y, bottom + .70), (width - 2 * stile, .032, 1.16), material, .002, root)
            box("Travesaño intermedio", (cx, y, bottom + 1.29), (width - 2 * stile, thickness, .055), material, .002, root)
            box("Cristal de seguridad", (cx, y, bottom + 1.66), (width - 2 * stile, .008, .72), glass, 0, root)
            box("Barra de empuje", (cx, y - .055, 1.04), (width - .22, .035, .035), metal, .008, root)
        else:
            box("Cristal", (cx, y, zmid), (width - 2 * stile + .008, .008, height - 2 * rail + .008), glass, 0, root)
            for z in (bottom + height * .38, bottom + height * .68):
                box("Junquillo horizontal", (cx, y - .026, z), (width - 2 * stile, .012, .025), material, .002, root)
            if style == "french":
                box("Junquillo vertical", (cx, y - .026, zmid), (.025, .012, height - 2 * rail), material, .002, root)
    else:
        box("Hoja estructural", (cx, y, zmid), (width, thickness, height), material, .004, root)
        if style in ("classic", "red"):
            for z, hh in ((.56, .65), (1.55, .75)):
                for face in (-1, 1):
                    box("Tablero moldurado", (cx, y + face * .024, z), (width - .23, .008, hh), material, .008, root)
        if style == "modern":
            for z in (.45, .85, 1.25, 1.65):
                box("Filete decorativo", (cx, y - .024, z), (width - .08, .003, .007), metal, .001, root)
        if style == "barn":
            for s in (-1, 1):
                box("Banda vertical", (cx + s * (width / 2 - .055), y - .027, zmid), (.09, .012, height - .04), material, .002, root)
            for z in (.20, height - .16):
                box("Banda horizontal", (cx, y - .027, z), (width - .12, .012, .09), material, .002, root)
        if style == "service":
            box("Placa de protección", (cx, y - .024, .22), (width - .08, .006, .36), metal, .002, root)
        if style == "red":
            cylinder("Mirilla", (cx, y - .026, 1.57), .012, .008, metal, 20, (math.pi / 2, 0, 0), parent=root)

    for obj in set(root.children) - before:
        if not obj.name.startswith(("Mirilla", "Barra de empuje", "Placa de protección")):
            obj["city_leaf_structure"] = True


def _handle(root, x, y, metal, sliding=False, toward=-1):
    """Manija de palanca a ambos lados; toward es el sentido (±1 en X) hacia las bisagras, adonde apunta la palanca."""
    if sliding:
        box("Tirador embutido", (x, y - .025, 1.02), (.035, .006, .14), metal, .004, root)
    else:
        for face in (-1, 1):
            yy = y + face * .029
            cylinder("Roseta", (x, yy, 1.02), .026, .008, metal, 24, (math.pi / 2, 0, 0), parent=root)
            tube_path("Manija", [(x, yy, 1.02), (x, yy + face * .05, 1.02), (x + toward * .10, yy + face * .05, 1.02)], .009, metal, root)


def build(asset_id):
    v = VARIANTS[asset_id]
    styles = {541: ("classic", "roble_natural"), 542: ("modern", "nogal"), 543: ("glass", "acero_grafito"), 544: ("french", "roble_claro"), 545: ("classic", "roble_dorado"), 546: ("barn", "roble_natural"), 547: ("modern", "roble_claro"), 548: ("service", "acero_grafito"), 549: ("red", "esmalte_rojo"), 550: ("industrial", "acero_grafito")}
    style, slug = styles[asset_id]
    material, metal, glass = pbr.get(slug), pbr.get("acero_cepillado"), pbr.get("vidrio")
    w, h = v["frameWidth"], v["frameHeight"]
    sliding = asset_id in (546, 547)
    _frame(w, h, material, sliding, asset_id == 547)
    leaf_height = h - .075
    widths = v["leafWidths"]
    for i, lw in enumerate(widths):
        cx = 0 if len(widths) == 1 else (-1 if i == 0 else 1) * (lw / 2 + .003)
        side = (-1 if i == 0 else 1) if len(widths) == 2 else (1 if asset_id in (542, 548) else -1)
        y = -.10 if asset_id == 546 else 0
        hinge_x = cx + side * lw / 2
        root = pivot("Hoja movil %d" % (i + 1), (0, 0, 0) if sliding else (hinge_x, y - .025, 0))
        root["city_leaf"] = True
        root["city_leaf_width"] = lw
        _leaf(root, cx, lw, leaf_height, style, material, metal, glass, y)
        handle_x = cx - side * (lw / 2 - .08)
        if asset_id == 543:
            for face in (-1, 1):
                yy = y + face * .025
                tube_path("Tirador vertical", [(handle_x, yy, .88), (handle_x, yy + face * .05, .88), (handle_x, yy + face * .05, 1.18), (handle_x, yy, 1.18)], .010, metal, root)
        elif asset_id != 550:
            _handle(root, handle_x, y, metal, sliding, toward=side)
        if sliding:
            keyframes(root, "location", [(1, (0, 0, 0)), (30, (lw + .08, 0, 0)), (60, (0, 0, 0))], "AbrirCerrar")
        else:
            for z in (.24, 1.04, leaf_height - .20):
                cylinder("Nudillo", (hinge_x, y - .025, z), .008, .09, metal, 16, parent=root)
                box("Ala de bisagra móvil", (hinge_x - side * .018, y - .024, z), (.036, .004, .085), metal, .001, root)
                box("Ala de bisagra fija", (hinge_x + side * .018, y - .024, z), (.036, .004, .085), metal, .001)
            if len(widths) == 1:
                box("Cerradero", (handle_x - side * .08, .005, .93), (.012, .024, .10), metal, .001)
            keyframes(root, "rotation_euler", [(1, (0, 0, 0)), (30, (0, 0, side * math.radians(95))), (60, (0, 0, 0))], "AbrirCerrar")
    if sliding:
        if asset_id == 546:
            # La cara superior del riel toca los rodillos desde abajo.
            box("Riel exterior", (w / 2, -.13, h - .012), (2 * w + .20, .025, .024), metal, .002)
            for x in (-.35, .35):
                box("Soporte de rodillo", (x, -.13, h - .075), (.045, .018, .20), metal, .003, root)
                cylinder("Rodillo", (x, -.13, h + .035), .035, .025, metal, 24, (math.pi / 2, 0, 0), parent=root)
            for x in (-w / 2 - .04, 1.5 * w + .04):
                box("Tope del riel", (x, -.10, h + .02), (.03, .05, .08), metal, .003)
            for face in (-1, 1):
                box("Guía inferior", (w / 2 - .07, -.10 + face * .032, .035), (.045, .012, .07), metal, .002)
        else:
            # El alojamiento continúa a la derecha; las caras quedan fuera del barrido de la hoja.
            box("Riel de bolsillo", (w / 2, 0, h - .035), (2 * w + .12, .024, .025), metal, .002)
            for face in (-1, 1):
                box("Guía de boca", (w / 2 - .015, face * .031, .12), (.06, .012, .18), metal, .002)
            for x in (-.30, .30):
                box("Colgador", (x, 0, h - .052), (.04, .018, .045), metal, .002, root)

