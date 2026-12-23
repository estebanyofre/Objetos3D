import argparse
from importlib import import_module
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "Catalogo"
PILOT = {1,17,29,41,42,64,66,67,176,177,273,297,298,474,477,481,482,483,484,485,486}
ANIMATED = {1,17,66,67,474,477}
OPENING_FAMILIES = (
    (range(541, 551), "Puertas", "city-001", "door_variants"),
    (range(551, 561), "Ventanas", "city-017", "window_variants"),
    (range(561, 571), "Ventanales", "city-017", "picture_window_variants"),
)
ENTRYWAY_BUILDERS = {
    2: "entryway_locks", 3: "entryway_locks",
    4: "entryway_access", 5: "entryway_access",
    6: "entryway_furniture", 7: "entryway_furniture",
}
ADDITIONS = {
    "Arquitectura modular": "Piso modular de madera|Pared maciza de revoque|Cubierta plana con remate|Pared con vano de puerta|Pared con vano de ventana|Escalera modular interior|Descanso de escalera|Columna estructural cuadrada|Viga vista de hormigón|Muro exterior con arco|Esquina exterior de ladrillo|Panel divisor interior acristalado|Umbral para patio|Rampa interior accesible|Lucernario para techo plano",
    "Comercio": "Vitrina refrigerada de bebidas|Góndola de supermercado|Canasto apilable de compras|Cinta de caja registradora|Balanza comercial de mostrador|Dispensador de bolsas a granel|Pizarra de menú de cafetería|Exhibidor de panadería|Probador modular de ropa|Perchero circular de tienda|Estación de autoservicio|Carrito de reparto de bandejas|Armario refrigerado industrial|Cortadora de fiambre|Exhibidor inclinado de frutas",
    "Interiores públicos": "Pupitre escolar doble|Mesa de laboratorio escolar|Pizarra blanca sobre ruedas|Carro de medicación|Camilla de examen articulada|Biombo hospitalario plegable|Soporte de suero con ruedas|Archivador móvil de oficina|Divisor acústico de escritorio|Cabina de reunión individual|Buzón de devolución de biblioteca|Atril de sala de conferencias|Torno de acceso a biblioteca|Ropero de vestuario deportivo|Gabinete de desfibrilador",
    "Mobiliario urbano": "Biciestación de reparación|Barrera abatible de estacionamiento|Gabinete de fibra óptica|Estación de carga para bicicletas|Puesto de diarios cerrado con persiana|Módulo de orientación turística|Taquilla urbana de paquetería|Macetero vial con asiento|Contenedor soterrado de residuos|Barrera antivehículos retráctil|Fuente pública para mascotas|Rampa portátil de escenario|Pérgola fotovoltaica para plaza|Soporte de patinetes compartidos|Valla plegable para eventos",
}
NOTES = {
    1:"Puerta de roble macizo de bastidor y dos tableros, hoja de 0,90 × 2,10 m con tres bisagras, manijas y cerradura de acero inoxidable.",
    17:"Ventana de dos paños con marco oscuro y una hoja corrediza.",
    29:"Sillón residencial individual con tapizado, cojín y estructura de apoyo.",
    41:"Mesa de comedor rectangular con tablero y patas independientes.",
    42:"Silla de comedor con asiento, respaldo y patas separadas.",
    64:"Cama doble con cabecera, colchón, ropa de cama y almohadas.",
    66:"Placard residencial con puertas articuladas y compartimientos interiores.",
    67:"Cómoda residencial con cajones corredizos y tiradores.",
    176:"Placa de identificación vial con soporte para esquinas.",
    177:"Farol urbano con poste, luminaria superior y base de anclaje.",
    273:"Refugio de parada con cubierta, asiento y señalización.",
    297:"Quiosco urbano de diarios con frente de atención.",
    298:"Puesto de venta con exhibición de flores para veredas y plazas.",
    474:"Hamaca doble de parque con bastidor de acero y asientos oscilantes.",
    477:"Calesita de plaza con plataforma giratoria y apoyos para usuarios.",
    481:"Losa de 4 por 4 metros con terminación de tablas de madera.",
    482:"Pared modular maciza de 4 por 3 metros con zócalo a ambos lados.",
    483:"Cubierta modular de 4 por 4 metros con remates metálicos.",
    484:"Pared de 4 por 3 metros con vano central de 1,00 por 2,25 metros para la puerta de 0,90 m.",
    485:"Pared de 4 por 3 metros con vano central de 1,50 por 1,25 metros.",
    486:"Escalera modular de 14 peldaños con huellas de 28 centímetros.",
}

def initialize(source):
    names = re.findall(r"^\s*(\d+)\.\s+(.+?)\s*$", source.read_text(encoding="utf-8-sig"), re.M)
    names = [(i, name) for i, name in names if not name.endswith(" — 80 objetos")]
    assert [int(i) for i, _ in names] == list(range(1,481)), "El adjunto debe contener IDs del 1 al 480"
    categories = ("Casa", "Edificio", "Barrio", "Ciudad", "Avenida", "Parque")
    items = [(int(i), name, categories[(int(i)-1)//80], int(i)) for i,name in names]
    for category, additions in ADDITIONS.items():
        for name in additions.split("|"):
            items.append((len(items)+1,name,category,None))
    return {"schemaVersion":1,"assets":[
        {"id":f"city-{i:03}", "name":name,"category":category,
         "description":NOTES.get(i,""),"sourceId":source_id,
         "type":"modular" if category == "Arquitectura modular" else "pendiente de clasificación",
         "source":"Inventario adjunto" if source_id else "Ampliación local",
         "interactive":i in ANIMATED,"status":"pendiente",
         "dimensions":[], "materials":[], "lod":[], "animations":[],
         "blend":"","fbx":"","thumbnail":"",
         "urp":"pendiente","hdrp":"pendiente"} for i,name,category,source_id in items]}

UNREVIEWED = {"level":"Sin evaluar","reviewed":False,"review":"","date":"","result":"Sin revisar","notes":"Falta revisar la calidad AAA."}

def quality(asset):
    """Registro de calidad del asset; los items sin registro cuentan como no revisados."""
    return {**UNREVIEWED, **asset.get("quality", {})}

def register_openings(manifest):
    entries = {asset["id"]: asset for asset in manifest["assets"]}
    for numbers, category, base, module_name in OPENING_FAMILIES:
        specs = import_module(module_name).VARIANTS
        if set(specs) != set(numbers):
            raise ValueError(f"IDs incorrectos en {module_name}")
        for number in numbers:
            spec = specs[number]
            asset_id = f"city-{number:03}"
            asset = entries.get(asset_id)
            if asset is None:
                asset = dict(id=asset_id, sourceId=None, type="variante arquitectónica", status="pendiente",
                             dimensions=[], materials=[], lod=[], animations=[], blend="", fbx="", thumbnail="",
                             urp="pendiente", hdrp="pendiente", variant={})
                manifest["assets"].append(asset)
            asset.update(name=spec["name"], description=spec["description"], category=category,
                         source="Variante local modelada en Blender", interactive=spec["interactive"])
            asset["variant"].update({key: spec[key] for key in ("opening", "frameWidth", "frameHeight")})
            asset["variant"]["variantOf"] = base
            if "leafWidths" in spec:
                asset["variant"]["leafWidths"] = spec["leafWidths"]


def save(manifest):
    from prepare_catalog import write_snapshot

    CATALOG.mkdir(exist_ok=True)
    target = CATALOG / "manifest.json"
    # La revisión humana se edita desde el catálogo; preservar la versión más reciente
    # aunque un generador haya empezado a trabajar antes de que se guardara.
    latest = {a["id"]: a for a in json.loads(target.read_text(encoding="utf-8-sig"))["assets"]} if target.exists() else {}
    for asset in manifest["assets"]:
        saved = latest.get(asset["id"], {})
        asset["approvals"] = saved.get("approvals", asset.get("approvals", {"aaa": "pendiente", "realism": "pendiente"}))
        asset["humanReview"] = saved.get("humanReview", asset.get("humanReview", {"status": "pendiente", "comment": ""}))
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    temp.replace(target)
    write_snapshot(CATALOG, manifest)
    assets = manifest["assets"]
    stages = {stage:[a["id"] for a in assets if a["status"]==stage] for stage in sorted({a["status"] for a in assets})}
    lines = ["# Estado de producción","", f"El manifiesto registra el estado de los {len(assets)} IDs y de cada pipeline.",""]
    done = [a for a in assets if a["status"] != "pendiente"]
    if done:
        passed = sum(quality(a)["result"] == "Pasa" for a in done)
        unreviewed = sum(not quality(a)["reviewed"] for a in done)
        insufficient = sum(quality(a)["result"] == "No demostrado" for a in done)
        lines += [f"## Calidad de los items hechos ({len(done)})","",
            "Exigencia mínima: calidad AAA con texturas realistas y escala real (1 unidad = 1 m), según `prompt.md`. "
            "Un item solo puede pasar a aprobado si su resultado es **Pasa**.","",
            f"Pasan: {passed} · No pasan: {len(done)-passed-unreviewed-insufficient} · Evidencia insuficiente: {insufficient} · Sin revisar: {unreviewed}","",
            "| ID | Nombre | Estado | Calidad actual | Revisado | Resultado | Observaciones |",
            "|---|---|---|---|---|---|---|"]
        for a in done:
            q = quality(a)
            reviewed = f"Sí — {q['review']} ({q['date']})" if q["reviewed"] else "No"
            cells = [a["id"], a["name"], a["status"], q["level"], reviewed, f"**{q['result']}**", q["notes"]]
            lines.append("| " + " | ".join(str(c).replace("|","/") for c in cells) + " |")
        lines.append("")
    for stage, ids in stages.items():
        lines += [f"## {stage.capitalize()} ({len(ids)})","",", ".join(ids),""]
    failing = [a["id"] for a in done if quality(a)["result"] != "Pasa"]
    lines += ["## Siguiente paso", "",
        (f"1. Resolver los bloqueos visuales y de evidencia de los items sin aprobación: {', '.join(failing)} (motivos en la tabla)." if failing
         else "1. Todos los items hechos pasan la revisión AAA; mantener ese nivel en los lotes siguientes."),
        "2. Continuar la producción por lotes según `registro/PRODUCCION.md` (plan, mapeo de fuentes y procedimiento para retomar con otro modelo).",
        "3. Hacer el recorrido jugable en primera persona en URP y HDRP (control U2): escena piloto y sala de exhibición (`Ciudad > Crear sala de exhibición`).",
        "4. Recién con U2 hecho, pasar a aprobado los items con **Pasa**.",
        "", "El registro paso a paso con evidencia está en `registro/REGISTRO.md`.", ""]
    (CATALOG/"ESTADO.md").write_text("\n".join(lines),encoding="utf-8")

def build(asset, output_root=None):
    from vehicle_finish_specs import FINISHES, REFERENCES, manifest_finishes
    import bpy
    from mathutils import Vector
    import architecture
    import interior
    import urban
    import polyhaven_assets
    import modular
    import signs
    import roads
    import household
    import furniture
    import building
    import building_services
    import neighborhood
    import park
    import trees
    import buildings
    import vehicles
    import cityworks
    import avenue
    import street
    import commerce
    import vegetation_specs
    import environment_specs
    import nautical_specs
    import vehicle_road_specs
    number = int(asset["id"].split("-")[1])
    if number in (280, 299, 373, 675):
        asset.update(interactive=True, interaction="apertura")
    if number == 671:
        asset.update(interactive=True, interaction="aether")
    animated = asset["interactive"] and asset.get("interaction") not in ("linterna", "aether")
    entryway = import_module(ENTRYWAY_BUILDERS[number]) if number in ENTRYWAY_BUILDERS else None
    if entryway:
        asset.update(entryway.SPECS[number])
    out = (output_root if output_root is not None else CATALOG / "assets") / asset["id"]
    out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 60 if animated else 1
    if number in FINISHES:
        import vehicle_reference
        vehicle_reference.prepare_finishes(number)
    variant = asset.get("variant")
    if variant:
        module_name = next(module for numbers, _, _, module in OPENING_FAMILIES if number in numbers)
        import_module(module_name).build(number)
    elif entryway:
        entryway.build(number)
    elif number in (29,41,42,64,66,67):
        interior.build(number)
    elif number in (176,177,273,297,298,477):
        urban.build(number)
    elif number in commerce.BUILDERS:
        commerce.build(number)
        asset["description"] = commerce.DESCRIPTIONS[number]
    elif number in street.BUILDERS:
        street.build(number)
        asset["description"] = street.DESCRIPTIONS[number]
    elif number in avenue.BUILDERS:
        avenue.build(number)
        asset["description"] = avenue.DESCRIPTIONS[number]
    elif number in cityworks.BUILDERS:
        cityworks.build(number)
        asset["description"] = cityworks.DESCRIPTIONS[number]
    elif number in vehicle_road_specs.NEW_ROAD:
        import vehicle_road
        vehicle_road.build(number)
    elif number in vehicles.BUILDERS:
        vehicles.build(number)
        asset["description"] = vehicles.DESCRIPTIONS[number]
        if number == 226:
            asset["name"] = "Streetfox S5 (automóvil compacto)"
        elif number == 227:
            asset["name"] = "Pickup rústica de doble cabina"
    elif number in buildings.BUILDERS:
        buildings.build(number)
        asset["description"] = buildings.DESCRIPTIONS[number]
    elif number in trees.BUILDERS:
        trees.build(number)
        asset["description"] = trees.DESCRIPTIONS[number]
    elif number in vegetation_specs.SPECS:
        import_module("vegetation").build(number)
    elif number in environment_specs.SPECS:
        import_module("environment").build(number)
        asset["description"] = environment_specs.description(number)
    elif number in nautical_specs.SPECS:
        import_module("nautical").build(number)
        asset["description"] = nautical_specs.SPECS[number][1]
    elif number in park.BUILDERS:
        park.build(number)
        asset["description"] = park.DESCRIPTIONS[number]
    elif number in neighborhood.BUILDERS:
        neighborhood.build(number)
        asset["description"] = neighborhood.DESCRIPTIONS[number]
    elif number in building_services.BUILDERS:
        building_services.build(number)
        asset["description"] = building_services.DESCRIPTIONS[number]
    elif number in building.BUILDERS:
        building.build(number)
        asset["description"] = building.DESCRIPTIONS[number]
    elif number in furniture.BUILDERS:
        furniture.build(number)
        asset["description"] = furniture.DESCRIPTIONS[number]
    elif number in household.BUILDERS:
        household.build(number)
        asset["description"] = household.DESCRIPTIONS[number]
    elif number in roads.BUILDERS:
        roads.build(number)
        asset["description"] = roads.DESCRIPTIONS[number]
    elif number in signs.SIGNS:
        signs.build(number)
        asset["description"] = signs.DESCRIPTIONS[number]
    elif number in modular.BUILDERS:
        modular.build(number)
        asset["description"] = modular.DESCRIPTIONS[number]
    elif number in polyhaven_assets.MAPPING:
        polyhaven_assets.build(number)
        asset["description"] = polyhaven_assets.MAPPING[number][2]
        asset["modelSource"] = f"Poly Haven CC0: https://polyhaven.com/a/{polyhaven_assets.MAPPING[number][0]}"
    else:
        architecture.build(number)
    import pbr
    if number in FINISHES:
        vehicle_reference.batch_opaque_details()
    pbr.finalize_scene(seed=number, lods=number not in vegetation_specs.SPECS)
    if number in FINISHES:
        vehicle_reference.assign_finishes(number)
        asset["vehicleFinishes"] = manifest_finishes(number)
        asset["modelSource"] = f"Modelado propio a partir de referencias/autos/{REFERENCES[number]}"
    scene.frame_set(1)
    bpy.context.view_layer.update()
    meshes = [obj for obj in scene.objects if obj.type=="MESH"]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    # Vértices reales en mundo: la caja local de un objeto girado agrandaba las medidas (paso 26).
    from measure_dimensions import world_bounds
    lo, hi = world_bounds(meshes, depsgraph)
    minimum, maximum = Vector(lo.tolist()), Vector(hi.tolist())
    center = (minimum+maximum)/2
    extent = max(maximum-minimum)
    materials = sorted({slot.material.name for obj in meshes for slot in obj.material_slots if slot.material})
    bpy.context.preferences.filepaths.save_version = 0
    # Texturas por ruta relativa a Catalogo/textures (paso 32): empaquetadas, los .blend de edificios pesaban
    # 300–500 MB y llenaron el disco. Las texturas procesadas ya están en disco; el FBX y el GLB no cambian.
    bpy.ops.file.make_paths_relative()
    # Un "model.blend@" viejo (guardado interrumpido u otro proceso) impide guardar: se borra y se reintenta una vez.
    stale = out/"model.blend@"
    for attempt in range(2):
        if stale.exists():
            stale.unlink()
        try:
            bpy.ops.wm.save_as_mainfile(filepath=str(out/"model.blend"))
            break
        except RuntimeError as error:
            print("Reintento de guardado:", error)
            import time
            time.sleep(2)
    else:
        raise RuntimeError(f"No se pudo guardar {out/'model.blend'}")
    bpy.ops.export_scene.fbx(filepath=str(out/"model.fbx"),object_types={"MESH","EMPTY","ARMATURE"},
        apply_unit_scale=True,apply_scale_options="FBX_SCALE_UNITS",use_mesh_modifiers=True,
        use_custom_props=bool(variant),
        bake_anim=animated,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
        bake_anim_simplify_factor=0,path_mode="RELATIVE",axis_forward="-Z",axis_up="Y")
    for obj in meshes:
        obj.hide_render = obj.name.endswith(("_LOD1", "_LOD2"))
    scene.render.engine = "CYCLES"
    print("Dispositivo de render:", pbr.enable_gpu(scene))
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = -1.0  # la luz de estudio sobreexponía (paso 6)
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.world = bpy.data.worlds.new("Estudio")
    scene.world.color = (.17,.19,.23)
    bpy.ops.object.camera_add(location=center+Vector((1,-1.65,1.05))*extent*2)
    camera = bpy.context.object
    camera.rotation_euler = (center-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = extent*1.46
    scene.camera = camera
    for offset, power, size in [((-.8,-1.5,2),520,1.5),((1.4,-.2,1.3),390,1.2),((-.3,1.4,1.7),630,1.1)]:
        bpy.ops.object.light_add(type="AREA", location=center+Vector(offset)*extent)
        light = bpy.context.object
        light.rotation_euler = (center-light.location).to_track_quat("-Z","Y").to_euler()
        light.data.energy = power*.4*extent**2
        light.data.size = size*extent
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(out/"thumbnail.png")
    if number == 299:
        scene.frame_set(30)
    bpy.ops.render.render(write_still=True)
    if variant and asset["interactive"]:
        variant.pop("measuredLeafWidthsMeters", None)
        scene.frame_set(30)
        open_points = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
        open_min = Vector(tuple(min(p[i] for p in open_points) for i in range(3)))
        open_max = Vector(tuple(max(p[i] for p in open_points) for i in range(3)))
        camera.location += (open_min + open_max) / 2 - center
        camera.data.ortho_scale = max(extent, max(open_max-open_min)) * 1.52
        scene.render.filepath = str(out/"thumbnail-open.png")
        bpy.ops.render.render(write_still=True)
        variant["openThumbnail"] = (out/"thumbnail-open.png").relative_to(output_root or CATALOG).as_posix()
    for field,file in (("blend","model.blend"),("fbx","model.fbx"),("thumbnail","thumbnail.png")):
        asset[field] = (out/file).relative_to(output_root or CATALOG).as_posix()
    for field in ("materialProfiles", "triangleCount", "triangleCountByLod"):
        asset.pop(field, None)
    asset.update(status="exportado",dimensions=[round(x,3) for x in maximum-minimum],
        materials=materials,lod=["LOD0","LOD1","LOD2"],animations=["Ciclo 1–60"] if animated else [],
        type="variante arquitectónica" if variant else "modular" if 481 <= number <= 540 or 641 <= number <= 646 or number in nautical_specs.MODULAR else "prop",
        urp="pendiente de reimportar",hdrp="pendiente de reimportar",
        quality=dict(UNREVIEWED))  # una exportación nueva invalida la revisión anterior

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source",type=Path)
    parser.add_argument("--pilot",action="store_true")
    parser.add_argument("--openings",action="store_true")
    parser.add_argument("--entryway",action="store_true")
    parser.add_argument("--id",type=int,action="append")
    parser.add_argument("--force",action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import vegetation_specs
    import environment_specs
    import nautical_specs
    import vehicle_road_specs

    manifest_file = CATALOG/"manifest.json"
    manifest = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.exists() else initialize(args.source)
    if args.openings or any(number in numbers for number in args.id or [] for numbers, _, _, _ in OPENING_FAMILIES):
        register_openings(manifest)
    if any(number in vegetation_specs.SPECS for number in args.id or []):
        vegetation_specs.register(manifest)
    if any(number in environment_specs.SPECS for number in args.id or []):
        environment_specs.register(manifest)
    if any(number in nautical_specs.SPECS for number in args.id or []):
        nautical_specs.register(manifest)
    vehicle_road_specs.register(manifest, set(args.id or []))
    save(manifest)
    selection = PILOT if args.pilot else set(args.id or [])
    if args.openings:
        selection = selection | {number for numbers, _, _, _ in OPENING_FAMILIES for number in numbers}
    if args.entryway:
        selection = selection | set(ENTRYWAY_BUILDERS)
    for asset in manifest["assets"]:
        if int(asset["id"].split("-")[1]) in selection and (args.force or asset["status"] == "pendiente"):
            build(asset)
            save(manifest)

if __name__ == "__main__":
    main()
