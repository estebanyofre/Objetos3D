"""Fichas de la marina modular, sin dependencias de Blender."""

CATEGORY = "Náutica y costa"
SPECS = {
    655: ("Kayak recreativo", "Kayak cerrado de 3,81 m con bañera, asiento y tambucho articulado."),
    656: ("Canoa de dos plazas", "Canoa abierta de 4,80 m con dos asientos, travesaño y bordas."),
    657: ("Lancha semirrígida", "Lancha de 3,40 m con flotadores, consola y motor fuera de borda."),
    658: ("Velero costero compacto", "Velero de amarre de 7,29 m con aparejo, bañera y escotilla articulada."),
    659: ("Boya lateral de babor", "Boya verde de IALA B con marca cilíndrica y linterna."),
    660: ("Boya lateral de estribor", "Boya roja de IALA B con marca cónica y linterna."),
    661: ("Pontón de hormigón", "Pontón flotante de 9,95 m con defensas y uniones en los extremos."),
    662: ("Pasarela de marina", "Acceso de aluminio de 6 m con barandas, bisagras y rodillos."),
    663: ("Botadero de kayak y canoa", "Módulo flotante con canal, superficies antideslizantes y asideros."),
    664: ("Noray de amarre", "Noray de fundición de cabeza simple y placa con cuatro anclajes."),
    665: ("Defensa esférica", "Defensa inflable de amarre con ojal reforzado."),
    666: ("Muro costero recto", "Tramo recto de hormigón de 4 m con remate peatonal."),
    667: ("Esquina de muro costero", "Esquina exterior de 90 grados con el perfil del muro recto."),
    668: ("Escollera modular", "Tramo de 4 m de costa inclinada con roca de protección y filtro."),
    669: ("Pala simple de canoa", "Pala de madera de 1,52 m con empuñadura redondeada."),
    670: ("Pala doble de kayak", "Remo de 2,20 m con hojas asimétricas y eje desmontable."),
}
CLIPS = {655, 658}
LIGHTS = {659, 660}
MODULAR = {661, 662, 663, 666, 667, 668}
REFERENCE_AXES = {
    # Blender X/Y/Z in meters. Measured envelopes include the modeled fittings.
    655: (3.81, .787), 656: (4.80, .902), 657: (3.40, 1.70), 658: (7.29, 2.50),
    659: (1.25, 1.25), 660: (1.25, 1.25), 661: (9.95, 2.65, 1.00),
    662: (6.00, 1.20), 663: (4.27, 1.49), 665: (.368, .368, .495),
    666: (4.00,), 668: (4.00,), 669: (1.52,), 670: (2.20,),
}


def register(manifest):
    present = {asset["id"]: asset for asset in manifest["assets"]}
    for number, (name, description) in SPECS.items():
        asset_id = f"city-{number}"
        if asset_id in present:
            if present[asset_id]["category"] != CATEGORY or present[asset_id]["name"] != name:
                raise ValueError(f"ID náutico ocupado: {asset_id}")
            tags = present[asset_id].setdefault("tags", [])
            if CATEGORY not in tags:
                tags.insert(0, CATEGORY)
            continue
        manifest["assets"].append(dict(
            id=asset_id, name=name, description=description, category=CATEGORY,
            tags=[CATEGORY, "Agua", "Costa", "Embarcaciones" if number <= 658 else "Marina"],
            sourceId=None, source="Ampliación Náutica y costa · 655–670",
            type="modular" if number in MODULAR else "prop",
            interactive=number in CLIPS or number in LIGHTS,
            interaction="linterna" if number in LIGHTS else "apertura" if number in CLIPS else "",
            status="pendiente", dimensions=[], materials=[], lod=[], animations=[],
            blend="", fbx="", thumbnail="", urp="pendiente", hdrp="pendiente"))
