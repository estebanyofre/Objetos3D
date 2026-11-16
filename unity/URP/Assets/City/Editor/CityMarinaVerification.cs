using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Unity.Profiling;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    public static class CityMarinaVerification
    {
        private const string Root = "Assets/City/Generated";
        private const string Session = "City.Marina.Verification";
        private static bool Hdrp => GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD");
        private static string Pipeline => Hdrp ? "HDRP" : "URP";
        private static string Evidence => Path.GetFullPath(Path.Combine(Application.dataPath,
            "../../../Catalogo/registro/evidencias",
            Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "nautica-655-670", "recorrido-" + Pipeline));

        private static CharacterController player;
        private static Camera camera;
        private static CityInteraction[] hatches;
        private static Quaternion[] closedRotations;
        private static Transform[] movingHatches;
        private static Vector3 hatchObstruction;
        private static ProfilerRecorder cpu, gpuFrame;
        private static UnityEngine.Profiling.Recorder cameraGpu;
        private static UnityEngine.Profiling.CustomSampler cameraSample;
        private static readonly FrameTiming[] Timing = new FrameTiming[1];
        private static readonly List<string> Frames = new();
        private static double started, phaseStarted;
        private static int phase, lastFrame;

        public static void Run()
        {
            var ids = Enumerable.Range(655, 16).Select(number => $"city-{number}").ToHashSet();
            Environment.SetEnvironmentVariable("CITY_ASSET_IDS", string.Join(",", ids));
            CityCatalogTools.ImportPrefabs();
            CityCatalogValidation.ValidateSelection(ids);
            CityCatalogValidation.ValidatePhysicsSelection(ids);
            CreateMarina();
            Directory.CreateDirectory(Evidence);
            SessionState.SetBool(Session + ".timing", PlayerSettings.enableFrameTimingStats);
            PlayerSettings.enableFrameTimingStats = true;
            SessionState.SetBool(Session, true);
            EditorApplication.EnterPlaymode();
        }

        [MenuItem("Ciudad/Crear escena de marina")]
        public static void CreateMarina()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Surface("Agua de referencia", new Vector3(0, -.03f, -14), new Vector3(80, .06f, 50),
                new Color(.045f, .17f, .20f), .79f, false);
            Surface("Paseo de tierra", new Vector3(0, .54f, 4.99f), new Vector3(36, .60f, 9.96f),
                new Color(.35f, .36f, .32f), .25f, true);
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.intensity = Hdrp ? 30000 : 1.4f;
            sun.shadows = LightShadows.Soft;
            sun.transform.rotation = Quaternion.Euler(42, 155, 0);
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(.38f, .41f, .45f);
            CityCatalogShowroom.Sky("MarinaCielo");

            for (int i = -3; i <= 2; i++) Place(666, i * 4f, 0, 0);
            Place(667, 12, 0, 0);
            Place(668, -16, 0, 0);
            Place(662, 0, .63f, -3, 90, 3.3f);
            Place(661, -4.975f, 0, -7.28f);
            Place(661, 4.975f, 0, -7.28f);
            Place(663, 6.4f, 0, -9.31f);
            Place(655, 6.4f, 0, -9.31f);
            Place(656, 7.1f, 0, -11.02f);
            Place(657, -1.75f, 0, -9.7f);
            Place(658, -5.65f, 0, -4.56f);
            Place(659, -5.4f, 0, -15.6f);
            Place(660, 5.4f, 0, -15.6f);
            foreach (float x in new[] {-8.2f, -3.2f, 3.2f, 8.2f})
                Place(664, x, .503f, -8.21f);
            Place(665, -5.4f, -.12f, -5.73f);
            Place(669, 6.12f, .503f, -7.25f, 18);
            Place(670, 6.46f, .503f, -7.71f, -8);

            var actor = new GameObject("Jugador de marina");
            actor.transform.SetPositionAndRotation(new Vector3(0, 1.76f, 1.65f), Quaternion.Euler(0, 180, 0));
            var capsule = actor.AddComponent<CharacterController>();
            capsule.height = 1.8f;
            capsule.radius = .28f;
            capsule.stepOffset = .21f;
            var view = new GameObject("Vista de marina").AddComponent<Camera>();
            view.transform.SetParent(actor.transform, false);
            view.transform.localPosition = Vector3.up * .74f;
            view.tag = "MainCamera";
            view.nearClipPlane = .025f;
            view.fieldOfView = 62f;
            actor.AddComponent<CityPlayer>().view = view;
            Require(EditorSceneManager.SaveScene(scene, Root + "/Marina.unity"), "guardar escena");
            AssetDatabase.SaveAssets();
        }

        private static void Place(int number, float x, float y, float z, float yaw = 0f, float slope = 0f)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/city-{number}.prefab");
            Require(prefab != null, "falta prefab city-" + number);
            var item = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            item.transform.SetPositionAndRotation(new Vector3(x, y, z),
                Quaternion.Euler(0, yaw, 0) * Quaternion.Euler(0, 0, slope));
        }

        private static void Surface(string name, Vector3 position, Vector3 size, Color color, float smoothness, bool solid)
        {
            var surface = GameObject.CreatePrimitive(PrimitiveType.Cube);
            surface.name = name;
            surface.transform.position = position;
            surface.transform.localScale = size;
            string path = $"{Root}/Materials/{name}.mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material == null)
            {
                material = new Material(Shader.Find(Hdrp ? "HDRP/Lit" : "Universal Render Pipeline/Lit"));
                AssetDatabase.CreateAsset(material, path);
            }
            material.SetColor("_BaseColor", color);
            material.SetFloat("_Smoothness", smoothness);
            EditorUtility.SetDirty(material);
            surface.GetComponent<Renderer>().sharedMaterial = material;
            if (!solid) Object.DestroyImmediate(surface.GetComponent<Collider>());
        }

        [InitializeOnLoadMethod]
        private static void Listen()
        {
            EditorApplication.playModeStateChanged += state =>
            {
                if (state == PlayModeStateChange.EnteredPlayMode && SessionState.GetBool(Session, false))
                    EditorApplication.delayCall += Begin;
            };
        }

        private static void Begin()
        {
            try
            {
                player = Object.FindAnyObjectByType<CityPlayer>().GetComponent<CharacterController>();
                player.GetComponent<CityPlayer>().enabled = false;
                camera = player.GetComponentInChildren<Camera>();
                CheckPrefabs();
                CheckWalk();
                CheckBoarding();
                Capture("marina-general", new Vector3(11, 5.5f, -14), new Vector3(0, .45f, -6.5f));
                Capture("cubierta-y-embarcaciones", new Vector3(1, 2.13f, -7.1f), new Vector3(-3, .35f, -9.6f));
                hatches = Object.FindObjectsByType<CityInteraction>();
                Require(hatches.Length == 2, "tambucho y escotilla");
                movingHatches = hatches.Select(item => item.GetComponentsInChildren<Transform>()
                    .First(child => child.name == "BisagraEscotilla")).ToArray();
                closedRotations = movingHatches.Select(item => item.localRotation).ToArray();
                var hatchCover = movingHatches[0].GetComponentsInChildren<Collider>()
                    .First(collider => collider.name.StartsWith("Tapa móvil", StringComparison.Ordinal));
                hatchObstruction = hatchCover.bounds.center + Vector3.up * .64f;
                PutPlayer(new Vector3(0, 2, 9));
                foreach (var hatch in hatches) hatch.Toggle();
                phaseStarted = Time.timeAsDouble;
                phase = 0;
                EditorApplication.update += Tick;
            }
            catch (Exception failure) { Finish(failure); }
        }

        private static void CheckPrefabs()
        {
            foreach (var lod in Object.FindObjectsByType<LODGroup>())
            {
                var levels = lod.GetLODs();
                Require(levels.Length == 3 && levels.All(level => level.renderers.Length > 0), lod.name + " LOD");
                Require(Mathf.Approximately(levels[0].screenRelativeTransitionHeight, .45f) &&
                    Mathf.Approximately(levels[1].screenRelativeTransitionHeight, .15f) &&
                    Mathf.Approximately(levels[2].screenRelativeTransitionHeight, .02f), lod.name + " umbrales LOD");
                Require(levels.SelectMany(level => level.renderers).SelectMany(renderer => renderer.sharedMaterials)
                    .All(material => material.shader.isSupported && !ShaderUtil.ShaderHasError(material.shader)),
                    lod.name + " shaders");
            }
            foreach (var boat in new[] { "city-655", "city-656" })
            {
                var item = Object.FindObjectsByType<LODGroup>().Single(group => group.name.StartsWith(boat));
                var seat = item.GetComponentsInChildren<Transform>().Single(child => child.name == "BoardingPoint");
                Require(Physics.Raycast(seat.position + Vector3.up, Vector3.down, out var floor, 1.2f) &&
                    floor.collider.GetComponentInParent<LODGroup>() == item, boat + " puesto de remo");
            }
            var beacons = Object.FindObjectsByType<CityBeacon>();
            Require(beacons.Length == 2, "dos linternas");
            foreach (var beacon in beacons)
            {
                Require(beacon.IsConfigured && beacon.IsLit, "linterna encendida");
                beacon.Toggle();
                Require(!beacon.IsLit, "linterna apagada");
                beacon.Toggle();
                Require(beacon.IsLit, "linterna encendida de nuevo");
            }
        }

        private static void CheckWalk()
        {
            PutPlayer(new Vector3(0, 1.77f, 1.3f));
            for (int step = 0; step < 171; step++) player.Move(new Vector3(0, -.03f, -.05f));
            Require(player.transform.position.z < -7f && player.transform.position.y > 1.25f,
                "paseo, pasarela y unión al pontón");
            for (int step = 0; step < 38; step++) player.Move(new Vector3(.05f, -.025f, 0));
            Require(player.transform.position.x > 1.7f, "unión entre dos pontones");
        }

        private static void PutPlayer(Vector3 position)
        {
            player.enabled = false;
            player.transform.position = position;
            player.enabled = true;
            Physics.SyncTransforms();
        }

        private static void CheckBoarding()
        {
            PutPlayer(new Vector3(-1.02f, 1.43f, -8f));
            for (int step = 0; step < 43; step++) player.Move(new Vector3(0, -.025f, -.042f));
            for (int step = 0; step < 20; step++) player.Move(Vector3.down * .025f);
            var supports = Physics.SphereCastAll(player.transform.position + Vector3.up * .30f,
                player.radius, Vector3.down, player.height);
            bool onBoat = supports.Any(hit =>
                hit.collider.GetComponentInParent<LODGroup>()?.name.StartsWith("city-657", StringComparison.Ordinal) == true);
            Require(player.isGrounded && onBoat && player.transform.position.z < -9.6f,
                "embarque desde el pontón a la semirrígida, posición " + player.transform.position);
        }

        private static void Tick()
        {
            try
            {
                if (phase < 3 && Time.timeAsDouble - phaseStarted < 1.55) return;
                if (phase == 0)
                {
                    Require(movingHatches.Select((item, index) => Quaternion.Angle(item.localRotation,
                        closedRotations[index])).All(angle => angle > 20), "apertura de las escotillas");
                    PutPlayer(hatchObstruction);
                    hatches[0].Toggle();
                    phase++;
                    phaseStarted = Time.timeAsDouble;
                    return;
                }
                if (phase == 1)
                {
                    Require(Quaternion.Angle(movingHatches[0].localRotation, closedRotations[0]) > 5,
                        "obstrucción del cierre");
                    PutPlayer(new Vector3(0, 2, 9));
                    foreach (var hatch in hatches) hatch.Toggle();
                    phase++;
                    phaseStarted = Time.timeAsDouble;
                    return;
                }
                if (phase == 2)
                {
                    var remaining = movingHatches.Select((item, index) => Quaternion.Angle(item.localRotation,
                        closedRotations[index])).ToArray();
                    Require(remaining.All(angle => angle < .5f), "retorno al cierre, ángulos " + string.Join(", ", remaining));
                    player.enabled = false;
                    camera.transform.position = new Vector3(0, 2.2f, -7.0f);
                    camera.transform.LookAt(new Vector3(4, .36f, -9.4f));
                    camera.targetTexture = new RenderTexture(1600, 900, 24);
                    camera.enabled = false;
                    QualitySettings.vSyncCount = 0;
                    Application.targetFrameRate = -1;
                    FrameTimingManager.CaptureFrameTimings();
                    cpu = ProfilerRecorder.StartNew(ProfilerCategory.Internal, "Main Thread");
                    gpuFrame = ProfilerRecorder.StartNew(ProfilerCategory.Render, "GPU Frame Time");
                    cameraSample = UnityEngine.Profiling.CustomSampler.Create("Marina.Render", collectGpuData: true);
                    cameraGpu = cameraSample.GetRecorder();
                    cameraGpu.enabled = SystemInfo.supportsGpuRecorder;
                    Frames.Clear();
                    Frames.Add("muestra;frame_ms;cpu_main_ms;gpu_frame_ms;gpu_camara_ms");
                    lastFrame = -1;
                    started = EditorApplication.timeSinceStartup;
                    phase++;
                    return;
                }
                if (lastFrame == Time.frameCount)
                {
                    EditorApplication.QueuePlayerLoopUpdate();
                    return;
                }
                lastFrame = Time.frameCount;
                FrameTimingManager.CaptureFrameTimings();
                cameraSample.Begin();
                try { camera.Render(); }
                finally { cameraSample.End(); }
                if (EditorApplication.timeSinceStartup - started < 2) return;
                var samples = FrameTimingManager.GetLatestTimings(1, Timing);
                string gpu = samples > 0 ? GpuMilliseconds(Timing[0].gpuFrameTime) : "";
                if (gpu.Length == 0 && gpuFrame.Valid) gpu = GpuMilliseconds(gpuFrame.LastValue / 1e6);
                string cameraMs = cameraGpu.isValid ? GpuMilliseconds(cameraGpu.gpuElapsedNanoseconds / 1e6) : "";
                Frames.Add(FormattableString.Invariant($"{Frames.Count};{Time.unscaledDeltaTime * 1000:F3};{cpu.LastValue / 1e6:F3};{gpu};{cameraMs}"));
                if (Frames.Count <= 90) return;
                File.WriteAllLines(Path.Combine(Evidence, "perfil.csv"), Frames);
                File.WriteAllLines(Path.Combine(Evidence, "recorrido.txt"), new[] {
                    $"OK {Pipeline} · {SystemInfo.graphicsDeviceName} · 1600×900",
                    "Paseo a pasarela, pasarela a pontón y paso entre dos pontones.",
                    "Embarque desde el pontón a la semirrígida.",
                    "Puestos de remo, activación de ambas linternas, apertura, cierre y obstrucción de escotilla.",
                    "LOD y materiales comprobados en los prefabs de la escena."
                });
                File.Delete(Path.Combine(Evidence, "fallo.txt"));
                Finish(null);
            }
            catch (Exception failure) { Finish(failure); }
        }

        private static void Capture(string name, Vector3 position, Vector3 focus)
        {
            camera.transform.position = position;
            camera.transform.LookAt(focus);
            var target = new RenderTexture(1600, 900, 24);
            var previous = RenderTexture.active;
            var pixels = new Texture2D(1600, 900, TextureFormat.RGB24, false);
            try
            {
                camera.targetTexture = target;
                camera.Render();
                RenderTexture.active = target;
                pixels.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0);
                File.WriteAllBytes(Path.Combine(Evidence, name + ".png"), pixels.EncodeToPNG());
            }
            finally
            {
                RenderTexture.active = previous;
                camera.targetTexture = null;
                Object.DestroyImmediate(pixels);
                Object.DestroyImmediate(target);
            }
        }

        private static void Require(bool condition, string detail)
        {
            if (!condition) throw new InvalidOperationException("Marina: " + detail);
        }

        private static string GpuMilliseconds(double value) => value > 0
            ? value.ToString("F3", System.Globalization.CultureInfo.InvariantCulture) : "";

        private static void Finish(Exception failure)
        {
            EditorApplication.update -= Tick;
            SessionState.EraseBool(Session);
            PlayerSettings.enableFrameTimingStats = SessionState.GetBool(Session + ".timing", false);
            SessionState.EraseBool(Session + ".timing");
            if (cpu.Valid) cpu.Dispose();
            if (gpuFrame.Valid) gpuFrame.Dispose();
            if (cameraGpu != null && cameraGpu.isValid) cameraGpu.enabled = false;
            if (failure != null)
            {
                Debug.LogException(failure);
                File.WriteAllText(Path.Combine(Evidence, "fallo.txt"), failure.ToString());
            }
            if (Application.isBatchMode) EditorApplication.Exit(failure == null ? 0 : 1);
            else EditorApplication.ExitPlaymode();
        }
    }
}
