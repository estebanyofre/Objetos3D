"""Registra la revisión de calidad de los lotes PH-1 (paso 15), PR-A (paso 16), PR-B (paso 17), PR-C (paso 19), PR-D/E (paso 20), PR-F (paso 21), PR-G1 (paso 22), PR-G2 (paso 23), PR-H1 (paso 24), PR-H2 (paso 25), PR-K1 (paso 26), PR-K2 (paso 29), PR-K3 (paso 30), PR-L1 a PR-L4 (pasos 32 a 35), PR-J (paso 36), PR-I (paso 37) y el jacarandá rehecho (paso 38).

Uso: blender -b --factory-startup --python tools/record_quality_lotes.py -- <evidencia.json>  (importa los generadores, que usan bpy)
Criterios: Catalogo/registro/CRITERIOS-AAA.md. La revisión es propia, visual en Blender (miniatura, hoja de lote
y vista cercana a 1,65 m) más captura en motor (sala de exhibición, paso 18). "Pasa" no es "aprobado": la
aprobación exige además el recorrido jugable U2 en URP y HDRP.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog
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
import commerce
import street
import avenue
import cityworks
import vehicles
import buildings
import trees

DATE = "2026-11-07"
REVIEW = "visual en Blender (hoja de lote, vista general y primer plano) y captura en HDRP y URP; modelado procedural con texturas fotoescaneadas; falta U2"
PASS, FAIL = "AAA en Blender", "Por debajo de AAA"
BATCHES = {
    "PH-1": dict(ids=sorted(n for n in polyhaven_assets.MAPPING if n not in trees.BUILDERS), folder="paso-15-polyhaven",
                 review="visual en Blender (hoja de lote y vista cercana a 1,65 m) de un fotoescaneo CC0 de Poly Haven; falta U2"),
    "PR-A": dict(ids=sorted(modular.BUILDERS), folder="paso-16-modular",
                 review="visual en Blender (hoja de lote y vista cercana a 1,65 m), modelado procedural con texturas fotoescaneadas; falta U2"),
    "PR-B": dict(ids=sorted(signs.SIGNS), folder="paso-17-senales",
                 review="visual en Blender (hoja de lote y vistas cercanas de 4 señales representativas), láminas propias de 1024 px por celda; falta U2"),
    "PR-C": dict(ids=sorted(roads.BUILDERS), folder="paso-19-vialidad",
                 review="visual en Blender (hojas de lote), módulos de vialidad procedurales con asfalto y hormigón 4K; falta U2"),
    "PR-D/E": dict(ids=sorted(household.BUILDERS), folder="paso-20-cocina-bano", sala="paso-20-cocina-bano",
                   review="visual en Blender (hojas de lote, vista general y primer plano a 0,3–0,9 m) y captura en HDRP; modelado procedural con texturas fotoescaneadas y paneles impresos propios; falta U2"),
    "PR-F": dict(ids=sorted(furniture.BUILDERS), folder="paso-21-mobiliario", sala="paso-21-mobiliario",
                 review="visual en Blender (hojas de lote, vista general y primer plano) y captura en HDRP; modelado procedural con texturas fotoescaneadas; falta U2"),
    "PR-G1": dict(ids=sorted(building.BUILDERS), folder="paso-22-edificio-acceso", sala="paso-22-edificio-acceso",
                  review="visual en Blender (hoja de lote, vista general y primer plano) y captura en HDRP; modelado procedural con texturas fotoescaneadas; falta U2"),
    "PR-G2": dict(ids=sorted(building_services.BUILDERS), folder="paso-23-edificio-servicios", sala="paso-23-edificio-servicios",
                  review="visual en Blender (hojas de lote, vista general y primer plano) y captura en HDRP; modelado procedural con texturas fotoescaneadas; falta U2"),
    "PR-H1": dict(ids=sorted(n for n in neighborhood.BUILDERS if n < 200), folder="paso-24-barrio-cercos", sala="paso-24-barrio-cercos", date="2026-11-08",
                  review="visual en Blender (hoja de lote, vista general y primer plano) y captura en HDRP; modelado procedural con texturas fotoescaneadas y hojas en atlas con recorte alfa; falta U2"),
    "PR-H2": dict(ids=sorted(n for n in neighborhood.BUILDERS if n >= 200), folder="paso-25-barrio-patio", sala="paso-25-barrio-patio", date="2026-11-08",
                  review="visual en Blender (hoja de lote, vista general y primer plano) y captura en HDRP; modelado procedural con texturas fotoescaneadas; falta U2"),
    "PR-K1": dict(ids=sorted(n for n in park.BUILDERS if n < 426), folder="paso-26-parque-senderos", sala="paso-26-parque-senderos", date="2026-11-08",
                  review="visual en Blender (hoja de lote, vista general y primer plano) y captura en HDRP; modelado procedural con texturas fotoescaneadas; falta U2"),
    "PR-K2": dict(ids=sorted(n for n in park.BUILDERS if 426 <= n < 450), folder="paso-29-parque-agua-fauna", sala="paso-29-parque-agua-fauna", date="2026-11-08",
                  review="visual en Blender (hoja de lote, vista general y primer plano) y captura en HDRP y URP; modelado procedural con texturas fotoescaneadas; falta U2"),
    "PR-K3": dict(ids=sorted(n for n in park.BUILDERS if n >= 450), folder="paso-30-parque-juegos", sala="paso-30-parque-juegos", date="2026-11-08",
                  review="visual en Blender (hoja de lote, vista general y primer plano) y captura en HDRP y URP; modelado procedural con texturas fotoescaneadas; falta U2"),
    "PR-L1": dict(ids=sorted(commerce.BUILDERS), folder="paso-32-comercio", sala="paso-39-unity", date="2026-11-08", review=REVIEW),
    "PR-L2": dict(ids=sorted(street.BUILDERS), folder="paso-33-mobiliario-urbano", sala="paso-39-unity", date="2026-11-08", review=REVIEW),
    "PR-L3": dict(ids=sorted(avenue.BUILDERS), folder="paso-34-avenida", sala="paso-39-unity", date="2026-11-08", review=REVIEW),
    "PR-L4": dict(ids=sorted(cityworks.BUILDERS), folder="paso-35-ciudad", sala="paso-39-unity", date="2026-11-08", review=REVIEW),
    "PR-J": dict(ids=sorted(vehicles.BUILDERS), folder="paso-36-vehiculos", sala="paso-39-unity", date="2026-11-08", review=REVIEW),
    "PR-I": dict(ids=sorted(buildings.BUILDERS), folder="paso-37-edificios", sala="paso-39-unity", date="2026-11-08", review=REVIEW),
    "PR-T": dict(ids=sorted(trees.BUILDERS), folder="paso-38-jacaranda", sala="paso-39-unity", date="2026-11-08", review=REVIEW),
}
HOUSE_NOTE = "Modelado procedural con materiales fotoescaneados 2K (ambientCG) y paneles impresos propios de 4096 px; sin marcas comerciales."
PH_NOTE = "Fotoescaneo CC0 a escala real con mapas fotográficos {res}; conversión al estándar del proyecto y LOD0/1/2."
# Observaciones de la revisión visual (las que no figuran usan la nota general del lote).
NOTES = {
    11: "Marco tallado de estética clásica: válido como pieza decorativa, no contemporánea.",
    12: "Globo de vidrio opalino (opaco, conserva su textura); el vidrio transparente usa el material físico del proyecto.",
    32: "Madera con desgaste marcado: biblioteca usada, no nueva.",
    35: "Equipo de audio portátil de estética retro con calcomanía; reconocible y con detalle fotográfico.",
    37: "Cuadro con lámina gris abstracta y vidrio físico.",
    44: "Pintura blanca muy descascarada: vajillero rústico.",
    65: "Pintura azul con desgaste: mesa de luz rústica.",
    106: "Tramo recto de 1,80 m tomado del kit modular de conductos.",
    115: "Tramo recto de 2 m del kit de cañerías: pieza modular simple por naturaleza.",
    169: "Módulo doble de alambrado sin postes de inicio y fin (se encadenan).",
    179: "Ensamble del kit de postes (preset 02) con crucetas y aisladores.",
    183: "Ensamble del kit de postes (preset 01) con transformador.",
    193: "Jacarandá maduro de 19,5 m de alto y 24 m de copa, 312.000 polígonos en LOD0: árbol protagonista, requiere presupuesto en escena.",
    383: "La tapa lleva la palabra WATER en relieve (inglés).",
    437: "Conjunto de seis rocas de 1–2 m: rocalla de 8 × 7 m.",
    450: "Pala con óxido: herramienta usada.",
    487: "Losa y columnas de hormigón 4K, nariz antideslizante y baranda con base de parante; encaja con la escalera 486.",
    488: "Hormigón visto 4K con chaflanes y conos de encofrado.",
    489: "Hormigón visto 4K con chaflanes y conos de encofrado en ambas caras.",
    490: "Ladrillo visto 4K con hiladas horizontales continuas en jambas e intradós; se descartaron dovelas salientes porque repetían la textura dentro de cada pieza.",
    491: "Ladrillo visto 4K con hiladas horizontales en ambos tramos (UV en modo hiladas); se descartó el esquinero saliente.",
    492: "Perfilería de aluminio grafito, vidrio laminado físico y burletes perimetrales.",
    493: "Granito pulido con canto redondeado y goterón inferior.",
    494: "Pendiente de 8,33 %, guardarruedas y doble pasamanos de acero inoxidable con prolongaciones.",
    495: "Zócalo de hormigón, babeta galvanizada, marco de aluminio y doble vidrio con pendiente.",
    425: "Placa de bronce sobre granito con cara inclinada; las letras se ven grabadas (sin relieve geométrico).",
    307: "Tótem de doble faz con mapa propio de 1280 px/m y vidrio protector.",
}
ROAD_MODULES = {321, 322, 323, 324, 329, 330, 331, 332, 235, 236}
ROAD_NOTE = "Asfalto 4K de 2,5 m de muestra (1638 px/m) con demarcación modelada en pintura termoplástica de 3 mm."
NOTES.update({
    323: "Superficie verde en pintura con pictograma de bicicleta y separadores de hormigón.",
    327: "Sesenta baldosas modeladas una a una con juntas de 4 mm y desniveles de ±1,5 mm.",
    328: "Franja táctil de domos de 25 mm apoyada sobre la pendiente.",
    333: "Pieza pequeña (10 cm): cuerpo de plástico y catadióptricos.",
    335: "Bandas blancas como pintura, sin textura retrorreflectiva propia.",
    337: "Doble onda generada por perfil; postes C simplificados como caja.",
    385: "Solo la parte visible desde la calle; la cámara queda enterrada.",
    387: "Bocas y tapas de bronce, gabinete esmaltado con marco de acero.",
})
NOTES.update({
    14: "Dos teclas basculantes con testigo ámbar; placa de 80 × 125 mm.",
    15: "Alojamientos con patas planas en V y tierra (IRAM 2073) recortados en la geometría.",
    24: "Solo la unidad interior; la exterior es city-107 (fotoescaneo).",
    33: "Pantalla apagada (vidrio negro).",
    34: "Leyendas impresas sobre cada botón.",
    47: "Parrillas de hierro fundido con dedos hacia cada quemador; visor del horno opaco.",
    48: "Cavidad visible a través del vidrio con rejilla y resistencias.",
    70: "Teclado latinoamericano con 84 leyendas impresas; pantalla del monitor apagada.",
    79: "Tambor con paletas visible a través del vidrio abombado y burlete.",
    80: "Secarropas de carga frontal (no centrífugo); comparte gabinete con el lavarropas 079.",
    150: "Interfaz de pantalla inventada (Autoservicio) con opciones en español.",
    151: "Equipado con dos patch panels, dos switches, router y 24 cables de parcheo; 91.000 triángulos en LOD0.",
    152: "Puertos con jaula, muesca y contactos; leyendas genéricas SW-24G.",
    154: "Numeración 1–24 alineada con cada conector.",
    62: "Mármol 2K a 1700 px/m; frentes de roble.",
    63: "Tapa de granito con voladizo de 0,30 m para banquetas.",
    72: "Asiento y tapa cerrados; mochila con pulsador de doble descarga.",
    73: "Bacha recortada en la cerámica; monocomando en el borde trasero.",
    78: "Espejo de rugosidad uniforme (sin vetas de la muestra).",
})
NOTES.update({
    19: "Pliegue ondulado irregular con crestas de ~2 cm de radio y sombreado suave; sin barral (es city-020).",
    21: "Malla física semitransparente sin textura.",
    26: "Hogar de ladrillo refractario con parrilla, leños y brasas emisivas.",
    27: "Fuego visible tras el vidrio (leños y brasas emisivas).",
    28: "Tapizado del sillón piloto (029) en versión de tres cuerpos.",
    36: "Pelo de alfombra Carpet012 recalibrado al rango PBR; superficie plana.",
    45: "Pantalla de lino con lámpara emisiva.",
    146: "Asientos de plástico sin perforado.",
    517: "Bolsa con solución y guía de suero.",
    520: "Interior de fieltro acústico, mesa, banqueta y luz visibles por la puerta de vidrio.",
    523: "Rotor trípode con un brazo horizontal cruzando el paso.",
})
NOTES.update({
    81: "Tambor de vidrio curvo, cuatro hojas con perfiles y barras de empuje; techo macizo de 0,26 m.",
    84: "Listado de pisos en relieve con nombres genéricos.",
    85: "Botones con identificación de departamento y teclado en relieve.",
    88: "Puertas abiertas para ver el interior; espejo de fondo y botonera con display.",
    90: "Peldaños y descansos de chapa galvanizada; descansos con ranuras.",
    97: "Etiqueta ABC 5 kg en relieve; esmalte rojo con desgaste leve.",
    99: "Manguera arrollada representada como vueltas concéntricas.",
})
NOTES.update({
    110: "Parte activa sin envolvente: bobinas, núcleo y barras de cobre a la vista.",
    123: "Vidrio de revolución continuo con costillas y anillos; sin paños facetados.",
    127: "Travertino 2K en placas trabadas con hiladas horizontales (UV en modo hiladas).",
    130: "Alvéolos recortados de punta a punta.",
    148: "Productos genéricos sin marcas: latas y paquetes de color liso.",
    160: "Nombre y número inventados (TORRE NORTE 1250).",
})
NOTES.update({
    172: "Reutiliza el medidor de luz de city-109 dentro del nicho del pilar; número de casa inventado (1450).",
    174: "Número inventado (1450).",
    180: "Tramo de 8 m modelado a 0,5 m del piso para ubicarlo entre postes en el juego.",
    192: "Plantas florales fotoescaneadas de Poly Haven (gazania, vinca y ursinia), las mismas del puesto de flores.",
    195: "Planta procedural: unas 9000 hojas en atlas LeafSet024 con recorte alfa sobre ramas con corteza; LOD por raleo de hojas.",
    196: "Planta procedural: unas 22.000 hojas en atlas LeafSet022 con recorte alfa; tallos visibles en la base; LOD por raleo de hojas.",
})
NOTES.update({
    200: "Pileta enterrada mostrada como bloque de corte (terreno a la vista) para ubicarla en el juego; el agua es una lámina transparente.",
    212: "Nombre inventado en la plaquita (TOBY).",
    213: "Alimento balanceado modelado grano por grano (140 croquetas).",
    221: "El pitosporo es el mismo generador del arbusto city-195, a escala 0,52.",
    231: "Leyenda genérica SEGURIDAD, sin marcas.",
    233: "Teléfono público genérico, sin marca de operador.",
})
NOTES.update({
    401: "Leyenda genérica PARQUE MUNICIPAL.",
    410: "Reemplaza el banco de Poly Haven descartado en el paso 15 (era de interior).",
    417: "Exterior del módulo con puertas cerradas; el interior no está modelado.",
    419: "Enredadera procedural con hojas en atlas LeafSet024 y recorte alfa.",
    420: "El panel interpretativo usa una lámina del atlas de cartelería informativa.",
})
NOTES.update({
    426: "Obra inventada (FORMA Y VIENTO), sin autor real.",
    428: "Plantas procedurales con hojas en atlas LeafSet022 y LeafSet024 con recorte alfa.",
    429: "Flores fotoescaneadas de Poly Haven y pitosporo procedural en el centro.",
    430: "Rosales procedurales: tallos, hojas en atlas y flores de pétalos modelados; variedades de rosa reales en las plaquitas.",
    431: "Agua como lámina transparente sobre fondo de tierra; rocas procedurales con textura Rock060.",
    434: "La lámina de agua es estática (sin animación de flujo).",
    436: "Arco rebajado de 3 m con dovelas en relieve y sillares Bricks100.",
    442: "Sin abejas modeladas.",
})
NOTES.update({
    454: "Cortacésped genérico, sin marca.",
    455: "Sopladora genérica, sin marca.",
    459: "Display con texto en relieve; programador genérico, sin marca.",
    464: "Las lámparas no emiten luz en el motor (filamento con material de difusor); el juego debe agregar las luces.",
    466: "Celdas y barras colectoras en relieve sobre vidrio oscuro; sin marca.",
    479: "Arena con relieve procedural y textura Ground054.",
    480: "El carro está estacionado cerca del tope; no tiene animación de recorrido.",
})
# Corregidos por la revisión humana del catálogo (paso 28): la evidencia vigente son los renders "después".
REVISED = {
    22: "Revisión humana (paso 28): las grapas de amure se soldaron al dorso del marco; antes quedaban separadas de la reja.",
    139: "Revisión humana (paso 28): rediseñada como compactadora vertical (enfardadora) con cabezal de prensa, cilindro, puertas de carga y expulsión, tablero y grupo hidráulico; la versión anterior no se correspondía con un equipo real.",
    140: "Revisión humana (paso 28): el balde de residuos atravesaba el bastidor; ahora la bolsa entra por un aro abierto con el borde doblado.",
    141: "Revisión humana (paso 28): se quitó el cable naranja suelto que no conectaba con la máquina.",
    522: "Revisión humana (paso 28): la tapa se apoya sobre el cuerpo y baja hacia el orador, con el tope de papel de ese lado; el micrófono sale del lado alto y apunta al orador.",
    523: "Revisión humana (paso 28): molinete trípode al costado del gabinete, con eje a 45° y brazos en cono de 45°; el superior queda horizontal cruzando el paso.",
    94: "Revisión humana (paso 28): la plataforma atravesaba la escalera y las barras flotaban; ahora está estacionada al pie, el riel baja en horizontal y las barras pivotan desde el carro.",
    98: "Revisión humana (paso 28): manguera chata continua plegada en serpentina, conectada a una válvula angular con alimentación desde arriba; antes eran tramos sueltos.",
    110: "Revisión humana (paso 28): bastidor con parantes, barras de cobre sobre aisladores y cartel colgado del bastidor; antes flotaban.",
    204: "Revisión humana (paso 28): boca en arco con portal de barro y puerta colocada, y chimenea con collarín y sombrerete; antes la puerta flotaba y la boca quedaba rota.",
    231: "Revisión humana (paso 28): el alféizar era una losa a media altura; ahora es un marco perimetral sobre el antepecho.",
    422: "Revisión humana (paso 28): los pasamanos de la escalera flotaban; ahora tienen parantes apoyados en las zancas.",
    423: "Revisión humana (paso 28): la horquilla flotaba al costado de la rótula; ahora se une con un travesaño y sostiene el cuerpo con pernos.",
}
# Segunda vuelta de la revisión humana (paso 29): evidencia en paso-29-parque-agua-fauna/revision-humana.
REVISED.update({
    169: "Revisión humana (paso 29): la malla se veía negra; el glTF de Poly Haven marca alfa sobre un JPG sin canal alfa y publica la opacidad aparte (wire_alpha), que ahora se usa.",
    173: "Revisión humana (paso 29): la puerta giraba hacia adentro del muro; ahora está cerrada en reposo y tiene animación de apertura de 105° hacia afuera.",
    429: "Revisión humana (paso 29): los ladrillos de borde mostraban varios ladrillos de la textura de pared en cada pieza; ahora son ladrillos macizos de terracota.",
    441: "Revisión humana (paso 29): las cañas atravesaban la pared y los ladrillos flotaban; ahora quedan dentro del compartimiento y apoyados en el estante.",
})
REVISED_FOLDER = {169: "paso-29-parque-agua-fauna", 173: "paso-29-parque-agua-fauna", 429: "paso-29-parque-agua-fauna", 441: "paso-29-parque-agua-fauna"}
# Tercera vuelta (paso 31): evidencia en paso-31-revision-humana/despues.
REVISED.update({
    122: "Revisión humana (paso 31): el zócalo de hormigón era macizo; ahora es un brocal hueco alrededor del vano.",
    384: "Revisión humana (paso 31): la rejilla estaba superpuesta al asfalto; ahora va en el hueco del marco sobre una cámara de hormigón.",
    385: "Revisión humana (paso 31): la boca era un bloque negro superpuesto y la rejilla quedaba coplanar con la cuneta (titilaba); ahora la boca abre a una cámara hueca y la rejilla va en su vano.",
})
REVISED_FOLDER.update({122: "paso-31-revision-humana", 384: "paso-31-revision-humana", 385: "paso-31-revision-humana"})
REVISED_SUBFOLDER = {122: "despues", 384: "despues", 385: "despues"}
NOTES.update({
    35: "Equipo de audio portátil de estética retro con calcomanía; reconocible y con detalle fotográfico. Paso 29: la rejilla de los parlantes usa la opacidad real de Poly Haven (speakers_opacity).",
    107: "Paso 29: la rejilla usa su difuso real (02_diff) y la opacidad de Poly Haven; el glTF enlazaba la opacidad como color.",
})
# Fallas detectadas después de la revisión visual (paso 18).
FAILS = {}
# Paso 38: city-193 (jacarandá de 3,86 M triángulos de Poly Haven) se rehízo procedural en tools/trees.py.
SIGN_NOTE = "Lámina impresa propia sobre chapa con canto real, poste galvanizado de 60 mm con abrazaderas y bulones; ≥1024 px/m."


def main():
    path = catalog.CATALOG / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}
    evidence = []
    for batch, info in BATCHES.items():
        for number in info["ids"]:
            asset = by_id[f"city-{number:03}"]
            if asset["status"] == "pendiente":
                continue
            if batch == "PH-1":
                note = PH_NOTE.format(res=polyhaven_assets.MAPPING[number][1].upper())
            elif batch == "PR-B":
                note = SIGN_NOTE
            elif batch == "PR-C":
                note = ROAD_NOTE if number in ROAD_MODULES else ""
            elif batch in ("PR-D/E", "PR-F", "PR-G1", "PR-G2", "PR-H1", "PR-H2", "PR-K1", "PR-K2", "PR-K3", "PR-L1", "PR-L2", "PR-L3", "PR-L4", "PR-J", "PR-I", "PR-T"):
                note = HOUSE_NOTE
            else:
                note = ""
            note = " ".join(n for n in (note, NOTES.get(number, "")) if n)
            folder = f"registro/evidencias/{info['folder']}"
            files = [f"{folder}/revision/{asset['id']}-general.png", f"{folder}/revision/{asset['id']}-cerca.png",
                     f"registro/evidencias/{info.get('sala', 'paso-18-sala')}/sala-HDRP/{asset['id']}.png",
                     f"registro/evidencias/{info.get('sala', 'paso-18-sala')}/sala-URP/{asset['id']}.png"]
            date = info.get("date", DATE)
            if number in REVISED:
                after = "registro/evidencias/" + REVISED_FOLDER.get(number, "paso-28-revision-humana")
                renders = REVISED_SUBFOLDER.get(number, "revision-humana" if number in REVISED_FOLDER else "despues")
                files = [f"{after}/{renders}/{asset['id']}-general.png", f"{after}/{renders}/{asset['id']}-cerca.png",
                         f"{after}/sala-HDRP/{asset['id']}.png", f"{after}/sala-URP/{asset['id']}.png"]
                note = " ".join(n for n in (note, REVISED[number]) if n)
                date = "2026-11-08"
            files = [f for f in files if (catalog.CATALOG / f).exists()]
            ok = number not in FAILS
            asset["quality"] = {"level": PASS if ok else FAIL, "reviewed": True, "review": info["review"], "date": date,
                                "result": "Pasa" if ok else "No pasa", "notes": note if ok else FAILS[number] + " " + note,
                                "batch": batch, "evidence": files}
            evidence.append({"id": asset["id"], "name": asset["name"], **asset["quality"]})
    catalog.save(manifest)
    Path(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv[1]).write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    print(len(evidence), "registrados")


if __name__ == "__main__":
    main()
