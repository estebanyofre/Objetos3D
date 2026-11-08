using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace CityCatalog.Editor
{
    // Escena piloto: casa de dos ambientes (dormitorio y comedor) armada con los módulos de 4 m, más la calle.
    // Ejes medidos (paso 12): Unity X = −X de Blender, Unity Y = Z, Unity Z = −Y. Con rotación 0 el frente de un
    // mueble mira a +Z en Unity; la rotación Y positiva gira en sentido horario visto desde arriba.
    public static class CityCatalogScene
    {
        private const string Root = "Assets/City/Generated";

        // (id, posición, rotación Y, grupo, motivo)
        private static readonly (string id, Vector3 pos, float yaw, string group, string why)[] Layout =
        {
            // Pisos y cubiertas: dos módulos de 4 × 4 m (x de −2 a 6, z de −2 a 2).
            ("city-481", new Vector3(0, 0, 0), 0, "Casa/Estructura", "Piso del dormitorio"),
            ("city-481", new Vector3(4, 0, 0), 0, "Casa/Estructura", "Piso del comedor"),
            ("city-483", new Vector3(0, 3, 0), 0, "Casa/Estructura", "Cubierta del dormitorio"),
            ("city-483", new Vector3(4, 3, 0), 0, "Casa/Estructura", "Cubierta del comedor"),
            // Muros exteriores y tabique.
            ("city-485", new Vector3(0, 0, -2), 0, "Casa/Muros", "Muro sur del dormitorio, con ventana"),
            ("city-482", new Vector3(0, 0, 2), 0, "Casa/Muros", "Muro norte del dormitorio"),
            ("city-482", new Vector3(-2, 0, 0), 90, "Casa/Muros", "Muro oeste"),
            ("city-484", new Vector3(2, 0, 0), 90, "Casa/Muros", "Tabique con vano de puerta"),
            ("city-484", new Vector3(4, 0, -2), 0, "Casa/Muros", "Muro sur del comedor, entrada"),
            ("city-485", new Vector3(4, 0, 2), 0, "Casa/Muros", "Muro norte del comedor, con ventana"),
            ("city-482", new Vector3(6, 0, 0), 90, "Casa/Muros", "Muro este"),
            // Aberturas: las puertas abren hacia +Z local, o sea hacia adentro del comedor en ambos casos.
            ("city-017", new Vector3(0, 0.875f, -2), 0, "Casa/Aberturas", "Ventana del dormitorio (antepecho 0,875 m)"),
            ("city-017", new Vector3(4, 0.875f, 2), 0, "Casa/Aberturas", "Ventana del comedor"),
            ("city-001", new Vector3(4, 0, -2), 0, "Casa/Aberturas", "Puerta de entrada, abre hacia el comedor"),
            ("city-001", new Vector3(2, 0, 0), 90, "Casa/Aberturas", "Puerta interior, abre hacia el comedor"),
            // Dormitorio (interior útil x de −1,86 a 1,86).
            ("city-064", new Vector3(-0.77f, 0, 0.35f), 90, "Casa/Dormitorio", "Cama con cabecera contra el muro oeste"),
            ("city-066", new Vector3(1.07f, 0, 1.55f), 180, "Casa/Dormitorio", "Placard contra el muro norte, frente al ambiente"),
            ("city-067", new Vector3(-1.2f, 0, 1.58f), 180, "Casa/Dormitorio", "Cómoda contra el muro norte, junto a la cabecera"),
            ("city-029", new Vector3(1.15f, 0, -1.2f), -40, "Casa/Dormitorio", "Sillón en la esquina sureste, mirando a la cama"),
            // Comedor (interior útil x de 2,14 a 5,86).
            ("city-041", new Vector3(4.65f, 0, 0.6f), 0, "Casa/Comedor", "Mesa fuera del barrido de ambas puertas"),
            ("city-042", new Vector3(4.65f, 0, -0.07f), 0, "Casa/Comedor", "Silla al sur de la mesa"),
            ("city-042", new Vector3(4.65f, 0, 1.27f), 180, "Casa/Comedor", "Silla al norte de la mesa"),
            // Exterior.
            ("city-486", new Vector3(9, 0, 0), 0, "Exterior", "Escalera de prueba de circulación vertical"),
        };

        // Barrido de puertas (hoja de 0,90 m): zonas que deben quedar libres de muebles.
        private static readonly (string name, Bounds zone)[] DoorSwings =
        {
            ("Barrido de la puerta de entrada", new Bounds(new Vector3(4, 1, -1.5f), new Vector3(1.0f, 2, 1.0f))),
            ("Barrido de la puerta interior", new Bounds(new Vector3(2.5f, 1, 0), new Vector3(1.0f, 2, 1.0f))),
        };

        private static readonly (string room, Bounds inside)[] Rooms =
        {
            ("Dormitorio", new Bounds(new Vector3(0, 1.5f, 0), new Vector3(3.74f, 3, 3.74f))),
            ("Comedor", new Bounds(new Vector3(4, 1.5f, 0), new Vector3(3.74f, 3, 3.74f))),
        };

        private static bool Hdrp => GraphicsSettings.defaultRenderPipeline != null && GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD");

        [MenuItem("Ciudad/Crear escena piloto")]
        public static void Create()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.transform.rotation = Quaternion.Euler(40, -140, 0);
            sun.intensity = Hdrp ? 30000f : 1.4f;   // HDRP usa lux físicos
            sun.shadows = LightShadows.Soft;
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.45f, 0.48f, 0.52f);
            foreach (var item in Layout) Place(item.id, item.pos, item.yaw, item.group, item.why);
            // Luz de techo cálida por ambiente, a 2,7 m.
            foreach (var (name, x) in new[] { ("Plafón del dormitorio", 0f), ("Plafón del comedor", 4f) })
            {
                var lamp = new GameObject(name).AddComponent<Light>();
                lamp.type = LightType.Point;
                lamp.transform.position = new Vector3(x, 2.7f, 0);
                lamp.color = new Color(1f, 0.86f, 0.70f);
                lamp.range = 7f;
                lamp.intensity = Hdrp ? 120f : 2.5f;  // HDRP: candelas (~1500 lm); URP: escala relativa
                lamp.shadows = LightShadows.Soft;
                lamp.transform.SetParent(Group("Casa/Iluminación"), true);
            }
            string[] street = { "city-176", "city-177", "city-273", "city-297", "city-298", "city-474", "city-477" };
            for (int i = 0; i < street.Length; i++)
                Place(street[i], new Vector3((i - 3) * 4, 0, -8), 0, "Calle", "Mobiliario urbano frente a la casa");
            var ground = GameObject.CreatePrimitive(PrimitiveType.Cube);
            ground.name = "Suelo de prueba";
            ground.transform.position = new Vector3(0, -0.1f, -5);   // cara superior a 0 m, igual que el piso terminado
            ground.transform.localScale = new Vector3(40, 0.2f, 25);
            var player = new GameObject("Jugador FPS");
            player.transform.position = new Vector3(4, 1, -4.5f);    // frente a la puerta de entrada
            var character = player.AddComponent<CharacterController>();
            character.height = 1.8f;
            var camera = new GameObject("Camara").AddComponent<Camera>();
            camera.transform.SetParent(player.transform, false);
            camera.transform.localPosition = new Vector3(0, 0.65f, 0);
            camera.tag = "MainCamera";
            camera.gameObject.AddComponent<AudioListener>();
            player.AddComponent<CityPlayer>().view = camera;
            EditorSceneManager.SaveScene(scene, Root + "/EscenaPiloto.unity");
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(Root + "/EscenaPiloto.unity", true) };
            Check();
        }

        private static Transform Group(string path)
        {
            Transform parent = null;
            foreach (var part in path.Split('/'))
            {
                var found = parent == null ? GameObject.Find(part)?.transform : parent.Find(part);
                if (found == null)
                {
                    found = new GameObject(part).transform;
                    found.SetParent(parent, false);
                }
                parent = found;
            }
            return parent;
        }

        private static void Place(string id, Vector3 position, float yaw, string group, string why)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Prefabs/" + id + ".prefab");
            if (prefab == null) { Debug.LogWarning("Falta prefab " + id); return; }
            var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            instance.transform.SetPositionAndRotation(position, Quaternion.Euler(0, yaw, 0));
            instance.transform.SetParent(Group(group), true);
            instance.name = id + " · " + why;
        }

        private static Bounds WorldBounds(GameObject go)
        {
            var renderers = go.GetComponentsInChildren<MeshRenderer>().Where(r => r.gameObject.name.EndsWith("_LOD0")).ToArray();
            var b = renderers[0].bounds;
            foreach (var r in renderers) b.Encapsulate(r.bounds);
            return b;
        }

        private static bool Overlaps(Bounds a, Bounds b, float tolerance)
        {
            a.Expand(-2 * tolerance);
            return a.Intersects(b);
        }

        // Control de distribución: muebles que se superponen, atraviesan muros, salen de su ambiente o invaden el barrido de una puerta.
        [MenuItem("Ciudad/Controlar distribución")]
        public static void Check() => Check("distribucion");

        // Prueba negativa del control: pone la mesa sobre una silla y el sillón fuera de su ambiente, en el barrido de una puerta,
        // sin guardar la escena. El control debe informar problemas; si informa 0, el control está roto.
        [MenuItem("Ciudad/Probar control de distribución")]
        public static void CheckNegative()
        {
            EditorSceneManager.OpenScene(Root + "/EscenaPiloto.unity");
            var table = Object.FindObjectsByType<Transform>(FindObjectsSortMode.InstanceID).First(t => t.name.StartsWith("city-041"));
            table.position = new Vector3(4.65f, 0, -0.07f);   // encima de la silla sur: superposición
            var armchair = Object.FindObjectsByType<Transform>(FindObjectsSortMode.InstanceID).First(t => t.name.StartsWith("city-029"));
            armchair.position = new Vector3(2.5f, 0, 0);       // en el comedor y en el barrido de la puerta interior
            Check("distribucion-prueba-negativa");
            EditorSceneManager.OpenScene(Root + "/EscenaPiloto.unity");   // descarta el cambio
        }

        private static void Check(string label)
        {
            if (label == "distribucion" && SceneManager_ActivePath() != Root + "/EscenaPiloto.unity") EditorSceneManager.OpenScene(Root + "/EscenaPiloto.unity");
            var furniture = Object.FindObjectsByType<Transform>(FindObjectsSortMode.InstanceID)
                .Where(t => t.parent != null && (t.parent.name == "Dormitorio" || t.parent.name == "Comedor")).Select(t => t.gameObject).ToArray();
            var walls = Object.FindObjectsByType<Transform>(FindObjectsSortMode.InstanceID)
                .Where(t => t.parent != null && t.parent.name == "Muros").Select(t => t.gameObject).ToArray();
            var problems = new List<string>();
            var report = new StringBuilder("{\"muebles\":[");
            for (int i = 0; i < furniture.Length; i++)
            {
                var b = WorldBounds(furniture[i]);
                string room = furniture[i].transform.parent.name;
                var inside = Rooms.First(r => r.room == room).inside;
                if (!inside.Contains(b.min + Vector3.one * 0.005f) || !inside.Contains(b.max - Vector3.one * 0.005f))
                    problems.Add($"{furniture[i].name} sale del {room}");
                for (int j = i + 1; j < furniture.Length; j++)
                    if (Overlaps(b, WorldBounds(furniture[j]), 0.01f)) problems.Add($"{furniture[i].name} se superpone con {furniture[j].name}");
                foreach (var w in walls)
                    foreach (var r in w.GetComponentsInChildren<MeshRenderer>().Where(r => r.gameObject.name.EndsWith("_LOD0") && r.gameObject.name.StartsWith("Paño")))
                        if (Overlaps(b, r.bounds, 0.01f)) problems.Add($"{furniture[i].name} atraviesa {w.name}");
                foreach (var (name, zone) in DoorSwings)
                    if (Overlaps(b, zone, 0.0f)) problems.Add($"{furniture[i].name} invade {name}");
                report.Append(i == 0 ? "" : ",").Append("{\"nombre\":\"").Append(furniture[i].name)
                      .Append("\",\"min\":[").Append(F(b.min.x)).Append(",").Append(F(b.min.y)).Append(",").Append(F(b.min.z))
                      .Append("],\"max\":[").Append(F(b.max.x)).Append(",").Append(F(b.max.y)).Append(",").Append(F(b.max.z)).Append("]}");
            }
            report.Append("],\"problemas\":[").Append(string.Join(",", problems.Select(p => "\"" + p + "\""))).Append("]}");
            string pipeline = Hdrp ? "HDRP" : "URP";
            string outDir = Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Catalogo/registro/evidencias/" +
                                             (System.Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "paso-12-escena")));
            Directory.CreateDirectory(outDir);
            File.WriteAllText(Path.Combine(outDir, label + "-" + pipeline + ".json"), report.ToString());
            Debug.Log($"Ciudad: {label} {pipeline}: {furniture.Length} muebles, {problems.Count} problemas. " + string.Join(" | ", problems));
        }

        private static string SceneManager_ActivePath() => UnityEngine.SceneManagement.SceneManager.GetActiveScene().path;
        private static string F(float v) => v.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture);
    }
}
