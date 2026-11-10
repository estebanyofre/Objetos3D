"""Catálogo de vegetación: forma, escala y colores sRGB de los ejemplares."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Plant:
    name: str
    species: str
    habit: str
    shape: str
    color: tuple
    height: float
    spread: float
    pot: tuple
    count: int
    flower: tuple = ()


@dataclass(frozen=True)
class Tree:
    name: str
    species: str
    habit: str
    shape: str
    color: tuple
    height: float
    crown: float
    clear: float
    trunk: float
    leaf: float
    flower: tuple = ()
    bark: str = "corteza"


# Maceta: diámetro, alto, acabado de la biblioteca.
PLANTS = {
    571: Plant("Monstera", "Monstera deliciosa", "trepadora", "monstera", (45, 86, 35), 1.48, 1.20, (.42, .40, "terracota"), 18),
    572: Plant("Sansevieria", "Dracaena trifasciata 'Laurentii'", "espadas", "espada", (72, 112, 58), 1.06, .41, (.30, .31, "ceramica_sanitaria"), 20),
    573: Plant("Ficus lira", "Ficus lyrata", "arbolito", "lira", (52, 94, 40), 1.88, .92, (.40, .39, "terrazo"), 23),
    574: Plant("Zamioculca", "Zamioculcas zamiifolia", "compuesta", "elipse", (54, 104, 47), .81, .73, (.29, .28, "terracota"), 10),
    575: Plant("Helecho de Boston", "Nephrolepis exaltata", "roseta", "helecho", (72, 129, 45), .61, 1.04, (.30, .24, "terracota"), 50),
    576: Plant("Potus colgante", "Epipremnum aureum", "colgante", "corazon", (74, 115, 48), .40, .76, (.27, .19, "ceramica_sanitaria"), 9),
    583: Plant("Estrelicia blanca", "Strelitzia nicolai", "abanico", "banana", (64, 111, 52), 2.24, 1.49, (.48, .45, "hormigon"), 13),
    584: Plant("Calatea orbifolia", "Goeppertia orbifolia", "roseta", "orbifolia", (90, 129, 69), .75, .85, (.34, .28, "ceramica_sanitaria"), 19),
    585: Plant("Espatifilo", "Spathiphyllum wallisii", "roseta", "lanza", (63, 110, 50), .73, .65, (.26, .23, "terrazo"), 28, (224, 226, 200)),
    586: Plant("Anturio rojo", "Anthurium andraeanum", "roseta", "corazon", (51, 97, 47), .68, .67, (.27, .24, "terracota"), 19, (172, 42, 50)),
    587: Plant("Cinta", "Chlorophytum comosum 'Vittatum'", "cinta", "cinta", (85, 132, 58), .48, .78, (.26, .21, "ceramica_sanitaria"), 48),
    588: Plant("Aspidistra", "Aspidistra elatior", "roseta", "lanza", (57, 100, 48), .89, .70, (.30, .31, "terracota"), 26),
}

# Árboles: altura de referencia, diámetro de copa, despeje, radio del tronco y longitud de hoja.
TREES = {
    577: Tree("Tipa", "Tipuana tipu", "sombrilla", "pinnada", (85, 125, 51), 11, 12, 3.4, .36, .28),
    578: Tree("Plátano de sombra", "Platanus × hispanica", "redonda", "lobulada", (87, 122, 51), 13, 10, 3.6, .42, .23, bark="corteza_platano"),
    579: Tree("Liquidámbar otoñal", "Liquidambar styraciflua", "conica", "estrella", (155, 69, 40), 10, 6, 2.1, .25, .17),
    580: Tree("Ceibo en flor", "Erythrina crista-galli", "abierta", "trifoliada", (76, 109, 49), 6.5, 7.8, 1.4, .31, .28, (168, 41, 38)),
    581: Tree("Palo borracho rosado en flor", "Ceiba speciosa", "botella", "palmada", (84, 115, 47), 10, 8, 2.9, .52, .29, (189, 87, 135), "corteza_ceiba"),
    582: Tree("Palmera pindó", "Syagrus romanzoffiana", "palmera", "fronda", (94, 133, 53), 10, 6.4, 7.1, .24, 3.3, bark="corteza_pindo"),
    589: Tree("Lapacho rosado en flor", "Handroanthus impetiginosus", "abierta", "palmada", (68, 105, 43), 9.2, 7.1, 2.8, .29, .24, (197, 111, 165)),
    590: Tree("Sauce criollo", "Salix humboldtiana", "pendula", "lanza", (107, 137, 70), 10.5, 7.2, 2.9, .32, .15),
    591: Tree("Ciprés calvo", "Taxodium distichum", "conica", "aciculas", (99, 132, 68), 13, 6.4, 1.8, .41, .22),
    592: Tree("Timbó", "Enterolobium contortisiliquum", "sombrilla", "bipinnada", (76, 119, 43), 12, 14, 3.0, .54, .32),
    593: Tree("Crespón en flor", "Lagerstroemia indica", "multitronco", "elipse", (70, 111, 45), 5.1, 4.6, .9, .16, .10, (168, 72, 137), "corteza_crespon"),
    594: Tree("Fresno americano", "Fraxinus pennsylvanica", "oval", "pinnada", (79, 117, 54), 12, 8, 3.3, .35, .28),
}

SPECS = PLANTS | TREES
BARK = {
    "corteza_ceiba": ("Corteza verde de palo borracho", 4096, (.9, .9)),
    "corteza_platano": ("Corteza exfoliante de plátano", 2048, (.9, .9)),
    "corteza_pindo": ("Anillos de palmera pindó", 2048, (.8, .8)),
    "corteza_crespon": ("Corteza lisa de crespón", 2048, (.65, .65)),
}


def tags(number):
    return (["Casa", "Interiores"] if number in PLANTS else ["Parque"]) + ["Plantas", "Vegetación"]


def register(manifest):
    present = {asset["id"] for asset in manifest["assets"]}
    for number, spec in sorted(SPECS.items()):
        asset_id = f"city-{number}"
        if asset_id in present:
            continue
        category = "Casa" if number in PLANTS else "Parque"
        manifest["assets"].append(dict(
            id=asset_id, name=spec.name, category=category, tags=tags(number),
            description=f"{spec.species}, modelado a escala real con tres niveles de detalle.",
            sourceId=None, type="prop", source="Ampliación local de vegetación",
            interactive=False, status="pendiente", dimensions=[], materials=[], lod=[], animations=[],
            blend="", fbx="", thumbnail="", urp="pendiente", hdrp="pendiente",
        ))
