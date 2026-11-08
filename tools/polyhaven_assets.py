"""Lote PH-1: entradas del inventario resueltas con modelos fotoescaneados CC0 de Poly Haven.

Los modelos de Poly Haven están a escala real (1 unidad = 1 m) y traen mapas fotográficos
(color difuso, normal OpenGL y "arm" = oclusión/rugosidad/metal). Acá se convierten al estándar
del proyecto (Catalogo/textures/<slug>/, mismos mapas que la biblioteca pbr.py) y se exportan con
el mismo flujo de catalog.build(): .blend, FBX con LOD0/1/2, miniatura y manifiesto.

Uso:
  python -I tools/polyhaven_assets.py descargar <evidencia.json> [id ...]
  blender -b --factory-startup --python tools/catalog.py -- --id 12 --id 23 ...   (construye vía catalog.build)
"""
import hashlib
import json
import sys
import urllib.request
from datetime import datetime
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
DOWNLOADS = ROOT / "descargas" / "polyhaven"
TEXTURES = ROOT / "Catalogo" / "textures"
HEADERS = {"User-Agent": "objetos3d-catalogo"}

# id: (modelo de Poly Haven, resolución, descripción en español[, patrones de objetos a conservar])
# Descartados tras la revisión del paso 15 (vuelven a pendiente): 049 y 055 (estética vintage, no es pava eléctrica),
# 086 (cámara tipo bala, no domo), 102 (pulsador manual en inglés, no sirena), 233 (teléfono de pared sin cabina),
# 410 (banco de interior con estante, no de parque), 461 (lámpara industrial vintage, no reflector de jardín), 195 (mata silvestre de 0,4 m, no arbusto ornamental), 090 (kit desarmado), 097 (base con rótulos en coreano), 180 (cableado de muro, no aéreo).
# Algunos archivos de Poly Haven traen variantes o kits modulares: se conserva solo la pieza pedida (fnmatch).
# 4k para módulos arquitectónicos y piezas grandes; 2k para props (prompt.md).
MAPPING = {
    11: ("ornate_mirror_01", "2k", "Espejo de pared con marco tallado y dorado envejecido."),
    12: ("modern_ceiling_lamp_01", "2k", "Lámpara colgante de techo de diseño contemporáneo."),
    18: ("rollershutter_window_01", "4k", "Persiana enrollable metálica con cajón y guías laterales.", ["rollershutter_window_01"]),
    23: ("ceiling_fan", "2k", "Ventilador de techo con aspas de madera y motor central."),
    30: ("modern_coffee_table_01", "2k", "Mesa ratona contemporánea de madera."),
    31: ("side_table_01", "2k", "Mesa lateral auxiliar."),
    32: ("wooden_bookshelf_worn", "2k", "Biblioteca de madera con uso, estantes abiertos."),
    35: ("boombox", "2k", "Equipo de audio portátil con parlantes y casetera."),
    37: ("hanging_picture_frame_01", "2k", "Cuadro decorativo colgante con marco de madera."),
    38: ("wall_clock", "2k", "Reloj de pared analógico."),
    39: ("pachira_aquatica_01", "2k", "Planta de interior (Pachira aquatica) en maceta.", ["pachira_aquatica_01_*_d"]),
    40: ("planter_pot_clay", "2k", "Maceta de barro cocido."),
    43: ("modern_wooden_cabinet", "2k", "Aparador de madera de líneas modernas."),
    44: ("painted_wooden_cabinet", "2k", "Vajillero de madera pintada."),
    59: ("wooden_cutting_board", "2k", "Tabla de cortar de madera con marcas de uso."),
    65: ("painted_wooden_nightstand", "2k", "Mesa de luz de madera pintada con cajón."),
    68: ("metal_office_desk", "2k", "Escritorio metálico de oficina con cajonera."),
    71: ("desk_lamp_arm_01", "2k", "Velador de escritorio con brazo articulado."),
    106: ("modular_airduct_rectangular_01", "4k", "Conducto de aire rectangular de chapa galvanizada, tramo recto de 1,80 m.", ["modular_airduct_rectangular_01_tripple_01"]),
    107: ("exterior_aircon_unit", "2k", "Unidad exterior de climatización con ventilador.", ["exterior_aircon_unit"]),
    108: ("power_box_01", "2k", "Tablero eléctrico metálico de muro."),
    111: ("portable_generator", "2k", "Generador de respaldo portátil a combustible."),
    115: ("modular_pipes", "4k", "Cañería montante metálica, tramo de 2 m de 10 cm de diámetro.", ["pipe_200cm_metal"]),
    138: ("metal_trash_can", "2k", "Contenedor de residuos metálico con tapa.", ["metal_trash_can", "metal_trash_can_lid", "metal_trash_can_handle_left", "metal_trash_can_handle_right"]),
    147: ("Ottoman_01", "2k", "Puf tapizado para recepción."),
    157: ("projector_screen", "2k", "Pantalla de proyección enrollable."),
    169: ("modular_chainlink_fence", "4k", "Alambrado tejido romboidal con postes, módulo doble de 1,90 m.", ["modular_chainlink_fence_double"]),
    179: ("modular_electricity_poles", "4k", "Poste de servicios de 6 m con crucetas y aisladores.", ["preset_02*"]),
    183: ("modular_electricity_poles", "4k", "Poste de 6 m con transformador de distribución, crucetas y fusibles.", ["preset_01*"]),
    182: ("utility_box_01", "2k", "Caja de empalme eléctrico exterior."),
    189: ("modular_metal_gutter", "4k", "Canaleta de techo metálica, tramo de 1,5 m.", ["modular_metal_gutter"]),
    193: ("jacaranda_tree", "4k", "Árbol de vereda (jacarandá) fotoescaneado."),
    197: ("planter_box_01", "2k", "Jardinera exterior de madera."),
    198: ("garden_hose_wall_mounted_01", "2k", "Manguera de jardín enrollada en soporte de pared."),
    199: ("garden_sprinkler_01", "2k", "Aspersor de césped."),
    205: ("outdoor_table_chair_set_01", "2k", "Mesa de jardín con sillas."),
    338: ("concrete_road_barrier", "4k", "Barrera New Jersey de hormigón premoldeado."),
    361: ("rollershutter_door", "4k", "Persiana metálica comercial de enrollar.", ["rollershutter_door"]),
    383: ("water_manhole_cover", "2k", "Tapa de alcantarilla de fundición."),
    388: ("fire_hydrant", "2k", "Hidrante callejero de fundición pintada, con tapas y cadena.", ["fire_hydrant", "fire_hydrant_cap_0?", "fire_hydrant_chain"]),
    390: ("utility_box_02", "2k", "Armario de telecomunicaciones de vereda."),
    406: ("modular_wooden_pier", "4k", "Pasarela elevada de madera sobre pilotes, cuatro tramos ensamblados.", ["modular_wooden_pier_section_0[1-4]"]),
    411: ("wooden_picnic_table", "2k", "Mesa de picnic de madera con bancos integrados."),
    437: ("rock_moss_set_01", "4k", "Rocalla de piedras con musgo."),
    438: ("dead_tree_trunk", "4k", "Tronco caído decorativo."),
    439: ("tree_stump_01", "2k", "Tocón de madera con raíces."),
    450: ("rusted_spade_01", "2k", "Pala de jardinería con uso."),
    456: ("watering_can_metal_01", "2k", "Regadera de chapa galvanizada."),
    502: ("standing_chalkboard_01", "2k", "Pizarra de menú de cafetería, de pie."),
}


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=600) as response:
        return response.read()


def gltf_path(number):
    model, res = MAPPING[number][:2]
    return DOWNLOADS / model / f"{model}_{res}.gltf"


def download(evidence, ids):
    records = []
    for number in ids:
        model, res = MAPPING[number][:2]
        files = json.loads(fetch(f"https://api.polyhaven.com/files/{model}"))
        gltf = files["gltf"][res]["gltf"]
        entries = {f"{model}_{res}.gltf": gltf, **gltf.get("include", {})}
        saved = []
        for relative, meta in entries.items():
            path = PurePosixPath(relative)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Ruta insegura en {model}: {relative}")
            target = DOWNLOADS / model / Path(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists() or (meta.get("md5") and hashlib.md5(target.read_bytes()).hexdigest() != meta["md5"]):
                target.write_bytes(fetch(meta["url"]))
            data = target.read_bytes()
            md5 = hashlib.md5(data).hexdigest()
            if meta.get("md5") and md5 != meta["md5"]:
                raise ValueError(f"MD5 distinto en {relative}")
            saved.append({"archivo": relative, "url": meta["url"], "bytes": len(data),
                          "md5_oficial_ok": md5 == meta.get("md5"), "sha256": hashlib.sha256(data).hexdigest()})
        records.append({"id": f"city-{number:03}", "modelo": model, "pagina": f"https://polyhaven.com/a/{model}",
                        "licencia": "CC0 1.0", "formato": f"glTF {res.upper()}", "archivos": saved})
        print(f"city-{number:03}", model, len(saved), "archivos", sum(s["bytes"] for s in saved), "bytes", flush=True)
    Path(evidence).parent.mkdir(parents=True, exist_ok=True)
    Path(evidence).write_text(json.dumps({"fecha": datetime.now().isoformat(timespec="seconds"), "fuente": "Poly Haven",
                                          "descargas": records}, ensure_ascii=False, indent=2), encoding="utf-8")


# --------------------------------------------------------------------------- Blender

def _image_of(node_input):
    """Nodo de imagen conectado (directo o a través de separadores/mapas de normales)."""
    stack = [node_input]
    while stack:
        socket = stack.pop()
        for link in socket.links:
            node = link.from_node
            if node.type == "TEX_IMAGE" and node.image:
                return node.image, link.from_socket.name
            stack += [i for i in node.inputs if i.is_linked]
    return None, None


def separate_map(model, part, kinds, res_px):
    """Mapa que Poly Haven publica aparte del glTF (alfa, opacidad o difuso de una pieza). Lo descarga a
    descargas/polyhaven/<modelo>/textures si falta y devuelve su ruta; None si el modelo no lo ofrece."""
    res = "4k" if res_px >= 4096 else "2k"
    folder = DOWNLOADS / model / "textures"
    files = None
    for kind in kinds:
        key = f"{part}_{kind}" if part else kind
        local = folder / f"{model}_{key}_{res}.jpg"
        if local.exists():
            return local
        if files is None:
            files = json.loads(fetch(f"https://api.polyhaven.com/files/{model}"))
        entry = files.get(key, {}).get(res, {}).get("jpg")
        if entry:
            data = fetch(entry["url"])
            local.write_bytes(data)
            print("MAPA SEPARADO", model, key, res, hashlib.sha256(data).hexdigest()[:12], flush=True)
            return local
    return None


def _convert_material(mat, slug, res_px, model=None):
    """Pasa los mapas del glTF a Catalogo/textures/<slug>/ con los nombres y empaquetados del proyecto."""
    import numpy as np
    import pbr
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    color_img, _ = _image_of(shader.inputs["Base Color"])
    normal_img, _ = _image_of(shader.inputs["Normal"])
    arm_img, _ = _image_of(shader.inputs["Roughness"])
    metal_img, _ = _image_of(shader.inputs["Metallic"])
    alpha_linked = shader.inputs["Alpha"].is_linked
    transmission = 0.0 if shader.inputs["Transmission Weight"].is_linked else shader.inputs["Transmission Weight"].default_value
    if color_img is None:
        return None
    out = TEXTURES / slug
    out.mkdir(parents=True, exist_ok=True)
    load = lambda img: pbr._read(Path(bpy_abspath(img.filepath)), res_px)
    color = load(color_img)
    h, w = color.shape[:2]
    ones = np.ones((h, w), dtype=np.float32)
    rgb, alpha = color[..., :3], color[..., 3] if alpha_linked else ones
    # El glTF de Poly Haven a veces marca alfa sobre un JPG (sin canal alfa) y publica la opacidad aparte; en
    # otros casos enlaza el mapa de opacidad como color (exterior_aircon_unit_02). Se usa el mapa real.
    if alpha_linked and model and float(alpha.min()) > .999 and transmission <= .3:
        part = mat.name[len(model) + 1:] if mat.name.startswith(model + "_") else ""
        name = Path(bpy_abspath(color_img.filepath)).name
        if "opacity" in name or "alpha" in name:
            alpha = rgb[..., 0].copy()
            diff = separate_map(model, part, ("diff",), res_px)
            rgb = pbr._read(diff, res_px)[..., :3] if diff else rgb
        else:
            opacity = separate_map(model, part, ("alpha", "opacity"), res_px) or separate_map(model, "", ("opacity",), res_px)
            if opacity:
                alpha = pbr._read(opacity, res_px)[..., 0]
            else:
                alpha_linked = False  # sin opacidad disponible: opaco, no un recorte que no recorta
    if transmission > .3:
        alpha = ones * .25  # vidrio: opacidad en Unity (en Blender se usa transmisión física)
    if arm_img is not None:
        arm = load(arm_img)
        ao, rough = arm[..., 0], arm[..., 1]
        metal = load(metal_img)[..., 2] if metal_img is not None else ones * 0
    else:
        ao, rough = ones.copy(), ones * shader.inputs["Roughness"].default_value
        metal = ones * shader.inputs["Metallic"].default_value
    if normal_img is not None:
        normal = load(normal_img)[..., :3]
    else:
        normal = np.dstack([ones * .5, ones * .5, ones])
    smooth = 1 - rough
    gray = lambda m: np.dstack([m, m, m, ones])
    maps = {"BaseColor": np.dstack([rgb, alpha]), "Normal": np.dstack([normal, ones]), "Roughness": gray(rough),
            "Metallic": gray(metal), "AO": gray(ao), "MaskMap": np.dstack([metal, ao, ones, smooth]),
            "MetallicSmoothness": np.dstack([metal, metal, metal, smooth])}
    for key, data in maps.items():
        pbr._write(out / f"{slug}_{key}.png", data)
    srgb8 = np.round(rgb.astype(np.float64) * 255)
    luminance = srgb8 @ np.array([.2126, .7152, .0722])
    meta = dict(name=f"{mat.name} (Poly Haven)", external=True, res=w, size=(1, 1),
                double_sided=bool(alpha_linked or not mat.use_backface_culling), alpha_clip=bool(alpha_linked and transmission <= .3),
                transmission=round(float(transmission), 3),
                polyhaven_material=mat.name,
                sources=[Path(bpy_abspath(i.filepath)).name for i in (color_img, normal_img, arm_img) if i is not None],
                stats={"resolucion": [w, h], "color_medio_srgb": [round(float(v)) for v in srgb8.reshape(-1, 3).mean(0)],
                       "pct_pixeles_fuera_30_240": round(float(((luminance < 30) | (luminance > 240)).mean() * 100), 2),
                       "rugosidad_media": round(float(rough.mean(dtype=np.float64)), 3),
                       "metalicidad_media": round(float(metal.mean(dtype=np.float64)), 3)})
    (out / "material.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    pbr.LIBRARY[slug] = meta
    return meta


def bpy_abspath(path):
    import bpy
    return bpy.path.abspath(path)


def build(number):
    """Importa el glTF, apoya el modelo en el piso centrado en el origen y convierte sus materiales."""
    import bpy
    import pbr
    from mathutils import Vector
    model, res = MAPPING[number][:2]
    res_px = 4096 if res == "4k" else 2048
    bpy.ops.import_scene.gltf(filepath=str(gltf_path(number)))
    keep = MAPPING[number][3] if len(MAPPING[number]) > 3 else None
    if keep:
        from fnmatch import fnmatch
        for obj in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
            if not any(fnmatch(obj.name, pattern) for pattern in keep):
                bpy.data.objects.remove(obj)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise ValueError(f"Ningún objeto coincide con {keep} en {model}")
    for obj in meshes:  # sin jerarquía: cada malla con su transformación final
        matrix = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = matrix
    for obj in [o for o in bpy.context.scene.objects if o.type != "MESH"]:
        bpy.data.objects.remove(obj)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    points = [obj.matrix_world @ v.co for obj in meshes for v in obj.data.vertices]
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
    shift = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    converted = {}
    for k, obj in enumerate(meshes):
        obj.data.transform(__import__("mathutils").Matrix.Translation(-shift))
        obj.name = f"{model} {k:02}" if len(meshes) > 1 else model
        obj["keep_uv"] = True
        if obj.data.uv_layers:
            obj.data.uv_layers[0].name = "UVMap"
        for slot in obj.material_slots:
            mat = slot.material
            if mat is None:
                continue
            shader = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat.use_nodes else None
            see_through = shader is not None and (shader.inputs["Alpha"].is_linked or shader.inputs["Alpha"].default_value < 1
                                                  or (not shader.inputs["Transmission Weight"].is_linked and shader.inputs["Transmission Weight"].default_value > 0))
            # Vidrio transparente (transmisión o alfa en el glTF); los vidrios opalinos opacos conservan su textura.
            if mat.name not in converted and "glass" in mat.name.lower() and see_through:
                converted[mat.name] = pbr.get("vidrio")  # vidrio físico común del proyecto (transmisión en Blender, transparente en Unity)
            if mat.name not in converted:
                name = "".join(c if c.isalnum() else "_" for c in mat.name.lower()).strip("_")
                slug = "ph_" + (name if model.lower() in name else f"{model.lower()}_{name}")
                meta = _convert_material(mat, slug, res_px, model)
                if meta is None:
                    converted[mat.name] = mat
                    continue
                new = pbr.get(slug)
                if meta["alpha_clip"]:
                    nodes, links = new.node_tree.nodes, new.node_tree.links
                    color = next(n for n in nodes if n.type == "TEX_IMAGE" and n.image.name.endswith("_BaseColor.png"))
                    links.new(color.outputs["Alpha"], nodes["Principled BSDF"].inputs["Alpha"])
                    new.surface_render_method = "DITHERED"
                if meta["transmission"] > .3:
                    principled = new.node_tree.nodes["Principled BSDF"]
                    principled.inputs["Transmission Weight"].default_value = meta["transmission"]
                    principled.inputs["IOR"].default_value = 1.5
                converted[mat.name] = new
            slot.material = converted[mat.name]
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    return model


if __name__ == "__main__":
    if sys.argv[1] == "descargar":
        download(sys.argv[2], [int(i) for i in sys.argv[3:]] or sorted(MAPPING))
