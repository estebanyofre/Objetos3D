"""Grandes ventanales arquitectónicos, dimensiones en metros y Z vertical."""
import math

import pbr
from geo import box, pivot, keyframes


VARIANTS = {
    561: dict(name="Ventanales corredizos de terraza", description="Dos hojas de aluminio grafito con umbral bajo y riel doble.", opening="corrediza", frameWidth=3.20, frameHeight=2.40, interactive=True),
    562: dict(name="Ventanales panorámicos de tres paños", description="Tres hojas de gran altura en guías paralelas con apertura lateral.", opening="corrediza", frameWidth=4.50, frameHeight=2.70, interactive=True),
    563: dict(name="Cerramiento corredizo de cuatro hojas", description="Frente acristalado ancho con apertura desde el centro y rieles dobles.", opening="corrediza central", frameWidth=5.60, frameHeight=2.60, interactive=True),
    564: dict(name="Ventanales de madera con banderola", description="Dos hojas corredizas bajo una franja superior fija de roble.", opening="corrediza", frameWidth=3.60, frameHeight=2.70, interactive=True),
    565: dict(name="Ventanales industriales con ventilación", description="Paños cuadriculados de acero y dos banderolas superiores proyectantes.", opening="proyectante", frameWidth=4.20, frameHeight=2.80, interactive=True),
    566: dict(name="Ventanales pivotantes de galería", description="Paños laterales fijos y puerta vidriada pivotante central.", opening="pivotante", frameWidth=3.60, frameHeight=2.60, interactive=True),
    567: dict(name="Ventanales de fachada de cinco paños", description="Gran frente acristalado con dos hojas corredizas y tres paños fijos.", opening="corrediza central", frameWidth=6.00, frameHeight=2.80, interactive=True),
    568: dict(name="Ventanales con antepecho y proyectantes", description="Tres grandes paños sobre antepecho con ventilación superior abatible.", opening="proyectante", frameWidth=3.90, frameHeight=2.50, interactive=True),
    569: dict(name="Puerta ventana de dos pivotantes", description="Dos hojas acristaladas pivotantes y paños laterales fijos.", opening="pivotante", frameWidth=4.40, frameHeight=2.50, interactive=True),
    570: dict(name="Ventanales contemporáneos de paneles", description="Cuatro hojas de aluminio claro con dos paneles deslizantes.", opening="corrediza central", frameWidth=4.80, frameHeight=3.00, interactive=True),
}


def _frame(w, h, mat, sill=.045, depth=.16):
    for x in (-w/2+.035, w/2-.035):
        box("Jamba estructural", (x, 0, h/2), (.07, depth, h), mat, .003)
    box("Dintel", (0, 0, h-.035), (w-.14, depth, .07), mat, .003)
    box("Umbral y vierteaguas", (0, 0, sill/2), (w-.14, depth+.08, sill), mat, .002)
    box("Gotero exterior", (0, .105, sill+.008), (w-.14, .012, .016), mat, .001)
    # Junta continua en el encuentro con el cerramiento.
    seal = pbr.get("caucho")
    for x in (-w/2+.074, w/2-.074):
        box("Junta de jamba", (x, -.081, h/2), (.008, .008, h-.08), seal, .001)


def _panel(x, z, w, h, y, frame, glass, parent=None, grid=0, handle=False):
    profile = .045
    box("Vidrio laminado", (x, y, z), (w-2*profile+.01, .012, h-2*profile+.01), glass, 0, parent)
    seal = pbr.get("caucho")
    # Burletes apoyados sobre el vidrio y solapados bajo los perfiles.
    for face in (-1, 1):
        sy = y + face*.009
        for sign in (-1, 1):
            box("Burlete vertical", (x+sign*(w/2-profile+.004), sy, z), (.008,.006,h-2*profile), seal, .001, parent)
            box("Burlete horizontal", (x, sy, z+sign*(h/2-profile+.004)), (w-2*profile,.006,.008), seal, .001, parent)
    for sign in (-1, 1):
        box("Montante de hoja", (x+sign*(w-profile)/2, y, z), (profile, .055, h), frame, .002, parent)
        box("Travesaño de hoja", (x, y, z+sign*(h-profile)/2), (w-2*profile, .055, profile), frame, .002, parent)
    for i in range(1, grid+1):
        box("Junquillo horizontal", (x, y-.031, z-h/2+h*i/(grid+1)), (w-.09, .012, .018), frame, .001, parent)
    if handle:
        hz = min(z+h/2-.12, max(z-h/2+.12, 1.05))
        metal = pbr.get("acero_cepillado")
        box("Base de tirador", (x+w/2-.055, y-.033, hz), (.035,.012,.16), metal, .003, parent)
        box("Tirador vertical", (x+w/2-.055, y-.055, hz), (.023, .034, .13), metal, .004, parent)


def _slide(w, h, count, frame, glass, moving, top=0, grid=0, tracks=(-.04, .04)):
    _frame(w, h, frame)
    lo, hi = .06, h-.075-top
    span = w-.16
    pw = span/count
    ph = hi-lo
    for y in tracks:
        box("Riel de rodadura", (0, y, .055), (span, .012, .018), frame, .001)
        box("Guía superior", (0, y, hi+.01), (span, .012, .018), frame, .001)
        box("Canal de drenaje", (0, y+.021, .047), (span, .009, .006), pbr.get("caucho"), .001)
    if top:
        box("Travesaño de banderola", (0, 0, hi+.035), (span, .13, .07), frame, .002)
        for i in range(count):
            x = -span/2+pw*(i+.5)
            _panel(x, (hi+.07+h-.07)/2, pw-.012, top-.07, 0, frame, glass)
    for i in range(count):
        x = -span/2+pw*(i+.5)
        y = tracks[i % len(tracks)]
        parent = pivot("Hoja corrediza %d" % (i+1), (0, 0, 0)) if i in moving else None
        _panel(x, (hi+lo)/2, pw+.018, ph, y, frame, glass, parent, grid, parent is not None)
        if parent:
            for dx in (-1, 1):
                box("Carro inferior", (x+dx*(pw/2-.13), y, lo+.005), (.10,.04,.025), pbr.get("acero_cepillado"), .002, parent)
            shift = moving[i]*pw*.94
            keyframes(parent, "location", [(1, (0,0,0)), (30, (shift,0,0)), (60, (0,0,0))], "Deslizar_%d" % (i+1))


def _awning(w, h, frame, glass, count, lower, grid, active=None):
    _frame(w, h, frame, sill=.055)
    span = w-.16
    pw = span/count
    split = h-.65
    box("Dintel de ventilación", (0,0,split), (span,.14,.065), frame, .002)
    if lower:
        box("Perfil de antepecho", (0,0,lower), (span,.14,.065), frame, .002)
        box("Panel de antepecho", (0,0,lower/2), (span,.07,lower-.03), frame, .002)
    for i in range(1, count):
        x = -span/2+pw*i
        box("Montante de unión", (x, 0, (h-.07+max(lower,.055))/2), (.018,.10,h-.07-max(lower,.055)), frame, .001)
    for i in range(count):
        x = -span/2+pw*(i+.5)
        _panel(x, (split+lower+.04)/2, pw-.015, split-lower-.08, 0, frame, glass, grid=grid)
        movable = active is None or i in active
        hinge = pivot("Eje de banderola %d" % (i+1), (x,.030,h-.085)) if movable else None
        _panel(x, (split+h-.08)/2, pw-.015, h-.08-split-.025, 0, frame, glass, hinge, handle=movable)
        if movable:
            for side in (-1, 1):
                box("Herraje superior", (x+side*(pw/2-.09), -.035, h-.10), (.08,.025,.035), pbr.get("acero_cepillado"), .002, hinge)
            keyframes(hinge, "rotation_euler", [(1,(0,0,0)), (30,(math.radians(23),0,0)), (60,(0,0,0))], "Proyectar_%d" % (i+1))


def _pivoting(w, h, frame, glass, double=False):
    _frame(w, h, frame)
    span = w-.16
    side = .75 if double else 1.02
    door_span = span-2*side
    for s in (-1,1):
        _panel(s*(span/2-side/2), h/2, side-.012, h-.14, 0, frame, glass)
    n = 2 if double else 1
    pw = door_span/n
    for i in range(n):
        x = -door_span/2+pw*(i+.5)
        edge = x-pw*.38 if i == 0 else x+pw*.38
        hinge = pivot("Eje vertical %d" % (i+1), (edge,0,0))
        _panel(x, h/2, pw-.025, h-.14, 0, frame, glass, hinge, handle=True)
        for z in (.09, h-.09):
            box("Placa de pivote", (edge, 0, z), (.10,.09,.025), pbr.get("acero_cepillado"), .002, hinge)
        angle = -75 if i == 0 else 75
        keyframes(hinge, "rotation_euler", [(1,(0,0,0)), (30,(0,0,math.radians(angle))), (60,(0,0,0))], "Girar_%d" % (i+1))


def build(asset_id):
    spec = VARIANTS[asset_id]
    w, h = spec["frameWidth"], spec["frameHeight"]
    frame = pbr.get("roble_natural" if asset_id == 564 else "acero_cepillado" if asset_id == 570 else "acero_grafito")
    glass = pbr.get("vidrio")
    if asset_id == 561: _slide(w,h,2,frame,glass,{0:1})
    elif asset_id == 562: _slide(w,h,3,frame,glass,{0:2,1:1},tracks=(-.066,0,.066))
    elif asset_id == 563: _slide(w,h,4,frame,glass,{1:-1,2:1})
    elif asset_id == 564: _slide(w,h,2,frame,glass,{0:1},top=.48)
    elif asset_id == 565: _awning(w,h,frame,glass,4,0,2,active=(1,2))
    elif asset_id == 566: _pivoting(w,h,frame,glass)
    elif asset_id == 567: _slide(w,h,5,frame,glass,{1:-1,3:1})
    elif asset_id == 568: _awning(w,h,frame,glass,3,.40,0)
    elif asset_id == 569: _pivoting(w,h,frame,glass,True)
    elif asset_id == 570: _slide(w,h,4,frame,glass,{1:-1,2:1})
