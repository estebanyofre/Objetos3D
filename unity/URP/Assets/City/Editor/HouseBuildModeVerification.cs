using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    // Pruebas del modo construcción de la escena: operaciones de muro, terminaciones, muebles y ciclo de edición.
    public static class HouseBuildModeVerification
    {
        private static void Check(bool condition, string label)
        {
            if (!condition) throw new InvalidOperationException("Modo construcción: " + label);
            Debug.Log("Modo construcción · OK · " + label);
        }

        public static void Run()
        {
            VerifyWalls();
            VerifyRoomHandles();
            VerifySchema();
            VerifyJoints();
            string draft = JsonUtility.ToJson(HouseSession.Plan);
            try
            {
                VerifyDraftEditing();
                VerifySceneHouse();
            }
            finally
            {
                HouseBuildMode.End();
                HouseSession.Edit("Restaurar borrador", () => HouseSession.State.plan = HousePlan.Read(draft));
            }
        }

        private static void VerifyWalls()
        {
            var plan = new HousePlan { width = 4, depth = 3 };
            plan.rooms.Add(new HouseRoomSpec { id = 1, kind = HouseRoom.Living, width = 3, depth = 2, placed = true });
            plan.props.Add(new HouseProp { assetId = "city-031", x = 10, z = 2 });
            Check(plan.SplitRooms(0, false, 1, 0, 2, out _) == 1 && plan.rooms.Count == 2 &&
                plan.rooms[0].width == 1 && plan.rooms[1].x == 1 && plan.rooms[1].width == 2, "un muro nuevo divide el ambiente que cruza");
            Check(plan.SplitRooms(0, true, 1, 1, 2, out string partial) == 0 && partial != null && plan.rooms.Count == 2,
                "un muro que no cruza el ambiente de lado a lado se rechaza");
            Check(plan.MergeRooms(new HouseEdge(0, 1, 0, false), out _) && plan.rooms.Count == 1 && plan.rooms[0].width == 3,
                "quitar el muro interior une los dos ambientes");
            Check(!plan.MergeRooms(new HouseEdge(0, 0, 0, false), out string exterior) && exterior != null,
                "los muros exteriores no se quitan con el mazo");

            var shaped = new HousePlan { width = 3, depth = 2 };
            shaped.rooms.Add(new HouseRoomSpec { id = 1, kind = HouseRoom.Living, placed = true });
            shaped.rooms.Add(new HouseRoomSpec { id = 2, kind = HouseRoom.Comedor, x = 1, depth = 2, placed = true });
            Check(!shaped.MergeRooms(new HouseEdge(0, 1, 0, false), out _) && shaped.rooms.Count == 2,
                "dos ambientes que no forman un rectángulo siguen separados");

            plan.MoveRoom(plan.rooms[0], new RectInt(1, 1, 3, 2));
            Check(Mathf.Approximately(plan.props[0].x, 14) && Mathf.Approximately(plan.props[0].z, 6), "mover un ambiente lleva sus muebles");
            plan.RemoveRoom(plan.rooms[0]);
            Check(plan.rooms.Count == 0 && plan.props.Count == 0, "demoler un ambiente quita sus muebles");
        }

        // Flechas de los Sims: empujar y tirar muros, girar ambientes, quitar muros en línea y cambiar el uso.
        private static void VerifyRoomHandles()
        {
            var plan = new HousePlan { width = 4, depth = 2 };
            plan.rooms.Add(new HouseRoomSpec { id = 1, kind = HouseRoom.Living, width = 2, depth = 2, placed = true });
            plan.rooms.Add(new HouseRoomSpec { id = 2, kind = HouseRoom.Comedor, x = 2, width = 2, depth = 2, placed = true });
            plan.props.Add(new HouseProp { assetId = "city-031", x = 6, z = 2 });
            Check(plan.PushWall(1, Vector2Int.right, 3, true, out _) && plan.rooms[0].width == 3 && plan.rooms[1].x == 3 && plan.rooms[1].width == 1,
                "empujar un muro compartido agranda el ambiente y achica al vecino");
            Check(!plan.PushWall(1, Vector2Int.right, 4, true, out string tooSmall) && tooSmall != null &&
                plan.rooms[0].width == 3 && plan.rooms[1].width == 1, "el vecino no se achica por debajo de un módulo y nada cambia");
            Check(plan.PushWall(1, Vector2Int.right, 2, true, out _) && plan.rooms[0].width == 2 && plan.rooms[1].x == 2 && plan.rooms[1].width == 2,
                "tirar el muro compartido lo devuelve con el vecino");
            Check(!plan.PushWall(1, Vector2Int.right, 3, false, out string overlap) && overlap.Contains("superpondría") && plan.rooms[0].width == 2,
                "sin el vecino, empujar contra otro ambiente se rechaza");
            Check(!plan.PushWall(1, Vector2Int.left, -1, true, out string outside) && outside.Contains("terreno"), "el muro no sale del terreno");
            Check(plan.PushWall(1, Vector2Int.right, 1, false, out _) && plan.rooms[0].width == 1 && plan.rooms[1].x == 2 && plan.props.Count == 0,
                "achicar solo este ambiente deja libre el resto y quita los muebles que quedan afuera");

            var turning = new HousePlan { width = 6, depth = 6 };
            turning.rooms.Add(new HouseRoomSpec { id = 1, kind = HouseRoom.Living, x = 1, z = 1, width = 3, depth = 1, placed = true });
            turning.props.Add(new HouseProp { assetId = "city-031", x = 14, z = 6 });
            turning.openings.Add(new HouseAperture { edge = new HouseEdge(0, 2, 1, true), kind = HouseOpening.Ventana, intoPositive = true });
            turning.paints.Add(new HouseWallPaint { edge = new HouseEdge(0, 2, 1, true), positive = true, material = "pintura_verde" });
            Check(turning.RotateRoom(1, true, out _) && turning.rooms[0].Area.Equals(new RectInt(2, 0, 1, 3)),
                "girar un ambiente intercambia ancho y fondo sobre su centro");
            Check(Mathf.Abs(turning.props[0].x - 10) < .01f && Mathf.Abs(turning.props[0].z - 2) < .01f && Mathf.Approximately(turning.props[0].yaw, 90),
                "los muebles giran con el ambiente");
            Check(turning.openings.Count == 1 && turning.openings[0].edge.Equals(new HouseEdge(0, 2, 1, false)) &&
                turning.paints.Count == 1 && turning.paints[0].edge.Equals(new HouseEdge(0, 2, 1, false)) && turning.paints[0].positive,
                "la ventana y la pintura siguen al muro girado");
            turning.rooms.Add(new HouseRoomSpec { id = 2, kind = HouseRoom.Cochera, x = 4, width = 1, depth = 2, placed = true });
            Check(!turning.RotateRoom(2, true, out string garage) && garage != null, "la cochera no se gira");
            Check(turning.ChangeKind(1, HouseRoom.Cochera) != null && turning.ChangeKind(1, HouseRoom.Dormitorio) == null &&
                turning.rooms[0].kind == HouseRoom.Dormitorio, "cambiar el uso respeta la medida de la cochera");

            var row = new HousePlan { width = 2, depth = 3 };
            for (int i = 0; i < 3; i++)
                row.rooms.Add(new HouseRoomSpec { id = i + 1, kind = HouseRoom.Living, z = i, width = 2, depth = 1, placed = true });
            Check(row.RemoveWalls(0, true, 1, 0, 2, out _) == 1 && row.rooms.Count == 2, "Ctrl con la herramienta Muro quita los muros de la línea");
            Check(row.RemoveWalls(0, true, 0, 0, 2, out string none) == 0 && none != null, "los muros exteriores no se quitan en línea");
        }

        private static void VerifySchema()
        {
            var plan = HouseVerification.Example(false);
            plan.rooms[1].floorMaterial = "marmol";
            plan.paints.Add(new HouseWallPaint { edge = new HouseEdge(0, 1, 0, true), positive = true, material = "pintura_verde" });
            plan.props.Add(new HouseProp { assetId = "city-031", x = 2, z = 4, yaw = 90 });
            var reopened = HousePlan.Read(JsonUtility.ToJson(plan));
            Check(reopened.schemaVersion == 3 && reopened.rooms[1].floorMaterial == "marmol" && reopened.paints.Count == 1 &&
                reopened.props.Count == 1 && reopened.props[0].yaw == 90, "JSON versión 3 conserva pisos, pintura y muebles");

            string legacy = JsonUtility.ToJson(HouseVerification.Example(false)).Replace("\"schemaVersion\":3", "\"schemaVersion\":2")
                .Replace(",\"props\":[]", "").Replace(",\"paints\":[]", "").Replace(",\"floorMaterial\":\"\"", "");
            var old = HousePlan.Read(legacy);
            Check(old.props.Count == 0 && old.paints.Count == 0 && old.rooms.All(room => room.floorMaterial == "") && old.Validate().Count == 0,
                "los planos de versión 2 se siguen abriendo");

            plan.paints[0].material = "oro";
            bool rejected = false;
            try { HousePlan.Read(JsonUtility.ToJson(plan)); }
            catch (ArgumentException) { rejected = true; }
            Check(rejected, "se rechazan terminaciones fuera de la paleta");
        }

        // Las esquinas en L, los parapetos y la faja entre plantas no dejan huecos ni escalones contra el techo.
        private static void VerifyJoints()
        {
            var scene = EditorSceneManager.NewPreviewScene();
            try
            {
                using (var flat = new HouseBuild(HouseVerification.Example(false), scene))
                {
                    flat.Assemble();
                    Check(flat.Errors.Count == 0, "uniones sin errores · " + string.Join(" | ", flat.Errors));
                    var corner = flat.Joints.Select(item => item.joint).FirstOrDefault(item => item.name == "Unión (4, 0)");
                    Check(corner != null && Covered(corner, new Vector3(16.06f, 1.5f, -.06f)) && Covered(corner, new Vector3(16.06f, 3.3f, -.06f)),
                        "la esquina exterior se cierra hasta el parapeto");
                    Check(Covered(corner, new Vector3(16.15f, 3.47f, -.15f)) && Covered(corner, new Vector3(16.07f, -.1f, -.07f)),
                        "la albardilla y el zócalo doblan la esquina");
                    var renderers = flat.Root.GetComponentsInChildren<MeshRenderer>(true);
                    float roof = renderers.Where(item => item.GetComponentsInParent<Transform>(true).Any(parent => parent.name.StartsWith("city-483")))
                        .Select(item => item.bounds.max.y).DefaultIfEmpty(0).Max();
                    float coping = renderers.Where(item => item.name == "Albardilla").Select(item => item.bounds.max.y).DefaultIfEmpty(0).Max();
                    Check(roof > 3 && coping > roof + .15f, "el parapeto supera la cubierta y tapa su borde");
                    Check(flat.Joints.Count >= 4 && flat.Joints.All(item => item.joint.transform.Find("Esquina") != null),
                        "cada esquina en L recibe su pieza de cierre");
                }
                using (var upper = new HouseBuild(HouseVerification.Example(true), scene))
                {
                    upper.Assemble();
                    var names = upper.Root.GetComponentsInChildren<Transform>(true).Select(item => item.name).ToHashSet();
                    Check(names.Contains("Faja entre plantas") && names.Contains("Esquina de la faja") && names.Contains("Frontón de ladrillo"),
                        "faja entre plantas y frontón macizo en la casa de dos pisos");
                    var gable = upper.Root.GetComponentsInChildren<MeshFilter>(true).First(item => item.name == "Frontón de ladrillo");
                    var bounds = gable.GetComponent<MeshRenderer>().bounds;
                    Check(bounds.size.z > .27f || bounds.size.x > 8.2f, "el frontón llega a la cara del ladrillo");
                }
            }
            finally { EditorSceneManager.ClosePreviewScene(scene); }
        }

        private static bool Covered(GameObject root, Vector3 point) =>
            root.GetComponentsInChildren<MeshRenderer>(true).Any(item => item.bounds.Contains(point));

        private static void VerifyDraftEditing()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var plan = HouseVerification.Example(false);
            plan.rooms[1].floorMaterial = "marmol";
            var paint = new HouseEdge(0, 1, 0, true);
            plan.paints.Add(new HouseWallPaint { edge = paint, positive = true, material = "pintura_verde" });
            HouseSession.Edit("Verificar modo construcción", () => HouseSession.State.plan = plan);
            HouseBuildMode.Begin();
            Check(HouseBuildMode.EditedHouse == null && HouseBuildMode.LastMessage.Contains("No hay una casa"),
                "sin casa en la escena se edita el borrador");
            HouseBuildMode.RebuildNow();
            var root = HouseBuildMode.LiveRoot;
            Check(root != null && root.scene == SceneManager.GetActiveScene() &&
                root.GetComponentsInChildren<Transform>(true).All(item => (item.gameObject.hideFlags & HideFlags.DontSave) == HideFlags.DontSave),
                "la casa en vivo se arma en la escena sin guardarse");

            var marble = AssetDatabase.LoadAssetAtPath<Material>("Assets/City/Generated/Materials/marmol.mat");
            var green = AssetDatabase.LoadAssetAtPath<Material>("Assets/City/Generated/Materials/pintura_verde.mat");
            var tile = root.GetComponentsInChildren<Transform>(true).First(item => item.name == "city-481 · Piso (1, 0)");
            Check(tile.GetComponentsInChildren<MeshRenderer>(true).Any(item => item.sharedMaterials.Contains(marble)), "pintura de piso por ambiente");
            var layers = HouseBuildMode.LiveWalls[paint].GetComponentsInChildren<MeshRenderer>(true).Where(item => item.name == "Pintura").ToArray();
            Check(layers.Length > 0 && layers.All(item => item.sharedMaterial == green && item.transform.localPosition.z > 0),
                "pintura de pared en la cara del ambiente");

            // La cochera no tiene amoblamiento automático: sirve para probar encajes y apilado.
            Check(HouseBuildMode.TryPiece("city-030", new Vector2(2, 5.5f), 0, out _) == null, "mueble colocado dentro de un ambiente");
            Check(HouseBuildMode.TryPiece("city-049", new Vector2(2, 5.5f), 0, out var stacked) == null && stacked.elevation > .3f,
                "las piezas chicas se apoyan sobre otro mueble");
            Check(HouseBuildMode.TryPiece("city-031", new Vector2(2, 5.5f), 0, out _)?.Contains("superpone") == true,
                "dos muebles no ocupan el mismo lugar");
            Check(HouseBuildMode.TryPiece("city-031", new Vector2(.05f, 3), 0, out _)?.Contains("muro") == true, "los muebles no atraviesan muros");
            Check(HouseBuildMode.TryPiece("city-031", new Vector2(-3, 3), 0, out _)?.Contains("dentro") == true, "los muebles van dentro de un ambiente");
            var microwave = HouseBuildMode.LiveProps[1];
            float bottom = HouseBuild.Measure(HouseBuild.Lod0(microwave)).min.y;
            Check(HouseSession.Plan.props.Count == 2 && Mathf.Abs(bottom - stacked.elevation) < .02f, "la casa en vivo respeta la altura guardada");
            Check(HouseSession.Plan.Validate().Count == 0, "el plano con muebles y terminaciones sigue siendo publicable");

            HouseBuildMode.End();
            Check(root == null && !SceneManager.GetActiveScene().GetRootGameObjects().Any(), "salir del modo deja la escena como estaba");
        }

        private static void VerifySceneHouse()
        {
            var plan = HouseVerification.Example(false);
            plan.name = "Verificación · Modo construcción";
            string path = HouseBuild.Publish(plan, out _);
            try
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path + "/Casa.prefab");
                var house = (GameObject)PrefabUtility.InstantiatePrefab(prefab, SceneManager.GetActiveScene());
                house.transform.SetPositionAndRotation(new Vector3(20, 0, 8), Quaternion.Euler(0, 90, 0));
                Selection.activeGameObject = house;
                HouseSession.Edit("Verificar modo construcción", () => HouseSession.State.plan = new HousePlan());

                HouseBuildMode.Begin();
                var saved = HousePlan.Read(File.ReadAllText(path + "/Plano.json"));
                Check(HouseBuildMode.EditedHouse == house && JsonUtility.ToJson(HouseSession.Plan) == JsonUtility.ToJson(saved),
                    "la casa seleccionada se edita con su plano guardado");
                Check(SceneVisibilityManager.instance.IsHidden(house), "la casa publicada se oculta mientras se edita");
                HouseBuildMode.RebuildNow();
                var root = HouseBuildMode.LiveRoot.transform;
                Check(Vector3.Distance(root.position, house.transform.position) < .001f && Quaternion.Angle(root.rotation, house.transform.rotation) < .01f,
                    "la casa en vivo ocupa el lugar de la casa publicada");
                HouseBuildMode.End();
                Check(!SceneVisibilityManager.instance.IsHidden(house) && HouseBuildMode.LiveRoot == null, "al salir vuelve a verse la casa publicada");
                Object.DestroyImmediate(house);
            }
            finally { AssetDatabase.DeleteAsset(path); }
        }
    }
}
