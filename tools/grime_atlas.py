"""Atlas de suciedad de fachada (paso 45): calcos translúcidos de chorreaduras, salpicado, hollín y verdín.

Uso: blender -b --factory-startup --python tools/grime_atlas.py -- <evidencia.json>

Escribe Catalogo/textures/suciedad_fachada/ con los mapas del proyecto (BaseColor con alfa, Normal, Roughness,
Metallic, AO, MaskMap y MetallicSmoothness). 2048 × 2048 px en 4 × 2 celdas de 512 × 1024 px:
  fila superior (v 0,5–1): 0–3 chorreaduras bajo alféizar (fuertes arriba, se desvanecen hacia abajo);
  fila inferior (v 0–0,5): 4 salpicado de lluvia en la base, 5 chorreaduras bajo albardilla o cornisa,
                           6 mancha de hollín, 7 humedad con verdín en la base.
La rotura del borde usa SurfaceImperfections015 (ambientCG, CC0), la misma imperfección del desgaste de pbr.py.
tools/facade.py ubica los calcos con UV propia (keep_uv) a 6 mm del muro.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbr

NAME, SIZE = "suciedad_fachada", 2048
CW, CH = SIZE // 4, SIZE // 2
GRIME = np.array([.20, .185, .165], dtype=np.float32)   # sRGB ~(51, 47, 42): polvo y hollín
ALGAE = np.array([.22, .25, .17], dtype=np.float32)     # sRGB ~(56, 64, 43): verdín


def smooth_noise(rng, h, w, cells):
    """Ruido suave: grilla aleatoria de cells × cells interpolada bilinealmente."""
    gy, gx = max(2, cells[0]), max(2, cells[1])
    grid = rng.random((gy + 1, gx + 1)).astype(np.float32)
    y = np.linspace(0, gy, h, dtype=np.float32)
    x = np.linspace(0, gx, w, dtype=np.float32)
    y0, x0 = np.minimum(y.astype(int), gy - 1), np.minimum(x.astype(int), gx - 1)
    fy, fx = (y - y0)[:, None], (x - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = grid[y0][:, x0], grid[y0][:, x0 + 1]
    c, d = grid[y0 + 1][:, x0], grid[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(rng, h, w, base=(4, 2), octaves=5):
    total, amp, norm = np.zeros((h, w), np.float32), 1.0, 0.0
    for k in range(octaves):
        total += amp * smooth_noise(rng, h, w, (base[0] * 2 ** k, base[1] * 2 ** k))
        norm += amp
        amp *= .5
    return total / norm


def streaks(rng, h, w, count, length=(.35, 1.0), width=(3, 18), wash=.18, top_band=0.0):
    """Chorreaduras: franjas verticales que nacen arriba (v = 1) y se desvanecen hacia abajo."""
    # En la imagen de Blender la fila 0 es la de abajo (v = 0): distancia al borde superior = 1 en la fila 0.
    from_top = 1 - np.linspace(0, 1, h, dtype=np.float32)[:, None]
    x = np.arange(w, dtype=np.float32)[None, :]
    alpha = np.zeros((h, w), np.float32)
    for _ in range(count):
        cx = rng.uniform(.04, .96) * w
        sw = rng.uniform(*width)
        L = rng.uniform(*length)
        strength = rng.uniform(.25, .75)
        wiggle = (smooth_noise(rng, h, 1, (6, 1))[:, :1] - .5) * sw * 1.5
        profile = np.exp(-((x - cx - wiggle) / sw) ** 2)
        fade = np.clip(1 - from_top / L, 0, 1) ** .8
        alpha = np.maximum(alpha, profile * fade * strength)
    alpha += wash * np.clip(1 - from_top / .22, 0, 1) ** 1.5
    if top_band:
        alpha += top_band * np.clip(1 - from_top / .12, 0, 1)
    # Bordes laterales suaves para que el calco no muestre su rectángulo.
    edge = np.clip(np.minimum(x, w - 1 - x) / (w * .06), 0, 1)
    return np.clip(alpha, 0, 1) * edge


def ground(rng, h, w, height=.75):
    up = np.linspace(0, 1, h, dtype=np.float32)[:, None]  # 0 abajo
    x = np.arange(w, dtype=np.float32)[None, :]
    base = np.clip(1 - up / height, 0, 1) ** 1.6
    splash = (fbm(rng, h, w, (24, 6), 4) - .45) * 2.2
    alpha = base * (.55 + .45 * np.clip(splash, 0, 1))
    edge = np.clip(np.minimum(x, w - 1 - x) / (w * .03), 0, 1)
    return np.clip(alpha * .8, 0, 1) * edge


def blotch(rng, h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - w / 2) / (w * .45), (yy - h / 2) / (h * .45))
    shape = np.clip(1 - r + (fbm(rng, h, w, (6, 6), 5) - .5) * .9, 0, 1) ** 1.3
    return np.clip(shape * .55, 0, 1)


def build():
    rng = np.random.default_rng(45)
    imperf = pbr._overlay(pbr.WEAR_DIRT, SIZE, SIZE, SIZE)  # 0 sucio … 1 limpio (luminancia de la muestra)
    breakup = np.clip((1.05 - imperf) / .55, .35, 1)
    alpha = np.zeros((SIZE, SIZE), np.float32)
    tint = np.zeros((SIZE, SIZE), np.float32)  # 1 = verdín
    cells = {}
    for k in range(4):
        cells[k] = streaks(rng, CH, CW, count=int(rng.integers(5, 11)), length=(.3, 1.0), width=(4, 22), wash=.22)
    cells[4] = ground(rng, CH, CW)
    cells[5] = streaks(rng, CH, CW, count=22, length=(.15, .85), width=(3, 14), wash=.12, top_band=.45)
    cells[6] = blotch(rng, CH, CW)
    cells[7] = ground(rng, CH, CW, height=.55) * 1.1
    for k, a in cells.items():
        col, row = k % 4, (1 if k < 4 else 0)
        ys, xs = slice(row * CH, (row + 1) * CH), slice(col * CW, (col + 1) * CW)
        alpha[ys, xs] = np.clip(a, 0, 1)
        if k == 7:
            tint[ys, xs] = 1
    alpha *= breakup
    variation = fbm(rng, SIZE, SIZE, (32, 32), 3)[..., None]
    rgb = (GRIME * (1 - tint[..., None]) + ALGAE * tint[..., None]) * (.75 + .5 * variation)
    ones = np.ones((SIZE, SIZE), np.float32)
    rough = ones * .88
    smooth = 1 - rough
    zero = ones * 0
    gray = lambda m: np.dstack([m, m, m, ones])
    out = pbr.TEXTURES / NAME
    out.mkdir(parents=True, exist_ok=True)
    data = {"BaseColor": np.dstack([np.clip(rgb, 0, 1), alpha]), "Normal": np.dstack([ones * .5, ones * .5, ones, ones]),
            "Roughness": gray(rough), "Metallic": gray(zero), "AO": gray(ones), "MaskMap": np.dstack([zero, ones, ones, smooth]),
            "MetallicSmoothness": np.dstack([zero, zero, zero, smooth])}
    for key, d in data.items():
        pbr._write(out / f"{NAME}_{key}.png", d)
    files = {k: f"textures/{NAME}/{NAME}_{k}.png" for k in pbr.MAPS}
    return {"slug": NAME, "resolucion": [SIZE, SIZE], "celdas": "4 × 2 de 512 × 1024 px", "archivos": files,
            "alfa_medio": float(alpha.mean()), "alfa_max": float(alpha.max()),
            "sha256": {Path(r).name: hashlib.sha256((pbr.ROOT / "Catalogo" / r).read_bytes()).hexdigest() for r in files.values()}}


if __name__ == "__main__":
    record = build()
    target = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else None
    if target:
        Path(target).parent.mkdir(parents=True, exist_ok=True)
        Path(target).write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "sha256"}, ensure_ascii=False))
