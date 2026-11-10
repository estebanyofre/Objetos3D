using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace CityCatalog.Editor
{
    // Sala de exhibición (paso 15): todos los prefabs exportados, por categoría, a escala real,
    // con cartel (ID, nombre y medidas) y un maniquí de 1,80 m al comienzo de cada fila.
    public static class CityCatalogShowroom
    {
        private const string Root = "Assets/City/Generated";
        private const string ScenePath = Root + "/SalaExhibicion.unity";
        private const float Gap = 1.2f;        // separación libre entre objetos, en metros
        private const float RowGap = 4f;       // pasillo entre filas
        private static bool Hdrp => GraphicsSettings.defaultRenderPipeline != null && GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD");
        private static string CatalogDir => Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Catalogo"));

        [MenuItem("Ciudad/Crear sala de exhibición")]
        public static void Create()
        {
            var catalog = JsonUtility.FromJson<Catalog>(File.ReadAllText(Path.Combine(CatalogDir, "manifest.json")));
            var entries = catalog.assets.Where(e => AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Prefabs/" + e.id + ".prefab") != null).ToList();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.transform.rotation = Quaternion.Euler(45, -150, 0);
            sun.intensity = Hdrp ? 30000f : 1.4f;
            sun.shadows = LightShadows.Soft;
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.45f, 0.48f, 0.52f);
            Sky();
            var labelMaterialCache = new Dictionary<string, Material>();
            float z = 0, maxX = 0;
            var layout = new List<string>();
            foreach (var group in entries.GroupBy(e => e.category))
            {
                var row = new GameObject("Fila " + group.Key).transform;
                float x = 0, depth = 1f;
                // Maniquí de referencia de 1,80 m (prompt.md: medidas comprobadas junto a un maniquí).
                var dummy = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                dummy.name = "Maniquí 1,80 m";
                dummy.transform.SetParent(row, false);
                dummy.transform.localScale = new Vector3(0.45f, 0.9f, 0.3f);
                dummy.transform.localPosition = new Vector3(0, 0.9f, 0);
                x = 0.5f + Gap;
                foreach (var entry in group)
                {
                    var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Prefabs/" + entry.id + ".prefab");
                    var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
                    instance.transform.SetParent(row, false);
                    var b = Bounds(instance);
                    // Se apoya en el piso y se alinea su borde izquierdo con x.
                    instance.transform.localPosition = new Vector3(x - b.min.x, -b.min.y, -b.center.z);
                    depth = Mathf.Max(depth, b.size.z);
                    Label(entry, row, new Vector3(x + Mathf.Min(b.size.x, 2.4f) / 2, 0.01f, b.size.z / 2 + 0.55f), labelMaterialCache);
                    layout.Add($"{entry.id};{group.Key};{F(x)};{F(z)};{F(b.size.x)};{F(b.size.y)};{F(b.size.z)}");
                    x += Mathf.Max(b.size.x, 1.2f) + Gap;
                }
                row.position = new Vector3(0, 0, z);
                maxX = Mathf.Max(maxX, x);
                z -= depth + RowGap;
            }
            var floor = GameObject.CreatePrimitive(PrimitiveType.Cube);
            floor.name = "Piso de la sala";
            floor.transform.localScale = new Vector3(maxX + 10, 0.2f, -z + 10);
            floor.transform.position = new Vector3(maxX / 2, -0.1f, z / 2);
            var player = new GameObject("Jugador FPS");
            player.transform.position = new Vector3(-2, 1, 3);
            var character = player.AddComponent<CharacterController>();
            character.height = 1.8f;
            var camera = new GameObject("Camara").AddComponent<Camera>();
            camera.transform.SetParent(player.transform, false);
            camera.transform.localPosition = new Vector3(0, 0.65f, 0);
            camera.tag = "MainCamera";
            camera.gameObject.AddComponent<AudioListener>();
            player.AddComponent<CityPlayer>().view = camera;
            EditorSceneManager.SaveScene(scene, ScenePath);
            var scenes = EditorBuildSettings.scenes.Where(s => s.path != ScenePath).ToList();
            scenes.Add(new EditorBuildSettingsScene(ScenePath, true));
            EditorBuildSettings.scenes = scenes.ToArray();
            string outDir = EvidenceDir();
            Directory.CreateDirectory(outDir);
            File.WriteAllLines(Path.Combine(outDir, $"sala-{Pipeline}.csv"), new[] { "id;categoria;x;z;ancho;alto;prof" }.Concat(layout));
            Debug.Log($"Ciudad: sala de exhibición con {entries.Count} assets en {ScenePath}");
        }

        private static string Pipeline => Hdrp ? "HDRP" : "URP";
        private static string F(float v) => v.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture);
        private static string EvidenceDir() => Path.Combine(CatalogDir, "registro/evidencias/" + (System.Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "paso-15-polyhaven"));

        private static Bounds Bounds(GameObject go)
        {
            var renderers = go.GetComponentsInChildren<Renderer>().Where(r => !r.gameObject.name.EndsWith("_LOD1") && !r.gameObject.name.EndsWith("_LOD2")).ToArray();
            if (renderers.Length == 0) return new Bounds(go.transform.position, Vector3.one);
            var b = renderers[0].bounds;
            foreach (var r in renderers) b.Encapsulate(r.bounds);
            return b;
        }

        // Cielo de la sala (paso 20): sin cielo, los metales pulidos (inoxidable, cromo) reflejan negro en HDRP.
        // Se arma por reflexión para que el mismo código compile en URP, donde no existen estos tipos.
        internal static void Sky(string profileName = "SalaCielo")
        {
            if (!Hdrp) return;
            const string asm = ", Unity.RenderPipelines.HighDefinition.Runtime";
            var visualType = System.Type.GetType("UnityEngine.Rendering.HighDefinition.VisualEnvironment" + asm);
            var gradientType = System.Type.GetType("UnityEngine.Rendering.HighDefinition.GradientSky" + asm);
            if (visualType == null || gradientType == null) { Debug.LogWarning("Ciudad: no se encontraron los tipos de cielo de HDRP."); return; }
            string path = Root + "/" + profileName + ".asset";
            AssetDatabase.DeleteAsset(path);
            var profile = ScriptableObject.CreateInstance<VolumeProfile>();
            AssetDatabase.CreateAsset(profile, path);
            var visual = profile.Add(visualType, true);
            var skyType = (VolumeParameter<int>)visualType.GetField("skyType").GetValue(visual);
            skyType.overrideState = true;
            skyType.value = 3;   // SkyType.Gradient
            var gradient = profile.Add(gradientType, true);
            void SetColor(string field, Color c) { var p = (VolumeParameter<Color>)gradientType.GetField(field).GetValue(gradient); p.overrideState = true; p.value = c; }
            SetColor("top", new Color(0.35f, 0.55f, 0.85f));
            SetColor("middle", new Color(0.80f, 0.84f, 0.88f));
            SetColor("bottom", new Color(0.45f, 0.43f, 0.40f));
            var exposure = (VolumeParameter<float>)gradientType.GetField("exposure").GetValue(gradient);
            exposure.overrideState = true;
            exposure.value = 13f;   // EV acorde a un sol de 30.000 lux
            foreach (var component in profile.components) AssetDatabase.AddObjectToAsset(component, profile);
            EditorUtility.SetDirty(profile);
            AssetDatabase.SaveAssets();
            var volume = new GameObject("Cielo de la sala").AddComponent<Volume>();
            volume.isGlobal = true;
            volume.priority = 10;
            volume.sharedProfile = profile;
        }

        // Cartel horizontal en el piso, delante del objeto: textura de Catalogo/labels/<id>.png (tools/labels.py).
        private static void Label(Entry entry, Transform parent, Vector3 position, Dictionary<string, Material> cache)
        {
            string source = Path.Combine(CatalogDir, "labels", entry.id + ".png");
            if (!File.Exists(source)) return;
            string target = Root + "/Labels/" + entry.id + ".png";
            Directory.CreateDirectory(Root + "/Labels");
            File.Copy(source, target, true);
            AssetDatabase.ImportAsset(target);
            var texture = AssetDatabase.LoadAssetAtPath<Texture2D>(target);
            string matPath = Root + "/Labels/" + entry.id + ".mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(matPath);
            if (material == null)
            {
                material = new Material(Shader.Find(Hdrp ? "HDRP/Unlit" : "Universal Render Pipeline/Unlit"));
                AssetDatabase.CreateAsset(material, matPath);
            }
            if (Hdrp) { material.SetTexture("_UnlitColorMap", texture); material.SetColor("_UnlitColor", Color.white); }
            else { material.SetTexture("_BaseMap", texture); material.SetColor("_BaseColor", Color.white); }
            EditorUtility.SetDirty(material);
            var quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Object.DestroyImmediate(quad.GetComponent<Collider>());
            quad.name = "Cartel " + entry.id;
            quad.transform.SetParent(parent, false);
            quad.transform.localPosition = position;
            quad.transform.localRotation = Quaternion.Euler(60, 180, 0);   // mira a +Z (frente de los muebles), inclinado hacia el pasillo
            quad.transform.localScale = new Vector3(1.6f, 0.4f, 1);
            quad.transform.localPosition += new Vector3(0, 0.18f, 0);
            quad.GetComponent<MeshRenderer>().sharedMaterial = material;
        }

        // Capturas en motor: una vista 3/4 por asset (evidencia de revisión en URP y HDRP).
        [MenuItem("Ciudad/Capturar sala de exhibición")]
        public static void Capture()
        {
            EditorSceneManager.OpenScene(ScenePath);
            string outDir = Path.Combine(EvidenceDir(), "sala-" + Pipeline);
            Directory.CreateDirectory(outDir);
            var only = (System.Environment.GetEnvironmentVariable("CITY_ASSET_IDS") ?? "").Split(',').Select(s => s.Trim()).Where(s => s.Length > 0).ToHashSet();
            var go = new GameObject("Cámara de evidencia");
            var cam = go.AddComponent<Camera>();
            cam.fieldOfView = 40;
            cam.nearClipPlane = 0.02f;
            cam.farClipPlane = 500;
            var rt = new RenderTexture(1024, 768, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4 };
            cam.targetTexture = rt;
            int count = 0;
            // Los carteles quedan delante de cada objeto: se ocultan para que no tapen las capturas de piezas chicas.
            var labels = Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Where(r => r.gameObject.name.StartsWith("Cartel ")).ToArray();
            foreach (var r in labels) r.enabled = false;
            foreach (var row in Object.FindObjectsByType<Transform>(FindObjectsSortMode.None).Where(t => t.parent == null && t.name.StartsWith("Fila ")))
            {
                foreach (Transform child in row)
                {
                    if (!child.name.StartsWith("city-")) continue;
                    string id = child.name.Split(' ')[0];
                    if (only.Count > 0 && !only.Contains(id)) continue;
                    var b = Bounds(child.gameObject);
                    float radius = Mathf.Max(b.extents.magnitude, 0.2f);
                    float distance = radius / Mathf.Sin(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * 1.05f;
                    var dir = new Vector3(-0.55f, 0.45f, 1f).normalized;   // frente del objeto: +Z de Unity (paso 12)
                    go.transform.position = b.center + dir * distance;
                    go.transform.LookAt(b.center);
                    for (int i = 0; i < 6; i++) cam.Render();
                    RenderTexture.active = rt;
                    var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
                    tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
                    tex.Apply();
                    File.WriteAllBytes(Path.Combine(outDir, id + ".png"), tex.EncodeToPNG());
                    Object.DestroyImmediate(tex);
                    count++;
                }
            }
            RenderTexture.active = null;
            cam.targetTexture = null;
            Object.DestroyImmediate(rt);
            Object.DestroyImmediate(go);
            Debug.Log($"Ciudad: {count} capturas de la sala ({Pipeline}) en {outDir}");
        }

        // Ejecución por CLI sin reimportar: rearmar la sala y capturar.
        public static void ShowroomOnly()
        {
            Create();
            Capture();
        }

        // Ejecución por CLI: importar el catálogo, validar, crear la sala y capturar.
        public static void ImportAndShowroom()
        {
            CityCatalogTools.ImportCatalog();
            CityCatalogValidation.Validate();
            Create();
            Capture();
        }
    }
}
