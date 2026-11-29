"""Película de polvo para zócalos, sin iluminar ni duplicar la pintura base."""

import math

import bpy
import numpy as np

import pbr

SLUG = "auto_polvo_zocalo"


def prepare():
    folder = pbr.TEXTURES / SLUG
    if all((folder / f"{SLUG}_{key}.png").is_file() for key in pbr.MAPS):
        return
    folder.mkdir(parents=True, exist_ok=True)
    res = pbr.LIBRARY[SLUG]["res"]
    shape = (res, res)
    x = np.linspace(0, 1, res, dtype=np.float32)[None, :]
    y = np.linspace(0, 1, res, dtype=np.float32)[:, None]
    rng = np.random.default_rng(231)
    grit = rng.random(shape, dtype=np.float32)
    coarse = .58 + .16*np.sin(29*x+65*y) * np.cos(42*x-23*y)
    puffs = .3 + .72*(np.exp(-((x-.12)/.12)**2) + np.exp(-((x-.88)/.12)**2))
    fade = np.minimum(x, 1-x)*19
    moisture = np.clip(1-y*1.56-.21*np.sin(x*31)*y, 0, 1)
    alpha = np.clip(coarse * puffs * fade * moisture**1.8 * (.49+grit*.65), 0, .37)
    one, zero = np.ones(shape, np.float32), np.zeros(shape, np.float32)
    smooth = .19 + grit*.05
    tint = .84 + grit*.25

    def rgba(*channels):
        return np.dstack([np.broadcast_to(channel, shape) for channel in channels])

    maps = {
        "BaseColor": rgba(.34*tint, .284*tint, .217*tint, alpha),
        "Normal": rgba(.5, .5, 1, one),
        "Roughness": rgba(1-smooth, 1-smooth, 1-smooth, one),
        "Metallic": rgba(zero, zero, zero, one),
        "AO": rgba(one, one, one, one),
        "MaskMap": rgba(zero, one, one, smooth),
        "MetallicSmoothness": rgba(zero, zero, zero, smooth),
    }
    for key, data in maps.items():
        pbr._write(folder / f"{SLUG}_{key}.png", data)


def add_rocker_dirt(project, first_y, last_y, width, z_bottom, height):
    prepare()
    cols, rows = max(30, math.ceil((last_y-first_y)*25)), 10
    verts, faces, coords = [], [], []
    for side in (-1, 1):
        base = len(verts)
        for j in range(rows+1):
            for i in range(cols+1):
                u, v = i/cols, j/rows
                y = first_y+(last_y-first_y)*u
                z = z_bottom+height*v
                verts.append(project((side*width, y, z), (-side, 0, 0), .0028))
                coords.append((u if side > 0 else 1-u, v))
        for j in range(rows):
            for i in range(cols):
                k = base+j*(cols+1)+i
                face = (k, k+1, k+cols+2, k+cols+1)
                faces.append(face if side > 0 else face[::-1])
    name = "Polvo de carretera en zócalos"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(pbr.get(SLUG))
    uvs = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        uvs.data[loop.index].uv = coords[loop.vertex_index]
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj["keep_uv"] = True
    obj["lod_drop"] = 2
    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False
