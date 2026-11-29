"""Identidades civiles nuevas reservadas para las láminas de referencia."""

NEW_ROAD = {
    671: ("Sedán Aether", "Sedán de cuatro puertas, capó largo, luneta inclinada y cola de tres volúmenes."),
    672: ("SUV Aeterna", "Crossover compacto con portón, arcos revestidos y barras longitudinales de techo."),
    673: ("Coupé Vulcan", "Coupé deportivo de dos puertas, techo fastback, tomas frontales y ruedas escalonadas."),
    674: ("Microauto eléctrico", "Microauto urbano de dos puertas, cabina de techo alto y ópticas compactas."),
    675: ("Transfer de aeropuerto", "Furgón corto para pasajeros con cristales panorámicos y cartel de terminal."),
}


def make_entry(number):
    name, description = NEW_ROAD[number]
    return {
        "id": f"city-{number:03}", "name": name, "description": description, "category": "Avenida",
        "tags": ["Vehículos", "Avenida", "Ciudad"], "sourceId": None, "type": "prop",
        "source": "Ampliación de vehículos civiles a partir de referencias/autos", "interactive": False,
        "status": "pendiente", "dimensions": [], "materials": [], "lod": [], "animations": [],
        "blend": "", "fbx": "", "thumbnail": "", "urp": "pendiente", "hdrp": "pendiente",
    }


def register(manifest, selection):
    existing = {entry["id"]: entry for entry in manifest["assets"]}
    for number in sorted(NEW_ROAD.keys() & selection):
        asset_id = f"city-{number:03}"
        if asset_id not in existing:
            manifest["assets"].append(make_entry(number))
        elif existing[asset_id]["name"] != NEW_ROAD[number][0]:
            raise ValueError(f"{asset_id} ya pertenece a {existing[asset_id]['name']}")
