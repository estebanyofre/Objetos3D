using System;
using System.Collections.Generic;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace CityCatalog.Editor
{
    // Temporary batch Play Mode probe for the player's real controller callback.
    public static class CityCatalogPushProbe
    {
        private const string Pending = "CityCatalogPushProbe.Pending";
        private static CharacterController controller;
        private static CityPlayer player;
        private static GameObject cone, wall;
        private static Vector3 originalCone, originalWall, wallPlayerStart;
        private static int frame;
        private static readonly BindingFlags Fields = BindingFlags.NonPublic | BindingFlags.Instance;
        private static double deadline;

        public static void Run()
        {
            SessionState.SetBool(Pending, true);
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        private static void Watch()
        {
            EditorApplication.playModeStateChanged += state =>
            {
                if (state != PlayModeStateChange.EnteredPlayMode || !SessionState.GetBool(Pending, false)) return;
                SessionState.EraseBool(Pending);
                try { Setup(); }
                catch (Exception ex) { Fail(ex); }
            };
        }

        private static void Setup()
        {
            Time.captureFramerate = 60;
            var ground = GameObject.CreatePrimitive(PrimitiveType.Cube);
            ground.transform.position = new Vector3(4, -0.5f, 0);
            ground.transform.localScale = new Vector3(20, 1, 20);
            cone = Place("city-335", 0);
            wall = Place("city-482", 8);
            originalCone = cone.transform.position;
            originalWall = wall.transform.position;
            var go = new GameObject("Jugador de prueba");
            controller = go.AddComponent<CharacterController>();
            controller.height = 1.8f;
            controller.center = Vector3.up * 0.9f;
            var camera = new GameObject("Camera").AddComponent<Camera>();
            camera.enabled = false;
            camera.transform.SetParent(go.transform, false);
            player = go.AddComponent<CityPlayer>();
            player.view = camera;
            go.transform.position = StartInFrontOf(cone);
            wallPlayerStart = StartInFrontOf(wall);
            Physics.SyncTransforms();
            deadline = EditorApplication.timeSinceStartup + 30;
            EditorApplication.update += Tick;
        }

        private static GameObject Place(string id, float x)
        {
            var instance = (GameObject)PrefabUtility.InstantiatePrefab(
                AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/City/Generated/Prefabs/{id}.prefab"));
            instance.transform.position = Vector3.right * x;
            var bounds = instance.GetComponent<LODGroup>();
            if (bounds == null) throw new Exception("Missing LODGroup " + id);
            var floor = BoundsOf(instance).min.y;
            instance.transform.position -= Vector3.up * floor;
            return instance;
        }

        private static Bounds BoundsOf(GameObject instance)
        {
            var renderers = instance.GetComponent<LODGroup>().GetLODs()[0].renderers;
            var bounds = renderers[0].bounds;
            foreach (var renderer in renderers) bounds.Encapsulate(renderer.bounds);
            return bounds;
        }

        private static Vector3 StartInFrontOf(GameObject instance)
        {
            var b = BoundsOf(instance);
            return new Vector3(b.center.x, 0.01f, b.min.z - 0.75f);
        }

        private static void Tick()
        {
            try
            {
                if (EditorApplication.timeSinceStartup > deadline) throw new Exception("Play Mode probe timed out");
                if (Time.deltaTime <= 0f) return;
                if (++frame == 80)
                {
                    if (cone.transform.position.z - originalCone.z < 0.15f)
                        throw new Exception("Walking into the cone did not move it: " + (cone.transform.position.z - originalCone.z));
                    controller.transform.position = wallPlayerStart;
                    Physics.SyncTransforms();
                }
                typeof(CityPlayer).GetField("walkingDirection", Fields).SetValue(player, Vector3.forward);
                ((HashSet<Rigidbody>)typeof(CityPlayer).GetField("pushedBodies", Fields).GetValue(player)).Clear();
                controller.Move(Vector3.forward * 0.055f);
                if (frame < 120) return;
                if ((wall.transform.position - originalWall).sqrMagnitude > 0.0001f || controller.transform.position.z > originalWall.z)
                    throw new Exception("The fixed wall moved or let the player pass");
                Debug.Log($"CityCatalog push probe passed: cone moved {cone.transform.position.z - originalCone.z:0.00} m; fixed wall stopped player.");
                EditorApplication.update -= Tick;
                EditorApplication.Exit(0);
            }
            catch (Exception ex) { Fail(ex); }
        }

        private static void Fail(Exception ex)
        {
            EditorApplication.update -= Tick;
            Debug.LogException(ex);
            EditorApplication.Exit(1);
        }
    }
}
