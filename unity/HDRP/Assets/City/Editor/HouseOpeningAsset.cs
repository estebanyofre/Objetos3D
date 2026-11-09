using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace CityCatalog.Editor
{
    internal enum HouseOpeningFamily { Puertas, Ventanas, Ventanales, Portones }

    internal sealed class HouseOpeningAsset
    {
        public const float WallHeight = 3f;
        public const float Snap = .25f;
        public readonly string Id, Name;
        public readonly HouseOpeningFamily Family;
        public readonly float Width, Height, DefaultSill;

        private HouseOpeningAsset(int id, string name, HouseOpeningFamily family, float width, float height, float sill)
        {
            Id = $"city-{id:000}";
            Name = name;
            Family = family;
            Width = width;
            Height = height;
            DefaultSill = sill;
        }

        // Medidas del marco de architecture.py, door_variants.py, window_variants.py y picture_window_variants.py.
        // Las puertas de granero y embutidas requieren un riel o una cavidad fuera del vano.
        public static readonly HouseOpeningAsset[] All =
        {
            Door(1, "Puerta principal", 1f, 2.25f),
            Door(541, "Clásica de roble", 1f, 2.18f),
            Door(542, "Moderna de nogal", 1.04f, 2.20f),
            Door(543, "Vidriada industrial", 1.02f, 2.24f),
            Door(544, "Doble francesa", 1.92f, 2.24f),
            Door(545, "Doble de madera", 1.84f, 2.18f),
            Door(548, "De servicio metálica", 1f, 2.18f),
            Door(549, "Entrada roja", .94f, 2.16f),
            Door(550, "Doble industrial", 1.88f, 2.24f),
            Window(17, "Ventana corrediza", 1.50f, 1.25f, .875f),
            Window(551, "Batiente de roble", .80f, 1.10f),
            Window(552, "Francesa", 1.30f, 1.35f),
            Window(553, "Proyectante de aluminio", 1.20f, .60f),
            Window(554, "Oscilante de baño", .65f, .55f),
            Window(555, "Corrediza de dos paños", 1.50f, 1.20f),
            Window(556, "Guillotina de madera", .90f, 1.45f),
            Window(557, "Batiente alta", .55f, 1.50f),
            Window(558, "Apaisada", 1.80f, .85f),
            Window(559, "De cocina", 1f, 1f),
            Window(560, "Corrediza panorámica", 2.10f, 1.05f),
            Panel(561, "Corredizo de terraza", 3.20f, 2.40f),
            Panel(562, "Panorámico de tres paños", 4.50f, 2.70f),
            Panel(563, "Corredizo de cuatro hojas", 5.60f, 2.60f),
            Panel(564, "Madera con banderola", 3.60f, 2.70f),
            Panel(565, "Industrial", 4.20f, 2.80f),
            Panel(566, "Pivotante de galería", 3.60f, 2.60f),
            Panel(567, "Fachada de cinco paños", 6f, 2.80f),
            Panel(568, "Con antepecho", 3.90f, 2.50f),
            Panel(569, "Dos hojas pivotantes", 4.40f, 2.50f),
            Panel(570, "Contemporáneo", 4.80f, 3f),
            new HouseOpeningAsset(167, "Portón levadizo", HouseOpeningFamily.Portones, 2.60f, 2.20f, 0)
        };

        private static readonly Dictionary<string, HouseOpeningAsset> ById = All.ToDictionary(asset => asset.Id);

        private static HouseOpeningAsset Door(int id, string name, float width, float height) =>
            new(id, name, HouseOpeningFamily.Puertas, width, height, 0);

        private static HouseOpeningAsset Window(int id, string name, float width, float height, float sill = 1) =>
            new(id, name, HouseOpeningFamily.Ventanas, width, height, sill);

        private static HouseOpeningAsset Panel(int id, string name, float width, float height) =>
            new(id, name, HouseOpeningFamily.Ventanales, width, height, 0);

        public static HouseOpeningAsset Find(string id) => id != null && ById.TryGetValue(id, out var asset) ? asset : null;

        public static HouseOpeningAsset For(HouseAperture opening)
        {
            if (!string.IsNullOrEmpty(opening.assetId)) return Find(opening.assetId);
            return Find(opening.kind switch
            {
                HouseOpening.Puerta or HouseOpening.Entrada => "city-001",
                HouseOpening.Ventana => "city-017",
                HouseOpening.Portón => "city-167",
                _ => null
            });
        }

        public bool Accepts(HouseOpening kind) => Family switch
        {
            HouseOpeningFamily.Puertas => kind is HouseOpening.Puerta or HouseOpening.Entrada,
            HouseOpeningFamily.Portones => kind == HouseOpening.Portón,
            _ => kind == HouseOpening.Ventana
        };

        public static float Align(float value) => Mathf.Round(value / Snap) * Snap;
    }
}
