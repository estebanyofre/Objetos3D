"""Atlas de paneles impresos del lote PR-D/E (electrodomésticos, electrónica y equipos de red).

Uso: blender -b --factory-startup --python tools/appliance_atlas.py -- <evidencia.json>
Genera Catalogo/textures/paneles_electro (4096 × 4096) con Workbench, como los atlas de señales (signs_atlas.py).
Cada panel ocupa un rectángulo RECTS[clave] en unidades de atlas (0–4, y hacia arriba) con la misma proporción
que la pieza real; los generadores (tools/household.py) usan las mismas coordenadas normalizadas (u, v) para
ubicar perillas y botones sobre lo impreso. Textos e íconos son propios del proyecto, sin marcas.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbr
from signs_atlas import Canvas, FONT, FONT_BOLD, FONT_SYM, SIZE, _fonts, srgb

NAME = "paneles_electro"
# Rectángulos (x0, y0, x1, y1) en unidades de atlas; la proporción alto/ancho es la de la pieza.
RECTS = {
    "termostato": (0.0, 3.0, 1.0, 4.0),        # frente de 86 × 86 mm
    "remoto": (1.0, 3.0, 1.2571, 4.0),         # 45 × 175 mm
    "cocina": (2.0, 3.80, 3.0, 3.96),          # 560 × 90 mm
    "lavavajillas": (2.0, 3.60, 3.0, 3.70),    # 600 × 60 mm
    "lavarropas": (2.0, 3.38, 3.0, 3.55),      # 600 × 102 mm
    "secarropas": (2.0, 3.16, 3.0, 3.33),      # 600 × 102 mm
    "microondas": (3.0, 3.0, 3.37, 4.0),       # 100 × 270 mm
    "horno": (3.45, 3.0, 3.95, 4.0),           # 120 × 240 mm
    "kiosco": (0.0, 2.0, 0.6, 3.0),            # pantalla de 360 × 600 mm
    "cafetera": (0.65, 2.80, 0.95, 2.95),      # 100 × 50 mm
    "split": (0.65, 2.60, 0.95, 2.66),         # 100 × 20 mm
    "switch": (1.0, 2.88, 2.0, 2.98),          # 440 × 44 mm
    "router": (1.0, 2.74, 2.0, 2.84),
    "patch": (1.0, 2.60, 2.0, 2.70),
    "teclado": (2.0, 2.0, 3.0, 3.0),           # grilla de 16 × 8 leyendas de tecla
}

# --------------------------------------------------------------------------- disposición compartida con household.py
THERMO_BUTTONS = [(.27, .17, "−"), (.50, .17, "MODO"), (.73, .17, "+")]
REMOTE_BUTTONS = (  # (u, v, ancho u, alto v, etiqueta, rojo)
    [(.24, .93, .26, .045, "⏻", True), (.76, .93, .26, .045, "FUENTE", False)]
    + [(.22 + .28 * (i % 3), .80 - .065 * (i // 3), .22, .045, str(n), False) for i, n in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9])]
    + [(.22, .605, .22, .045, "INFO", False), (.50, .605, .22, .045, "0", False), (.78, .605, .22, .045, "ATRÁS", False)]
    + [(.50, .49, .24, .055, "OK", False), (.50, .555, .20, .03, "▲", False), (.50, .425, .20, .03, "▼", False),
       (.20, .49, .14, .055, "◀", False), (.80, .49, .14, .055, "▶", False)]
    + [(.20, .31, .22, .11, "VOL", False), (.80, .31, .22, .11, "CH", False), (.50, .335, .22, .045, "MUTE", False),
       (.50, .275, .22, .045, "MENÚ", False)]
    + [(.16 + .227 * i, .17, .17, .035, "", False) for i in range(4)]
    + [(.22, .09, .22, .04, "⏪", False), (.50, .09, .22, .04, "⏯", False), (.78, .09, .22, .04, "⏩", False)]
)
REMOTE_COLORS = ["B8211F", "1E8A4C", "F0C419", "1A4F93"]
STOVE_KNOBS = [.10, .24, .38, .52, .86]       # cuatro hornallas y horno
STOVE_SPARK = .69                              # botón de encendido eléctrico
WASHER_KNOB = (.56, .50)
DRYER_KNOB = (.56, .50)
OVEN_KNOBS = [.80, .50, .20]                   # v de las tres perillas del horno eléctrico
KEYBOARD_ROWS = [  # (etiqueta, ancho en unidades de tecla); 15 u por fila
    [("Esc", 1)] + [(f"F{i}", 1) for i in range(1, 13)] + [("Supr", 1), ("Inicio", 1)],
    [("|", 1)] + [(c, 1) for c in "1234567890"] + [("'", 1), ("¿", 1), ("⌫", 2)],
    [("Tab", 1.5)] + [(c, 1) for c in "QWERTYUIOP"] + [("´", 1), ("+", 1), ("}", 1.5)],
    [("Mayús", 1.75)] + [(c, 1) for c in "ASDFGHJKLÑ"] + [("{", 1), ("Entrar", 2.25)],
    [("⇧", 2.25)] + [(c, 1) for c in "ZXCVBNM"] + [(",", 1), (".", 1), ("-", 1), ("⇧", 1.75), ("▲", 1)],
    [("Ctrl", 1.25), ("Fn", 1), ("⊞", 1.25), ("Alt", 1.25), ("", 5.25), ("AltGr", 1.25), ("Ctrl", 1.25), ("◀", 1), ("▼", 1), ("▶", 1)],
]


def keyboard_cells():
    """Leyenda → índice de celda (16 × 8) en la región del teclado; las teclas sin texto no llevan leyenda."""
    cells = {}
    for row in KEYBOARD_ROWS:
        for label, _ in row:
            if label and label not in cells:
                cells[label] = len(cells)
    return cells


def sub(key, u0, v0, u1, v1):
    """Subrectángulo normalizado de una región, en unidades de atlas."""
    x0, y0, x1, y1 = RECTS[key]
    return (x0 + (x1 - x0) * u0, y0 + (y1 - y0) * v0, x0 + (x1 - x0) * u1, y0 + (y1 - y0) * v1)


def aspect(key):
    x0, y0, x1, y1 = RECTS[key]
    return (y1 - y0) / (x1 - x0)


# --------------------------------------------------------------------------- dibujo
WHITE_ENAMEL = srgb("DAD9D6")   # esmalte_electro medio
WHITE_ABS = srgb("D4D4D1")      # plástico blanco liso medio
BLACK_GLASS = srgb("212122")    # vidrio negro medio
KEYCAP = srgb("292929")
INK, INK_LIGHT = srgb("2B2B2B"), srgb("E2E2DE")
GRAY, ACCENT, LCD, LCD_INK = srgb("8A8C8E"), srgb("2E9ED8"), srgb("A9B7A0"), srgb("1F2A1C")
RED, GREEN, AMBER = srgb("C62E25"), srgb("3BBF4A"), srgb("F0A020")


class Region:
    def __init__(self, c, key):
        self.c, self.key = c, key
        self.x0, self.y0, x1, y1 = RECTS[key]
        self.w, self.h = x1 - self.x0, y1 - self.y0

    def p(self, u, v):
        return self.x0 + u * self.w, self.y0 + v * self.h

    def rect(self, u0, v0, u1, v1, color):
        a, b = self.p(u0, v0)
        c, d = self.p(u1, v1)
        return self.c.rect(a, b, c, d, color)

    def text(self, body, u, v, size_v, color, face=FONT, align="CENTER"):
        x, y = self.p(u, v)
        return self.c.text(body, x, y, size_v * self.h, color, face, align=align)

    def circle(self, u, v, r_v, color, n=96):
        x, y = self.p(u, v)
        return self.c.circle(x, y, r_v * self.h, color, n)

    def ring(self, u, v, r_v, width_v, color, bg):
        self.circle(u, v, r_v, color)
        self.circle(u, v, r_v - width_v, bg)

    def tick(self, u, v, r0_v, r1_v, angle, width_v, color):
        x, y = self.p(u, v)
        dx, dy = math.cos(angle), math.sin(angle)
        return self.c.bar(x + dx * r0_v * self.h, y + dy * r0_v * self.h, x + dx * r1_v * self.h, y + dy * r1_v * self.h, width_v * self.h, color)


def glyph(r, label, u, v, size_v, color):
    """Íconos dibujados (las fuentes de Windows no traen todos): flechas, encendido y transporte."""
    x, y = r.p(u, v)
    s = size_v * r.h
    tri = lambda ang, cx=x, cy=y, k=1.0: r.c.ngon(cx, cy, s * .45 * k, 3, color, math.radians(ang))
    if label in ("▲", "▼", "◀", "▶"):
        tri({"▲": 90, "▼": -90, "◀": 180, "▶": 0}[label])
    elif label == "⏻":
        r.c.circle(x, y, s * .42, color)
        r.c.circle(x, y, s * .30, RED)
        r.c.rect(x - s * .12, y, x + s * .12, y + s * .55, RED)
        r.c.rect(x - s * .05, y - s * .05, x + s * .05, y + s * .50, color)
    elif label in ("⏪", "⏩"):
        d = -1 if label == "⏪" else 1
        tri(0 if d > 0 else 180, x - s * .2 * d, y, .8)
        tri(0 if d > 0 else 180, x + s * .2 * d, y, .8)
    elif label == "⏯":
        tri(0, x - s * .2, y, .8)
        r.c.rect(x + s * .12, y - s * .3, x + s * .22, y + s * .3, color)
        r.c.rect(x + s * .30, y - s * .3, x + s * .40, y + s * .3, color)
    else:
        return False
    return True


def flame(r, u, v, size_v, color, big=True):
    """Ícono de llama (hornalla) con dos lóbulos."""
    x, y = r.p(u, v)
    s = size_v * r.h
    pts = [(x - s * .32, y - s * .5)] + [(x - s * .32 + s * .64 * i / 12, y - s * .5 + s * (.55 + .35 * math.sin(i / 12 * math.pi)) * (1 if big else .7) * (1 if i % 4 else .75)) for i in range(13)] + [(x + s * .32, y - s * .5)]
    r.c.poly(pts, color)


def burner_map(r, u, v, size_v, active, color, dim):
    """Esquema de las cuatro hornallas con la que corresponde resaltada."""
    for k, (du, dv) in enumerate([(-1, 1), (1, 1), (-1, -1), (1, -1)]):
        r.circle(u + du * size_v * r.h / r.w * .5, v + dv * size_v * .5, size_v * .38, color if k == active else dim)


def knob_scale(r, u, v, radius_v, labels, color, start=-140, end=140, size_v=.07):
    for i, label in enumerate(labels):
        a = math.radians(90 - (start + (end - start) * i / max(1, len(labels) - 1)))
        r.tick(u, v, radius_v * 1.04, radius_v * 1.16, a, .012, color)
        x, y = math.cos(a) * radius_v * 1.42, math.sin(a) * radius_v * 1.42
        r.text(label, u + x * r.h / r.w, v + y, size_v, color)


def draw(c):
    # Termostato: frente blanco con LCD y leyendas de los botones.
    r = Region(c, "termostato")
    r.rect(0, 0, 1, 1, WHITE_ABS)
    r.rect(.13, .36, .87, .86, srgb("B9BBB6"))
    r.rect(.15, .38, .85, .84, LCD)
    r.text("21.5", .46, .62, .25, LCD_INK, FONT_BOLD)
    r.text("°C", .76, .69, .09, LCD_INK, FONT_BOLD)
    r.text("Ambiente", .30, .78, .06, LCD_INK)
    r.text("Objetivo 22.0°", .62, .44, .065, LCD_INK)
    flame(r, .22, .45, .09, LCD_INK)
    r.text("08:45", .78, .78, .06, LCD_INK)
    for u, v, label in THERMO_BUTTONS:
        r.text(label, u, v - .115, .05 if len(label) > 1 else .08, INK)
    # Control remoto: cuerpo negro, botones con su leyenda.
    r = Region(c, "remoto")
    r.rect(0, 0, 1, 1, KEYCAP)
    for i, (u, v, wu, hv, label, red) in enumerate(REMOTE_BUTTONS):
        color = RED if red else srgb("3A3B3D")
        if not label and v < .2:
            color = srgb(REMOTE_COLORS[(i - (len(REMOTE_BUTTONS) - 7)) % 4])
        r.rect(u - wu / 2, v - hv / 2, u + wu / 2, v + hv / 2, color)
        if label and not glyph(r, label, u, v, min(hv * .6, .03), INK_LIGHT):
            r.text(label, u, v, min(hv * .55, .028 if len(label) > 3 else .03), INK_LIGHT, FONT_BOLD)
    r.text("TV", .5, .985, .018, GRAY, FONT_BOLD)
    # Cocina a gas: frente esmaltado con esquema de hornallas y escala de perillas.
    r = Region(c, "cocina")
    r.rect(0, 0, 1, 1, WHITE_ENAMEL)
    r.rect(0, .93, 1, 1, srgb("BDBCB8"))
    for k, u in enumerate(STOVE_KNOBS[:4]):
        r.circle(u, .47, .33, srgb("C9C8C4"))
        knob_scale(r, u, .47, .27, ["", "", ""], INK, start=-20, end=200, size_v=.01)
        flame(r, u - .045, .62, .17, INK, True)
        flame(r, u - .045, .30, .12, INK, False)
        burner_map(r, u + .048, .72, .16, k, INK, srgb("B4B3AF"))
    u = STOVE_KNOBS[4]
    r.circle(u, .47, .33, srgb("C9C8C4"))
    knob_scale(r, u, .47, .27, ["", "150", "180", "210", "240", "MÁX"], INK, start=-150, end=60, size_v=.09)
    r.text("HORNO", u + .07, .15, .10, INK, FONT_BOLD)
    r.circle(STOVE_SPARK, .47, .22, srgb("C9C8C4"))
    r.text("ENCENDIDO", STOVE_SPARK, .12, .08, INK, FONT_BOLD)
    # Lavavajillas: franja de vidrio negro con controles táctiles.
    r = Region(c, "lavavajillas")
    r.rect(0, 0, 1, 1, BLACK_GLASS)
    r.ring(.05, .5, .22, .05, INK_LIGHT, BLACK_GLASS)
    r.rect(.047, .48, .053, .78, INK_LIGHT)
    programs = ["Intensivo 70°", "Eco 50°", "Diario 60°", "Rápido 30'", "Delicado 40°", "Prelavado"]
    for i, label in enumerate(programs):
        u = .17 + i * .095
        r.circle(u, .62, .07, AMBER if i == 1 else srgb("55575A"))
        r.text(label, u, .30, .19, INK_LIGHT)
    r.rect(.76, .2, .88, .8, srgb("0E0F10"))
    r.text("2:45", .82, .5, .42, ACCENT, FONT_BOLD)
    r.text("▶❙❙", .95, .5, .32, INK_LIGHT, FONT_SYM)
    # Lavarropas y secarropas: panel blanco, programas alrededor de la perilla, display y botones.
    for key, programs, display in (
        ("lavarropas", ["Algodón 40°", "Algodón 60°", "Sintético", "Mixto", "Delicado", "Lana", "Rápido 15'", "Enjuague", "Centrifugado", "Eco 40-60"], "1:25"),
        ("secarropas", ["Extra seco", "Para guardar", "Planchar", "Sintético", "Mixto", "Lana", "Aireado", "Toallas", "40'", "60'"], "0:55"),
    ):
        r = Region(c, key)
        r.rect(0, 0, 1, 1, WHITE_ENAMEL)
        u, v = WASHER_KNOB
        r.circle(u, v, .40, srgb("C4C3BF"))
        half = len(programs) // 2
        for i, label in enumerate(programs):
            left = i < half
            row = i if left else len(programs) - 1 - i
            ly = .86 - row * (.72 / (half - 1))
            a = math.radians(90 + (1 if left else -1) * (25 + row * 130 / (half - 1)))
            r.tick(u, v, .43, .50, a, .025, INK)
            tx, ty = r.p(u, v)
            ex, ey = tx + math.cos(a) * .53 * r.h, ty + math.sin(a) * .53 * r.h
            lx = r.p(u - .075 if left else u + .075, ly)
            r.c.bar(ex, ey, lx[0], lx[1], .008 * r.h, srgb("9A9995"))
            r.text(label, u - .08 if left else u + .08, ly, .085, INK, align="RIGHT" if left else "LEFT")
        r.rect(.73, .30, .87, .70, srgb("1A1C1E"))
        r.text(display, .80, .50, .26, ACCENT, FONT_BOLD)
        icons = ["❄", "⏲", "▶❙❙"] if key == "lavarropas" else ["⏲", "☀", "▶❙❙"]
        for i, icon in enumerate(icons):
            r.circle(.905 + i * .033, .5, .12, srgb("C4C3BF"))
            r.text(icon, .905 + i * .033, .5, .13, INK, FONT_SYM)
        r.text("Temp.   Centrif.   Fin diferido" if key == "lavarropas" else "Tiempo   Nivel   Antiarrugas", .80, .14, .075, INK)
    # Microondas: display, teclado de membrana y botón de apertura.
    r = Region(c, "microondas")
    r.rect(0, 0, 1, 1, BLACK_GLASS)
    r.rect(.10, .84, .90, .95, srgb("0E0F10"))
    r.text("12:00", .5, .895, .06, ACCENT, FONT_BOLD)
    keys = ["Potencia", "Tiempo", "Descong.", "Reloj", "1", "2", "3", "4", "5", "6", "7", "8", "9", "Parar", "0", "Inicio\n+30 s"]
    for i, label in enumerate(keys):
        u, v = .2 + .3 * ((i - 4) % 3) if i >= 4 else .25 + .5 * (i % 2), (.76 - .05 * (i // 2)) if i < 4 else .63 - .052 * ((i - 4) // 3)
        if i >= 4:
            r.rect(u - .12, v - .02, u + .12, v + .02, srgb("2C2D2F"))
        r.text(label, u, v, .022 if len(label) > 2 else .03, INK_LIGHT, FONT_BOLD if len(label) < 3 else FONT)
    r.text("ABRIR", .5, .045, .02, INK_LIGHT, FONT_BOLD)
    # Horno eléctrico: escalas de temperatura, función y timer.
    r = Region(c, "horno")
    r.rect(0, 0, 1, 1, BLACK_GLASS)
    for v, labels, title in ((OVEN_KNOBS[0], ["0", "100", "150", "200", "250"], "°C"),
                             (OVEN_KNOBS[1], ["0", "Sup.", "Inf.", "Ambos", "Grill"], "FUNCIÓN"),
                             (OVEN_KNOBS[2], ["0", "15", "30", "45", "60", "∞"], "TIMER")):
        knob_scale(r, .5, v, .085, labels, INK_LIGHT, size_v=.026)
        r.text(title, .5, v - .125, .022, INK_LIGHT, FONT_BOLD)
    r.circle(.5, .045, .012, RED)
    # Kiosco de autoservicio: interfaz de inicio.
    r = Region(c, "kiosco")
    r.rect(0, 0, 1, 1, srgb("F4F5F6"))
    r.rect(0, .88, 1, 1, srgb("1F5F7A"))
    r.text("Autoservicio", .08, .94, .035, srgb("FFFFFF"), FONT_BOLD, align="LEFT")
    r.text("ES  |  EN", .92, .94, .022, srgb("D7E6EC"), FONT_BOLD, align="RIGHT")
    r.text("¿Qué desea hacer?", .5, .82, .03, srgb("1E2A30"), FONT_BOLD)
    options = [("Pagar servicios", "$"), ("Cargar tarjeta de transporte", "+"), ("Retirar pedido", "#"), ("Consultar saldo", "?"), ("Imprimir comprobante", "=")]
    for i, (label, icon) in enumerate(options):
        v = .70 - i * .118
        r.rect(.07, v - .045, .93, v + .045, srgb("FFFFFF"))
        r.rect(.07, v - .045, .085, v + .045, srgb("2E9ED8"))
        r.circle(.17, v, .022, srgb("E3F1F8"))
        r.text(icon, .17, v, .026, srgb("1F5F7A"), FONT_BOLD)
        r.text(label, .25, v, .024, srgb("1E2A30"), FONT_BOLD, align="LEFT")
        r.text("›", .89, v, .04, srgb("8A9AA2"), FONT_BOLD)
    r.rect(0, 0, 1, .07, srgb("E4E8EA"))
    r.text("Toque una opción para comenzar  ·  Atención 24 h", .5, .035, .018, srgb("4A5A62"))
    # Cafetera: interruptor y reloj.
    r = Region(c, "cafetera")
    r.rect(0, 0, 1, 1, KEYCAP)
    r.rect(.08, .25, .48, .75, srgb("0E0F10"))
    r.text("07:30", .28, .5, .32, ACCENT, FONT_BOLD)
    r.text("PROG", .62, .22, .14, INK_LIGHT, FONT_BOLD)
    r.text("ON/OFF", .84, .22, .14, INK_LIGHT, FONT_BOLD)
    # Split: display de temperatura.
    r = Region(c, "split")
    r.rect(0, 0, 1, 1, WHITE_ABS)
    r.rect(.30, .1, .70, .9, srgb("C9CAC7"))
    r.text("24", .5, .5, .7, srgb("2D8CD0"), FONT_BOLD)
    r.text("❄", .18, .5, .55, srgb("2D8CD0"), FONT_SYM)
    r.circle(.84, .5, .12, srgb("3BBF4A"))
    # Equipos de red: franjas de leyendas.
    r = Region(c, "switch")
    r.rect(0, 0, 1, 1, srgb("26292C"))
    r.text("SW-24G  ·  24 × 10/100/1000  ·  4 × SFP+", .04, .78, .14, INK_LIGHT, FONT_BOLD, align="LEFT")
    for i in range(12):
        r.text(f"{2 * i + 1}/{2 * i + 2}", .155 + (i // 6) * .02 + i * .045, .40, .13, INK_LIGHT)
    for i in range(4):
        r.text(str(25 + i), .80 + i * .042, .40, .13, INK_LIGHT)
    r.text("CONSOLA", .08, .40, .12, INK_LIGHT, align="CENTER")
    r.text("PWR  SYS  FAN", .96, .78, .11, INK_LIGHT, align="RIGHT")
    r = Region(c, "router")
    r.rect(0, 0, 1, 1, srgb("26292C"))
    r.text("RT-8  Router de servicios", .04, .78, .14, INK_LIGHT, FONT_BOLD, align="LEFT")
    for i, label in enumerate(["WAN1", "WAN2", "LAN1", "LAN2", "LAN3", "LAN4", "SFP1", "SFP2"]):
        r.text(label, .30 + i * .062, .40, .13, INK_LIGHT)
    r.text("CONSOLA   USB", .13, .40, .12, INK_LIGHT)
    r.text("PWR  SYS  VPN", .96, .78, .11, INK_LIGHT, align="RIGHT")
    r = Region(c, "patch")
    r.rect(0, 0, 1, 1, srgb("1E2023"))
    for i in range(24):
        r.text(str(i + 1), .08 + i * .0365 + (i // 6) * .011, .5, .30, INK_LIGHT, FONT_BOLD)
    # Teclado: leyendas blancas sobre el color de las teclas.
    r = Region(c, "teclado")
    r.rect(0, 0, 1, 1, KEYCAP)
    for label, index in keyboard_cells().items():
        col, row = index % 16, index // 16
        u, v = (col + .5) / 16, 1 - (row + .5) / 8
        sym = ord(label[0]) > 0x2000
        size = .055 if len(label) == 1 else .032 if len(label) <= 3 else .024
        if not glyph(r, label, u, v, .03, INK_LIGHT):
            r.text(label, u, v + (.004 if len(label) == 1 else 0), size, INK_LIGHT, FONT_SYM if sym else FONT)


def render():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _fonts.clear()
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "FLAT"
    scene.display.shading.color_type = "OBJECT"
    scene.display.render_aa = "32"
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Fondo")
    scene.world.color = srgb("808080")
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    cam_data = bpy.data.cameras.new("Cámara")
    cam_data.type, cam_data.ortho_scale = "ORTHO", 4
    cam = bpy.data.objects.new("Cámara", cam_data)
    scene.collection.objects.link(cam)
    cam.location = (2, 2, 5)
    scene.camera = cam
    draw(Canvas())
    out = pbr.TEXTURES / NAME
    out.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out / f"{NAME}_BaseColor.png")
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    return out


GLOSSY = ("lavavajillas", "microondas", "horno", "kiosco")


def maps(out):
    """Rugosidad por región: vidrio negro y pantalla brillantes (0,06), plásticos satinados (0,35–0,42)."""
    color = pbr._read(out / f"{NAME}_BaseColor.png", SIZE)
    h, w = color.shape[:2]
    ones = np.ones((h, w), dtype=np.float32)
    rough = ones * .35
    for key, (x0, y0, x1, y1) in RECTS.items():
        value = .06 if key in GLOSSY else .42 if key in ("teclado", "remoto") else .30
        ys = slice(int(h - y1 / 4 * h), int(h - y0 / 4 * h))
        xs = slice(int(x0 / 4 * w), int(x1 / 4 * w))
        rough[ys, xs] = value
    metal = ones * 0
    rgb, rough, metal = pbr._apply_wear(color[..., :3], rough, metal, (.10, 0.0), SIZE, h, w)
    smooth = 1 - rough
    gray = lambda m: np.dstack([m, m, m, ones])
    data = {"BaseColor": np.dstack([rgb, ones]), "Normal": np.dstack([ones * .5, ones * .5, ones, ones]), "Roughness": gray(rough),
            "Metallic": gray(metal), "AO": gray(ones), "MaskMap": np.dstack([metal, ones, ones, smooth]),
            "MetallicSmoothness": np.dstack([metal, metal, metal, smooth])}
    for key, d in data.items():
        pbr._write(out / f"{NAME}_{key}.png", d)
    files = {k: f"textures/{NAME}/{NAME}_{k}.png" for k in pbr.MAPS}
    return {"slug": NAME, "resolucion": [SIZE, SIZE], "regiones": RECTS, "archivos": files,
            "sha256": {Path(f).name: hashlib.sha256((pbr.ROOT / "Catalogo" / f).read_bytes()).hexdigest() for f in files.values()}}


if __name__ == "__main__":
    record = maps(render())
    Path(sys.argv[sys.argv.index("--") + 1]).write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ATLAS OK")
