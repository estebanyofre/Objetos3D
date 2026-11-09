using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    internal sealed class HouseBuild : IDisposable
    {
        private const string Catalog = "Assets/City/Generated";
        private const string Outputs = Catalog + "/Casas";
        private const string SceneTemplate = "Assets/City/Editor/CasaVacia.unity";
        private const float WallHeight = 3f;
        // Medidas de las uniones: medio espesor del muro, parapeto de la azotea, albardilla y zócalo bajo el piso.
        private const float HalfWall = .125f;
        private const float ParapetTop = 3.45f;
        private const float CopingHeight = .04f;
        private const float CopingOverhang = .03f;
        private const float PlinthDepth = .25f;
        private const float PlinthTop = .10f;
        private const float Proud = .015f;
        private const float Seal = .003f;
        private readonly HousePlan plan;
        private readonly string output;
        private readonly Func<string, GameObject> prefabs;
        private readonly List<Mesh> meshes = new();
        public readonly List<string> Errors = new(), Warnings = new();
        public readonly List<(int floor, Transform level, Transform roof)> Levels = new();
        public readonly List<HousePlacedFurniture> Furniture = new();
        public readonly Dictionary<HouseEdge, GameObject> WallObjects = new();
        public readonly Dictionary<int, GameObject> PropObjects = new();
        // Piezas que cierran las esquinas en L. Llevan los dos muros que unen para seguir la vista de muros bajos.
        public readonly List<(GameObject joint, HouseEdge a, HouseEdge b)> Joints = new();
        private HashSet<Vector2Int> levelAbove = new();
        private HashSet<Vector2Int> levelBelow = new();
        private bool levelGable;
        public readonly GameObject Root;

        public HouseBuild(HousePlan plan, Scene scene, string output = null, Func<string, GameObject> prefabs = null)
        {
            this.plan = plan;
            this.output = output;
            this.prefabs = prefabs ?? Prefab;
            Root = new GameObject(string.IsNullOrWhiteSpace(plan.name) ? "Casa" : plan.name);
            SceneManager.MoveGameObjectToScene(Root, scene);
        }

        public static GameObject Prefab(string id) => AssetDatabase.LoadAssetAtPath<GameObject>($"{Catalog}/Prefabs/{id}.prefab");

        public static string PlanPathForScene(string scenePath)
        {
            const string sceneName = "/Recorrido.unity";
            if (string.IsNullOrEmpty(scenePath) || !scenePath.StartsWith(Outputs + "/", StringComparison.Ordinal) ||
                !scenePath.EndsWith(sceneName, StringComparison.Ordinal))
                return null;
            return scenePath.Substring(0, scenePath.Length - sceneName.Length) + "/Plano.json";
        }

        private Material Material(string slug)
        {
            var material = AssetDatabase.LoadAssetAtPath<Material>($"{Catalog}/Materials/{slug}.mat");
            if (material == null) Error($"Falta el material {slug} del catálogo.");
            return material;
        }

        public void Error(string text)
        {
            if (!Errors.Contains(text)) Errors.Add(text);
        }

        public GameObject Place(string id, Vector3 point, float yaw, Transform parent, string label)
        {
            var asset = prefabs(id);
            if (asset == null) { Error($"{label}: falta el prefab {id}. Importá los prefabs del catálogo."); return null; }
            var instance = (GameObject)PrefabUtility.InstantiatePrefab(asset, parent);
            instance.name = id + " · " + label;
            instance.transform.SetLocalPositionAndRotation(point, Quaternion.Euler(0, yaw, 0));
            return instance;
        }

        public static Vector3 Point(Vector2 point, float y = 0) => new(point.x, y, point.y);

        private static Transform Group(string name, Transform parent, Vector3 position = default)
        {
            var group = new GameObject(name).transform;
            group.SetParent(parent, false);
            group.localPosition = position;
            return group;
        }

        public void Assemble()
        {
            var ground = plan.Cells(0);
            var upper = plan.Cells(1);
            for (int floor = 0; floor < plan.floors; floor++)
            {
                var cells = floor == 0 ? ground : upper;
                var level = Group(floor == 0 ? "Planta baja" : "Planta alta", Root.transform, Vector3.up * floor * HousePlan.Storey);
                var floors = Group("Pisos", level);
                var walls = Group("Muros y aberturas", level);
                var roof = Group("Cubiertas", level);
                Levels.Add((floor, level, roof));
                foreach (var cell in cells.Keys.OrderBy(cell => cell.y).ThenBy(cell => cell.x))
                {
                    var center = new Vector3(cell.x * 4 + 2, 0, cell.y * 4 + 2);
                    var owner = cells[cell];
                    var room = plan.rooms.Find(item => item.id == owner);
                    if (floor == 1 && owner == HousePlan.StairId)
                        CutFloor(cell, floors);
                    else if (room?.kind == HouseRoom.Cochera)
                        Box(floors, "Piso de hormigón", center - Vector3.up * .125f, new Vector3(4, .25f, 4),
                            Material(string.IsNullOrEmpty(room.floorMaterial) ? "hormigon" : room.floorMaterial));
                    else
                        Finish(Place("city-481", center, 0, floors, $"Piso ({cell.x}, {cell.y})"), "roble_natural", room?.floorMaterial);
                }
                var openings = plan.openings.Where(item => item.edge.floor == floor && plan.FitsWall(item, cells, out _)).ToArray();
                var exposed = LevelContext(floor, cells, upper);
                foreach (var edge in plan.Edges(floor, cells))
                    Wall(edge, cells, openings, walls);
                Corners(floor, cells, walls);

                if (levelGable)
                    GableRoof(roof, exposed);
                else
                    foreach (var cell in exposed.OrderBy(cell => cell.y).ThenBy(cell => cell.x))
                        FlatRoof(roof, cell, exposed);

                foreach (var room in plan.rooms.Where(room => room.placed && room.floor == floor && plan.Contains(room.Area)))
                    HouseFurniture.Place(this, plan, room, cells, Group(room.Label, level));
                var decor = plan.props.Select((item, index) => (item, index)).Where(pair => pair.item.floor == floor).ToArray();
                if (decor.Length > 0)
                {
                    var group = Group("Muebles colocados", level);
                    foreach (var (item, index) in decor) PlaceProp(item, index, group);
                }
            }
            if (plan.floors == 2 && plan.hasStair && plan.Contains(plan.Stair))
                Stair(Levels[0].level, Levels[1].level);
        }

        // Cambia la terminación de un módulo del catálogo conservando el resto de sus materiales.
        private void Finish(GameObject instance, string original, string slug)
        {
            if (instance == null || string.IsNullOrEmpty(slug)) return;
            var source = Material(original);
            var target = Material(slug);
            if (source == null || target == null) return;
            foreach (var renderer in instance.GetComponentsInChildren<MeshRenderer>(true))
            {
                var materials = renderer.sharedMaterials;
                bool changed = false;
                for (int i = 0; i < materials.Length; i++)
                    if (materials[i] == source) { materials[i] = target; changed = true; }
                if (changed) renderer.sharedMaterials = materials;
            }
        }

        public static MeshRenderer[] Lod0(GameObject instance)
        {
            var renderers = instance.GetComponentsInChildren<MeshRenderer>();
            var lod0 = renderers.Where(renderer => renderer.name.EndsWith("_LOD0", StringComparison.Ordinal)).ToArray();
            return lod0.Length > 0 ? lod0 : renderers;
        }

        public static Bounds Measure(IReadOnlyList<MeshRenderer> renderers)
        {
            var bounds = renderers[0].bounds;
            for (int i = 1; i < renderers.Count; i++) bounds.Encapsulate(renderers[i].bounds);
            return bounds;
        }

        private void PlaceProp(HouseProp item, int index, Transform parent)
        {
            var asset = HouseDecor.Furniture(item.assetId);
            var instance = Place(item.assetId, Vector3.zero, item.yaw, parent, asset?.Name ?? item.assetId);
            if (instance == null) return;
            var renderers = Lod0(instance);
            float bottom = renderers.Length == 0 ? 0 : Measure(renderers).min.y - parent.position.y;
            instance.transform.localPosition = new Vector3(item.x, item.elevation - bottom, item.z);
            PropObjects[index] = instance;
        }

        // Prepara lo que necesitan los remates de un nivel: losa encima, techo de abajo y si el techo es a dos aguas.
        private HashSet<Vector2Int> LevelContext(int floor, Dictionary<Vector2Int, int> cells, Dictionary<Vector2Int, int> upper)
        {
            var exposed = cells.Keys.Where(cell => floor > 0 || !upper.ContainsKey(cell)).ToHashSet();
            levelAbove = floor == 0 && plan.floors == 2 ? upper.Keys.ToHashSet() : new HashSet<Vector2Int>();
            levelBelow = floor == 1 ? plan.Cells(0).Keys.ToHashSet() : new HashSet<Vector2Int>();
            levelGable = plan.style == HouseStyle.LadrilloVisto && floor == plan.floors - 1 && exposed.Count > 0 &&
                exposed.Count == (exposed.Max(cell => cell.x) - exposed.Min(cell => cell.x) + 1) *
                    (exposed.Max(cell => cell.y) - exposed.Min(cell => cell.y) + 1);
            return exposed;
        }

        private enum Crowning { Ninguno, Faja, Parapeto }
        private enum Footing { Ninguno, Zocalo, Babeta }

        // Qué remata un muro exterior arriba (faja hasta la planta alta o parapeto de azotea) y abajo
        // (zócalo de hormigón sobre el terreno o babeta de chapa donde la planta alta apoya sobre una azotea).
        private (Crowning top, Footing bottom, int outward, Vector2Int outside) Profile(HouseEdge edge, Dictionary<Vector2Int, int> cells)
        {
            int negative = HousePlan.Owner(cells, edge.Negative), positive = HousePlan.Owner(cells, edge.Positive);
            if ((negative == 0) == (positive == 0)) return (Crowning.Ninguno, Footing.Ninguno, 0, default);
            var inside = negative == 0 ? edge.Positive : edge.Negative;
            var outside = negative == 0 ? edge.Negative : edge.Positive;
            var top = levelAbove.Contains(inside) ? Crowning.Faja : levelGable ? Crowning.Ninguno : Crowning.Parapeto;
            var bottom = edge.floor == 0 ? Footing.Zocalo : levelBelow.Contains(outside) ? Footing.Babeta : Footing.Ninguno;
            return (top, bottom, negative == 0 ? -1 : 1, outside);
        }

        // Terminación vista de una cara de muro y la distancia de su plano al eje. Null si es el revoque del muro.
        private (Material material, float extent, float bottom)? Skin(HouseEdge edge, bool positiveSide, Dictionary<Vector2Int, int> cells)
        {
            int owner = HousePlan.Owner(cells, positiveSide ? edge.Positive : edge.Negative);
            int other = HousePlan.Owner(cells, positiveSide ? edge.Negative : edge.Positive);
            bool clad = plan.style == HouseStyle.LadrilloVisto && owner == 0 && other != 0;
            var paint = plan.paints.Find(item => item.edge.Equals(edge) && item.positive == positiveSide);
            if (paint != null) return (Material(paint.material), clad ? .157f : .1305f, .10f);
            if (clad) return (Material("ladrillo_visto"), .1535f, 0);
            return null;
        }

        private (float bottom, float top, Material material) FootingSpan(Footing footing) => footing == Footing.Zocalo
            ? (-PlinthDepth, PlinthTop, Material("hormigon"))
            : (-.03f, PlinthTop + .02f, Material("acero_galvanizado"));

        // Remates de un muro exterior. Los zócalos y la faja sobresalen un poco del paramento, como en obra.
        private void Crown(Transform wall, HouseEdge edge, Dictionary<Vector2Int, int> cells)
        {
            var (top, bottom, outward, _) = Profile(edge, cells);
            if (outward == 0) return;
            var skin = Skin(edge, outward > 0, cells);
            float extent = skin?.extent ?? HalfWall;
            var revoque = Material("revoque");

            void Layer(string name, float low, float high, float inner, float outer, Material material, bool collision = false)
            {
                if (high - low < .001f || material == null) return;
                var point = new Vector3(0, (low + high) * .5f, outward * (inner + outer) * .5f);
                Box(wall, name, point, new Vector3(HousePlan.Module, high - low, outer - inner), material, collision,
                    UvAlong(edge, point));
            }

            if (top == Crowning.Parapeto)
            {
                Layer("Parapeto", WallHeight - Seal, ParapetTop, -HalfWall, HalfWall, revoque, true);
                if (skin.HasValue) Layer("Revestimiento del parapeto", WallHeight - Seal, ParapetTop, HalfWall, extent, skin.Value.material);
                Layer("Albardilla", ParapetTop, ParapetTop + CopingHeight, -HalfWall - CopingOverhang, extent + CopingOverhang,
                    Material("acero_galvanizado"));
            }
            else if (top == Crowning.Faja)
            {
                Layer("Losa en el borde", WallHeight - Seal, HousePlan.Storey, -HalfWall, HalfWall, revoque, true);
                Layer("Faja entre plantas", WallHeight - Seal, HousePlan.Storey + PlinthTop, HalfWall, extent + Proud,
                    skin?.material ?? revoque);
            }
            if (bottom != Footing.Ninguno)
            {
                var (low, high, material) = FootingSpan(bottom);
                Layer(bottom == Footing.Zocalo ? "Zócalo de hormigón" : "Babeta de chapa", low, high, 0, extent + Proud, material);
            }
        }

        // Cierra las esquinas en L: cada muro termina en el eje del otro y deja libre un cuadrante en el lado convexo.
        private void Corners(int floor, Dictionary<Vector2Int, int> cells, Transform parent)
        {
            var walls = plan.Edges(floor, cells).ToHashSet();
            var vertices = walls.SelectMany(edge => new[]
            {
                new Vector2Int(edge.x, edge.z), edge.alongX ? new Vector2Int(edge.x + 1, edge.z) : new Vector2Int(edge.x, edge.z + 1)
            }).Distinct().OrderBy(vertex => vertex.y).ThenBy(vertex => vertex.x).ToArray();
            foreach (var vertex in vertices)
            foreach (int sx in new[] { -1, 1 })
            foreach (int sz in new[] { -1, 1 })
            {
                if (walls.Contains(new HouseEdge(floor, sx > 0 ? vertex.x : vertex.x - 1, vertex.y, true)) ||
                    walls.Contains(new HouseEdge(floor, vertex.x, sz > 0 ? vertex.y : vertex.y - 1, false))) continue;
                var alongX = new HouseEdge(floor, sx > 0 ? vertex.x - 1 : vertex.x, vertex.y, true);
                var alongZ = new HouseEdge(floor, vertex.x, sz > 0 ? vertex.y - 1 : vertex.y, false);
                if (walls.Contains(alongX) && walls.Contains(alongZ)) Corner(vertex, sx, sz, alongX, alongZ, cells, parent);
            }
        }

        private void Corner(Vector2Int vertex, int sx, int sz, HouseEdge alongX, HouseEdge alongZ, Dictionary<Vector2Int, int> cells, Transform parent)
        {
            var joint = Group($"Unión ({vertex.x}, {vertex.y})", parent, new Vector3(vertex.x * HousePlan.Module, 0, vertex.y * HousePlan.Module));
            Joints.Add((joint.gameObject, alongX, alongZ));
            var quadrant = new Vector2Int(sx > 0 ? vertex.x : vertex.x - 1, sz > 0 ? vertex.y : vertex.y - 1);
            bool outside = HousePlan.Owner(cells, quadrant) == 0;
            // La cara del muro en X que mira al cuadrante fija el ancho en Z; la del muro en Z, el ancho en X.
            var skinX = Skin(alongX, sz > 0, cells);
            var skinZ = Skin(alongZ, sx > 0, cells);
            var skin = skinX ?? skinZ;
            float width = skinZ?.extent ?? HalfWall, depth = skinX?.extent ?? HalfWall;
            var profileX = Profile(alongX, cells);
            var profileZ = Profile(alongZ, cells);

            // Cada bloque entra unos milímetros en los muros vecinos para que la junta no deje pasar luz.
            void Block(string name, float x, float z, float bottom, float top, Material material, bool collision = false)
            {
                if (top - bottom < .001f || material == null) return;
                var center = new Vector3(sx * (x - Seal) * .5f, (bottom + top) * .5f, sz * (z - Seal) * .5f);
                Box(joint, name, center, new Vector3(x + Seal, top - bottom, z + Seal), material, collision,
                    new Vector2(vertex.x * HousePlan.Module + vertex.y * HousePlan.Module + center.x + center.z,
                        alongX.floor * HousePlan.Storey + center.y));
            }

            var revoque = Material("revoque");
            Block("Esquina", HalfWall, HalfWall, 0, WallHeight, revoque, true);
            if (skin.HasValue)
                Block("Esquina revestida", width, depth, Mathf.Min(skinX?.bottom ?? WallHeight, skinZ?.bottom ?? WallHeight),
                    WallHeight, skin.Value.material);
            if (profileX.top == Crowning.Parapeto && profileZ.top == Crowning.Parapeto)
            {
                Block("Esquina del parapeto", HalfWall, HalfWall, WallHeight - Seal, ParapetTop, revoque, true);
                if (outside && skin.HasValue) Block("Esquina revestida del parapeto", width, depth, WallHeight - Seal, ParapetTop, skin.Value.material);
                Block("Esquina de la albardilla", (outside ? width : HalfWall) + CopingOverhang, (outside ? depth : HalfWall) + CopingOverhang,
                    ParapetTop, ParapetTop + CopingHeight, Material("acero_galvanizado"));
            }
            else if (profileX.top == Crowning.Faja && profileZ.top == Crowning.Faja)
            {
                Block("Esquina de la losa", HalfWall, HalfWall, WallHeight - Seal, HousePlan.Storey, revoque, true);
                if (outside)
                    Block("Esquina de la faja", width + Proud, depth + Proud, WallHeight - Seal, HousePlan.Storey + PlinthTop, skin?.material ?? revoque);
            }
            if (outside && profileX.bottom != Footing.Ninguno && profileX.bottom == profileZ.bottom)
            {
                var (low, high, material) = FootingSpan(profileX.bottom);
                Block(profileX.bottom == Footing.Zocalo ? "Esquina del zócalo" : "Esquina de la babeta", width + Proud, depth + Proud, low, high, material);
            }
        }

        public void AssembleWallPreview(int floor, IEnumerable<HouseEdge> edges, Dictionary<Vector2Int, int> cells, HouseAperture[] openings)
        {
            LevelContext(floor, cells, plan.Cells(1));
            var level = Group("Previsualización del muro", Root.transform, Vector3.up * floor * HousePlan.Storey);
            foreach (var edge in edges) Wall(edge, cells, openings, level);
        }

        private void Wall(HouseEdge edge, Dictionary<Vector2Int, int> cells, HouseAperture[] openings, Transform parent)
        {
            var cuts = openings.Where(item => item.Touches(edge)).ToArray();
            var fixedOpening = cuts.Length == 1 && cuts[0].edge.Equals(edge) && string.IsNullOrEmpty(cuts[0].assetId)
                ? cuts[0].kind : HouseOpening.Muro;
            var wall = Group(edge.ToString(), parent, Point(edge.Center));
            WallObjects.Add(edge, wall.gameObject);
            wall.localRotation = Quaternion.Euler(0, edge.alongX ? 0 : 90, 0);
            string module = cuts.Length == 0 ? "city-482" : fixedOpening switch
            {
                HouseOpening.Puerta or HouseOpening.Entrada => "city-484",
                HouseOpening.Ventana => "city-485",
                _ => null
            };
            if (module != null) Place(module, Vector3.zero, 0, wall, "Paño");
            int negative = HousePlan.Owner(cells, edge.Negative), positive = HousePlan.Owner(cells, edge.Positive);
            bool brickExterior = plan.style == HouseStyle.LadrilloVisto && (negative == 0 || positive == 0);
            if (module == null || brickExterior)
            {
                foreach (var section in Sections(edge, cuts))
                {
                    if (module == null)
                    {
                        Box(wall, "Paño ajustado", section.center, section.size, Material("revoque"),
                            uvOrigin: UvAlong(edge, section.center));
                        if (section.center.y - section.size.y / 2 < .001f)
                            foreach (int side in new[] { -1, 1 })
                                Box(wall, "Zócalo", new Vector3(section.center.x, .05f, side * .131f),
                                    new Vector3(section.size.x, .10f, .012f), Material("roble_natural"), collision: false);
                    }
                    if (brickExterior)
                    {
                        var point = section.center + Vector3.forward * (negative == 0 ? -.141f : .141f);
                        Box(wall, "Revestimiento exterior", point, new Vector3(section.size.x, section.size.y, .025f),
                            Material("ladrillo_visto"), collision: false, uvOrigin: UvAlong(edge, point));
                    }
                }
            }
            foreach (bool positiveSide in new[] { false, true })
            {
                var paint = plan.paints.Find(item => item.edge.Equals(edge) && item.positive == positiveSide);
                if (paint == null) continue;
                var finish = Material(paint.material);
                bool clad = brickExterior && (positiveSide ? positive : negative) == 0;
                float face = (clad ? .155f : .1285f) * (positiveSide ? 1 : -1);
                foreach (var section in Sections(edge, cuts))
                {
                    // El zócalo de madera queda a la vista por debajo de la pintura.
                    float bottom = Mathf.Max(section.center.y - section.size.y * .5f, .10f);
                    float top = section.center.y + section.size.y * .5f;
                    if (top - bottom < .001f) continue;
                    var point = new Vector3(section.center.x, (bottom + top) * .5f, face);
                    Box(wall, "Pintura", point, new Vector3(section.size.x, top - bottom, .004f), finish,
                        collision: false, uvOrigin: UvAlong(edge, point));
                }
            }
            Crown(wall, edge, cells);
            foreach (var item in cuts.Where(item => item.edge.Equals(edge)))
            {
                var point = new Vector3(edge.alongX ? item.offset : -item.offset, item.Bottom, 0);
                if (item.kind == HouseOpening.Portón) Gate(wall, point, item.intoPositive);
                else
                {
                    bool positiveFace = item.kind == HouseOpening.Ventana && string.IsNullOrEmpty(item.assetId)
                        ? negative == 0 : item.intoPositive;
                    Place(item.Asset.Id, point, positiveFace ? 0 : 180, wall, item.Asset.Name);
                }
            }
        }

        private static Vector2 UvAlong(HouseEdge edge, Vector3 point) =>
            new((edge.alongX ? edge.Center.x + point.x : edge.Center.y - point.x), edge.floor * HousePlan.Storey + point.y);

        private static IEnumerable<(Vector3 center, Vector3 size)> Sections(HouseEdge edge, HouseAperture[] cuts)
        {
            float center = (edge.Along + .5f) * HousePlan.Module;
            float sign = edge.alongX ? 1 : -1;
            var spans = cuts.Select(item =>
            {
                float a = (item.Start - center) * sign, b = (item.End - center) * sign;
                return (left: Mathf.Max(-2, Mathf.Min(a, b)), right: Mathf.Min(2, Mathf.Max(a, b)), item.Bottom, item.Top);
            }).OrderBy(span => span.left);
            float cursor = -2;
            foreach (var span in spans)
            {
                if (span.left - cursor > .001f) yield return Section(cursor, span.left, 0, WallHeight);
                if (span.Bottom > .001f) yield return Section(span.left, span.right, 0, span.Bottom);
                if (WallHeight - span.Top > .001f) yield return Section(span.left, span.right, span.Top, WallHeight);
                cursor = Mathf.Max(cursor, span.right);
            }
            if (2 - cursor > .001f) yield return Section(cursor, 2, 0, WallHeight);
        }

        private static (Vector3 center, Vector3 size) Section(float left, float right, float bottom, float top) =>
            (new Vector3((left + right) * .5f, (bottom + top) * .5f, 0), new Vector3(right - left + Seal * 2, top - bottom + Seal * 2, .25f));
        private void Gate(Transform wall, Vector3 point, bool intoPositive)
        {
            var gate = Place("city-167", point, intoPositive ? 180 : 0, wall, "Portón levadizo");
            if (gate == null || output == null) return;
            if (gate.TryGetComponent<CityInteraction>(out _)) return;
            PrefabUtility.UnpackPrefabInstance(gate, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            var names = new[] { "Hoja_", "Bastidor de hoja_", "Roseta_", "Manija_", "Bocallave_" };
            var leafParts = gate.GetComponentsInChildren<MeshRenderer>().Where(renderer =>
                names.Any(prefix => renderer.name.StartsWith(prefix, StringComparison.Ordinal))).ToArray();
            if (!leafParts.Any(item => item.name.StartsWith("Hoja_", StringComparison.Ordinal)) ||
                !leafParts.Any(item => item.name.StartsWith("Bastidor de hoja_", StringComparison.Ordinal)))
            {
                Error("city-167: no se identificaron la hoja y el bastidor del portón.");
                return;
            }

            var leaf = Group("Hoja animada", gate.transform, new Vector3(0, 1.05f, 0));
            foreach (var part in leafParts)
            {
                part.transform.SetParent(leaf, true);
                foreach (var collider in part.GetComponents<Collider>()) Object.DestroyImmediate(collider);
            }
            var bounds = leafParts.First(item => item.name == "Hoja_LOD0").bounds;
            var colliderLeaf = leaf.gameObject.AddComponent<BoxCollider>();
            colliderLeaf.center = leaf.InverseTransformPoint(bounds.center);
            colliderLeaf.size = new Vector3(2.36f, 2.06f, .075f);
            // La cara interior del asset importado mira a -Z local.
            string clipName = AssetDatabase.GenerateUniqueAssetPath(output + "/Porton.anim");
            var clip = new AnimationClip { name = "Motion", frameRate = 30 };
            foreach (var (property, closed, open) in new[]
            {
                ("localEulerAnglesRaw.x", 0f, 90f),
                ("m_LocalPosition.y", 1.05f, 2.17f),
                ("m_LocalPosition.z", 0f, -.99f)
            })
                clip.SetCurve(leaf.name, typeof(Transform), property,
                    new AnimationCurve(new Keyframe(0, closed), new Keyframe(1, open), new Keyframe(2, closed)));
            AssetDatabase.CreateAsset(clip, clipName);
            string path = AssetDatabase.GenerateUniqueAssetPath(output + "/Porton.controller");
            var controller = AnimatorController.CreateAnimatorControllerAtPathWithClip(path, clip);
            var motion = controller.layers[0].stateMachine.defaultState;
            motion.name = "Motion";
            EditorUtility.SetDirty(motion);
            gate.AddComponent<Animator>().runtimeAnimatorController = controller;
            gate.AddComponent<CityInteraction>().Configure(new Collider[] { colliderLeaf }, 1);
        }

        private void FlatRoof(Transform parent, Vector2Int cell, HashSet<Vector2Int> exposed)
        {
            var center = new Vector3(cell.x * 4 + 2, WallHeight, cell.y * 4 + 2);
            var roof = Place("city-483", center, 0, parent, $"Cubierta ({cell.x}, {cell.y})");
            if (roof == null) return;
            // El módulo trae remates en sus dos caras Z. Solo quedan en el perímetro.
            foreach (var renderer in roof.GetComponentsInChildren<MeshRenderer>())
            {
                if (!renderer.name.StartsWith("Babeta", StringComparison.Ordinal) &&
                    !renderer.name.StartsWith("Gotero", StringComparison.Ordinal)) continue;
                var local = roof.transform.InverseTransformPoint(renderer.bounds.center);
                if (exposed.Contains(cell + (local.z > 0 ? Vector2Int.up : Vector2Int.down)))
                    renderer.gameObject.SetActive(false);
            }
            var zinc = Material("acero_galvanizado");
            foreach (int sign in new[] { -1, 1 })
                if (!exposed.Contains(cell + sign * Vector2Int.right))
                    Box(parent, "Remate lateral", center + new Vector3(sign * 2.006f, .235f, 0),
                        new Vector3(.018f, .075f, 4), zinc, collision: false);
        }

        private void GableRoof(Transform parent, HashSet<Vector2Int> cells)
        {
            float left = cells.Min(cell => cell.x) * 4, right = (cells.Max(cell => cell.x) + 1) * 4;
            float near = cells.Min(cell => cell.y) * 4, far = (cells.Max(cell => cell.y) + 1) * 4;
            bool ridgeAlongZ = far - near >= right - left;
            float span = ridgeAlongZ ? right - left : far - near;
            float length = ridgeAlongZ ? far - near : right - left;
            var roof = Group("Techo a dos aguas", parent, new Vector3((left + right) / 2, WallHeight, (near + far) / 2));
            if (!ridgeAlongZ) roof.localRotation = Quaternion.Euler(0, 90, 0);
            const float pitch = 25;
            float rise = span * .5f * Mathf.Tan(pitch * Mathf.Deg2Rad);
            float slope = (span * .5f + .25f) / Mathf.Cos(pitch * Mathf.Deg2Rad);
            foreach (int sign in new[] { -1, 1 })
            {
                var panel = Box(roof, "Faldón de chapa", new Vector3(sign * (span * .5f + .25f) * .5f,
                    rise - (span * .5f + .25f) * .5f * Mathf.Tan(pitch * Mathf.Deg2Rad), 0),
                    new Vector3(slope, .10f, length + .50f), Material("acero_galvanizado"));
                panel.localRotation = Quaternion.Euler(0, 0, -sign * pitch);
                // El frontón es macizo: va del filo interior del muro a la cara del revestimiento, sin escalón bajo el alero.
                var mesh = GablePrism(span, rise, sign * (length * .5f + .1535f), sign * (length * .5f - HalfWall));
                var front = Surface(roof, "Frontón de ladrillo", Vector3.zero, mesh, Material("ladrillo_visto"));
                front.gameObject.AddComponent<MeshCollider>().sharedMesh = mesh;
            }
            foreach (var cell in cells)
                Box(parent, "Cielorraso", new Vector3(cell.x * 4 + 2, WallHeight + .03f, cell.y * 4 + 2),
                    new Vector3(4, .06f, 4), Material("revoque"));
        }

        // Prisma triangular con caras planas. Cada cara se orienta hacia afuera del sólido.
        private static Mesh GablePrism(float span, float rise, float outer, float inner)
        {
            var vertices = new List<Vector3>();
            var triangles = new List<int>();
            var uv = new List<Vector2>();
            var centroid = new Vector3(0, rise / 3, (outer + inner) * .5f);
            Vector3 P(float x, float y, float z) => new(x, y, z);
            void Face(params Vector3[] corners)
            {
                var middle = corners.Aggregate(Vector3.zero, (sum, point) => sum + point) / corners.Length;
                int start = vertices.Count;
                vertices.AddRange(corners);
                bool flat = Mathf.Abs(corners[0].z - corners[1].z) < .001f && Mathf.Abs(corners[1].z - corners[2].z) < .001f;
                uv.AddRange(corners.Select(point => flat ? new Vector2(point.x, point.y) : new Vector2(point.z, point.x + point.y)));
                for (int i = 1; i + 1 < corners.Length; i++)
                {
                    int a = start, b = start + i, c = start + i + 1;
                    var normal = Vector3.Cross(corners[i] - corners[0], corners[i + 1] - corners[0]);
                    if (Vector3.Dot(normal, middle - centroid) < 0) (b, c) = (c, b);
                    triangles.AddRange(new[] { a, b, c });
                }
            }
            float half = span * .5f;
            Face(P(-half, 0, outer), P(0, rise, outer), P(half, 0, outer));
            Face(P(-half, 0, inner), P(0, rise, inner), P(half, 0, inner));
            Face(P(-half, 0, outer), P(-half, 0, inner), P(0, rise, inner), P(0, rise, outer));
            Face(P(half, 0, outer), P(0, rise, outer), P(0, rise, inner), P(half, 0, inner));
            Face(P(-half, 0, outer), P(half, 0, outer), P(half, 0, inner), P(-half, 0, inner));
            var mesh = new Mesh { name = "Frontón" };
            mesh.SetVertices(vertices);
            mesh.SetTriangles(triangles, 0);
            mesh.SetUVs(0, uv);
            mesh.RecalculateNormals();
            mesh.RecalculateTangents();
            mesh.RecalculateBounds();
            return mesh;
        }

        private void CutFloor(Vector2Int cell, Transform parent)
        {
            var origin = plan.Stair.min;
            float start = (plan.stairAlongZ ? cell.y - origin.y : cell.x - origin.x) * 4;
            float end = start + 4;
            float gapStart = Mathf.Max(start, HousePlan.StairStart), gapEnd = Mathf.Min(end, HousePlan.StairEnd);
            FloorStrip(start, gapStart, -2, 2);
            FloorStrip(gapEnd, end, -2, 2);
            FloorStrip(gapStart, gapEnd, -2, -HousePlan.WellHalfWidth);
            FloorStrip(gapStart, gapEnd, HousePlan.WellHalfWidth, 2);
            void FloorStrip(float a, float b, float c, float d)
            {
                if (b - a <= .001f) return;
                var center = StairPoint((a + b) * .5f, (c + d) * .5f);
                var size = StairSize(b - a, d - c, .23f);
                Box(parent, "Losa del hueco", center - Vector3.up * .135f, size, Material("hormigon"));
                Box(parent, "Terminación del hueco", center - Vector3.up * .01f,
                    StairSize(b - a, d - c, .02f), Material("roble_natural"));
            }
        }

        private Vector3 StairPoint(float along, float across, float y = 0) => plan.stairAlongZ
            ? new Vector3(plan.stairX * 4 + 2 + across, y, plan.stairZ * 4 + along)
            : new Vector3(plan.stairX * 4 + along, y, plan.stairZ * 4 + 2 + across);

        private Vector3 StairSize(float along, float across, float y) => plan.stairAlongZ
            ? new Vector3(across, y, along) : new Vector3(along, y, across);

        private void Stair(Transform parent, Transform upper)
        {
            var group = Group("Escalera · variante constructiva de city-486", parent);
            var guards = Group("Protecciones del hueco", upper);
            const int risers = 18;
            float rise = HousePlan.Storey / risers;
            float tread = (HousePlan.StairEnd - HousePlan.StairStart) / (risers - 1);
            var concrete = Material("hormigon");
            var metal = Material("acero_galvanizado");
            for (int i = 0; i < risers - 1; i++)
            {
                float y = rise * (i + 1);
                float along = HousePlan.StairStart + (i + .5f) * tread;
                Box(group, $"Peldaño {i + 1}", StairPoint(along, 0, y / 2), StairSize(tread, 1.25f, y), concrete);
                Box(group, "Nariz antideslizante", StairPoint(along - tread / 2 + .025f, 0, y + .001f),
                    StairSize(.05f, 1.19f, .007f), metal, collision: false);
            }
            foreach (int sign in new[] { -1, 1 })
            {
                float side = sign * .59f;
                Rail(group, StairPoint(HousePlan.StairStart, side, rise + .88f),
                    StairPoint(HousePlan.StairEnd, side, HousePlan.Storey + .88f), metal, false);
                for (int i = 0; i < risers; i += 4)
                    Box(group, "Parante", StairPoint(HousePlan.StairStart + i * tread, side, (i + 1) * rise + .44f),
                        new Vector3(.045f, .88f, .045f), metal, collision: false);
                Rail(guards, StairPoint(HousePlan.StairStart, sign * .78f, .88f),
                    StairPoint(HousePlan.StairEnd, sign * .78f, .88f), metal, true);
            }
            Rail(guards, StairPoint(HousePlan.StairStart - .03f, -.78f, .88f),
                StairPoint(HousePlan.StairStart - .03f, .78f, .88f), metal, true);
        }

        private void Rail(Transform parent, Vector3 start, Vector3 end, Material material, bool guard)
        {
            var delta = end - start;
            var center = (start + end) * .5f;
            var bar = Box(parent, "Pasamanos", center, new Vector3(.05f, .05f, delta.magnitude), material, collision: false);
            bar.localRotation = Quaternion.LookRotation(delta);
            if (!guard) return;
            var barrier = bar.gameObject.AddComponent<BoxCollider>();
            barrier.center = Vector3.down * .41f;
            barrier.size = new Vector3(.06f, .88f, delta.magnitude);
            int divisions = Mathf.CeilToInt(delta.magnitude / 1.2f);
            for (int i = 0; i <= divisions; i++)
                Box(parent, "Parante de protección", Vector3.Lerp(start, end, i / (float)divisions) - Vector3.up * .43f,
                    new Vector3(.045f, .86f, .045f), material, collision: false);
        }

        private Transform Box(Transform parent, string name, Vector3 point, Vector3 size, Material material,
            bool collision = true, Vector2? uvOrigin = null)
        {
            var half = size * .5f;
            var vertices = new List<Vector3>();
            var indices = new List<int>();
            var uv = new List<Vector2>();
            foreach (var (normal, u, v, dimU, dimV, distance) in new[]
            {
                (Vector3.forward, Vector3.right, Vector3.up, size.x, size.y, half.z),
                (Vector3.back, Vector3.left, Vector3.up, size.x, size.y, half.z),
                (Vector3.right, Vector3.back, Vector3.up, size.z, size.y, half.x),
                (Vector3.left, Vector3.forward, Vector3.up, size.z, size.y, half.x),
                (Vector3.up, Vector3.right, Vector3.back, size.x, size.z, half.y),
                (Vector3.down, Vector3.right, Vector3.forward, size.x, size.z, half.y)
            })
            {
                int offset = vertices.Count;
                indices.AddRange(new[] { offset, offset + 1, offset + 2, offset, offset + 2, offset + 3 });
                foreach (var corner in new[] { new Vector2(-.5f, -.5f), new Vector2(.5f, -.5f), new Vector2(.5f, .5f), new Vector2(-.5f, .5f) })
                {
                    vertices.Add(normal * distance + u * (corner.x * dimU) + v * (corner.y * dimV));
                    uv.Add((uvOrigin ?? Vector2.zero) + new Vector2(corner.x * dimU, corner.y * dimV));
                }
            }
            var mesh = new Mesh { name = name };
            mesh.SetVertices(vertices);
            mesh.SetTriangles(indices, 0);
            mesh.SetUVs(0, uv);
            mesh.RecalculateNormals();
            mesh.RecalculateTangents();
            var item = Surface(parent, name, point, mesh, material);
            if (collision) item.gameObject.AddComponent<BoxCollider>().size = size;
            return item;
        }

        private Transform Surface(Transform parent, string name, Vector3 point, Mesh mesh, Material material)
        {
            var item = Group(name, parent, point);
            item.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
            item.gameObject.AddComponent<MeshRenderer>().sharedMaterial = material;
            meshes.Add(mesh);
            return item;
        }

        private void SaveMeshes()
        {
            if (meshes.Count == 0) return;
            string path = output + "/Geometria.asset";
            AssetDatabase.CreateAsset(meshes[0], path);
            foreach (var mesh in meshes.Skip(1)) AssetDatabase.AddObjectToAsset(mesh, path);
        }

        public void Dispose()
        {
            if (Root != null) Object.DestroyImmediate(Root);
            foreach (var mesh in meshes)
                if (mesh != null && !EditorUtility.IsPersistent(mesh)) Object.DestroyImmediate(mesh);
        }

        public static string Publish(HousePlan plan, out string[] warnings)
        {
            var errors = plan.Validate();
            if (errors.Count > 0) throw new InvalidOperationException(string.Join("\n", errors));
            if (!AssetDatabase.IsValidFolder(Outputs)) AssetDatabase.CreateFolder(Catalog, "Casas");
            string name = string.Concat((plan.name ?? "").Select(c => char.IsLetterOrDigit(c) || c is '-' or '_' ? c : '_')).Trim('_');
            string path = AssetDatabase.GenerateUniqueAssetPath(Outputs + "/" + (name.Length == 0 ? "Casa" : name.Substring(0, Math.Min(name.Length, 40))));
            if (string.IsNullOrEmpty(AssetDatabase.CreateFolder(Outputs, Path.GetFileName(path))))
                throw new IOException("No se pudo crear la carpeta de la casa.");
            var previous = SceneManager.GetActiveScene();
            Scene scene = default;
            try
            {
                if (SceneManager.GetSceneByPath(SceneTemplate).isLoaded)
                    throw new InvalidOperationException("Cerrá CasaVacia.unity antes de generar el recorrido.");
                scene = EditorSceneManager.OpenScene(SceneTemplate, OpenSceneMode.Additive);
                using var build = new HouseBuild(plan, scene, path);
                build.Assemble();
                if (build.Errors.Count > 0) throw new InvalidOperationException(string.Join("\n", build.Errors));
                build.SaveMeshes();
                var prefab = PrefabUtility.SaveAsPrefabAsset(build.Root, path + "/Casa.prefab", out bool saved);
                if (!saved || prefab == null) throw new IOException("No se pudo guardar Casa.prefab.");
                Object.DestroyImmediate(build.Root);
                var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
                instance.name = string.IsNullOrWhiteSpace(plan.name) ? "Casa" : plan.name;
                SetupScene(plan, scene);
                string scenePath = path + "/Recorrido.unity";
                if (!EditorSceneManager.SaveScene(scene, scenePath))
                    throw new IOException("No se pudo guardar Recorrido.unity.");
                string planPath = PlanPathForScene(scenePath);
                File.WriteAllText(planPath, JsonUtility.ToJson(plan, true));
                AssetDatabase.ImportAsset(planPath);
                AssetDatabase.SaveAssets();
                warnings = build.Warnings.ToArray();
                return path;
            }
            catch
            {
                if (scene.IsValid()) EditorSceneManager.CloseScene(scene, true);
                AssetDatabase.DeleteAsset(path);
                throw;
            }
            finally
            {
                if (scene.IsValid() && scene.isLoaded) EditorSceneManager.CloseScene(scene, true);
                if (previous.IsValid() && previous.isLoaded) SceneManager.SetActiveScene(previous);
            }
        }

        private static void SetupScene(HousePlan plan, Scene scene)
        {
            SceneManager.SetActiveScene(scene);
            bool hdrp = GraphicsSettings.defaultRenderPipeline != null &&
                GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD");
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.transform.rotation = Quaternion.Euler(45, -135, 0);
            sun.intensity = hdrp ? 30000 : 1.3f;
            sun.shadows = LightShadows.Soft;
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(.48f, .49f, .53f);
            foreach (var room in plan.rooms.Where(room => room.placed))
            {
                var light = new GameObject("Luz · " + room.Label).AddComponent<Light>();
                light.type = LightType.Point;
                light.transform.position = new Vector3((room.x + room.width * .5f) * 4,
                    room.floor * HousePlan.Storey + 2.65f, (room.z + room.depth * .5f) * 4);
                light.range = 8;
                light.intensity = hdrp ? 140 : 2.2f;
                light.shadows = LightShadows.Soft;
            }
            var terrain = GameObject.CreatePrimitive(PrimitiveType.Cube);
            terrain.name = "Terreno de recorrido";
            terrain.transform.position = new Vector3(plan.width * 2, -.185f, plan.depth * 2);
            terrain.transform.localScale = new Vector3(plan.width * 4 + 12, .3f, plan.depth * 4 + 12);
            terrain.GetComponent<MeshRenderer>().sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>($"{Catalog}/Materials/hormigon.mat");

            var entry = plan.openings.Single(item => item.kind == HouseOpening.Entrada);
            var inward = entry.edge.Normal * (HousePlan.Owner(plan.Cells(0), entry.edge.Positive) != 0 ? 1 : -1);
            var player = new GameObject("Jugador FPS");
            player.transform.SetPositionAndRotation(Point(entry.Center - inward * 2.4f, 1),
                Quaternion.LookRotation(Point(inward)));
            var capsule = player.AddComponent<CharacterController>();
            capsule.height = 1.8f;
            capsule.radius = .34f;
            capsule.stepOffset = .30f;
            var view = new GameObject("Cámara").AddComponent<Camera>();
            view.transform.SetParent(player.transform, false);
            view.transform.localPosition = Vector3.up * .75f;
            view.tag = "MainCamera";
            view.gameObject.AddComponent<AudioListener>();
            player.AddComponent<CityPlayer>().view = view;
        }
    }
}

