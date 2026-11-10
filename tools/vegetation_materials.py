"""Atlas reproducibles de hojas, brotes y flores con mapas para ambos pipelines."""
from hashlib import sha256
from pathlib import Path

import numpy as np

import pbr
from vegetation_specs import BARK, SPECS


def slug(number):
    return f"follaje_{number}"


def register():
    for number, spec in SPECS.items():
        pbr.LIBRARY[slug(number)] = dict(
            name=f"Follaje · {spec.name}", generated=True, alpha_clip=True, double_sided=True,
            res=4096 if number == 571 else 2048, size=(2, 2),
        )
    for key, (name, resolution, size) in BARK.items():
        pbr.LIBRARY[key] = dict(name=name, generated=True, res=resolution, size=size)


def ellipse(x, y, angle, width, length):
    axis = x * np.sin(angle) + y * np.cos(angle)
    side = x * np.cos(angle) - y * np.sin(angle)
    return (side / width) ** 2 + (axis / length) ** 2 < 1


def blade(shape, x, y, variant):
    t = np.clip((y - .08) / .84, 0, 1)
    s = np.maximum(np.sin(np.pi * t), 0)
    inside = (y > .08) & (y < .92)
    width = .40 * s ** .78
    if shape in ("lanza", "espada", "cinta"):
        width = (.32 if shape == "lanza" else .30) * s ** .6 * (1 - .57 * t)
    if shape == "banana":
        width = .41 * s ** .48 * (1 - .23 * t)
    if shape == "lira":
        width = .43 * s ** .51 * (.72 + .22 * np.cos((t - .25) * 10))
    if shape in ("corazon", "monstera"):
        width = .44 * s ** .57 * (1.1 - .35 * t)
        inside = inside & (t > .12 * (1 - np.minimum(abs(x) * 4, 1)) ** 2)
    if shape == "orbifolia":
        width = .45 * s ** .54
    if shape in ("lobulada", "estrella"):
        angles = (-1.09, -.56, 0, .56, 1.09)
        mask = np.zeros_like(x + y, dtype=bool)
        for angle in angles:
            length = .28 if angle else .36
            mask |= ellipse(x - np.sin(angle) * .23, y - .33 - np.cos(angle) * .23,
                            angle, .12 if shape == "lobulada" else .074, length)
        return mask
    mask = inside & (abs(x) < width * (1 + .028 * np.sin(y * 175 + variant)))
    if shape in ("monstera", "banana"):
        for side in (-1, 1):
            for i in range(5 if shape == "monstera" else 3):
                start = .27 + .105 * i + .022 * side + .019 * np.sin(i * 4 + variant)
                notch = .014 if shape == "monstera" else .007
                cut = abs(y - start - .50 * abs(x)) < notch * (.52 + .85 * abs(x))
                split = .10 + .085 * (.5 + .5 * np.sin(i * 3 + variant * 2 - side))
                mask &= ~((x * side > split) & cut)
                if shape == "monstera" and i < 3 and variant != 1:
                    mask &= ~ellipse(x - side * (.10 + .017 * i), y - start - .039, side * 1.03, .013 + .003 * i, .032 + .006 * i)
        if shape == "monstera":
            mask |= (abs(x) < .009) & (y > .071) & (y < .24)
    return mask


def compound(shape, x, y, variant):
    pairs = {"helecho": 26, "fronda": 34, "pinnada": 5, "bipinnada": 9, "aciculas": 28}.get(shape, 0)
    mask = abs(x) < (.007 + .005 * (1 - y))
    mask = mask & (y > .07) & (y < .92)
    if shape in ("trifoliada", "palmada"):
        for angle in ((-.75, 0, .75) if shape == "trifoliada" else (-1.15, -.58, 0, .58, 1.15)):
            mask |= ellipse(x - .30 * np.sin(angle), y - .19 - .37 * np.cos(angle), angle, .10, .30)
        return mask
    for i in range(pairs):
        t = (i + .6) / pairs
        z = .14 + t * .72
        extent = (.28 if shape in ("helecho", "aciculas") else .36) * np.sin(np.pi * t) ** .65
        for side in (-1, 1):
            angle = side * (1.10 - .55 * t)
            if shape == "bipinnada":
                for j in range(5):
                    distance = extent * (j + 1) / 5
                    mask |= ellipse(x - side * distance, y - z - distance * .34, side * .38, .018, .033)
            else:
                thickness = {"pinnada": .065, "helecho": .018, "aciculas": .010, "fronda": .017}[shape]
                mask |= ellipse(x - side * extent * .50, y - z - extent * .22 - side * .006,
                                angle, thickness, extent * .62)
    return mask


COMPOUND = {"helecho", "fronda", "pinnada", "bipinnada", "aciculas", "trifoliada", "palmada"}


def tile(spec, x, y, index, tree):
    flower = index == 3 and spec.flower
    if flower and tree:
        alpha = np.zeros_like(x + y, dtype=bool)
        for dx, dy, radius in ((-.15, .34, .19), (.16, .52, .18), (-.12, .68, .16), (.12, .28, .14)):
            for k in range(5):
                angle = k * np.pi * .4 + dy
                alpha |= ellipse(x - dx - np.sin(angle) * radius * .44,
                                 y - dy - np.cos(angle) * radius * .44, angle, radius * .30, radius * .61)
        tone = np.exp(-((x + .07) ** 2 + (y - .47) ** 2) * 34) * .17
    elif flower:
        alpha = blade("corazon" if spec.name == "Anturio rojo" else "lanza", x, y, 0)
        tone = np.cos(y * 7) * .11
    elif tree and index == 2 and spec.shape not in ("fronda", "aciculas", "bipinnada"):
        alpha = (abs(x) < .008) & (y > .06) & (y < .90)
        for i in range(4):
            for side in (-1, 1):
                xx = (x - side * (.19 - i * .023)) * 2.5
                yy = (y - (.20 + i * .16)) * 3.4 - side * .037 + xx * side * .50 + .5
                alpha |= compound(spec.shape, xx, yy, 0) if spec.shape in COMPOUND else blade(spec.shape, xx, yy, 0)
        tone = np.sin(x * 17 + y * 21) * .10
    elif spec.shape in ("fronda", "helecho") and index == 2:
        alpha = blade("lanza", x, y, index)
        tone = .06 * np.cos(y * 7)
    else:
        alpha = compound(spec.shape, x, y, index) if spec.shape in COMPOUND else blade(spec.shape, x, y, index)
        tone = .085 * np.cos(y * 6 + index * .7)
    vein = .18 * np.exp(-abs(x) * 92) + .074 * np.exp(-abs(np.sin((y - abs(x) * .77) * 50)) * 13)
    fine = .027 * np.sin(x * 573 + np.sin(y * 191) * 2) * np.sin(y * 297 + x * 133)
    mottling = .045 * np.sin(x * 29 + y * 19 + index * 6) * np.cos(y * 51 - x * 42) + fine
    tone = 1 + tone + mottling + vein - .17 * abs(x) + (index % 3 - 1) * .08
    color = (np.asarray(spec.flower if flower else spec.color) * tone[..., None]).astype(np.float32) / 255
    if not flower and spec.shape in ("espada", "cinta", "orbifolia", "corazon"):
        if spec.shape == "orbifolia":
            stripes = np.maximum(np.sin((y - abs(x) * .42) * 68), 0) ** 3 * .65
        elif spec.shape == "espada":
            stripes = .32 * np.maximum(np.sin(y * 113 + np.sin(x * 27) * .7), 0)
            t = np.clip((y - .08) / .84, 0, 1)
            edge = .30 * np.maximum(np.sin(np.pi * t), 0) ** .6 * (1 - .57 * t)
            stripes = np.maximum(stripes, (abs(x) > edge * .83) * .82)
        elif spec.shape == "cinta":
            stripes = (abs(x) < .075) * .83
        elif spec.habit == "colgante":
            flow = x + .08 * np.sin(19 * y + index) + .036 * np.sin(32 * y - 21 * x)
            patches = (.58 * np.sin(16 * flow + 8 * y + index * 1.77)
                       + .31 * np.sin(37 * flow - 16 * y + 1.8 * np.sin(y * 12))
                       + .19 * np.cos(58 * x + 27 * y))
            stripes = .56 * np.clip((patches - .32 + .10 * index) * 1.9, 0, 1)
        else:
            stripes = (np.sin(y * 23 + x * 13) * np.cos(x * 39 - y * 14) > .45) * .08
        cream = np.array((.76, .73, .36) if spec.shape == "espada" else (.67, .73, .52))
        color += (cream - color) * stripes[..., None]
    rough = np.clip((.56 if flower else .66) + mottling * 1.2 - vein * .45, .34, .85)
    return color, alpha, vein + fine, rough


def save_maps(key, color, alpha, bump, rough):
    directory = pbr.TEXTURES / key
    directory.mkdir(parents=True, exist_ok=True)
    one = np.ones_like(alpha, dtype=np.float32)
    zero = np.zeros_like(one)
    ao = np.clip(.96 + bump * .22, .82, 1)
    dy, dx = np.gradient(bump.astype(np.float32))
    normal = np.dstack((-dx * 5, -dy * 5, one))
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    smooth = 1 - rough
    channels = {
        "BaseColor": (color[..., 0], color[..., 1], color[..., 2], alpha),
        "Normal": tuple(normal[..., i] * .5 + .5 for i in range(3)) + (one,),
        "Roughness": (rough, rough, rough, one),
        "Metallic": (zero, zero, zero, one),
        "AO": (ao, ao, ao, one),
        "MaskMap": (zero, ao, one, smooth),
        "MetallicSmoothness": (zero, zero, zero, smooth),
    }
    for suffix in pbr.MAPS:
        path = directory / f"{key}_{suffix}.png"
        scratch = path.with_name(f"{path.stem}.tmp.png")
        pbr._write(scratch, np.dstack(channels[suffix]))
        scratch.replace(path)


def cache(key, spec):
    path = pbr.TEXTURES / key / "fuente.sha256"
    signature = sha256(Path(__file__).read_bytes() + repr(spec).encode()).hexdigest()
    fresh = (path.is_file() and path.read_text() == signature
             and all((path.parent / f"{key}_{suffix}.png").is_file() for suffix in pbr.MAPS))
    return path, signature, fresh


def atlas(number, spec, tree):
    key = slug(number)
    marker, signature, fresh = cache(key, spec)
    if not fresh:
        marker.unlink(missing_ok=True)
        res = pbr.LIBRARY[key]["res"]
        n = res // 2
        u = (np.arange(n, dtype=np.float32) + .5) / n
        x, y = u[None, :] - .5, u[:, None]
        color = np.empty((res, res, 3), dtype=np.float32)
        alpha, bump, rough = (np.empty((res, res), dtype=np.float32) for _ in range(3))
        for i in range(4):
            col, row = i % 2 * n, i // 2 * n
            region = np.s_[row:row + n, col:col + n]
            color[region], alpha[region], bump[region], rough[region] = tile(spec, x, y, i, tree)
        save_maps(key, color, alpha, bump, rough)
        marker.write_text(signature)
    material = pbr.get(key)
    shader = material.node_tree.nodes.get("Principled BSDF")
    alpha_input = shader.inputs["Alpha"]
    if alpha_input.links and alpha_input.links[0].from_node.type == "TEX_IMAGE":
        base = alpha_input.links[0].from_socket
        cutoff = material.node_tree.nodes.new("ShaderNodeMath")
        cutoff.operation = "GREATER_THAN"
        cutoff.inputs[1].default_value = .45
        material.node_tree.links.new(base, cutoff.inputs[0])
        material.node_tree.links.new(cutoff.outputs[0], alpha_input)
    return material


def bark(key):
    if key not in BARK:
        return pbr.get(key)
    marker, signature, fresh = cache(key, BARK[key])
    if not fresh:
        marker.unlink(missing_ok=True)
        res = BARK[key][1]
        u = np.arange(res, dtype=np.float32) * (2 * np.pi / res)
        x, y = u[None, :], u[:, None]
        grain = np.sin(121 * x + .9 * np.sin(4 * y)) * np.cos(13 * y - x)
        flow = np.sin(11 * x + np.sin(4 * y) * .67) + .48 * np.cos(3 * y + 7 * x) + .22 * np.sin(17 * y - 3 * x)
        if key == "corteza_pindo":
            flow = np.cos(y * 8 + .12 * np.sin(x * 4)) ** 11 + .29 * flow
        if key == "corteza_ceiba":
            flow = .44 * flow + .38 * np.sin(7 * x + 2 * np.sin(3 * y)) * np.cos(2 * y - x)
            grain *= .43
        if key in ("corteza_platano", "corteza_crespon"):
            flow = np.digitize(flow + grain * .08, [-.50, .20, .64]).astype(np.float32) * .47 - .62
        base = {
            "corteza_ceiba": (.30, .39, .24), "corteza_platano": (.46, .44, .34),
            "corteza_pindo": (.42, .39, .31), "corteza_crespon": (.51, .43, .36),
        }[key]
        tone = .12 * flow + .027 * grain
        color = np.asarray(base, dtype=np.float32) * (1 + tone[..., None] * 2)
        save_maps(key, color, np.ones_like(flow), flow * .29 + grain * .06, .72 + tone)
        marker.write_text(signature)
    return pbr.get(key)
