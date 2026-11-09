using System.Collections.Generic;
using System.Linq;

namespace CityCatalog.Editor
{
    internal enum HouseFurnitureFamily { Living, Comedor, Cocina, Dormitorio, Baño, Decoración, Iluminación }

    internal sealed class HouseFurnitureAsset
    {
        public readonly string Id, Name;
        public readonly HouseFurnitureFamily Family;
        // Altura de colocación por defecto. Las piezas de pared se apoyan en el muro y no en el piso.
        public readonly float Elevation;
        public readonly bool Wall;

        public HouseFurnitureAsset(int id, string name, HouseFurnitureFamily family, bool wall = false, float elevation = 0)
        {
            Id = $"city-{id:000}";
            Name = name;
            Family = family;
            Wall = wall;
            Elevation = elevation;
        }
    }

    internal readonly struct HouseFinish
    {
        public readonly string Slug, Name;
        public HouseFinish(string slug, string name)
        {
            Slug = slug;
            Name = name;
        }
    }

    // Paletas del modo construcción: muebles del catálogo y terminaciones con materiales existentes.
    internal static class HouseDecor
    {
        public static readonly HouseFurnitureAsset[] FurnitureAssets =
        {
            new(28, "Sofá", HouseFurnitureFamily.Living),
            new(29, "Sillón individual", HouseFurnitureFamily.Living),
            new(30, "Mesa ratona", HouseFurnitureFamily.Living),
            new(31, "Mesa lateral", HouseFurnitureFamily.Living),
            new(32, "Biblioteca de madera", HouseFurnitureFamily.Living),
            new(33, "Televisor", HouseFurnitureFamily.Living),
            new(35, "Equipo de audio", HouseFurnitureFamily.Living),
            new(36, "Alfombra", HouseFurnitureFamily.Living),
            new(26, "Chimenea", HouseFurnitureFamily.Living),
            new(27, "Estufa a leña", HouseFurnitureFamily.Living),
            new(41, "Mesa de comedor", HouseFurnitureFamily.Comedor),
            new(42, "Silla de comedor", HouseFurnitureFamily.Comedor),
            new(43, "Aparador", HouseFurnitureFamily.Comedor),
            new(44, "Vajillero", HouseFurnitureFamily.Comedor),
            new(46, "Heladera", HouseFurnitureFamily.Cocina),
            new(47, "Cocina a gas", HouseFurnitureFamily.Cocina),
            new(53, "Lavavajillas", HouseFurnitureFamily.Cocina),
            new(62, "Mesada de mármol", HouseFurnitureFamily.Cocina),
            new(63, "Isla de cocina", HouseFurnitureFamily.Cocina),
            new(49, "Microondas", HouseFurnitureFamily.Cocina),
            new(54, "Tostadora", HouseFurnitureFamily.Cocina),
            new(56, "Cafetera", HouseFurnitureFamily.Cocina),
            new(61, "Alacena", HouseFurnitureFamily.Cocina, true, 1.45f),
            new(50, "Campana extractora", HouseFurnitureFamily.Cocina, true, 1.5f),
            new(64, "Cama doble", HouseFurnitureFamily.Dormitorio),
            new(65, "Mesa de luz", HouseFurnitureFamily.Dormitorio),
            new(66, "Placard", HouseFurnitureFamily.Dormitorio),
            new(67, "Cómoda", HouseFurnitureFamily.Dormitorio),
            new(68, "Escritorio", HouseFurnitureFamily.Dormitorio),
            new(69, "Silla de oficina", HouseFurnitureFamily.Dormitorio),
            new(70, "Computadora de escritorio", HouseFurnitureFamily.Dormitorio),
            new(72, "Inodoro", HouseFurnitureFamily.Baño),
            new(73, "Bidet", HouseFurnitureFamily.Baño),
            new(74, "Lavamanos", HouseFurnitureFamily.Baño),
            new(75, "Bañera", HouseFurnitureFamily.Baño),
            new(76, "Ducha", HouseFurnitureFamily.Baño),
            new(79, "Lavarropas", HouseFurnitureFamily.Baño),
            new(80, "Secarropas", HouseFurnitureFamily.Baño),
            new(78, "Botiquín", HouseFurnitureFamily.Baño, true, 1.35f),
            new(6, "Felpudo", HouseFurnitureFamily.Decoración),
            new(7, "Zapatero", HouseFurnitureFamily.Decoración),
            new(8, "Perchero", HouseFurnitureFamily.Decoración),
            new(9, "Paragüero", HouseFurnitureFamily.Decoración),
            new(10, "Consola de recibidor", HouseFurnitureFamily.Decoración),
            new(39, "Planta de interior", HouseFurnitureFamily.Decoración),
            new(40, "Maceta de cerámica", HouseFurnitureFamily.Decoración),
            new(25, "Radiador de calefacción", HouseFurnitureFamily.Decoración, true, .15f),
            new(11, "Espejo de pared", HouseFurnitureFamily.Decoración, true, 1.3f),
            new(37, "Cuadro decorativo", HouseFurnitureFamily.Decoración, true, 1.35f),
            new(38, "Reloj de pared", HouseFurnitureFamily.Decoración, true, 1.9f),
            new(24, "Aire acondicionado split", HouseFurnitureFamily.Decoración, true, 2.3f),
            new(45, "Lámpara de pie", HouseFurnitureFamily.Iluminación),
            new(71, "Velador", HouseFurnitureFamily.Iluminación),
            new(13, "Aplique de pared", HouseFurnitureFamily.Iluminación, true, 1.9f)
        };

        public static readonly HouseFinish[] FloorFinishes =
        {
            new("", "Original del módulo"),
            new("roble_natural", "Roble natural"),
            new("roble_claro", "Roble claro"),
            new("roble_dorado", "Roble dorado"),
            new("nogal", "Nogal"),
            new("bambu", "Bambú"),
            new("terrazo", "Terrazo"),
            new("marmol", "Mármol"),
            new("travertino", "Travertino"),
            new("granito", "Granito"),
            new("azulejo_blanco", "Azulejo blanco"),
            new("venecita", "Venecita"),
            new("terracota", "Terracota"),
            new("hormigon", "Hormigón"),
            new("alfombra", "Alfombra")
        };

        public static readonly HouseFinish[] WallFinishes =
        {
            new("", "Original del muro"),
            new("revoque", "Revoque"),
            new("laca_blanca", "Blanco laqueado"),
            new("pintura_amarilla", "Pintura amarilla"),
            new("pintura_verde", "Pintura verde"),
            new("pintura_antracita", "Pintura antracita"),
            new("azulejo_blanco", "Azulejo blanco"),
            new("venecita", "Venecita"),
            new("marmol", "Mármol"),
            new("ladrillo_visto", "Ladrillo visto"),
            new("ladrillo_viejo", "Ladrillo viejo"),
            new("sillar_piedra", "Piedra"),
            new("madera_exterior", "Madera"),
            new("hormigon", "Hormigón")
        };

        private static readonly Dictionary<string, HouseFurnitureAsset> ById = FurnitureAssets.ToDictionary(item => item.Id);

        public static HouseFurnitureAsset Furniture(string id) => id != null && ById.TryGetValue(id, out var item) ? item : null;

        public static bool IsFloorMaterial(string slug) => !string.IsNullOrEmpty(slug) && FloorFinishes.Any(item => item.Slug == slug);

        public static bool IsWallMaterial(string slug) => !string.IsNullOrEmpty(slug) && WallFinishes.Any(item => item.Slug == slug);
    }
}
