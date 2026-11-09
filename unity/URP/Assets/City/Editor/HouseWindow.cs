using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    internal sealed partial class HouseWindow : EditorWindow
    {
        private enum Tool { Ambientes, Aberturas, Escalera }
        private static HousePlanState state => HouseSession.State;
        private HousePlan Plan => state.plan;
        private int floor, roomId;
        private Tool tool;
        private bool stairAlongZ, showRoof, showPlan2D;
        private HouseEdge? selectedEdge;
        private Vector2 scroll;
        private float orbit = 35, tilt = 43, zoom = 1;
        private string message, lastOutput;
        private bool previewDirty = true;
        private PreviewRenderUtility preview;
        private HouseBuild assembled;

        [MenuItem("Ciudad/Constructor de casas")]
        private static void Open()
        {
            var window = GetWindow<HouseWindow>("Constructor de casas");
            var main = EditorGUIUtility.GetMainWindowPosition();
            if (main.width > 0 && !main.Overlaps(window.position))
                window.position = new Rect(main.x + 40, main.y + 65, Mathf.Min(1020, main.width - 80), Mathf.Min(820, main.height - 100));
        }

        private void OnEnable()
        {
            minSize = new Vector2(640, 460);
            wantsMouseMove = true;
            message ??= HouseSession.LoadError;
            HouseSession.Changed += OnSessionChanged;
        }

        private void OnDisable()
        {
            HouseSession.Changed -= OnSessionChanged;
            ClearPreview();
        }

        private void OnSessionChanged(bool undo)
        {
            floor = Mathf.Clamp(floor, 0, Plan.floors - 1);
            if (undo || !Plan.openings.Contains(selectedOpening)) selectedOpening = movingOpening = null;
            if (undo) selectedEdge = null;
            previewDirty = true;
            message = null;
            Repaint();
        }

        private static void Edit(string action, Action change) => HouseSession.Edit(action, change);

        private void OnGUI()
        {
            scroll = EditorGUILayout.BeginScrollView(scroll);
            FileControls();
            DrawVisualEditor();
            PreviewControls();
            Settings();
            Program();
            showPlan2D = EditorGUILayout.Foldout(showPlan2D, "Plano 2D", true);
            if (showPlan2D) DrawPlan();
            EditorGUILayout.EndScrollView();
        }

        private void FileControls()
        {
            EditorGUILayout.BeginHorizontal();
            if (GUILayout.Button("Nuevo"))
                Edit("Nuevo plano", () => { state.plan = new HousePlan(); floor = roomId = 0; selectedEdge = null; });
            if (GUILayout.Button("Abrir JSON"))
            {
                string path = EditorUtility.OpenFilePanel("Abrir plano de casa", "", "json");
                if (path.Length > 0) Run(() => LoadPlan(path));
            }
            if (GUILayout.Button("Guardar JSON"))
            {
                string path = EditorUtility.SaveFilePanel("Guardar plano de casa", "", Plan.name, "json");
                if (path.Length > 0) Run(() =>
                {
                    string temporary = path + "." + Guid.NewGuid().ToString("N") + ".tmp";
                    try
                    {
                        File.WriteAllText(temporary, JsonUtility.ToJson(Plan, true));
                        if (File.Exists(path)) File.Replace(temporary, path, null);
                        else File.Move(temporary, path);
                        message = "Plano guardado en " + path;
                    }
                    finally { if (File.Exists(temporary)) File.Delete(temporary); }
                });
            }
            if (GUILayout.Button(new GUIContent("Construir en la escena", "Modo construcción sobre la Scene view, como en los Sims.")))
                HouseSceneTool.Activate();
            using (new EditorGUI.DisabledScope(lastOutput == null))
                if (GUILayout.Button("Abrir último recorrido") && EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                    Run(() => EditorSceneManager.OpenScene(lastOutput + "/Recorrido.unity"));
            EditorGUILayout.EndHorizontal();
            string activePlan = HouseBuild.PlanPathForScene(SceneManager.GetActiveScene().path);
            if (activePlan != null)
            {
                if (File.Exists(activePlan))
                {
                    if (GUILayout.Button("Editar plano del recorrido abierto"))
                        Run(() => LoadPlan(activePlan));
                }
                else
                    EditorGUILayout.HelpBox("Este recorrido se generó antes de guardar el plano junto a la escena. Cargá el original con Abrir JSON.", MessageType.Info);
            }
            if (!string.IsNullOrWhiteSpace(message)) EditorGUILayout.HelpBox(message, MessageType.None);
        }

        private void LoadPlan(string path)
        {
            var imported = HousePlan.Read(File.ReadAllText(path));
            Edit("Abrir plano", () =>
            {
                state.plan = imported;
                var room = Plan.rooms.FirstOrDefault(item => item.floor == 0 && item.placed) ?? Plan.rooms.FirstOrDefault();
                floor = room?.floor ?? 0;
                roomId = room?.id ?? 0;
                tool = Tool.Ambientes;
                selectedEdge = null;
                selectedOpening = movingOpening = null;
            });
            message = "Plano cargado. Seleccioná un ambiente y usá la grilla de Planta 2D.";
        }

        private void Settings()
        {
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Proyecto", EditorStyles.boldLabel);
            string name = EditorGUILayout.DelayedTextField("Nombre", Plan.name);
            if (name != Plan.name) Edit("Cambiar nombre", () => Plan.name = name);
            int w = Modules("Ancho de grilla (m)", Plan.width), d = Modules("Fondo de grilla (m)", Plan.depth);
            if (w != Plan.width || d != Plan.depth)
                Edit("Cambiar dimensiones", () => { Plan.width = w; Plan.depth = d; Plan.CleanOpenings(); selectedEdge = null; });
            var front = (HouseFront)EditorGUILayout.EnumPopup("Frente", Plan.front);
            if (front != Plan.front) Edit("Cambiar frente", () =>
            {
                Plan.front = front;
                foreach (var garage in Plan.rooms.Where(room => room.kind == HouseRoom.Cochera))
                {
                    (int w, int d) size = Plan.FrontDirection.y == 0 ? (2, 1) : (1, 2);
                    if (garage.width != size.w || garage.depth != size.d) garage.placed = false;
                    (garage.width, garage.depth) = size;
                }
                Plan.CleanOpenings();
            });
            int style = EditorGUILayout.Popup("Estilo", (int)Plan.style,
                new[] { "Contemporánea · revoque y techo plano", "Ladrillo visto · techo de chapa a dos aguas" });
            if (style != (int)Plan.style) Edit("Cambiar estilo", () => Plan.style = (HouseStyle)style);
            int floors = 1 + EditorGUILayout.Popup("Pisos", Plan.floors - 1, new[] { "1 · Planta baja", "2 · Planta baja y alta" });
            if (floors != Plan.floors) SetFloors(floors, false);
            int area = Plan.Cells(0).Count + (Plan.floors == 2 ? Plan.Cells(1).Count : 0);
            EditorGUILayout.LabelField($"Grilla {w * 4} × {d * 4} m · {area * 16} m² de huella acumulada");
        }

        private static int Modules(string label, int modules)
        {
            int meters = EditorGUILayout.DelayedIntField(label, modules * HousePlan.Module);
            return Mathf.Clamp(Mathf.RoundToInt(meters / (float)HousePlan.Module), 1, HousePlan.MaxGrid);
        }

        private void SetFloors(int floors, bool showUpper)
        {
            Edit("Cambiar niveles", () =>
            {
                Plan.floors = floors;
                if (floors == 1)
                {
                    Plan.hasStair = false;
                    foreach (var room in Plan.rooms.Where(room => room.floor == 1))
                    {
                        room.floor = 0;
                        room.placed = false;
                    }
                    floor = 0;
                }
                if (showUpper) { floor = 1; tool = Plan.hasStair ? Tool.Ambientes : Tool.Escalera; }
                Plan.CleanOpenings();
                selectedEdge = null;
            });
        }

        private void Program()
        {
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Programa de ambientes", EditorStyles.boldLabel);
            foreach (HouseRoom kind in Enum.GetValues(typeof(HouseRoom)))
            {
                int current = Plan.rooms.Count(room => room.kind == kind);
                int count = Mathf.Clamp(EditorGUILayout.DelayedIntField(kind.ToString(), current), 0, current + HousePlan.MaxRooms - Plan.rooms.Count);
                if (count != current) Edit("Cambiar programa", () => ChangeCount(kind, current, count));
            }

            EditorGUILayout.BeginHorizontal();
            if (GUILayout.Button("Proponer planta")) Edit("Proponer planta", () => { Plan.Suggest(); selectedEdge = null; });
            if (GUILayout.Button("Dibujar desde cero"))
                Edit("Limpiar distribución", () =>
                {
                    foreach (var room in Plan.rooms) room.placed = false;
                    Plan.hasStair = false;
                    Plan.openings.Clear();
                    Plan.furnishings.Clear();
                    Plan.props.Clear();
                    Plan.paints.Clear();
                    selectedEdge = null;
                    tool = Tool.Ambientes;
                });
            if (GUILayout.Button("Completar aberturas")) Edit("Completar aberturas", Plan.CompleteOpenings);
            EditorGUILayout.EndHorizontal();

            foreach (var room in Plan.rooms.OrderBy(room => room.kind).ThenBy(room => room.id))
            {
                EditorGUILayout.BeginHorizontal();
                if (GUILayout.Toggle(roomId == room.id, room.Label, "Button", GUILayout.Width(135)))
                    if (roomId != room.id) { roomId = room.id; floor = room.floor; tool = Tool.Ambientes; }
                GUILayout.Label($"{room.width * 4} × {room.depth * 4} m · {room.width * room.depth * 16} m²", GUILayout.Width(155));
                GUILayout.Label((room.placed ? "Ubicado" : "Pendiente") + $" · Piso {room.floor + 1}");
                EditorGUILayout.EndHorizontal();
            }

            var selected = Plan.rooms.Find(room => room.id == roomId);
            if (selected == null) return;
            using (new EditorGUI.DisabledScope(selected.kind == HouseRoom.Cochera))
            {
                int w = Modules("Ancho de " + selected.Label + " (m)", selected.width);
                int d = Modules("Fondo de " + selected.Label + " (m)", selected.depth);
                int f = EditorGUILayout.Popup("Nivel de " + selected.Label, selected.floor,
                    Plan.floors == 2 ? new[] { "Planta baja", "Planta alta" } : new[] { "Planta baja" });
                if (w != selected.width || d != selected.depth || f != selected.floor)
                    Edit("Cambiar ambiente", () =>
                    {
                        if (f != selected.floor) { selected.placed = false; floor = f; }
                        (selected.width, selected.depth, selected.floor) = (w, d, f);
                        Plan.CleanOpenings();
                    });
            }
            if (selected.placed && GUILayout.Button("Quitar del plano · " + selected.Label))
                Edit("Quitar ambiente", () => { selected.placed = false; Plan.CleanOpenings(); });
        }

        private void ChangeCount(HouseRoom kind, int previous, int count)
        {
            if (count < previous)
            {
                var removed = Plan.rooms.Where(room => room.kind == kind).OrderBy(room => room.placed)
                    .ThenByDescending(room => room.id).Take(previous - count).Select(room => room.id).ToHashSet();
                Plan.rooms.RemoveAll(room => removed.Contains(room.id));
                Plan.furnishings.RemoveAll(item => removed.Contains(item.room));
            }
            for (int n = previous; n < count; n++)
            {
                int id = Enumerable.Range(1, HousePlan.MaxRooms).First(candidate => Plan.rooms.All(room => room.id != candidate));
                var room = new HouseRoomSpec { id = id, kind = kind, floor = kind == HouseRoom.Cochera ? 0 : floor };
                if (kind == HouseRoom.Cochera) (room.width, room.depth) = Plan.FrontDirection.y == 0 ? (2, 1) : (1, 2);
                Plan.rooms.Add(room);
                if (roomId == 0) roomId = id;
            }
            if (Plan.rooms.All(room => room.id != roomId)) roomId = Plan.rooms.FirstOrDefault()?.id ?? 0;
            Plan.CleanOpenings();
        }

        private void DrawPlan()
        {
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Planta 2D", EditorStyles.boldLabel);
            if (Plan.floors == 2)
            {
                int next = GUILayout.Toolbar(floor, new[] { "Planta baja", "Planta alta" });
                if (next != floor) { floor = next; selectedEdge = null; }
            }
            tool = (Tool)GUILayout.Toolbar((int)tool, Plan.floors == 2
                ? new[] { "Ambientes", "Aberturas", "Escalera" } : new[] { "Ambientes", "Aberturas" });
            if (tool == Tool.Escalera)
            {
                stairAlongZ = EditorGUILayout.Popup("Sentido de subida", stairAlongZ ? 1 : 0, new[] { "Oeste → Este", "Sur → Norte" }) == 1;
                if (Plan.hasStair && GUILayout.Button("Quitar escalera"))
                    Edit("Quitar escalera", () => { Plan.hasStair = false; Plan.CleanOpenings(); });
            }
            string help = tool switch
            {
                Tool.Aberturas => "Hacé clic en el centro de un muro. Los puntos amarillos marcan dónde se puede colocar la entrada.",
                Tool.Escalera => "Marcá la celda de arranque. La escalera sube hacia la siguiente celda en el sentido indicado.",
                _ => "Seleccioná un ambiente y hacé clic en su esquina suroeste para ubicarlo o moverlo."
            };
            EditorGUILayout.LabelField($"Frente: {Plan.front} · 1 celda = 4 × 4 m");
            EditorGUILayout.HelpBox(help, MessageType.Info);
            var cells = Plan.Cells(floor);
            var lower = floor == 1 ? Plan.Cells(0) : new Dictionary<Vector2Int, int>();
            float tile = Mathf.Min(47, (position.width - 60) / Plan.width);
            var rect = GUILayoutUtility.GetRect(tile * Plan.width, tile * Plan.depth, GUILayout.ExpandWidth(false));
            EditorGUI.DrawRect(rect, new Color(.115f, .13f, .16f));
            Rect Cell(int x, int z) => new(rect.x + x * tile, rect.y + (Plan.depth - z - 1) * tile, tile, tile);
            Vector2 Canvas(Vector2 point) => new(rect.x + point.x * tile / 4, rect.yMax - point.y * tile / 4);
            foreach (var cell in new RectInt(0, 0, Plan.width, Plan.depth).allPositionsWithin)
            {
                var box = Cell(cell.x, cell.y);
                int owner = HousePlan.Owner(cells, cell);
                var color = new Color(.18f, .20f, .23f);
                if (lower.ContainsKey(cell)) color = new Color(.31f, .34f, .39f);
                if (owner > 0)
                {
                    color = Color.HSVToRGB(Mathf.Repeat(owner * .618f, 1), .45f, owner == roomId ? .88f : .58f);
                    if (floor == 1 && !lower.ContainsKey(cell)) color = new Color(.76f, .32f, .27f);
                }
                if (owner == HousePlan.StairId) color = new Color(.76f, .50f, .19f);
                EditorGUI.DrawRect(new Rect(box.x + 1, box.y + 1, box.width - 2, box.height - 2), color);
                if (owner > 0) GUI.Label(box, owner.ToString(), EditorStyles.centeredGreyMiniLabel);
                if (owner == HousePlan.StairId) GUI.Label(box, cell == Plan.Landing(floor) ? "Desc." : "Hueco", EditorStyles.centeredGreyMiniLabel);
            }

            var edges = Plan.Edges(floor, cells).ToArray();
            foreach (var edge in edges)
            {
                var at = Canvas(edge.Center);
                var opening = Plan.openings.Find(item => item.Touches(edge));
                var color = opening?.kind switch
                {
                    HouseOpening.Puerta => Color.green,
                    HouseOpening.Entrada => new Color(1, .75f, .15f),
                    HouseOpening.Ventana => Color.cyan,
                    HouseOpening.Portón => new Color(1, .44f, .15f),
                    _ => Color.white
                };
                float thickness = selectedEdge.HasValue && selectedEdge.Value.Equals(edge) ? 5 : 2;
                float length = opening == null ? tile - 2 : tile * .48f;
                EditorGUI.DrawRect(edge.alongX
                    ? new Rect(at.x - length / 2, at.y - thickness / 2, length, thickness)
                    : new Rect(at.x - thickness / 2, at.y - length / 2, thickness, length), color);
                if (tool == Tool.Aberturas && Plan.Allowed(edge, cells).Contains(HouseOpening.Entrada))
                    EditorGUI.DrawRect(new Rect(at.x - 3, at.y - 3, 6, 6), new Color(1, .75f, .15f));
            }

            var input = Event.current;
            if (input.type == EventType.MouseDown && input.button == 0 && Expand(rect, 6).Contains(input.mousePosition))
            {
                if (tool == Tool.Aberturas)
                {
                    var closest = edges.OrderBy(edge => (Canvas(edge.Center) - input.mousePosition).sqrMagnitude).ToArray();
                    if (closest.Length > 0 && Vector2.Distance(Canvas(closest[0].Center), input.mousePosition) < Mathf.Max(8, tile * .45f))
                        selectedEdge = closest[0];
                }
                else if (rect.Contains(input.mousePosition))
                {
                    int x = Mathf.FloorToInt((input.mousePosition.x - rect.x) / tile);
                    int z = Plan.depth - 1 - Mathf.FloorToInt((input.mousePosition.y - rect.y) / tile);
                    PlaceOnGrid(x, z);
                }
                input.Use();
                Repaint();
            }
            if (tool == Tool.Aberturas && selectedEdge.HasValue && edges.Contains(selectedEdge.Value))
                EditOpening(selectedEdge.Value, cells);
        }

        private static Rect Expand(Rect box, float padding) => new(box.x - padding, box.y - padding, box.width + padding * 2, box.height + padding * 2);

        private void PlaceOnGrid(int x, int z)
        {
            if (tool == Tool.Escalera)
            {
                PlaceStair(x, z);
                return;
            }
            var room = Plan.rooms.Find(item => item.id == roomId);
            if (room == null || room.floor != floor) { message = "Seleccioná un ambiente de este piso."; return; }
            PlaceRoom(room, new RectInt(x, z, room.width, room.depth));
        }

        private void PlaceStair(int x, int z)
        {
            var area = new RectInt(x, z, stairAlongZ ? 1 : 2, stairAlongZ ? 2 : 1);
            if (!Plan.Contains(area)) { message = "La escalera necesita dos celdas dentro de la grilla."; return; }
            Edit("Ubicar escalera", () =>
            {
                (Plan.hasStair, Plan.stairX, Plan.stairZ, Plan.stairAlongZ) = (true, x, z, stairAlongZ);
                Plan.CleanOpenings();
            });
        }

        private void PlaceRoom(HouseRoomSpec room, RectInt area)
        {
            if (!Plan.Contains(area)) { message = "El ambiente sale de la grilla."; return; }
            Edit("Ubicar " + room.Label, () => Plan.MoveRoom(room, area));
        }

        private void EditOpening(HouseEdge edge, Dictionary<Vector2Int, int> cells)
        {
            var allowed = Plan.Allowed(edge, cells).ToArray();
            if (Plan.openings.Any(item => item.Touches(edge) && !string.IsNullOrEmpty(item.assetId)))
            {
                EditorGUILayout.HelpBox("Editá este marco desde la paleta 3D.", MessageType.Info);
                return;
            }
            var current = Plan.openings.Find(item => item.edge.Equals(edge));
            int index = Array.IndexOf(allowed, current?.kind ?? HouseOpening.Muro);
            int next = EditorGUILayout.Popup(edge.ToString(), Mathf.Max(0, index),
                allowed.Select(kind => kind == HouseOpening.Entrada ? "Entrada principal" : kind.ToString()).ToArray());
            if (next != index)
                Edit("Cambiar abertura", () => Plan.SetOpening(edge, allowed[next], HousePlan.Owner(cells, edge.Positive) != 0));
            if (current?.kind == HouseOpening.Puerta)
            {
                bool intoPositive = EditorGUILayout.Toggle("Abre hacia " + (edge.alongX ? "norte" : "este"), current.intoPositive);
                if (intoPositive != current.intoPositive) Edit("Girar puerta", () => current.intoPositive = intoPositive);
            }
        }

        private void PreviewControls()
        {
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Vista 3D y generación", EditorStyles.boldLabel);
            var errors = Plan.Validate();
            EditorGUILayout.BeginHorizontal();
            if (floor == 0 && GUILayout.Button("Agregar o editar planta alta"))
            {
                if (Plan.floors == 1) SetFloors(2, true);
                else { floor = 1; selectedEdge = null; }
            }
            if (GUILayout.Button("Completar aberturas")) Edit("Completar aberturas", Plan.CompleteOpenings);
            using (new EditorGUI.DisabledScope(errors.Count > 0))
                if (GUILayout.Button("Generar casa")) Run(() =>
                {
                    lastOutput = HouseBuild.Publish(Plan, out var warnings);
                    message = "Casa generada en " + lastOutput + (warnings.Length == 0 ? "" : "\n" + string.Join("\n", warnings));
                    EditorGUIUtility.PingObject(AssetDatabase.LoadMainAssetAtPath(lastOutput + "/Casa.prefab"));
                });
            EditorGUILayout.EndHorizontal();

            foreach (var error in errors.Take(14))
                EditorGUILayout.HelpBox(error, MessageType.Error);
            if (assembled == null) return;
            foreach (var error in assembled.Errors.Take(10)) EditorGUILayout.HelpBox(error, MessageType.Error);
            foreach (var warning in assembled.Warnings.Take(10)) EditorGUILayout.HelpBox(warning, MessageType.Warning);
            FurnitureControls();
        }

        private void RefreshPreview()
        {
            ClearOpeningGhost();
            assembled?.Dispose();
            if (preview == null)
            {
                preview = new PreviewRenderUtility();
                preview.camera.clearFlags = CameraClearFlags.Color;
                preview.camera.backgroundColor = new Color(.15f, .17f, .21f);
                preview.camera.orthographic = true;
                bool hdrp = GraphicsSettings.defaultRenderPipeline?.GetType().Name.Contains("HD") == true;
                preview.lights[0].intensity = hdrp ? 20000 : 1.45f;
                preview.lights[0].transform.rotation = Quaternion.Euler(42, -35, 0);
                preview.lights[1].intensity = hdrp ? 7500 : .55f;
                preview.lights[1].transform.rotation = Quaternion.Euler(35, 130, 0);
                preview.ambientColor = new Color(.52f, .52f, .55f);
            }
            assembled = new HouseBuild(Plan, preview.camera.gameObject.scene);
            try { assembled.Assemble(); }
            catch { ClearPreview(); throw; }
            previewDirty = false;
        }

        private void FurnitureControls()
        {
            var selected = Plan.rooms.Find(room => room.id == roomId);
            if (selected == null) return;
            EditorGUILayout.LabelField("Muebles · " + selected.Label, EditorStyles.boldLabel);
            using (new EditorGUI.DisabledScope(previewDirty))
                foreach (var item in assembled.Furniture.Where(item => item.room == selected.id))
                {
                    var custom = Plan.furnishings.Find(value => value.room == item.room && value.slot == item.slot);
                    EditorGUILayout.LabelField(item.label + (item.placed ? "" : " · Pendiente"));
                    EditorGUILayout.BeginHorizontal();
                    float startX = custom?.x ?? (item.placed ? item.x : (selected.x + selected.width * .5f) * 4);
                    float startZ = custom?.z ?? (item.placed ? item.z : (selected.z + selected.depth * .5f) * 4);
                    float startYaw = custom?.yaw ?? item.yaw;
                    float x = EditorGUILayout.DelayedFloatField("X (m)", startX);
                    float z = EditorGUILayout.DelayedFloatField("Z (m)", startZ);
                    float yaw = EditorGUILayout.DelayedFloatField("Giro (°)", startYaw);
                    EditorGUILayout.EndHorizontal();
                    EditorGUILayout.BeginHorizontal();
                    bool omitted = EditorGUILayout.ToggleLeft("Omitir", custom?.omitted == true, GUILayout.Width(90));
                    if (custom != null && GUILayout.Button("Restaurar automático"))
                        Edit("Restaurar mueble", () => Plan.furnishings.Remove(custom));
                    else if ((x != startX || z != startZ || yaw != startYaw || omitted != (custom?.omitted == true)) &&
                        float.IsFinite(x) && float.IsFinite(z) && float.IsFinite(yaw))
                        Edit("Ajustar mueble", () =>
                        {
                            if (custom != null) Plan.furnishings.Remove(custom);
                            Plan.furnishings.Add(new HouseFurnishing { room = item.room, slot = item.slot, x = x, z = z, yaw = yaw, omitted = omitted });
                        });
                    EditorGUILayout.EndHorizontal();
                }
        }

        private void Run(Action action)
        {
            try { action(); }
            catch (Exception exception) { message = exception.Message; }
        }

        private void ClearPreview()
        {
            ClearOpeningGhost();
            assembled?.Dispose();
            assembled = null;
            preview?.Cleanup();
            preview = null;
        }
    }
}
