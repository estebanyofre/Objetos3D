using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Unity.Profiling;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    // Prueba jugable de humo: abrir y cerrar desde el jugador real, no desde el Animator.
    public static class CityVehiclePilotVerification
    {
        private const string Root = "Assets/City/Generated/ReferenceVehiclePilot";
        private const string Key = "City.VehiclePilotVerification";
        private static int stage;
        private static float start;
        private static Vector3 closed;
        private static CityInteraction doors;
        private static Transform leaf;
        private static CityPlayer player;
        private static readonly FrameTiming[] Timing = new FrameTiming[1];
        private static readonly List<string> Samples = new();
        private static Camera profileCamera;
        private static RenderTexture profileTarget;
        private static ProfilerRecorder drawCalls, triangles, mainThread;
        private static int sampleFrame;
        private static int lastProfileFrame = -1;
        private const int ProfileWidth = 1920, ProfileHeight = 1080, WarmupFrames = 90, SampleFrames = 120;
        private static string Pipeline => GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD") ? "HDRP" : "URP";
        private static string Evidence => Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Catalogo/registro/evidencias",
            Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "vehiculos-referencias"));

        public static void Run()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var compact = Instantiate("city-226", new Vector3(5f, 0, 0));
            var ambulance = Instantiate("city-280", Vector3.zero);
            Require(compact.GetComponent<CityVehicleFinish>()?.Count == 4 && ambulance.GetComponent<CityVehicleFinish>()?.Count == 2,
                "faltan los dos prefabs importados del piloto");
            var ground = GameObject.CreatePrimitive(PrimitiveType.Cube);
            ground.transform.localScale = new Vector3(40, .2f, 60);
            ground.transform.position = Vector3.down * .1f;
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.intensity = Pipeline == "HDRP" ? 28000 : 1.35f;
            sun.transform.rotation = Quaternion.Euler(45, 155, 0);
            var actor = new GameObject("Jugador");
            actor.transform.position = new Vector3(.38f, .92f, -4.8f);
            var body = actor.AddComponent<CharacterController>();
            body.height = 1.8f;
            body.radius = .29f;
            var camera = new GameObject("Vista del jugador").AddComponent<Camera>();
            camera.transform.SetParent(actor.transform, false);
            camera.transform.localPosition = Vector3.up * .73f;
            actor.AddComponent<CityPlayer>().view = camera;
            string scenePath = Root + "/VerificacionVehiculos.unity";
            EditorSceneManager.SaveScene(scene, scenePath);
            SessionState.SetBool(Key, true);
            EditorApplication.EnterPlaymode();
        }

        public static void Capture()
        {
            EditorSceneManager.OpenScene(Root + "/VerificacionVehiculos.unity");
            var camera = Object.FindAnyObjectByType<Camera>();
            var ground = GameObject.Find("Cube");
            Require(camera != null && ground != null, "falta la escena de verificación");
            var neutral = new Material(Shader.Find(Pipeline == "HDRP" ? "HDRP/Lit" : "Universal Render Pipeline/Lit"));
            neutral.SetColor("_BaseColor", new Color(.24f, .25f, .27f));
            ground.GetComponent<Renderer>().sharedMaterial = neutral;
            var fill = new GameObject("Luz frontal").AddComponent<Light>();
            fill.type = LightType.Directional;
            fill.transform.rotation = Quaternion.Euler(28, 32, 0);
            fill.intensity = Pipeline == "HDRP" ? 6000 : .4f;
            const int width = 1440, height = 900;
            var target = RenderTexture.GetTemporary(width, height, 24);
            var image = new Texture2D(width, height, TextureFormat.RGB24, false);
            var previous = RenderTexture.active;
            Directory.CreateDirectory(Evidence);
            try
            {
                camera.targetTexture = target;
                camera.fieldOfView = 43;
                foreach (var paint in Object.FindObjectsByType<CityVehicleFinish>(FindObjectsSortMode.None))
                {
                    var lod = paint.GetComponent<LODGroup>();
                    string id = paint.name.Split(' ')[0];
                    foreach (int level in Enumerable.Range(0, 3))
                    {
                        Vector3 subject = paint.transform.position + Vector3.up * (paint.Count == 4 ? .69f : 1.22f);
                        float distance = (paint.Count == 4 ? 5.6f : 7.5f) * (1 + level * .43f);
                        Vector3 eye = subject + new Vector3(level % 2 == 0 ? .52f : -.38f, 0, .82f).normalized * distance;
                        eye.y = 1.65f + level * .2f;
                        camera.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(subject - eye));
                        lod.ForceLOD(level);
                        for (int pass = 0; pass < 3; pass++) camera.Render();
                        RenderTexture.active = target;
                        image.ReadPixels(new Rect(0, 0, width, height), 0, 0);
                        image.Apply();
                        File.WriteAllBytes(Path.Combine(Evidence, $"{id}-{Pipeline}-LOD{level}.png"), image.EncodeToPNG());
                    }
                    lod.ForceLOD(-1);
                }
            }
            finally
            {
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(target);
                Object.DestroyImmediate(image);
                Object.DestroyImmediate(neutral);
            }
        }

        public static void VerifyAutomaticLods()
        {
            EditorSceneManager.OpenScene(Root + "/VerificacionVehiculos.unity");
            var camera = Object.FindAnyObjectByType<Camera>();
            Require(camera != null, "falta la cámara de verificación");
            CompareAutomaticLods(camera, GameObject.Find("Cube"), null);
        }

        internal static void CompareAutomaticLods(Camera camera, GameObject ground, CityVehicleFinish vehicle)
        {
            // Proyección y calidad fijas para poder convertir la altura de pantalla en distancia.
            const int width = 960, height = 600;
            var target = RenderTexture.GetTemporary(width, height, 24);
            var image = new Texture2D(width, height, TextureFormat.RGB24, false);
            var previous = RenderTexture.active;
            var bias = QualitySettings.lodBias;
            var maximum = QualitySettings.maximumLODLevel;
            var csv = new List<string> { "id;umbral;lado;altura_relativa;distancia_m;esperado;detectado;error_esperado;error_otro;diferencia_niveles;diferencia_relativa_objeto" };
            var subjects = vehicle != null ? new[] { vehicle } :
                Object.FindObjectsByType<CityVehicleFinish>(FindObjectsSortMode.None).OrderBy(subject => subject.name).ToArray();
            var selected = (Environment.GetEnvironmentVariable("CITY_LOD_ASSET_IDS") ?? "").Split(',')
                .Select(id => id.Trim()).Where(id => id.Length != 0).Distinct().ToArray();
            if (vehicle == null && selected.Length != 0)
            {
                foreach (var subject in subjects) Object.DestroyImmediate(subject.gameObject);
                subjects = selected.Select(id => Instantiate(id, Vector3.zero).GetComponent<CityVehicleFinish>()).ToArray();
                Require(subjects.All(subject => subject != null), "la selección contiene un prefab sin acabados");
            }
            Require(subjects.Length != 0, "faltan prefabs para comprobar LOD automático");
            var originalTarget = camera.targetTexture;
            var groundActive = ground != null && ground.activeSelf;
            Directory.CreateDirectory(Evidence);
            int failures = 0;
            try
            {
                QualitySettings.lodBias = 1;
                QualitySettings.maximumLODLevel = 0;
                camera.targetTexture = target;
                camera.fieldOfView = 43;
                camera.farClipPlane = 600;
                if (ground != null) ground.SetActive(false);
                var light = Object.FindAnyObjectByType<Light>();
                if (light != null) light.transform.rotation = Quaternion.Euler(35, 210, 0);
                foreach (var subject in subjects)
                {
                    string id = subject.name.Split(' ')[0];
                    foreach (var other in subjects) other.gameObject.SetActive(other == subject);
                    var lod = subject.GetComponent<LODGroup>();
                    var levels = lod.GetLODs();
                    var origin = lod.transform.TransformPoint(lod.localReferencePoint);
                    float size = lod.size * Mathf.Max(lod.transform.lossyScale.x, lod.transform.lossyScale.y, lod.transform.lossyScale.z);
                    var direction = new Vector3(.55f, .16f, 1).normalized;
                    for (int level = 0; level < levels.Length; level++)
                    {
                        float threshold = levels[level].screenRelativeTransitionHeight;
                        for (int side = 0; side < 2; side++)
                        {
                            // El margen deja la prueba fuera de una eventual banda de fundido.
                            float shown = threshold * (side == 0 ? 1.18f : .82f);
                            float distance = size / (2 * shown * Mathf.Tan(camera.fieldOfView * Mathf.Deg2Rad / 2));
                            camera.transform.SetPositionAndRotation(origin + direction * distance, Quaternion.LookRotation(-direction));
                            int expected = level + side;
                            int otherLevel = level + 1 - side;
                            var automatic = Pixels(-1);
                            var expectedImage = Pixels(expected);
                            var otherImage = Pixels(otherLevel);
                            var background = expected == levels.Length ? expectedImage :
                                otherLevel == levels.Length ? otherImage : Pixels(levels.Length);
                            double on = Difference(automatic, expectedImage), off = Difference(automatic, otherImage);
                            double delta = Difference(expectedImage, otherImage);
                            double foreground = Math.Max(Difference(expectedImage, background), Difference(otherImage, background));
                            double relative = foreground > 0 ? delta / foreground : 0;
                            int detected = on < off ? expected : otherLevel;
                            // A 300 m el objeto ocupa pocos píxeles: usar separación respecto al ruido medido
                            // en la misma toma, no un umbral fijo que depende del área cubierta.
                            bool distinguishable = delta > 0 && on < off * .25;
                            if (detected != expected || !distinguishable) failures++;
                            csv.Add(FormattableString.Invariant(
                                $"{id};{threshold:0.###};{(side == 0 ? "antes" : "después")};{shown:0.####};{distance:0.##};{expected};{detected};{on:0.###};{off:0.###};{delta:0.###};{relative:0.###}"));
                            Pixels(-1);
                            File.WriteAllBytes(Path.Combine(Evidence, $"{id}-{Pipeline}-auto-{level}-{side}.png"), image.EncodeToPNG());

                            Color32[] Pixels(int forced)
                            {
                                // Nivel 3 es desaparición: se compara contra un objeto desactivado.
                                subject.gameObject.SetActive(forced < levels.Length);
                                if (forced < levels.Length) lod.ForceLOD(forced);
                                for (int pass = 0; pass < 3; pass++) camera.Render();
                                RenderTexture.active = target;
                                image.ReadPixels(new Rect(0, 0, width, height), 0, 0);
                                image.Apply();
                                return image.GetPixels32();
                            }
                        }
                    }
                    lod.ForceLOD(-1);
                }
            }
            finally
            {
                foreach (var subject in subjects) subject.gameObject.SetActive(true);
                if (ground != null) ground.SetActive(groundActive);
                camera.targetTexture = originalTarget;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(target);
                Object.DestroyImmediate(image);
                QualitySettings.lodBias = bias;
                QualitySettings.maximumLODLevel = maximum;
                File.WriteAllLines(Path.Combine(Evidence, $"lod-auto-{Pipeline}.csv"), csv);
            }
            Debug.Log($"{Pipeline}: {csv.Count - 1} muestras de LOD automático, {failures} discrepancias.");
            Require(failures == 0, $"LOD automático: {failures} muestras no coinciden o no se distinguen.");
        }

        private static double Difference(Color32[] a, Color32[] b)
        {
            double difference = 0;
            int changed = 0;
            for (int i = 0; i < a.Length; i++)
            {
                int delta = Math.Abs(a[i].r-b[i].r) + Math.Abs(a[i].g-b[i].g) + Math.Abs(a[i].b-b[i].b);
                if (delta < 5) continue;
                difference += delta;
                changed++;
            }
            // Peso relativo al encuadre completo, sin depender de unos pocos píxeles ruidosos.
            return changed < 20 ? 0 : difference * 1000 / (a.Length * 255 * 3.0);
        }

        public static void Profile()
        {
            EditorSceneManager.OpenScene(Root + "/VerificacionVehiculos.unity");
            var row = new GameObject("Tráfico de prueba").transform;
            for (int i = 0; i < 8; i++)
            {
                string id = i % 2 == 0 ? "city-226" : "city-280";
                var instance = Instantiate(id, new Vector3(i % 2 == 0 ? -3.7f : 9.1f, 0, -5-i*5.2f));
                instance.transform.SetParent(row);
            }
            const string testScene = Root + "/PerfilVehiculos.unity";
            EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), testScene);
            SessionState.SetBool(Key + ".profile", true);
            SessionState.SetBool(Key + ".timing", PlayerSettings.enableFrameTimingStats);
            PlayerSettings.enableFrameTimingStats = true;
            SessionState.SetBool(Key, true);
            EditorApplication.EnterPlaymode();
        }

        private static GameObject Instantiate(string id, Vector3 position)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/{id}.prefab");
            Require(prefab != null, "falta prefab " + id);
            var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            instance.transform.position = position;
            return instance;
        }

        [InitializeOnLoadMethod]
        private static void Listen()
        {
            EditorApplication.playModeStateChanged += state =>
            {
                if (state == PlayModeStateChange.EnteredPlayMode && SessionState.GetBool(Key, false))
                {
                    if (SessionState.GetBool(Key + ".profile", false))
                        EditorApplication.update += SampleTraffic;
                    else
                        EditorApplication.update += Tick;
                }
                if (state == PlayModeStateChange.EnteredEditMode && SessionState.GetBool(Key, false))
                {
                    SessionState.SetBool(Key, false);
                    EditorApplication.Exit(SessionState.GetInt(Key + ".code", 1));
                }
            };
        }

        private static void SampleTraffic()
        {
            try
            {
                if (Time.frameCount == lastProfileFrame) return;
                lastProfileFrame = Time.frameCount;
                if (profileCamera == null)
                {
                    profileCamera = Object.FindAnyObjectByType<Camera>();
                    profileCamera.GetComponentInParent<CityPlayer>().enabled = false;
                    profileTarget = RenderTexture.GetTemporary(ProfileWidth, ProfileHeight, 24);
                    profileCamera.targetTexture = profileTarget;
                    profileCamera.fieldOfView = 55;
                    drawCalls = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count");
                    triangles = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count");
                    mainThread = ProfilerRecorder.StartNew(ProfilerCategory.Internal, "Main Thread");
                    Samples.Add("fotograma;cpu_ms;main_ms;gpu_ms;triangulos;draw_calls");
                }
                if (sampleFrame >= WarmupFrames)
                {
                    bool timing = FrameTimingManager.GetLatestTimings(1, Timing) > 0;
                    string cpu = timing ? Stat(Timing[0].cpuFrameTime) : "";
                    string gpu = timing ? Stat(Timing[0].gpuFrameTime) : "";
                    Samples.Add($"{sampleFrame-WarmupFrames};{cpu};{(mainThread.Valid ? Stat(mainThread.LastValue*1e-6) : "")};{gpu};" +
                        $"{(triangles.Valid ? triangles.LastValue.ToString() : "")};{(drawCalls.Valid ? drawCalls.LastValue.ToString() : "")}");
                }
                if (++sampleFrame >= WarmupFrames + SampleFrames)
                {
                    Directory.CreateDirectory(Evidence);
                    File.WriteAllLines(Path.Combine(Evidence, $"trafico-{Pipeline}.csv"), Samples);
                    File.WriteAllText(Path.Combine(Evidence, $"trafico-equipo-{Pipeline}.txt"),
                        $"{Application.unityVersion} / {Pipeline}\n{SystemInfo.processorType}\n{SystemInfo.graphicsDeviceName} / " +
                        $"{SystemInfo.graphicsDeviceType}\n{ProfileWidth}x{ProfileHeight}, diez vehículos, LOD automático, Editor Play Mode\n");
                    EndProfile(null);
                    return;
                }
                var eye = new Vector3(2.65f, 1.65f, 8f - Mathf.Max(0, sampleFrame-WarmupFrames)*.32f);
                profileCamera.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(new Vector3(-.085f, -.045f, -1f)));
                FrameTimingManager.CaptureFrameTimings();
                profileCamera.Render();
                EditorApplication.QueuePlayerLoopUpdate();
            }
            catch (Exception error) { EndProfile(error); }
        }

        private static string Stat(double value) => value > 0 ? value.ToString("0.000", CultureInfo.InvariantCulture) : "";

        private static void EndProfile(Exception error)
        {
            drawCalls.Dispose();
            triangles.Dispose();
            mainThread.Dispose();
            if (profileCamera != null) profileCamera.targetTexture = null;
            if (profileTarget != null) RenderTexture.ReleaseTemporary(profileTarget);
            EditorApplication.update -= SampleTraffic;
            PlayerSettings.enableFrameTimingStats = SessionState.GetBool(Key + ".timing", false);
            SessionState.EraseBool(Key + ".profile");
            SessionState.EraseBool(Key + ".timing");
            if (error != null) Debug.LogException(error);
            Finish(error == null ? 0 : 1);
        }

        private static void Tick()
        {
            try
            {
                if (stage == 0)
                {
                    if (Time.frameCount < 7) return;
                    player = Object.FindAnyObjectByType<CityPlayer>();
                    doors = Object.FindAnyObjectByType<CityInteraction>();
                    Require(doors != null && player != null && doors.MovingColliderCount == 2, "faltan las puertas o el jugador");
                    leaf = doors.GetComponentsInChildren<MeshRenderer>()
                        .First(r => r.name.StartsWith("Hoja posterior") && r.name.EndsWith("_LOD0")).transform;
                    closed = leaf.position;
                    Vector3 away = new Vector3(0, 0, Mathf.Sign(closed.z-doors.transform.position.z));
                    var controller = player.GetComponent<CharacterController>();
                    controller.enabled = false;
                    player.transform.SetPositionAndRotation(new Vector3(closed.x, .92f, closed.z) + away*2.1f,
                        Quaternion.LookRotation(-away));
                    controller.enabled = true;
                    Physics.SyncTransforms();
                    Require(Physics.Raycast(player.view.transform.position, -away, out var hit, 3f) &&
                        doors.Controls(hit.collider), "el rayo del jugador no detectó la hoja posterior");
                    controller.Move(-away * 3.7f);
                    Require(Vector3.Dot(controller.transform.position - closed, away) > .24f,
                        "la puerta cerrada no detuvo al jugador");
                    controller.Move(away * 1.5f);
                    player.Interact();
                    Next();
                }
                else if (stage == 1 && Time.time - start >= 1.2f)
                {
                    Require((leaf.position - closed).magnitude > .45f, "E no abrió las puertas de la ambulancia");
                    doors.Toggle();
                    Next();
                }
                else if (stage == 2 && Time.time - start >= 1.2f)
                {
                    Require((leaf.position - closed).magnitude < .015f, "la hoja no volvió a su pose cerrada");
                    var compact = Object.FindObjectsByType<CityVehicleFinish>(FindObjectsSortMode.None).Single(f => f.Count == 4);
                    Require(compact.SetFinish("azul") && compact.UsesFinish(1), "falló el acabado del compacto durante Play Mode");
                    VerifyFrontLights();
                    Directory.CreateDirectory(Evidence);
                    string result = Pipeline + ": Play Mode, colisión trasera, apertura por interacción, cierre, luces frontales y cambio de acabado: OK.";
                    File.WriteAllText(Path.Combine(Evidence, $"recorrido-humo-{Pipeline}.txt"), result + Environment.NewLine);
                    Debug.Log(result);
                    Finish(0);
                }
            }
            catch (Exception error)
            {
                Debug.LogException(error);
                Finish(1);
            }
        }

        private static void VerifyFrontLights()
        {
            var lights = doors.GetComponent<CityVehicleLights>();
            Require(lights != null && lights.IsConfigured, "faltan luces de ambulancia");
            var body = doors.GetComponentsInChildren<Collider>()
                .First(c => c.name.StartsWith("Chapa estampada", StringComparison.Ordinal));
            var towardRear = new Vector3(0, 0, Mathf.Sign(closed.z-doors.transform.position.z));
            var front = new Vector3(body.bounds.center.x, .92f, body.bounds.center.z) -
                towardRear * (body.bounds.extents.z + 1.65f);
            var controller = player.GetComponent<CharacterController>();
            controller.enabled = false;
            var aim = (towardRear + Vector3.down * .29f).normalized;
            player.transform.SetPositionAndRotation(front, Quaternion.LookRotation(towardRear));
            player.view.transform.rotation = Quaternion.LookRotation(aim);
            controller.enabled = true;
            Physics.SyncTransforms();
            Require(Physics.Raycast(player.view.transform.position, aim, out var hit, 3f) &&
                hit.collider == body, "el rayo frontal no alcanzó la carrocería");
            var lenses = doors.GetComponentsInChildren<Renderer>().Where(renderer =>
                renderer.name.StartsWith("Faro ", StringComparison.Ordinal)).ToArray();
            Require(lenses.Length >= 6, "faltan ópticas en los LOD de la ambulancia");
            string property = Pipeline == "HDRP" ? "_EmissiveColor" : "_EmissionColor";
            var block = new MaterialPropertyBlock();
            bool LensOn(Renderer lens)
            {
                lens.GetPropertyBlock(block, 0);
                return block.GetColor(property).maxColorComponent > .001f;
            }
            bool before = lights.IsLit;
            Require(lenses.All(lens => LensOn(lens) == before), "las ópticas no coinciden con el estado inicial");
            player.Interact();
            Require(lights.IsLit != before, "interactuar desde el frente no cambió las luces");
            Require(lenses.All(lens => LensOn(lens) == lights.IsLit), "una óptica no actualizó la emisión");
            player.Interact();
            Require(lights.IsLit == before, "las luces no volvieron al estado inicial");
            Require(lenses.All(lens => LensOn(lens) == before), "una óptica no volvió al estado inicial");
        }

        private static void Next()
        {
            stage++;
            start = Time.time;
        }

        private static void Finish(int code)
        {
            EditorApplication.update -= Tick;
            SessionState.SetInt(Key + ".code", code);
            EditorApplication.ExitPlaymode();
        }

        private static void Require(bool condition, string message)
        {
            if (!condition) throw new InvalidOperationException(message);
        }
    }
}
