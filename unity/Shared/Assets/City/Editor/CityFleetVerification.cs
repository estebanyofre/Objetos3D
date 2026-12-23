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
        private const string Production = "Assets/City/Generated";
        private static string Root => SessionState.GetBool(Key + ".production", false)
            ? Production : Production + "/ReferenceVehiclePilot";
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
            SessionState.SetBool(Key + ".production", false);
            CityCatalogTools.ImportReferenceVehiclePilot();
            StartScene();
        }

        public static void RunProduction()
        {
            var ids = SelectedIds();
            if (ids.Count == 0) throw new InvalidOperationException("Falta CITY_ASSET_IDS");
            SessionState.SetBool(Key + ".production", true);
            CityCatalogTools.ImportPrefabs();
            CityCatalogValidation.ValidateSelection(ids, Production);
            StartScene();
        }

        private static HashSet<string> SelectedIds() =>
            (Environment.GetEnvironmentVariable("CITY_ASSET_IDS") ?? "").Split(',')
                .Select(id => id.Trim()).Where(id => id.Length > 0).ToHashSet();

        private static void StartScene()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.transform.rotation = Quaternion.Euler(40, 205, 0);
            sun.intensity = Pipeline == "HDRP" ? 2400 : 1.2f;
            sun.shadows = LightShadows.Soft;
            var fill = new GameObject("Relleno").AddComponent<Light>();
            fill.type = LightType.Directional;
            fill.transform.rotation = Quaternion.Euler(30, 40, 0);
            fill.intensity = Pipeline == "HDRP" ? 850 : .55f;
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
                    if (Root == Production)
                    {
                        var ids = SelectedIds();
                        catalog.assets = catalog.assets.Where(entry => ids.Contains(entry.id)).ToArray();
                        if (catalog.assets.Length != ids.Count) throw new InvalidDataException("Selección incompleta");
                    }
                    camera = Object.FindAnyObjectByType<Camera>();
                    camera.fieldOfView = 42f;
                    camera.nearClipPlane = .015f;
                    camera.farClipPlane = 2000;
                    camera.targetTexture = new RenderTexture(960, 600, 24);
                    if (Pipeline == "HDRP" && catalog.assets.Length == 1 && catalog.assets[0].id == "city-227")
                        ConfigureStillCapture();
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
                if (catalog.assets.Length == 1 && catalog.assets[index].id == "city-227")
                    CityVehiclePilotVerification.CompareAutomaticLods(camera, ground.gameObject,
                        model.GetComponent<CityVehicleFinish>());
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

        private static void ConfigureStillCapture()
        {
            // Los saltos entre puntos del recorrido no representan movimiento de la cámara.
            var volume = new GameObject("Inspección estática HDRP").AddComponent<Volume>();
            volume.isGlobal = true;
            volume.priority = 100;
            var profile = ScriptableObject.CreateInstance<VolumeProfile>();
            volume.sharedProfile = profile;
            void OverrideFloat(string component, string field, float value)
            {
                var type = Type.GetType("UnityEngine.Rendering.HighDefinition." + component +
                    ", Unity.RenderPipelines.HighDefinition.Runtime", true);
                var settings = profile.Add(type, false);
                var parameter = (VolumeParameter<float>)type.GetField(field).GetValue(settings);
                parameter.Override(value);
            }
            OverrideFloat("MotionBlur", "intensity", 0);
            OverrideFloat("Exposure", "compensation", -1.6f);
        }

        private static void LoadVehicle()
        {
            var id = catalog.assets[index].id;
            model = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/{id}.prefab"));
            model.name = id;
            var body = model.GetComponent<Rigidbody>();
            if (body != null) body.isKinematic = true;
            group = model.GetComponent<LODGroup>();
            var finish = model.GetComponent<CityVehicleFinish>();
            if (catalog.assets[index].vehicleFinishes?.Length > 0)
            {
                if (!finish || !finish.IsConfigured || finish.Count != catalog.assets[index].vehicleFinishes.Length)
                    throw new InvalidDataException("Acabados incompletos en " + id);
                for (int i = finish.Count - 1; i >= 0; i--)
                    if (!finish.SetFinish(finish.GetId(i)) || !finish.UsesFinish(i))
                        throw new InvalidOperationException($"Error de acabado {i} en {id}");
                Debug.Log($"{id} acabados comprobados en todos los LOD: {finish.Count}");
            }
            var lights = model.GetComponent<CityVehicleLights>();
            lights?.SetLit(false);
            var interaction = model.GetComponent<CityInteraction>();
            moving = interaction == null ? null : model.GetComponentsInChildren<Collider>().First(interaction.Controls).transform;
            if (moving != null) { closed = moving.rotation; position = moving.position; }
            elapsed = extraWait = 0;
            ground.position = Vector3.up * (group.GetLODs()[0].renderers.Min(r => r.bounds.min.y) - .002f);
            if ((id == "city-226" || id == "city-227") && Root == Production) VerifySideContact(id, lights);
            var target = group.transform.TransformPoint(group.localReferencePoint);
            var direction = new Vector3(.84f,.39f,1).normalized;
            camera.transform.SetPositionAndRotation(target+direction*group.size*1.85f, Quaternion.LookRotation(-direction));
        }

        private static void VerifySideContact(string id, CityVehicleLights lights)
        {
            var actor = new GameObject("Prueba de aproximación lateral");
            try
            {
                actor.transform.position = new Vector3(2.6f, .02f, 0);
                var controller = actor.AddComponent<CharacterController>();
                controller.height = 1.8f;
                controller.radius = .3f;
                controller.center = Vector3.up * .9f;
                var player = actor.AddComponent<CityPlayer>();
                player.enabled = false;
                player.view = camera;
                Physics.SyncTransforms();
                bool blocked = false;
                for (int i = 0; i < 60; i++)
                    blocked |= (controller.Move(new Vector3(-.05f, -.01f, 0)) & CollisionFlags.Sides) != 0;
                float x = actor.transform.position.x;
                if (!blocked || x < .85f || x > 1.5f)
                    throw new InvalidOperationException($"Colisión lateral incorrecta: {x}");
                camera.transform.position = actor.transform.position + Vector3.up * 1.62f;
                camera.transform.LookAt(Vector3.up * .8f);
                Capture("jugador");
                player.Interact();
                if (!lights || !lights.IsLit) throw new InvalidOperationException("No encendieron los faros");
                player.Interact();
                if (lights.IsLit) throw new InvalidOperationException("No se apagaron los faros");
                if (id == "city-227") WalkAroundPickup(controller);
                File.WriteAllText(Path.Combine(Evidence, $"jugador-{Pipeline}.txt"),
                    FormattableString.Invariant($"{id}, contacto lateral x={x:F3} m, CityPlayer.Interact encendido y apagado OK, acabados={model.GetComponent<CityVehicleFinish>().Count}"));
            }
            finally { Object.Destroy(actor); }
        }

        private static void WalkAroundPickup(CharacterController controller)
        {
            var rows = new List<string> { "x_m,z_m,altura_ojos_m" };
            foreach (var point in new[] {
                new Vector2(1.9f, 0), new Vector2(1.9f, 3.8f), new Vector2(-1.9f, 3.8f),
                new Vector2(-1.9f, 0), new Vector2(-1.9f, -3.8f), new Vector2(1.9f, -3.8f),
                new Vector2(1.9f, 0) })
            {
                var goal = new Vector3(point.x, 0, point.y);
                for (int i = 0; i < 100; i++)
                {
                    var delta = goal - controller.transform.position;
                    delta.y = 0;
                    if (delta.sqrMagnitude < .0001f) break;
                    controller.Move(Vector3.ClampMagnitude(delta, .05f) + Vector3.down * .01f);
                }
                var pos = controller.transform.position;
                if (Vector3.Distance(pos, goal) > .15f)
                    throw new InvalidOperationException($"Paso bloqueado junto a la pickup en {pos}");
                camera.transform.position = pos + Vector3.up * 1.62f;
                camera.transform.LookAt(Vector3.up * .91f);
                rows.Add(FormattableString.Invariant($"{pos.x:F3},{pos.z:F3},{camera.transform.position.y:F3}"));
                if (point.x > 0 && point.y != 0) Capture(point.y > 0 ? "frente" : "caja");
            }
            File.WriteAllLines(Path.Combine(Evidence, $"recorrido-{Pipeline}.csv"), rows);
        }

        private static void Capture(string view)
        {
            var previous = RenderTexture.active;
            var texture = new Texture2D(960,600,TextureFormat.RGB24,false);
            try
            {
                int passes = Pipeline == "HDRP" && catalog.assets[index].id == "city-227" ? 4 : 1;
                for (int pass = 0; pass < passes; pass++) camera.Render();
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
