using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Unity.Profiling;

namespace CityCatalog.Editor
{
    public static class CityAetherVerification
    {
        private const string Root = "Assets/City/Generated/ReferenceVehiclePilot";
        private const string Key = "City.AetherVerification";
        private static string Pipeline => GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD") ? "HDRP" : "URP";
        private static string Evidence => Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Catalogo/registro/evidencias",
            Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "vehiculos-referencias"));
        private static CityAether sedan;
        private static CityPlayer player;
        private static GameObject obstruction;
        private static Transform[] doors, wheels, steering;
        private static Quaternion[] doorRest;
        private static Vector3[] closedCenters;
        private static int stage, lastFrame;
        private static float start;
        private static bool sawDark, sawLit;
        private static ProfilerRecorder drawCalls, triangles;
        private static readonly List<string> Frames = new();
        private static readonly FrameTiming[] Timing = new FrameTiming[1];

        public static void Run()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Prefabs/city-671.prefab");
            Require(prefab != null, "falta el prefab Aether del piloto");
            PrefabUtility.InstantiatePrefab(prefab, scene);
            var floor = GameObject.CreatePrimitive(PrimitiveType.Cube);
            floor.transform.position = new Vector3(0, -.1f, 5);
            floor.transform.localScale = new Vector3(40, .2f, 60);
            var pavement = new Material(Shader.Find(Pipeline == "HDRP" ? "HDRP/Lit" : "Universal Render Pipeline/Lit"));
            pavement.SetColor("_BaseColor", new Color(.19f, .20f, .23f));
            var pavementPath = Root + "/Materials/AetherVerificationGround.mat";
            AssetDatabase.DeleteAsset(pavementPath);
            AssetDatabase.CreateAsset(pavement, pavementPath);
            floor.GetComponent<Renderer>().sharedMaterial = pavement;
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.intensity = Pipeline == "HDRP" ? 25000 : 1.3f;
            sun.transform.rotation = Quaternion.Euler(38, 130, 0);
            var fill = new GameObject("Luz de relleno").AddComponent<Light>();
            fill.type = LightType.Directional;
            fill.intensity = Pipeline == "HDRP" ? 8000 : .45f;
            fill.transform.rotation = Quaternion.Euler(50, 305, 0);
            var actor = new GameObject("Jugador");
            var body = actor.AddComponent<CharacterController>();
            body.height = 1.8f;
            body.radius = .27f;
            var camera = new GameObject("Cámara").AddComponent<Camera>();
            camera.transform.SetParent(actor.transform, false);
            camera.transform.localPosition = Vector3.up * .72f;
            camera.fieldOfView = 55;
            actor.AddComponent<CityPlayer>().view = camera;
            EditorSceneManager.SaveScene(scene, Root + "/VerificacionAether.unity");
            Directory.CreateDirectory(Evidence);
            SessionState.SetBool(Key, true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        private static void Register() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!SessionState.GetBool(Key, false) || !EditorApplication.isPlaying) return;
            if (lastFrame == Time.frameCount) return;
            lastFrame = Time.frameCount;
            try
            {
                switch (stage)
                {
                    case 0: Begin(); break;
                    case 1 when Time.time - start >= .2f:
                        Require(Angle(0) is > 4f and < 60f, "la puerta no interpoló la apertura");
                        Require(Angle(1) + Angle(2) + Angle(3) < .05f, "el jugador abrió otra puerta");
                        sedan.SetDoorOpen(CityAether.Corner.FrontLeft, false);
                        Advance();
                        break;
                    case 2 when Time.time - start >= .35f:
                        Require(Angle(0) < .05f, "la puerta no regresó desde mitad de recorrido");
                        foreach (CityAether.Corner corner in Enum.GetValues(typeof(CityAether.Corner))) sedan.SetDoorOpen(corner, true);
                        Advance();
                        break;
                    case 3 when Time.time - start >= .7f: VerifyOpen(); break;
                    case 4: VerifyIndicators(); break;
                    case 5 when Time.time - start >= .45f:
                        Require(Angle(0) > 45f, "la puerta atravesó una obstrucción al cerrar");
                        UnityEngine.Object.Destroy(obstruction);
                        Advance();
                        break;
                    case 6 when Time.time - start >= .75f: BeginProfile(); break;
                    case 7: ProfileFrame(); break;
                }
            }
            catch (Exception error)
            {
                File.WriteAllText(Path.Combine(Evidence, $"recorrido-Aether-{Pipeline}.txt"), error.ToString());
                Debug.LogException(error);
                Exit(1);
            }
        }

        private static void Begin()
        {
            sedan = UnityEngine.Object.FindAnyObjectByType<CityAether>();
            player = UnityEngine.Object.FindAnyObjectByType<CityPlayer>();
            Require(sedan != null && sedan.IsConfigured && player != null, "prefab o jugador incompleto");
            var transforms = sedan.GetComponentsInChildren<Transform>();
            Transform[] Find(string prefix, int count) => Enum.GetNames(typeof(CityAether.Corner)).Take(count)
                .Select(corner => transforms.Single(t => t.name == prefix + corner)).ToArray();
            doors = Find("AetherDoor", 4);
            wheels = Find("AetherWheel", 4);
            steering = Find("AetherSteer", 2);
            doorRest = doors.Select(t => t.localRotation).ToArray();
            closedCenters = doors.Select(t => t.GetComponent<BoxCollider>().bounds.center).ToArray();
            player.enabled = false;
            Require(Optics("Head", "Left", false) && Optics("Brake", "Left", false) &&
                Optics("Reverse", "Right", false) && Optics("TurnRear", "Right", false), "el arranque encendió ópticas");
            var aim = closedCenters[0] - Vector3.up * .17f;
            Vector3 outside = (doors[0].position - doors[1].position).normalized;
            player.view.transform.SetPositionAndRotation(aim + outside * 1.65f, Quaternion.LookRotation(-outside));
            Physics.SyncTransforms();
            Require(Physics.Raycast(player.view.transform.position, player.view.transform.forward, out var hit, 3f) &&
                hit.collider == doors[0].GetComponent<BoxCollider>(), "el rayo no alcanza la puerta cerrada");
            player.Interact();
            Advance();
        }

        private static void VerifyOpen()
        {
            Physics.SyncTransforms();
            for (int i = 0; i < doors.Length; i++)
            {
                var box = doors[i].GetComponent<BoxCollider>();
                var outside = (doors[i].position - doors[i ^ 1].position).normalized;
                Require(Mathf.Abs(Angle(i) - 64f) < .1f && Vector3.Dot(box.bounds.center - closedCenters[i], outside) > .28f,
                    $"la puerta {i} o su colisionador no se desplazó hacia afuera");
            }
            var wheelRest = wheels.Select(t => t.localRotation).ToArray();
            var steerRest = steering.Select(t => t.localRotation).ToArray();
            for (int i = 0; i < wheels.Length; i++) sedan.SetWheelRotation((CityAether.Corner)i, 25f + i * 14f);
            sedan.SetSteering(28f);
            for (int i = 0; i < wheels.Length; i++)
                Require(Mathf.Abs(Quaternion.Angle(wheelRest[i], wheels[i].localRotation) - (25f + i * 14f)) < .1f,
                    $"la rueda {i} no giró independientemente");
            for (int i = 0; i < steering.Length; i++)
                Require(wheels[i].parent == steering[i] && Mathf.Abs(Quaternion.Angle(steerRest[i], steering[i].localRotation) - 28f) < .1f &&
                    steering[i].Cast<Transform>().Any(t => t.name.StartsWith("Pinza de freno", StringComparison.Ordinal)),
                    "dirección delantera o pinza mal vinculada");
            sedan.SetHeadlights(true);
            sedan.SetBrakeLights(true);
            sedan.SetReverseLights(true);
            Require(Optics("Head", "Left", true) && Optics("Tail", "Right", true) &&
                Optics("Brake", "Left", true) && Optics("Reverse", "Right", true) &&
                sedan.GetComponentsInChildren<Light>().All(light => light.enabled), "faros o canales traseros independientes");
            Capture("abierto", new Vector3(4.5f, 1.9f, 1.95f), new Vector3(0, .73f, 0));
            sedan.SetTurnSignal(CityAether.TurnSignal.Left);
            var lods = sedan.GetComponent<LODGroup>();
            for (int level = 0; level < 3; level++)
            {
                lods.ForceLOD(level);
                Require(Optics("TurnFront", "Left", true) && Optics("TurnRear", "Left", true) && Optics("TurnRear", "Right", false),
                    "guiño izquierdo frontal/trasero fuera de fase");
                Capture($"opticas-LOD{level}", new Vector3(-3.65f, 1.42f, -5.0f), new Vector3(0, .73f, 0));
            }
            lods.ForceLOD(-1);
            sedan.SetHeadlights(false);
            Require(Optics("Head", "Right", false) && Optics("Tail", "Left", false) && Optics("Brake", "Right", true) &&
                Optics("Reverse", "Left", true), "apagar faros afectó otros canales");
            sedan.SetTurnSignal(CityAether.TurnSignal.Right);
            Advance();
        }

        private static void VerifyIndicators()
        {
            bool on = Optics("TurnFront", "Right", true);
            Require(Optics("TurnRear", "Right", on) && Optics("TurnFront", "Left", false) && Optics("TurnRear", "Left", false),
                "guiños fuera de fase o encendidos en ambos lados");
            sawLit |= on;
            sawDark |= !on;
            if (Time.time - start < .9f) return;
            Require(sawLit && sawDark, "faltó una fase de parpadeo");
            sedan.SetTurnSignal(CityAether.TurnSignal.Off);
            sedan.SetBrakeLights(false);
            sedan.SetReverseLights(false);
            Require(Optics("TurnRear", "Right", false) && Optics("Reverse", "Right", false) && Optics("Brake", "Left", false),
                "un canal quedó encendido al apagarlo");
            obstruction = new GameObject("Obstrucción de prueba");
            obstruction.transform.position = doors[0].GetComponent<BoxCollider>().bounds.center;
            obstruction.AddComponent<BoxCollider>().size = Vector3.one * .32f;
            Physics.SyncTransforms();
            foreach (CityAether.Corner corner in Enum.GetValues(typeof(CityAether.Corner)))
            {
                sedan.SetDoorOpen(corner, false);
                sedan.SetWheelRotation(corner, 0);
            }
            sedan.SetSteering(0);
            Advance();
        }

        private static void BeginProfile()
        {
            Require(doors.Select((_, i) => Angle(i)).All(angle => angle < .05f), "las puertas no volvieron a cerrar");
            Capture("cerrado", new Vector3(-3.5f, 1.63f, 4.9f), new Vector3(0, .71f, 0));
            Capture("transicion-cerca", new Vector3(5.5f, 1.8f, 4.2f), new Vector3(0, .74f, 0));
            Capture("transicion-media", new Vector3(10f, 2.1f, 10f), new Vector3(0, .74f, 0));
            Capture("transicion-lejos", new Vector3(23f, 2.6f, 18f), new Vector3(0, .74f, 0));
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Prefabs/city-671.prefab");
            for (int i = 1; i < 10; i++)
            {
                var car = UnityEngine.Object.Instantiate(prefab, new Vector3((i % 3 - 1) * 3.1f, 0, i / 3 * -6f - 6f), Quaternion.identity);
                if (i % 3 == 0) car.GetComponent<CityAether>().SetBrakeLights(true);
            }
            player.view.transform.SetPositionAndRotation(new Vector3(7, 2.1f, 8), Quaternion.LookRotation(new Vector3(-7, -1.4f, -20)));
            player.view.targetTexture = new RenderTexture(1920, 1080, 24);
            drawCalls = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count");
            triangles = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count");
            Frames.Add("frame,delta_ms,cpu_ms,gpu_ms,draw_calls,triangles");
            Advance();
        }

        private static void ProfileFrame()
        {
            FrameTimingManager.CaptureFrameTimings();
            if (Time.time - start < 1f) return;
            bool timing = FrameTimingManager.GetLatestTimings(1, Timing) > 0;
            string Metric(double value) => value > 0 ? value.ToString("0.###", CultureInfo.InvariantCulture) : "";
            Frames.Add(FormattableString.Invariant($"{Frames.Count},{Time.unscaledDeltaTime * 1000:0.###},") +
                $"{Metric(timing ? Timing[0].cpuFrameTime : 0)},{Metric(timing ? Timing[0].gpuFrameTime : 0)}," +
                $"{Metric(drawCalls.Valid ? drawCalls.LastValue : 0)},{Metric(triangles.Valid ? triangles.LastValue : 0)}");
            if (Frames.Count < 121) return;
            File.WriteAllLines(Path.Combine(Evidence, $"perfil-Aether-{Pipeline}.csv"), Frames);
            File.WriteAllLines(Path.Combine(Evidence, $"recorrido-Aether-{Pipeline}.txt"), new[]
            {
                "PASS: 4 puertas, colisionadores móviles, E, inversión a media apertura, obstrucción y cierre.",
                "PASS: 4 ruedas, dirección delantera y pinzas fuera del pivote de giro.",
                "PASS: faros/posición, freno, retroceso y guiños alternados por lado en los 3 LOD.",
                $"Perfil: 120 muestras, 10 sedanes a 1920x1080, {SystemInfo.processorType}, {SystemInfo.graphicsDeviceName}.",
            });
            Exit(0);
        }

        private static bool Optics(string channel, string side, bool on)
        {
            var property = new MaterialPropertyBlock();
            var renderers = sedan.GetComponentsInChildren<MeshRenderer>().Where(r => r.name.StartsWith($"Aether{channel}{side}_LOD", StringComparison.Ordinal)).ToArray();
            string emission = Pipeline == "HDRP" ? "_EmissiveColor" : "_EmissionColor";
            return renderers.Length == 3 && renderers.All(renderer =>
            {
                renderer.GetPropertyBlock(property, 0);
                return (property.GetColor(emission).maxColorComponent > .001f) == on;
            });
        }

        private static void Capture(string suffix, Vector3 eye, Vector3 aim)
        {
            if (SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null) return;
            var camera = player.view;
            Vector3 front = (wheels[0].position - wheels[2].position).normalized;
            Quaternion heading = Quaternion.LookRotation(front, Vector3.up);
            camera.transform.SetPositionAndRotation(heading * eye, Quaternion.LookRotation(heading * (aim - eye)));
            var target = RenderTexture.GetTemporary(1280, 720, 24);
            var image = new Texture2D(target.width, target.height, TextureFormat.RGB24, false);
            var previous = RenderTexture.active;
            try
            {
                camera.targetTexture = target;
                for (int i = 0; i < 3; i++) camera.Render();
                RenderTexture.active = target;
                image.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0);
                image.Apply();
                File.WriteAllBytes(Path.Combine(Evidence, $"Aether-{Pipeline}-{suffix}.png"), image.EncodeToPNG());
            }
            finally
            {
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(target);
                UnityEngine.Object.Destroy(image);
            }
        }

        private static float Angle(int i) => Quaternion.Angle(doorRest[i], doors[i].localRotation);
        private static void Advance() { stage++; start = Time.time; }
        private static void Require(bool condition, string message)
        {
            if (!condition) throw new InvalidOperationException("Aether: " + message);
        }

        private static void Exit(int code)
        {
            drawCalls.Dispose();
            triangles.Dispose();
            SessionState.SetBool(Key, false);
            EditorApplication.Exit(code);
        }
    }
}
