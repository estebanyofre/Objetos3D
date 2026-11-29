"""Acabados del piloto. Los valores RGB están en espacio lineal."""

FINISHES = {
    226: (
        ("plata", "Plata metalizado", (.40, .43, .46), .26, .33),
        ("azul", "Azul medianoche", (.024, .085, .195), .28, .22),
        ("rojo", "Rojo granate", (.34, .038, .042), .31, .15),
        ("blanco", "Blanco perla", (.74, .73, .68), .25, .12),
    ),
    227: (
        ("oliva", "Verde oliva", (.21, .25, .128), .37, .04),
        ("arena", "Arena de trabajo", (.39, .294, .19), .42, .04),
        ("azul", "Azul pizarra", (.092, .16, .23), .40, .08),
        ("gris", "Gris acero", (.244, .248, .25), .35, .14),
    ),
    277: (
        ("amarillo", "Amarillo urbano", (.73, .434, .045), .35, .08),
        ("negro", "Negro de flota", (.039, .044, .048), .35, .10),
        ("blanco", "Blanco municipal", (.74, .73, .68), .34, .05),
    ),
    280: (
        ("blanco", "Blanco de servicio", (.73, .73, .69), .33, .02),
        ("marfil", "Marfil de flota", (.63, .56, .39), .39, .02),
    ),
    373: (
        ("blanco", "Blanco logístico", (.74, .74, .70), .35, .04),
        ("gris", "Gris de reparto", (.33, .38, .42), .37, .14),
        ("azul", "Azul de flota", (.065, .16, .29), .33, .10),
    ),
    671: (
        ("azul", "Azul profundo", (.028, .067, .154), .25, .26),
        ("plata", "Plata titanio", (.38, .42, .46), .26, .32),
        ("rojo", "Rojo rubí", (.31, .031, .042), .27, .21),
        ("gris", "Gris pizarra", (.13, .144, .163), .29, .17),
    ),
    672: (
        ("blanco", "Blanco polar", (.74, .744, .73), .27, .07),
        ("verde", "Verde abeto", (.056, .142, .104), .31, .15),
        ("bronce", "Bronce mineral", (.29, .144, .082), .30, .21),
        ("azul", "Azul acero", (.085, .15, .22), .29, .23),
    ),
    673: (
        ("negro", "Negro ónix", (.036, .039, .043), .25, .14),
        ("amarillo", "Amarillo trofeo", (.71, .44, .046), .25, .10),
        ("rojo", "Rojo pista", (.49, .039, .032), .26, .13),
        ("gris", "Gris grafito", (.16, .175, .19), .27, .26),
    ),
    674: (
        ("menta", "Verde menta", (.34, .54, .42), .31, .07),
        ("crema", "Crema urbana", (.72, .63, .48), .31, .07),
        ("azul", "Azul hielo", (.27, .45, .60), .30, .15),
        ("rojo", "Coral", (.55, .131, .117), .31, .11),
    ),
    675: (
        ("blanco", "Blanco aeropuerto", (.76, .76, .71), .29, .08),
        ("gris", "Gris terminal", (.31, .35, .42), .31, .16),
        ("azul", "Azul lanzadera", (.056, .13, .23), .32, .13),
    ),
}
REFERENCES = {
    226: "Gemini_Generated_Image_kup0mlkup0mlkup0.jpg",
    227: "Gemini_Generated_Image_r80wskr80wskr80w.jpg",
    277: "Gemini_Generated_Image_emxe54emxe54emxe.jpg",
    280: "Gemini_Generated_Image_6zdcuw6zdcuw6zdc.jpg",
    373: "Gemini_Generated_Image_r80wskr80wskr80w.jpg",
    671: "Gemini_Generated_Image_kup0mlkup0mlkup0 (1).jpg",
    672: "Gemini_Generated_Image_kup0mlkup0mlkup0 (2).jpg",
    673: "Gemini_Generated_Image_kup0mlkup0mlkup0 (3).jpg",
    674: "Gemini_Generated_Image_v204wrv204wrv204.jpg",
    675: "Gemini_Generated_Image_v204wrv204wrv204.jpg",
}


def paint_slug(number, key):
    return f"auto_{number}_{key}"


def manifest_finishes(number):
    return [{"id": key, "label": label, "slug": paint_slug(number, key)}
            for key, label, *_ in FINISHES[number]]


def library_entries():
    return {
        paint_slug(number, key): dict(
            name=f"Auto {number} {label}", src="Metal034", res=4096,
            size=(1.0, 1.0), estimated=True, tint=color, rough_mean=rough,
            metallic=metal, normal_strength=.045, ratio_min=.94, ratio_max=1.06,
            wear=(.08 if rough < .34 else .20, 0),
        )
        for number, finishes in FINISHES.items()
        for key, label, color, rough, metal in finishes
    }
