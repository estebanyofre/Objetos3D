using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    internal static partial class HouseBuildMode
    {
        private struct Pose
        {
            public Vector3 pivot;
            public float yaw;
        }

        private static HouseAperture ghostOpening, ghostReplacing;
        private static Vector2Int grabCell;
        private static Bounds grabLocal;
        private static float grabYaw;
        private static bool grabWall, grabMoved;
        private static Pose grabPose;

        // ---- Ratón ----

        private static void Hover(Vector2 mouse, Event input)
        {
            status = null;
            hoverSide = HandleAt(mouse);
            switch (tool)
            {
                case HouseBuildTool.Ambiente:
                    hover = hoverSide == null ? Pick(mouse, false, false) : null;
                    if (hover?.kind != TargetKind.Ambiente) hover = null;
                    if (hoverSide != null) status = PushHint;
                    else if (hover != null) status = $"{Describe(hover)} · clic: elegir · arrastrar: mover · Ctrl+Mayús+clic: demoler";
                    break;
                case HouseBuildTool.Abertura:
                    OpeningCandidate(LocalRay(mouse), openingAsset, sill, flipDoor, null);
                    break;
                case HouseBuildTool.Mano:
                case HouseBuildTool.Mazo:
                    hover = hoverSide == null ? Pick(mouse) : null;
                    status = hoverSide != null ? PushHint : Describe(hover);
                    break;
                case HouseBuildTool.Cuentagotas:
                    hover = Pick(mouse, true, true, true, true);
                    status = hover == null ? null : "Copiar · " + Describe(hover);
                    break;
                case HouseBuildTool.Pintura:
                    hover = paintWalls ? Pick(mouse, false, true, false, true) : Pick(mouse, false, false);
                    if (hover?.kind is not (TargetKind.Muro or TargetKind.Abertura or TargetKind.Ambiente)) hover = null;
                    status = hover == null ? null : paintWalls
                        ? "Clic: pintar esta cara · Mayús+clic: todo el ambiente · Ctrl+clic: tomar el material"
                        : $"{hover.room.Label} · Mayús+clic: todos los pisos de la planta · Ctrl+clic: tomar el material";
                    break;
                case HouseBuildTool.Muebles:
                    PieceCandidate(mouse, input);
                    break;
            }
        }

        private static void Press(Vector2 mouse, Event input)
        {
            var ray = LocalRay(mouse);
            message = null;
            switch (tool)
            {
                case HouseBuildTool.Ambiente:
                {
                    if (BeginPush(mouse)) break;
                    var existing = Pick(mouse, false, false);
                    if (existing?.kind == TargetKind.Ambiente)
                    {
                        if (input.control && input.shift)
                        {
                            Demolish(existing);
                            roomFocus = 0;
                            break;
                        }
                        // Como en los Sims: un clic elige el ambiente y arrastrarlo lo mueve con lo que tiene adentro.
                        roomFocus = existing.room.id;
                        grabbed = existing;
                        BeginGrab(ray);
                        break;
                    }
                    roomFocus = 0;
                    if (FloorHit(ray, out var roomPoint) && InLot(CellOf(roomPoint))) dragCell = CellOf(roomPoint);
                    break;
                }
                case HouseBuildTool.Muro:
                    if (FloorHit(ray, out var wallPoint)) wallStart = Vertex(wallPoint);
                    break;
                case HouseBuildTool.Abertura:
                    OpeningCandidate(ray, openingAsset, sill, flipDoor, null);
                    if (candidate != null && dragValid) CommitOpening(candidate, null);
                    else if (dragProblem != null) message = dragProblem;
                    break;
                case HouseBuildTool.Escalera:
                    if (FloorHit(ray, out var stairPoint)) PlaceStair(CellOf(stairPoint));
                    break;
                case HouseBuildTool.Mano:
                    if (BeginPush(mouse)) break;
                    grabbed = Pick(mouse);
                    selected = grabbed;
                    roomFocus = grabbed?.kind == TargetKind.Ambiente ? grabbed.room.id : 0;
                    if (grabbed != null) BeginGrab(ray);
                    break;
                case HouseBuildTool.Mazo:
                    var hit = Pick(mouse);
                    if (hit != null) Demolish(hit);
                    hover = null;
                    break;
                case HouseBuildTool.Pintura:
                    if (input.control || input.shift) PaintAt(mouse, input);
                    else
                    {
                        stroking = true;
                        StrokeAt(mouse);
                    }
                    break;
                case HouseBuildTool.Muebles:
                    PieceCandidate(mouse, input);
                    if (pendingProp != null && dragValid) PlacePiece();
                    else if (dragProblem != null) message = dragProblem;
                    break;
                case HouseBuildTool.Cuentagotas:
                    Eyedrop(mouse);
                    break;
            }
        }

        private static void Drag(Vector2 mouse, Event input)
        {
            if (pushSide != null) MovePush(mouse, input);
            else if (stroking) StrokeAt(mouse);
            else if (tool is HouseBuildTool.Mano or HouseBuildTool.Ambiente && grabbed != null) MoveGrab(mouse, input);
        }

        private static void Release(Vector2 mouse, Event input)
        {
            var ray = LocalRay(mouse);
            if (pushSide != null)
            {
                DropPush();
                pushSide = null;
                PushPreview.Clear();
                return;
            }
            switch (tool)
            {
                case HouseBuildTool.Ambiente when grabbed != null:
                    DropGrab();
                    grabbed = null;
                    candidateArea = null;
                    break;
                case HouseBuildTool.Ambiente when dragCell.HasValue:
                    if (FloorHit(ray, out var roomPoint)) BuildRoom(dragCell.Value, ClampCell(CellOf(roomPoint)));
                    dragCell = null;
                    break;
                case HouseBuildTool.Muro when wallStart.HasValue:
                    if (FloorHit(ray, out var wallPoint))
                    {
                        if (input.control) RemoveWallLine(wallStart.Value, Vertex(wallPoint));
                        else BuildWall(wallStart.Value, Vertex(wallPoint));
                    }
                    wallStart = null;
                    break;
                case HouseBuildTool.Mano when grabbed != null:
                    DropGrab();
                    grabbed = null;
                    candidateArea = null;
                    break;
                case HouseBuildTool.Pintura when stroking:
                    ApplyStroke();
                    break;
            }
        }

        private static Vector2Int Vertex(Vector3 point) => new(
            Mathf.Clamp(Mathf.RoundToInt(point.x / HousePlan.Module), 0, Plan.width),
            Mathf.Clamp(Mathf.RoundToInt(point.z / HousePlan.Module), 0, Plan.depth));

        private static string Describe(Target item) => item?.kind switch
        {
            TargetKind.Mueble => item.furniture.label,
            TargetKind.Pieza => HouseDecor.Furniture(Plan.props[item.prop].assetId)?.Name ?? "Mueble",
            TargetKind.Abertura => item.opening.Asset?.Name ?? item.opening.kind.ToString(),
            TargetKind.Muro => tool == HouseBuildTool.Mazo ? "Muro · quitarlo une los dos ambientes" : "Muro",
            TargetKind.Ambiente => $"{item.room.Label} · {item.room.width * 4} × {item.room.depth * 4} m",
            TargetKind.Escalera => "Escalera",
            _ => null
        };

        // ---- Ambientes, muros y escalera ----

        private static RectInt RoomArea(Vector2Int start, Vector2Int end)
        {
            var pending = Plan.rooms.Find(room => room.id == pendingRoom && !room.placed);
            var kind = pending?.kind ?? roomKind;
            if (kind == HouseRoom.Cochera)
            {
                var (w, d) = Plan.FrontDirection.y == 0 ? (2, 1) : (1, 2);
                return new RectInt(start.x, start.y, w, d);
            }
            if (pending != null && start == end) return new RectInt(start.x, start.y, pending.width, pending.depth);
            var min = Vector2Int.Min(start, end);
            return new RectInt(min, Vector2Int.Max(start, end) - min + Vector2Int.one);
        }

        private static string RoomAreaProblem(RectInt area)
        {
            var pending = Plan.rooms.Find(room => room.id == pendingRoom && !room.placed);
            var kind = pending?.kind ?? roomKind;
            if (kind == HouseRoom.Cochera && floor > 0) return "La cochera va en planta baja.";
            if (pending == null && Plan.rooms.Count >= HousePlan.MaxRooms) return $"El plano admite hasta {HousePlan.MaxRooms} ambientes.";
            return Plan.RoomProblem(pending, floor, area);
        }

        private static void BuildRoom(Vector2Int start, Vector2Int end)
        {
            var area = RoomArea(start, end);
            string problem = RoomAreaProblem(area);
            if (problem != null) { message = problem; return; }
            int level = floor;
            var pending = Plan.rooms.Find(room => room.id == pendingRoom && !room.placed);
            if (pending != null)
            {
                int id = pending.id;
                if (Apply("Ubicar " + pending.Label, plan =>
                {
                    var room = plan.rooms.Find(item => item.id == id);
                    room.floor = level;
                    plan.MoveRoom(room, area);
                    return null;
                })) roomFocus = id;
                pendingRoom = 0;
                return;
            }
            var kind = roomKind;
            if (Apply("Construir " + kind, plan =>
            {
                plan.rooms.Add(new HouseRoomSpec
                {
                    id = plan.NewRoomId(), kind = kind, floor = level, placed = true,
                    x = area.xMin, z = area.yMin, width = area.width, depth = area.height
                });
                plan.CleanOpenings();
                return null;
            })) roomFocus = Plan.rooms.Find(room => room.placed && room.floor == level && room.Area.Equals(area))?.id ?? 0;
        }

        private static void RemoveWallLine(Vector2Int a, Vector2Int b)
        {
            if (a == b) return;
            bool alongX = Mathf.Abs(b.x - a.x) >= Mathf.Abs(b.y - a.y);
            int line = alongX ? a.y : a.x, from = alongX ? a.x : a.y, to = alongX ? b.x : b.y;
            int level = floor;
            Apply("Quitar muros", plan => plan.RemoveWalls(level, alongX, line, from, to, out string problem) > 0 ? null : problem);
        }

        // ---- Flechas del ambiente elegido: empujar y tirar muros, como en los Sims 4 ----

        private const string PushHint = "Arrastrá la flecha para empujar o tirar el muro · Ctrl: sin mover el ambiente vecino";
        private static readonly Vector2Int[] Sides = { Vector2Int.left, Vector2Int.right, Vector2Int.down, Vector2Int.up };

        private static HouseRoomSpec FocusRoom
        {
            get
            {
                if (roomFocus == 0) return null;
                var room = Plan.rooms.Find(item => item.id == roomFocus);
                if (room != null && room.placed && room.floor == floor) return room;
                roomFocus = 0;
                return null;
            }
        }

        private static Vector3 HandlePoint(HouseRoomSpec room, Vector2Int side)
        {
            var area = room.Area;
            int line = pushSide == side ? pushLine : HousePlan.SideLine(area, side);
            var center = area.center * HousePlan.Module;
            var point = side.x != 0
                ? new Vector2(line * HousePlan.Module + side.x * .9f, center.y)
                : new Vector2(center.x, line * HousePlan.Module + side.y * .9f);
            return new Vector3(point.x, Base + .05f, point.y);
        }

        private static Vector2Int? HandleAt(Vector2 mouse)
        {
            if (tool is not (HouseBuildTool.Ambiente or HouseBuildTool.Mano) || FocusRoom is not { } room) return null;
            Vector2Int? best = null;
            float nearest = 22;
            foreach (var side in Sides)
            {
                float distance = Vector2.Distance(HandleUtility.WorldToGUIPoint(ToWorld(HandlePoint(room, side))), mouse);
                if (distance >= nearest) continue;
                nearest = distance;
                best = side;
            }
            return best;
        }

        private static bool BeginPush(Vector2 mouse)
        {
            var side = HandleAt(mouse);
            if (side == null) return false;
            pushSide = side;
            pushLine = HousePlan.SideLine(FocusRoom.Area, side.Value);
            pushShared = true;
            dragValid = false;
            dragProblem = null;
            PushPreview.Clear();
            status = PushHint;
            return true;
        }

        private static HousePlan Copy() => JsonUtility.FromJson<HousePlan>(JsonUtility.ToJson(Plan));

        private static void MovePush(Vector2 mouse, Event input)
        {
            var room = FocusRoom;
            if (room == null || !FloorHit(LocalRay(mouse), out var point)) return;
            var side = pushSide.Value;
            pushLine = Mathf.Clamp(Mathf.RoundToInt((side.x != 0 ? point.x : point.z) / HousePlan.Module), 0,
                side.x != 0 ? Plan.width : Plan.depth);
            pushShared = !input.control;
            PushPreview.Clear();
            var probe = Copy();
            dragValid = probe.PushWall(room.id, side, pushLine, pushShared, out dragProblem);
            var area = room.Area;
            if (dragValid)
                foreach (var item in probe.rooms)
                {
                    var before = Plan.rooms.Find(other => other.id == item.id);
                    if (before != null && !before.Area.Equals(item.Area)) PushPreview.Add(item.Area);
                    if (item.id == room.id) area = item.Area;
                }
            else
            {
                var wished = HousePlan.WithSide(room.Area, side, pushLine);
                PushPreview.Add(wished.width > 0 && wished.height > 0 ? wished : room.Area);
            }
            status = dragProblem ?? $"{room.Label} · {area.width * 4} × {area.height * 4} m" +
                (PushPreview.Count > 1 ? " · el ambiente vecino sigue al muro (Ctrl: no)" : "");
        }

        private static void DropPush()
        {
            if (!dragValid)
            {
                if (dragProblem != null) message = dragProblem;
                return;
            }
            int id = roomFocus, line = pushLine;
            var side = pushSide.Value;
            bool shared = pushShared;
            bool grows = (side.x + side.y > 0) == (line > HousePlan.SideLine(FocusRoom.Area, side));
            Apply(grows ? "Agrandar ambiente" : "Achicar ambiente",
                plan => plan.PushWall(id, side, line, shared, out string problem) ? null : problem ?? "El muro quedó en su lugar.");
        }

        private static void RotateRoom(bool clockwise)
        {
            if (FocusRoom is not { } room) return;
            int id = room.id;
            Apply("Girar " + room.Label, plan => plan.RotateRoom(id, clockwise, out string problem) ? null : problem);
        }

        private static void ChangeRoomKind(HouseRoomSpec room, HouseRoom kind)
        {
            int id = room.id;
            Apply("Cambiar a " + kind, plan => plan.ChangeKind(id, kind));
        }

        private static void BuildWall(Vector2Int a, Vector2Int b)
        {
            if (a == b) return;
            bool alongX = Mathf.Abs(b.x - a.x) >= Mathf.Abs(b.y - a.y);
            int line = alongX ? a.y : a.x, from = alongX ? a.x : a.y, to = alongX ? b.x : b.y;
            int level = floor;
            Apply("Levantar muro", plan => plan.SplitRooms(level, alongX, line, from, to, out string problem) > 0 ? null : problem);
        }

        private static RectInt StairArea(Vector2Int cell, bool alongZ) => new(cell.x, cell.y, alongZ ? 1 : 2, alongZ ? 2 : 1);

        private static string StairProblem(RectInt area)
        {
            if (!Plan.Contains(area)) return "La escalera necesita dos celdas dentro del terreno.";
            if (Plan.rooms.Any(room => room.placed && room.Area.Overlaps(area)))
                return "La escalera necesita dos celdas libres en las dos plantas. Achicá o mové un ambiente.";
            return null;
        }

        private static void PlaceStair(Vector2Int cell)
        {
            bool alongZ = stairAlongZ;
            var area = StairArea(cell, alongZ);
            string problem = StairProblem(area);
            if (problem != null) { message = problem; return; }
            HouseSession.Edit("Ubicar escalera", () =>
            {
                (Plan.hasStair, Plan.stairX, Plan.stairZ, Plan.stairAlongZ) = (true, cell.x, cell.y, alongZ);
                Plan.CleanOpenings();
            });
        }

        // ---- Aberturas ----

        private static bool DefaultFace(HouseEdge edge, Dictionary<Vector2Int, int> cells) =>
            HousePlan.Owner(cells, edge.Positive) != 0;

        private static HouseAperture OpeningAt(HouseOpeningAsset asset, HouseEdge edge, float offset,
            Dictionary<Vector2Int, int> cells, float bottom, bool flip)
        {
            bool exterior = HousePlan.Owner(cells, edge.Negative) == 0 || HousePlan.Owner(cells, edge.Positive) == 0;
            var kind = asset.Family switch
            {
                HouseOpeningFamily.Puertas => exterior ? HouseOpening.Entrada : HouseOpening.Puerta,
                HouseOpeningFamily.Portones => HouseOpening.Portón,
                _ => HouseOpening.Ventana
            };
            return new HouseAperture
            {
                edge = edge, kind = kind, assetId = asset.Id, offset = offset,
                sill = kind == HouseOpening.Ventana ? bottom : 0,
                intoPositive = DefaultFace(edge, cells) != (asset.Family == HouseOpeningFamily.Puertas && flip)
            };
        }

        private static void OpeningCandidate(Ray ray, HouseOpeningAsset asset, float bottom, bool flip, HouseAperture replacing)
        {
            candidate = null;
            dragValid = false;
            dragProblem = null;
            if (asset != null && PickWall(ray, true, out var edge, out float offset, out _, out _))
            {
                var cells = Plan.Cells(floor);
                candidate = OpeningAt(asset, edge, HouseOpeningAsset.Align(offset), cells, bottom, flip);
                dragValid = Plan.CanPlaceOpening(candidate, cells, replacing, out dragProblem);
                if (dragValid && HouseBuild.Prefab(candidate.assetId) == null)
                {
                    dragValid = false;
                    dragProblem = $"Falta el prefab {candidate.assetId}. Importá los prefabs del catálogo.";
                }
                status = dragValid
                    ? $"{asset.Name} · {asset.Width:0.##} × {asset.Height:0.##} m · {candidate.kind}" +
                      (asset.Family == HouseOpeningFamily.Puertas ? " · , o . invierte la apertura" : " · [ y ] cambian la altura")
                    : dragProblem;
            }
            try { ShowGhost(dragValid ? candidate : null, replacing); }
            catch (Exception exception) { ClearGhost(); status = exception.Message; }
        }

        private static void CommitOpening(HouseAperture item, HouseAperture replacing)
        {
            ClearGhost();
            HouseSession.Edit(replacing == null ? "Colocar abertura" : "Mover abertura", () => Plan.PlaceOpening(item, replacing));
        }

        private static bool SameOpening(HouseAperture a, HouseAperture b) => a.edge.Equals(b.edge) && a.assetId == b.assetId &&
            a.offset == b.offset && a.sill == b.sill && a.intoPositive == b.intoPositive && a.kind == b.kind;

        private static void ShowGhost(HouseAperture item, HouseAperture replacing)
        {
            if (item == null || live == null) { ClearGhost(); return; }
            if (ghost != null && ghostReplacing == replacing && SameOpening(ghostOpening, item)) return;
            ClearGhost();
            var cells = Plan.Cells(floor);
            var previous = Plan.openings.Where(opening => opening.edge.floor == floor && Plan.FitsWall(opening, cells, out _)).ToArray();
            var removed = previous.Where(opening => opening == replacing ||
                (item.kind == HouseOpening.Entrada && opening.kind == HouseOpening.Entrada)).ToArray();
            var touched = Plan.Edges(floor, cells).Where(edge => item.Touches(edge) || removed.Any(opening => opening.Touches(edge))).ToArray();
            foreach (var edge in touched)
                if (live.WallObjects.TryGetValue(edge, out var wall) && wall != null && wall.activeSelf)
                {
                    wall.SetActive(false);
                    HiddenWalls.Add(wall);
                }
            ghost = new HouseBuild(Plan, SceneManager.GetActiveScene());
            ghost.Root.name = GhostName;
            ghostOpening = item;
            ghostReplacing = replacing;
            try { ghost.AssembleWallPreview(floor, touched, cells, previous.Except(removed).Append(item).ToArray()); }
            finally
            {
                Temporary(ghost.Root);
                ghost.Root.transform.SetPositionAndRotation(anchorPosition, anchorRotation);
            }
        }

        private static void ClearGhost()
        {
            ghost?.Dispose();
            ghost = null;
            ghostOpening = ghostReplacing = null;
            foreach (var wall in HiddenWalls)
                if (wall != null) wall.SetActive(true);
            HiddenWalls.Clear();
        }

        // ---- Muebles: medidas, encaje y colisiones ----

        private static Bounds LocalBounds(GameObject instance)
        {
            var inverse = Quaternion.Inverse(instance.transform.rotation);
            var origin = instance.transform.position;
            var bounds = new Bounds();
            bool first = true;
            foreach (var renderer in HouseBuild.Lod0(instance))
            {
                var box = renderer.localBounds;
                var matrix = renderer.transform.localToWorldMatrix;
                for (int i = 0; i < 8; i++)
                {
                    var corner = box.center + Vector3.Scale(box.extents,
                        new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
                    var point = inverse * (matrix.MultiplyPoint3x4(corner) - origin);
                    if (first) { bounds = new Bounds(point, Vector3.zero); first = false; }
                    else bounds.Encapsulate(point);
                }
            }
            return bounds;
        }

        private static Rect Footprint(Bounds local, Pose pose, out float bottom, out float top)
        {
            var rotation = Quaternion.Euler(0, pose.yaw, 0);
            var min = Vector3.positiveInfinity;
            var max = Vector3.negativeInfinity;
            for (int i = 0; i < 8; i++)
            {
                var corner = local.center + Vector3.Scale(local.extents,
                    new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
                var point = pose.pivot + rotation * corner;
                min = Vector3.Min(min, point);
                max = Vector3.Max(max, point);
            }
            bottom = min.y - Base;
            top = max.y - Base;
            return Rect.MinMaxRect(min.x, min.z, max.x, max.z);
        }

        private static Rect WorldFootprint(GameObject instance, out float bottom, out float top)
        {
            var min = Vector3.positiveInfinity;
            var max = Vector3.negativeInfinity;
            foreach (var renderer in HouseBuild.Lod0(instance))
            {
                var box = renderer.bounds;
                for (int i = 0; i < 8; i++)
                {
                    var point = ToLocal(box.center + Vector3.Scale(box.extents,
                        new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1)));
                    min = Vector3.Min(min, point);
                    max = Vector3.Max(max, point);
                }
            }
            bottom = min.y - Base;
            top = max.y - Base;
            return float.IsFinite(min.x) ? Rect.MinMaxRect(min.x, min.z, max.x, max.z) : default;
        }

        private static Rect WallRect(HouseEdge edge) => edge.alongX
            ? Rect.MinMaxRect(edge.x * 4, edge.z * 4 - .135f, edge.x * 4 + 4, edge.z * 4 + .135f)
            : Rect.MinMaxRect(edge.x * 4 - .135f, edge.z * 4, edge.x * 4 + .135f, edge.z * 4 + 4);

        private static Rect Shrink(Rect rect, float amount) =>
            Rect.MinMaxRect(rect.xMin + amount, rect.yMin + amount, rect.xMax - amount, rect.yMax - amount);

        private static bool Inside(Rect inner, Rect outer) => inner.xMin >= outer.xMin - .001f && inner.yMin >= outer.yMin - .001f &&
            inner.xMax <= outer.xMax + .001f && inner.yMax <= outer.yMax + .001f;

        private static float Snapped(float value, bool free) => free ? value : Mathf.Round(value / Snap) * Snap;

        private static Pose FloorPose(Vector3 point, Bounds local, float yaw, bool free, float elevation) => new()
        {
            pivot = new Vector3(Snapped(point.x, free), Base + elevation - local.min.y, Snapped(point.z, free)),
            yaw = yaw
        };

        // Las piezas de pared se apoyan con su dorso sobre la cara del muro que mira la cámara.
        private static bool WallPose(Ray ray, Bounds local, bool free, float elevation, out Pose pose, out string problem)
        {
            pose = default;
            problem = null;
            if (!PickWall(ray, true, out var edge, out float offset, out _, out _)) return false;
            bool positive = FacePositive(ray, edge);
            var normal = edge.Normal * (positive ? 1 : -1);
            float along = Snapped(offset, free);
            var face = edge.Center + edge.Tangent * along + normal * .13f;
            var pivot = face - normal * local.min.z;
            pose = new Pose
            {
                pivot = new Vector3(pivot.x, Base + elevation - local.min.y, pivot.y),
                yaw = Mathf.Atan2(normal.x, normal.y) * Mathf.Rad2Deg
            };
            float position = (edge.Along + .5f) * HousePlan.Module + along;
            float half = local.size.x * .5f;
            if (Plan.openings.Any(item => item.edge.floor == floor && item.Touches(edge) && item.Start < position + half &&
                item.End > position - half && item.Bottom < elevation + local.size.y && item.Top > elevation))
                problem = "La pieza tapa una puerta o una ventana.";
            return true;
        }

        private static string Fit(Bounds local, ref Pose pose, GameObject self, bool wallItem, bool canStack, int keepRoom)
        {
            var foot = Footprint(local, pose, out float bottom, out float top);
            var others = new List<(Rect box, float bottom, float top)>();
            foreach (var (instance, _) in Objects())
                if (instance != self && instance.activeInHierarchy)
                {
                    var box = WorldFootprint(instance, out float otherBottom, out float otherTop);
                    others.Add((box, otherBottom, otherTop));
                }
            if (canStack)
            {
                // Las piezas chicas se apoyan sobre mesadas, mesas y muebles bajos, como en los Sims.
                float surface = others.Where(other => Inside(foot, other.box) && other.top < 1.3f && other.top > bottom)
                    .Select(other => other.top).DefaultIfEmpty(0).Max();
                if (surface > 0)
                {
                    pose.pivot.y += surface - bottom;
                    top += surface - bottom;
                    bottom = surface;
                }
            }
            var forward = Quaternion.Euler(0, pose.yaw, 0) * Vector3.forward;
            var probe = wallItem ? new Vector2(foot.center.x + forward.x * .3f, foot.center.y + forward.z * .3f) : foot.center;
            var room = Plan.RoomAt(floor, probe);
            if (room == null) return "Ubicalo dentro de un ambiente.";
            if (keepRoom > 0 && room.id != keepRoom)
                return "Este mueble es parte del amoblamiento automático de su ambiente. Para otro ambiente, colocá uno nuevo desde Muebles.";
            var inner = Shrink(foot, .02f);
            foreach (var edge in Plan.Edges(floor, Plan.Cells(floor)))
                if (WallRect(edge).Overlaps(inner)) return "Choca con un muro o una abertura.";
            foreach (var other in others)
                if (other.box.Overlaps(inner) && bottom < other.top - .01f && top > other.bottom + .01f)
                    return "Se superpone con otro mueble.";
            return null;
        }

        private static void SetPose(GameObject instance, Pose pose) => instance.transform.SetPositionAndRotation(
            ToWorld(pose.pivot), anchorRotation * Quaternion.Euler(0, pose.yaw, 0));

        private static void EnsurePieceGhost()
        {
            if (furnitureAsset == null) { ClearPieceGhost(); return; }
            if (pieceGhost != null && pieceGhostId == furnitureAsset.Id) return;
            ClearPieceGhost();
            var prefab = HouseBuild.Prefab(furnitureAsset.Id);
            if (prefab == null) { status = $"Falta el prefab {furnitureAsset.Id}. Importá los prefabs del catálogo."; return; }
            pieceGhost = (GameObject)PrefabUtility.InstantiatePrefab(prefab, SceneManager.GetActiveScene());
            pieceGhost.name = PieceGhostName;
            Temporary(pieceGhost);
            pieceGhostLocal = LocalBounds(pieceGhost);
            pieceGhostBottom = pieceGhostLocal.min.y;
            pieceGhostId = furnitureAsset.Id;
        }

        private static void ClearPieceGhost()
        {
            if (pieceGhost != null) Object.DestroyImmediate(pieceGhost);
            pieceGhost = null;
            pieceGhostId = null;
        }

        private static void PieceCandidate(Vector2 mouse, Event input)
        {
            pendingProp = null;
            dragValid = false;
            dragProblem = null;
            EnsurePieceGhost();
            if (pieceGhost == null) return;
            var ray = LocalRay(mouse);
            Pose pose;
            string wallProblem = null;
            bool hit;
            if (furnitureAsset.Wall)
                hit = WallPose(ray, pieceGhostLocal, input.control, furnitureAsset.Elevation + lift, out pose, out wallProblem);
            else
            {
                hit = FloorHit(ray, out var point);
                pose = FloorPose(point, pieceGhostLocal, furnitureYaw, input.control, Mathf.Max(0, lift));
            }
            Activate(pieceGhost, hit);
            if (!hit)
            {
                status = furnitureAsset.Wall ? "Apuntá a un muro para colgar la pieza." : null;
                return;
            }
            dragProblem = Fit(pieceGhostLocal, ref pose, pieceGhost, furnitureAsset.Wall, !furnitureAsset.Wall && lift <= 0, 0) ?? wallProblem;
            if (dragProblem == null && Plan.props.Count >= HousePlan.MaxProps) dragProblem = $"El plano admite hasta {HousePlan.MaxProps} muebles colocados.";
            SetPose(pieceGhost, pose);
            dragValid = dragProblem == null;
            pendingProp = new HouseProp
            {
                assetId = furnitureAsset.Id, floor = floor, x = pose.pivot.x, z = pose.pivot.z, yaw = Mathf.Repeat(pose.yaw, 360),
                elevation = Mathf.Clamp(pose.pivot.y + pieceGhostBottom - Base, 0, 3)
            };
            status = dragValid
                ? $"{furnitureAsset.Name} · , y . giran · [ y ] cambian la altura · Ctrl: sin grilla"
                : dragProblem;
        }

        private static void PlacePiece()
        {
            var prop = pendingProp;
            pendingProp = null;
            HouseSession.Edit("Colocar " + furnitureAsset.Name, () => Plan.props.Add(prop));
        }

        // ---- Mano ----

        private static void BeginGrab(Ray ray)
        {
            grabMoved = false;
            dragValid = true;
            dragProblem = null;
            switch (grabbed.kind)
            {
                case TargetKind.Mueble:
                case TargetKind.Pieza:
                    var instance = grabbed.instance;
                    grabLocal = LocalBounds(instance);
                    var pivot = ToLocal(instance.transform.position);
                    grabYaw = (Quaternion.Inverse(anchorRotation) * instance.transform.rotation).eulerAngles.y;
                    grabPose = new Pose { pivot = pivot, yaw = grabYaw };
                    grabLift = pivot.y + grabLocal.min.y - Base;
                    grabWall = grabbed.kind == TargetKind.Pieza && HouseDecor.Furniture(Plan.props[grabbed.prop].assetId)?.Wall == true;
                    grabOffset = FloorHit(ray, out var point) ? new Vector3(pivot.x - point.x, 0, pivot.z - point.z) : Vector3.zero;
                    break;
                case TargetKind.Ambiente:
                case TargetKind.Escalera:
                    grabCell = grabbed.cell;
                    break;
                case TargetKind.Muro:
                    message = "Los muros siguen a los ambientes: mové el ambiente o usá el mazo para unir dos ambientes.";
                    grabbed = null;
                    break;
            }
        }

        private static void MoveGrab(Vector2 mouse, Event input)
        {
            var ray = LocalRay(mouse);
            grabMoved = true;
            switch (grabbed.kind)
            {
                case TargetKind.Mueble:
                case TargetKind.Pieza:
                {
                    Pose pose;
                    string wallProblem = null;
                    if (grabWall)
                    {
                        if (!WallPose(ray, grabLocal, input.control, grabLift, out pose, out wallProblem)) return;
                    }
                    else
                    {
                        if (!FloorHit(ray, out var point)) return;
                        pose = FloorPose(point + grabOffset, grabLocal, grabYaw, input.control, grabLift);
                    }
                    bool stack = grabbed.kind == TargetKind.Pieza && !grabWall;
                    if (stack) pose.pivot.y = Base - grabLocal.min.y;
                    dragProblem = Fit(grabLocal, ref pose, grabbed.instance, grabWall, stack,
                        grabbed.kind == TargetKind.Mueble ? grabbed.furniture.room : 0) ?? wallProblem;
                    dragValid = dragProblem == null;
                    SetPose(grabbed.instance, pose);
                    grabPose = pose;
                    status = dragValid ? Describe(grabbed) : dragProblem;
                    break;
                }
                case TargetKind.Abertura:
                {
                    var moving = grabbed.opening;
                    bool flip = moving.intoPositive != DefaultFace(moving.edge, Plan.Cells(moving.edge.floor));
                    OpeningCandidate(ray, moving.Asset, moving.Bottom, flip, moving);
                    break;
                }
                case TargetKind.Ambiente:
                {
                    if (!FloorHit(ray, out var point)) return;
                    var area = new RectInt(grabbed.room.Area.position + CellOf(point) - grabCell, grabbed.room.Area.size);
                    candidateArea = area;
                    dragProblem = Plan.RoomProblem(grabbed.room, floor, area);
                    dragValid = dragProblem == null;
                    status = dragValid ? Describe(grabbed) : dragProblem;
                    break;
                }
                case TargetKind.Escalera:
                {
                    if (!FloorHit(ray, out var point)) return;
                    var area = new RectInt(Plan.Stair.position + CellOf(point) - grabCell, Plan.Stair.size);
                    candidateArea = area;
                    dragProblem = StairProblem(area);
                    dragValid = dragProblem == null;
                    status = dragValid ? "Escalera" : dragProblem;
                    break;
                }
            }
        }

        private static void DropGrab()
        {
            if (!grabMoved) return;
            var item = grabbed;
            if (item.kind == TargetKind.Abertura)
            {
                if (candidate != null && dragValid) CommitOpening(candidate, item.opening);
                else { ClearGhost(); message = dragProblem ?? "Soltá la abertura sobre un muro."; }
                return;
            }
            if (!dragValid)
            {
                message = dragProblem;
                dirty = true;
                return;
            }
            switch (item.kind)
            {
                case TargetKind.Mueble:
                case TargetKind.Pieza:
                    CommitPose(item, grabPose, grabLocal);
                    break;
                case TargetKind.Ambiente when candidateArea.HasValue && candidateArea.Value.position != item.room.Area.position:
                    var area = candidateArea.Value;
                    HouseSession.Edit("Mover " + item.room.Label, () => Plan.MoveRoom(item.room, area));
                    break;
                case TargetKind.Escalera when candidateArea.HasValue:
                    var stair = candidateArea.Value.position;
                    HouseSession.Edit("Mover escalera", () =>
                    {
                        (Plan.stairX, Plan.stairZ) = (stair.x, stair.y);
                        Plan.CleanOpenings();
                    });
                    break;
            }
        }

        private static void CommitPose(Target item, Pose pose, Bounds local)
        {
            if (item.kind == TargetKind.Pieza)
            {
                int index = item.prop;
                float elevation = Mathf.Clamp(pose.pivot.y + local.min.y - Base, 0, 3);
                HouseSession.Edit("Mover mueble", () =>
                {
                    var prop = Plan.props[index];
                    (prop.x, prop.z, prop.yaw, prop.elevation) = (pose.pivot.x, pose.pivot.z, Mathf.Repeat(pose.yaw, 360), elevation);
                });
                return;
            }
            var furniture = item.furniture;
            HouseSession.Edit("Mover mueble", () =>
            {
                Plan.furnishings.RemoveAll(value => value.room == furniture.room && value.slot == furniture.slot);
                Plan.furnishings.Add(new HouseFurnishing
                {
                    room = furniture.room, slot = furniture.slot, x = pose.pivot.x, z = pose.pivot.z, yaw = Mathf.Repeat(pose.yaw, 360)
                });
            });
        }

        private static void RotateObject(Target item, float degrees)
        {
            if (item.kind is not (TargetKind.Mueble or TargetKind.Pieza) || item.instance == null) return;
            if (item.kind == TargetKind.Pieza && HouseDecor.Furniture(Plan.props[item.prop].assetId)?.Wall == true)
            {
                message = "Las piezas de pared siguen la orientación del muro.";
                return;
            }
            var local = LocalBounds(item.instance);
            var pose = new Pose
            {
                pivot = ToLocal(item.instance.transform.position),
                yaw = (Quaternion.Inverse(anchorRotation) * item.instance.transform.rotation).eulerAngles.y + degrees
            };
            string problem = Fit(local, ref pose, item.instance, false, false, item.kind == TargetKind.Mueble ? item.furniture.room : 0);
            if (problem != null) { message = problem; return; }
            CommitPose(item, pose, local);
        }

        // ---- Mazo y pintura ----

        private static void Demolish(Target item)
        {
            switch (item.kind)
            {
                case TargetKind.Pieza:
                    int index = item.prop;
                    if (index < Plan.props.Count) HouseSession.Edit("Quitar mueble", () => Plan.props.RemoveAt(index));
                    break;
                case TargetKind.Mueble:
                    var furniture = item.furniture;
                    HouseSession.Edit("Quitar mueble", () =>
                    {
                        var custom = Plan.furnishings.Find(value => value.room == furniture.room && value.slot == furniture.slot);
                        if (custom == null)
                        {
                            custom = new HouseFurnishing { room = furniture.room, slot = furniture.slot, x = furniture.x, z = furniture.z, yaw = furniture.yaw };
                            Plan.furnishings.Add(custom);
                        }
                        custom.omitted = true;
                    });
                    break;
                case TargetKind.Abertura:
                    var opening = item.opening;
                    HouseSession.Edit("Quitar abertura", () => Plan.openings.Remove(opening));
                    break;
                case TargetKind.Muro:
                    var edge = item.edge;
                    Apply("Quitar muro", plan => plan.MergeRooms(edge, out string problem) ? null : problem ?? "No se pudo quitar el muro.");
                    break;
                case TargetKind.Ambiente:
                    int id = item.room.id;
                    HouseSession.Edit("Demoler " + item.room.Label, () => Plan.RemoveRoom(Plan.rooms.Find(room => room.id == id)));
                    break;
                case TargetKind.Escalera:
                    HouseSession.Edit("Quitar escalera", () =>
                    {
                        Plan.hasStair = false;
                        Plan.CleanOpenings();
                    });
                    break;
            }
            if (selected != null && (selected == item || selected.instance == item.instance)) selected = null;
        }

        private static void PaintAt(Vector2 mouse, Event input)
        {
            if (paintWalls)
            {
                var item = Pick(mouse, false, true, false, true);
                if (item?.kind is not (TargetKind.Muro or TargetKind.Abertura)) return;
                var cells = Plan.Cells(floor);
                var wall = item.edge;
                bool side = item.positiveSide;
                if (input.control)
                {
                    wallSlug = Plan.paints.Find(paint => paint.edge.Equals(wall) && paint.positive == side)?.material ?? "";
                    message = "Material tomado: " + FinishName(HouseDecor.WallFinishes, wallSlug);
                    return;
                }
                int owner = HousePlan.Owner(cells, side ? wall.Positive : wall.Negative);
                var faces = input.shift
                    ? Plan.Edges(floor, cells).SelectMany(edge => new[] { (edge, true), (edge, false) })
                        .Where(face => HousePlan.Owner(cells, face.Item2 ? face.Item1.Positive : face.Item1.Negative) == owner).ToArray()
                    : new[] { (wall, side) };
                string slug = wallSlug;
                HouseSession.Edit("Pintar muro", () =>
                {
                    foreach (var (edge, positive) in faces)
                    {
                        Plan.paints.RemoveAll(paint => paint.edge.Equals(edge) && paint.positive == positive);
                        if (slug.Length > 0) Plan.paints.Add(new HouseWallPaint { edge = edge, positive = positive, material = slug });
                    }
                });
                return;
            }
            var target = Pick(mouse, false, false);
            if (target?.kind != TargetKind.Ambiente) return;
            if (input.control)
            {
                floorSlug = target.room.floorMaterial ?? "";
                message = "Material tomado: " + FinishName(HouseDecor.FloorFinishes, floorSlug);
                return;
            }
            string floorFinish = floorSlug;
            int id = target.room.id, level = floor;
            bool all = input.shift;
            HouseSession.Edit("Pintar piso", () =>
            {
                foreach (var room in Plan.rooms.Where(room => all ? room.placed && room.floor == level : room.id == id))
                    room.floorMaterial = floorFinish;
            });
        }

        private static void StrokeAt(Vector2 mouse)
        {
            if (paintWalls)
            {
                var item = Pick(mouse, false, true, false, true);
                if (item?.kind is TargetKind.Muro or TargetKind.Abertura && !StrokeFaces.Contains((item.edge, item.positiveSide)))
                    StrokeFaces.Add((item.edge, item.positiveSide));
                return;
            }
            var target = Pick(mouse, false, false);
            if (target?.kind == TargetKind.Ambiente && !StrokeRooms.Contains(target.room.id)) StrokeRooms.Add(target.room.id);
        }

        // Pintar arrastrando, como en los Sims: el trazo entero es un solo paso de Deshacer.
        private static void ApplyStroke()
        {
            stroking = false;
            var faces = StrokeFaces.ToArray();
            var ids = StrokeRooms.ToArray();
            StrokeFaces.Clear();
            StrokeRooms.Clear();
            if (paintWalls && faces.Length > 0)
            {
                string slug = wallSlug;
                HouseSession.Edit(faces.Length == 1 ? "Pintar muro" : "Pintar muros", () =>
                {
                    foreach (var (edge, positive) in faces)
                    {
                        Plan.paints.RemoveAll(paint => paint.edge.Equals(edge) && paint.positive == positive);
                        if (slug.Length > 0) Plan.paints.Add(new HouseWallPaint { edge = edge, positive = positive, material = slug });
                    }
                });
            }
            else if (!paintWalls && ids.Length > 0)
            {
                string slug = floorSlug;
                HouseSession.Edit(ids.Length == 1 ? "Pintar piso" : "Pintar pisos", () =>
                {
                    foreach (var room in Plan.rooms.Where(room => ids.Contains(room.id))) room.floorMaterial = slug;
                });
            }
        }

        // Cuentagotas de los Sims: copia el mueble, la abertura o el material bajo el cursor y deja lista la herramienta.
        private static void Eyedrop(Vector2 mouse)
        {
            var item = Pick(mouse, true, true, true, true);
            switch (item?.kind)
            {
                case TargetKind.Pieza:
                    CopyFurniture(Plan.props[item.prop].assetId, Plan.props[item.prop].yaw);
                    break;
                case TargetKind.Mueble:
                    CopyFurniture(Path.GetFileNameWithoutExtension(PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(item.instance) ?? ""),
                        item.furniture.yaw);
                    break;
                case TargetKind.Abertura:
                {
                    var opening = item.opening;
                    var asset = opening.Asset;
                    if (asset == null || !HouseOpeningAsset.All.Contains(asset))
                    {
                        message = "Esa abertura no está en la paleta.";
                        break;
                    }
                    bool flip = opening.intoPositive != DefaultFace(opening.edge, Plan.Cells(floor));
                    SetTool(HouseBuildTool.Abertura);
                    PickOpening(asset);
                    (sill, flipDoor) = (opening.Bottom, flip);
                    message = $"Copiado: {asset.Name}. Hacé clic en un muro para colocar otra.";
                    break;
                }
                case TargetKind.Muro:
                {
                    var wall = item.edge;
                    bool side = item.positiveSide;
                    wallSlug = Plan.paints.Find(paint => paint.edge.Equals(wall) && paint.positive == side)?.material ?? "";
                    paintWalls = true;
                    SetTool(HouseBuildTool.Pintura);
                    message = "Copiado: " + FinishName(HouseDecor.WallFinishes, wallSlug);
                    break;
                }
                case TargetKind.Ambiente:
                    floorSlug = item.room.floorMaterial ?? "";
                    paintWalls = false;
                    SetTool(HouseBuildTool.Pintura);
                    message = "Copiado: " + FinishName(HouseDecor.FloorFinishes, floorSlug);
                    break;
                default:
                    message = "Hacé clic sobre un mueble, una abertura, un muro o un piso para copiarlo.";
                    break;
            }
        }

        private static void CopyFurniture(string id, float yaw)
        {
            var asset = HouseDecor.Furniture(id);
            if (asset == null)
            {
                message = "Ese mueble no está en la paleta de Muebles.";
                return;
            }
            (furnitureAsset, furnitureFamily, lift) = (asset, asset.Family, 0);
            furnitureYaw = Mathf.Repeat(Mathf.Round(yaw / 45) * 45, 360);
            ClearPieceGhost();
            SetTool(HouseBuildTool.Muebles);
            message = $"Copiado: {asset.Name}. Hacé clic para colocar otro; Esc lo suelta.";
        }

        private static string FinishName(HouseFinish[] finishes, string slug) =>
            finishes.FirstOrDefault(item => item.Slug == slug).Name ?? slug;

        // ---- Accesos para HouseBuildModeVerification ----

        internal static GameObject LiveRoot => live?.Root;
        internal static GameObject EditedHouse => target;
        internal static string LastMessage => message;
        internal static IReadOnlyDictionary<int, GameObject> LiveProps => live?.PropObjects;
        internal static IReadOnlyDictionary<HouseEdge, GameObject> LiveWalls => live?.WallObjects;

        internal static void RebuildNow() => Rebuild();

        // Reproduce un clic de la herramienta Muebles sobre un punto del piso de planta baja.
        internal static string TryPiece(string id, Vector2 point, float yaw, out HouseProp prop)
        {
            prop = null;
            if (dirty || live == null) Rebuild();
            (furnitureAsset, floor, lift) = (HouseDecor.Furniture(id), 0, 0);
            EnsurePieceGhost();
            if (pieceGhost == null) return status ?? "Sin previsualización.";
            var pose = FloorPose(new Vector3(point.x, Base, point.y), pieceGhostLocal, yaw, true, 0);
            string problem = Fit(pieceGhostLocal, ref pose, pieceGhost, false, true, 0);
            var placed = new HouseProp
            {
                assetId = id, floor = 0, x = pose.pivot.x, z = pose.pivot.z, yaw = yaw,
                elevation = Mathf.Clamp(pose.pivot.y + pieceGhostBottom - Base, 0, 3)
            };
            ClearPieceGhost();
            furnitureAsset = null;
            if (problem != null) return problem;
            HouseSession.Edit("Colocar mueble", () => Plan.props.Add(placed));
            Rebuild();
            prop = placed;
            return null;
        }

        // ---- Publicación ----

        private static void Publish()
        {
            try
            {
                string path = HouseBuild.Publish(Plan, out var warnings);
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path + "/Casa.prefab");
                var scene = SceneManager.GetActiveScene();
                message = "Casa publicada en " + path + (warnings.Length == 0 ? "" : $" · {warnings.Length} avisos");
                if (HouseBuild.PlanPathForScene(scene.path) != null)
                {
                    if (EditorUtility.DisplayDialog("Casa publicada", "Este recorrido corresponde a la entrega anterior. ¿Abrir el recorrido nuevo?",
                        "Abrir recorrido", "Quedarme aquí") && EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                        EditorSceneManager.OpenScene(path + "/Recorrido.unity");
                    return;
                }
                var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
                Undo.RegisterCreatedObjectUndo(instance, "Publicar casa");
                if (target != null)
                {
                    Undo.SetTransformParent(instance.transform, target.transform.parent, "Publicar casa");
                    instance.transform.SetPositionAndRotation(target.transform.position, target.transform.rotation);
                    instance.transform.SetSiblingIndex(target.transform.GetSiblingIndex());
                    SceneVisibilityManager.instance.Show(target, true);
                    Undo.DestroyObjectImmediate(target);
                }
                else instance.transform.SetPositionAndRotation(anchorPosition, anchorRotation);
                target = instance;
                SceneVisibilityManager.instance.Hide(target, true);
                EditorSceneManager.MarkSceneDirty(scene);
            }
            catch (Exception exception) { message = exception.Message; }
        }
    }
}
