"""Lote de ambientación y suciedad: IDs estables 595–654, metros."""
GROUPS = {
    "bolsas": (595, [
        "Bolsa de basura negra anudada", "Bolsa de basura aplastada", "Bolsa de basura pequeña",
        "Dos bolsas de basura junto al cordón", "Tres bolsas de basura acumuladas",
        "Bolsas de basura con cartón", "Bolsas de basura con papeles", "Acumulación de bolsas de consorcio"]),
    "papeles": (603, [
        "Hoja de diario tirada", "Diario doblado y sucio", "Diario abierto arrugado",
        "Páginas de diario dispersas", "Revista tirada cerrada", "Revista abierta en el suelo",
        "Revista mojada deformada", "Pila de revistas abandonadas", "Folleto de cervecería tirado",
        "Folletos publicitarios dispersos", "Volante arrugado", "Papeles barridos en un rincón"]),
    "hojarasca": (615, [
        "Hojarasca seca dispersa", "Hojarasca húmeda oscura", "Montículo de hojas secas",
        "Hojas acumuladas junto al cordón", "Hojas en rincón de patio", "Hojarasca con barro",
        "Isla de hojarasca otoñal", "Franja de hojas bajo un banco", "Hojas y ramitas barridas",
        "Hojarasca alrededor de alcorque"]),
    "residuos": (625, [
        "Caja de cartón descartada", "Cartones acumulados", "Basura mixta de vereda",
        "Residuos de patio cervecero", "Vaso descartable aplastado", "Lata de bebida aplastada",
        "Colillas y ceniza de cigarrillos", "Escombros pequeños y polvo"]),
    "musgo": (633, [
        "Mata de musgo irregular", "Musgo extendido de patio", "Musgo de junta de baldosas",
        "Musgo acumulado en rincón", "Musgo sobre hormigón húmedo", "Musgo en franja de zócalo",
        "Islas de musgo dispersas", "Musgo en borde de escalón"]),
    "grafitis": (641, [
        "Muro de ladrillo con grafiti Barrio", "Muro revocado con grafiti Sur",
        "Muro de patio con mural Lúpulo", "Muro con tags superpuestos",
        "Muro con grafiti parcialmente borrado", "Muro con carteles y grafiti"]),
    "cerveceria": (647, [
        "Barril cervecero de acero usado", "Cajón de botellas retornables",
        "Mesa alta de patio cervecero", "Banqueta alta de patio cervecero",
        "Bandeja con vasos usados", "Posavasos y servilletas usados",
        "Cenicero de patio con colillas", "Rincón de cierre de cervecería"]),
}
SPECS = {start + i: dict(name=name, family=family, index=i)
         for family, (start, names) in GROUPS.items() for i, name in enumerate(names)}

FAMILY_DETAILS = {
    "bolsas": "Bolsa fotoescaneada de polietileno con pliegues y variación de llenado.",
    "papeles": "Papel con espesor, bordes irregulares, pliegues, manchas y gráfica ficticia propia.",
    "hojarasca": "Hojas secas curvadas, con variación de silueta y materiales derivados de fotografía CC0.",
    "residuos": "Prop o composición para veredas, rincones y zonas de servicio.",
    "musgo": "Mata o franja formada con brotes fotoescaneados y recorte alfa de doble cara.",
    "grafitis": "Módulo de 3 × 2,5 m con gráfica ficticia sobre ladrillo o revoque fotoescaneado.",
    "cerveceria": "Pieza de ambientación para patio cervecero, con superficies de uso y desgaste.",
}


def description(number):
    return FAMILY_DETAILS[SPECS[number]["family"]] + " Escala métrica y tres niveles de detalle."


def tags(number):
    family = SPECS[number]["family"]
    if family == "grafitis":
        return ["Barrio", "Comercio", "Modular", "Suciedad"]
    if family == "cerveceria":
        return ["Comercio", "Mobiliario urbano", "Ambientación", "Suciedad"]
    if family in ("musgo", "hojarasca"):
        return ["Parque", "Vegetación", "Ambientación", "Suciedad"]
    return ["Calle", "Residuos", "Ambientación", "Suciedad"]


def register(manifest):
    present = {asset["id"] for asset in manifest["assets"]}
    for number, spec in SPECS.items():
        asset_id = f"city-{number}"
        if asset_id in present:
            continue
        manifest["assets"].append(dict(
            id=asset_id, name=spec["name"], category="Comercio" if spec["family"] == "cerveceria" else
            "Arquitectura modular" if spec["family"] == "grafitis" else "Parque" if spec["family"] in ("musgo", "hojarasca") else "Ciudad",
            tags=tags(number), description="", sourceId=None, type="prop",
            source="Ampliación de ambientación urbana · lote 595–654", interactive=False,
            status="pendiente", dimensions=[], materials=[], lod=[], animations=[],
            blend="", fbx="", thumbnail="", urp="pendiente", hdrp="pendiente"))
