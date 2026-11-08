"""Ventanas residenciales animadas. Dimensiones en metros; Z arriba."""
import math
import pbr
from geo import box, cylinder, pivot, keyframes

VARIANTS = {
    551: dict(name="Ventana batiente de roble", description="Hoja lateral de madera con vidrio y manija.", opening="batiente lateral", frameWidth=.80, frameHeight=1.10, interactive=True),
    552: dict(name="Ventana francesa de dos hojas", description="Dos hojas de madera abren desde el centro.", opening="doble batiente", frameWidth=1.30, frameHeight=1.35, interactive=True),
    553: dict(name="Ventana proyectante de aluminio", description="Hoja horizontal con bisagra superior para ventilación.", opening="proyectante", frameWidth=1.20, frameHeight=.60, interactive=True),
    554: dict(name="Ventana oscilante de baño", description="Hoja de aluminio con bisagra inferior y apertura superior.", opening="oscilante inferior", frameWidth=.65, frameHeight=.55, interactive=True),
    555: dict(name="Ventana corrediza de dos paños", description="Aluminio grafito con hoja móvil sobre doble riel.", opening="corrediza horizontal", frameWidth=1.50, frameHeight=1.20, interactive=True),
    556: dict(name="Ventana guillotina de madera", description="Hoja inferior deslizante en guías verticales.", opening="guillotina", frameWidth=.90, frameHeight=1.45, interactive=True),
    557: dict(name="Ventana alta batiente", description="Ventana angosta de aluminio con apertura lateral.", opening="batiente lateral", frameWidth=.55, frameHeight=1.50, interactive=True),
    558: dict(name="Ventana apaisada de dos hojas", description="Dos hojas de aluminio con bisagras laterales opuestas.", opening="doble batiente", frameWidth=1.80, frameHeight=.85, interactive=True),
    559: dict(name="Ventana de cocina con cuarterones", description="Hoja de madera con travesaños y bisagra lateral.", opening="batiente lateral", frameWidth=1.00, frameHeight=1.00, interactive=True),
    560: dict(name="Ventana corrediza panorámica", description="Dos hojas de aluminio y rieles para un vano ancho.", opening="corrediza horizontal", frameWidth=2.10, frameHeight=1.05, interactive=True),
}


def _outline(name, cx, cz, w, h, bar, depth, y, material, parent=None):
    for side in (-1, 1):
        box(name + " lateral", (cx + side * (w - bar) / 2, y, cz), (bar, depth, h), material, .002, parent)
        box(name + " horizontal", (cx, y, cz + side * (h - bar) / 2), (w - 2 * bar, depth, bar), material, .002, parent)


def _leaf(cx, cz, w, h, y, material, glass, rubber, parent, grid=False, handle_side=1, handle=True):
    bar = .045 if material.get("pbr_slug", "").startswith("roble") else .035
    _outline("Perfil de hoja", cx, cz, w, h, bar, .035, y, material, parent)
    # El burlete y el junquillo aprisionan el vidrio sin tapar el vano.
    _outline("Burlete", cx, cz, w - 2 * bar + .012, h - 2 * bar + .012, .006, .008, y - .019, rubber, parent)
    box("Vidrio", (cx, y, cz), (w - 2 * bar + .008, .006, h - 2 * bar + .008), glass, 0, parent)
    _outline("Junquillo de vidrio", cx, cz, w - 2 * bar + .024, h - 2 * bar + .024, .008, .007, y + .019, material, parent)
    if grid:
        box("Junquillo vertical", (cx, y - .023, cz), (.018, .012, h - 2 * bar), material, .002, parent)
        box("Junquillo horizontal", (cx, y - .023, cz), (w - 2 * bar, .012, .018), material, .002, parent)
    if handle:
        hx = cx + handle_side * (w / 2 - bar * .55)
        metal = pbr.get("acero_cepillado")
        box("Placa de manija", (hx, y - .024, cz), (.027, .009, .075), metal, .003, parent)
        cylinder("Eje de manija", (hx, y - .033, cz), .009, .019, metal, 16, (math.pi / 2, 0, 0), parent=parent)
        box("Manija", (hx - handle_side * .027, y - .044, cz), (.065, .013, .014), metal, .005, parent)


def _animate(obj, attr, opened, label):
    closed = tuple(getattr(obj, attr))
    keyframes(obj, attr, [(1, closed), (30, opened), (60, closed)], label)


def build(asset_id):
    spec = VARIANTS[asset_id]
    w, h = spec["frameWidth"], spec["frameHeight"]
    wood = asset_id in (551, 552, 556, 559)
    frame = pbr.get("roble_natural" if wood else "acero_grafito")
    glass, rubber = pbr.get("vidrio"), pbr.get("caucho")
    metal = pbr.get("acero_cepillado")
    border = .055 if wood else .045
    _outline("Marco", 0, h / 2, w, h, border, .10, 0, frame)
    iw, ih = w - 2 * border - .008, h - 2 * border - .008
    cz = h / 2
    mode = spec["opening"]
    if mode not in ("corrediza horizontal", "guillotina"):
        # Rebaje interior y junta de apoyo detrás de la hoja; se abre hacia la cara opuesta.
        _outline("Tope de marco", 0, cz, iw + .025, ih + .025, .016, .016, .032, frame)
        _outline("Junta de cierre", 0, cz, iw + .010, ih + .010, .005, .006, .021, rubber)
    if mode == "corrediza horizontal":
        sw = (iw + .035) / 2
        for y in (-.027, .027):
            for z in (border + .008, h - border - .008):
                box("Riel", (0, y, z), (iw, .008, .014), metal, .001)
            box("Canal de drenaje", (0, y + .009, border - .006), (iw, .006, .006), rubber, .001)
        for side in (-1, 1):
            cx, y = side * (iw - sw) / 2, side * .025
            leaf = pivot("Hoja corrediza" if side == -1 else "Hoja fija", (0, 0, 0)) if side == -1 else None
            _leaf(cx, cz, sw, ih - .018, y, frame, glass, rubber, leaf, handle_side=-side, handle=side == -1)
            if leaf:
                for x in (cx - sw * .32, cx + sw * .32):
                    cylinder("Rueda de hoja", (x, y, border + .012), .013, .012, metal, 16, (math.pi / 2, 0, 0), parent=leaf)
            if leaf:
                _animate(leaf, "location", (iw - sw - .025, 0, 0), "Abrir corrediza")
    elif mode == "guillotina":
        sh = (ih + .03) / 2
        for x in (-w / 2 + border + .008, w / 2 - border - .008):
            box("Guía vertical", (x, 0, cz), (.012, .075, ih), metal, .001)
            box("Felpa de guía", (x, -.024, cz), (.006, .006, ih), rubber, .001)
        for side in (-1, 1):
            z, y = cz + side * (ih - sh) / 2, side * .021
            leaf = pivot("Hoja inferior", (0, 0, 0)) if side == -1 else None
            _leaf(0, z, iw - .025, sh, y, frame, glass, rubber, leaf, handle=side == -1)
            if leaf:
                _animate(leaf, "location", (0, 0, ih - sh - .025), "Abrir guillotina")
    else:
        double = mode == "doble batiente"
        count = 2 if double else 1
        sw = (iw - .006) / count
        for i in range(count):
            side = (-1 if i == 0 else 1) if double else -1
            cx = side * (iw / 2 - sw / 2) if double else 0
            if mode in ("proyectante", "oscilante inferior"):
                top = mode == "proyectante"
                hinge = pivot("Eje horizontal", (0, -.020, cz + (ih / 2 if top else -ih / 2)))
                _leaf(cx, cz, sw, ih, 0, frame, glass, rubber, hinge)
                for x in (-sw * .3, sw * .3):
                    cylinder("Bisagra", (x, -.020, cz + (ih / 2 if top else -ih / 2)), .009, .07, metal, 16, (0, math.pi / 2, 0), parent=hinge)
                    box("Pletina de bisagra", (x, -.020, cz + (ih / 2 - .023 if top else -ih / 2 + .023)), (.065, .004, .042), metal, .001, hinge)
                _animate(hinge, "rotation_euler", ((-.55 if top else .45), 0, 0), "Abrir ventilación")
            else:
                hx = cx + side * sw / 2
                hinge = pivot("Eje de bisagra", (hx, -.026, 0))
                _leaf(cx, cz, sw, ih, 0, frame, glass, rubber, hinge, grid=asset_id == 559, handle_side=-side)
                for z in (h * .23, h * .77):
                    cylinder("Bisagra", (hx, -.026, z), .008, .07, metal, 16, parent=hinge)
                    box("Ala de bisagra", (hx - side * .016, -.021, z), (.032, .004, .060), metal, .001, hinge)
                _animate(hinge, "rotation_euler", (0, 0, side * math.radians(85)), "Abrir batiente")
