using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using Unity.Profiling;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Profiling;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    // Recorrido reproducible en Play Mode. Iniciar por CLI sin -quit.
    public static class CityVegetationVerification
    {
        private const string Root = "Assets/City/Generated";
        private const string Key = "CityCatalog.VegetationVerification";
        private const int Width = 1920, Height = 1080, Warmup = 150, Samples = 90;
        private static readonly float[] RelativeHeights = { .66f, .28f, .085f };
        private static readonly FrameTiming[] Timing = new FrameTiming[1];
        private static readonly List<string> Metrics = new();
        private static CharacterController player;
        private static Camera view;
        private static RenderTexture target;
        private static ProfilerRecorder draws, triangles, main, gpuFrame;
        private static CustomSampler cameraSample;
        private static Recorder cameraGpu;
        private static int frame, lastFrame;
        private static bool Hdrp => GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD");
        private static string Pipeline => Hdrp ? "HDRP" : "URP";
        private static string Evidence => Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Catalogo/registro/evidencias",
            Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "vegetacion-571-594", "recorrido-" + Pipeline));

        public static void Profile()
        {
            EditorSceneManager.OpenScene(Root + "/RecorridoVegetacion.unity");
            EnterPlay(profileOnly: true);
        }

        public static void Run()
        {
            string previous = Environment.GetEnvironmentVariable("CITY_ASSET_IDS");
            try
            {
                if (string.IsNullOrWhiteSpace(previous))
                    Environment.SetEnvironmentVariable("CITY_ASSET_IDS",
                        string.Join(",", Enumerable.Range(571, 24).Select(number => $"city-{number}")));
                CityCatalogTools.ImportPrefabs();
            }
            finally { Environment.SetEnvironmentVariable("CITY_ASSET_IDS", previous); }
            var catalog = JsonUtility.FromJson<Catalog>(File.ReadAllText(Root + "/manifest.json"));
            var selected = (Environment.GetEnvironmentVariable("CITY_ASSET_IDS") ?? "")
                .Split(',').Select(id => id.Trim()).Where(id => id.Length > 0).ToHashSet();
            var assets = catalog.assets.Where(entry => CityCatalogPhysics.IsVegetation(entry) &&
                (selected.Count == 0 || selected.Contains(entry.id))).OrderBy(entry => entry.id).ToArray();
            Require(assets.Length > 0, "faltan los prefabs solicitados");
            var ids = assets.Select(entry => entry.id).ToHashSet();
            CityCatalogValidation.ValidateSelection(ids);
            CityCatalogValidation.ValidatePhysicsSelection(ids);

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.intensity = Hdrp ? 30000 : 1.45f;
            sun.shadows = LightShadows.Soft;
            sun.transform.rotation = Quaternion.Euler(36, 151, 0);
            var fill = new GameObject("Relleno frontal").AddComponent<Light>();
            fill.type = LightType.Directional;
            fill.intensity = Hdrp ? 7200 : .48f;
            fill.transform.rotation = Quaternion.Euler(42, -24, 0);
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(.43f, .46f, .49f);
            CityCatalogShowroom.Sky("VegetacionCielo");
            var ground = GameObject.CreatePrimitive(PrimitiveType.Cube);
            ground.name = "Suelo del recorrido";
            ground.transform.position = new Vector3(200, -.15f, 0);
            ground.transform.localScale = new Vector3(550, .3f, 330);
            ground.GetComponent<MeshRenderer>().sharedMaterial = NeutralGround();

            var subjects = new GameObject("Ejemplares").transform;
            var repetition = new GameObject("Manzana").transform;
            for (int i = 0; i < assets.Length; i++)
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/{assets[i].id}.prefab");
                Require(prefab != null, "falta prefab " + assets[i].id);
                float elevation = assets[i].id == "city-576" ? 1.05f : 0;
                Place(prefab, subjects, new Vector3(i * 17f, elevation, 28));
                for (int copy = 0; copy < 4; copy++)
                {
                    bool indoor = assets[i].category == "Casa";
                    float x = 3.6f * (i % 8) + 32 * (copy % 2);
                    float z = (indoor ? -10 : -22) - 8 * (i / 8) - 4.2f * (copy / 2);
                    Place(prefab, repetition, new Vector3(x, elevation, z));
                }
            }
            for (int i = 0; i < 18; i++) PlaceContext("city-321", repetition, new Vector3(i * 4f, .14f, -3.5f));
            PlaceContext("city-241", repetition, new Vector3(12, 0, -58));
            PlaceContext("city-244", repetition, new Vector3(48, 0, -58));
            repetition.gameObject.SetActive(false);
            var actor = new GameObject("Jugador FPS");
            var character = actor.AddComponent<CharacterController>();
            character.height = 1.8f;
            character.radius = .29f;
            character.stepOffset = 0;
            var camera = new GameObject("Vista FPS").AddComponent<Camera>();
            camera.transform.SetParent(actor.transform, false);
            camera.transform.localPosition = new Vector3(0, .75f, 0);
            camera.fieldOfView = 53;
            camera.nearClipPlane = .025f;
            camera.farClipPlane = 1200;
            actor.AddComponent<CityPlayer>().view = camera;
            Directory.CreateDirectory(Evidence);
            string sceneName = assets.Length == 24 ? "RecorridoVegetacion" : "RecorridoVegetacionSeleccion";
            EditorSceneManager.SaveScene(scene, $"{Root}/{sceneName}.unity");
            EnterPlay(profileOnly: false);
        }

        private static void EnterPlay(bool profileOnly)
        {
            SessionState.SetBool(Key + ".profile", profileOnly);
            SessionState.SetBool(Key + ".timing", PlayerSettings.enableFrameTimingStats);
            PlayerSettings.enableFrameTimingStats = true;
            SessionState.SetBool(Key, true);
            EditorApplication.EnterPlaymode();
        }

        private static void Place(GameObject prefab, Transform parent, Vector3 position)
        {
            var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent);
            instance.transform.position = position;
        }

        private static void PlaceContext(string id, Transform parent, Vector3 position)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/{id}.prefab");
            if (prefab != null) Place(prefab, parent, position);
        }

        private static Material NeutralGround()
        {
            const string path = Root + "/VegetacionSuelo.mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material != null) return material;
            material = new Material(Shader.Find(Hdrp ? "HDRP/Lit" : "Universal Render Pipeline/Lit"));
            material.SetColor("_BaseColor", new Color(.23f, .24f, .22f));
            material.SetFloat("_Smoothness", .18f);
            AssetDatabase.CreateAsset(material, path);
            return material;
        }

        [InitializeOnLoadMethod]
        private static void Listen()
        {
            EditorApplication.playModeStateChanged += state =>
            {
                if (state != PlayModeStateChange.EnteredPlayMode || !SessionState.GetBool(Key, false)) return;
                EditorApplication.delayCall += Start;
            };
        }

        private static void Start()
        {
            try
            {
                var actor = Object.FindAnyObjectByType<CityPlayer>();
                view = actor.view;
                player = actor.GetComponent<CharacterController>();
                actor.enabled = false;
                target = new RenderTexture(Width, Height, 24);
                view.targetTexture = target;
                var subjects = GameObject.Find("Ejemplares");
                Directory.CreateDirectory(Evidence);
                if (!SessionState.GetBool(Key + ".profile", false))
                {
                    var items = subjects.transform.Cast<Transform>().Select(item => item.gameObject).ToArray();
                    var results = new List<string> { "id;choque;desvio;lod;recorte" };
                    foreach (var item in items) item.SetActive(false);
                    foreach (var item in items)
                    {
                        item.SetActive(true);
                        Verify(item, results);
                        item.SetActive(false);
                    }
                    File.WriteAllLines(Path.Combine(Evidence, "recorrido.csv"), results);
                }
                subjects.SetActive(false);
                var block = Object.FindObjectsByType<Transform>(FindObjectsInactive.Include)
                    .Single(item => item.name == "Manzana");
                block.gameObject.SetActive(true);
                QualitySettings.vSyncCount = 0;
                Application.targetFrameRate = -1;
                draws = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count");
                triangles = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count");
                main = ProfilerRecorder.StartNew(ProfilerCategory.Internal, "Main Thread");
                gpuFrame = ProfilerRecorder.StartNew(ProfilerCategory.Render, "GPU Frame Time");
                cameraSample = CustomSampler.Create("Vegetación.Render", collectGpuData: true);
                cameraGpu = cameraSample.GetRecorder();
                cameraGpu.enabled = SystemInfo.supportsGpuRecorder;
                view.enabled = false;
                Metrics.Clear();
                Metrics.Add("fotograma;cpu_frame_ms;cpu_main_ms;gpu_ms;gpu_camara_ms;triangulos;draw_calls");
                frame = 0;
                lastFrame = -1;
                EditorApplication.update += Measure;
            }
            catch (Exception error) { Finish(error); }
        }

        private static void Verify(GameObject item, List<string> results)
        {
            string id = item.name.Split(' ')[0];
            var lod = item.GetComponent<LODGroup>();
            var levels = lod.GetLODs();
            Require(levels.Length == 3 && levels.All(level => level.renderers.Length > 0) &&
                Mathf.Approximately(levels[0].screenRelativeTransitionHeight, .45f) &&
                Mathf.Approximately(levels[1].screenRelativeTransitionHeight, .15f) &&
                Mathf.Approximately(levels[2].screenRelativeTransitionHeight, .02f), "LOD incorrectos " + id);
            var colliders = item.GetComponentsInChildren<Collider>();
            var body = item.GetComponent<Rigidbody>();
            float mass = CityCatalogPhysics.MassKg(new Entry { id = id });
            Require(colliders.Length == 1 && (mass == 0f ? body == null :
                body != null && !body.isKinematic && Mathf.Approximately(body.mass, mass)), "colisión incorrecta " + id);
            // Aislar el ensayo de forma del collider del ensayo de empuje.
            if (body != null) body.isKinematic = true;
            var bounds = colliders[0].bounds;
            Walk(bounds.center.x, bounds.min.z - 1);
            Require(player.transform.position.z < bounds.center.z, "la cápsula atraviesa " + id);
            Walk(bounds.max.x + player.radius + .28f, bounds.min.z - 1);
            Require(player.transform.position.z > bounds.max.z, "el follaje impide pasar junto a " + id);
            var materials = levels[0].renderers.SelectMany(renderer => renderer.sharedMaterials);
            Require(materials.Any(material => material != null && material.name.StartsWith("follaje_", StringComparison.Ordinal) &&
                material.GetFloat(Hdrp ? "_AlphaCutoffEnable" : "_AlphaClip") > .5f &&
                material.GetFloat(Hdrp ? "_DoubleSidedEnable" : "_Cull") == (Hdrp ? 1 : 0)), "recorte o doble cara " + id);

            var center = lod.transform.TransformPoint(lod.localReferencePoint);
            var radius = lod.size / (2 * Mathf.Tan(53 * .5f * Mathf.Deg2Rad));
            var angle = new Vector3(-.30f, 0, -.954f);
            for (int i = 0; i < RelativeHeights.Length; i++)
            {
                float distance = Mathf.Max(radius / RelativeHeights[i], Mathf.Abs(1.65f - center.y) + .42f);
                float vertical = 1.65f - center.y;
                var eye = center + angle * Mathf.Sqrt(distance * distance - vertical * vertical);
                eye.y = 1.65f;
                view.fieldOfView = 2 * Mathf.Atan(lod.size / (2 * RelativeHeights[i] * distance)) * Mathf.Rad2Deg;
                view.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(center - eye));
                Capture($"{id}-LOD{i}");
            }
            results.Add($"{id};ok;ok;0.45/0.15/0.02;ok");
        }

        private static void Walk(float x, float z)
        {
            player.enabled = false;
            player.transform.position = new Vector3(x, .94f, z);
            player.enabled = true;
            Physics.SyncTransforms();
            for (int i = 0; i < 92; i++) player.Move(new Vector3(0, -.025f, .052f));
        }

        private static void Measure()
        {
            if (Time.frameCount == lastFrame) { EditorApplication.QueuePlayerLoopUpdate(); return; }
            lastFrame = Time.frameCount;
            try
            {
                if (frame >= Warmup)
                {
                    bool hasTiming = FrameTimingManager.GetLatestTimings(1, Timing) > 0;
                    string cpu = hasTiming ? Stat(Timing[0].cpuFrameTime) : "";
                    string gpu = hasTiming ? Stat(Timing[0].gpuFrameTime) : "";
                    if (gpu.Length == 0 && gpuFrame.Valid) gpu = Stat(gpuFrame.LastValue * .000001);
                    string cameraGpuMs = cameraGpu.isValid ? Stat(cameraGpu.gpuElapsedNanoseconds * .000001) : "";
                    Metrics.Add($"{frame - Warmup};{cpu};{(main.Valid ? Stat(main.LastValue * .000001) : "")};{gpu};{cameraGpuMs};" +
                        $"{(triangles.Valid ? triangles.LastValue.ToString() : "")};{(draws.Valid ? draws.LastValue.ToString() : "")}");
                }
                if (++frame >= Warmup + Samples)
                {
                    File.WriteAllLines(Path.Combine(Evidence, "rendimiento.csv"), Metrics);
                    File.WriteAllText(Path.Combine(Evidence, "equipo.txt"),
                        $"{Application.unityVersion} {Pipeline}\n{SystemInfo.processorType}\n{SystemInfo.graphicsDeviceName} / " +
                        $"{SystemInfo.graphicsDeviceType}\n{Width}x{Height}\nEditor Play Mode; cuatro copias por especie\n" +
                        $"GPU Recorder: {SystemInfo.supportsGpuRecorder}\n");
                    Capture("manzana");
                    Finish(null);
                    return;
                }
                var eye = new Vector3(13 + Mathf.Max(frame - Warmup, 0) * .31f, 1.65f, -1.7f);
                view.fieldOfView = 53;
                view.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(new Vector3(.40f, .13f, -1)));
                FrameTimingManager.CaptureFrameTimings();
                cameraSample.Begin();
                try { view.Render(); }
                finally { cameraSample.End(); }
                EditorApplication.QueuePlayerLoopUpdate();
            }
            catch (Exception error) { Finish(error); }
        }

        private static string Stat(double value) => value > 0 ? value.ToString("0.000", CultureInfo.InvariantCulture) : "";

        private static void Capture(string file)
        {
            var previous = RenderTexture.active;
            var image = new Texture2D(Width, Height, TextureFormat.RGB24, false);
            try
            {
                for (int i = 0; i < 3; i++) view.Render();
                RenderTexture.active = target;
                image.ReadPixels(new Rect(0, 0, Width, Height), 0, 0);
                image.Apply();
                File.WriteAllBytes(Path.Combine(Evidence, file + ".png"), image.EncodeToPNG());
            }
            finally
            {
                RenderTexture.active = previous;
                Object.DestroyImmediate(image);
            }
        }

        private static void Finish(Exception error)
        {
            SessionState.EraseBool(Key);
            SessionState.EraseBool(Key + ".profile");
            PlayerSettings.enableFrameTimingStats = SessionState.GetBool(Key + ".timing", false);
            SessionState.EraseBool(Key + ".timing");
            EditorApplication.update -= Measure;
            draws.Dispose();
            triangles.Dispose();
            main.Dispose();
            gpuFrame.Dispose();
            if (cameraGpu != null) cameraGpu.enabled = false;
            if (view != null) view.targetTexture = null;
            if (target != null) Object.DestroyImmediate(target);
            if (error != null) Debug.LogException(error);
            if (Application.isBatchMode) EditorApplication.Exit(error == null ? 0 : 1);
            else EditorApplication.ExitPlaymode();
        }

        private static void Require(bool condition, string message)
        {
            if (!condition) throw new InvalidDataException("Vegetación · " + message);
        }
    }
}
