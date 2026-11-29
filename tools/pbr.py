"""Biblioteca común de materiales PBR fotoescaneados (CC0) para todos los generadores.

- LIBRARY define cada material: textura de origen, medida real de la muestra y ajustes.
- process_all() convierte las descargas en mapas finales dentro de Catalogo/textures/<slug>/
  (color base, normal OpenGL, rugosidad, metalicidad, oclusión y mapas empaquetados para Unity).
- get(slug) crea el material de Blender conectado a esos mapas.
- finalize_scene() aplica modificadores, genera UV a escala real (1 unidad = 1 m) y crea LOD1/LOD2.
"""
import hashlib
import json
import random
import zlib
from pathlib import Path

import bpy
import bmesh
import numpy as np
from vehicle_finish_specs import library_entries

ROOT = Path(__file__).resolve().parent.parent
DOWNLOADS = ROOT / "descargas" / "ambientcg"
TEXTURES = ROOT / "Catalogo" / "textures"

# size: medida real (m) que cubre la textura completa en U y V. "estimada" cuando ambientCG no la publica.
LIBRARY = {
    "roble_natural":     dict(name="Roble natural", src="Wood049", res=4096, size=(.8, .8), normal_strength=.40, rough_mean=.50),
    "roble_dorado":      dict(name="Roble dorado satinado", src="Wood048", res=2048, size=(.8, .8), normal_strength=.45, rough_mean=.45),
    "roble_claro":       dict(name="Roble claro satinado", src="Wood095", res=2048, size=(.8, .8), normal_strength=.60, estimated=True, rough_mean=.45),
    "nogal":             dict(name="Nogal oscuro satinado", src="Wood060", res=2048, size=(.8, .8), normal_strength=.35, estimated=True, rough_mean=.42),
    "contrachapado":     dict(name="Contrachapado de abedul", src="Wood061", res=2048, size=(.8, .8), normal_strength=.50, estimated=True, rough_mean=.60, tint=(.58, .45, .33)),
    "tapizado_pizarra":  dict(name="Tapizado azul pizarra", src="Fabric086", res=2048, size=(.3, .3), estimated=True, tint=(.061, .090, .122)),  # sRGB 70,85,98
    "tapizado_vivo":     dict(name="Vivo de tapizado", src="Fabric086", res=2048, size=(.3, .3), estimated=True, tint=(.026, .038, .048)),  # sRGB 45,55,62
    "lino_blanco":       dict(name="Lino blanco cálido", src="Fabric066", res=2048, size=(.4, .4), tint=(.56, .53, .46), ratio_max=1.45),  # sRGB ~197,193,181
    "lino_grafito":      dict(name="Lino grafito", src="Fabric066", res=2048, size=(.4, .4), tint=(.045, .052, .058)),  # sRGB 60,64,68
    "revoque":           dict(name="Revoque mineral", src="Plaster001", res=4096, size=(2.0, 2.0), normal_strength=.45, estimated=True, tint=(.62, .60, .55)),
    "hormigon":          dict(name="Hormigón claro", src="Concrete034", res=4096, size=(1.1, .55), normal_strength=.80),
    "acero_grafito":     dict(name="Aluminio lacado grafito", src="Metal034", res=2048, size=(1.0, 1.0), wear=(.25, .20), estimated=True, tint=(.034, .037, .041), metallic=0.0, rough_mean=.42),  # sRGB 52,54,57
    "acero_cepillado":   dict(name="Acero inoxidable cepillado", src="Metal009", res=2048, size=(1.0, 1.0), estimated=True, tint=(.56, .57, .58)),  # sRGB ~196
    "acero_galvanizado": dict(name="Acero galvanizado", src="Metal037", res=2048, size=(.6, .6), estimated=True, tint=(.50, .51, .52)),  # sRGB ~188
    "pintura_antracita": dict(name="Pintura en polvo antracita", src="Metal034", res=2048, size=(1.0, 1.0), wear=(.80, .45), estimated=True, tint=(.040, .048, .054), metallic=0.0, rough_mean=.55),  # RAL 7016
    "esmalte_rojo":      dict(name="Esmalte rojo", src="Metal034", res=2048, size=(1.0, 1.0), wear=(.60, .45), estimated=True, tint=(.497, .013, .006), metallic=0.0, rough_mean=.38),  # RAL 3020
    "esmalte_azul":      dict(name="Esmalte azul", src="Metal034", res=2048, size=(1.0, 1.0), wear=(.60, .45), estimated=True, tint=(.006, .104, .262), metallic=0.0, rough_mean=.38),  # RAL 5017
    "esmalte_amarillo":  dict(name="Esmalte amarillo", src="Metal034", res=2048, size=(1.0, 1.0), wear=(.60, .45), estimated=True, tint=(.80, .46, .010), metallic=0.0, rough_mean=.38),  # RAL 1023
    "esmalte_blanco":    dict(name="Esmalte blanco cálido", src="Metal034", res=2048, size=(1.0, 1.0), wear=(.65, .40), estimated=True, tint=(.74, .73, .68), metallic=0.0, rough_mean=.40, ratio_max=1.3),  # RAL 9016 sin quemar
    "caucho":            dict(name="Caucho negro", src="Rubber001", res=2048, size=(.75, .75), metallic=0.0, tint=(.036, .037, .039), ratio_max=1.6),  # sRGB ~45 de media
    "madera_exterior":   dict(name="Madera exterior tratada", src="Wood062", res=2048, size=(.8, .8), estimated=True),
    # Paso 16: lotes procedurales. Medidas de muestra publicadas por ambientCG (cm) o estimadas por el tamaño de sus piezas.
    "ladrillo_visto":    dict(name="Ladrillo visto rojo", src="Bricks051", res=4096, size=(1.25, 1.25), upright=True, normal_strength=.85),
    "ladrillo_viejo":    dict(name="Ladrillo envejecido", src="Bricks097", res=4096, size=(2.0, 1.0), upright=True, estimated=True),  # muestra 2:1
    "marmol":            dict(name="Mármol blanco veteado", src="Marble012", res=2048, size=(1.2, 1.2), estimated=True),
    "granito":           dict(name="Granito gris pulido", src="Granite002A", res=2048, size=(.8, .8), estimated=True),
    "terrazo":           dict(name="Terrazo de granulado mixto", src="Terrazzo013", res=2048, size=(.8, .8), estimated=True),
    "azulejo_blanco":    dict(name="Azulejo blanco de 25 cm", src="Tiles107", res=2048, size=(1.0, 1.0), upright=True, tint=(.66, .66, .64), ratio_max=1.15),  # sRGB ~215; el original medía 248
    "plastico_blanco":   dict(name="Plástico blanco texturado", src="Plastic010", res=2048, size=(.5, .5), estimated=True, tint=(.60, .60, .59), ratio_max=1.25),  # sRGB ~203
    "asfalto":           dict(name="Asfalto con uso", src="Asphalt033", res=4096, size=(2.5, 2.5)),
    "hormigon_vereda":   dict(name="Hormigón de vereda", src="Concrete049", res=4096, size=(1.1, 1.1)),
    "adoquin":           dict(name="Adoquín de hormigón", src="PavingStones138", res=4096, size=(1.25, 2.5)),
    # Paso 19: vialidad.
    "pintura_vial":      dict(name="Pintura vial termoplástica blanca", src="Concrete049", res=2048, size=(1.1, 1.1), estimated=True, tint=(.62, .62, .60), ratio_max=1.2, rough_mean=.62, normal_strength=.6),  # sRGB ~205
    "pintura_vial_amarilla": dict(name="Pintura vial termoplástica amarilla", src="Concrete049", res=2048, size=(1.1, 1.1), estimated=True, tint=(.70, .45, .03), ratio_max=1.2, rough_mean=.62, normal_strength=.6),
    "pintura_vial_verde": dict(name="Pintura vial verde de ciclovía", src="Concrete049", res=2048, size=(1.1, 1.1), estimated=True, tint=(.05, .22, .09), ratio_max=1.3, rough_mean=.65, normal_strength=.6),
    "plastico_naranja":  dict(name="Polietileno naranja de seguridad", src="Plastic010", res=2048, size=(.5, .5), estimated=True, tint=(.80, .16, .02), ratio_max=1.2),  # RAL 2009
    "fundicion":         dict(name="Hierro fundido oxidado", src="Metal028", res=2048, size=(.6, .6), estimated=True, tint=(.055, .052, .048), metallic=0.0, rough_mean=.62, wear=(.5, 0.0)),  # óxido oscuro dieléctrico, sRGB ~66
    "bronce":            dict(name="Bronce fundido", src="Metal034", res=2048, size=(1.0, 1.0), estimated=True, tint=(.56, .37, .19), wear=(.35, 0.0)),  # sRGB ~196,164,121
    # Paso 20 (lote PR-D/E): cerámica sanitaria, electrodomésticos y muebles de cocina.
    "ceramica_sanitaria": dict(name="Cerámica sanitaria esmaltada blanca", src="Porcelain001", res=2048, size=(.6, .6), estimated=True, tint=(.72, .72, .70), ratio_max=1.12, rough_mean=.07, normal_strength=.35),  # sRGB ~222
    "vidrio_negro":      dict(name="Vidrio templado negro", src="Porcelain003", res=2048, size=(.6, .6), estimated=True, tint=(.017, .017, .018), ratio_min=.85, ratio_max=1.15, rough_mean=.05, normal_strength=.15),  # sRGB ~34; la muestra es casi uniforme salvo brillos
    "plastico_negro":    dict(name="Plástico negro satinado", src="Plastic010", res=2048, size=(.5, .5), estimated=True, tint=(.022, .022, .023), ratio_max=1.3, rough_mean=.42, normal_strength=.5),  # sRGB ~41
    "plastico_blanco_liso": dict(name="Plástico blanco liso (ABS)", src="Porcelain001", res=2048, size=(.5, .5), estimated=True, tint=(.66, .66, .64), ratio_max=1.12, rough_mean=.28, normal_strength=.25),  # sRGB ~214
    "plastico_azul":     dict(name="Plástico azul de cable", src="Plastic010", res=2048, size=(.5, .5), estimated=True, tint=(.02, .12, .40), ratio_max=1.2, rough_mean=.38),
    "cromo":             dict(name="Cromo pulido", src="Metal009", res=2048, size=(1.0, 1.0), estimated=True, tint=(.62, .62, .63), metallic=1.0, rough_mean=.06, normal_strength=.12),  # sRGB ~206
    "laca_blanca":       dict(name="Laca blanca semimate de mueble", src="Porcelain001", res=2048, size=(.8, .8), estimated=True, tint=(.64, .64, .62), ratio_max=1.12, rough_mean=.32, normal_strength=.25),  # sRGB ~211
    "esmalte_electro":   dict(name="Chapa esmaltada blanca de electrodoméstico", src="Porcelain001", res=2048, size=(.8, .8), estimated=True, tint=(.70, .70, .69), ratio_max=1.12, rough_mean=.16, normal_strength=.3),  # sRGB ~219
    "inox_electro":      dict(name="Acero inoxidable satinado de electrodoméstico", src="Metal009", res=2048, size=(.6, .6), estimated=True, tint=(.60, .60, .61), ratio_min=.82, ratio_max=1.15, metallic=1.0, rough_mean=.30, normal_strength=.35),  # sRGB ~203, veta fina sin rayas oscuras
    "pintura_equipo":    dict(name="Chapa pintada negra texturada (equipos)", src="Metal034", res=2048, size=(.6, .6), estimated=True, tint=(.030, .032, .035), metallic=0.0, rough_mean=.48, wear=(.15, 0.0), ratio_max=1.4),  # RAL 9005 texturado, sRGB ~48
    # Paso 21 (lote PR-F): alfombra, fieltro acústico y vinilo sanitario.
    "alfombra":          dict(name="Alfombra de pelo azul grisáceo", src="Carpet012", res=2048, size=(.5, .5), estimated=True, tint=(.045, .055, .075), ratio_min=.55, ratio_max=1.7),  # la muestra tenía 20 % de píxeles bajo 30 sRGB
    "fieltro_gris":      dict(name="Fieltro acústico gris", src="Fabric034", res=2048, size=(.4, .4), estimated=True, tint=(.16, .165, .17), ratio_max=1.4),  # sRGB ~112
    "fieltro_azul":      dict(name="Fieltro acústico azul petróleo", src="Fabric034", res=2048, size=(.4, .4), estimated=True, tint=(.035, .085, .11), ratio_max=1.4),
    "vinilo_turquesa":   dict(name="Vinilo sanitario turquesa", src="Plastic010", res=2048, size=(.5, .5), estimated=True, tint=(.03, .20, .22), ratio_max=1.25, rough_mean=.45, normal_strength=.6),
    "esmalte_rojo_liso": dict(name="Esmalte rojo de equipo contra incendio", src="Metal034", res=2048, size=(1.0, 1.0), wear=(.18, 0.0), estimated=True, tint=(.497, .013, .006), metallic=0.0, rough_mean=.30),  # RAL 3000/3020 sin rayones
    # Paso 23 (lote PR-G2): revestimiento de travertino.
    "travertino":        dict(name="Travertino crema apomazado", src="Travertine009", res=2048, size=(1.0, 1.0), estimated=True, upright=True, rough_mean=.45, normal_strength=.6),
    # Paso 24 (lote PR-H1): hojas en atlas con recorte alfa (UV propias del atlas), tierra, corteza, terracota y herrería.
    "hoja_ligustrina":   dict(name="Hoja de ligustrina", src="LeafSet022", res=2048, size=(1, 1), alpha_clip=True, double_sided=True, tint=(.040, .085, .016), ratio_min=.6, ratio_max=1.5, rough_mean=.52, normal_strength=.6),  # verde oscuro brillante, sRGB ~(56,82,33)
    "hoja_pitosporo":    dict(name="Hoja de pitosporo", src="LeafSet024", res=2048, size=(1, 1), alpha_clip=True, double_sided=True, tint=(.055, .115, .026), ratio_min=.6, ratio_max=1.5, rough_mean=.58, normal_strength=.6),
    "tierra":            dict(name="Tierra negra de jardín", src="Ground048", res=2048, size=(1.0, 1.0), estimated=True, ratio_min=.45, ratio_max=1.9, tint=(.040, .028, .019)),  # la muestra es muy oscura: se sube a sRGB ~(56,47,39)
    "corteza":           dict(name="Corteza de arbusto", src="Bark012", res=2048, size=(.5, .5), estimated=True, tint=(.075, .060, .045), ratio_min=.45, ratio_max=1.7),
    "follaje_sombra":    dict(name="Ramaje interior en sombra", src="Bark012", res=2048, size=(.5, .5), estimated=True, tint=(.026, .034, .016), ratio_min=.7, ratio_max=1.4, rough_mean=.85),
    "terracota":         dict(name="Teja cerámica de terracota", src="Clay005", res=2048, size=(.6, .6), estimated=True, tint=(.36, .095, .042), ratio_min=.75, ratio_max=1.35, rough_mean=.62, normal_strength=.7),  # sRGB ~(161,87,58), teja cocida
    "herreria_negra":    dict(name="Herrería pintada negro satinado", src="Metal034", res=2048, size=(1.0, 1.0), estimated=True, tint=(.028, .029, .031), metallic=0.0, rough_mean=.40, wear=(.22, .06), ratio_max=1.4),  # sRGB ~46
    "plastico_beige":    dict(name="Polietileno tricapa beige", src="Plastic010", res=2048, size=(.5, .5), estimated=True, tint=(.52, .45, .32), ratio_min=.8, ratio_max=1.2, rough_mean=.45),  # sRGB ~(191,179,154)
    "chapa_prepintada":  dict(name="Chapa prepintada blanca", src="Metal034", res=2048, size=(1.0, 1.0), estimated=True, tint=(.68, .68, .66), metallic=0.0, rough_mean=.35, wear=(.20, 0.0), ratio_min=.85, ratio_max=1.15),  # sRGB ~216
    # Paso 25 (lote PR-H2): venecitas de pileta, lonas, barro de horno, plástico verde y alimento balanceado.
    "venecita":          dict(name="Venecitas celestes de pileta", src="Tiles067", res=2048, size=(.6, .6), estimated=True, rough_mean=.12, normal_strength=.8),
    "lona_azul":         dict(name="Lona acrílica azul marino", src="Fabric066", res=2048, size=(.4, .4), estimated=True, tint=(.030, .060, .150), ratio_max=1.4),
    "lona_cruda":        dict(name="Lona de algodón cruda", src="Fabric066", res=2048, size=(.4, .4), estimated=True, tint=(.50, .44, .33), ratio_max=1.35),
    "lona_verde":        dict(name="Lona acrílica verde inglés", src="Fabric066", res=2048, size=(.4, .4), estimated=True, tint=(.035, .110, .065), ratio_max=1.4),
    "barro":             dict(name="Barro con paja alisado", src="Clay005", res=2048, size=(.8, .8), estimated=True, tint=(.27, .17, .10), ratio_min=.6, ratio_max=1.5, rough_mean=.85),
    "plastico_verde":    dict(name="Polietileno verde de contenedor", src="Plastic010", res=2048, size=(.5, .5), estimated=True, tint=(.030, .170, .060), ratio_min=.8, ratio_max=1.25, rough_mean=.50),
    "ceniza":            dict(name="Ceniza de parrilla", src="Concrete034", res=2048, size=(.6, .6), estimated=True, tint=(.11, .105, .10), ratio_min=.6, ratio_max=1.6, rough_mean=.95, normal_strength=.5),
    "bolsa_residuos":    dict(name="Bolsa de residuos de polietileno negro", src="Plastic010", res=2048, size=(.3, .3), estimated=True, tint=(.024, .024, .026), ratio_max=1.3, rough_mean=.62, normal_strength=.4),
    "alimento":          dict(name="Alimento balanceado", src="Clay005", res=2048, size=(.2, .2), estimated=True, tint=(.24, .12, .05), ratio_min=.6, ratio_max=1.5, rough_mean=.75),
    # Paso 26 (lote PR-K1): césped, grava de sendero, soga y plástico marrón de orgánicos.
    "cesped":            dict(name="Césped", src="Grass004", res=2048, size=(1.0, 1.0), estimated=True, ratio_min=.5, ratio_max=1.7, rough_mean=.85),
    "grava":             dict(name="Grava gris de sendero", src="Gravel041", res=2048, size=(1.0, 1.0), estimated=True, ratio_min=.45, ratio_max=1.6),
    "soga":              dict(name="Soga de cáñamo", src="Rope001", res=2048, size=(.12, .12), estimated=True, metallic=0.0, rough_mean=.8),
    "plastico_marron":   dict(name="Polietileno marrón de contenedor", src="Plastic010", res=2048, size=(.5, .5), estimated=True, tint=(.13, .065, .03), ratio_min=.8, ratio_max=1.25, rough_mean=.50),
    # Paso 29 (lote PR-K2): sillares de piedra, roca, caña de bambú y pétalos.
    "sillar_piedra":     dict(name="Sillares de piedra arenisca", src="Bricks100", res=2048, size=(2.0, 1.0), estimated=True, upright=True, rough_mean=.75),
    "roca":              dict(name="Roca gris", src="Rock060", res=2048, size=(1.5, 1.5), estimated=True, ratio_min=.5, ratio_max=1.7),
    "bambu":             dict(name="Caña de bambú", src="Bamboo001B", res=2048, size=(.5, .5), estimated=True),
    "petalo_rojo":       dict(name="Pétalo de rosa roja", src="Fabric066", res=2048, size=(.15, .15), estimated=True, tint=(.30, .012, .025), ratio_min=.75, ratio_max=1.4, rough_mean=.55, normal_strength=.3),
    "petalo_blanco":     dict(name="Pétalo blanco rosado", src="Fabric066", res=2048, size=(.15, .15), estimated=True, tint=(.68, .52, .55), ratio_max=1.25, rough_mean=.55, normal_strength=.3),
    # Paso 30 (lote PR-K3): arena y pinturas en polvo de gimnasio y juegos al aire libre.
    "arena":             dict(name="Arena de arenero", src="Ground054", res=2048, size=(1.5, 1.5), estimated=True, ratio_min=.6, ratio_max=1.5),
    "pintura_verde":     dict(name="Pintura en polvo verde (equipamiento de plaza)", src="Metal034", res=2048, size=(1.0, 1.0), estimated=True, tint=(.040, .220, .055), metallic=0.0, rough_mean=.40, wear=(.25, .10), ratio_min=.8, ratio_max=1.3),
    "pintura_amarilla":  dict(name="Pintura en polvo amarilla (equipamiento de plaza)", src="Metal034", res=2048, size=(1.0, 1.0), estimated=True, tint=(.78, .50, .02), metallic=0.0, rough_mean=.40, wear=(.25, .10), ratio_min=.8, ratio_max=1.25),
    # Paso 32 (lote PR-L1): frutas, pan, cartón y envases del comercio.
    "fruta_roja":        dict(name="Cáscara de manzana roja", src="Plastic010", res=2048, size=(.12, .12), estimated=True, tint=(.36, .03, .025), ratio_min=.7, ratio_max=1.4, rough_mean=.35, normal_strength=.25),
    "fruta_naranja":     dict(name="Cáscara de naranja", src="Porcelain003", res=2048, size=(.10, .10), estimated=True, tint=(.78, .30, .03), ratio_min=.75, ratio_max=1.3, metallic=0.0, rough_mean=.45, normal_strength=.6),
    "fruta_amarilla":    dict(name="Cáscara de limón", src="Porcelain003", res=2048, size=(.10, .10), estimated=True, tint=(.80, .62, .06), ratio_min=.75, ratio_max=1.3, metallic=0.0, rough_mean=.45, normal_strength=.6),
    "fruta_verde":       dict(name="Cáscara de manzana verde", src="Plastic010", res=2048, size=(.12, .12), estimated=True, tint=(.30, .50, .08), ratio_min=.7, ratio_max=1.4, rough_mean=.35, normal_strength=.25),
    "pan":               dict(name="Corteza de pan horneado", src="Clay005", res=2048, size=(.25, .25), estimated=True, tint=(.55, .28, .09), ratio_min=.6, ratio_max=1.6, rough_mean=.70),
    "carton":            dict(name="Cartón corrugado", src="Fabric034", res=2048, size=(.30, .30), estimated=True, tint=(.50, .36, .20), ratio_min=.8, ratio_max=1.25, rough_mean=.85, normal_strength=.2),
    "plastico_rojo":     dict(name="Polipropileno rojo", src="Plastic010", res=2048, size=(.5, .5), estimated=True, tint=(.45, .03, .03), ratio_min=.8, ratio_max=1.25, rough_mean=.45),
    "fiambre":           dict(name="Fiambre cocido", src="Clay005", res=2048, size=(.15, .15), estimated=True, tint=(.62, .30, .27), ratio_min=.7, ratio_max=1.4, rough_mean=.40),
    # Paso 38: jacarandá procedural (reemplaza el fotoescaneo de 3,86 M triángulos).
    "flor_jacaranda":    dict(name="Racimo de flores de jacarandá", src="LeafSet022", res=2048, size=(1, 1), alpha_clip=True, double_sided=True, tint=(.30, .17, .58), ratio_min=.5, ratio_max=1.6, rough_mean=.60, normal_strength=.4),
    "espejo":            dict(name="Espejo de plata", src="Metal009", res=2048, size=(1.0, 1.0), estimated=True, tint=(.80, .80, .80), ratio_min=.97, ratio_max=1.03, metallic=1.0, rough_mean=.02, rough_flat=True, normal_strength=0.0),  # sRGB ~231 (metal)
    # Plantas fotoescaneadas de Poly Haven: usan sus propias UV (keep_uv) y mapas arm (R oclusión, G rugosidad, B metal).
    "planta_gazania":    dict(name="Gazania (Poly Haven)", polyhaven="flower_gazania", res=2048, size=(1, 1), double_sided=True),
    "planta_ursinia":    dict(name="Ursinia (Poly Haven)", polyhaven="flower_ursinia", res=2048, size=(1, 1), double_sided=True),
    "planta_vinca":      dict(name="Vinca (Poly Haven)", polyhaven="periwinkle_plant", res=2048, size=(1, 1), double_sided=True),
    "planta_suculenta":  dict(name="Suculenta en maceta (Poly Haven)", polyhaven="potted_plant_04", res=2048, size=(1, 1), double_sided=True),
    # Atlas generado por tools/print_atlas.py (paso 11): no se reprocesa desde descargas. 512 px por tapa de 0,28 m.
    # Paso 17: atlas de señalética generados por tools/signs_atlas.py (1024 px por celda de 4 × 4).
    "senales_viales":    dict(name="Láminas de señalización vial", generated=True, res=4096, size=(4, 4)),
    "senales_info":      dict(name="Láminas de cartelería informativa", generated=True, res=4096, size=(4, 4)),
    "paneles_electro":   dict(name="Paneles impresos de electrodomésticos", generated=True, res=4096, size=(4, 4)),
    "impresos":          dict(name="Impresos (revistas y diarios)", generated=True, res=2048, size=(1.12, 1.12)),
    # Paso 45: calcos translúcidos de suciedad de fachada (tools/grime_atlas.py), con UV propia y mezcla por alfa.
    "suciedad_fachada":  dict(name="Suciedad y chorreaduras de fachada", generated=True, res=2048, size=(4, 4), alpha_blend=True),
    "auto_polvo_zocalo": dict(name="Polvo de carretera", generated=True, res=2048, size=(2, .40), alpha_blend=True),
}
POLYHAVEN = ROOT / "descargas" / "polyhaven"
# Materiales externos ya convertidos (modelos fotoescaneados del lote PH-1, tools/polyhaven_assets.py):
# cada carpeta trae material.json y no se reprocesa desde descargas.
for _meta in sorted(TEXTURES.glob("*/material.json")):
    LIBRARY.setdefault(_meta.parent.name, json.loads(_meta.read_text(encoding="utf-8")))
# Materiales físicos sin textura (se registran como tales).
LIBRARY.update(library_entries())

PLAIN = {
    "vidrio":      dict(name="Vidrio float incoloro", color=(.92, .95, .95), roughness=.03, transmission=1.0, alpha=.18),
    "vidrio_gris": dict(name="Vidrio laminado gris azulado", color=(.55, .65, .68), roughness=.05, transmission=1.0, alpha=.28),
    "vidrio_ambar": dict(name="Vidrio ámbar de botella retornable", color=(.23,.085,.022), roughness=.08, transmission=.94, alpha=.42),
    "difusor":     dict(name="Difusor de policarbonato", color=(1.0, .86, .62), roughness=.35, emission=6.0),
    "difusor_frio": dict(name="Difusor LED blanco frío", color=(.92, .96, 1.0), roughness=.35, emission=4.0),
    "led_verde":   dict(name="LED verde", color=(.10, 1.0, .25), roughness=.3, emission=8.0),
    "led_ambar":   dict(name="LED ámbar", color=(1.0, .55, .05), roughness=.3, emission=8.0),
    "led_azul":    dict(name="LED azul", color=(.15, .45, 1.0), roughness=.3, emission=8.0),
    "led_rojo":    dict(name="LED rojo", color=(1.0, .06, .03), roughness=.3, emission=8.0),
    "led_blanco":  dict(name="LED blanco", color=(1.0, .97, .92), roughness=.3, emission=8.0),
    "lente_apagada": dict(name="Lente de semáforo apagada", color=(.05, .05, .05), roughness=.15),
    "malla":       dict(name="Malla mosquitero de fibra de vidrio", color=(.10, .10, .11), roughness=.7, transmission=.9, alpha=.35),
    "brasas":      dict(name="Brasas", color=(1.0, .32, .06), roughness=.8, emission=4.0),
    "cafe":        dict(name="Café", color=(.035, .016, .008), roughness=.04),
    "agua":        dict(name="Agua", color=(.85, .92, .93), roughness=.02, transmission=1.0, alpha=.25),
    # Paso 44: fachadas con vanos reales e interiores falsos detrás del vidrio (tools/facade.py).
    "vidrio_fachada":       dict(name="Vidrio float de fachada", color=(.86, .92, .90), roughness=.015, transmission=1.0, alpha=.20),
    "vidrio_control_solar": dict(name="Vidrio de control solar", color=(.46, .58, .62), roughness=.02, transmission=1.0, alpha=.42),
    "policarbonato":        dict(name="Policarbonato alveolar opalino", color=(.78, .80, .80), roughness=.35),
    "interior_blanco":      dict(name="Pintura interior blanca", color=(.62, .61, .58), roughness=.85),
    "interior_calido":      dict(name="Pintura interior marfil", color=(.60, .52, .40), roughness=.85),
    "interior_gris":        dict(name="Pintura interior gris perla", color=(.42, .43, .43), roughness=.85),
    "interior_verde":       dict(name="Pintura interior verde agua", color=(.45, .56, .50), roughness=.85),
    "interior_zocalo":      dict(name="Zócalo interior de madera pintada", color=(.30, .28, .26), roughness=.6),
    "cielorraso":           dict(name="Cielorraso de yeso", color=(.70, .70, .68), roughness=.9),
    "cielorraso_luminaria": dict(name="Luminaria apagada", color=(.55, .56, .57), roughness=.35),
    "estor":                dict(name="Tela de estor screen", color=(.50, .48, .44), roughness=.95),
}
MAPS = ("BaseColor", "Normal", "Roughness", "Metallic", "AO", "MaskMap", "MetallicSmoothness")


def enable_gpu(scene):
    """Usa CUDA si hay GPU NVIDIA (--factory-startup deja Cycles en CPU). Devuelve el dispositivo usado."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("CUDA",):  # OptiX falla con el driver actual (OPTIX_ERROR_INTERNAL_COMPILER_ERROR, paso 8)
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
        except TypeError:
            continue
        devices = [d for d in prefs.devices if d.type == kind]
        if devices:
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            return f"{kind}: {devices[0].name}"
    scene.cycles.device = "CPU"
    return "CPU"


# --------------------------------------------------------------------------- procesamiento de mapas

def _srgb_to_linear(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def _linear_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def _source(entry, kind):
    if "polyhaven" in entry:
        name = entry["polyhaven"]
        suffix = {"Color": "diff", "NormalGL": "nor_gl", "Roughness": "arm", "AmbientOcclusion": "arm", "Metalness": "arm"}[kind]
        path = POLYHAVEN / name / "textures" / f"{name}_{suffix}_2k.jpg"
        return path if path.exists() else None
    folder = DOWNLOADS / entry["src"]
    resolution = entry.get("source_resolution", "*")
    hits = sorted(folder.glob(f"{entry['src']}_{resolution}-JPG_{kind}.jpg"))
    return hits[0] if hits else None


def _read(path, res):
    image = bpy.data.images.load(str(path))
    image.colorspace_settings.name = "Non-Color"  # leer bytes tal cual, sin conversión
    if image.size[0] != res:
        image.scale(res, int(res * image.size[1] / image.size[0]))
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    bpy.data.images.remove(image)
    return px.reshape(h, w, 4)


def _write(path, rgba):
    h, w = rgba.shape[:2]
    image = bpy.data.images.new(path.stem, w, h, alpha=True)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.ascontiguousarray(rgba, dtype=np.float32).ravel())
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)


WEAR_DIRT = "SurfaceImperfections015"
WEAR_SCRATCH = "Scratches003"


def _overlay(asset_id, res, h, w):
    path = DOWNLOADS / asset_id / f"{asset_id}_2K-JPG_Color.jpg"
    img = _read(path, w)[..., 0]
    if img.shape[0] != h:
        img = np.resize(img, (h, w))
    return img


def _apply_wear(rgb, rough, metal, wear, res, h, w):
    """Suciedad (SurfaceImperfections015) y rayones que dejan ver acero (Scratches003), ambos CC0 de ambientCG."""
    dirt_strength, scratch_strength = wear
    dirt = np.clip((.55 - _overlay(WEAR_DIRT, res, h, w)) / .35, 0, 1) * dirt_strength
    scratch = np.clip((_overlay(WEAR_SCRATCH, res, h, w) - .25) / .5, 0, 1) * scratch_strength
    lin = _srgb_to_linear(rgb)
    grime = np.array([.10, .09, .075], dtype=np.float32)
    steel = np.array([.55, .55, .56], dtype=np.float32)
    lin = lin * (1 - dirt[..., None] * .45) + grime * dirt[..., None] * .45
    lin = lin * (1 - scratch[..., None]) + steel * scratch[..., None]
    rough = np.clip(rough + dirt * .25, 0, 1) * (1 - scratch) + .35 * scratch
    metal = np.maximum(metal, scratch)
    return _linear_to_srgb(lin), rough, metal


def process(slug):
    """Genera los mapas finales de un material y devuelve estadísticas para la evidencia."""
    entry = LIBRARY[slug]
    out = TEXTURES / slug
    out.mkdir(parents=True, exist_ok=True)
    res = entry["res"]
    color = _read(_source(entry, "Color"), res)
    h, w = color.shape[:2]
    rgb = color[..., :3]
    ones = np.ones((h, w), dtype=np.float32)
    # Atlas de hojas: la opacidad va al alfa del color base y las estadísticas se miden solo sobre la hoja.
    opacity = _read(_source(entry, "Opacity"), res)[..., 0] if entry.get("alpha_clip") else ones
    solid = opacity > .5
    if "tint" in entry:
        lin = _srgb_to_linear(rgb)
        lum = lin @ np.array([.2126, .7152, .0722], dtype=np.float32)
        ratio = np.clip(lum / max(float(lum[solid].mean(dtype=np.float64)), 1e-4), entry.get("ratio_min", 0), entry.get("ratio_max", 2.2))[..., None]
        rgb = _linear_to_srgb(np.array(entry["tint"], dtype=np.float32) * ratio)
    if entry.get("alpha_clip"):
        rgb = rgb.copy()
        rgb[~solid] = rgb[solid].mean(0)  # fondo con el color medio de la hoja: sin halos oscuros en los mipmaps
    arm = "polyhaven" in entry
    rough = _read(_source(entry, "Roughness"), res)[..., 1 if arm else 0]
    if "rough_mean" in entry:
        rough = np.clip(rough - rough.mean(dtype=np.float64) + entry["rough_mean"], .02, 1)
    if entry.get("rough_flat"):  # superficies pulidas (espejo): sin vetas de la muestra
        rough = np.full_like(rough, entry["rough_mean"])
    metal_src = _source(entry, "Metalness")
    if "metallic" in entry or metal_src is None:
        metal = ones * entry.get("metallic", 0.0)
    else:
        metal = _read(metal_src, res)[..., 2 if arm else 0]
    ao_src = _source(entry, "AmbientOcclusion")
    ao = _read(ao_src, res)[..., 0] if ao_src else ones.copy()
    normal = _read(_source(entry, "NormalGL"), res)
    strength = entry.get("normal_strength", 1.0)
    if strength != 1.0:
        # Atenúa el relieve horneándolo en el mapa: vale igual en Blender, URP y HDRP.
        n = normal[..., :3] * 2 - 1
        n[..., :2] *= strength
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        normal = np.dstack([n * .5 + .5, normal[..., 3]])
    if "wear" in entry:
        rgb, rough, metal = _apply_wear(rgb, rough, metal, entry["wear"], res, h, w)
    smooth = 1 - rough
    gray = lambda m: np.dstack([m, m, m, ones])
    maps = {
        "BaseColor": np.dstack([rgb, opacity]),
        "Normal": np.dstack([normal[..., :3], ones]),
        "Roughness": gray(rough),
        "Metallic": gray(metal),
        "AO": gray(ao),
        # HDRP Lit: R metal, G oclusión, B máscara de detalle, A suavidad.
        "MaskMap": np.dstack([metal, ao, ones, smooth]),
        # URP Lit: R metal, A suavidad.
        "MetallicSmoothness": np.dstack([metal, metal, metal, smooth]),
    }
    for key, data in maps.items():
        _write(out / f"{slug}_{key}.png", data)
    srgb8 = np.round(rgb[solid].astype(np.float64) * 255)
    luminance = srgb8 @ np.array([.2126, .7152, .0722])
    return {
        "slug": slug, "nombre": entry["name"], "origen": entry.get("src") or "Poly Haven " + entry["polyhaven"], "resolucion": [w, h],
        "medida_real_m": list(entry["size"]), "medida_estimada": bool(entry.get("estimated")),
        "densidad_px_por_m": round(w / entry["size"][0]),
        "color_medio_srgb": [round(float(v)) for v in srgb8.reshape(-1, 3).mean(0)],
        "pct_pixeles_fuera_30_240": round(float(((luminance < 30) | (luminance > 240)).mean() * 100), 2),
        "rugosidad_media": round(float(rough.mean(dtype=np.float64)), 3), "metalicidad_media": round(float(metal.mean(dtype=np.float64)), 3),
        "oclusion_de_origen": ao_src is not None, "recoloreado": "tint" in entry, "recorte_alfa": bool(entry.get("alpha_clip")),
        "intensidad_normal": entry.get("normal_strength", 1.0), "desgaste": list(entry.get("wear", ())),
        "archivos": {k: f"textures/{slug}/{slug}_{k}.png" for k in MAPS},
    }


def process_all(evidence):
    stats = [process(slug) for slug in LIBRARY if not LIBRARY[slug].get("generated") and not LIBRARY[slug].get("external")]
    for s in stats:
        for rel in s["archivos"].values():
            s.setdefault("sha256", {})[Path(rel).name] = hashlib.sha256((ROOT / "Catalogo" / rel).read_bytes()).hexdigest()
    Path(evidence).write_text(json.dumps({"materiales": stats, "sin_textura": PLAIN}, ensure_ascii=False, indent=2), encoding="utf-8")
    return stats


# --------------------------------------------------------------------------- materiales de Blender

def _image(path, color):
    image = bpy.data.images.load(str(path), check_existing=True)
    image.colorspace_settings.name = "sRGB" if color else "Non-Color"
    return image


def get(slug):
    entry = LIBRARY.get(slug) or PLAIN[slug]
    mat = bpy.data.materials.get(entry["name"])
    if mat:
        return mat
    mat = bpy.data.materials.new(entry["name"])
    mat["pbr_slug"] = slug
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes.get("Principled BSDF")
    if slug in PLAIN:
        shader.inputs["Base Color"].default_value = (*entry["color"], 1)
        shader.inputs["Roughness"].default_value = entry["roughness"]
        if entry.get("transmission"):
            shader.inputs["Transmission Weight"].default_value = entry["transmission"]
            shader.inputs["IOR"].default_value = 1.52
            mat.diffuse_color = (*entry["color"], entry["alpha"])
        if entry.get("emission"):
            shader.inputs["Emission Color"].default_value = (*entry["color"], 1)
            shader.inputs["Emission Strength"].default_value = entry["emission"]
        return mat
    folder = TEXTURES / slug
    uv = nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    def tex(key, color, x):
        node = nodes.new("ShaderNodeTexImage")
        node.image = _image(folder / f"{slug}_{key}.png", color)
        node.location = (-500, x)
        links.new(uv.outputs["UV"], node.inputs["Vector"])
        return node
    base = tex("BaseColor", True, 300)
    links.new(base.outputs["Color"], shader.inputs["Base Color"])
    if entry.get("alpha_clip"):
        links.new(base.outputs["Alpha"], shader.inputs["Alpha"])
        mat.surface_render_method = "DITHERED"
    if entry.get("alpha_blend"):
        links.new(base.outputs["Alpha"], shader.inputs["Alpha"])
        mat.surface_render_method = "BLENDED"
    links.new(tex("Roughness", False, 0).outputs["Color"], shader.inputs["Roughness"])
    links.new(tex("Metallic", False, -300).outputs["Color"], shader.inputs["Metallic"])
    normal = nodes.new("ShaderNodeNormalMap")
    links.new(tex("Normal", False, -600).outputs["Color"], normal.inputs["Color"])
    links.new(normal.outputs["Normal"], shader.inputs["Normal"])
    mat.diffuse_color = (*entry.get("tint", (.5, .5, .5)), 1)
    mat.use_backface_culling = not entry.get("double_sided", False)
    return mat


# --------------------------------------------------------------------------- UV a escala real y LOD

def _upright(obj):
    """Materiales con hiladas (ladrillo, azulejo): la U va siempre en horizontal y la V en vertical."""
    return any(slot.material and LIBRARY.get(slot.material.get("pbr_slug"), {}).get("upright") for slot in obj.material_slots)


def _tile_size(obj):
    for slot in obj.material_slots:
        if slot.material and slot.material.get("pbr_slug") in LIBRARY:
            return LIBRARY[slot.material["pbr_slug"]]["size"]
    return (1.0, 1.0)


def _offset(name, seed):
    """Desplazamiento UV estable por objeto (igual en LOD0, LOD1 y LOD2) para romper la repetición."""
    rng = random.Random(zlib.crc32(name.encode("utf-8")) ^ seed)
    return rng.random(), rng.random()


def _islands(bm):
    """Partes sueltas de la malla (por ejemplo, cada tabla de un piso unido en un solo objeto)."""
    seen, parts = set(), []
    for face in bm.faces:
        if face.index in seen:
            continue
        stack, part = [face], []
        seen.add(face.index)
        while stack:
            f = stack.pop()
            part.append(f)
            for edge in f.edges:
                for other in edge.link_faces:
                    if other.index not in seen:
                        seen.add(other.index)
                        stack.append(other)
        parts.append(part)
    return parts


def real_scale_uv(obj, offset):
    """Proyección de caja en coordenadas locales (metros), por cada parte suelta de la malla.

    La veta (U) sigue el eje más largo de cada parte, y cada parte recibe un desplazamiento
    estable derivado de su posición para que piezas repetidas no muestren la misma veta.
    """
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.verify()
    su, sv = _tile_size(obj)
    upright = _upright(obj)
    for part in _islands(bm):
        verts = {v for f in part for v in f.verts}
        lo = [min(v.co[i] for v in verts) for i in range(3)]
        hi = [max(v.co[i] for v in verts) for i in range(3)]
        dims = [hi[i] - lo[i] for i in range(3)]
        grain = max((0, 1) if upright else range(3), key=lambda i: dims[i])
        key = "%s|%d|%d|%d" % (obj.name.rsplit("_LOD", 1)[0], *(round((hi[i] + lo[i]) * 50) for i in range(3)))
        jitter = random.Random(zlib.crc32(key.encode("utf-8")))
        ou, ov = offset[0] + jitter.random(), offset[1] + jitter.random()
        for face in part:
            n = face.normal
            dominant = max(range(3), key=lambda i: abs(n[i]))
            axes = [i for i in range(3) if i != dominant]
            if grain in axes:
                u_axis = grain
                v_axis = axes[0] if axes[1] == grain else axes[1]
            else:
                u_axis, v_axis = axes
            for loop in face.loops:
                co = loop.vert.co
                loop[uv_layer].uv = (co[u_axis] / su + ou, co[v_axis] / sv + ov)
    bm.to_mesh(mesh)
    bm.free()
    # Las mallas creadas con bmesh reciben una capa con otro nombre; el material lee "UVMap".
    if mesh.uv_layers and mesh.uv_layers[0].name != "UVMap":
        mesh.uv_layers[0].name = "UVMap"


def _bake_modifiers(obj):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
    old = obj.data
    obj.modifiers.clear()
    obj.data = mesh
    if old.users == 0:
        bpy.data.meshes.remove(old)


def _mark_sharp(mesh, angle=0.6):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for edge in bm.edges:
        if len(edge.link_faces) == 2 and edge.calc_face_angle(0) > angle:
            edge.smooth = False
    bm.to_mesh(mesh)
    bm.free()


def _prepare_shading(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True
    has_bevel = any(m.type == "BEVEL" for m in obj.modifiers)
    if not has_bevel and not obj.get("keep_uv") and not obj.get("soft"):
        _mark_sharp(obj.data)  # "soft": telas sin aristas vivas (cortinas)  # sin bisel: aristas duras para no suavizar caras planas entre sí
    if not obj.get("keep_uv") and not any(m.type == "WEIGHTED_NORMAL" for m in obj.modifiers):
        mod = obj.modifiers.new("Normales ponderadas", "WEIGHTED_NORMAL")
        mod.keep_sharp = True


def _thin_foliage(mesh, level):
    """LOD de follaje: cada hoja es un cuadrilátero suelto. El decimado las deformaría; en cambio se conserva
    una fracción estable de hojas (50 % en LOD1, 22 % en LOD2) y se agrandan para mantener la cobertura."""
    keep, grow = {1: (.50, 1.32), 2: (.22, 1.85)}[level]
    bm = bmesh.new()
    bm.from_mesh(mesh)
    drop = []
    for face in bm.faces:
        if (zlib.crc32(face.index.to_bytes(4, "little")) % 1000) / 1000 >= keep:
            drop.append(face)
            continue
        center = face.calc_center_median()
        for v in face.verts:
            v.co = center + (v.co - center) * grow
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.to_mesh(mesh)
    bm.free()


def _lod_copy(obj, level):
    copy = obj.copy()
    copy.data = obj.data.copy()
    copy.animation_data_clear()
    bpy.context.collection.objects.link(copy)
    copy.parent = obj.parent
    copy.matrix_parent_inverse = obj.matrix_parent_inverse.copy()
    copy.name = obj.name.rsplit("_LOD0", 1)[0] + f"_LOD{level}"
    bevels = [m for m in copy.modifiers if m.type == "BEVEL"]
    if obj.get("lod_keep"):
        return copy  # fachadas con huecos (paso 44): planas y de pocos polígonos, el decimado abre grietas
    if obj.get("lod_flat"):
        # Carpinterías y molduras de fachada (paso 44): cajas con chaflán; desde LOD1 se quita el chaflán.
        for m in bevels:
            copy.modifiers.remove(m)
        _mark_sharp(copy.data)
        return copy
    if obj.get("foliage"):
        _thin_foliage(copy.data, level)
        return copy
    if bevels:
        for m in bevels:
            if level == 1:
                m.segments = 1
            else:
                copy.modifiers.remove(m)
        if level == 2:
            _mark_sharp(copy.data)
    else:
        subdivided = False
        for m in [m for m in copy.modifiers if m.type == "SUBSURF"]:
            copy.modifiers.remove(m)
            subdivided = True
        triangles = sum(len(poly.vertices) - 2 for poly in copy.data.polygons)
        # Las mallas simples (vidrios, revistas, cilindros chicos) no se deciman: se romperían.
        if (level == 2 or not subdivided) and triangles > 500:
            dec = copy.modifiers.new("LOD", "DECIMATE")
            dec.ratio = (.5 if level == 1 else .22) if not subdivided else .5
            # El decimado va al final, justo antes de las normales ponderadas.
            names = [m.name for m in copy.modifiers]
            if "Normales ponderadas" in names:
                copy.modifiers.move(len(names) - 1, names.index("Normales ponderadas"))
    return copy


def finalize_scene(seed=0, lods=True):
    """Deja la escena lista para exportar: normales, UV reales, LOD y modificadores aplicados."""
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for obj in meshes:
        _prepare_shading(obj)
    copies = []
    if lods:
        for obj in meshes:
            obj.name = obj.name + "_LOD0"
            # lod_drop = 2: piezas chicas (herrajes, muebles interiores) que no llegan al LOD2.
            copies += [_lod_copy(obj, level) for level in (1, 2) if level < obj.get("lod_drop", 3)]
    for obj in meshes + copies:
        _bake_modifiers(obj)
        if not obj.get("keep_uv"):
            base = obj.name.rsplit("_LOD", 1)[0]
            real_scale_uv(obj, _offset(base, seed))
    return meshes, copies
