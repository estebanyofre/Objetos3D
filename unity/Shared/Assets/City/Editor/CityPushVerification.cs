using System;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace CityCatalog.Editor
{
    // CLI sin -quit. La escena de prueba no se guarda.
    public static class CityPushVerification
    {
        private const string Key = "City.PushVerification";
        private const float Step = .02f;

        public static void Run()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            SessionState.SetBool(Key, true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        private static void Listen()
        {
            EditorApplication.playModeStateChanged += state =>
            {
                if (state == PlayModeStateChange.EnteredPlayMode && SessionState.GetBool(Key, false))
                    EditorApplication.delayCall += Verify;
            };
        }

        private static void Verify()
        {
            SessionState.EraseBool(Key);
            var previousMode = Physics.simulationMode;
            try
            {
                Physics.simulationMode = SimulationMode.Script;
                var floor = new GameObject("Suelo");
                var ground = floor.AddComponent<BoxCollider>();
                ground.center = Vector3.down * .25f;
                ground.size = new Vector3(40f, .5f, 20f);
                var actor = new GameObject("Jugador");
                var capsule = actor.AddComponent<CharacterController>();
                capsule.height = 1.8f;
                capsule.radius = .29f;
                capsule.stepOffset = .18f;
                capsule.enabled = false;
                var player = actor.AddComponent<CityPlayer>();
                player.enabled = false;
                var moveMethod = typeof(CityPlayer).GetMethod("Move", BindingFlags.NonPublic | BindingFlags.Instance);
                var move = (Action<Vector3, float>)moveMethod.CreateDelegate(typeof(Action<Vector3, float>), player);

                VerifyPush("city-629", 0f, capsule, move, 1f);
                VerifyPush("city-630", 4f, capsule, move, 1f);
                VerifyPush("city-625", 8f, capsule, move, player.speed);
                VerifyPush("city-571", 12f, capsule, move, player.speed);
                VerifyFixed("city-641", -4f, capsule, move, blocks: true);
                VerifyFixed("city-615", -8f, capsule, move, blocks: false);
                VerifyInteraction(player, capsule);
                Debug.Log("Ciudad: recorrido de empuje completado.");
                EditorApplication.Exit(0);
            }
            catch (Exception error)
            {
                Debug.LogException(error);
                EditorApplication.Exit(1);
            }
            finally
            {
                Physics.simulationMode = previousMode;
            }
        }

        private static GameObject Place(string id, float x)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/City/Generated/Prefabs/{id}.prefab");
            Require(prefab != null, "Falta el prefab " + id);
            var item = UnityEngine.Object.Instantiate(prefab, new Vector3(x, .03f, 0f), Quaternion.identity);
            Physics.SyncTransforms();
            return item;
        }

        private static void Approach(Vector3 target, CharacterController capsule, Action<Vector3, float> move,
            Action afterStep = null)
        {
            capsule.enabled = false;
            capsule.transform.position = new Vector3(target.x, .94f, target.z - 1.2f);
            capsule.enabled = true;
            Physics.SyncTransforms();
            for (int i = 0; i < 28; i++)
            {
                move(Vector3.forward, Step);
                Physics.Simulate(Step);
                afterStep?.Invoke();
            }
        }

        private static void VerifyPush(string id, float x, CharacterController capsule,
            Action<Vector3, float> move, float speedLimit)
        {
            capsule.enabled = false;
            var item = Place(id, x);
            var body = item.GetComponent<Rigidbody>();
            Require(body != null && !body.isKinematic, "Falta física dinámica en " + id);
            body.interpolation = RigidbodyInterpolation.None;
            var start = body.position;
            for (int i = 0; i < 50; i++) Physics.Simulate(Step);
            Require(body.position.y < start.y - .005f && body.position.y > -.07f, "Gravedad o suelo en " + id);
            start = body.position;
            var collider = item.GetComponentInChildren<Collider>();
            float peakSpeed = 0f;
            Approach(collider.bounds.center, capsule, move, () =>
            {
                peakSpeed = Mathf.Max(peakSpeed, body.linearVelocity.magnitude);
                Require(body.position.y > -.07f, "Atravesó el suelo " + id);
            });
            float distance = Vector3.ProjectOnPlane(body.position - start, Vector3.up).magnitude;
            Require(distance > .03f && body.position.y > -.07f,
                $"Empuje o suelo en {id}: {distance:F3} m, objeto {start} a {body.position}, jugador {capsule.transform.position}, collider {collider.bounds}");
            Require(peakSpeed <= speedLimit + .2f, $"Velocidad excesiva en {id}: {peakSpeed:F3} m/s");
            Debug.Log($"Ciudad: {id}, {body.mass:F3} kg, desplazamiento {distance:F3} m, velocidad máxima {peakSpeed:F3} m/s.");
        }

        private static void VerifyFixed(string id, float x, CharacterController capsule,
            Action<Vector3, float> move, bool blocks)
        {
            var item = Place(id, x);
            Require(item.GetComponentInChildren<Rigidbody>() == null, "Rigidbody inesperado en " + id);
            Approach(item.transform.position, capsule, move);
            Require((capsule.transform.position.z < 0f) == blocks, "Paso bloqueado incorrectamente en " + id);
            Debug.Log($"Ciudad: {id}, paso {(blocks ? "bloqueado" : "libre")}.");
        }

        private static void Require(bool condition, string message)
        {
            if (!condition) throw new InvalidOperationException(message);
        }

        private static void VerifyInteraction(CityPlayer player, CharacterController capsule)
        {
            capsule.enabled = false;
            var door = Place("city-001", -12f);
            var interaction = door.GetComponent<CityInteraction>();
            Require(interaction != null, "Falta la interacción de la puerta");
            var target = door.GetComponentInChildren<Collider>().bounds.center;
            player.view = new GameObject("Vista de prueba").AddComponent<Camera>();
            player.view.enabled = false;
            player.view.transform.position = target - Vector3.forward * 1.5f;
            typeof(CityPlayer).GetMethod("Interact", BindingFlags.NonPublic | BindingFlags.Instance)
                .Invoke(player, null);
            var opening = typeof(CityInteraction).GetField("opening", BindingFlags.NonPublic | BindingFlags.Instance);
            Require((bool)opening.GetValue(interaction), "La interacción del jugador no abrió la puerta");
            Debug.Log("Ciudad: city-001, interacción de puerta activada.");
        }
    }
}
