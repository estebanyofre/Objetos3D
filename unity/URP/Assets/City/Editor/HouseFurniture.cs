using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    internal sealed class HousePlacedFurniture
    {
        public int room, slot;
        public string label;
        public float x, z, yaw;
        public bool placed;
        public GameObject instance;
    }

    internal static class HouseFurniture
    {
        private const float WallInset = .15f;
        private const float WalkRadius = .35f;
        private const float Step = .25f;

        private readonly struct Item
        {
            public readonly string id, name;
            public readonly bool wall;
            public readonly float height;
            public Item(string id, string name, bool wall = false, float height = 0)
            {
                this.id = "city-" + id;
                this.name = name;
                this.wall = wall;
                this.height = height;
            }
        }

        private static Item[] Template(HouseRoom kind) => kind switch
        {
            HouseRoom.Dormitorio => new[] { new Item("064", "Cama", true), new Item("066", "Placard", true) },
            HouseRoom.Baño => new[] { new Item("076", "Ducha", true), new Item("072", "Inodoro", true), new Item("074", "Lavamanos", true, .28f) },
            HouseRoom.Cocina => new[] { new Item("062", "Mesada", true), new Item("046", "Heladera", true), new Item("047", "Cocina a gas", true) },
            HouseRoom.Comedor => new[] { new Item("041", "Mesa"), new Item("042", "Silla 1"), new Item("042", "Silla 2") },
            HouseRoom.Living => new[] { new Item("028", "Sofá", true), new Item("030", "Mesa ratona") },
            _ => Array.Empty<Item>()
        };

        public static void Place(HouseBuild build, HousePlan plan, HouseRoomSpec room, Dictionary<Vector2Int, int> cells, Transform parent)
        {
            var area = Rect.MinMaxRect(room.Area.xMin * 4 + WallInset, room.Area.yMin * 4 + WallInset,
                room.Area.xMax * 4 - WallInset, room.Area.yMax * 4 - WallInset);
            var swing = new List<Rect>();
            var portals = new List<Vector2>();
            foreach (var opening in plan.openings.Where(item => item.edge.floor == room.floor &&
                (item.kind is HouseOpening.Puerta or HouseOpening.Entrada or HouseOpening.Portón)))
            {
                int positive = HousePlan.Owner(cells, opening.edge.Positive);
                int negative = HousePlan.Owner(cells, opening.edge.Negative);
                if (positive != room.id && negative != room.id) continue;
                bool roomPositive = positive == room.id;
                var inward = opening.edge.Normal * (roomPositive ? 1 : -1);
                if (opening.Asset == null) continue;
                portals.Add(opening.Center + inward * .75f);
                if (opening.intoPositive == roomPositive)
                {
                    float span = opening.Asset.Width + .13f;
                    float clearance = opening.kind == HouseOpening.Portón ? 1.60f : Mathf.Max(1.13f, span * .65f);
                    var center = opening.Center + inward * clearance * .5f;
                    if (string.IsNullOrEmpty(opening.assetId) && opening.kind != HouseOpening.Portón)
                        center = opening.Center + inward * .60f;
                    var size = opening.edge.alongX ? new Vector2(span, clearance) : new Vector2(clearance, span);
                    swing.Add(new Rect(center - size * .5f, size));
                }
            }

            var occupied = new List<Rect>();
            Rect? table = null;
            var template = Template(room.kind);
            for (int slot = 0; slot < template.Length; slot++)
            {
                var item = template[slot];
                var custom = plan.furnishings.Find(value => value.room == room.id && value.slot == slot);
                var result = new HousePlacedFurniture { room = room.id, slot = slot, label = room.Label + " · " + item.name };
                build.Furniture.Add(result);
                if (custom?.omitted == true) { build.Warnings.Add($"{result.label}: excluido del amoblamiento."); continue; }
                var instance = build.Place(item.id, Vector3.zero, 0, parent, result.label);
                if (instance == null) continue;
                var transform = instance.transform;
                var renderers = instance.GetComponentsInChildren<MeshRenderer>().Where(renderer =>
                    renderer.name.EndsWith("_LOD0", StringComparison.Ordinal)).ToArray();
                if (renderers.Length == 0)
                {
                    build.Error($"{result.label}: {item.id} no tiene mallas LOD0 para medir.");
                    Object.DestroyImmediate(instance);
                    continue;
                }
                var measured = Measure(renderers);
                transform.localPosition = Vector3.up * (item.height - (measured.min.y - parent.position.y));

                Rect Bounds()
                {
                    var bounds = Measure(renderers);
                    return Rect.MinMaxRect(bounds.min.x, bounds.min.z, bounds.max.x, bounds.max.z);
                }

                bool TryPosition(Vector2 pivot, float yaw, out Rect bounds)
                {
                    transform.localRotation = Quaternion.Euler(0, yaw, 0);
                    transform.localPosition = HouseBuild.Point(pivot, transform.localPosition.y);
                    var footprint = Bounds();
                    bounds = footprint;
                    if (!Fits(area, footprint) || swing.Any(zone => zone.Overlaps(footprint))) return false;
                    var margin = Expand(bounds, .035f);
                    if (occupied.Any(box => box.Overlaps(margin))) return false;
                    occupied.Add(bounds);
                    if (Reachable(area, portals, occupied)) return true;
                    occupied.RemoveAt(occupied.Count - 1);
                    return false;
                }

                Rect footprint = default;
                if (custom != null)
                {
                    result.placed = TryPosition(new Vector2(custom.x, custom.z), custom.yaw, out footprint);
                    if (!result.placed)
                        build.Error($"{result.label}: el ajuste invade un muro, un mueble, el barrido de una puerta o un recorrido.");
                }
                else
                {
                    for (int direction = 0; direction < 4 && !result.placed; direction++)
                    {
                        float yaw = direction * 90;
                        transform.localRotation = Quaternion.Euler(0, yaw, 0);
                        transform.localPosition = Vector3.up * transform.localPosition.y;
                        var atOrigin = Bounds();
                        // Usar el centro medido para admitir prefabs con pivotes desplazados.
                        var centers = item.wall ? WallCenters(area, atOrigin.size, direction) : FreeCenters(area, atOrigin.size);
                        if (table.HasValue && room.kind == HouseRoom.Comedor)
                            centers = ChairCenters(table.Value, atOrigin.size, slot, direction);
                        foreach (var center in centers)
                        {
                            if (!TryPosition(center - atOrigin.center, yaw, out footprint)) continue;
                            result.placed = true;
                            break;
                        }
                    }
                    if (!result.placed) build.Warnings.Add($"{result.label}: queda pendiente por falta de espacio.");
                }
                if (!result.placed) { Object.DestroyImmediate(instance); continue; }
                if (slot == 0 && room.kind == HouseRoom.Comedor) table = footprint;
                result.instance = instance;
                result.x = transform.localPosition.x;
                result.z = transform.localPosition.z;
                result.yaw = transform.localEulerAngles.y;
            }
        }

        private static Bounds Measure(MeshRenderer[] renderers)
        {
            var bounds = renderers[0].bounds;
            foreach (var renderer in renderers.Skip(1)) bounds.Encapsulate(renderer.bounds);
            return bounds;
        }

        private static bool Fits(Rect area, Rect rect) => rect.xMin >= area.xMin - .001f && rect.yMin >= area.yMin - .001f &&
            rect.xMax <= area.xMax + .001f && rect.yMax <= area.yMax + .001f;

        private static Rect Expand(Rect rect, float amount) => Rect.MinMaxRect(rect.xMin - amount, rect.yMin - amount,
            rect.xMax + amount, rect.yMax + amount);

        private static IEnumerable<Vector2> WallCenters(Rect area, Vector2 size, int direction)
        {
            var zone = Rect.MinMaxRect(area.xMin + size.x * .5f + .025f, area.yMin + size.y * .5f + .025f,
                area.xMax - size.x * .5f - .025f, area.yMax - size.y * .5f - .025f);
            if (zone.width < 0 || zone.height < 0) yield break;
            bool horizontal = direction % 2 == 0;
            float lo = horizontal ? zone.xMin : zone.yMin;
            float hi = horizontal ? zone.xMax : zone.yMax;
            float at = direction switch { 0 => zone.yMin, 1 => zone.xMin, 2 => zone.yMax, _ => zone.xMax };
            for (float along = lo; along <= hi + .001f; along += Step)
                yield return horizontal ? new Vector2(along, at) : new Vector2(at, along);
        }

        private static IEnumerable<Vector2> FreeCenters(Rect area, Vector2 size)
        {
            yield return area.center;
            float rx = size.x / 2, rz = size.y / 2;
            for (float z = area.yMin + rz + .05f; z <= area.yMax - rz; z += .5f)
            for (float x = area.xMin + rx + .05f; x <= area.xMax - rx; x += .5f)
                yield return new Vector2(x, z);
        }

        private static IEnumerable<Vector2> ChairCenters(Rect table, Vector2 size, int slot, int direction)
        {
            if (slot == 1 && direction is 0 or 1 || slot == 2 && direction is 2 or 3)
                yield return direction switch
                {
                    0 => new Vector2(table.center.x, table.yMin - size.y * .5f - .09f),
                    1 => new Vector2(table.xMin - size.x * .5f - .09f, table.center.y),
                    2 => new Vector2(table.center.x, table.yMax + size.y * .5f + .09f),
                    _ => new Vector2(table.xMax + size.x * .5f + .09f, table.center.y)
                };
        }

        private static bool Reachable(Rect area, List<Vector2> portals, List<Rect> occupied)
        {
            if (portals.Count == 0) return true;
            var walk = Expand(area, -WalkRadius);
            if (walk.width <= 0 || walk.height <= 0) return false;
            int cols = Mathf.FloorToInt(walk.width / Step) + 1;
            int rows = Mathf.FloorToInt(walk.height / Step) + 1;
            var obstacles = occupied.Select(rect => Expand(rect, WalkRadius)).ToArray();
            Vector2 Point(Vector2Int cell) => walk.min + new Vector2(cell.x, cell.y) * Step;
            bool Free(Vector2Int cell) => cell.x >= 0 && cell.y >= 0 && cell.x < cols && cell.y < rows &&
                !obstacles.Any(rect => rect.Contains(Point(cell)));

            var goals = new List<Vector2Int>();
            foreach (var portal in portals)
            {
                var nearby = new Vector2Int(Mathf.RoundToInt((portal.x - walk.xMin) / Step), Mathf.RoundToInt((portal.y - walk.yMin) / Step));
                if (!Free(nearby)) return false;
                goals.Add(nearby);
            }
            if (goals.Count == 1) return true;
            var steps = new[] { Vector2Int.left, Vector2Int.right, Vector2Int.up, Vector2Int.down };
            var visited = new HashSet<Vector2Int> { goals[0] };
            var queue = new Queue<Vector2Int>();
            queue.Enqueue(goals[0]);
            while (queue.Count > 0)
            {
                var cell = queue.Dequeue();
                foreach (var delta in steps)
                {
                    var next = cell + delta;
                    if (!visited.Contains(next) && Free(next) && !obstacles.Any(rect => rect.Contains((Point(cell) + Point(next)) * .5f)))
                    {
                        visited.Add(next);
                        queue.Enqueue(next);
                    }
                }
            }
            return goals.All(visited.Contains);
        }
    }
}
