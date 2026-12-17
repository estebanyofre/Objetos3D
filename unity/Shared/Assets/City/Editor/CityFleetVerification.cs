using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    public static class CityFleetVerification
    {
        private const string Root = "Assets/City/Generated/ReferenceVehiclePilot";
        private const string Key = "City.FleetVerification";
        private static string Pipeline => GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD") ? "HDRP" : "URP";
        private static string Evidence => Path.Combine(Application.dataPath, "../../../Catalogo/registro/evidencias",
            Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "vehiculos-referencias");
        private static readonly List<string> Rows = new();
        private static Catalog catalog;
        private static GameObject model;
        private static Camera camera;
        private static LODGroup group;
        private static int index, frame, previousFrame;
        private static float elapsed, extraWait;
        private static Transform ground;
        private static Transform moving;
        private static Quaternion closed;
        private static Vector3 position;

        public static void Run()
        {
            CityCatalogTools.ImportReferenceVehiclePilot();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.transform.rotation = Quaternion.Euler(40, 205, 0);
            sun.intensity = Pipeline == "HDRP" ? 6200 : 1.2f;
            sun.shadows = LightShadows.Soft;
            var fill = new GameObject("Relleno").AddComponent<Light>();
            fill.type = LightType.Directional;
            fill.transform.rotation = Quaternion.Euler(30, 40, 0);
            fill.intensity = Pipeline == "HDRP" ? 2100 : .55f;
            new GameObject("Vista").AddComponent<Camera>();
            EditorSceneManager.SaveScene(scene, Root + "/VerificacionFlota.unity");
            SessionState.SetBool(Key, true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        private static void Register() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!SessionState.GetBool(Key, false) || !EditorApplication.isPlaying || Time.frameCount == previousFrame) return;
            previousFrame = Time.frameCount;
            try
            {
                if (catalog == null)
                {
                    catalog = JsonUtility.FromJson<Catalog>(File.ReadAllText(Root + "/manifest.json"));
                    camera = Object.FindAnyObjectByType<Camera>();
                    camera.fieldOfView = 42f;
                    camera.nearClipPlane = .015f;
                    camera.farClipPlane = 2000;
                    camera.targetTexture = new RenderTexture(960, 600, 24);
                    ground = GameObject.CreatePrimitive(PrimitiveType.Plane).transform;
                    ground.localScale = Vector3.one * 80;
                    var floor = new Material(Shader.Find(Pipeline == "HDRP" ? "HDRP/Lit" : "Universal Render Pipeline/Lit"));
                    floor.SetColor("_BaseColor", new Color(.25f,.26f,.28f));
                    floor.SetFloat("_Smoothness", .16f);
                    ground.GetComponent<Renderer>().sharedMaterial = floor;
                    QualitySettings.lodBias = 1;
                    QualitySettings.maximumLODLevel = 0;
                    Rows.Add("id,colliders,lod0,lod1,lod2,frames,mean_frame_ms");
                }
                if (model == null) LoadVehicle();
                if (frame == 6) Capture("general");
                if (frame == 7)
                {
                    model.GetComponent<CityInteraction>()?.Toggle();
                    var sedan = model.GetComponent<CityAether>();
                    if (sedan != null)
                    {
                        sedan.ToggleHeadlights();
                        sedan.ToggleDoor(CityAether.Corner.FrontLeft);
                        sedan.SetSteering(18);
                        sedan.SetBrakeLights(true);
                    }
                    model.GetComponent<CityVehicleLights>()?.SetLit(true);
                    var target = group.transform.TransformPoint(group.localReferencePoint);
                    var eye = target + new Vector3(.43f,.19f,.52f) * group.size;
                    camera.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(target-eye));
                }
                if (frame == 15) Capture("detalle");
                if (frame >= 16 && frame < 46) elapsed += Time.unscaledDeltaTime;
                if (frame == 46 && moving != null && Quaternion.Angle(closed, moving.rotation) < .05f &&
                    Vector3.Distance(position, moving.position) < .001f && Time.timeScale > 0)
                {
                    if (elapsed + extraWait < 1.5f) { extraWait += Time.unscaledDeltaTime; return; }
                    throw new InvalidOperationException("Sin movimiento de apertura en " + model.name);
                }
                if (frame >= 46 && frame < 70)
                {
                    int step = (frame-46)/4;
                    float threshold = group.GetLODs()[step/2].screenRelativeTransitionHeight;
                    float shown = threshold * (step%2 == 0 ? 1.18f : .82f);
                    float distance = group.size / (2 * shown * Mathf.Tan(camera.fieldOfView * Mathf.Deg2Rad / 2));
                    var target = group.transform.TransformPoint(group.localReferencePoint);
                    var direction = new Vector3(.72f,.24f,1).normalized;
                    camera.transform.SetPositionAndRotation(target+direction*distance, Quaternion.LookRotation(-direction));
                    if ((frame-46)%4 == 3) Capture("umbral-" + step);
                }
                if (++frame < 70) return;
                var levels = group.GetLODs();
                Rows.Add(FormattableString.Invariant($"{catalog.assets[index].id},{model.GetComponentsInChildren<Collider>().Length},{levels[0].renderers.Length},{levels[1].renderers.Length},{levels[2].renderers.Length},30,{elapsed*1000/30:0.###}"));
                File.WriteAllLines(Path.Combine(Evidence, $"flota-{Pipeline}.csv"), Rows);
                Object.Destroy(model);
                model = null;
                frame = 0;
                if (++index == catalog.assets.Length) Exit(0);
            }
            catch (Exception error)
            {
                Debug.LogException(error);
                Exit(1);
            }
        }

        private static void LoadVehicle()
        {
            var id = catalog.assets[index].id;
            model = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/{id}.prefab"));
            var body = model.GetComponent<Rigidbody>();
            if (body != null) body.isKinematic = true;
            group = model.GetComponent<LODGroup>();
            var lights = model.GetComponent<CityVehicleLights>();
            lights?.SetLit(false);
            var interaction = model.GetComponent<CityInteraction>();
            moving = interaction == null ? null : model.GetComponentsInChildren<Collider>().First(interaction.Controls).transform;
            if (moving != null) { closed = moving.rotation; position = moving.position; }
            elapsed = extraWait = 0;
            ground.position = Vector3.up * (group.GetLODs()[0].renderers.Min(r => r.bounds.min.y) - .002f);
            var target = group.transform.TransformPoint(group.localReferencePoint);
            var direction = new Vector3(.84f,.39f,1).normalized;
            camera.transform.SetPositionAndRotation(target+direction*group.size*1.85f, Quaternion.LookRotation(-direction));
        }

        private static void Capture(string view)
        {
            var previous = RenderTexture.active;
            var texture = new Texture2D(960,600,TextureFormat.RGB24,false);
            try
            {
                camera.Render();
                RenderTexture.active = camera.targetTexture;
                texture.ReadPixels(new Rect(0,0,960,600),0,0);
                texture.Apply();
                File.WriteAllBytes(Path.Combine(Evidence, $"{catalog.assets[index].id}-{Pipeline}-{view}.jpg"), texture.EncodeToJPG(92));
            }
            finally
            {
                RenderTexture.active = previous;
                Object.Destroy(texture);
            }
        }

        private static void Exit(int code)
        {
            SessionState.SetBool(Key, false);
            EditorApplication.Exit(code);
        }
    }
}
