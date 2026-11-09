"""Fachadas con vanos reales para los edificios del lote PR-I (paso 44).

Reemplaza las ventanas "pegadas" sobre un volumen macizo por:
- muros como malla con huecos (sin booleanos) y mochetas con el espesor del muro;
- carpinterías empotradas: marco, hojas corredizas o de abrir, banderola, vidrio de 6 mm, herrajes;
- alféizar exterior con pendiente, antepecho interior, dinteles, molduras, persianas de enrollar y rejas;
- vidrieras con parantes y puertas, portones seccionales y muros cortina con antepechos por piso;
- detrás de cada vidrio, un ambiente cerrado de poca profundidad (piso, cielorraso, paredes, cortinas o estores,
  luminarias y muebles según el uso) para que el vidrio muestre profundidad real y no el muro.

Marco local de cada lado: la cara exterior del muro es el plano y = 0 y mira a −Y; y crece hacia adentro,
u corre a lo largo del lado (de izquierda a derecha visto desde afuera) y z es la altura absoluta.
side_matrix() lleva ese marco a la cara correspondiente del volumen (misma convención que buildings._place_side).
Metros, Z arriba.
"""
import math
import random
import zlib

import bmesh
import bpy
from mathutils import Matrix, Vector

import pbr

SIDES = ("front", "back", "left", "right")
# Bisel por grupo (chaflán de un segmento). Los grupos sin bisel no se deciman en los LOD (lod_keep).
GROUP_BEVEL = {"Carpintería": .0025, "Herrajes": .0012, "Alféizar": .004, "Dintel": .004, "Moldura": .005,
               "Mueble": .004, "Reja": .001, "Equipo": .006}
WELD = ("Muro",)
LOD_DROP = ("Herrajes", "Mueble", "Equipo")  # no pasan al LOD2

INTERIORS = {
    "vivienda":    dict(floor="roble_natural", walls=("interior_blanco", "interior_calido", "interior_gris", "interior_blanco"), depth=3.2, lit=.22, lamp="difusor"),
    "hotel":       dict(floor="alfombra", walls=("interior_calido", "interior_blanco"), depth=3.6, lit=.30, lamp="difusor"),
    "oficina":     dict(floor="alfombra", walls=("interior_blanco", "interior_gris"), depth=4.5, lit=.50, lamp="difusor_frio"),
    "hospital":    dict(floor="terrazo", walls=("interior_verde", "interior_blanco"), depth=3.8, lit=.55, lamp="difusor_frio"),
    "aula":        dict(floor="terrazo", walls=("interior_calido", "interior_blanco"), depth=5.0, lit=.70, lamp="difusor_frio"),
    "local":       dict(floor="granito", walls=("interior_blanco",), depth=6.0, lit=1.0, lamp="difusor_frio"),
    "hall":        dict(floor="granito", walls=("interior_calido", "interior_blanco"), depth=6.0, lit=1.0, lamp="difusor"),
    "biblioteca":  dict(floor="roble_natural", walls=("interior_calido",), depth=6.0, lit=1.0, lamp="difusor"),
    "restaurante": dict(floor="roble_natural", walls=("interior_calido",), depth=6.0, lit=1.0, lamp="difusor"),
    "deposito":    dict(floor="hormigon", walls=("interior_gris",), depth=4.0, lit=.25, lamp="difusor_frio"),
}

STYLE = dict(
    frame="acero_grafito",        # carpintería
    glass="vidrio_fachada",
    frame_y=.09,                  # distancia de la cara exterior del muro a la cara exterior del marco
    leaves=None,                  # 1, 2 (None: 2 si el vano mide más de 1,0 m)
    sliding=True,                 # dos hojas corredizas (si no, de abrir)
    transom=None,                 # altura de la banderola (None: automática en vanos de más de 2,0 m)
    sill_mat="granito",           # alféizar exterior (None: sin alféizar, por ejemplo en vidrieras)
    sill_ext=.05,                 # cuánto sobresale el alféizar a cada lado del vano
    stool="granito",              # antepecho interior
    lintel=None,                  # dintel visto (material) sobre el vano
    surround=None,                # moldura perimetral (material), estilo clásico
    shutter=0.0,                  # probabilidad de persiana de enrollar
    shutter_mat="plastico_blanco",
    grille=False,                 # reja de herrería en el vano
    postigos=None,                # postigos de librillo abiertos (material)
    interior="oficina",
    reveal_in="interior_blanco",  # mocheta interior (detrás del marco)
)


def side_matrix(side, W, D, center=(0.0, 0.0)):
    angle, (ox, oy) = {"front": (0.0, (0, -D / 2)), "back": (math.pi, (0, D / 2)),
                       "left": (-math.pi / 2, (-W / 2, 0)), "right": (math.pi / 2, (W / 2, 0))}[side]
    return Matrix.Translation((center[0] + ox, center[1] + oy, 0)) @ Matrix.Rotation(angle, 4, "Z")


# --------------------------------------------------------------------------- acumulador de mallas

class Geo:
    """Acumula caras por (grupo, material) y crea pocos objetos al final: uno por grupo y material texturado."""

    def __init__(self):
        self.buckets = {}

    def _bucket(self, group, slug):
        key = (group, slug if slug in pbr.LIBRARY else "")
        return self.buckets.setdefault(key, ([], [], [], []))

    def poly(self, group, slug, T, pts):
        verts, faces, slugs, uvs = self._bucket(group, slug)
        base = len(verts)
        verts.extend((T @ Vector(p)).to_tuple() for p in pts)
        faces.append(list(range(base, base + len(pts))))
        slugs.append(slug)
        uvs.append(None)

    def decal(self, group, slug, T, u0, u1, z0, z1, y, cell, flip=False):
        """Calco del atlas suciedad_fachada (4 × 2 celdas) en el plano y, mirando a −Y, con UV propia."""
        if u1 - u0 < .05 or z1 - z0 < .05:
            return
        col, row = cell % 4, (1 if cell < 4 else 0)
        a, b = col / 4 + .002, (col + 1) / 4 - .002
        if flip:
            a, b = b, a
        v0, v1 = row / 2 + .002, (row + 1) / 2 - .002
        self.poly(group, slug, T, [(u0, y, z0), (u1, y, z0), (u1, y, z1), (u0, y, z1)])
        self._bucket(group, slug)[3][-1] = [(a, v0), (b, v0), (b, v1), (a, v1)]

    def rect_y(self, group, slug, T, y, u0, u1, z0, z1, toward=-1):
        """Rectángulo en el plano y; toward = −1 mira hacia afuera (−Y), +1 hacia adentro."""
        if u1 - u0 < 1e-5 or z1 - z0 < 1e-5:
            return
        pts = [(u0, y, z0), (u1, y, z0), (u1, y, z1), (u0, y, z1)]
        self.poly(group, slug, T, pts if toward < 0 else pts[::-1])

    def rect_u(self, group, slug, T, u, y0, y1, z0, z1, toward=1):
        if y1 - y0 < 1e-5 or z1 - z0 < 1e-5:
            return
        pts = [(u, y0, z0), (u, y1, z0), (u, y1, z1), (u, y0, z1)]
        self.poly(group, slug, T, pts if toward > 0 else pts[::-1])

    def rect_z(self, group, slug, T, z, u0, u1, y0, y1, toward=1):
        if u1 - u0 < 1e-5 or y1 - y0 < 1e-5:
            return
        pts = [(u0, y0, z), (u1, y0, z), (u1, y1, z), (u0, y1, z)]
        self.poly(group, slug, T, pts if toward > 0 else pts[::-1])

    def box(self, group, slug, T, lo, hi, rot=None):
        """Caja entre las esquinas lo y hi (marco local). rot: matriz 3 × 3 alrededor del centro."""
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        pts = [Vector(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                   (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
        if rot is not None:
            c = (Vector(lo) + Vector(hi)) / 2
            pts = [c + rot @ (p - c) for p in pts]
        verts, faces, slugs, uvs = self._bucket(group, slug)
        base = len(verts)
        verts.extend((T @ p).to_tuple() for p in pts)
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            faces.append([base + i for i in f])
            slugs.append(slug)
            uvs.append(None)

    def ring(self, group, slug, T, u0, u1, z0, z1, width, y0, y1, bottom=None):
        """Marco rectangular de cuatro barras (perfil de carpintería)."""
        b = width if bottom is None else bottom
        self.box(group, slug, T, (u0, y0, z0), (u1, y1, z0 + b))
        self.box(group, slug, T, (u0, y0, z1 - width), (u1, y1, z1))
        self.box(group, slug, T, (u0, y0, z0 + b), (u0 + width, y1, z1 - width))
        self.box(group, slug, T, (u1 - width, y0, z0 + b), (u1, y1, z1 - width))

    def prism_u(self, group, slug, T, u0, u1, profile):
        """Perfil (y, z) cerrado extruido a lo largo de u."""
        area = sum(profile[i][0] * profile[(i + 1) % len(profile)][1] - profile[(i + 1) % len(profile)][0] * profile[i][1]
                   for i in range(len(profile)))
        prof = profile if area > 0 else profile[::-1]
        n = len(prof)
        self.poly(group, slug, T, [(u1, y, z) for y, z in prof])
        self.poly(group, slug, T, [(u0, y, z) for y, z in reversed(prof)])
        for i in range(n):
            (ya, za), (yb, zb) = prof[i], prof[(i + 1) % n]
            self.poly(group, slug, T, [(u0, ya, za), (u0, yb, zb), (u1, yb, zb), (u1, ya, za)])

    def sheet(self, group, slug, T, rows):
        """Lámina de filas de puntos (cada fila de izquierda a derecha, filas de abajo hacia arriba); mira a −Y."""
        for r in range(len(rows) - 1):
            a, b = rows[r], rows[r + 1]
            for i in range(len(a) - 1):
                self.poly(group, slug, T, [a[i], a[i + 1], b[i + 1], b[i]])

    def build(self):
        objs = []
        for (group, _), (verts, faces, slugs, uvs) in sorted(self.buckets.items(), key=lambda kv: kv[0]):
            if not faces:
                continue
            mesh = bpy.data.meshes.new(group)
            mesh.from_pydata(verts, [], faces)
            mats = sorted(set(slugs))
            for s in mats:
                mesh.materials.append(pbr.get(s))
            index = {s: i for i, s in enumerate(mats)}
            for polygon, s in zip(mesh.polygons, slugs):
                polygon.material_index = index[s]
            if group in WELD:
                bm = bmesh.new()
                bm.from_mesh(mesh)
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
                bm.to_mesh(mesh)
                bm.free()
            if any(uvs):
                layer = mesh.uv_layers.new(name="UVMap")
                for polygon, uv in zip(mesh.polygons, uvs):
                    for k, li in enumerate(polygon.loop_indices):
                        layer.data[li].uv = uv[k] if uv else (0.0, 0.0)
            mesh.validate()
            mesh.update()
            obj = bpy.data.objects.new(group, mesh)
            if any(uvs):
                obj["keep_uv"] = True
                obj["lod_drop"] = 2  # calcos: de cerca y a media distancia
            bpy.context.scene.collection.objects.link(obj)
            width = GROUP_BEVEL.get(group)
            if width:
                mod = obj.modifiers.new("Bisel", "BEVEL")
                mod.width, mod.segments, mod.limit_method = width, 1, "ANGLE"
                mod.harden_normals = False
                obj["lod_flat"] = True
                if group in LOD_DROP:
                    obj["lod_drop"] = 2
            else:
                obj["lod_keep"] = True  # mallas planas con huecos: el decimado las rompería
            objs.append(obj)
        self.buckets.clear()
        return objs


# --------------------------------------------------------------------------- envolvente

def _overlap(a0, a1, b0, b1, eps=1e-4):
    return a0 < b1 - eps and b0 < a1 - eps


class Shell:
    """Volumen prismático W × D × H con fachadas de vanos reales. Se arma con build() al final."""

    def __init__(self, geo, W, D, H, mat, z0=0.0, center=(0.0, 0.0), wall=.28, seed=0, roof="same", hollow=False, weathering=1.0):
        self.g, self.W, self.D, self.H, self.mat, self.z0 = geo, W, D, H, mat, z0
        self.center, self.t, self.hollow = center, wall, hollow
        self.roof = mat if roof == "same" else roof
        self.rng = random.Random(seed)
        self.openings = []
        self.bands = []
        self.belts = []
        self.rooms = []
        self.weathering = weathering

    def T(self, side):
        return side_matrix(side, self.W, self.D, self.center)

    def length(self, side):
        return self.W if side in ("front", "back") else self.D

    # ---- alta de vanos --------------------------------------------------------------------------

    def _add(self, side, u0, u1, za, zb, kind, style, room=None, **extra):
        st = dict(STYLE)
        st.update(style)
        L = self.length(side)
        u0, u1 = max(u0, -L / 2 + .05), min(u1, L / 2 - .05)
        za, zb = max(za, self.z0), min(zb, self.z0 + self.H - .05)
        for o in self.openings:
            if o["side"] == side and _overlap(u0, u1, o["u0"], o["u1"], -.02) and _overlap(za, zb, o["za"], o["zb"], -.02):
                return None  # dos vanos superpuestos: se descarta el segundo
        o = dict(side=side, u0=u0, u1=u1, za=za, zb=zb, kind=kind, style=st, room=room, **extra)
        self.openings.append(o)
        return o

    def window(self, side, u, zf, w, h, sill=.9, fh=3.0, **style):
        za = zf + sill
        return self._add(side, u - w / 2, u + w / 2, za, za + h, "window", style,
                         room=dict(zf=zf, zc=max(zf + fh - .3, za + h + .05), interior=style.get("interior", STYLE["interior"])))

    def balcony_door(self, side, u, zf, w, h=2.2, fh=3.0, **style):
        style = dict(dict(sill_mat=None, stool=None), **style)
        return self._add(side, u - w / 2, u + w / 2, zf + .02, zf + .02 + h, "balcony", style,
                         room=dict(zf=zf, zc=max(zf + fh - .3, zf + h + .1), interior=style.get("interior", "vivienda")))

    def storefront(self, side, u, w, h, zf=None, fh=None, door=None, bay=1.6, door_h=2.3, **style):
        """Vidriera de piso a dintel. door = (u_centro, ancho) de la puerta vidriada incluida."""
        zf = self.z0 if zf is None else zf
        fh = fh or h + .6
        style = dict(dict(sill_mat=None, stool=None, frame_y=.10, interior="local"), **style)
        return self._add(side, u - w / 2, u + w / 2, zf, zf + h, "storefront", style,
                         room=dict(zf=zf, zc=max(zf + fh - .3, zf + h + .1), interior=style["interior"]),
                         door=door, bay=bay, door_h=door_h)

    def door(self, side, u, w, h, zf=None, leaf="madera", fh=None, **style):
        """Puerta de acceso empotrada: leaf = "madera" (ciega con tableros) o "vidrio"."""
        zf = self.z0 if zf is None else zf
        style = dict(dict(sill_mat=None, stool=None, frame_y=.10, interior="hall", frame="nogal" if leaf == "madera" else "acero_grafito"), **style)
        return self._add(side, u - w / 2, u + w / 2, zf, zf + h, "door", style,
                         room=dict(zf=zf, zc=max(zf + (fh or h + .8) - .3, zf + h + .1), interior=style["interior"]), leaf=leaf)

    def garage(self, side, u, w, h, zf=None, open_=False, fh=None, **style):
        """Portón seccional empotrado; open_ lo deja levantado y muestra el local (taller, cuartel)."""
        zf = self.z0 if zf is None else zf
        style = dict(dict(sill_mat=None, stool=None, frame_y=.12, frame="acero_galvanizado", interior="deposito"), **style)
        room = dict(zf=zf, zc=max(zf + (fh or h + .8) - .3, zf + h + .1), interior=style["interior"]) if open_ else None
        return self._add(side, u - w / 2, u + w / 2, zf, zf + h, "garage", style, room=room, open_=open_)

    def curtain(self, side, u, w, za, zb, floors, fh, bay=1.5, spandrel="vidrio_negro", **style):
        """Muro cortina (sistema de parantes) con antepechos opacos en cada losa y un ambiente por piso."""
        style = dict(dict(sill_mat=None, stool=None, frame_y=.0, glass="vidrio_control_solar", frame="acero_cepillado"), **style)
        return self._add(side, u - w / 2, u + w / 2, za, zb, "curtain", style, floors=list(floors), fh=fh, bay=bay, spandrel=spandrel)

    def louvre(self, side, u, w, za, zb, bay=1.2, panel="policarbonato", **style):
        """Banda de paneles traslúcidos o celosía (sin ambiente detrás)."""
        style = dict(dict(sill_mat="chapa_prepintada", stool=None, frame_y=.08, frame="acero_grafito"), **style)
        return self._add(side, u - w / 2, u + w / 2, za, zb, "louvre", style, bay=bay, panel=panel)

    def grid(self, sides, floors, fh, spacing, w, h, sill=.9, skip=None, margin=.8, **style):
        """Ventanas repetidas por piso en cada lado (equivale al antiguo _facade_windows)."""
        for side in sides:
            L = self.length(side)
            n = max(1, int((L - margin) // spacing))
            u0 = -(n - 1) * spacing / 2
            for f, zf in enumerate(floors):
                for i in range(n):
                    if skip and skip(side, f, i, n):
                        continue
                    self.window(side, u0 + i * spacing, zf, w, h, sill=sill, fh=fh, **style)

    def band(self, z0, z1, slug):
        """Cambio de material del muro entre dos alturas (basamento, remate)."""
        self.bands.append((z0, z1, slug))

    def belt(self, z, h, proud, slug, sides=SIDES):
        """Moldura o losa vista corrida a una altura; se interrumpe en los vanos."""
        self.belts.append((z, h, proud, slug, sides))

    def pilasters(self, spacing, width, proud, slug, sides=SIDES):
        """Pilastras o juntas verticales que modulan los paños ciegos; se omiten donde hay vanos."""
        self.pils = getattr(self, "pils", []) + [(spacing, width, proud, slug, sides)]

    # ---- armado -------------------------------------------------------------------------------

    def build(self):
        g = self.g
        for side in SIDES:
            self._wall(side)
        if self.roof and not self.hollow:
            cx, cy = self.center
            g.rect_z("Muro", self.roof, Matrix.Identity(4), self.z0 + self.H,
                     cx - self.W / 2, cx + self.W / 2, cy - self.D / 2, cy + self.D / 2)
        self._belts()
        self._solve_rooms()
        for o in self.openings:
            T = self.T(o["side"])
            rng = random.Random(zlib.crc32(f'{o["side"]}|{o["u0"]:.2f}|{o["za"]:.2f}'.encode()) ^ self.rng.randint(0, 1 << 16))
            getattr(self, "_insert_" + o["kind"])(T, o, rng)
            if o.get("box"):
                self._furnish(T, o, rng)
        if self.weathering:
            self._grime()

    # ---- desgaste: calcos de suciedad -----------------------------------------------------------

    def _proud(self, side, z0, z1):
        """Saliente máximo de molduras en esa franja: el calco va delante de ellas."""
        best = 0.0
        for z, h, proud, slug, sides in self.belts:
            if side in sides and _overlap(z0, z1, z, z + h):
                best = max(best, proud)
        return best

    def _blocked(self, side, u0, u1, z0, z1, pad=.02):
        return any(o["side"] == side and _overlap(u0, u1, o["u0"] - pad, o["u1"] + pad) and _overlap(z0, z1, o["za"] - pad, o["zb"] + pad)
                   for o in self.openings)

    def _runs(self, side, z0, z1, length=(2.5, 4.5)):
        """Tramos libres del lado entre z0 y z1, cortados por los vanos y subdivididos en largos al azar."""
        L = self.length(side)
        cuts = sorted((o["u0"], o["u1"]) for o in self.openings if o["side"] == side and _overlap(z0, z1, o["za"] - .02, o["zb"] + .02))
        free, start = [], -L / 2
        for a, b in cuts + [(L / 2, L / 2)]:
            if a - start > .3:
                free.append((start, a))
            start = max(start, b)
        runs = []
        for a, b in free:
            u = a
            while b - u > .3:
                w = min(b - u, self.rng.uniform(*length))
                if b - (u + w) < .6:
                    w = b - u
                runs.append((u, u + w))
                u += w
        return runs

    def _grime(self):
        """Chorreaduras bajo alféizares, salpicado en la base, manchas bajo el remate y hollín (criterio V3)."""
        g, rng, k = self.g, self.rng, self.weathering
        top = self.z0 + self.H
        for side in SIDES:
            T = self.T(side)
            ops = [o for o in self.openings if o["side"] == side]
            # Chorreaduras bajo cada alféizar: hasta el vano, el dintel o la moldura de abajo.
            for o in ops:
                if o["kind"] not in ("window", "louvre") or o["za"] - self.z0 < .5:
                    continue
                st = o["style"]
                ztop = o["za"] - (.15 if st["surround"] else .065)
                floor_z = self.z0 + .05
                for p in ops:
                    if p is not o and p["zb"] <= o["za"] and _overlap(o["u0"] - .1, o["u1"] + .1, p["u0"], p["u1"]):
                        floor_z = max(floor_z, p["zb"] + (.35 if p["style"]["lintel"] or p["style"]["surround"] else .08))
                for z, h, proud, slug, sides in self.belts:
                    if side in sides and z + h <= ztop and proud >= .05:
                        floor_z = max(floor_z, z + h)
                length = min(ztop - floor_z, rng.uniform(.6, 1.9) * k)
                if length < .25 or rng.random() > .85:
                    continue
                y = -self._proud(side, ztop - length, ztop) - .006
                ext = rng.uniform(.0, .12)
                g.decal("Suciedad", "suciedad_fachada", T, o["u0"] - ext, o["u1"] + ext, ztop - length, ztop, y, rng.randrange(4), rng.random() < .5)
            # Salpicado de lluvia y humedad en la base.
            h = rng.uniform(.55, .95)
            for a, b in self._runs(side, self.z0, self.z0 + h):
                hh = h * rng.uniform(.75, 1.15)
                cell = 7 if (side == "back" and rng.random() < .5) or rng.random() < .15 else 4
                y = -self._proud(side, self.z0, self.z0 + hh) - .006
                g.decal("Suciedad", "suciedad_fachada", T, a, b, self.z0, self.z0 + hh, y, cell, rng.random() < .5)
            # Chorreaduras bajo la albardilla o la cornisa.
            h = rng.uniform(.7, 1.5) * k
            for a, b in self._runs(side, top - h, top):
                hh = min(h * rng.uniform(.6, 1.2), self.H - .3)
                y = -self._proud(side, top - hh, top) - .006
                g.decal("Suciedad", "suciedad_fachada", T, a, b, top - hh, top - .01, y, 5, rng.random() < .5)
            # Hollín y manchas en los paños ciegos grandes.
            L = self.length(side)
            for _ in range(int(L * self.H / 60 * k)):
                w, hh = rng.uniform(1.0, 2.2), rng.uniform(1.6, 3.2)
                if L < 2 * w + .2 or self.H < hh + 1.5:
                    continue
                u, z = rng.uniform(-L / 2 + w, L / 2 - w), rng.uniform(self.z0 + .8, top - hh - .5)
                if self._blocked(side, u - w / 2, u + w / 2, z, z + hh, .15):
                    continue
                y = -self._proud(side, z, z + hh) - .006
                g.decal("Suciedad", "suciedad_fachada", T, u - w / 2, u + w / 2, z, z + hh, y, 6, rng.random() < .5)

    def _cell_slug(self, za, zb):
        zc = (za + zb) / 2
        for b0, b1, slug in self.bands:
            if b0 <= zc <= b1:
                return slug
        return self.mat

    def _wall(self, side):
        g, T, t = self.g, self.T(side), self.t
        L = self.length(side)
        ops = [o for o in self.openings if o["side"] == side]
        us = sorted({-L / 2, L / 2, *[o["u0"] for o in ops], *[o["u1"] for o in ops]})
        zs = {self.z0, self.z0 + self.H, *[o["za"] for o in ops], *[o["zb"] for o in ops]}
        zs |= {z for b in self.bands for z in b[:2] if self.z0 < z < self.z0 + self.H}
        zs = sorted(zs)
        layers = [(0.0, -1)] + ([(t, 1)] if self.hollow else [])
        for y, toward in layers:
            ui = [u for u in us if (-L / 2 + t - 1e-6 <= u <= L / 2 - t + 1e-6)] if y else us
            if y:
                ui = sorted({-L / 2 + t, L / 2 - t, *ui})
            for i in range(len(ui) - 1):
                for j in range(len(zs) - 1):
                    uc, zc = (ui[i] + ui[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
                    if any(o["u0"] < uc < o["u1"] and o["za"] < zc < o["zb"] for o in ops):
                        continue
                    g.rect_y("Muro", self._cell_slug(zs[j], zs[j + 1]), T, y, ui[i], ui[i + 1], zs[j], zs[j + 1], toward)
        if self.hollow:
            g.rect_z("Muro", self.mat, T, self.z0 + self.H, -L / 2, L / 2, 0, t)
        for o in ops:
            self._reveal(T, o)

    def _reveal(self, T, o):
        """Mochetas: material de fachada hasta el marco, revoque interior detrás."""
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        split = min(self.t, st["frame_y"] + .07) if not self.hollow else self.t
        outer = self._cell_slug(za, zb)
        for y0, y1, slug in ((0.0, split, outer), (split, self.t, st["reveal_in"] or outer)):
            if y1 - y0 < 1e-4:
                continue
            g.rect_u("Muro", slug, T, u0, y0, y1, za, zb, 1)
            g.rect_u("Muro", slug, T, u1, y0, y1, za, zb, -1)
            g.rect_z("Muro", slug, T, zb, u0, u1, y0, y1, -1)
            if za > self.z0 + 1e-4:
                g.rect_z("Muro", slug, T, za, u0, u1, y0, y1, 1)

    def _belts(self):
        g = self.g
        for spacing, width, proud, slug, sides in getattr(self, "pils", []):
            for side in sides:
                T, L = self.T(side), self.length(side)
                n = max(1, int(L / spacing))
                for k in range(n + 1):
                    u = -L / 2 + width / 2 + k * (L - width) / n
                    if any(_overlap(u - width / 2 - .15, u + width / 2 + .15, o["u0"], o["u1"]) for o in self.openings if o["side"] == side):
                        continue
                    g.box("Moldura", slug, T, (u - width / 2, -proud, self.z0), (u + width / 2, .02, self.z0 + self.H))
        for z, h, proud, slug, sides in self.belts:
            for side in sides:
                T, L = self.T(side), self.length(side)
                ext = proud if side in ("front", "back") else 0.0
                cuts = sorted((o["u0"], o["u1"]) for o in self.openings
                              if o["side"] == side and _overlap(z, z + h, o["za"] - .02, o["zb"] + .02))
                start = -L / 2 - ext
                for a, b in cuts + [(L / 2 + ext, L / 2 + ext)]:
                    if a - start > .05:
                        g.box("Moldura", slug, T, (start, -proud, z), (a, .02, z + h))
                    start = max(start, b)

    # ---- ambientes interiores -----------------------------------------------------------------

    def _solve_rooms(self):
        """Ambiente por vano, sin superposiciones: ancho hasta la mitad del muro entre vanos, profundidad limitada."""
        t = self.t
        withroom = [o for o in self.openings if o.get("room") or o["kind"] == "curtain"]
        for o in withroom:
            if o["kind"] == "curtain":
                o["rooms"] = []
            L = self.length(o["side"])
            r = o.get("room")
            zf, zc = (r["zf"], r["zc"]) if r else (o["za"], o["zb"])
            left, right = -L / 2 + t + .02, L / 2 - t - .02
            for p in withroom:
                if p is o or p["side"] != o["side"]:
                    continue
                pz = (p["room"]["zf"], p["room"]["zc"]) if p.get("room") else (p["za"], p["zb"])
                if not _overlap(zf, zc, *pz):
                    continue
                if p["u1"] <= o["u0"] + 1e-6:
                    left = max(left, (p["u1"] + o["u0"]) / 2 + .003)
                elif p["u0"] >= o["u1"] - 1e-6:
                    right = min(right, (p["u0"] + o["u1"]) / 2 - .003)
            o["lat"] = (max(min(left, o["u0"]), o["u0"] - 1.2), min(max(right, o["u1"]), o["u1"] + 1.2))
        order = sorted(withroom, key=lambda o: -(o["u1"] - o["u0"]) * (o["zb"] - o["za"]))
        for o in order:
            if o["kind"] == "curtain":
                zfl = sorted(o["floors"])
                for k, zf in enumerate(zfl):
                    zc = min(zf + o["fh"] - .3, o["zb"])
                    if zc - zf < 1.0:
                        continue
                    box = self._fit(o, o["u0"] + .006, o["u1"] - .006, .03, zf + .005, zc, INTERIORS[o["style"]["interior"]]["depth"], .8)
                    o["rooms"].append(box)
                continue
            r = o["room"]
            ru0, ru1 = o["lat"]
            o["box"] = self._fit(o, ru0, ru1, self.t, r["zf"] + .003, r["zc"], INTERIORS[r["interior"]]["depth"],
                                 .6 if o["kind"] in ("storefront", "door") else .4)

    def _fit(self, o, ru0, ru1, y0, zf, zc, depth, minimum):
        """Ajusta la profundidad para no invadir ambientes ya ubicados; devuelve el ambiente en el marco local."""
        side, T = o["side"], self.T(o["side"])
        across = (self.D if side in ("front", "back") else self.W) - 2 * self.t - .1
        depth = min(depth, across / 2)
        axis, sign = {"front": (1, 1), "back": (1, -1), "left": (0, 1), "right": (0, -1)}[side]
        s0 = (T @ Vector((0, y0, 0)))[axis]
        lo, hi = self._aabb(T, ru0, ru1, y0, y0 + 1.0, zf, zc)
        other = 1 - axis
        for blo, bhi in self.rooms:
            if not (_overlap(lo[other], hi[other], blo[other], bhi[other]) and _overlap(zf, zc, blo[2], bhi[2])):
                continue
            near, far = (blo[axis], bhi[axis]) if sign > 0 else (-bhi[axis], -blo[axis])
            s = s0 * sign
            if near >= s - 1e-6:
                depth = min(depth, near - s - .01)
            elif far > s:
                depth = minimum
        depth = max(depth, minimum)
        box = (ru0, ru1, y0, y0 + depth, zf, zc)
        self.rooms.append(self._aabb(T, ru0, ru1, y0, y0 + depth, zf, zc))
        return box

    @staticmethod
    def _aabb(T, u0, u1, y0, y1, z0, z1):
        pts = [T @ Vector((u, y, z)) for u in (u0, u1) for y in (y0, y1) for z in (z0, z1)]
        return (tuple(min(p[i] for p in pts) for i in range(3)), tuple(max(p[i] for p in pts) for i in range(3)))

    def _room_shell(self, T, box, kind, rng, front=None):
        """Piso, cielorraso y paredes que miran hacia la ventana."""
        g = self.g
        u0, u1, y0, y1, zf, zc = box
        spec = INTERIORS[kind]
        wall = rng.choice(spec["walls"])
        g.rect_z("Interior", spec["floor"], T, zf, u0, u1, y0, y1, 1)
        g.rect_z("Interior", "cielorraso", T, zc, u0, u1, y0, y1, -1)
        g.rect_y("Interior", wall, T, y1, u0, u1, zf, zc, -1)
        g.rect_u("Interior", wall, T, u0, y0, y1, zf, zc, 1)
        g.rect_u("Interior", wall, T, u1, y0, y1, zf, zc, -1)
        g.box("Interior", "interior_zocalo", T, (u0, y1 - .012, zf), (u1, y1, zf + .08))
        lit = rng.random() < spec["lit"]
        lamp = spec["lamp"] if lit else "cielorraso_luminaria"
        return wall, lamp

    def _furnish(self, T, o, rng):
        kind = o["room"]["interior"]
        box = o["box"]
        wall, lamp = self._room_shell(T, box, kind, rng)
        furnish(self.g, T, kind, box, (o["u0"], o["u1"], o["za"], o["zb"]), lamp, rng, o["kind"])

    # ---- inserciones ------------------------------------------------------------------------

    def _sill(self, T, o):
        st = o["style"]
        if not st["sill_mat"]:
            return
        u0, u1, za = o["u0"], o["u1"], o["za"]
        f, e = st["frame_y"], st["sill_ext"]
        if st["sill_mat"] == "chapa_prepintada":
            prof = [(-.035, za - .03), (f + .01, za - .03), (f + .01, za + .004), (-.035, za - .008)]
            self.g.prism_u("Alféizar", "chapa_prepintada", T, u0 - .01, u1 + .01, prof)
            return
        prof = [(-.05, za - .055), (f + .015, za - .055), (f + .015, za + .006), (-.05, za - .012)]
        self.g.prism_u("Alféizar", st["sill_mat"], T, u0 - e, u1 + e, prof)
        # Gotero: ranura bajo la nariz del alféizar.
        self.g.box("Alféizar", st["sill_mat"], T, (u0 - e + .02, -.045, za - .062), (u1 + e - .02, -.03, za - .055))

    def _dressing(self, T, o, rng):
        """Dintel, moldura perimetral, postigos y persiana."""
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        if st["lintel"]:
            g.box("Dintel", st["lintel"], T, (u0 - .14, -.012, zb), (u1 + .14, .03, zb + .19))
        if st["surround"]:
            m, s = .14, st["surround"]
            g.ring("Moldura", s, T, u0 - m, u1 + m, za - (m if o["kind"] == "window" else 0), zb + m, m, -.04, .02,
                   bottom=m if o["kind"] == "window" else m)
            g.box("Moldura", s, T, (u0 - m - .08, -.10, zb + m), (u1 + m + .08, .02, zb + m + .07))
            g.box("Moldura", s, T, (u0 - m - .04, -.07, zb + m + .07), (u1 + m + .04, .02, zb + m + .16))
        if st["postigos"]:
            w = (u1 - u0) / 2
            for a, b in ((u0 - w - .02, u0 - .02), (u1 + .02, u1 + w + .02)):
                g.ring("Carpintería", st["postigos"], T, a, b, za, zb, .06, -.05, -.015)
                n = int((zb - za - .12) / .07)
                for k in range(n):
                    z = za + .06 + (k + .5) * (zb - za - .12) / n
                    g.box("Carpintería", st["postigos"], T, (a + .06, -.045, z - .028), (b - .06, -.02, z + .028), rot=Matrix.Rotation(.6, 3, "X"))
                for zz in (za + .25, zb - .25):
                    g.box("Herrajes", "herreria_negra", T, (a - .01 if a < u0 else b - .14, -.055, zz - .015), (a + .14 if a < u0 else b + .01, -.04, zz + .015))
        if rng.random() < st["shutter"] and st["frame_y"] >= .07:
            self._shutter(T, o, rng)
        if st["grille"]:
            f = st["frame_y"]
            n = max(2, int((u1 - u0) / .13))
            for k in range(1, n):
                u = u0 + k * (u1 - u0) / n
                g.box("Reja", "herreria_negra", T, (u - .008, f - .05, za), (u + .008, f - .034, zb))
            for z in (za + .12, zb - .12, (za + zb) / 2):
                g.box("Reja", "herreria_negra", T, (u0, f - .058, z - .02), (u1, f - .052, z + .02))

    def _shutter(self, T, o, rng):
        """Persiana de enrollar de PVC: guías en las mochetas y tablillas bajadas a una altura al azar."""
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        f, mat = st["frame_y"], st["shutter_mat"]
        y = f - .035
        for a, b in ((u0, u0 + .028), (u1 - .028, u1)):
            g.box("Carpintería", mat, T, (a, y - .022, za), (b, y + .022, zb))
        frac = rng.choice((0.0, 0.0, .1, .2, .25, .35, .5, .6, .8, 1.0))  # casi todas a medio subir, pocas cerradas
        if frac <= 0:
            return
        bottom = zb - frac * (zb - za)
        pitch = .042
        rows, z = [], zb
        while z > bottom + 1e-6:
            rows.append(z)
            z -= pitch
        rows.append(bottom)
        pts = []
        for k, z in enumerate(reversed(rows)):
            dy = 0.0 if k % 2 == 0 else -.008
            pts.append([(u0 + .012, y + dy, z), (u1 - .012, y + dy, z)])
        g.sheet("Persiana", mat, T, pts)
        g.box("Carpintería", "acero_grafito", T, (u0 + .014, y - .016, bottom - .03), (u1 - .014, y + .012, bottom))

    def _sash(self, T, u0, u1, z0, z1, y0, y1, st, width=.045, handle=None):
        g = self.g
        g.ring("Carpintería", st["frame"], T, u0, u1, z0, z1, width, y0, y1)
        ym = (y0 + y1) / 2
        g.box("Vidrio", st["glass"], T, (u0 + width - .012, ym - .003, z0 + width - .012), (u1 - width + .012, ym + .003, z1 - width + .012))
        if handle is not None:
            hz = z0 + min(1.05, (z1 - z0) * .5)
            g.box("Herrajes", "acero_cepillado", T, (handle - .012, y0 - .022, hz - .07), (handle + .012, y0, hz + .07))

    def _insert_window(self, T, o, rng):
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        f, fw, fd = st["frame_y"], .055, .07
        w, h = u1 - u0, zb - za
        self._sill(T, o)
        self._dressing(T, o, rng)
        g.ring("Carpintería", st["frame"], T, u0, u1, za, zb, fw, f, f + fd)
        top = zb - fw
        transom = st["transom"] if st["transom"] is not None else (min(.55, h * .26) if h > 2.0 else 0)
        if transom:
            top = zb - transom - .03
            g.box("Carpintería", st["frame"], T, (u0 + fw, f, top), (u1 - fw, f + fd, top + .06))
            g.box("Vidrio", st["glass"], T, (u0 + fw, f + .032, top + .06), (u1 - fw, f + .038, zb - fw))
        bottom = za + fw
        leaves = st["leaves"] or (2 if w > 1.0 else 1)
        a, b = u0 + fw - .008, u1 - fw + .008
        if leaves == 2 and st["sliding"]:
            mid, ov = (a + b) / 2, .03
            self._sash(T, a, mid + ov, bottom - .008, top + .008, f + .006, f + .032, st, handle=mid + ov - .025)
            self._sash(T, mid - ov, b, bottom - .008, top + .008, f + .037, f + .063, st)
        elif leaves == 2:
            mid = (a + b) / 2
            self._sash(T, a, mid, bottom - .008, top + .008, f + .012, f + .058, st, handle=mid - .03)
            self._sash(T, mid, b, bottom - .008, top + .008, f + .012, f + .058, st)
        else:
            self._sash(T, a, b, bottom - .008, top + .008, f + .012, f + .058, st, handle=b - .04)
        if st["stool"]:
            g.box("Alféizar", st["stool"], T, (u0 - .03, f + fd, za - .03), (u1 + .03, self.t + .035, za + .002))

    def _insert_balcony(self, T, o, rng):
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        f, fw, fd = st["frame_y"], .06, .08
        self._dressing(T, o, rng)
        g.ring("Carpintería", st["frame"], T, u0, u1, za, zb, fw, f, f + fd, bottom=.04)
        g.box("Alféizar", "granito", T, (u0 - .02, -.03, za - .03), (u1 + .02, f + .01, za + .005))
        mid, ov = (u0 + u1) / 2, .035
        top = zb - fw + .008
        self._sash(T, u0 + fw - .008, mid + ov, za + .03, top, f + .008, f + .036, st, width=.06, handle=mid + ov - .03)
        self._sash(T, mid - ov, u1 - fw + .008, za + .03, top, f + .042, f + .07, st, width=.06)

    def _insert_storefront(self, T, o, rng):
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        f, fw, fd = st["frame_y"], .07, .14
        door = o.get("door")
        dz = za + o["door_h"]
        # Zócalo de granito bajo la vidriera.
        g.box("Alféizar", "granito", T, (u0 - .01, -.03, za), (u1 + .01, f + .02, za + .015))
        g.box("Carpintería", st["frame"], T, (u0, f, za), (u1, f + fd, za + .12))
        g.box("Carpintería", st["frame"], T, (u0, f, zb - fw), (u1, f + fd, zb))
        posts = [u0, u1]
        if door:
            dc, dw = door
            posts += [dc - dw / 2 - .035, dc + dw / 2 + .035]
        segs = sorted(set(posts))
        cuts = []
        for a, b in zip(segs, segs[1:]):
            n = max(1, round((b - a) / o["bay"]))
            cuts += [a + k * (b - a) / n for k in range(n)]
        cuts = sorted(set(cuts + [u1]))
        transom = dz + .02 if zb - za > o["door_h"] + .45 else None
        for u in cuts:
            a = max(u0, u - fw / 2) if u not in (u0, u1) else (u0 if u == u0 else u1 - fw)
            g.box("Carpintería", st["frame"], T, (a, f, za + .12), (a + fw, f + fd, zb - fw))
        if transom:
            g.box("Carpintería", st["frame"], T, (u0, f, transom), (u1, f + fd, transom + .08))
        ym = f + fd / 2
        for a, b in zip(cuts, cuts[1:]):
            if door and a >= door[0] - door[1] / 2 - .04 and b <= door[0] + door[1] / 2 + .04:
                if transom:
                    g.box("Vidrio", st["glass"], T, (a + fw / 2, ym - .004, transom + .08), (b - fw / 2, ym + .004, zb - fw))
                continue
            g.box("Vidrio", st["glass"], T, (a + fw / 2, ym - .004, za + .12), (b - fw / 2, ym + .004, zb - fw))
        if door:
            glass_doors(g, T, door[0], door[1], za, transom or (zb - fw), f + .01, st)
        if o["style"].get("awning_box"):
            pass

    def _insert_door(self, T, o, rng):
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        f, fw = st["frame_y"], .08
        self._dressing(T, o, rng)
        g.ring("Carpintería", st["frame"], T, u0, u1, za, zb, fw, f, f + .09, bottom=.0001)
        if o["leaf"] == "vidrio":
            glass_doors(g, T, (u0 + u1) / 2, u1 - u0 - 2 * fw, za, zb - fw, f + .02, st)
            return
        n = 2 if u1 - u0 > 1.4 else 1
        lw = (u1 - u0 - 2 * fw) / n
        y = f + .03
        for k in range(n):
            a = u0 + fw + k * lw
            b = a + lw
            g.box("Carpintería", st["frame"], T, (a + .003, y + .015, za + .005), (b - .003, y + .045, zb - fw - .003))
            # Tableros en relieve: dos paños con contramarco.
            for z0, z1 in ((za + .15, za + (zb - za) * .45), (za + (zb - za) * .52, zb - fw - .15)):
                g.ring("Carpintería", st["frame"], T, a + .12, b - .12, z0, z1, .035, y - .005, y + .015)
                g.box("Carpintería", st["frame"], T, (a + .155, y + .004, z0 + .035), (b - .155, y + .015, z1 - .035))
            hx = b - .09 if k == 0 else a + .09
            g.box("Herrajes", "bronce", T, (hx - .02, y - .006, za + .95), (hx + .02, y + .015, za + 1.18))
            g.box("Herrajes", "bronce", T, (hx - .07 if k == 0 else hx - .008, y - .055, za + 1.04), (hx + .008 if k == 0 else hx + .07, y - .04, za + 1.06))
        g.box("Alféizar", "granito", T, (u0 - .08, -.35, za - .02), (u1 + .08, f + .03, za + .015))

    def _insert_garage(self, T, o, rng):
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        f = st["frame_y"]
        g.ring("Carpintería", st["frame"], T, u0, u1, za, zb, .06, f, f + .08, bottom=.0001)
        if o.get("open_"):
            g.box("Carpintería", st.get("panel", "acero_galvanizado"), T, (u0 + .06, f + .02, zb - .35), (u1 - .06, f + .5, zb - .06))
            return
        n = max(4, round((zb - za) / .55))
        ph = (zb - za - .06) / n
        mat = st.get("panel", "acero_galvanizado")
        for k in range(n):
            z0 = za + k * ph
            g.box("Carpintería", mat, T, (u0 + .06, f + .02, z0 + .006), (u1 - .06, f + .06, z0 + ph - .006))
            # Nervaduras horizontales del panel seccional.
            for r in (.33, .66):
                g.box("Carpintería", mat, T, (u0 + .08, f + .012, z0 + ph * r - .006), (u1 - .08, f + .02, z0 + ph * r + .006))
            if st.get("vision") and k == n - 2:
                m = max(2, int((u1 - u0) / 1.1))
                for i in range(m):
                    c = u0 + (i + .5) * (u1 - u0) / m
                    g.box("Vidrio", "vidrio_fachada", T, (c - .3, f + .014, z0 + ph * .25), (c + .3, f + .03, z0 + ph * .75))
        g.box("Herrajes", "acero_grafito", T, ((u0 + u1) / 2 - .2, f + .0, za + .35), ((u0 + u1) / 2 + .2, f + .02, za + .39))

    def _insert_curtain(self, T, o, rng):
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        n = max(1, round((u1 - u0) / o["bay"]))
        us = [u0 + k * (u1 - u0) / n for k in range(n + 1)]
        fl = sorted(o["floors"])
        lines = [za, zb]
        vision = []
        for k, zf in enumerate(fl):
            nxt = fl[k + 1] if k + 1 < len(fl) else zb + .6
            v0, v1 = max(za + .06, zf + .06), min(zb - .06, nxt - .62)
            if v1 - v0 > .3:
                vision.append((v0, v1))
                lines += [v0 - .03, v1 + .03]
        # Antepechos opacos (paneles de sombra) entre las franjas de visión.
        edges = sorted([za] + [v for pair in vision for v in pair] + [zb])
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a > .02:
                g.rect_y("Muro", o["spandrel"], T, .02, u0, u1, a, b, -1)
        for v0, v1 in vision:
            for a, b in zip(us, us[1:]):
                g.box("Vidrio", st["glass"], T, (a + .02, .008, v0), (b - .02, .016, v1))
        for u in us:
            g.box("Carpintería", st["frame"], T, (u - .03, -.075, za), (u + .03, .05, zb))
            g.box("Carpintería", "acero_grafito", T, (u - .025, .0, za), (u + .025, .03, zb))
        for z in sorted(set(round(v, 4) for v in lines)):
            g.box("Carpintería", st["frame"], T, (u0, -.055, z - .03), (u1, .05, z + .03))
        for box in o["rooms"]:
            lamp_rng = random.Random(rng.random())
            self._room_shell(T, box, st["interior"], lamp_rng)
            furnish(self.g, T, st["interior"], box, (u0, u1, box[4], box[5]), None, lamp_rng, "curtain")

    def _insert_louvre(self, T, o, rng):
        g, st = self.g, o["style"]
        u0, u1, za, zb = o["u0"], o["u1"], o["za"], o["zb"]
        f = st["frame_y"]
        self._sill(T, o)
        n = max(1, round((u1 - u0) / o["bay"]))
        g.ring("Carpintería", st["frame"], T, u0, u1, za, zb, .06, f, f + .1)
        for k in range(1, n):
            u = u0 + k * (u1 - u0) / n
            g.box("Carpintería", st["frame"], T, (u - .03, f, za), (u + .03, f + .1, zb))
        g.rect_y("Muro", o["panel"], T, f + .05, u0 + .06, u1 - .06, za + .06, zb - .06, -1)
        g.rect_y("Muro", "interior_gris", T, self.t, u0, u1, za, zb, -1)


# --------------------------------------------------------------------------- piezas sueltas

def glass_doors(g, T, dc, dw, za, top, y, st):
    """Puertas vidriadas de una o dos hojas con barrales verticales y umbral de granito."""
    n = 2 if dw > 1.2 else 1
    lw = dw / n
    for k in range(n):
        a = dc - dw / 2 + k * lw
        b = a + lw
        g.ring("Carpintería", st["frame"], T, a + .004, b - .004, za + .006, top - .004, .09, y, y + .05, bottom=.20)
        g.box("Vidrio", st["glass"], T, (a + .08, y + .022, za + .19), (b - .08, y + .028, top - .08))
        hx = b - .12 if (k == 0 and n == 2) or n == 1 else a + .12
        if n == 2 and k == 0:
            hx = b - .12
        elif n == 2:
            hx = a + .12
        g.box("Herrajes", "acero_cepillado", T, (hx - .016, y - .07, za + .75), (hx + .016, y - .038, za + 1.65))
        for zz in (za + .82, za + 1.58):
            g.box("Herrajes", "acero_cepillado", T, (hx - .009, y - .04, zz - .009), (hx + .009, y, zz + .009))
    g.box("Alféizar", "granito", T, (dc - dw / 2 - .1, -.35, za - .02), (dc + dw / 2 + .1, y, za + .012))


def glass_pavilion(g, cx, cy, W, D, H, faces=("front", "left", "right"), levels=(), doors=(), bay=1.5, seed=0, frame="acero_cepillado"):
    """Hall vidriado exento apoyado contra una fachada: muro cortina en tres caras, entrepisos y equipamiento."""
    rng = random.Random(seed)
    I = Matrix.Identity(4)
    st = dict(STYLE, frame=frame, glass="vidrio_fachada")
    x0, x1, y0, y1 = cx - W / 2, cx + W / 2, cy - D / 2, cy + D / 2
    g.box("Alféizar", "granito", I, (x0, y0, 0), (x1, y1, .15))
    g.box("Moldura", frame, I, (x0 - .2, y0 - .2, H - .4), (x1 + .2, y1, H))
    g.rect_z("Interior", "cielorraso", I, H - .401, x0 + .05, x1 - .05, y0 + .05, y1, -1)
    for z in levels:
        g.box("Moldura", "hormigon", I, (x0 + .3, y1 - D * .45, z - .3), (x1 - .3, y1, z))
        g.box("Vidrio", "vidrio_fachada", I, (x0 + .3, y1 - D * .45 - .02, z), (x1 - .3, y1 - D * .45, z + 1.0))
        g.box("Herrajes", "acero_cepillado", I, (x0 + .3, y1 - D * .45 - .035, z + 1.0), (x1 - .3, y1 - D * .45 + .015, z + 1.05))
        for k in range(max(1, int(W / 2.4))):
            x = x0 + (k + .5) * W / max(1, int(W / 2.4))
            g.box("Interior", "difusor", I, (x - .3, y1 - D * .3 - .3, z - .33), (x + .3, y1 - D * .3 + .3, z - .3))
    for k in range(max(1, int(W / 2.4))):
        x = x0 + (k + .5) * W / max(1, int(W / 2.4))
        for y in (y0 + D * .3, y0 + D * .7):
            g.box("Interior", "difusor", I, (x - .25, y - .25, H - .44), (x + .25, y + .25, H - .40))
    g.box("Mueble", "marmol", I, (cx - 1.4, y1 - 1.8 - (D * .45 if levels else 0) + .4, .15), (cx + 1.4, y1 - 1.2 - (D * .45 if levels else 0) + .4, 1.2))
    for x in (x0 + 1.5, x1 - 1.5):
        g.box("Mueble", "tapizado_pizarra", I, (x - .9, y0 + 1.0, .15), (x + .9, y0 + 1.5, .55))
        g.box("Mueble", "acero_cepillado", I, (x - .9, y0 + 1.0, .1), (x + .9, y0 + 1.5, .15))
    for side in faces:
        T = side_matrix(side, W, D, (cx, cy))
        L = W if side in ("front", "back") else D
        n = max(1, round(L / bay))
        us = [-L / 2 + k * L / n for k in range(n + 1)]
        zs = sorted({.15, H - .4, *[z for z in levels], *([2.6] if H > 4 else [])})
        dset = [(u, w) for (sd, u, w) in doors if sd == side]
        for u in us:
            g.box("Carpintería", frame, T, (u - .03, -.08, .15), (u + .03, .06, H - .4))
        for z in zs:
            g.box("Carpintería", frame, T, (-L / 2, -.06, z - .03), (L / 2, .05, z + .03))
        for a, b in zip(us, us[1:]):
            for za, zb in zip(zs, zs[1:]):
                if za < 1.0 and any(a < du + dw / 2 + .05 and b > du - dw / 2 - .05 for du, dw in dset):
                    continue
                g.box("Vidrio", "vidrio_fachada", T, (a + .02, .008, za + .03), (b - .02, .016, zb - .03))
        for du, dw in dset:
            a = max(u for u in us if u <= du - dw / 2 + .05)
            b = min(u for u in us if u >= du + dw / 2 - .05)
            glass_doors(g, T, (a + b) / 2, b - a - .06, .15, zs[1] - .03, .0, st)


# --------------------------------------------------------------------------- equipamiento de ambientes

def _curtains(g, T, u0, u1, y, zt, zb, mat, rng, closed=None):
    """Dos paños de cortina con pliegues, corridos hacia los lados."""
    closed = rng.uniform(.18, .42) if closed is None else closed
    w = (u1 - u0) * closed
    for a, b in ((u0, u0 + w), (u1 - w, u1)):
        n = max(4, int((b - a) / .06))
        row0, row1 = [], []
        for i in range(n + 1):
            u = a + (b - a) * i / n
            dy = .035 * math.sin(i * math.pi / 2)
            row0.append((u, y + dy, zb))
            row1.append((u, y + dy, zt))
        g.sheet("Interior", mat, T, [row0, row1])
    g.box("Interior", "acero_grafito", T, (u0 - .05, y - .02, zt), (u1 + .05, y + .02, zt + .03))


def _blind(g, T, u0, u1, y, zt, zmin, rng, mat="estor"):
    """Estor enrollable a una altura al azar."""
    drop = rng.choice((.15, .3, .5, .5, .7, .95))
    zb = zt - drop * (zt - zmin)
    g.rect_y("Interior", mat, T, y, u0, u1, zb, zt, -1)
    g.box("Interior", "acero_grafito", T, (u0, y - .012, zb - .025), (u1, y + .004, zb))
    g.box("Interior", "plastico_blanco_liso", T, (u0 - .02, y - .02, zt), (u1 + .02, y + .045, zt + .07))


def _lamp(g, T, u, y, zc, lamp, kind):
    if not lamp:
        return
    if kind in ("vivienda", "hotel", "restaurante"):
        g.box("Interior", lamp, T, (u - .18, y - .18, zc - .32), (u + .18, y + .18, zc - .12))
        g.box("Interior", "acero_grafito", T, (u - .006, y - .006, zc - .12), (u + .006, y + .006, zc))
    else:
        g.box("Interior", lamp, T, (u - .3, y - .3, zc - .03), (u + .3, y + .3, zc))


def _desk(g, T, u, y, zf, rng, top="laca_blanca"):
    g.box("Mueble", top, T, (u - .7, y - .35, zf + .72), (u + .7, y + .35, zf + .75))
    for s in (-1, 1):
        g.box("Mueble", "acero_grafito", T, (u + s * .66 - .02, y - .3, zf), (u + s * .66 + .02, y + .3, zf + .72))
    g.box("Mueble", "vidrio_negro", T, (u - .28, y + .12, zf + .86), (u + .28, y + .15, zf + 1.18))
    g.box("Mueble", "acero_grafito", T, (u - .03, y + .14, zf + .75), (u + .03, y + .17, zf + .86))
    g.box("Mueble", "plastico_negro", T, (u - .25, y - .75, zf + .45), (u + .25, y - .3, zf + .52))
    g.box("Mueble", "plastico_negro", T, (u - .24, y - .78, zf + .52), (u + .24, y - .72, zf + 1.05))


def furnish(g, T, kind, box, opening, lamp, rng, opening_kind):
    """Muebles y textiles de cada ambiente, colocados para leerse desde la calle a través del vidrio."""
    u0, u1, y0, y1, zf, zc = box
    ou0, ou1, oza, ozb = opening
    depth = y1 - y0
    um = (u0 + u1) / 2
    if opening_kind == "curtain":
        spec = INTERIORS[kind]
        n = max(1, int((u1 - u0) / 2.4))
        for k in range(n):
            u = u0 + (k + .5) * (u1 - u0) / n
            lit = rng.random() < spec["lit"]
            _lamp(g, T, u, y0 + min(depth * .5, 2.0), zc, spec["lamp"] if lit else "cielorraso_luminaria", kind)
            if kind == "oficina" and depth > 1.6 and rng.random() < .7:
                _desk(g, T, u, y0 + 1.3, zf, rng)
            elif kind == "hall" and k % 3 == 1 and depth > 2.4:
                g.box("Mueble", "marmol", T, (u - .9, y0 + 1.6, zf), (u + .9, y0 + 2.2, zf + 1.05))
        if kind in ("biblioteca", "local", "restaurante"):
            furnish(g, T, kind, box, opening, None, rng, "room")
        if kind == "oficina" and rng.random() < .5:
            _blind(g, T, u0 + .05, u1 - .05, y0 + .1, zc - .02, zf + .1, rng)
        return
    _lamp(g, T, um, y0 + min(depth * .5, 1.8), zc, lamp, kind)
    if kind in ("vivienda", "hotel"):
        if rng.random() < .85:
            _curtains(g, T, ou0 - .15, ou1 + .15, y0 + .14, min(zc - .04, ozb + .15), zf + .02, rng.choice(("lino_blanco", "lino_blanco", "lino_grafito")), rng)
        if depth > 1.6:
            pick = rng.random()
            if kind == "hotel" or pick < .3:
                g.box("Mueble", "lino_blanco", T, (um - .8, y1 - 2.0, zf + .25), (um + .8, y1, zf + .55))
                g.box("Mueble", "nogal", T, (um - .85, y1 - .08, zf), (um + .85, y1, zf + 1.1))
            elif pick < .6:
                g.box("Mueble", "tapizado_pizarra", T, (um - 1.0, y1 - .85, zf + .12), (um + 1.0, y1 - .05, zf + .45))
                g.box("Mueble", "tapizado_pizarra", T, (um - 1.0, y1 - .3, zf + .45), (um + 1.0, y1 - .05, zf + .85))
            else:
                g.box("Mueble", "nogal", T, (um - .7, y1 - .4, zf), (um + .7, y1, zf + 1.9))
                for z in (.45, .85, 1.25, 1.65):
                    g.box("Mueble", rng.choice(("carton", "lino_grafito", "tapizado_pizarra")), T, (um - .6, y1 - .36, zf + z), (um + .6, y1 - .1, zf + z + .26))
    elif kind in ("oficina", "hospital", "aula"):
        if rng.random() < .6:
            _blind(g, T, ou0 - .05, ou1 + .05, y0 + .1, ozb + .1, oza, rng)
        if depth > 1.6:
            if kind == "hospital":
                g.box("Mueble", "laca_blanca", T, (u0 + .2, y0 + .9, zf + .45), (u0 + 1.1, y0 + 2.9, zf + .65))
                g.box("Mueble", "acero_cepillado", T, (u0 + .2, y0 + 2.8, zf + .45), (u0 + 1.1, y0 + 2.85, zf + 1.0))
            elif kind == "aula":
                g.box("Mueble", "pintura_verde", T, (u1 - .03, y0 + .8, zf + .9), (u1, min(y1 - .2, y0 + 3.5), zf + 2.1))
                for k in range(2):
                    _desk(g, T, um + (k - .5) * 1.2, y0 + 1.2 + k * 1.2, zf, rng, top="roble_claro")
            else:
                _desk(g, T, um, y0 + 1.25, zf, rng)
    elif kind in ("local", "biblioteca"):
        shelf = "nogal" if kind == "biblioteca" else "laca_blanca"
        goods = ("carton", "plastico_rojo", "esmalte_azul", "plastico_blanco", "esmalte_amarillo") if kind == "local" else ("lino_grafito", "tapizado_pizarra", "esmalte_rojo", "carton", "nogal")
        n = max(1, int((u1 - u0) / 1.0))
        for k in range(n):
            a = u0 + k * (u1 - u0) / n + .04
            b = a + (u1 - u0) / n - .08
            g.box("Mueble", shelf, T, (a, y1 - .45, zf), (b, y1, zf + 2.1))
            for z in (.35, .8, 1.25, 1.7):
                g.box("Mueble", rng.choice(goods), T, (a + .03, y1 - .42, zf + z), (b - .03, y1 - .08, zf + z + rng.uniform(.22, .32)))
        if depth > 3.0:
            for k in range(max(1, int((u1 - u0) / 3.0))):
                u = u0 + (k + .5) * (u1 - u0) / max(1, int((u1 - u0) / 3.0))
                g.box("Mueble", shelf, T, (u - .9, y0 + depth * .5 - .35, zf), (u + .9, y0 + depth * .5 + .35, zf + 1.4 if kind == "local" else zf + 1.0))
        for k in range(max(1, int((u1 - u0) / 2.4))):
            u = u0 + (k + .5) * (u1 - u0) / max(1, int((u1 - u0) / 2.4))
            _lamp(g, T, u, y0 + depth * .35, zc, lamp, kind)
    elif kind == "restaurante":
        for k in range(max(1, int((u1 - u0) / 2.0))):
            u = u0 + (k + .5) * (u1 - u0) / max(1, int((u1 - u0) / 2.0))
            y = y0 + 1.3
            g.box("Mueble", "roble_dorado", T, (u - .4, y - .4, zf + .72), (u + .4, y + .4, zf + .76))
            g.box("Mueble", "acero_grafito", T, (u - .03, y - .03, zf), (u + .03, y + .03, zf + .72))
            g.box("Mueble", "lino_blanco", T, (u - .42, y - .42, zf + .755), (u + .42, y + .42, zf + .762))
            for s in (-1, 1):
                g.box("Mueble", "roble_dorado", T, (u + s * .62 - .2, y - .2, zf + .44), (u + s * .62 + .2, y + .2, zf + .48))
                g.box("Mueble", "roble_dorado", T, (u + s * .8 - .02, y - .2, zf + .48), (u + s * .8 + .02, y + .2, zf + .9))
            _lamp(g, T, u, y, zc, lamp, kind)
        g.box("Mueble", "nogal", T, (u0 + .2, y1 - .7, zf), (u1 - .2, y1 - .1, zf + 1.05))
    elif kind == "hall":
        if depth > 2.5:
            g.box("Mueble", "marmol", T, (um - 1.1, y1 - 1.6, zf), (um + 1.1, y1 - .9, zf + 1.05))
            g.box("Mueble", "nogal", T, (um - 1.5, y1 - .05, zf + .3), (um + 1.5, y1, zf + 2.4))
        for k in range(max(1, int((u1 - u0) / 2.4))):
            u = u0 + (k + .5) * (u1 - u0) / max(1, int((u1 - u0) / 2.4))
            _lamp(g, T, u, y0 + depth * .4, zc, lamp, kind)
    elif kind == "deposito":
        if depth > 1.5:
            g.box("Mueble", "carton", T, (um - .6, y1 - .8, zf), (um + .4, y1 - .1, zf + .8))
