using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace CityCatalog.Editor
{
    internal enum HouseRoom { Dormitorio, Baño, Cocina, Comedor, Living, Cochera }
    internal enum HouseFront { Sur, Este, Norte, Oeste }
    internal enum HouseStyle { Contemporánea, LadrilloVisto }
    internal enum HouseOpening { Muro, Puerta, Ventana, Entrada, Portón }

    [Serializable]
    internal sealed class HouseRoomSpec
    {
        public int id, floor, x, z;
        public int width = 1, depth = 1;
        public HouseRoom kind;
        public bool placed;
        public string floorMaterial = "";
        public string Label => $"{kind} {id}";
        public RectInt Area => new(x, z, width, depth);
    }

    [Serializable]
    internal struct HouseEdge : IEquatable<HouseEdge>
    {
        public int floor, x, z;
        public bool alongX;
        public HouseEdge(int floor, int x, int z, bool alongX)
        {
            this.floor = floor;
            this.x = x;
            this.z = z;
            this.alongX = alongX;
        }

        public Vector2Int Negative => new(x - (alongX ? 0 : 1), z - (alongX ? 1 : 0));
        public Vector2Int Positive => new(x, z);
        public Vector2 Center => new((x + (alongX ? .5f : 0)) * HousePlan.Module, (z + (alongX ? 0 : .5f)) * HousePlan.Module);
        public Vector2 Normal => alongX ? Vector2.up : Vector2.right;
        public Vector2 Tangent => alongX ? Vector2.right : Vector2.up;
        public int Along => alongX ? x : z;
        public int Line => alongX ? z : x;
        public bool SameLine(HouseEdge other) => floor == other.floor && alongX == other.alongX && Line == other.Line;
        public HouseEdge At(int along) => alongX ? new HouseEdge(floor, along, z, true) : new HouseEdge(floor, x, along, false);
        public bool Equals(HouseEdge other) => floor == other.floor && x == other.x && z == other.z && alongX == other.alongX;
        public override bool Equals(object obj) => obj is HouseEdge other && Equals(other);
        public override int GetHashCode() => HashCode.Combine(floor, x, z, alongX);
        public override string ToString() => $"piso {floor + 1}, borde ({x}, {z}) {(alongX ? "X" : "Z")}";
    }

    [Serializable]
    internal sealed class HouseAperture
    {
        public HouseEdge edge;
        public HouseOpening kind;
        public bool intoPositive;
        public string assetId;
        public float offset, sill;

        public HouseOpeningAsset Asset => HouseOpeningAsset.For(this);
        public Vector2 Center => edge.Center + edge.Tangent * offset;
        public float AlongCenter => edge.Along * HousePlan.Module + HousePlan.Module * .5f + offset;
        public float Start => AlongCenter - Asset.Width * .5f;
        public float End => AlongCenter + Asset.Width * .5f;
        public float Bottom => string.IsNullOrEmpty(assetId) ? Asset.DefaultSill : sill;
        public float Top => Bottom + Asset.Height;
        public bool Touches(HouseEdge other) => Asset != null && edge.SameLine(other) &&
            Start < (other.Along + 1) * HousePlan.Module - .001f && End > other.Along * HousePlan.Module + .001f;
    }

    [Serializable]
    internal sealed class HouseFurnishing
    {
        public int room, slot;
        public float x, z, yaw;
        public bool omitted;
    }

    [Serializable]
    internal sealed class HouseProp
    {
        public string assetId;
        public int floor;
        public float x, z, yaw, elevation;
    }

    [Serializable]
    internal sealed class HouseWallPaint
    {
        public HouseEdge edge;
        public bool positive;
        public string material;
    }

    [Serializable]
    internal sealed class HousePlan
    {
        public const int Module = 4;
        public const float Storey = 3.25f;
        public const int MaxGrid = 16;
        public const int MaxRooms = 32;
        public const int StairId = -1;
        public const float StairStart = 1.6f;
        public const float StairEnd = 6.36f;
        public const float WellHalfWidth = .75f;
        public const int MaxProps = 256;
        public const int MaxPaints = MaxGrid * MaxGrid * 8;
        public int schemaVersion = 3;
        public string name = "Casa";
        public int width = 6, depth = 6, floors = 1;
        public HouseFront front;
        public HouseStyle style;
        public bool hasStair, stairAlongZ;
        public int stairX, stairZ;
        public List<HouseRoomSpec> rooms = new();
        public List<HouseAperture> openings = new();
        public List<HouseFurnishing> furnishings = new();
        public List<HouseProp> props = new();
        public List<HouseWallPaint> paints = new();

        public RectInt Stair => new(stairX, stairZ, stairAlongZ ? 1 : 2, stairAlongZ ? 2 : 1);
        public Vector2Int StairAxis => stairAlongZ ? Vector2Int.up : Vector2Int.right;
        public Vector2Int Landing(int floor) => Stair.min + floor * StairAxis;
        public bool Contains(RectInt rect) => rect.xMin >= 0 && rect.yMin >= 0 && rect.xMax <= width && rect.yMax <= depth;

        public static HousePlan Read(string json)
        {
            var plan = JsonUtility.FromJson<HousePlan>(json);
            if (plan == null || plan.schemaVersion is not (1 or 2 or 3)) throw new ArgumentException("Versión de plano incompatible.");
            plan.props ??= new List<HouseProp>();
            plan.paints ??= new List<HouseWallPaint>();
            if (plan.rooms != null)
                foreach (var room in plan.rooms.Where(room => room != null)) room.floorMaterial ??= "";
            if (plan.props.Count > MaxProps || plan.paints.Count > MaxPaints ||
                plan.props.Any(item => item == null || HouseDecor.Furniture(item.assetId) == null || item.floor < 0 || item.floor > 1 ||
                    !float.IsFinite(item.x) || !float.IsFinite(item.z) || !float.IsFinite(item.yaw) ||
                    !float.IsFinite(item.elevation) || item.elevation is < 0 or > 3) ||
                plan.paints.Any(item => item == null || !HouseDecor.IsWallMaterial(item.material) ||
                    item.edge.floor is < 0 or > 1 || item.edge.x is < 0 or > MaxGrid || item.edge.z is < 0 or > MaxGrid) ||
                plan.rooms?.Any(room => room != null && room.floorMaterial.Length > 0 && !HouseDecor.IsFloorMaterial(room.floorMaterial)) == true)
                throw new ArgumentException("El archivo contiene muebles o terminaciones fuera de la paleta del editor.");
            if (plan.width is < 1 or > MaxGrid || plan.depth is < 1 or > MaxGrid || plan.floors is < 1 or > 2 ||
                !Enum.IsDefined(typeof(HouseFront), plan.front) || !Enum.IsDefined(typeof(HouseStyle), plan.style) ||
                plan.rooms == null || plan.openings == null || plan.furnishings == null || plan.rooms.Count > MaxRooms ||
                plan.rooms.Any(room => room == null || room.id <= 0 || room.id > 10000 ||
                    !Enum.IsDefined(typeof(HouseRoom), room.kind) || room.floor < 0 || room.floor >= plan.floors ||
                    room.width is < 1 or > MaxGrid || room.depth is < 1 or > MaxGrid ||
                    room.x is < 0 or >= MaxGrid || room.z is < 0 or >= MaxGrid) ||
                plan.rooms.Select(room => room.id).Distinct().Count() != plan.rooms.Count ||
                plan.stairX is < 0 or >= MaxGrid || plan.stairZ is < 0 or >= MaxGrid ||
                plan.openings.Count > MaxGrid * MaxGrid * 8 ||
                plan.openings.Any(item => item == null || !Enum.IsDefined(typeof(HouseOpening), item.kind) ||
                    item.edge.x is < 0 or > MaxGrid || item.edge.z is < 0 or > MaxGrid ||
                    !float.IsFinite(item.offset) || !float.IsFinite(item.sill)) ||
                plan.furnishings.Count > MaxRooms * 10 ||
                plan.furnishings.Any(item => item == null || !float.IsFinite(item.x) || !float.IsFinite(item.z) || !float.IsFinite(item.yaw)) ||
                plan.furnishings.GroupBy(item => (item.room, item.slot)).Any(group => group.Count() != 1))
                throw new ArgumentException("El archivo contiene datos fuera del rango del editor.");
            plan.schemaVersion = 3;
            return plan;
        }

        public Dictionary<Vector2Int, int> Cells(int floor)
        {
            var cells = new Dictionary<Vector2Int, int>();
            foreach (var room in rooms.Where(room => room.placed && room.floor == floor && Contains(room.Area)))
                foreach (var cell in room.Area.allPositionsWithin) cells.TryAdd(cell, room.id);
            if (floors == 2 && hasStair && Contains(Stair))
                foreach (var cell in Stair.allPositionsWithin) cells.TryAdd(cell, StairId);
            return cells;
        }

        private static IEnumerable<HouseEdge> EdgesOf(int floor, Vector2Int cell)
        {
            yield return new HouseEdge(floor, cell.x, cell.y, true);
            yield return new HouseEdge(floor, cell.x, cell.y + 1, true);
            yield return new HouseEdge(floor, cell.x, cell.y, false);
            yield return new HouseEdge(floor, cell.x + 1, cell.y, false);
        }

        private static IEnumerable<Vector2Int> Tiles(RectInt area)
        {
            foreach (var tile in area.allPositionsWithin) yield return tile;
        }

        public IEnumerable<HouseEdge> Edges(int floor, Dictionary<Vector2Int, int> cells) =>
            cells.Keys.OrderBy(cell => cell.y).ThenBy(cell => cell.x).SelectMany(cell => EdgesOf(floor, cell)).Distinct()
                .Where(edge => Owner(cells, edge.Negative) != Owner(cells, edge.Positive));

        public static int Owner(Dictionary<Vector2Int, int> cells, Vector2Int cell) =>
            cells.TryGetValue(cell, out int owner) ? owner : 0;

        public Vector2Int FrontDirection => front switch
        {
            HouseFront.Sur => Vector2Int.down,
            HouseFront.Norte => Vector2Int.up,
            HouseFront.Este => Vector2Int.right,
            _ => Vector2Int.left
        };

        private bool HasOpenApproach(HouseEdge edge, Dictionary<Vector2Int, int> cells, Vector2Int step)
        {
            if (edge.alongX != (step.y != 0)) return false;
            var outside = step.x + step.y > 0 ? edge.Positive : edge.Negative;
            if (Owner(cells, outside - step) == 0) return false;
            for (var cell = outside; cell.x >= 0 && cell.y >= 0 && cell.x < width && cell.y < depth; cell += step)
                if (cells.ContainsKey(cell)) return false;
            return true;
        }

        private bool FacesFront(HouseEdge edge, Dictionary<Vector2Int, int> cells) =>
            HasOpenApproach(edge, cells, FrontDirection);

        private bool StairDoor(HouseEdge edge, Vector2Int cell) => cell == Landing(edge.floor);

        public IEnumerable<HouseOpening> Allowed(HouseEdge edge, Dictionary<Vector2Int, int> cells)
        {
            yield return HouseOpening.Muro;
            int a = Owner(cells, edge.Negative), b = Owner(cells, edge.Positive);
            if (a == b) yield break;
            if (a != 0 && b != 0)
            {
                if ((a != StairId || StairDoor(edge, edge.Negative)) && (b != StairId || StairDoor(edge, edge.Positive)))
                    yield return HouseOpening.Puerta;
                yield break;
            }
            var room = rooms.Find(item => item.id == a + b);
            if (room == null) yield break;
            if (room.kind == HouseRoom.Cochera)
            {
                if (edge.floor == 0 && FacesFront(edge, cells)) yield return HouseOpening.Portón;
                yield break;
            }
            yield return HouseOpening.Ventana;
            var outward = a == 0 ? edge.Negative - edge.Positive : edge.Positive - edge.Negative;
            if (edge.floor == 0 && HasOpenApproach(edge, cells, outward)) yield return HouseOpening.Entrada;
        }

        public void SetOpening(HouseEdge edge, HouseOpening kind, bool intoPositive)
        {
            openings.RemoveAll(item => item.edge.Equals(edge) ||
                (kind == HouseOpening.Entrada && item.kind == HouseOpening.Entrada));
            if (kind != HouseOpening.Muro) openings.Add(new HouseAperture { edge = edge, kind = kind, intoPositive = intoPositive });
        }

        public bool FitsWall(HouseAperture item, Dictionary<Vector2Int, int> cells, out string reason)
        {
            var asset = item.Asset;
            if (asset == null || !asset.Accepts(item.kind))
            {
                reason = "La pieza del catálogo no es compatible con esta abertura.";
                return false;
            }
            if (!Allowed(item.edge, cells).Contains(item.kind))
            {
                reason = item.kind switch
                {
                    HouseOpening.Entrada => "La entrada necesita un muro exterior de planta baja con acceso libre.",
                    HouseOpening.Portón => "El portón va en el muro de la cochera que da al frente.",
                    HouseOpening.Puerta => "La puerta interior necesita un muro entre ambientes con paso permitido.",
                    _ => "La ventana o el ventanal necesita un muro exterior."
                };
                return false;
            }
            if (Mathf.Abs(item.offset) > Module * .5f || item.Bottom < 0 || item.Top > HouseOpeningAsset.WallHeight + .001f ||
                (item.kind != HouseOpening.Ventana && item.Bottom != 0))
            {
                reason = "El marco no entra a esa altura o posición.";
                return false;
            }

            int a = Owner(cells, item.edge.Negative), b = Owner(cells, item.edge.Positive);
            int start = Mathf.FloorToInt((item.Start - .14f) / Module);
            int end = Mathf.FloorToInt((item.End + .14f - .001f) / Module);
            for (int i = start; i <= end; i++)
            {
                var edge = item.edge.At(i);
                if (Owner(cells, edge.Negative) == a && Owner(cells, edge.Positive) == b &&
                    Allowed(edge, cells).Contains(item.kind)) continue;
                reason = "El marco invade una esquina o un cambio de muro.";
                return false;
            }
            reason = null;
            return true;
        }

        private static bool Conflicts(HouseAperture a, HouseAperture b) =>
            a.edge.SameLine(b.edge) && a.Asset != null && b.Asset != null &&
            a.Start < b.End + .10f && b.Start < a.End + .10f;

        public bool CanPlaceOpening(HouseAperture item, Dictionary<Vector2Int, int> cells, HouseAperture replacing, out string reason)
        {
            if (!FitsWall(item, cells, out reason)) return false;
            if (openings.Any(other => other != replacing && (item.kind != HouseOpening.Entrada || other.kind != HouseOpening.Entrada) &&
                Conflicts(item, other)))
            {
                reason = "El marco se cruza con otra abertura o queda demasiado cerca.";
                return false;
            }
            return true;
        }

        public void PlaceOpening(HouseAperture item, HouseAperture replacing)
        {
            openings.RemoveAll(other => other == replacing || (item.kind == HouseOpening.Entrada && other.kind == HouseOpening.Entrada));
            openings.Add(item);
        }

        public void CleanOpenings()
        {
            var levels = new[] { Cells(0), Cells(1) };
            openings.RemoveAll(item => item.edge.floor < 0 || item.edge.floor >= floors ||
                !FitsWall(item, levels[item.edge.floor], out _));
            foreach (var item in openings.Where(item => item.kind == HouseOpening.Portón ||
                (item.kind == HouseOpening.Entrada && string.IsNullOrEmpty(item.assetId))))
                item.intoPositive = Owner(levels[0], item.edge.Positive) != 0;
            paints.RemoveAll(item => item.edge.floor < 0 || item.edge.floor >= floors ||
                Owner(levels[item.edge.floor], item.edge.Negative) == Owner(levels[item.edge.floor], item.edge.Positive));
            props.RemoveAll(item => item.floor >= floors);
        }

        public int NewRoomId() => Enumerable.Range(1, MaxRooms * 4).First(candidate => rooms.All(room => room.id != candidate));

        public HouseRoomSpec RoomAt(int floor, Vector2 point)
        {
            var cell = new Vector2Int(Mathf.FloorToInt(point.x / Module), Mathf.FloorToInt(point.y / Module));
            int owner = Owner(Cells(floor), cell);
            return owner > 0 ? rooms.Find(room => room.id == owner) : null;
        }

        public string RoomProblem(HouseRoomSpec room, int floor, RectInt area)
        {
            if (!Contains(area)) return "El ambiente sale del terreno.";
            if (rooms.Any(other => other != room && other.placed && other.floor == floor && other.Area.Overlaps(area)) ||
                (floors == 2 && hasStair && Stair.Overlaps(area))) return "El ambiente se superpone con otra pieza.";
            if (floor == 1)
            {
                var below = Cells(0);
                foreach (var cell in area.allPositionsWithin)
                    if (!below.ContainsKey(cell)) return "Falta apoyo en planta baja.";
            }
            return null;
        }

        // Mueve el ambiente con sus muebles. Las aberturas que dejan de encajar se descartan.
        public void MoveRoom(HouseRoomSpec room, RectInt area)
        {
            var shift = new Vector2((area.xMin - room.x) * Module, (area.yMin - room.z) * Module);
            if (room.placed)
            {
                foreach (var item in furnishings.Where(item => item.room == room.id))
                {
                    item.x += shift.x;
                    item.z += shift.y;
                }
                var old = new Rect(room.x * Module, room.z * Module, room.width * Module, room.depth * Module);
                foreach (var item in props.Where(item => item.floor == room.floor && old.Contains(new Vector2(item.x, item.z))))
                {
                    item.x += shift.x;
                    item.z += shift.y;
                }
            }
            (room.placed, room.x, room.z, room.width, room.depth) = (true, area.xMin, area.yMin, area.width, area.height);
            CleanOpenings();
        }

        public void RemoveRoom(HouseRoomSpec room)
        {
            if (room.placed)
            {
                var area = new Rect(room.x * Module, room.z * Module, room.width * Module, room.depth * Module);
                props.RemoveAll(item => item.floor == room.floor && area.Contains(new Vector2(item.x, item.z)));
            }
            rooms.Remove(room);
            furnishings.RemoveAll(item => item.room == room.id);
            CleanOpenings();
        }

        // Un muro nuevo divide los ambientes rectangulares que atraviesa de lado a lado.
        public int SplitRooms(int floor, bool alongX, int line, int from, int to, out string problem)
        {
            problem = null;
            if (to < from) (from, to) = (to, from);
            var crossed = rooms.Where(room => room.placed && room.floor == floor &&
                (alongX ? room.z < line && line < room.z + room.depth && room.x < to && room.x + room.width > from
                        : room.x < line && line < room.x + room.width && room.z < to && room.z + room.depth > from)).ToArray();
            if (crossed.Length == 0) { problem = "El muro no atraviesa ningún ambiente."; return 0; }
            var partial = crossed.FirstOrDefault(room => alongX
                ? room.x < from || room.x + room.width > to : room.z < from || room.z + room.depth > to);
            if (partial != null) { problem = $"El muro tiene que cruzar {partial.Label} de lado a lado."; return 0; }
            if (crossed.Any(room => room.kind == HouseRoom.Cochera)) { problem = "La cochera no se puede dividir."; return 0; }
            if (rooms.Count + crossed.Length > MaxRooms) { problem = $"El plano admite hasta {MaxRooms} ambientes."; return 0; }
            foreach (var room in crossed)
            {
                var part = new HouseRoomSpec { id = NewRoomId(), kind = room.kind, floor = floor, placed = true, floorMaterial = room.floorMaterial };
                if (alongX)
                {
                    (part.x, part.z, part.width, part.depth) = (room.x, line, room.width, room.z + room.depth - line);
                    room.depth = line - room.z;
                }
                else
                {
                    (part.x, part.z, part.width, part.depth) = (line, room.z, room.x + room.width - line, room.depth);
                    room.width = line - room.x;
                }
                rooms.Add(part);
                furnishings.RemoveAll(item => item.room == room.id);
            }
            CleanOpenings();
            return crossed.Length;
        }

        // Quitar el muro entre dos ambientes los une si juntos forman un rectángulo.
        public bool MergeRooms(HouseEdge edge, out string problem)
        {
            var cells = Cells(edge.floor);
            int a = Owner(cells, edge.Negative), b = Owner(cells, edge.Positive);
            problem = null;
            if (a == 0 || b == 0) { problem = "Los muros exteriores se quitan borrando el ambiente."; return false; }
            if (a == StairId || b == StairId) { problem = "El muro de la escalera se quita moviendo la escalera."; return false; }
            var first = rooms.Find(room => room.id == a);
            var second = rooms.Find(room => room.id == b);
            if (first == null || second == null || first == second) return false;
            var min = Vector2Int.Min(first.Area.min, second.Area.min);
            var max = Vector2Int.Max(first.Area.max, second.Area.max);
            var union = new RectInt(min, max - min);
            if (union.width * union.height != first.width * first.depth + second.width * second.depth)
            {
                problem = $"{first.Label} y {second.Label} no forman un rectángulo al unirse.";
                return false;
            }
            if (first.kind == HouseRoom.Cochera || second.kind == HouseRoom.Cochera) { problem = "La cochera no se puede unir con otro ambiente."; return false; }
            (first.x, first.z, first.width, first.depth) = (union.xMin, union.yMin, union.width, union.height);
            rooms.Remove(second);
            furnishings.RemoveAll(item => item.room == first.id || item.room == second.id);
            CleanOpenings();
            return true;
        }

        // Quita los muros interiores de una línea, como Ctrl con la herramienta Muro de los Sims.
        public int RemoveWalls(int floor, bool alongX, int line, int from, int to, out string problem)
        {
            problem = null;
            if (to < from) (from, to) = (to, from);
            int merged = 0;
            for (int along = from; along < to; along++)
            {
                var edge = alongX ? new HouseEdge(floor, along, line, true) : new HouseEdge(floor, line, along, false);
                var cells = Cells(floor);
                if (Owner(cells, edge.Negative) == Owner(cells, edge.Positive)) continue;
                if (MergeRooms(edge, out string reason)) merged++;
                else problem ??= reason;
            }
            if (merged == 0) problem ??= "No hay muros interiores en esa línea.";
            return merged;
        }

        public static int SideLine(RectInt area, Vector2Int side) =>
            side.x < 0 ? area.xMin : side.x > 0 ? area.xMax : side.y < 0 ? area.yMin : area.yMax;

        public static RectInt WithSide(RectInt area, Vector2Int side, int line)
        {
            int xMin = area.xMin, xMax = area.xMax, yMin = area.yMin, yMax = area.yMax;
            if (side.x < 0) xMin = line;
            else if (side.x > 0) xMax = line;
            else if (side.y < 0) yMin = line;
            else yMax = line;
            return new RectInt(xMin, yMin, xMax - xMin, yMax - yMin);
        }

        private int Unsupported()
        {
            if (floors < 2) return 0;
            var below = Cells(0);
            return Cells(1).Keys.Count(cell => !below.ContainsKey(cell));
        }

        private string OverlapProblem(int floor)
        {
            var placed = rooms.Where(room => room.placed && room.floor == floor).ToArray();
            for (int i = 0; i < placed.Length; i++)
            {
                if (floors == 2 && hasStair && Stair.Overlaps(placed[i].Area)) return $"{placed[i].Label} invadiría la escalera.";
                for (int j = i + 1; j < placed.Length; j++)
                    if (placed[i].Area.Overlaps(placed[j].Area)) return $"{placed[i].Label} se superpondría con {placed[j].Label}.";
            }
            return null;
        }

        // Empuja o tira un muro del ambiente, como las flechas de los Sims. Si el muro es compartido, el vecino lo sigue.
        public bool PushWall(int roomId, Vector2Int side, int line, bool shared, out string problem)
        {
            problem = null;
            var room = rooms.Find(item => item.id == roomId);
            if (room == null || !room.placed) { problem = "Elegí un ambiente ubicado."; return false; }
            int old = SideLine(room.Area, side);
            if (line == old) return false;
            if (room.kind == HouseRoom.Cochera) { problem = "La cochera tiene una medida fija de 4 × 8 m."; return false; }
            var changes = new List<(HouseRoomSpec room, RectInt area)> { (room, WithSide(room.Area, side, line)) };
            if (shared)
                foreach (var other in rooms.Where(other => other != room && other.placed && other.floor == room.floor &&
                    other.kind != HouseRoom.Cochera && SideLine(other.Area, -side) == old))
                {
                    bool touching = side.x != 0
                        ? other.z < room.z + room.depth && other.z + other.depth > room.z
                        : other.x < room.x + room.width && other.x + other.width > room.x;
                    if (touching) changes.Add((other, WithSide(other.Area, -side, line)));
                }
            foreach (var (item, area) in changes)
            {
                if (area.width < 1 || area.height < 1) { problem = $"{item.Label} no puede achicarse más."; return false; }
                if (!Contains(area)) { problem = $"{item.Label} saldría del terreno."; return false; }
            }
            int unsupported = Unsupported();
            var before = changes.Select(change => change.room.Area).ToArray();
            foreach (var (item, area) in changes) (item.x, item.z, item.width, item.depth) = (area.xMin, area.yMin, area.width, area.height);
            problem = OverlapProblem(room.floor);
            if (problem == null && Unsupported() > unsupported) problem = "La planta alta quedaría sin apoyo.";
            if (problem != null)
            {
                for (int i = 0; i < changes.Count; i++)
                    (changes[i].room.x, changes[i].room.z, changes[i].room.width, changes[i].room.depth) =
                        (before[i].xMin, before[i].yMin, before[i].width, before[i].height);
                return false;
            }
            var ids = changes.Select(change => change.room.id).ToHashSet();
            furnishings.RemoveAll(item => ids.Contains(item.room));
            props.RemoveAll(item => item.floor == room.floor && RoomAt(item.floor, new Vector2(item.x, item.z)) == null);
            CleanOpenings();
            return true;
        }

        // Gira el ambiente 90° sobre su centro con sus muebles, aberturas y pintura.
        public bool RotateRoom(int roomId, bool clockwise, out string problem)
        {
            problem = null;
            var room = rooms.Find(item => item.id == roomId);
            if (room == null || !room.placed) { problem = "Elegí un ambiente ubicado."; return false; }
            if (room.kind == HouseRoom.Cochera) { problem = "La cochera mantiene el lado angosto hacia el frente."; return false; }
            var old = room.Area;
            if (old.height > width || old.width > depth) { problem = $"{room.Label} no entra girado en el terreno."; return false; }
            var area = new RectInt(
                Mathf.Clamp(old.x + Mathf.FloorToInt((old.width - old.height) * .5f), 0, width - old.height),
                Mathf.Clamp(old.y + Mathf.FloorToInt((old.height - old.width) * .5f), 0, depth - old.width), old.height, old.width);
            var cells = Cells(room.floor);
            int unsupported = Unsupported();
            (room.x, room.z, room.width, room.depth) = (area.xMin, area.yMin, area.width, area.height);
            problem = OverlapProblem(room.floor);
            if (problem == null && Unsupported() > unsupported) problem = "La planta alta quedaría sin apoyo.";
            if (problem != null)
            {
                (room.x, room.z, room.width, room.depth) = (old.xMin, old.yMin, old.width, old.height);
                return false;
            }

            float degrees = clockwise ? 90 : -90;
            var turn = Quaternion.Euler(0, degrees, 0);
            var from = old.center * Module;
            var to = area.center * Module;
            Vector2 Rotate(Vector2 vector)
            {
                var value = turn * new Vector3(vector.x, 0, vector.y);
                return new Vector2(value.x, value.z);
            }
            Vector2 Move(Vector2 point) => to + Rotate(point - from);
            HouseEdge Turned(HouseEdge edge, Vector2 point, bool positive, out float offset, out bool facing)
            {
                var center = Move(point);
                var next = edge.alongX
                    ? new HouseEdge(edge.floor, Mathf.RoundToInt(center.x / Module), Mathf.FloorToInt(center.y / Module + .0001f), false)
                    : new HouseEdge(edge.floor, Mathf.FloorToInt(center.x / Module + .0001f), Mathf.RoundToInt(center.y / Module), true);
                offset = next.alongX ? center.x - (next.x + .5f) * Module : center.y - (next.z + .5f) * Module;
                facing = Vector2.Dot(Rotate(edge.Normal * (positive ? 1 : -1)), next.Normal) > 0;
                return next;
            }

            var rect = new Rect(old.x * Module, old.y * Module, old.width * Module, old.height * Module);
            foreach (var item in props.Where(item => item.floor == room.floor && rect.Contains(new Vector2(item.x, item.z))))
            {
                var point = Move(new Vector2(item.x, item.z));
                (item.x, item.z, item.yaw) = (point.x, point.y, Mathf.Repeat(item.yaw + degrees, 360));
            }
            foreach (var item in openings.Where(item => item.edge.floor == room.floor &&
                (Owner(cells, item.edge.Negative) == room.id || Owner(cells, item.edge.Positive) == room.id)))
            {
                item.edge = Turned(item.edge, item.Center, item.intoPositive, out float offset, out bool into);
                (item.offset, item.intoPositive) = (offset, into);
            }
            foreach (var item in paints.Where(item => item.edge.floor == room.floor &&
                Owner(cells, item.positive ? item.edge.Positive : item.edge.Negative) == room.id))
            {
                item.edge = Turned(item.edge, item.edge.Center, item.positive, out _, out bool into);
                item.positive = into;
            }
            furnishings.RemoveAll(item => item.room == room.id);
            CleanOpenings();
            return true;
        }

        // Cambia el uso del ambiente. El amoblamiento automático se vuelve a calcular.
        public string ChangeKind(int roomId, HouseRoom kind)
        {
            var room = rooms.Find(item => item.id == roomId);
            if (room == null) return "Elegí un ambiente.";
            if (kind == HouseRoom.Cochera && room.kind != HouseRoom.Cochera && !GarageShape(room))
                return "La cochera necesita 4 × 8 m en planta baja con el lado angosto al frente.";
            room.kind = kind;
            furnishings.RemoveAll(item => item.room == roomId);
            CleanOpenings();
            return null;
        }

        public bool GarageShape(HouseRoomSpec room) => room.floor == 0 &&
            (FrontDirection.y != 0 ? room.width == 1 && room.depth == 2 : room.width == 2 && room.depth == 1);

        private static bool Rectangular(Dictionary<Vector2Int, int> cells) => cells.Count > 0 &&
            (cells.Keys.Max(cell => cell.x) - cells.Keys.Min(cell => cell.x) + 1) *
            (cells.Keys.Max(cell => cell.y) - cells.Keys.Min(cell => cell.y) + 1) == cells.Count;

        public List<string> Validate()
        {
            var errors = new List<string>();
            if (rooms.Count == 0) errors.Add("Agregá ambientes al programa.");
            if (floors == 2 && (!hasStair || !Contains(Stair))) errors.Add("Ubicá la escalera de dos módulos dentro de la grilla.");
            foreach (var room in rooms)
            {
                if (!room.placed) errors.Add($"{room.Label}: falta ubicar.");
                if (room.placed && !Contains(room.Area)) errors.Add($"{room.Label}: fuera de la grilla.");
                if (room.kind == HouseRoom.Cochera && !GarageShape(room)) errors.Add($"{room.Label}: requiere 4 × 8 m en planta baja, con el lado angosto al frente.");
                if (room.placed && floors == 2 && hasStair && Stair.Overlaps(room.Area)) errors.Add($"{room.Label}: invade la escalera.");
            }
            for (int i = 0; i < rooms.Count; i++)
            for (int j = i + 1; j < rooms.Count; j++)
                if (rooms[i].placed && rooms[j].placed && rooms[i].floor == rooms[j].floor && rooms[i].Area.Overlaps(rooms[j].Area))
                    errors.Add($"{rooms[i].Label} y {rooms[j].Label}: superposición en piso {rooms[i].floor + 1}.");

            var levels = new[] { Cells(0), Cells(1) };
            foreach (var cell in levels[1].Keys.Where(cell => !levels[0].ContainsKey(cell)))
                errors.Add($"Piso 2, celda ({cell.x}, {cell.y}): falta apoyo en planta baja.");
            if (floors == 2 && !rooms.Any(room => room.placed && room.floor == 1))
                errors.Add("Ubicá al menos un ambiente en planta alta.");
            if (style == HouseStyle.LadrilloVisto && !Rectangular(levels[floors - 1]))
                errors.Add($"Piso {floors}: el techo a dos aguas requiere una huella rectangular.");

            var valid = openings.Where(item =>
            {
                if (item.edge.floor >= 0 && item.edge.floor < floors &&
                    ((item.kind != HouseOpening.Portón && (item.kind != HouseOpening.Entrada || !string.IsNullOrEmpty(item.assetId))) ||
                        item.intoPositive == (Owner(levels[0], item.edge.Positive) != 0)))
                {
                    if (FitsWall(item, levels[item.edge.floor], out string reason)) return true;
                    errors.Add($"{item.edge}: {reason}");
                }
                else errors.Add($"Abertura incompatible en {item.edge}.");
                return false;
            }).ToArray();
            for (int i = 0; i < valid.Length; i++)
            for (int j = i + 1; j < valid.Length; j++)
                if (Conflicts(valid[i], valid[j])) errors.Add($"Dos aberturas se cruzan o quedan demasiado cerca en {valid[i].edge}.");

            (int a, int b) Owners(HouseAperture item) =>
                (Owner(levels[item.edge.floor], item.edge.Negative), Owner(levels[item.edge.floor], item.edge.Positive));

            var entry = valid.Where(item => item.kind == HouseOpening.Entrada).ToArray();
            if (entry.Length == 0) errors.Add("Falta la entrada peatonal. Usá Completar aberturas o elegí Entrada en un muro exterior libre de planta baja.");
            if (entry.Length > 1) errors.Add("Hay más de una entrada peatonal. Elegí cuál querés conservar.");
            var reached = new HashSet<int>();
            if (entry.Length == 1) { var (a, b) = Owners(entry[0]); reached.Add(a + b); }
            var doors = valid.Where(item => item.kind == HouseOpening.Puerta).Select(Owners).ToArray();
            int count;
            do
            {
                count = reached.Count;
                foreach (var (a, b) in doors)
                    if (reached.Contains(a) || reached.Contains(b)) { reached.Add(a); reached.Add(b); }
            } while (count != reached.Count);
            foreach (var room in rooms.Where(room => room.placed))
            {
                if (entry.Length == 1 && !reached.Contains(room.id)) errors.Add($"{room.Label}: sin recorrido desde la entrada.");
                if (room.kind == HouseRoom.Cochera && valid.Where(item => item.kind == HouseOpening.Portón)
                    .Select(Owners).Count(pair => pair.a + pair.b == room.id) != 1)
                    errors.Add($"{room.Label}: necesita un portón al frente.");
            }
            if (floors == 2 && entry.Length == 1 && !reached.Contains(StairId)) errors.Add("Escalera: falta una conexión con la planta baja.");
            foreach (var item in props)
                if (item.floor >= floors || RoomAt(item.floor, new Vector2(item.x, item.z)) == null)
                    errors.Add($"{HouseDecor.Furniture(item.assetId)?.Name ?? item.assetId}: quedó fuera de los ambientes del piso {item.floor + 1}.");
            return errors;
        }

        public void SuggestOpenings()
        {
            openings.Clear();
            CompleteOpenings();
        }

        public void CompleteOpenings()
        {
            if (openings.Count > 0) CleanOpenings();
            for (int floor = 0; floor < floors; floor++)
            {
                var cells = Cells(floor);
                var walls = Edges(floor, cells).ToArray();
                var pairs = new HashSet<(int, int)>();
                var windows = new HashSet<int>();
                var garages = new HashSet<int>();
                if (floor == 0 && !openings.Any(item => item.kind == HouseOpening.Entrada))
                {
                    foreach (var edge in walls.OrderBy(edge => openings.Any(item => item.edge.Equals(edge)))
                        .ThenByDescending(edge => FacesFront(edge, cells)))
                    {
                        var existing = openings.Find(item => item.edge.Equals(edge) && string.IsNullOrEmpty(item.assetId));
                        var candidate = new HouseAperture { edge = edge, kind = HouseOpening.Entrada, intoPositive = Owner(cells, edge.Positive) != 0 };
                        if (!CanPlaceOpening(candidate, cells, existing, out _)) continue;
                        PlaceOpening(candidate, existing);
                        break;
                    }
                }
                foreach (var item in openings.Where(item => item.edge.floor == floor))
                {
                    int a = Owner(cells, item.edge.Negative), b = Owner(cells, item.edge.Positive);
                    if (item.kind == HouseOpening.Puerta) pairs.Add((Math.Min(a, b), Math.Max(a, b)));
                    if (item.kind == HouseOpening.Ventana) windows.Add(a + b);
                    if (item.kind == HouseOpening.Portón) garages.Add(a + b);
                }
                foreach (var edge in walls)
                {
                    if (openings.Any(item => item.edge.Equals(edge))) continue;
                    int a = Owner(cells, edge.Negative), b = Owner(cells, edge.Positive);
                    var allowed = Allowed(edge, cells).ToArray();
                    var pair = (Math.Min(a, b), Math.Max(a, b));
                    if (allowed.Contains(HouseOpening.Puerta) && !pairs.Contains(pair) &&
                        AddDefault(edge, HouseOpening.Puerta, b != StairId && (a == StairId || rooms.Find(room => room.id == b)?.kind != HouseRoom.Cochera)))
                        pairs.Add(pair);
                    else if (allowed.Contains(HouseOpening.Portón) && !garages.Contains(a + b) && AddDefault(edge, HouseOpening.Portón, b != 0))
                        garages.Add(a + b);
                    else if (allowed.Contains(HouseOpening.Ventana) && !windows.Contains(a + b) && AddDefault(edge, HouseOpening.Ventana, b != 0))
                        windows.Add(a + b);
                }

                bool AddDefault(HouseEdge edge, HouseOpening kind, bool intoPositive)
                {
                    var item = new HouseAperture { edge = edge, kind = kind, intoPositive = intoPositive };
                    if (!CanPlaceOpening(item, cells, null, out _)) return false;
                    openings.Add(item);
                    return true;
                }
            }
        }

        public void Suggest()
        {
            if (floors == 2 && !rooms.Any(room => room.floor == 1) && rooms.Count > 1)
            {
                var candidate = rooms.Where(room => room.kind != HouseRoom.Cochera)
                    .OrderBy(room => room.kind != HouseRoom.Dormitorio).ThenByDescending(room => room.id).FirstOrDefault();
                if (candidate != null) candidate.floor = 1;
            }
            foreach (var room in rooms) room.placed = false;
            hasStair = false;
            furnishings.Clear();
            props.Clear();
            var ordered = rooms.OrderBy(room => room.floor).ThenBy(room => room.kind != HouseRoom.Cochera)
                .ThenByDescending(room => room.width * room.depth).ThenBy(room => room.id).ToArray();
            var best = new List<(HouseRoomSpec room, int x, int z)>();
            var bestStair = (hasStair, stairX, stairZ, stairAlongZ);
            int budget = 16000;
            var ground = new Dictionary<Vector2Int, int>();
            var upper = new Dictionary<Vector2Int, int>();

            IEnumerable<Vector2Int> Starts(int w, int d) => Tiles(new RectInt(0, 0, Math.Max(0, width - w + 1), Math.Max(0, depth - d + 1)))
                .OrderBy(cell => -cell.x * FrontDirection.x - cell.y * FrontDirection.y)
                .ThenBy(cell => cell.y).ThenBy(cell => cell.x);

            bool Search(int index)
            {
                if (--budget < 0) return false;
                if (index > best.Count)
                {
                    best = ordered.Take(index).Select(room => (room, room.x, room.z)).ToList();
                    bestStair = (hasStair, stairX, stairZ, stairAlongZ);
                }
                if (index == ordered.Length)
                {
                    if (style == HouseStyle.LadrilloVisto && !Rectangular(floors == 1 ? ground : upper)) return false;
                    SuggestOpenings();
                    return Validate().Count == 0;
                }

                var room = ordered[index];
                var cells = room.floor == 0 ? ground : upper;
                bool garage = room.kind == HouseRoom.Cochera;
                if (garage && !GarageShape(room)) return false;
                foreach (var start in Starts(room.width, room.depth))
                {
                    var area = new RectInt(start.x, start.y, room.width, room.depth);
                    if (Tiles(area).Any(cell => cells.ContainsKey(cell) || (room.floor == 1 && !ground.ContainsKey(cell)))) continue;
                    if (garage && !Tiles(area).Any(cell => !Contains(new RectInt(cell + FrontDirection, Vector2Int.one)))) continue;
                    bool anyRoom = cells.Values.Any(owner => owner > 0);
                    if ((anyRoom || room.floor == 1) && !garage && !Tiles(area).Any(cell => EdgesOf(room.floor, cell).Any(edge =>
                    {
                        var other = edge.Positive == cell ? edge.Negative : edge.Positive;
                        return cells.TryGetValue(other, out int owner) && (owner != StairId || StairDoor(edge, other));
                    }))) continue;
                    (room.x, room.z, room.placed) = (start.x, start.y, true);
                    foreach (var cell in area.allPositionsWithin) cells.Add(cell, room.id);
                    if (Search(index + 1)) return true;
                    foreach (var cell in area.allPositionsWithin) cells.Remove(cell);
                    room.placed = false;
                    if (budget <= 0) break;
                }
                return false;
            }

            if (floors == 1 && Search(0)) return;
            if (floors == 2)
            {
                foreach (bool alongZ in new[] { false, true })
                foreach (var start in Starts(alongZ ? 1 : 2, alongZ ? 2 : 1))
                {
                    if (budget <= 0) break;
                    (hasStair, stairX, stairZ, stairAlongZ) = (true, start.x, start.y, alongZ);
                    if (width * depth < 3) break;
                    ground.Clear();
                    upper.Clear();
                    foreach (var cell in Stair.allPositionsWithin) { ground.Add(cell, StairId); upper.Add(cell, StairId); }
                    if (Search(0)) return;
                }
            }
            (hasStair, stairX, stairZ, stairAlongZ) = bestStair;
            foreach (var room in rooms) room.placed = false;
            foreach (var (room, x, z) in best) { room.placed = true; room.x = x; room.z = z; }
            SuggestOpenings();
        }
    }
}
