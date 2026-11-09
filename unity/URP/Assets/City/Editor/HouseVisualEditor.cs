using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace CityCatalog.Editor
{
    internal sealed partial class HouseWindow
    {
        private const float ViewHeight = 420;
        private enum VisualTool { Ver, Ambientes, Aberturas, Escalera }
        private VisualTool visualTool = VisualTool.Ambientes;
        private HouseRoom addRoom = HouseRoom.Living;
        private HouseOpeningFamily family;
        private HouseOpeningAsset paletteAsset = HouseOpeningAsset.All[0];
        private HouseAperture selectedOpening, movingOpening, ghostOpening, ghostReplacing;
        private HouseBuild wallGhost;
        private readonly List<GameObject> hiddenWalls = new();
        private float sill;
        private bool selectingOpening, orbiting, flipDoor;
        private Vector2 paletteScroll;
        private Vector2Int? roomDrag;
        private string visualStatus;

        private void DrawVisualEditor()
        {
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Construcción 3D", EditorStyles.boldLabel);
            EditorGUILayout.BeginHorizontal();
            int chosenTool = GUILayout.Toolbar((int)visualTool, Plan.floors == 2
                ? new[] { "Ver", "Ambientes", "Aberturas", "Escalera" }
                : new[] { "Ver", "Ambientes", "Aberturas" });
            var nextTool = (VisualTool)Mathf.Clamp(chosenTool, 0, Plan.floors == 2 ? 3 : 2);
            if (nextTool != visualTool)
            {
                visualTool = nextTool;
                roomDrag = null;
                movingOpening = null;
                ClearOpeningGhost();
            }
            if (Plan.floors == 2)
            {
                int nextFloor = EditorGUILayout.Popup(floor, new[] { "Planta baja", "Planta alta" }, GUILayout.Width(125));
                if (nextFloor != floor)
                {
                    floor = nextFloor;
                    roomDrag = null;
                    selectedOpening = movingOpening = null;
                    ClearOpeningGhost();
                }
            }
            if (GUILayout.Button("Cenital", GUILayout.Width(66))) { orbit = 0; tilt = 89; }
            if (GUILayout.Button("Perspectiva", GUILayout.Width(88))) { orbit = 35; tilt = 43; zoom = 1; }
            if (visualTool == VisualTool.Ver)
                showRoof = GUILayout.Toggle(showRoof, "Techo", GUILayout.Width(62));
            EditorGUILayout.EndHorizontal();

            if (visualTool == VisualTool.Ambientes) RoomToolbar();
            if (visualTool == VisualTool.Aberturas) OpeningToolbar();
            if (visualTool == VisualTool.Escalera)
                stairAlongZ = EditorGUILayout.Popup("Sentido de subida", stairAlongZ ? 1 : 0, new[] { "Oeste → Este", "Sur → Norte" }) == 1;

            var rect = GUILayoutUtility.GetRect(100, ViewHeight, GUILayout.ExpandWidth(true));
            var input = Event.current;
            if (input.type == EventType.Repaint && previewDirty) Run(RefreshPreview);
            if (preview != null && assembled != null)
            {
                FrameCamera(rect);
                ProcessVisualInput(rect, input);
                if (input.type == EventType.Repaint) RenderVisual(rect, input.mousePosition);
            }
            else if (input.type == EventType.Repaint)
                EditorGUI.DrawRect(rect, Color.black);

            string hint = visualTool switch
            {
                VisualTool.Ambientes => "Elegí un ambiente y arrastrá sobre la grilla. Un clic reubica el ambiente con sus medidas actuales.",
                VisualTool.Aberturas when selectingOpening => "Hacé clic sobre un marco para editarlo, moverlo o quitarlo.",
                VisualTool.Aberturas => "Pasá el cursor sobre un muro para ver el hueco. Hacé clic para confirmar.",
                VisualTool.Escalera => "Hacé clic en la celda de arranque de la escalera.",
                _ => "Girás la cámara arrastrando con el botón derecho y acercás con la rueda."
            };
            EditorGUILayout.LabelField(visualStatus ?? hint, EditorStyles.wordWrappedMiniLabel, GUILayout.Height(31));
        }

        private void RoomToolbar()
        {
            EditorGUILayout.BeginHorizontal();
            var rooms = Plan.rooms.Where(item => item.floor == floor).ToArray();
            if (rooms.Length > 0)
            {
                int selected = System.Array.FindIndex(rooms, item => item.id == roomId);
                int next = EditorGUILayout.Popup(Mathf.Max(0, selected), rooms.Select(item => item.Label).ToArray(), GUILayout.MinWidth(120));
                roomId = rooms[next].id;
            }
            else GUILayout.Label("Sin ambientes en este piso", GUILayout.MinWidth(120));
            addRoom = (HouseRoom)EditorGUILayout.EnumPopup(addRoom, GUILayout.Width(115));
            using (new EditorGUI.DisabledScope(Plan.rooms.Count >= HousePlan.MaxRooms || (floor > 0 && addRoom == HouseRoom.Cochera)))
                if (GUILayout.Button("Añadir ambiente", GUILayout.Width(120)))
                    Edit("Añadir ambiente", () =>
                    {
                        int count = Plan.rooms.Count(item => item.kind == addRoom);
                        ChangeCount(addRoom, count, count + 1);
                        roomId = Plan.rooms.Last().id;
                    });
            EditorGUILayout.EndHorizontal();
        }

        private void OpeningToolbar()
        {
            if (selectedOpening != null && !Plan.openings.Contains(selectedOpening)) selectedOpening = null;
            if (movingOpening != null && !Plan.openings.Contains(movingOpening)) movingOpening = null;
            EditorGUILayout.BeginHorizontal();
            int nextMode = GUILayout.Toolbar(selectingOpening ? 1 : 0, new[] { "Colocar", "Seleccionar marco" }, GUILayout.Width(218));
            selectingOpening = nextMode == 1;
            if (selectingOpening) movingOpening = null;
            var nextFamily = (HouseOpeningFamily)EditorGUILayout.EnumPopup(family, GUILayout.Width(115));
            if (nextFamily != family)
            {
                family = nextFamily;
                PickAsset(HouseOpeningAsset.All.First(item => item.Family == family));
            }
            if (paletteAsset.Family is HouseOpeningFamily.Ventanas or HouseOpeningFamily.Ventanales)
            {
                float nextSill = EditorGUILayout.DelayedFloatField("Altura base (m)", sill);
                if (nextSill != sill && float.IsFinite(nextSill)) sill = Mathf.Clamp(HouseOpeningAsset.Align(nextSill), 0,
                    Mathf.Floor((HouseOpeningAsset.WallHeight - paletteAsset.Height + .001f) / HouseOpeningAsset.Snap) * HouseOpeningAsset.Snap);
            }
            else if (paletteAsset.Family == HouseOpeningFamily.Puertas)
                flipDoor = GUILayout.Toggle(flipDoor, "Invertir apertura");
            EditorGUILayout.EndHorizontal();

            paletteScroll = EditorGUILayout.BeginScrollView(paletteScroll, true, false, GUILayout.Height(105));
            EditorGUILayout.BeginHorizontal();
            foreach (var asset in HouseOpeningAsset.All.Where(item => item.Family == family))
            {
                EditorGUILayout.BeginVertical(GUILayout.Width(128));
                var thumb = AssetDatabase.LoadAssetAtPath<Texture2D>($"Assets/City/Generated/Thumbnails/{asset.Id}.png");
                var content = new GUIContent(thumb == null ? asset.Id : "", thumb, $"{asset.Name} · {asset.Width:0.##} × {asset.Height:0.##} m");
                if (GUILayout.Toggle(paletteAsset == asset, content, "Button", GUILayout.Width(126), GUILayout.Height(63)) && paletteAsset != asset)
                    PickAsset(asset);
                GUILayout.Label(asset.Name, EditorStyles.miniLabel, GUILayout.Width(126));
                EditorGUILayout.EndVertical();
            }
            EditorGUILayout.EndHorizontal();
            EditorGUILayout.EndScrollView();

            if (selectedOpening == null)
            {
                GUILayout.Label($"{paletteAsset.Name} · {paletteAsset.Width:0.##} × {paletteAsset.Height:0.##} m", EditorStyles.miniLabel);
                return;
            }
            EditorGUILayout.BeginHorizontal();
            GUILayout.Label(selectedOpening.Asset?.Name ?? "Marco", EditorStyles.boldLabel);
            if (GUILayout.Button("Mover"))
            {
                PickAsset(selectedOpening.Asset);
                sill = selectedOpening.Bottom;
                flipDoor = selectedOpening.intoPositive != DefaultFace(selectedOpening.edge, Plan.Cells(selectedOpening.edge.floor));
                movingOpening = selectedOpening;
                selectingOpening = false;
            }
            if (GUILayout.Button("Cambiar por la pieza elegida")) ChangeSelectedOpening();
            if (GUILayout.Button("Quitar"))
                Edit("Quitar abertura", () => { Plan.openings.Remove(selectedOpening); selectedOpening = movingOpening = null; });
            EditorGUILayout.EndHorizontal();
        }

        private void PickAsset(HouseOpeningAsset asset)
        {
            if (asset == null) return;
            paletteAsset = asset;
            family = asset.Family;
            sill = asset.DefaultSill;
        }

        private void ChangeSelectedOpening()
        {
            var cells = Plan.Cells(selectedOpening.edge.floor);
            var next = OpeningAt(selectedOpening.edge, selectedOpening.offset, cells);
            if (!CanPreview(next, cells, selectedOpening, out var reason)) { message = reason; return; }
            CommitOpening(next, selectedOpening);
        }

        private void FrameCamera(Rect rect)
        {
            if (rect.width < 2 || rect.height < 2) return;
            var rotation = Quaternion.Euler(tilt, orbit, 0);
            var target = new Vector3(Plan.width * 2, visualTool == VisualTool.Ver ? Plan.floors * .9f : floor * HousePlan.Storey + .65f, Plan.depth * 2);
            float extent = Mathf.Max(6, Mathf.Sqrt(Plan.width * Plan.width + Plan.depth * Plan.depth) * 2.1f);
            preview.camera.aspect = rect.width / rect.height;
            preview.camera.orthographicSize = extent / zoom / Mathf.Min(1, preview.camera.aspect);
            preview.camera.transform.SetPositionAndRotation(target - rotation * Vector3.forward * (extent * 3), rotation);
            preview.camera.farClipPlane = extent * 7 + 12;
        }

        private Ray ViewRay(Rect rect, Vector2 mouse) =>
            preview.camera.ViewportPointToRay(new Vector3((mouse.x - rect.x) / rect.width, (rect.yMax - mouse.y) / rect.height));

        private Vector2Int? GridCell(Ray ray)
        {
            var plane = new Plane(Vector3.up, Vector3.up * floor * HousePlan.Storey);
            if (!plane.Raycast(ray, out float distance)) return null;
            var at = ray.GetPoint(distance);
            var cell = new Vector2Int(Mathf.FloorToInt(at.x / HousePlan.Module), Mathf.FloorToInt(at.z / HousePlan.Module));
            return Plan.Contains(new RectInt(cell, Vector2Int.one)) ? cell : null;
        }

        private bool PickWall(Ray ray, Dictionary<Vector2Int, int> cells, out HouseEdge picked, out float offset, out float height)
        {
            picked = default;
            offset = height = 0;
            float best = float.PositiveInfinity;
            foreach (var edge in Plan.Edges(floor, cells))
            {
                var center = HouseBuild.Point(edge.Center, floor * HousePlan.Storey);
                var plane = new Plane(HouseBuild.Point(edge.Normal), center);
                if (!plane.Raycast(ray, out float distance) || distance >= best) continue;
                var point = ray.GetPoint(distance) - center;
                float along = edge.alongX ? point.x : point.z;
                if (Mathf.Abs(along) > 2.001f || point.y < 0 || point.y > HouseOpeningAsset.WallHeight) continue;
                best = distance;
                picked = edge;
                offset = along;
                height = point.y;
            }
            return float.IsFinite(best);
        }

        private static bool DefaultFace(HouseEdge edge, Dictionary<Vector2Int, int> cells) =>
            HousePlan.Owner(cells, edge.Positive) != 0;

        private HouseAperture OpeningAt(HouseEdge edge, float offset, Dictionary<Vector2Int, int> cells)
        {
            bool exterior = HousePlan.Owner(cells, edge.Negative) == 0 || HousePlan.Owner(cells, edge.Positive) == 0;
            var kind = paletteAsset.Family switch
            {
                HouseOpeningFamily.Puertas => exterior ? HouseOpening.Entrada : HouseOpening.Puerta,
                HouseOpeningFamily.Portones => HouseOpening.Portón,
                _ => HouseOpening.Ventana
            };
            return new HouseAperture
            {
                edge = edge, kind = kind, assetId = paletteAsset.Id, offset = offset,
                sill = kind == HouseOpening.Ventana ? sill : 0,
                intoPositive = DefaultFace(edge, cells) != (paletteAsset.Family == HouseOpeningFamily.Puertas && flipDoor)
            };
        }

        private bool CanPreview(HouseAperture item, Dictionary<Vector2Int, int> cells, HouseAperture replacing, out string reason)
        {
            if (!Plan.CanPlaceOpening(item, cells, replacing, out reason)) return false;
            if (HouseBuild.Prefab(item.assetId) != null) return true;
            reason = $"Falta el prefab {item.assetId}. Importá los prefabs del catálogo.";
            return false;
        }

        private void CommitOpening(HouseAperture item, HouseAperture replacing) =>
            Edit(replacing == null ? "Colocar abertura" : "Editar abertura", () =>
            {
                Plan.PlaceOpening(item, replacing);
                selectedOpening = item;
                movingOpening = null;
            });

        private void ProcessVisualInput(Rect rect, Event input)
        {
            if (rect.width < 2 || rect.height < 2) return;
            bool inside = rect.Contains(input.mousePosition);
            if (inside && input.type == EventType.ScrollWheel)
            {
                zoom = Mathf.Clamp(zoom * Mathf.Exp(-input.delta.y * .07f), .45f, 5);
                input.Use();
                Repaint();
                return;
            }
            if (inside && input.type == EventType.MouseDown && input.button == 1) { orbiting = true; input.Use(); return; }
            if (input.type == EventType.MouseUp && input.button == 1) orbiting = false;
            if (orbiting && input.type == EventType.MouseDrag && input.button == 1)
            {
                orbit += input.delta.x * .55f;
                tilt = Mathf.Clamp(tilt + input.delta.y * .38f, 12, 89);
                input.Use();
                Repaint();
                return;
            }
            if (input.type == EventType.MouseMove || input.type == EventType.MouseDrag) Repaint();
            if (!inside)
            {
                if (input.type == EventType.MouseUp) roomDrag = null;
                return;
            }
            var ray = ViewRay(rect, input.mousePosition);
            if (input.type == EventType.MouseDown && input.button == 0)
            {
                if (visualTool == VisualTool.Ambientes && GridCell(ray) is { } origin) roomDrag = origin;
                else if (visualTool == VisualTool.Escalera && GridCell(ray) is { } stair) PlaceStair(stair.x, stair.y);
                else if (visualTool == VisualTool.Aberturas) ClickWall(ray);
                else return;
                input.Use();
                Repaint();
            }
            if (input.type == EventType.MouseUp && input.button == 0 && roomDrag.HasValue)
            {
                var room = Plan.rooms.Find(item => item.id == roomId && item.floor == floor);
                if (room != null && GridCell(ray) is { } finish)
                {
                    var area = RoomArea(room, roomDrag.Value, finish);
                    string error = RoomProblem(room, area);
                    if (error == null) PlaceRoom(room, area);
                    else message = error;
                }
                roomDrag = null;
                input.Use();
                Repaint();
            }
        }

        private void ClickWall(Ray ray)
        {
            var cells = Plan.Cells(floor);
            if (!PickWall(ray, cells, out var edge, out float offset, out float height)) return;
            if (selectingOpening)
            {
                float along = (edge.Along + .5f) * HousePlan.Module + offset;
                selectedOpening = Plan.openings.Find(item => item.Touches(edge) && along >= item.Start && along <= item.End &&
                    height >= item.Bottom && height <= item.Top);
                return;
            }
            var itemAtCursor = OpeningAt(edge, HouseOpeningAsset.Align(offset), cells);
            if (CanPreview(itemAtCursor, cells, movingOpening, out var reason)) CommitOpening(itemAtCursor, movingOpening);
            else message = reason;
        }

        private static RectInt RoomArea(HouseRoomSpec room, Vector2Int a, Vector2Int b)
        {
            if (a == b || room.kind == HouseRoom.Cochera) return new RectInt(a.x, a.y, room.width, room.depth);
            var min = Vector2Int.Min(a, b);
            return new RectInt(min, Vector2Int.Max(a, b) - min + Vector2Int.one);
        }

        private string RoomProblem(HouseRoomSpec room, RectInt area) => Plan.RoomProblem(room, floor, area);

        private void RenderVisual(Rect rect, Vector2 mouse)
        {
            foreach (var (levelFloor, level, roof) in assembled.Levels)
            {
                level.gameObject.SetActive(visualTool == VisualTool.Ver || floor == levelFloor);
                roof.gameObject.SetActive(visualTool == VisualTool.Ver && showRoof);
            }
            var ray = ViewRay(rect, mouse);
            var cells = Plan.Cells(floor);
            HouseAperture candidate = null;
            bool fits = false;
            visualStatus = null;
            if (visualTool == VisualTool.Aberturas && !selectingOpening && rect.Contains(mouse) &&
                PickWall(ray, cells, out var edge, out float offset, out _))
            {
                candidate = OpeningAt(edge, HouseOpeningAsset.Align(offset), cells);
                fits = CanPreview(candidate, cells, movingOpening, out string reason);
                visualStatus = fits ? $"{candidate.Asset.Name} · {candidate.Asset.Width:0.##} × {candidate.Asset.Height:0.##} m · {candidate.kind}" : reason;
            }
            try { ShowOpeningGhost(fits ? candidate : null, cells); }
            catch (System.Exception exception) { ClearOpeningGhost(); visualStatus = exception.Message; }
            preview.BeginPreview(rect, GUIStyle.none);
            preview.Render(true);
            GUI.DrawTexture(rect, preview.EndPreview(), ScaleMode.StretchToFill, false);

            GUI.BeginClip(rect);
            Handles.BeginGUI();
            Vector3 Project(Vector3 point)
            {
                var view = preview.camera.WorldToViewportPoint(point);
                return new Vector3(view.x * rect.width, (1 - view.y) * rect.height);
            }
            void Line(Vector3 a, Vector3 b, Color color, float thickness = 1)
            {
                Handles.color = color;
                Handles.DrawAAPolyLine(thickness, Project(a), Project(b));
            }
            float y = floor * HousePlan.Storey + .018f;
            if (visualTool is VisualTool.Ambientes or VisualTool.Escalera)
            {
                var tint = new Color(.67f, .78f, .91f, .32f);
                for (int x = 0; x <= Plan.width; x++)
                    Line(new Vector3(x * 4, y, 0), new Vector3(x * 4, y, Plan.depth * 4), tint);
                for (int z = 0; z <= Plan.depth; z++)
                    Line(new Vector3(0, y, z * 4), new Vector3(Plan.width * 4, y, z * 4), tint);
                if (floor == 1)
                {
                    var lower = Plan.Cells(0);
                    foreach (var border in Plan.Edges(0, lower).Where(edge =>
                        !lower.ContainsKey(edge.Negative) || !lower.ContainsKey(edge.Positive)))
                    {
                        var center = HouseBuild.Point(border.Center, y);
                        var side = HouseBuild.Point(border.Tangent) * 2;
                        Line(center - side, center + side, new Color(.46f, .68f, 1, .58f), 2);
                    }
                }
                if (rect.Contains(mouse) && GridCell(ray) is { } finish)
                {
                    var room = Plan.rooms.Find(item => item.id == roomId && item.floor == floor);
                    if (visualTool == VisualTool.Ambientes && room != null)
                    {
                        var area = RoomArea(room, roomDrag ?? finish, finish);
                        string issue = RoomProblem(room, area);
                        visualStatus = issue ?? $"{room.Label} · {area.width * 4} × {area.height * 4} m";
                        RoomOutline(area, issue == null ? Color.cyan : new Color(1, .28f, .22f));
                    }
                    if (visualTool == VisualTool.Escalera)
                        RoomOutline(new RectInt(finish.x, finish.y, stairAlongZ ? 1 : 2, stairAlongZ ? 2 : 1), Color.yellow);
                }
            }
            if (candidate != null) OpeningOutline(candidate, fits ? new Color(.27f, 1, .65f) : new Color(1, .28f, .22f));
            else if (visualTool == VisualTool.Aberturas && selectedOpening?.edge.floor == floor) OpeningOutline(selectedOpening, Color.cyan);
            Handles.color = Color.white;
            Handles.EndGUI();
            GUI.EndClip();

            void RoomOutline(RectInt area, Color color)
            {
                var corners = new[] { new Vector3(area.xMin * 4, y, area.yMin * 4), new Vector3(area.xMax * 4, y, area.yMin * 4),
                    new Vector3(area.xMax * 4, y, area.yMax * 4), new Vector3(area.xMin * 4, y, area.yMax * 4) };
                var up = Vector3.up * HouseOpeningAsset.WallHeight;
                for (int i = 0; i < 4; i++)
                {
                    Line(corners[i], corners[(i + 1) % 4], color, 2);
                    Line(corners[i], corners[i] + up, color, 2);
                    Line(corners[i] + up, corners[(i + 1) % 4] + up, color, 2);
                }
            }

            void OpeningOutline(HouseAperture item, Color color)
            {
                if (item.Asset == null) return;
                var center = HouseBuild.Point(item.Center, item.edge.floor * HousePlan.Storey + item.Bottom);
                var side = HouseBuild.Point(item.edge.Tangent) * item.Asset.Width * .5f;
                var top = Vector3.up * item.Asset.Height;
                Line(center - side, center + side, color, 3);
                Line(center - side + top, center + side + top, color, 3);
                Line(center - side, center - side + top, color, 3);
                Line(center + side, center + side + top, color, 3);
            }
        }

        private void ShowOpeningGhost(HouseAperture item, Dictionary<Vector2Int, int> cells)
        {
            if (item == null) { ClearOpeningGhost(); return; }
            if (ghostOpening != null && ghostReplacing == movingOpening && ghostOpening.edge.Equals(item.edge) &&
                ghostOpening.assetId == item.assetId && ghostOpening.offset == item.offset && ghostOpening.sill == item.sill &&
                ghostOpening.intoPositive == item.intoPositive) return;
            ClearOpeningGhost();
            var previous = Plan.openings.Where(opening => opening.edge.floor == floor && Plan.FitsWall(opening, cells, out _)).ToArray();
            var removed = previous.Where(opening => opening == movingOpening ||
                (item.kind == HouseOpening.Entrada && opening.kind == HouseOpening.Entrada)).ToArray();
            var touched = Plan.Edges(floor, cells).Where(edge => item.Touches(edge) || removed.Any(opening => opening.Touches(edge))).ToArray();
            foreach (var edge in touched)
                if (assembled.WallObjects.TryGetValue(edge, out var wall))
                {
                    wall.SetActive(false);
                    hiddenWalls.Add(wall);
                }
            wallGhost = new HouseBuild(Plan, preview.camera.gameObject.scene);
            wallGhost.AssembleWallPreview(floor, touched, cells, previous.Except(removed).Append(item).ToArray());
            ghostOpening = item;
            ghostReplacing = movingOpening;
        }

        private void ClearOpeningGhost()
        {
            wallGhost?.Dispose();
            wallGhost = null;
            ghostOpening = ghostReplacing = null;
            foreach (var wall in hiddenWalls)
                if (wall != null) wall.SetActive(true);
            hiddenWalls.Clear();
        }
    }
}
