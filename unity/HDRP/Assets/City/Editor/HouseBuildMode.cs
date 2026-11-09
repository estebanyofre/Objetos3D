using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.ShortcutManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    internal enum HouseBuildTool { Ambiente, Muro, Abertura, Escalera, Mano, Mazo, Pintura, Muebles, Cuentagotas }
    internal enum HouseWallView { Altos, Recortados, Bajos }

    // Modo construcción en la Scene view: herramientas, cámara y vista de muros al estilo de los Sims.
    // La casa en vivo se arma con HideFlags.DontSave; la escena solo cambia al publicar.
    internal static partial class HouseBuildMode
    {
        private const string LiveName = "Casa · modo construcción";
        private const string GhostName = "Casa · previsualización";
        private const string PieceGhostName = "Mueble · previsualización";
        private const string Houses = "Assets/City/Generated/Casas/";
        private const float LowWall = .12f;
        private const float Snap = .25f;

        private enum TargetKind { Mueble, Pieza, Abertura, Muro, Ambiente, Escalera }

        private sealed class Target
        {
            public TargetKind kind;
            public float distance;
            public HousePlacedFurniture furniture;
            public int prop = -1;
            public HouseAperture opening;
            public HouseEdge edge;
            public bool positiveSide;
            public float offset, height;
            public HouseRoomSpec room;
            public Vector2Int cell;
            public GameObject instance;
        }

        private static readonly HouseBuildShortcuts Shortcuts = new();
        private static readonly HashSet<KeyCode> Held = new();
        private static readonly HashSet<HouseEdge> Lowered = new();
        private static readonly List<GameObject> HiddenWalls = new();

        private static bool running, dirty, frame;
        private static HouseBuild live, ghost;
        private static GameObject target, pieceGhost;
        private static string pieceGhostId;
        private static float pieceGhostBottom;
        private static Bounds pieceGhostLocal;
        private static Vector3 anchorPosition;
        private static Quaternion anchorRotation = Quaternion.identity;
        private static double lastTick;
        private static List<string> problems = new();

        private static int floor;
        private static HouseBuildTool tool = HouseBuildTool.Ambiente;
        private static HouseWallView walls = HouseWallView.Recortados;
        private static bool showRoof;
        private static HouseRoom roomKind = HouseRoom.Living;
        private static int pendingRoom;
        private static HouseOpeningFamily family;
        private static HouseOpeningAsset openingAsset = HouseOpeningAsset.All[0];
        private static float sill = HouseOpeningAsset.All[0].DefaultSill;
        private static bool flipDoor, stairAlongZ, paintWalls = true;
        private static string floorSlug = "roble_claro", wallSlug = "pintura_verde";
        private static HouseFurnitureFamily furnitureFamily;
        private static HouseFurnitureAsset furnitureAsset;
        private static float furnitureYaw, lift;
        private static string status, message;

        // Estado de la interacción en curso.
        private static Vector2Int? dragCell, wallStart;
        private static Target hover, selected, grabbed;
        private static Vector3 grabOffset;
        private static float grabLift;
        private static bool dragValid;
        private static string dragProblem;
        private static HouseAperture candidate;
        private static RectInt? candidateArea;
        private static HouseProp pendingProp;

        // Ambiente elegido con sus flechas para empujar muros, como en los Sims 4.
        private static int roomFocus;
        private static Vector2Int? pushSide, hoverSide;
        private static int pushLine;
        private static bool pushShared;
        private static readonly List<RectInt> PushPreview = new();
        // Trazo de pintura: se aplica al soltar, en un solo paso de Deshacer.
        private static bool stroking;
        private static readonly List<(HouseEdge edge, bool positive)> StrokeFaces = new();
        private static readonly List<int> StrokeRooms = new();
        private static bool showGrid = true, topView;
        private static Quaternion savedRotation;
        private static bool savedOrthographic;

        private static HousePlan Plan => HouseSession.Plan;
        private static Matrix4x4 Anchor => Matrix4x4.TRS(anchorPosition, anchorRotation, Vector3.one);
        private static float Base => floor * HousePlan.Storey;

        public static void Begin()
        {
            if (running) return;
            running = true;
            ShortcutManager.RegisterContext(Shortcuts);
            HouseSession.Changed += OnPlanChanged;
            EditorApplication.update += Tick;
            EditorSceneManager.sceneOpened += OnSceneOpened;
            EditorApplication.playModeStateChanged += OnPlayMode;
            AssemblyReloadEvents.beforeAssemblyReload += End;
            RemoveStrays();
            Attach();
            floor = Mathf.Clamp(floor, 0, Plan.floors - 1);
            dirty = frame = true;
            SceneView.RepaintAll();
        }

        public static void End()
        {
            if (!running) return;
            running = false;
            ShortcutManager.UnregisterContext(Shortcuts);
            HouseSession.Changed -= OnPlanChanged;
            EditorApplication.update -= Tick;
            EditorSceneManager.sceneOpened -= OnSceneOpened;
            EditorApplication.playModeStateChanged -= OnPlayMode;
            AssemblyReloadEvents.beforeAssemblyReload -= End;
            Held.Clear();
            ResetInteraction();
            ClearPieceGhost();
            ClearGhost();
            live?.Dispose();
            live = null;
            if (target != null) SceneVisibilityManager.instance.Show(target, true);
            target = null;
            SceneView.RepaintAll();
        }

        private static void OnPlanChanged(bool undo)
        {
            dirty = true;
            if (undo) ResetInteraction();
            floor = Mathf.Clamp(floor, 0, Plan.floors - 1);
            SceneView.RepaintAll();
        }

        private static void OnSceneOpened(Scene scene, OpenSceneMode mode)
        {
            if (mode != OpenSceneMode.Single) return;
            End();
            if (HouseSceneTool.IsActive) Begin();
        }

        private static void OnPlayMode(PlayModeStateChange change)
        {
            if (change == PlayModeStateChange.ExitingEditMode) End();
            if (change == PlayModeStateChange.EnteredEditMode && HouseSceneTool.IsActive) Begin();
        }

        private static void ResetInteraction()
        {
            dragCell = wallStart = null;
            hover = selected = grabbed = null;
            pushSide = hoverSide = null;
            PushPreview.Clear();
            stroking = false;
            StrokeFaces.Clear();
            StrokeRooms.Clear();
            candidate = null;
            candidateArea = null;
            pendingProp = null;
            if (GUIUtility.hotControl != 0) GUIUtility.hotControl = 0;
        }

        private static void RemoveStrays()
        {
            foreach (var item in Object.FindObjectsByType<Transform>(FindObjectsInactive.Include))
                if (item != null && item.parent == null && item.name is LiveName or GhostName or PieceGhostName &&
                    (item.gameObject.hideFlags & HideFlags.DontSaveInEditor) != 0)
                    Object.DestroyImmediate(item.gameObject);
        }

        // Busca la casa publicada que se va a editar: la seleccionada o la primera de la escena activa.
        private static GameObject FindHouse(out string folder)
        {
            folder = null;
            var chosen = Selection.activeGameObject;
            var root = chosen != null ? PrefabUtility.GetOutermostPrefabInstanceRoot(chosen) : null;
            if ((folder = HouseFolder(root)) != null) return root;
            foreach (var item in SceneManager.GetActiveScene().GetRootGameObjects())
                if ((folder = HouseFolder(item)) != null) return item;
            return null;
        }

        private static string HouseFolder(GameObject item)
        {
            if (item == null || !PrefabUtility.IsOutermostPrefabInstanceRoot(item)) return null;
            string path = PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(item);
            const string prefab = "/Casa.prefab";
            return path != null && path.StartsWith(Houses, StringComparison.Ordinal) && path.EndsWith(prefab, StringComparison.Ordinal)
                ? path.Substring(0, path.Length - prefab.Length) : null;
        }

        private static void Attach()
        {
            target = FindHouse(out string folder);
            anchorPosition = target != null ? target.transform.position : Vector3.zero;
            anchorRotation = target != null ? target.transform.rotation : Quaternion.identity;
            if (target == null)
            {
                message = "No hay una casa del constructor en la escena. Se edita el borrador desde el origen; al publicar, la casa aparece en la escena.";
                return;
            }
            SceneVisibilityManager.instance.Hide(target, true);
            Selection.activeObject = null;
            string planPath = folder + "/Plano.json";
            if (!File.Exists(planPath))
            {
                message = $"{target.name} no guardó su plano. Se edita el borrador del constructor y al publicar se reemplaza.";
                return;
            }
            try
            {
                var imported = HousePlan.Read(File.ReadAllText(planPath));
                if (JsonUtility.ToJson(imported) != JsonUtility.ToJson(Plan))
                    HouseSession.Edit("Editar casa de la escena", () => HouseSession.State.plan = imported);
                message = $"Editando {target.name}. Publicá para reemplazarla en la escena.";
            }
            catch (Exception exception) { message = exception.Message; }
        }

        private static void Temporary(GameObject root)
        {
            foreach (var item in root.GetComponentsInChildren<Transform>(true)) item.gameObject.hideFlags = HideFlags.DontSave;
            SceneVisibilityManager.instance.DisablePicking(root, true);
        }

        private static void Rebuild()
        {
            ClearGhost();
            live?.Dispose();
            live = null;
            dirty = false;
            try
            {
                live = new HouseBuild(Plan, SceneManager.GetActiveScene());
                live.Root.name = LiveName;
                live.Assemble();
            }
            catch (Exception exception) { message = exception.Message; }
            if (live?.Root != null)
            {
                Temporary(live.Root);
                live.Root.transform.SetPositionAndRotation(anchorPosition, anchorRotation);
            }
            problems = Plan.Validate();
            if (live != null) problems.AddRange(live.Errors);
            if (selected != null) selected = Resolve(selected);
        }

        // Tras reconstruir, las referencias a instancias se vuelven a buscar en la casa nueva.
        private static Target Resolve(Target item)
        {
            if (live == null) return null;
            switch (item.kind)
            {
                case TargetKind.Pieza:
                    return live.PropObjects.TryGetValue(item.prop, out var prop) ? new Target { kind = item.kind, prop = item.prop, instance = prop } : null;
                case TargetKind.Mueble:
                    var furniture = live.Furniture.Find(value => value.room == item.furniture.room && value.slot == item.furniture.slot);
                    return furniture?.instance != null ? new Target { kind = item.kind, furniture = furniture, instance = furniture.instance } : null;
                case TargetKind.Abertura:
                    return Plan.openings.Contains(item.opening) ? item : null;
                case TargetKind.Ambiente:
                    return Plan.rooms.Contains(item.room) && item.room.placed ? item : null;
                default:
                    return null;
            }
        }

        private static Vector3 ToLocal(Vector3 point) => Quaternion.Inverse(anchorRotation) * (point - anchorPosition);
        private static Vector3 ToWorld(Vector3 point) => anchorPosition + anchorRotation * point;

        private static Ray LocalRay(Vector2 mouse)
        {
            var world = HandleUtility.GUIPointToWorldRay(mouse);
            return new Ray(ToLocal(world.origin), Quaternion.Inverse(anchorRotation) * world.direction);
        }

        private static bool FloorHit(Ray ray, out Vector3 point)
        {
            point = default;
            if (!new Plane(Vector3.up, Vector3.up * Base).Raycast(ray, out float distance)) return false;
            point = ray.GetPoint(distance);
            return true;
        }

        private static Vector2Int CellOf(Vector3 point) =>
            new(Mathf.FloorToInt(point.x / HousePlan.Module), Mathf.FloorToInt(point.z / HousePlan.Module));

        private static Vector2Int ClampCell(Vector2Int cell) =>
            new(Mathf.Clamp(cell.x, 0, Plan.width - 1), Mathf.Clamp(cell.y, 0, Plan.depth - 1));

        private static bool InLot(Vector2Int cell) => Plan.Contains(new RectInt(cell, Vector2Int.one));

        private static bool PickWall(Ray ray, bool fullHeight, out HouseEdge picked, out float offset, out float height, out float distance)
        {
            picked = default;
            offset = height = 0;
            distance = float.PositiveInfinity;
            foreach (var edge in Plan.Edges(floor, Plan.Cells(floor)))
            {
                var center = HouseBuild.Point(edge.Center, Base);
                if (!new Plane(HouseBuild.Point(edge.Normal), center).Raycast(ray, out float hit) || hit >= distance) continue;
                var point = ray.GetPoint(hit) - center;
                float along = edge.alongX ? point.x : point.z;
                float top = HouseOpeningAsset.WallHeight * (fullHeight || !Lowered.Contains(edge) ? 1 : LowWall);
                if (Mathf.Abs(along) > 2.001f || point.y < 0 || point.y > top) continue;
                distance = hit;
                picked = edge;
                offset = along;
                height = point.y;
            }
            return float.IsFinite(distance);
        }

        private static bool FacePositive(Ray ray, HouseEdge edge) =>
            Vector3.Dot(ray.origin - HouseBuild.Point(edge.Center, Base), HouseBuild.Point(edge.Normal)) > 0;

        private static IEnumerable<(GameObject instance, Target target)> Objects()
        {
            if (live == null) yield break;
            foreach (var item in live.Furniture)
                if (item.placed && item.instance != null && Plan.rooms.Find(room => room.id == item.room)?.floor == floor)
                    yield return (item.instance, new Target { kind = TargetKind.Mueble, furniture = item, instance = item.instance });
            foreach (var pair in live.PropObjects)
                if (pair.Value != null && pair.Key < Plan.props.Count && Plan.props[pair.Key].floor == floor)
                    yield return (pair.Value, new Target { kind = TargetKind.Pieza, prop = pair.Key, instance = pair.Value });
        }

        // Elige lo más cercano bajo el cursor: un mueble, una abertura o un muro, o el piso de un ambiente.
        private static Target Pick(Vector2 mouse, bool objects = true, bool wallsToo = true, bool floors = true, bool fullHeight = false)
        {
            var world = HandleUtility.GUIPointToWorldRay(mouse);
            var ray = LocalRay(mouse);
            Target best = null;
            void Offer(Target item)
            {
                if (best == null || item.distance < best.distance) best = item;
            }
            if (objects)
                foreach (var (instance, item) in Objects())
                {
                    float nearest = float.PositiveInfinity;
                    foreach (var renderer in HouseBuild.Lod0(instance))
                        if (renderer.bounds.IntersectRay(world, out float hit)) nearest = Mathf.Min(nearest, hit);
                    if (!float.IsFinite(nearest)) continue;
                    item.distance = nearest;
                    Offer(item);
                }
            if (wallsToo && PickWall(ray, fullHeight, out var edge, out float offset, out float height, out float wallDistance))
            {
                float along = (edge.Along + .5f) * HousePlan.Module + offset;
                var opening = Plan.openings.Find(item => item.edge.floor == floor && item.Touches(edge) &&
                    along >= item.Start && along <= item.End && height >= item.Bottom && height <= item.Top);
                Offer(new Target
                {
                    kind = opening != null ? TargetKind.Abertura : TargetKind.Muro, opening = opening, edge = edge,
                    offset = offset, height = height, positiveSide = FacePositive(ray, edge), distance = wallDistance
                });
            }
            if (floors && FloorHit(ray, out var point))
            {
                var cell = CellOf(point);
                int owner = HousePlan.Owner(Plan.Cells(floor), cell);
                var room = owner > 0 ? Plan.rooms.Find(item => item.id == owner) : null;
                float distance = Vector3.Distance(ray.origin, point);
                if (room != null) Offer(new Target { kind = TargetKind.Ambiente, room = room, cell = cell, distance = distance });
                else if (owner == HousePlan.StairId) Offer(new Target { kind = TargetKind.Escalera, cell = cell, distance = distance });
            }
            return best;
        }

        // Aplica un cambio primero sobre una copia. Solo se registra en Deshacer si no hay problemas.
        private static bool Apply(string action, Func<HousePlan, string> change)
        {
            var probe = JsonUtility.FromJson<HousePlan>(JsonUtility.ToJson(Plan));
            string problem = change(probe);
            if (problem != null)
            {
                message = problem;
                return false;
            }
            HouseSession.Edit(action, () => change(Plan));
            message = null;
            return true;
        }

        private static void Tick()
        {
            double now = EditorApplication.timeSinceStartup;
            float delta = Mathf.Min(.1f, (float)(now - lastTick));
            lastTick = now;
            var view = SceneView.lastActiveSceneView;
            if (Held.Count == 0 || view == null) return;
            float Axis(KeyCode positive, KeyCode negative) => (Held.Contains(positive) ? 1 : 0) - (Held.Contains(negative) ? 1 : 0);
            var flat = Quaternion.Euler(0, view.rotation.eulerAngles.y, 0);
            var move = flat * new Vector3(Axis(KeyCode.D, KeyCode.A), 0, Axis(KeyCode.W, KeyCode.S));
            if (move != Vector3.zero) view.pivot += move.normalized * (Mathf.Max(2, view.size) * 1.2f * delta);
            float turn = Axis(KeyCode.E, KeyCode.Q);
            if (turn != 0) view.rotation = Quaternion.AngleAxis(-turn * 95 * delta, Vector3.up) * view.rotation;
            float zoom = Axis(KeyCode.X, KeyCode.Z);
            if (zoom != 0) view.size = Mathf.Clamp(view.size * Mathf.Exp(zoom * 1.5f * delta), 1.5f, 250);
            view.Repaint();
        }

        private static void FrameHouse(SceneView view)
        {
            var center = ToWorld(new Vector3(Plan.width * 2, Base, Plan.depth * 2));
            float size = Mathf.Max(8, Mathf.Max(Plan.width, Plan.depth) * HousePlan.Module * .7f);
            view.orthographic = false;
            view.LookAt(center, anchorRotation * Quaternion.Euler(48, 35, 0), size);
        }

        // Muros altos, recortados (como en los Sims, se bajan los que tapan la vista) o bajos.
        private static void ApplyView(SceneView view)
        {
            if (live == null) return;
            foreach (var (levelFloor, level, roof) in live.Levels)
            {
                if (level == null) continue;
                Activate(level.gameObject, levelFloor <= floor);
                Activate(roof.gameObject, levelFloor < floor || (showRoof && levelFloor == floor));
            }
            var camera = ToLocal(view.camera.transform.position);
            var forward = Quaternion.Inverse(anchorRotation) * view.camera.transform.forward;
            var look = new Vector2(forward.x, forward.z).normalized;
            var cells = Plan.Cells(floor);
            Lowered.Clear();
            foreach (var build in new[] { live, ghost })
            {
                if (build == null) continue;
                foreach (var (edge, wall) in build.WallObjects)
                {
                    if (wall == null) continue;
                    bool low = edge.floor == floor && walls switch
                    {
                        HouseWallView.Bajos => true,
                        HouseWallView.Recortados => Cut(edge, cells, camera, look),
                        _ => false
                    };
                    if (low) Lowered.Add(edge);
                    var scale = new Vector3(1, low ? LowWall : 1, 1);
                    if (wall.transform.localScale != scale) wall.transform.localScale = scale;
                }
            }
            // Una esquina baja solo si bajan los dos muros que une; si no, queda como pilar, igual que en los Sims.
            foreach (var (joint, a, b) in live.Joints)
            {
                if (joint == null) continue;
                var scale = new Vector3(1, Lowered.Contains(a) && Lowered.Contains(b) ? LowWall : 1, 1);
                if (joint.transform.localScale != scale) joint.transform.localScale = scale;
            }
        }

        private static bool Cut(HouseEdge edge, Dictionary<Vector2Int, int> cells, Vector3 camera, Vector2 look)
        {
            int negative = HousePlan.Owner(cells, edge.Negative), positive = HousePlan.Owner(cells, edge.Positive);
            var toCamera = new Vector2(camera.x - edge.Center.x, camera.z - edge.Center.y);
            if (negative == 0 || positive == 0)
                return Vector2.Dot(positive == 0 ? edge.Normal : -edge.Normal, toCamera) > 0;
            return Mathf.Abs(Vector2.Dot(edge.Normal, look)) > .45f;
        }

        private static void Activate(GameObject item, bool value)
        {
            if (item != null && item.activeSelf != value) item.SetActive(value);
        }

        public static void SceneGUI(SceneView view)
        {
            if (!running) Begin();
            var input = Event.current;
            if (input.type == EventType.Layout && dirty) Rebuild();
            if (frame && live != null)
            {
                frame = false;
                FrameHouse(view);
            }
            int control = GUIUtility.GetControlID(FocusType.Passive);
            if (input.type == EventType.Layout) HandleUtility.AddDefaultControl(control);
            if (input.type == EventType.Repaint) ApplyView(view);
            if (live == null) return;

            switch (input.GetTypeForControl(control))
            {
                case EventType.MouseMove:
                    Hover(input.mousePosition, input);
                    view.Repaint();
                    break;
                case EventType.MouseDown when input.button == 0 && !input.alt:
                    GUIUtility.hotControl = control;
                    Press(input.mousePosition, input);
                    input.Use();
                    view.Repaint();
                    break;
                case EventType.MouseDrag when GUIUtility.hotControl == control && input.button == 0:
                    Drag(input.mousePosition, input);
                    input.Use();
                    view.Repaint();
                    break;
                case EventType.MouseUp when GUIUtility.hotControl == control && input.button == 0:
                    GUIUtility.hotControl = 0;
                    Release(input.mousePosition, input);
                    input.Use();
                    view.Repaint();
                    break;
                case EventType.Repaint:
                    Draw(input.mousePosition, view);
                    break;
            }
        }

        public static void SetTool(HouseBuildTool next)
        {
            if (next == HouseBuildTool.Escalera && Plan.floors < 2)
            {
                message = "La escalera se usa con dos plantas. Agregá la planta alta primero.";
                return;
            }
            tool = next;
            ResetInteraction();
            if (tool is not (HouseBuildTool.Ambiente or HouseBuildTool.Mano)) roomFocus = 0;
            ClearGhost();
            if (tool != HouseBuildTool.Muebles) ClearPieceGhost();
            status = null;
            SceneView.RepaintAll();
        }

        private static void SetFloor(int next)
        {
            next = Mathf.Clamp(next, 0, Plan.floors - 1);
            if (next == floor) return;
            floor = next;
            roomFocus = 0;
            ResetInteraction();
            ClearGhost();
            SceneView.RepaintAll();
        }

        // ---- Atajos de teclado (solo con la herramienta activa) ----

        private static void Hold(KeyCode key, ShortcutArguments arguments)
        {
            if (arguments.stage == ShortcutStage.Begin) Held.Add(key);
            else Held.Remove(key);
            lastTick = EditorApplication.timeSinceStartup;
        }

        [ClutchShortcut("Ciudad/Construcción/Cámara adelante", typeof(HouseBuildShortcuts), KeyCode.W)]
        private static void CameraForward(ShortcutArguments arguments) => Hold(KeyCode.W, arguments);

        [ClutchShortcut("Ciudad/Construcción/Cámara atrás", typeof(HouseBuildShortcuts), KeyCode.S)]
        private static void CameraBack(ShortcutArguments arguments) => Hold(KeyCode.S, arguments);

        [ClutchShortcut("Ciudad/Construcción/Cámara izquierda", typeof(HouseBuildShortcuts), KeyCode.A)]
        private static void CameraLeft(ShortcutArguments arguments) => Hold(KeyCode.A, arguments);

        [ClutchShortcut("Ciudad/Construcción/Cámara derecha", typeof(HouseBuildShortcuts), KeyCode.D)]
        private static void CameraRight(ShortcutArguments arguments) => Hold(KeyCode.D, arguments);

        [ClutchShortcut("Ciudad/Construcción/Girar cámara a la izquierda", typeof(HouseBuildShortcuts), KeyCode.Q)]
        private static void CameraTurnLeft(ShortcutArguments arguments) => Hold(KeyCode.Q, arguments);

        [ClutchShortcut("Ciudad/Construcción/Girar cámara a la derecha", typeof(HouseBuildShortcuts), KeyCode.E)]
        private static void CameraTurnRight(ShortcutArguments arguments) => Hold(KeyCode.E, arguments);

        [ClutchShortcut("Ciudad/Construcción/Acercar", typeof(HouseBuildShortcuts), KeyCode.Z)]
        private static void CameraZoomIn(ShortcutArguments arguments) => Hold(KeyCode.Z, arguments);

        [ClutchShortcut("Ciudad/Construcción/Alejar", typeof(HouseBuildShortcuts), KeyCode.X)]
        private static void CameraZoomOut(ShortcutArguments arguments) => Hold(KeyCode.X, arguments);

        [Shortcut("Ciudad/Construcción/Girar pieza a la izquierda", typeof(HouseBuildShortcuts), KeyCode.Comma)]
        private static void TurnLeft() => Rotate(-90);

        [Shortcut("Ciudad/Construcción/Girar pieza a la derecha", typeof(HouseBuildShortcuts), KeyCode.Period)]
        private static void TurnRight() => Rotate(90);

        [Shortcut("Ciudad/Construcción/Girar pieza 45° a la izquierda", typeof(HouseBuildShortcuts), KeyCode.Comma, ShortcutModifiers.Shift)]
        private static void TurnLeftHalf() => Rotate(-45);

        [Shortcut("Ciudad/Construcción/Girar pieza 45° a la derecha", typeof(HouseBuildShortcuts), KeyCode.Period, ShortcutModifiers.Shift)]
        private static void TurnRightHalf() => Rotate(45);

        [Shortcut("Ciudad/Construcción/Subir 25 cm", typeof(HouseBuildShortcuts), KeyCode.RightBracket)]
        private static void Raise() => Elevate(Snap);

        [Shortcut("Ciudad/Construcción/Bajar 25 cm", typeof(HouseBuildShortcuts), KeyCode.LeftBracket)]
        private static void Lower() => Elevate(-Snap);

        [Shortcut("Ciudad/Construcción/Planta superior", typeof(HouseBuildShortcuts), KeyCode.PageUp)]
        private static void FloorUp() => SetFloor(floor + 1);

        [Shortcut("Ciudad/Construcción/Planta inferior", typeof(HouseBuildShortcuts), KeyCode.PageDown)]
        private static void FloorDown() => SetFloor(floor - 1);

        [Shortcut("Ciudad/Construcción/Cambiar vista de muros", typeof(HouseBuildShortcuts), KeyCode.Home)]
        private static void CycleWalls()
        {
            walls = (HouseWallView)(((int)walls + 1) % 3);
            SceneView.RepaintAll();
        }

        [Shortcut("Ciudad/Construcción/Quitar selección", typeof(HouseBuildShortcuts), KeyCode.Delete)]
        private static void DeleteSelected()
        {
            if (selected != null) Demolish(selected);
            else if (FocusRoom is { } room) Demolish(new Target { kind = TargetKind.Ambiente, room = room });
            selected = null;
            roomFocus = 0;
            SceneView.RepaintAll();
        }

        [Shortcut("Ciudad/Construcción/Cancelar", typeof(HouseBuildShortcuts), KeyCode.Escape)]
        private static void Cancel()
        {
            if (tool == HouseBuildTool.Muebles && furnitureAsset != null) { furnitureAsset = null; ClearPieceGhost(); }
            else if (roomFocus != 0 && grabbed == null && pushSide == null) roomFocus = 0;
            else if (grabbed == null && selected == null && dragCell == null && wallStart == null) SetTool(HouseBuildTool.Mano);
            if (grabbed != null) dirty = true;
            ResetInteraction();
            ClearGhost();
            SceneView.RepaintAll();
        }

        [Shortcut("Ciudad/Construcción/Ambiente", typeof(HouseBuildShortcuts), KeyCode.Alpha1)]
        private static void ToolRoom() => SetTool(HouseBuildTool.Ambiente);

        [Shortcut("Ciudad/Construcción/Muro", typeof(HouseBuildShortcuts), KeyCode.Alpha2)]
        private static void ToolWall() => SetTool(HouseBuildTool.Muro);

        [Shortcut("Ciudad/Construcción/Puertas y ventanas", typeof(HouseBuildShortcuts), KeyCode.Alpha3)]
        private static void ToolOpening() => SetTool(HouseBuildTool.Abertura);

        [Shortcut("Ciudad/Construcción/Escalera", typeof(HouseBuildShortcuts), KeyCode.Alpha4)]
        private static void ToolStair() => SetTool(HouseBuildTool.Escalera);

        [Shortcut("Ciudad/Construcción/Mano", typeof(HouseBuildShortcuts), KeyCode.Alpha5)]
        private static void ToolHand() => SetTool(HouseBuildTool.Mano);

        [Shortcut("Ciudad/Construcción/Mazo", typeof(HouseBuildShortcuts), KeyCode.Alpha6)]
        private static void ToolHammer() => SetTool(HouseBuildTool.Mazo);

        [Shortcut("Ciudad/Construcción/Pintura", typeof(HouseBuildShortcuts), KeyCode.Alpha7)]
        private static void ToolPaint() => SetTool(HouseBuildTool.Pintura);

        [Shortcut("Ciudad/Construcción/Muebles", typeof(HouseBuildShortcuts), KeyCode.Alpha8)]
        private static void ToolFurniture() => SetTool(HouseBuildTool.Muebles);

        [Shortcut("Ciudad/Construcción/Cuentagotas", typeof(HouseBuildShortcuts), KeyCode.Alpha9)]
        private static void ToolEyedropper() => SetTool(HouseBuildTool.Cuentagotas);

        // Las mismas letras que el modo construcción de los Sims 4. La E sigue girando la cámara, así que el cuentagotas usa la I.
        [Shortcut("Ciudad/Construcción/Ambiente (Sims)", typeof(HouseBuildShortcuts), KeyCode.P)]
        private static void ToolRoomLetter() => SetTool(HouseBuildTool.Ambiente);

        [Shortcut("Ciudad/Construcción/Muro (Sims)", typeof(HouseBuildShortcuts), KeyCode.B)]
        private static void ToolWallLetter() => SetTool(HouseBuildTool.Muro);

        [Shortcut("Ciudad/Construcción/Mano (Sims)", typeof(HouseBuildShortcuts), KeyCode.H)]
        private static void ToolHandLetter() => SetTool(HouseBuildTool.Mano);

        [Shortcut("Ciudad/Construcción/Mazo (Sims)", typeof(HouseBuildShortcuts), KeyCode.K)]
        private static void ToolHammerLetter() => SetTool(HouseBuildTool.Mazo);

        [Shortcut("Ciudad/Construcción/Pintura (Sims)", typeof(HouseBuildShortcuts), KeyCode.R)]
        private static void ToolPaintLetter() => SetTool(HouseBuildTool.Pintura);

        [Shortcut("Ciudad/Construcción/Muebles (letra)", typeof(HouseBuildShortcuts), KeyCode.M)]
        private static void ToolFurnitureLetter() => SetTool(HouseBuildTool.Muebles);

        [Shortcut("Ciudad/Construcción/Cuentagotas (letra)", typeof(HouseBuildShortcuts), KeyCode.I)]
        private static void ToolEyedropperLetter() => SetTool(HouseBuildTool.Cuentagotas);

        [Shortcut("Ciudad/Construcción/Grilla", typeof(HouseBuildShortcuts), KeyCode.G)]
        private static void ToggleGrid()
        {
            showGrid = !showGrid;
            SceneView.RepaintAll();
        }

        [Shortcut("Ciudad/Construcción/Vista cenital", typeof(HouseBuildShortcuts), KeyCode.T)]
        private static void ToggleTopView()
        {
            var view = SceneView.lastActiveSceneView;
            if (view == null) return;
            if (topView)
            {
                view.orthographic = savedOrthographic;
                view.LookAt(view.pivot, savedRotation, view.size);
            }
            else
            {
                (savedRotation, savedOrthographic) = (view.rotation, view.orthographic);
                view.orthographic = true;
                view.LookAt(view.pivot, anchorRotation * Quaternion.Euler(90, 0, 0), view.size);
            }
            topView = !topView;
        }

        private static void Rotate(float degrees)
        {
            if (tool is HouseBuildTool.Ambiente or HouseBuildTool.Mano && FocusRoom != null &&
                (selected == null || selected.kind == TargetKind.Ambiente))
            {
                RotateRoom(degrees > 0);
                SceneView.RepaintAll();
                return;
            }
            switch (tool)
            {
                case HouseBuildTool.Muebles:
                    furnitureYaw = Mathf.Repeat(furnitureYaw + degrees, 360);
                    break;
                case HouseBuildTool.Abertura:
                    flipDoor = !flipDoor;
                    ClearGhost();
                    break;
                case HouseBuildTool.Escalera:
                    stairAlongZ = !stairAlongZ;
                    break;
                default:
                    if (selected?.instance != null) RotateObject(selected, degrees);
                    break;
            }
            SceneView.RepaintAll();
        }

        private static void Elevate(float delta)
        {
            if (tool == HouseBuildTool.Abertura && openingAsset.Family is HouseOpeningFamily.Ventanas or HouseOpeningFamily.Ventanales)
            {
                float top = Mathf.Floor((HouseOpeningAsset.WallHeight - openingAsset.Height + .001f) / Snap) * Snap;
                sill = Mathf.Clamp(HouseOpeningAsset.Align(sill + delta), 0, top);
                ClearGhost();
            }
            else if (tool == HouseBuildTool.Muebles) lift = Mathf.Clamp(lift + delta, -2, 2.5f);
            else if (selected?.kind == TargetKind.Pieza && selected.prop < Plan.props.Count)
            {
                int index = selected.prop;
                float next = Mathf.Clamp(Plan.props[index].elevation + delta, 0, 2.75f);
                HouseSession.Edit("Elevar mueble", () => Plan.props[index].elevation = next);
            }
            SceneView.RepaintAll();
        }
    }
}
