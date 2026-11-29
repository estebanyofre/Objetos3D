"""Ambientación urbana reproducible: fotoescaneos CC0, impresos propios y PBR.

Preparar con download_environment.ps1 y environment_prints.ps1; construir con
catalog.py. Las acumulaciones conservan las UV de cada pieza y pivote en suelo.
"""
import json
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

import pbr
import polyhaven_assets as ph
from environment_specs import SPECS
from geo import box, cylinder, rod
from household import lathe
from vegetation_materials import save_maps

ROOT = Path(__file__).resolve().parent.parent
PRINTS = ROOT / "descargas/environment-prints"
PHOTO = ROOT / "descargas/polyhaven"
VERSION = 4


def material(key, photo=None, printed=None, size=(1, 1)):
    slug = "env_" + key
    folder = pbr.TEXTURES / slug
    meta_file = folder / "material.json"
    if meta_file.exists():
        cached = json.loads(meta_file.read_text(encoding="utf-8"))
        if cached.get("version") == VERSION:
            pbr.LIBRARY[slug] = cached
            return pbr.get(slug)
    res = 4096 if key.startswith("grafiti") else 2048
    rng = np.random.default_rng(sum(map(ord, key)))
    substrate = None
    if printed:
        image = pbr._read(PRINTS / f"{printed}.png", res)
        color, opacity = image[..., :3], image[..., 3]
        from grime_atlas import fbm
        dirt = fbm(rng, res, res, (5, 5), 5)
        if not key.startswith("grafiti"):
            stains = np.clip((dirt-.50)*5,0,.48)
            color *= (1-stains[...,None]*np.array([.25,.35,.49],np.float32))
        else:
            # Pintura erosionada por la porosidad real del soporte, con salpicado.
            wear = pbr._read(ROOT/"descargas/ambientcg/SurfaceImperfections015/SurfaceImperfections015_2K-JPG_Opacity.jpg",res)[...,0]
            opacity = opacity * np.clip((wear-.07)*4,0,1) * np.clip((dirt-.24)*6,0,1)
            substrate = "ladrillo_viejo" if int(key[-1]) in (0,3,5) else "revoque"
            entry = pbr.LIBRARY[substrate]
            u = (np.arange(res,dtype=np.float32)/res*3/entry["size"][0]+.17)%1
            v = (np.arange(res,dtype=np.float32)/res*2.5/entry["size"][1]+.29)%1
            def substrate_map(suffix):
                path = pbr.TEXTURES/substrate/f"{substrate}_{suffix}.png"
                pixels = pbr._read(path,res)
                height, width = pixels.shape[:2]
                return pixels[(v*height).astype(int)[:,None],(u*width).astype(int)[None,:]]
            base = substrate_map("BaseColor")[...,:3]
            paint = opacity.copy()
            color = base*(1-paint[...,None])+color*paint[...,None]
            opacity = np.ones((res,res),np.float32)
    else:
        source = next((PHOTO / photo).glob(f"{photo}_diff.*"))
        image = pbr._read(source, res)
        color, opacity = image[..., :3], np.ones((res, res), np.float32)
    noise = rng.random((res, res), dtype=np.float32)
    bump = noise * .012
    rough = np.full((res, res), .83 if photo or printed in ("diario", "folleto") else .56, np.float32)
    if substrate:
        rough = substrate_map("Roughness")[...,0]*(1-paint)+.76*paint
    if photo:
        rough_file = next((PHOTO / photo).glob(f"{photo}_rough.*"))
        rough = pbr._read(rough_file, res)[..., 0]
    save_maps(slug, color, opacity, bump, rough)
    if substrate:
        pbr._write(folder/f"{slug}_Normal.png",substrate_map("Normal"))
        pbr._write(folder/f"{slug}_AO.png",substrate_map("AO"))
        ao=substrate_map("AO")[...,0]
        one=np.ones_like(ao);zero=np.zeros_like(ao)
        pbr._write(folder/f"{slug}_MaskMap.png",np.dstack((zero,ao,one,1-rough)))
    if photo:
        normal = pbr._read(next((PHOTO / photo).glob(f"{photo}_nor_gl.*")), res)
        ao = pbr._read(next((PHOTO / photo).glob(f"{photo}_ao.*")), res)[..., 0]
        one = np.ones_like(ao)
        zero = np.zeros_like(ao)
        pbr._write(folder / f"{slug}_Normal.png", normal)
        pbr._write(folder / f"{slug}_AO.png", np.dstack((ao, ao, ao, one)))
        pbr._write(folder / f"{slug}_MaskMap.png", np.dstack((zero, ao, one, 1 - rough)))
    meta = dict(name="Ambientación · " + key, generated=True, res=res, size=size,
                double_sided=True, source="Gráfica propia" if printed else
                f"Poly Haven CC0 https://polyhaven.com/a/{photo}", version=VERSION)
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    pbr.LIBRARY[slug] = meta
    return pbr.get(slug)


def mesh(name, vertices, faces, mat, uv=None, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    obj["soft"] = True
    if uv:
        obj["keep_uv"] = True
        layer = data.uv_layers.new(name="UVMap")
        for poly in data.polygons:
            for loop in poly.loop_indices:
                layer.data[loop].uv = uv[data.loops[loop].vertex_index]
    for poly in data.polygons:
        poly.use_smooth = smooth
    return obj


def scan(source, location=(0, 0, 0), scale=(1, 1, 1), angle=0, max_tris=42000):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(PHOTO / source / f"{source}_2k.gltf"))
    created = set(bpy.data.objects) - before
    objects = sorted((obj for obj in created if obj.type == "MESH"), key=lambda obj: obj.name)
    for obj in objects:
        world = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = world
    for obj in created - set(objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    points = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    low = Vector([min(p[k] for p in points) for k in range(3)])
    high = Vector([max(p[k] for p in points) for k in range(3)])
    shift = Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))
    transform = (Matrix.Translation(Vector(location)) @ Matrix.Rotation(angle, 4, "Z") @
                 Matrix.Diagonal((*scale, 1)) @ Matrix.Translation(-shift))
    converted = {}
    total = sum(len(o.data.polygons) * 2 for o in objects)
    for index, obj in enumerate(objects):
        obj.data.transform(transform @ obj.matrix_world)
        obj.matrix_world = Matrix.Identity(4)
        obj.name = f"{source}_{index}"
        obj["keep_uv"] = True
        obj["soft"] = True
        if obj.data.uv_layers:
            obj.data.uv_layers[0].name = "UVMap"
        for slot in obj.material_slots:
            original = slot.material
            if not original:
                continue
            # Blender añade .001 al volver a importar un material ya presente.
            canonical = original.name.rsplit(".", 1)[0] if original.name[-3:].isdigit() else original.name
            slug = "envscan_" + source + "_" + "".join(c if c.isalnum() else "_" for c in canonical.lower())
            if slug not in converted:
                marker = pbr.TEXTURES / slug / "material.json"
                if marker.exists():
                    pbr.LIBRARY[slug] = json.loads(marker.read_text(encoding="utf-8"))
                    converted[slug] = pbr.get(slug)
                else:
                    if source == "moss_01":
                        shader = original.node_tree.nodes.get("Principled BSDF")
                        for link in list(shader.inputs["Alpha"].links):
                            original.node_tree.links.remove(link)
                    meta = ph._convert_material(original, slug, 2048, source)
                    if source == "moss_01" and meta:
                        alpha_file = next((PHOTO/source/"textures").glob("moss_01_alpha_2k.*"))
                        color_path = pbr.TEXTURES/slug/f"{slug}_BaseColor.png"
                        color = pbr._read(color_path, 2048)
                        color[..., 3] = pbr._read(alpha_file, 2048)[..., 0]
                        pbr._write(color_path, color)
                        meta.update(alpha_clip=True, double_sided=True)
                        marker.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
                    converted[slug] = pbr.get(slug) if meta else pbr.get("acero_galvanizado")
            slot.material = converted[slug]
        if total > max_tris:
            dec = obj.modifiers.new("Presupuesto de fotoescaneo", "DECIMATE")
            dec.ratio = max_tris / total
    return objects


def paper(rng, kind="diario", location=(0, 0, .002), size=(.29, .42), curl=.02, angle=0, thick=.0002):
    mat = material(kind, printed=kind, size=size)
    nx, ny = 18, 24
    vertices, uv, faces = [], [], []
    phase = rng.uniform(0, math.tau)
    for j in range(ny + 1):
        v = j / ny
        for i in range(nx + 1):
            u = i / nx
            x, y = (u - .5) * size[0], (v - .5) * size[1]
            if i in (0,nx):
                x += rng.uniform(-.0018,.0018)
            if j in (0,ny):
                y += rng.uniform(-.0018,.0018)
            z = curl * ((2*u-1)**4 * .65 + .25 * math.sin(v*9 + phase) ** 2 +
                        .14 * abs(math.sin(u*11 + v*7 + phase)))
            # Esquinas levantadas y pliegue diagonal; la base queda sobre el suelo.
            z += curl * .6 * max(0, u + v - 1.4) ** 2
            vertices.append((x, y, z))
            uv.append((u, v))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx+1) + i
            faces.append((a, a+1, a+nx+2, a+nx+1))
    obj = mesh("Papel con pliegues", vertices, faces, mat, uv)
    obj.location = location
    obj.rotation_euler.z = angle
    solid = obj.modifiers.new("Espesor de papel", "SOLIDIFY")
    solid.thickness = thick
    solid.offset = 1
    return obj


def ground_patch(rng, photo, size=(1, 1), height=.015, shape=0):
    # Bordes recortados por geometría; no hay plano rectangular opaco alrededor.
    mat = material(photo, photo=photo, size=(1, 1))
    n, rings = 96, 16
    vertices, uv = [(0, 0, height)], [(.5, .5)]
    radii = [1 + .11 * math.sin(i*.57+shape) + .07 * math.sin(i*1.81) for i in range(n)]
    for j in range(1, rings+1):
        f = j/rings
        for i in range(n):
            a = i/n*math.tau
            # Una media luna deja libre el centro del alcorque.
            radius = radii[i] * f
            x, y = math.cos(a)*radius*size[0]/2, math.sin(a)*radius*size[1]/2
            z = .001 + height*(1-f*f)*(.72+.28*math.sin(a*5+f*8))
            vertices.append((x, y, z))
            uv.append((x+size[0]/2, y+size[1]/2))
    faces = [(0, 1+i, 1+(i+1)%n) for i in range(n)]
    for j in range(rings-1):
        a, b = 1+j*n, 1+(j+1)*n
        for i in range(n):
            faces.append((a+i, b+i, b+(i+1)%n, a+(i+1)%n))
    return mesh("Acumulación de suelo", vertices, faces, mat, uv)


def bags(index, rng):
    counts = (1, 1, 1, 2, 3, 2, 2, 5)
    layouts = ((0, 0), (.38, .06), (-.36, .13), (.14, .48), (-.22, .50))
    for j in range(counts[index]):
        x, y = layouts[j]
        scale = .68 if index == 2 else rng.uniform(.89, 1.12)
        scan("trashbag", (x, y, 0), (scale, scale, scale*(.50 if index == 1 else 1)), rng.uniform(-3, 3))
    if index == 5:
        scan("cardboard_box_01", (.58, .05, 0), (.55, .55, .35), .3)
    if index == 6:
        for j in range(4):
            paper(rng, location=(rng.uniform(-.5, .5), -.40-j*.08, .002+j*.001), angle=rng.uniform(-3, 3))


def papers(index, rng):
    kind = "diario" if index < 4 or index == 11 else "revista" if index < 8 else "folleto"
    counts = (1, 1, 2, 7, 1, 2, 1, 6, 1, 9, 1, 14)
    for j in range(counts[index]):
        spread = index in (3, 9, 11)
        x, y = (rng.uniform(-.55, .55), rng.uniform(-.42, .42)) if spread else (j*.004, j*.003)
        size = (.30, .42) if kind == "diario" else (.21, .28) if kind == "revista" else (.15, .21)
        if index == 1:
            size = (.30, .21)
        if index in (2, 5):
            x = -.14 if j == 0 else .14
        z = .001 + (j*.004 if index == 7 else j*.0008)
        paper(rng, kind, (x, y, z), size, .06 if index in (6, 10, 11) else .018,
              rng.uniform(-3, 3) if spread else rng.uniform(-.15, .15), .002 if kind == "revista" else .00015)


def leaves(index, rng):
    sizes = ((1.1, .8), (.9, .8), (.95, .9), (1.8, .34), (.8, .8), (1.2, 1),
             (1.5, 1.3), (1.7, .40), (.8, .7), (1.4, 1.4))
    photo = ("dry_decay_leaves", "forest_leaves_03", "brown_mud_leaves_01")[index % 3]
    size=sizes[index]
    obj = None
    if index not in (0,1,6):
        obj = ground_patch(rng, photo, (size[0]*.80,size[1]*.80), .07 if index == 2 else .009, index)
    if index == 9 and obj is not None:
        # Anillo real: no tapar el hueco de un árbol con una tarjeta cuadrada.
        import bmesh
        bm = bmesh.new(); bm.from_mesh(obj.data)
        inside = [v for v in bm.verts if v.co.xy.length < .30]
        bmesh.ops.delete(bm, geom=inside, context="VERTS")
        bm.to_mesh(obj.data); bm.free()
    mat=leaf_material()
    vertices,faces,uv=[],[],[]
    count=95 if index in (0,1) else 260
    for j in range(count):
        u,v=rng.uniform(-1,1),rng.uniform(-1,1)
        if u*u+v*v>1 or (index==9 and (u*size[0]/2)**2+(v*size[1]/2)**2<.10):
            continue
        length=rng.uniform(.065,.145)
        width=length*rng.uniform(.40,.72)
        angle=rng.uniform(0,math.tau)
        lift=.001+(max(0,1-u*u-v*v)*.075 if index==2 else rng.uniform(0,.006))
        transform=Matrix.Translation((u*size[0]/2,v*size[1]/2,lift)) @ Matrix.Rotation(angle,4,"Z")
        start=len(vertices)
        nx, ny = 4, 8
        tile = (0, 1, 5, 7)[j % 4] if index == 1 else j % 16
        for y in range(ny+1):
            t=y/ny
            for x in range(nx+1):
                s=x/nx-.5
                z=.009*(s*2)**2+.004*(1+math.sin(t*math.pi*2+angle))*t+.008*t*t
                vertices.append(tuple(transform@Vector((s*width,(t-.5)*length,z))))
                uv.append(((tile % 4 + t)/4,(tile // 4 + 1-x/nx)/4))
        for y in range(ny):
            for x in range(nx):
                a=start+y*(nx+1)+x
                faces.append((a,a+1,a+nx+2,a+nx+1))
    mesh("Hojas secas individuales curvadas",vertices,faces,mat,uv)
    if index == 8:
        for j in range(9):
            x, y = rng.uniform(-.3, .3), rng.uniform(-.25, .25)
            rod("Ramita seca", (x, y, .018), (x+rng.uniform(.08, .25), y+.13, .021), .003, pbr.get("madera_exterior"), vertices=7)


def leaf_material():
    key = "env_hojas_caidas"
    folder = pbr.TEXTURES / key
    marker = folder / "material.json"
    source = "ambientCG CC0: LeafSet028"
    if marker.exists():
        cached = json.loads(marker.read_text(encoding="utf-8"))
        if cached.get("source") == source:
            pbr.LIBRARY[key] = cached
            return pbr.get(key)
    res = 4096
    atlas = ROOT / "descargas/ambientcg/LeafSet028"
    def read_map(kind):
        return pbr._read(atlas / f"LeafSet028_4K-JPG_{kind}.jpg", res)
    color = read_map("Color")[...,:3]
    opacity = read_map("Opacity")[...,0]
    rough = read_map("Roughness")[...,0]
    bump = read_map("Displacement")[...,0] - .5
    save_maps(key, color, opacity, bump, rough)
    pbr._write(folder / f"{key}_Normal.png", read_map("NormalGL"))
    meta = dict(name="Hojas caídas · atlas fotográfico CC0", generated=True, res=res, size=(1.1,.55),
                alpha_clip=True, double_sided=True, source=source)
    marker.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
    pbr.LIBRARY[key] = meta
    return pbr.get(key)


def cup(rng, location=(0, 0, 0), crushed=False):
    profile = [(0, .002), (.027, .002), (.029, .006), (.045, .117), (.046, .12),
               (.0425, .12), (.026, .009), (0, .009)]
    obj = lathe("Vaso usado con borde enrollado", profile, pbr.get("plastico_blanco"), location, segments=48, bevel=.0008)
    if crushed:
        for v in obj.data.vertices:
            v.co.x *= .30 + .40*v.co.z/.12
            v.co.z += .009 * math.sin(v.co.y*110)
        obj.rotation_euler.y = .95
        obj.location.z += .035
    return obj


def can(rng, location=(0, 0, .03)):
    obj = lathe("Lata arrugada", [(.024, 0), (.032, .008), (.033, .10), (.027, .115), (0, .115)],
                pbr.get("acero_cepillado"), location, segments=48, bevel=.001)
    for v in obj.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        factor = .70+.22*math.sin(a*5+v.co.z*130)
        v.co.x *= factor
        v.co.z *= .44
    round_rim("Aro de apertura", (location[0], location[1], location[2]+.052), .01, .0015,
              pbr.get("acero_cepillado"), segments=24)


def round_rim(name, location, radius, tube, mat, segments=48):
    profile = [(radius+tube*math.cos(angle), tube*math.sin(angle))
               for angle in (math.tau*i/8 for i in range(8))]
    return lathe(name, profile, mat, location, segments=segments, closed=True)


def cigarette(location, angle=0):
    obj = cylinder("Colilla de filtro", location, .0036, .018, pbr.get("bambu"), vertices=10,
                   rotation=(math.pi/2, 0, angle), bevel=.0004)
    cylinder("Ceniza quemada", (location[0], location[1]+.009, location[2]), .0036, .004,
             pbr.get("ceniza"), vertices=10, rotation=(math.pi/2, 0, angle), bevel=.0003)
    return obj


def rubbish(index, rng):
    if index == 0:
        scan("cardboard_box_01", (0, 0, 0), (1, .9, .85))
    elif index == 1:
        cardboard = pbr.get("carton")
        tape = pbr.get("plastico_beige")
        for x, y, width, length, height in ((-.28, -.05, .47, .36, .29), (.22, .04, .36, .30, .22)):
            panel = .004
            box("Fondo de caja", (x, y, panel/2), (width, length, panel), cardboard, bevel=.001)
            for side in (-1, 1):
                box("Pared larga", (x, y+side*(length-panel)/2, height/2),
                    (width, panel, height), cardboard, bevel=.001)
                box("Testero", (x+side*(width-panel)/2, y, height/2),
                    (panel, length-2*panel, height), cardboard, bevel=.001)
                box("Solapa cerrada", (x, y+side*length/4, height+panel/2),
                    (width, length/2-.0025, panel), cardboard, bevel=.001)
            box("Cinta de embalaje", (x, y, height+panel+.00035),
                (width-.009, .050, .0007), tape, bevel=.0002)
        for z, x, y, angle in ((.300, -.277, -.047, -.07), (.311, -.287, -.055, .08)):
            sheet = box("Cartón plegado", (x, y, z), (.385, .276, .012), cardboard, bevel=.004)
            sheet.rotation_euler.z = angle
    elif index in (2, 3):
        bags(5 if index == 2 else 6, rng)
        for j in range(8):
            paper(rng, "folleto", (rng.uniform(-.6, .6), rng.uniform(-.65, .4), .004+j*.001), angle=rng.uniform(-3, 3))
        for j in range(3):
            cup(rng, (j*.13-.3, -.65, .01), True)
    elif index == 4:
        cup(rng, crushed=True)
    elif index == 5:
        can(rng)
    elif index == 6:
        ground_patch(rng, "brown_mud_leaves_01", (.26, .21), .002)
        for j in range(18):
            cigarette((rng.uniform(-.11, .11), rng.uniform(-.08, .08), .005), rng.random()*6)
    else:
        for j in range(42):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
            obj = bpy.context.object; obj.name="Fragmento de mampostería"
            obj.location=(rng.uniform(-.45, .45), rng.uniform(-.3, .3), .018)
            obj.scale=(rng.uniform(.012,.06), rng.uniform(.012,.05), rng.uniform(.01,.026))
            obj.data.materials.append(pbr.get("ladrillo_viejo" if j%3 else "hormigon"))


def moss(index, rng):
    # La fuente es un kit de brotes de 1–3 cm, exhibidos en fila: se instancian
    # como matas densas, no se publica la fila de piezas del archivo original.
    templates = scan("moss_01")
    library = []
    for obj in templates:
        coordinates = [v.co.copy() for v in obj.data.vertices]
        low = Vector([min(v[k] for v in coordinates) for k in range(3)])
        high = Vector([max(v[k] for v in coordinates) for k in range(3)])
        shift = Vector(((low.x+high.x)/2,(low.y+high.y)/2,low.z))
        library.append(([v-shift for v in coordinates],
                        [tuple(p.vertices) for p in obj.data.polygons],
                        [tuple(d.uv) for d in obj.data.uv_layers.active.data], obj.data.materials[0]))
    sizes = ((.25,.21),(.65,.48),(.85,.075),(.37,.35),(.9,.6),(1.4,.12),(.8,.55),(1.2,.19))
    width, depth = sizes[index]
    if index == 4:
        ground_patch(rng,"concrete_moss",(width,depth),.008,index)
    vertices, faces, loop_uv = [], [], []
    count = int(width*depth*9000)
    for j in range(count):
        u, v = rng.uniform(-1,1), rng.uniform(-1,1)
        if u*u+v*v > .88+.10*math.sin(u*17+v*11):
            continue
        if index == 6 and math.sin(u*9+v*13) < -.15:
            continue
        coords, polygons, uv, mat = library[j % len(library)]
        angle, scale = rng.uniform(0,math.tau), rng.uniform(.75,1.2)
        transform = Matrix.Translation((u*width/2,v*depth/2,.001)) @ Matrix.Rotation(angle,4,"Z")
        start = len(vertices)
        vertices.extend(tuple(transform @ (co*scale)) for co in coords)
        faces.extend(tuple(start+k for k in polygon) for polygon in polygons)
        loop_uv.extend(uv)
    obj = mesh("Mata densa de musgo",vertices,faces,library[0][3])
    obj["keep_uv"] = True
    layer = obj.data.uv_layers.new(name="UVMap")
    for index_uv, value in enumerate(loop_uv):
        layer.data[index_uv].uv = value
    for template in templates:
        bpy.data.objects.remove(template,do_unlink=True)


def graffiti(index, rng):
    # Frente -Y, origen centrado en la base, módulo de 3 m × 2,5 m.
    substrate = "ladrillo_viejo" if index in (0, 3, 5) else "revoque"
    box("Muro de patio", (0, 0, 1.25), (3, .16, 2.5), pbr.get(substrate), bevel=.009)
    box("Albardilla", (0, 0, 2.505), (3.04, .20, .035), pbr.get("hormigon"), bevel=.004)
    mat = material(f"grafiti{index}", printed=f"grafiti{index}", size=(3, 2.5))
    mesh("Pintura de aerosol", [(-1.49,-.081,0), (1.49,-.081,0), (1.49,-.081,2.49), (-1.49,-.081,2.49)],
         [(0,1,2,3)], mat, [(0,0),(1,0),(1,1),(0,1)], smooth=False)
    # Desgaste físico en la base y juntas superficiales fotoescaneadas.
    for j in range(7):
        x = rng.uniform(-1.35, 1.35)
        box("Reparación de zócalo", (x,-.082,rng.uniform(.02,.06)), (.10,.006,.035), pbr.get("hormigon"), bevel=.003)


def keg(location=(0, 0, 0)):
    mat = pbr.get("inox_electro")
    profile = [(0, .02),(.165,.02),(.188,.045),(.19,.10),(.185,.12),(.185,.47),(.19,.50),(.188,.55),(.165,.575),(0,.575)]
    lathe("Barril de 50 litros", profile, mat, location, segments=64, bevel=.002)
    for h in (.055,.17,.42,.53):
        round_rim("Nervadura de barril", (location[0],location[1],location[2]+h),.187,.008,mat)
    cylinder("Válvula de barril", (location[0],location[1],location[2]+.582),.027,.016,mat)
    round_rim("Aro de agarre superior",(location[0],location[1],location[2]+.61),.178,.006,mat)
    for angle in (0,math.pi/2,math.pi,math.pi*1.5):
        x,y=location[0]+math.cos(angle)*.178,location[1]+math.sin(angle)*.178
        rod("Soporte del aro de agarre",(x,y,location[2]+.55),(x,y,location[2]+.61),.008,mat,vertices=12)


def crate(rng):
    mat = pbr.get("plastico_verde")
    box("Base de cajón", (0,0,.025),(.42,.30,.045),mat,bevel=.005)
    for x in (-.195,.195):
        for y in (-.135,.135):
            box("Esquina de cajón",(x,y,.13),(.025,.025,.25),mat,bevel=.003)
    for h in (.10,.22):
        for x in (-.2,.2):
            box("Lateral de cajón",(x,0,h),(.016,.29,.055),mat,bevel=.003)
        for y in (-.14,.14):
            box("Frente de cajón",(0,y,h),(.40,.016,.055),mat,bevel=.003)
    # Botellas de vidrio ámbar con cuello, boca abierta y espesor.
    for x in (-.13,0,.13):
        for y in (-.075,.075):
            lathe("Botella retornable",[(0,0),(.031,0),(.033,.02),(.033,.17),(.014,.205),(.014,.265),
                  (.016,.27),(.010,.27),(.010,.235)],pbr.get("vidrio_ambar"),(x,y,.047),segments=32,bevel=.0005)


def table(stool=False):
    top = .76 if stool else 1.08
    length, width = (.34,.34) if stool else (.8,.68)
    for j in range(4):
        box("Tabla con desgaste", (0,(j-1.5)*width/4,top),(length,width/4-.006,.035),pbr.get("madera_exterior"),bevel=.004)
    for x in (-length*.36,length*.36):
        for y in (-width*.34,width*.34):
            rod("Pata de acero",(x,y,.018),(x*.85,y*.85,top-.02),.016,pbr.get("pintura_antracita"),vertices=16)
        rod("Travesaño",(x,-width*.34,.28),(x,width*.34,.28),.012,pbr.get("pintura_antracita"))
    rod("Apoyapiés",(-length*.36,0,.28),(length*.36,0,.28),.012,pbr.get("pintura_antracita"))
    for x in (-length*.39,length*.39):
        for j in range(4):
            cylinder("Tornillo avellanado",(x,(j-1.5)*width/4,top+.018),.003,.001,pbr.get("acero_cepillado"),vertices=12,bevel=0)


def ashtray(rng):
    lathe("Cenicero de acero",[(0,.002),(.072,.002),(.078,.008),(.078,.026),(.072,.03),(.066,.024),(.06,.01),(0,.01)],
          pbr.get("acero_cepillado"),segments=64,bevel=.001)
    cylinder("Ceniza acumulada",(0,0,.012),.05,.003,pbr.get("ceniza"),vertices=32,bevel=.001)
    for j in range(10):
        cigarette((rng.uniform(-.035,.035),rng.uniform(-.035,.035),.017),rng.random()*6)


def brewery(index, rng):
    if index == 0:
        keg()
    elif index == 1:
        crate(rng)
    elif index in (2,3):
        table(index == 3)
    elif index == 4:
        box("Bandeja usada",(0,0,.008),(.43,.31,.012),pbr.get("acero_cepillado"),bevel=.008)
        for j in range(5):
            cup(rng,((j%3-1)*.11,(j//3-.5)*.12,.015))
    elif index == 5:
        for j in range(5):
            paper(rng,"folleto",(rng.uniform(-.12,.12),rng.uniform(-.10,.10),.002+j*.0008),(.095,.095),.002,rng.random()*6,.001)
        paper(rng,"diario",(.13,.07,.005),(.16,.16),.04)
    elif index == 6:
        ashtray(rng)
    else:
        bags(5,rng)
        keg((.7,.32,0))
        for j in range(8):
            cup(rng,(rng.uniform(-.5,.6),rng.uniform(-.7,-.3),.01),j%2==0)
        for j in range(6):
            paper(rng,"folleto",(rng.uniform(-.5,.7),rng.uniform(-.8,-.2),.005+j*.001),angle=rng.random()*6)


BUILDERS = {"bolsas": bags, "papeles": papers, "hojarasca": leaves, "residuos": rubbish,
            "musgo": moss, "grafitis": graffiti, "cerveceria": brewery}


def build(number):
    spec = SPECS[number]
    BUILDERS[spec["family"]](spec["index"], random.Random(number))
    # Eliminar datablocks importados sin uso antes del perfil de materiales.
    for mat in list(bpy.data.materials):
        if not mat.users:
            bpy.data.materials.remove(mat)
