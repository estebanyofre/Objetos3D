using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    public static class HousePlayVerification
    {
        private const string Key = "CityCatalog.HousePlayVerification.";
        private static int step;
        private static double next;
        private static HousePlan plan;
        private static CharacterController controller;
        private static CityInteraction gate;
        private static HouseAperture gateOpening;
        private static Vector3 gateCenter, gateNormal;

        public static void Run()
        {
            var (flat, upper) = HouseVerification.Verify();
            SessionState.SetString(Key + "upper", upper);
            SessionState.SetInt(Key + "case", 1);
            Start(flat);
        }

        [InitializeOnLoadMethod]
        private static void Register()
        {
            EditorApplication.playModeStateChanged += StateChanged;
        }

        private static void Start(string path)
        {
            EditorSceneManager.OpenScene(path + "/Recorrido.unity");
            EditorApplication.EnterPlaymode();
        }

        private static void StateChanged(PlayModeStateChange state)
        {
            int scenario = SessionState.GetInt(Key + "case", 0);
            if (scenario == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode)
            {
                step = 0;
                next = EditorApplication.timeSinceStartup + .2;
                EditorApplication.update += Tick;
            }
            if (state == PlayModeStateChange.EnteredEditMode && scenario == 2)
                EditorApplication.delayCall += () => Start(SessionState.GetString(Key + "upper", ""));
        }

        private static void Tick()
        {
            if (!EditorApplication.isPlaying || EditorApplication.timeSinceStartup < next) return;
            int scenario = SessionState.GetInt(Key + "case", 0);
            try
            {
                if (step == 0)
                {
                    plan = HouseVerification.Example(scenario == 2);
                    var player = Object.FindAnyObjectByType<CityPlayer>();
                    controller = player.GetComponent<CharacterController>();
                    // El guion mueve la misma cápsula del FPS sin leer el teclado.
                    player.enabled = false;
                    var interactions = Object.FindObjectsByType<CityInteraction>();
                    gate = interactions.Single(item => item.name.StartsWith("city-167", StringComparison.Ordinal));
                    gateOpening = plan.openings.Single(item => item.kind == HouseOpening.Portón);
                    gateCenter = HouseBuild.Point(gateOpening.edge.Center);
                    gateNormal = HouseBuild.Point(gateOpening.edge.Normal * (gateOpening.intoPositive ? 1 : -1));
                    foreach (var interaction in interactions) interaction.Toggle();
                    Advance(1.5);
                }
                else if (step == 1)
                {
                    foreach (var door in plan.openings.Where(item => item.kind is HouseOpening.Entrada or HouseOpening.Puerta or HouseOpening.Portón))
                    {
                        var normal = HouseBuild.Point(door.edge.Normal);
                        var center = HouseBuild.Point(door.edge.Center, door.edge.floor * HousePlan.Storey);
                        MoveTo(center - normal * .7f);
                        Walk(normal, 1.4f);
                        Require(Vector3.Dot(controller.transform.position - center, normal) > .54f, "la cápsula no atraviesa " + door.edge);
                    }
                    Debug.Log($"Constructor de casas · Play · {plan.name}: todos los pasos con la cápsula FPS.");
                    MoveTo(gateCenter);
                    gate.Toggle();
                    Advance(1.5);
                }
                else if (step == 2)
                {
                    var leaf = gate.transform.Find("Hoja animada");
                    Require(leaf != null && Quaternion.Angle(leaf.localRotation, Quaternion.identity) > 2,
                        "el portón llegó a la pose cerrada con el jugador en el barrido");
                    Debug.Log("Constructor de casas · Play · portón detiene el cierre ante el jugador.");
                    MoveTo(gateCenter - gateNormal * 2.3f);
                    gate.Toggle();
                    Advance(1.5);
                }
                else
                {
                    Require(!HouseVerification.CrossingFree(SceneManager.GetActiveScene().GetPhysicsScene(), gateOpening),
                        "el portón no terminó de cerrar tras despejar el paso");
                    if (scenario == 2) WalkStairs();
                    Complete(scenario);
                }
            }
            catch (Exception exception)
            {
                Debug.LogException(exception);
                EditorApplication.update -= Tick;
                SessionState.EraseInt(Key + "case");
                EditorApplication.Exit(1);
            }
        }

        private static void Advance(double seconds)
        {
            step++;
            next = EditorApplication.timeSinceStartup + seconds;
        }

        private static void WalkStairs()
        {
            var direction = plan.stairAlongZ ? Vector3.forward : Vector3.right;
            var origin = new Vector3(plan.stairX * 4 + (plan.stairAlongZ ? 2 : 0), 0,
                plan.stairZ * 4 + (plan.stairAlongZ ? 0 : 2));
            MoveTo(origin + direction * (HousePlan.StairStart - .65f));
            WalkUntil(direction, HousePlan.StairEnd + .55f);
            Require(controller.transform.position.y > HousePlan.Storey + .82f &&
                Vector3.Dot(controller.transform.position - origin, direction) > HousePlan.StairEnd + .40f,
                $"la cápsula no llegó al desembarco superior ({controller.transform.position})");
            Capture("desembarco", -direction + Vector3.down * .3f);
            WalkUntil(-direction, -(HousePlan.StairStart - .55f));
            Require(Mathf.Abs(controller.transform.position.y - .9f) < .12f &&
                Vector3.Dot(controller.transform.position - origin, direction) < HousePlan.StairStart - .40f,
                $"la cápsula no llegó a planta baja ({controller.transform.position})");
            Debug.Log("Constructor de casas · Play · ascenso y descenso completos con el CharacterController del FPS.");

            void WalkUntil(Vector3 heading, float destination)
            {
                // El controlador pierde algo de avance al resolver el contacto con cada nariz.
                for (int i = 0; i < 220 && Vector3.Dot(controller.transform.position - origin, heading) < destination; i++)
                    controller.Move(heading * .065f + Vector3.down * .045f);
                for (int i = 0; i < 12; i++) controller.Move(Vector3.down * .05f);
            }
        }

        private static void MoveTo(Vector3 floor)
        {
            controller.enabled = false;
            controller.transform.position = floor + Vector3.up * .96f;
            controller.enabled = true;
            Physics.SyncTransforms();
            controller.Move(Vector3.down * .12f);
        }

        private static void Walk(Vector3 direction, float distance)
        {
            int steps = Mathf.CeilToInt(distance / .06f);
            for (int i = 0; i < steps; i++)
                controller.Move(direction * (distance / steps) + Vector3.down * .025f);
            for (int i = 0; i < 8; i++) controller.Move(Vector3.down * .035f);
        }

        private static void Complete(int scenario)
        {
            MoveTo(gateCenter - gateNormal * 3.5f);
            Capture(scenario == 1 ? "casa-plana" : "casa-alta", gateNormal + Vector3.Cross(Vector3.up, gateNormal) * .46f);
            EditorApplication.update -= Tick;
            if (scenario == 1)
            {
                SessionState.SetInt(Key + "case", 2);
                EditorApplication.ExitPlaymode();
                return;
            }
            SessionState.EraseInt(Key + "case");
            string evidence = Environment.GetEnvironmentVariable("CITY_HOUSE_EVIDENCE");
            if (!string.IsNullOrEmpty(evidence))
            {
                string report = Directory.GetFiles(evidence, "*.md").Single();
                File.AppendAllText(report, "- Play Mode: la cápsula FPS atravesó las aberturas de ambas casas, el portón detuvo el cierre ante el jugador y la escalera permitió subir y bajar.\n");
            }
            EditorApplication.Exit(0);
        }

        private static void Capture(string name, Vector3 direction)
        {
            string folder = Environment.GetEnvironmentVariable("CITY_HOUSE_EVIDENCE");
            if (string.IsNullOrEmpty(folder) || SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null) return;
            var camera = controller.GetComponent<CityPlayer>().view;
            camera.transform.rotation = Quaternion.LookRotation(direction);
            var previous = RenderTexture.active;
            var texture = RenderTexture.GetTemporary(960, 600, 24);
            var image = new Texture2D(texture.width, texture.height, TextureFormat.RGB24, false);
            try
            {
                camera.targetTexture = texture;
                for (int frame = 0; frame < 4; frame++) camera.Render();
                RenderTexture.active = texture;
                image.ReadPixels(new Rect(0, 0, texture.width, texture.height), 0, 0);
                image.Apply();
                File.WriteAllBytes(Path.Combine(folder, name + ".png"), image.EncodeToPNG());
            }
            finally
            {
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(texture);
                Object.DestroyImmediate(image);
            }
        }

        private static void Require(bool condition, string message)
        {
            if (!condition) throw new InvalidOperationException("Constructor de casas · Play · " + message);
        }
    }
}
