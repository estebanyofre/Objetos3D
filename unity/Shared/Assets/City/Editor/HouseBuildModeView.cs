using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.EditorTools;
using UnityEngine;

namespace CityCatalog.Editor
{
    internal static partial class HouseBuildMode
    {
        private static readonly Color Valid = new(.27f, 1, .65f);
        private static readonly Color Invalid = new(1, .28f, .22f);
        private static readonly Color Picked = new(.35f, .8f, 1);
        private static readonly Dictionary<string, Texture2D> Thumbnails = new();
        private static readonly Dictionary<string, Material> Materials = new();
        // Mismas letras que el modo construcción de los Sims 4; los números siguen funcionando.
        private static readonly GUIContent[] ToolNames =
        {
            new("Ambiente · P", "1 o P · Arrastrá para construir. Clic en un ambiente para elegirlo y empujar sus muros con las flechas."),
            new("Muro · B", "2 o B · Arrastrá para dividir ambientes. Con Ctrl, quita los muros de la línea."),
            new("Aberturas · 3", "3 · Puertas, ventanas y portones sobre los muros."),
            new("Escalera · 4", "4 · Escalera entre las dos plantas."),
            new("Mano · H", "5 o H · Mover, girar y elegir. Los ambientes elegidos muestran flechas para empujar muros."),
            new("Mazo · K", "6 o K · Demoler."),
            new("Pintura · R", "7 o R · Pisos y paredes. Arrastrá para pintar varias caras de una vez."),
            new("Muebles · M", "8 o M · Muebles del catálogo."),
            new("Cuentagotas · I", "9 o I · Copia un mueble, una abertura o un material.")
        };
        private static Vector2 paletteScroll;
        private static GUIStyle tip;

        // ---- Dibujo en la Scene view ----

        private static void Draw(Vector2 mouse, SceneView view)
        {
            var ray = LocalRay(mouse);
            float y = Base + .03f;
            using (new Handles.DrawingScope(Anchor))
            {
                Handles.zTest = UnityEngine.Rendering.CompareFunction.Always;
                var lot = new[] { new Vector3(0, y, 0), new Vector3(Plan.width * 4, y, 0), new Vector3(Plan.width * 4, y, Plan.depth * 4), new Vector3(0, y, Plan.depth * 4) };
                Handles.color = new Color(1, 1, 1, .55f);
                Handles.DrawAAPolyLine(2, lot[0], lot[1], lot[2], lot[3], lot[0]);
                if (showGrid && tool is HouseBuildTool.Ambiente or HouseBuildTool.Muro or HouseBuildTool.Escalera or HouseBuildTool.Mano)
                {
                    Handles.color = new Color(.67f, .78f, .91f, .25f);
                    for (int x = 1; x < Plan.width; x++) Handles.DrawLine(new Vector3(x * 4, y, 0), new Vector3(x * 4, y, Plan.depth * 4));
                    for (int z = 1; z < Plan.depth; z++) Handles.DrawLine(new Vector3(0, y, z * 4), new Vector3(Plan.width * 4, y, z * 4));
                }
                if (floor == 1)
                {
                    var lower = Plan.Cells(0);
                    Handles.color = new Color(.46f, .68f, 1, .7f);
                    foreach (var border in Plan.Edges(0, lower).Where(edge => !lower.ContainsKey(edge.Negative) || !lower.ContainsKey(edge.Positive)))
                    {
                        var center = HouseBuild.Point(border.Center, y);
                        var side = HouseBuild.Point(border.Tangent) * 2;
                        Handles.DrawAAPolyLine(3, center - side, center + side);
                    }
                }

                switch (tool)
                {
                    case HouseBuildTool.Ambiente:
                        if (pushSide != null || hoverSide != null || stroking) break;
                        if (grabbed != null)
                        {
                            if (candidateArea.HasValue) Fill(candidateArea.Value, y, dragValid ? Picked : Invalid);
                            break;
                        }
                        if (dragCell == null && hover != null)
                        {
                            Highlight(hover, Picked, y);
                            break;
                        }
                        if (FloorHit(ray, out var roomPoint))
                        {
                            var cell = ClampCell(CellOf(roomPoint));
                            var area = RoomArea(dragCell ?? cell, cell);
                            string problem = RoomAreaProblem(area);
                            Fill(area, y, problem == null ? Picked : Invalid);
                            status = problem ?? $"{(Plan.rooms.Find(room => room.id == pendingRoom && !room.placed)?.Label ?? roomKind.ToString())} · {area.width * 4} × {area.height * 4} m";
                        }
                        break;
                    case HouseBuildTool.Muro:
                        if (FloorHit(ray, out var wallPoint))
                        {
                            var end = Vertex(wallPoint);
                            bool erase = Event.current.control;
                            var pen = erase ? Invalid : Color.yellow;
                            if (wallStart is { } start)
                            {
                                bool alongX = Mathf.Abs(end.x - start.x) >= Mathf.Abs(end.y - start.y);
                                var finish = alongX ? new Vector2Int(end.x, start.y) : new Vector2Int(start.x, end.y);
                                Handles.color = pen;
                                var a = new Vector3(start.x * 4, y, start.y * 4);
                                var b = new Vector3(finish.x * 4, y, finish.y * 4);
                                Handles.DrawAAPolyLine(6, a, b);
                                Handles.DrawAAPolyLine(3, a + Vector3.up * HouseOpeningAsset.WallHeight, b + Vector3.up * HouseOpeningAsset.WallHeight);
                                status = erase
                                    ? $"Quitar muros en {(finish - start).magnitude * 4:0} m · soltá para unir los ambientes"
                                    : $"Muro de {(finish - start).magnitude * 4:0} m · soltá para dividir los ambientes que cruza · Ctrl: quitar";
                            }
                            else status = erase
                                ? "Ctrl: arrastrá sobre muros interiores para quitarlos."
                                : "Arrastrá entre dos esquinas de la grilla para dividir un ambiente · Ctrl+arrastrar quita muros.";
                            Handles.color = pen;
                            Handles.DrawSolidDisc(new Vector3(end.x * 4, y, end.y * 4), Vector3.up, .18f);
                        }
                        break;
                    case HouseBuildTool.Abertura:
                        if (candidate != null) OpeningOutline(candidate, dragValid ? Valid : Invalid);
                        break;
                    case HouseBuildTool.Escalera:
                        if (FloorHit(ray, out var stairPoint))
                        {
                            var area = StairArea(CellOf(stairPoint), stairAlongZ);
                            string problem = StairProblem(area);
                            Fill(area, y, problem == null ? Color.yellow : Invalid);
                            status = problem ?? $"Escalera {(stairAlongZ ? "sur → norte" : "oeste → este")} · , o . cambia el sentido";
                        }
                        break;
                    case HouseBuildTool.Mano:
                        if (pushSide != null) break;
                        if (grabbed?.kind is TargetKind.Ambiente or TargetKind.Escalera && candidateArea.HasValue)
                            Fill(candidateArea.Value, y, dragValid ? Picked : Invalid);
                        else if (grabbed?.kind == TargetKind.Abertura && candidate != null)
                            OpeningOutline(candidate, dragValid ? Valid : Invalid);
                        else if (grabbed == null && hover != null) Highlight(hover, Picked, y);
                        if (selected != null && selected != hover && grabbed == null) Highlight(selected, Color.white, y);
                        break;
                    case HouseBuildTool.Mazo:
                        if (hover != null) Highlight(hover, Invalid, y);
                        break;
                    case HouseBuildTool.Pintura:
                        foreach (var (edge, positive) in StrokeFaces)
                            Highlight(new Target { kind = TargetKind.Muro, edge = edge, positiveSide = positive }, Valid, y);
                        foreach (var room in Plan.rooms.Where(room => StrokeRooms.Contains(room.id))) Fill(room.Area, y, Valid);
                        if (hover != null && !stroking) Highlight(hover, Valid, y);
                        break;
                    case HouseBuildTool.Cuentagotas:
                        if (hover != null) Highlight(hover, Color.cyan, y);
                        break;
                }
                RoomHandles(y);
            }

            // Cajas de muebles en coordenadas de mundo.
            if (tool == HouseBuildTool.Muebles && pieceGhost != null && pieceGhost.activeSelf)
                ObjectBox(pieceGhost, dragValid ? Valid : Invalid);
            if (tool == HouseBuildTool.Mano && grabbed?.instance != null) ObjectBox(grabbed.instance, dragValid ? Valid : Invalid);
            else
            {
                if (tool is HouseBuildTool.Mano or HouseBuildTool.Mazo or HouseBuildTool.Cuentagotas && hover?.instance != null)
                    ObjectBox(hover.instance, tool switch { HouseBuildTool.Mazo => Invalid, HouseBuildTool.Cuentagotas => Color.cyan, _ => Picked });
                if (tool == HouseBuildTool.Mano && selected?.instance != null && selected.instance != hover?.instance)
                    ObjectBox(selected.instance, Color.white);
            }

            string text = status;
            if (!string.IsNullOrEmpty(text) && view.position.Contains(GUIUtility.GUIToScreenPoint(mouse)))
            {
                tip ??= new GUIStyle(EditorStyles.helpBox) { fontSize = 11, wordWrap = false };
                Handles.BeginGUI();
                var size = tip.CalcSize(new GUIContent(text));
                GUI.Label(new Rect(mouse.x + 18, mouse.y + 14, Mathf.Min(size.x + 8, 520), size.y + 4), text, tip);
                Handles.EndGUI();
            }
        }

        private static void Fill(RectInt area, float y, Color color)
        {
            var corners = new[]
            {
                new Vector3(area.xMin * 4, y, area.yMin * 4), new Vector3(area.xMax * 4, y, area.yMin * 4),
                new Vector3(area.xMax * 4, y, area.yMax * 4), new Vector3(area.xMin * 4, y, area.yMax * 4)
            };
            Handles.DrawSolidRectangleWithOutline(corners, new Color(color.r, color.g, color.b, .18f), color);
            Handles.color = color;
            var up = Vector3.up * HouseOpeningAsset.WallHeight * (walls == HouseWallView.Altos ? 1 : LowWall);
            for (int i = 0; i < 4; i++) Handles.DrawAAPolyLine(2, corners[i], corners[i] + up);
        }

        // Ambiente elegido: contorno blanco y una flecha doble por lado para empujar o tirar el muro.
        private static void RoomHandles(float y)
        {
            if (tool is not (HouseBuildTool.Ambiente or HouseBuildTool.Mano) || FocusRoom is not { } room) return;
            if (pushSide != null)
                foreach (var area in PushPreview) Fill(area, y, dragValid ? Picked : Invalid);
            else if (grabbed == null) Fill(room.Area, y, Color.white);
            foreach (var side in Sides)
            {
                if (pushSide != null && pushSide != side) continue;
                var point = HandlePoint(room, side);
                var direction = new Vector3(side.x, 0, side.y);
                float size = Mathf.Clamp(HandleUtility.GetHandleSize(point) * .22f, .25f, 1.2f);
                Handles.color = side == pushSide || side == hoverSide ? Color.yellow : new Color(.35f, .8f, 1, .95f);
                Handles.ConeHandleCap(0, point + direction * size * .55f, Quaternion.LookRotation(direction), size, EventType.Repaint);
                Handles.ConeHandleCap(0, point - direction * size * .55f, Quaternion.LookRotation(-direction), size, EventType.Repaint);
            }
        }

        private static void Highlight(Target item, Color color, float y)
        {
            switch (item.kind)
            {
                case TargetKind.Ambiente:
                    Fill(item.room.Area, y, color);
                    break;
                case TargetKind.Escalera:
                    Fill(Plan.Stair, y, color);
                    break;
                case TargetKind.Abertura when tool != HouseBuildTool.Pintura:
                    OpeningOutline(item.opening, color);
                    break;
                case TargetKind.Muro:
                case TargetKind.Abertura:
                    float side = tool == HouseBuildTool.Pintura ? (item.positiveSide ? .14f : -.14f) : 0;
                    var center = HouseBuild.Point(item.edge.Center + item.edge.Normal * side, Base);
                    var tangent = HouseBuild.Point(item.edge.Tangent) * 2;
                    float height = HouseOpeningAsset.WallHeight * (Lowered.Contains(item.edge) && tool != HouseBuildTool.Pintura ? LowWall : 1);
                    var up = Vector3.up * height;
                    var corners = new[] { center - tangent, center + tangent, center + tangent + up, center - tangent + up };
                    Handles.DrawSolidRectangleWithOutline(corners, new Color(color.r, color.g, color.b, .22f), color);
                    break;
            }
        }

        private static void OpeningOutline(HouseAperture item, Color color)
        {
            if (item?.Asset == null) return;
            var center = HouseBuild.Point(item.Center, item.edge.floor * HousePlan.Storey + item.Bottom);
            var side = HouseBuild.Point(item.edge.Tangent) * item.Asset.Width * .5f;
            var top = Vector3.up * item.Asset.Height;
            Handles.color = color;
            Handles.DrawAAPolyLine(4, center - side, center + side, center + side + top, center - side + top, center - side);
        }

        private static void ObjectBox(GameObject instance, Color color)
        {
            var renderers = HouseBuild.Lod0(instance);
            if (renderers.Length == 0) return;
            var bounds = HouseBuild.Measure(renderers);
            using (new Handles.DrawingScope(color))
            {
                Handles.zTest = UnityEngine.Rendering.CompareFunction.Always;
                Handles.DrawWireCube(bounds.center, bounds.size);
            }
        }

        // ---- Panel del overlay ----

        private static Texture2D Thumbnail(string id)
        {
            if (!Thumbnails.TryGetValue(id, out var texture) || texture == null)
                Thumbnails[id] = texture = AssetDatabase.LoadAssetAtPath<Texture2D>($"Assets/City/Generated/Thumbnails/{id}.png");
            return texture;
        }

        private static Texture Swatch(string slug)
        {
            if (string.IsNullOrEmpty(slug)) return null;
            if (!Materials.TryGetValue(slug, out var material) || material == null)
                Materials[slug] = material = AssetDatabase.LoadAssetAtPath<Material>($"Assets/City/Generated/Materials/{slug}.mat");
            return material == null ? null : AssetPreview.GetAssetPreview(material) ?? AssetPreview.GetMiniThumbnail(material);
        }

        private static int Palette(int current, GUIContent[] items, int columns, float height)
        {
            paletteScroll = GUILayout.BeginScrollView(paletteScroll, GUILayout.Height(Mathf.Min(3, Mathf.CeilToInt(items.Length / (float)columns)) * (height + 4) + 6));
            int chosen = GUILayout.SelectionGrid(current, items, columns, GUILayout.Height(Mathf.CeilToInt(items.Length / (float)columns) * (height + 2)));
            GUILayout.EndScrollView();
            return chosen;
        }

        public static void OverlayGUI()
        {
            if (!running)
            {
                GUILayout.Label("Elegí la herramienta Construcción de casa.");
                return;
            }
            GUILayout.BeginVertical(GUILayout.Width(350));
            int chosen = GUILayout.SelectionGrid((int)tool, ToolNames, 3, EditorStyles.miniButton);
            if (chosen != (int)tool) SetTool((HouseBuildTool)chosen);

            GUILayout.BeginHorizontal();
            if (Plan.floors == 2)
            {
                int next = GUILayout.Toolbar(floor, new[] { "Planta baja", "Planta alta" }, EditorStyles.miniButton);
                if (next != floor) SetFloor(next);
            }
            else if (GUILayout.Button(new GUIContent("+ Planta alta", "Agrega un segundo piso. Después ubicá la escalera."), EditorStyles.miniButton))
                AddUpperFloor();
            var nextWalls = (HouseWallView)GUILayout.Toolbar((int)walls, new[] { "Altos", "Recortados", "Bajos" }, EditorStyles.miniButton);
            if (nextWalls != walls) { walls = nextWalls; SceneView.RepaintAll(); }
            bool roof = GUILayout.Toggle(showRoof, "Techo", EditorStyles.miniButton);
            if (roof != showRoof) { showRoof = roof; SceneView.RepaintAll(); }
            GUILayout.EndHorizontal();

            switch (tool)
            {
                case HouseBuildTool.Ambiente: RoomPanel(); break;
                case HouseBuildTool.Muro:
                    Hint("Arrastrá a lo largo de la grilla para levantar un muro. Divide los ambientes que cruza de lado a lado. Con el mazo, quitar un muro interior une los dos ambientes.");
                    break;
                case HouseBuildTool.Abertura: OpeningPanel(); break;
                case HouseBuildTool.Escalera:
                    Hint("Hacé clic en la celda de arranque. La escalera ocupa dos celdas libres en las dos plantas.");
                    GUILayout.BeginHorizontal();
                    stairAlongZ = GUILayout.Toolbar(stairAlongZ ? 1 : 0, new[] { "Oeste → Este", "Sur → Norte" }, EditorStyles.miniButton) == 1;
                    using (new EditorGUI.DisabledScope(!Plan.hasStair))
                        if (GUILayout.Button("Quitar escalera", EditorStyles.miniButton))
                            HouseSession.Edit("Quitar escalera", () => { Plan.hasStair = false; Plan.CleanOpenings(); });
                    GUILayout.EndHorizontal();
                    break;
                case HouseBuildTool.Mano:
                    Hint("Arrastrá muebles, aberturas, ambientes o la escalera. , y . giran lo elegido; Supr lo quita. Ctrl mueve sin grilla.");
                    SelectionPanel();
                    break;
                case HouseBuildTool.Mazo:
                    Hint("Clic para demoler: muebles, aberturas, ambientes o la escalera. Un muro interior une los dos ambientes que separa.");
                    break;
                case HouseBuildTool.Cuentagotas:
                    Hint("Hacé clic sobre un mueble, una abertura, un muro o un piso. Se copia y queda lista la herramienta para colocarlo o pintar con él.");
                    break;
                case HouseBuildTool.Pintura: PaintPanel(); break;
                case HouseBuildTool.Muebles: FurniturePanel(); break;
            }

            if (!string.IsNullOrEmpty(message)) EditorGUILayout.HelpBox(message, MessageType.Info);
            if (problems.Count > 0)
                EditorGUILayout.HelpBox($"{problems.Count} pendientes para publicar:\n· " + string.Join("\n· ", problems.Take(4)) +
                    (problems.Count > 4 ? "\n…" : ""), MessageType.Warning);
            GUILayout.BeginHorizontal();
            if (GUILayout.Button(new GUIContent("Completar aberturas", "Agrega la entrada y las puertas y ventanas que falten."), EditorStyles.miniButton))
                HouseSession.Edit("Completar aberturas", Plan.CompleteOpenings);
            if (GUILayout.Button("Deshacer", EditorStyles.miniButton)) Undo.PerformUndo();
            if (GUILayout.Button("Rehacer", EditorStyles.miniButton)) Undo.PerformRedo();
            GUILayout.EndHorizontal();
            GUILayout.BeginHorizontal();
            using (new EditorGUI.DisabledScope(problems.Count > 0))
                if (GUILayout.Button(new GUIContent("Publicar casa", "Genera el prefab, el recorrido y el plano, y reemplaza la casa en la escena.")))
                    Publish();
            if (GUILayout.Button("Constructor", GUILayout.Width(84))) EditorApplication.ExecuteMenuItem("Ciudad/Constructor de casas");
            if (GUILayout.Button("Salir", GUILayout.Width(52))) ToolManager.RestorePreviousPersistentTool();
            GUILayout.EndHorizontal();
            GUILayout.Label("WASD mueve · Q/E gira · Z/X acerca · T cenital · G grilla · RePág/AvPág planta · Inicio muros",
                EditorStyles.centeredGreyMiniLabel);
            GUILayout.EndVertical();
        }

        private static void Hint(string text) => GUILayout.Label(text, EditorStyles.wordWrappedMiniLabel);

        private static void AddUpperFloor()
        {
            HouseSession.Edit("Agregar planta alta", () =>
            {
                Plan.floors = 2;
                Plan.CleanOpenings();
            });
            floor = 1;
            SetTool(HouseBuildTool.Escalera);
            message = "Ubicá la escalera y después dibujá los ambientes de la planta alta sobre la huella de abajo.";
        }

        private static void RoomPanel()
        {
            FocusPanel();
            Hint("Arrastrá sobre el terreno para construir un ambiente de módulos de 4 m. Clic en uno existente para elegirlo: sus flechas empujan los muros y , o . lo giran. Ctrl+Mayús+clic lo demuele.");
            var kinds = (HouseRoom[])Enum.GetValues(typeof(HouseRoom));
            int kind = GUILayout.SelectionGrid(Array.IndexOf(kinds, roomKind), kinds.Select(item => item.ToString()).ToArray(), 3, EditorStyles.miniButton);
            if (kinds[kind] != roomKind) { roomKind = kinds[kind]; pendingRoom = 0; }
            var pending = Plan.rooms.Where(room => !room.placed).ToArray();
            if (pending.Length > 0)
            {
                GUILayout.Label("Ambientes del programa sin ubicar", EditorStyles.miniBoldLabel);
                GUILayout.BeginHorizontal();
                foreach (var room in pending.Take(6))
                    if (GUILayout.Toggle(pendingRoom == room.id, $"{room.Label} {room.width * 4}×{room.depth * 4}", EditorStyles.miniButton) != (pendingRoom == room.id))
                        pendingRoom = pendingRoom == room.id ? 0 : room.id;
                GUILayout.EndHorizontal();
            }
            GUILayout.BeginHorizontal();
            GUILayout.Label("Terreno (m)", EditorStyles.miniLabel, GUILayout.Width(70));
            int width = Mathf.Clamp(Mathf.RoundToInt(EditorGUILayout.DelayedIntField(Plan.width * 4, GUILayout.Width(40)) / 4f), 1, HousePlan.MaxGrid);
            GUILayout.Label("×", GUILayout.Width(12));
            int depth = Mathf.Clamp(Mathf.RoundToInt(EditorGUILayout.DelayedIntField(Plan.depth * 4, GUILayout.Width(40)) / 4f), 1, HousePlan.MaxGrid);
            var front = (HouseFront)EditorGUILayout.EnumPopup(Plan.front, GUILayout.Width(70));
            GUILayout.EndHorizontal();
            if (width != Plan.width || depth != Plan.depth)
                HouseSession.Edit("Cambiar terreno", () => { (Plan.width, Plan.depth) = (width, depth); Plan.CleanOpenings(); });
            if (front != Plan.front)
                message = "Cambiá el frente desde la ventana Constructor: reorienta la cochera.";
        }

        private static void OpeningPanel()
        {
            var families = (HouseOpeningFamily[])Enum.GetValues(typeof(HouseOpeningFamily));
            int next = GUILayout.Toolbar(Array.IndexOf(families, family), families.Select(item => item.ToString()).ToArray(), EditorStyles.miniButton);
            if (families[next] != family)
            {
                family = families[next];
                PickOpening(HouseOpeningAsset.All.First(item => item.Family == family));
            }
            var assets = HouseOpeningAsset.All.Where(item => item.Family == family).ToArray();
            var contents = assets.Select(item =>
            {
                var thumb = Thumbnail(item.Id);
                return new GUIContent(thumb == null ? item.Name : "", thumb, $"{item.Name} · {item.Width:0.##} × {item.Height:0.##} m");
            }).ToArray();
            int index = Palette(Array.IndexOf(assets, openingAsset), contents, 5, 58);
            if (index >= 0 && index < assets.Length && assets[index] != openingAsset) PickOpening(assets[index]);
            string detail = openingAsset.Family switch
            {
                HouseOpeningFamily.Puertas => flipDoor ? "Abre hacia el otro lado (, o .)" : "Apertura por defecto (, o . invierte)",
                HouseOpeningFamily.Portones => "Va en el muro de la cochera que da al frente",
                _ => $"Altura base {sill:0.00} m ([ y ] cambian 25 cm)"
            };
            GUILayout.Label($"{openingAsset.Name} · {openingAsset.Width:0.##} × {openingAsset.Height:0.##} m · {detail}", EditorStyles.wordWrappedMiniLabel);
        }

        private static void PickOpening(HouseOpeningAsset asset)
        {
            openingAsset = asset;
            family = asset.Family;
            sill = asset.DefaultSill;
            ClearGhost();
        }

        private static void PaintPanel()
        {
            paintWalls = GUILayout.Toolbar(paintWalls ? 1 : 0, new[] { "Pisos", "Paredes" }, EditorStyles.miniButton) == 1;
            var finishes = paintWalls ? HouseDecor.WallFinishes : HouseDecor.FloorFinishes;
            string current = paintWalls ? wallSlug : floorSlug;
            var contents = finishes.Select(item =>
            {
                var swatch = Swatch(item.Slug);
                return new GUIContent(swatch == null ? item.Name : "", swatch, item.Name);
            }).ToArray();
            int index = Palette(Array.FindIndex(finishes, item => item.Slug == current), contents, 5, 46);
            if (index >= 0 && index < finishes.Length)
            {
                if (paintWalls) wallSlug = finishes[index].Slug;
                else floorSlug = finishes[index].Slug;
            }
            Hint($"{FinishName(finishes, paintWalls ? wallSlug : floorSlug)} · Clic pinta · Mayús+clic pinta todo el ambiente · Ctrl+clic toma el material." +
                (paintWalls && walls != HouseWallView.Altos ? " Con muros altos (Inicio) se ve mejor la pintura." : ""));
        }

        private static void FurniturePanel()
        {
            var families = (HouseFurnitureFamily[])Enum.GetValues(typeof(HouseFurnitureFamily));
            int next = GUILayout.SelectionGrid(Array.IndexOf(families, furnitureFamily), families.Select(item => item.ToString()).ToArray(), 4, EditorStyles.miniButton);
            if (families[next] != furnitureFamily)
            {
                furnitureFamily = families[next];
                paletteScroll = Vector2.zero;
            }
            var assets = HouseDecor.FurnitureAssets.Where(item => item.Family == furnitureFamily).ToArray();
            var contents = assets.Select(item =>
            {
                var thumb = Thumbnail(item.Id);
                return new GUIContent(thumb == null ? item.Name : "", thumb, item.Name + (item.Wall ? " · de pared" : ""));
            }).ToArray();
            int index = Palette(Array.IndexOf(assets, furnitureAsset), contents, 5, 58);
            if (index >= 0 && index < assets.Length && assets[index] != furnitureAsset)
            {
                furnitureAsset = assets[index];
                lift = 0;
                ClearPieceGhost();
            }
            Hint(furnitureAsset == null
                ? "Elegí un mueble y hacé clic en un ambiente. Las piezas chicas se apoyan sobre mesadas y mesas."
                : $"{furnitureAsset.Name} · giro {furnitureYaw:0}° · altura +{lift:0.00} m · Esc suelta la pieza.");
        }

        // Panel del ambiente elegido: medidas, giro, uso y demolición.
        private static void FocusPanel()
        {
            if (FocusRoom is not { } room) return;
            GUILayout.BeginHorizontal();
            GUILayout.Label($"{room.Label} · {room.width * 4} × {room.depth * 4} m · {room.width * room.depth * 16} m²", EditorStyles.miniBoldLabel);
            if (GUILayout.Button(new GUIContent("⟲", "Girar 90° a la izquierda ( , )"), EditorStyles.miniButton, GUILayout.Width(26))) RotateRoom(false);
            if (GUILayout.Button(new GUIContent("⟳", "Girar 90° a la derecha ( . )"), EditorStyles.miniButton, GUILayout.Width(26))) RotateRoom(true);
            var kind = (HouseRoom)EditorGUILayout.EnumPopup(room.kind, GUILayout.Width(86));
            if (kind != room.kind) ChangeRoomKind(room, kind);
            if (GUILayout.Button("Quitar", EditorStyles.miniButton))
            {
                Demolish(new Target { kind = TargetKind.Ambiente, room = room });
                roomFocus = 0;
            }
            GUILayout.EndHorizontal();
            Hint("Arrastrá las flechas para empujar o tirar un muro. El ambiente vecino sigue al muro compartido; con Ctrl se mueve solo este. Arrastrá el piso para mover el ambiente.");
        }

        private static void SelectionPanel()
        {
            if (selected?.kind == TargetKind.Ambiente)
            {
                FocusPanel();
                return;
            }
            if (selected == null) return;
            GUILayout.BeginHorizontal();
            GUILayout.Label(Describe(selected) ?? "Selección", EditorStyles.miniBoldLabel);
            if (selected.kind is TargetKind.Mueble or TargetKind.Pieza)
            {
                if (GUILayout.Button("⟲", EditorStyles.miniButton, GUILayout.Width(26))) RotateObject(selected, -90);
                if (GUILayout.Button("⟳", EditorStyles.miniButton, GUILayout.Width(26))) RotateObject(selected, 90);
            }
            if (selected.kind == TargetKind.Mueble &&
                Plan.furnishings.Any(item => item.room == selected.furniture.room && item.slot == selected.furniture.slot) &&
                GUILayout.Button("Automático", EditorStyles.miniButton))
            {
                var furniture = selected.furniture;
                HouseSession.Edit("Restaurar mueble", () => Plan.furnishings.RemoveAll(item => item.room == furniture.room && item.slot == furniture.slot));
            }
            if (selected.kind != TargetKind.Muro && GUILayout.Button("Quitar", EditorStyles.miniButton))
            {
                Demolish(selected);
                selected = null;
            }
            GUILayout.EndHorizontal();
        }
    }
}
