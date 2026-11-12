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
    // Ensayo reproducible del lote de ambientación. CLI sin -quit: termina al completar Play Mode.
    public static class CityEnvironmentVerification
    {
        private const string Root = "Assets/City/Generated", Key = "City.Environment.Run";
        private static Camera camera;
        private static RenderTexture target;
        private static CharacterController player;
        private static ProfilerRecorder main, draws, triangles;
        private static readonly List<string> Metrics = new();
        private static int frames, lastFrame;
        private static bool Hdrp => GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD");
        private static string Pipeline => Hdrp ? "HDRP" : "URP";
        private static string Evidence => Path.GetFullPath(Path.Combine(Application.dataPath,
            "../../../Catalogo/registro/evidencias", Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "ambiente-595-654", "recorrido-" + Pipeline));

        public static void Run()
        {
            var ids = Enumerable.Range(595, 60).Select(n => $"city-{n}").ToHashSet();
            Environment.SetEnvironmentVariable("CITY_ASSET_IDS", string.Join(",", ids));
            CityCatalogTools.ImportPrefabs();
            CityCatalogValidation.ValidateSelection(ids);
            CityCatalogValidation.ValidatePhysicsSelection(ids);
            CreatePatio();
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var floor = GameObject.CreatePrimitive(PrimitiveType.Cube);
            floor.name = "Suelo del ensayo";
            floor.transform.position = new Vector3(0, -.15f, 0);
            floor.transform.localScale = new Vector3(120, .3f, 120);
            var ground = new Material(Shader.Find(Hdrp ? "HDRP/Lit" : "Universal Render Pipeline/Lit"));
            ground.SetColor("_BaseColor", new Color(.18f,.19f,.18f));
            ground.SetFloat("_Smoothness", .18f);
            floor.GetComponent<Renderer>().sharedMaterial = ground;
            var sun = new GameObject("Sol").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.intensity = Hdrp ? 30000 : 1.45f;
            sun.shadows = LightShadows.Soft;
            sun.transform.rotation = Quaternion.Euler(39, 146, 0);
            var fill = new GameObject("Relleno").AddComponent<Light>();
            fill.type = LightType.Directional;
            fill.intensity = Hdrp ? 7500 : .45f;
            fill.transform.rotation = Quaternion.Euler(45, -23, 0);
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(.38f,.40f,.43f);
            CityCatalogShowroom.Sky("AmbienteCielo");
            var subjects = new GameObject("Piezas del ensayo");
            var street = new GameObject("Patio y vereda");
            int index = 0;
            foreach (var id in ids.OrderBy(id => id))
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/{id}.prefab");
                Require(prefab != null, "falta " + id);
                var item = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
                item.name = id;
                item.transform.SetParent(subjects.transform);
                item.SetActive(false);
                for (int copy = 0; copy < 2; copy++)
                {
                    var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
                    instance.transform.SetParent(street.transform);
                    instance.transform.position = new Vector3((index % 10 - 5) * 3.2f, .005f, 4 + (index / 10)*3.6f + copy*.55f);
                    foreach (var body in instance.GetComponentsInChildren<Rigidbody>()) body.isKinematic = true;
                }
                index++;
            }
            street.SetActive(false);
            var actor = new GameObject("Cápsula de prueba");
            player = actor.AddComponent<CharacterController>();
            player.height = 1.8f; player.radius = .29f; player.stepOffset = .18f;
            camera = new GameObject("Vista de revisión").AddComponent<Camera>();
            camera.nearClipPlane = .005f; camera.farClipPlane = 200;
            Directory.CreateDirectory(Evidence);
            SessionState.SetBool(Key, true);
            EditorApplication.EnterPlaymode();
        }

        private static void CreatePatio()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var floor = GameObject.CreatePrimitive(PrimitiveType.Cube);
            floor.name = "Pavimento del patio";
            floor.transform.position = new Vector3(0, -.13f, 0);
            floor.transform.localScale = new Vector3(10, .26f, 9);
            var paving = AssetDatabase.LoadAssetAtPath<Material>(Root + "/Materials/adoquin.mat");
            if (paving != null)
            {
                const string path = Root + "/Materials/PatioPavimento.mat";
                var surface = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (surface == null)
                {
                    surface = new Material(paving);
                    AssetDatabase.CreateAsset(surface, path);
                }
                surface.CopyPropertiesFromMaterial(paving);
                surface.SetTextureScale(Hdrp ? "_BaseColorMap" : "_BaseMap", new Vector2(8f, 3.6f));
                EditorUtility.SetDirty(surface);
                floor.GetComponent<Renderer>().sharedMaterial = surface;
            }
            var sun = new GameObject("Sol de tarde").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.intensity = Hdrp ? 31000 : 1.45f;
            sun.shadows = LightShadows.Soft;
            sun.transform.rotation = Quaternion.Euler(36, 147, 0);
            var fill = new GameObject("Luz reflejada del patio").AddComponent<Light>();
            fill.type = LightType.Directional;
            fill.intensity = Hdrp ? 7000 : .38f;
            fill.transform.rotation = Quaternion.Euler(46, 18, 0);
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(.39f, .42f, .45f);
            CityCatalogShowroom.Sky("PatioCielo");

            void Place(int id, float x, float y, float z, float rotation = 0)
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/city-{id}.prefab");
                Require(prefab != null, "falta pieza del patio city-" + id);
                var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
                instance.transform.SetPositionAndRotation(new Vector3(x, y, z), Quaternion.Euler(0, rotation, 0));
            }

            Place(641, -3.04f, 0, 4.05f, 180);
            Place(643, 0, 0, 4.05f, 180);
            Place(646, 3.04f, 0, 4.05f, 180);
            Place(644, -4.54f, 0, 2.53f, 90);
            Place(645, 4.54f, 0, 2.53f, -90);
            for (int table = 0; table < 3; table++)
            {
                float x = -2.55f + 2.55f * table;
                float z = table == 1 ? .5f : 1.2f;
                Place(649, x, .001f, z);
                Place(650, x - .66f, .001f, z, 18);
                Place(650, x + .68f, .001f, z, -22);
                Place(651, x + .10f, 1.099f, z + .10f, table * 23);
                Place(table == 1 ? 653 : 652, x - .14f, 1.099f, z - .12f, -20);
            }
            Place(654, 2.86f, .004f, 3.03f, 25);
            Place(647, 3.85f, .003f, 2.68f);
            Place(648, 3.88f, .003f, 1.93f);
            Place(639, -3.30f, .001f, 3.91f);
            Place(618, -3.38f, .001f, -2.03f, 24);
            Place(612, 1.52f, .001f, -1.66f, -7);
            Place(628, -3.65f, .003f, 2.78f, 45);

            var actor = new GameObject("Jugador FPS");
            actor.transform.position = new Vector3(0, .93f, -3.6f);
            var capsule = actor.AddComponent<CharacterController>();
            capsule.height = 1.8f;
            capsule.radius = .29f;
            capsule.stepOffset = .18f;
            var view = new GameObject("Vista FPS").AddComponent<Camera>();
            view.transform.SetParent(actor.transform, false);
            view.transform.localPosition = Vector3.up * .72f;
            view.fieldOfView = 62;
            view.nearClipPlane = .025f;
            view.tag = "MainCamera";
            actor.AddComponent<CityPlayer>().view = view;
            Require(EditorSceneManager.SaveScene(scene, Root + "/PatioCervecero.unity"), "guardar patio cervecero");
            AssetDatabase.SaveAssets();
            Directory.CreateDirectory(Evidence);
            camera = view;
            target = new RenderTexture(1600, 1000, 24);
            camera.targetTexture = target;
            try { Capture("patio-cervecero"); }
            finally
            {
                camera.targetTexture = null;
                Object.DestroyImmediate(target);
                target = null;
            }
        }

        [InitializeOnLoadMethod]
        private static void Listen()
        {
            EditorApplication.playModeStateChanged += state =>
            {
                if (state == PlayModeStateChange.EnteredPlayMode && SessionState.GetBool(Key, false))
                    EditorApplication.delayCall += Start;
            };
        }

        private static void Start()
        {
            try
            {
                camera = GameObject.Find("Vista de revisión").GetComponent<Camera>();
                player = GameObject.Find("Cápsula de prueba").GetComponent<CharacterController>();
                target = new RenderTexture(1280, 960, 24);
                camera.targetTexture = target;
                camera.enabled = false;
                var subjects = GameObject.Find("Piezas del ensayo");
                var rows = new List<string> { "id;colision;gravedad;empuje;lod;materiales;capturas" };
                foreach (Transform child in subjects.transform)
                {
                    var item = child.gameObject;
                    item.SetActive(true);
                    Verify(item, rows);
                    item.SetActive(false);
                }
                File.WriteAllLines(Path.Combine(Evidence,"recorrido.csv"), rows);
                subjects.SetActive(false);
                Object.FindObjectsByType<Transform>(FindObjectsInactive.Include)
                    .Single(t => t.name == "Patio y vereda").gameObject.SetActive(true);
                player.enabled = false;
                main = ProfilerRecorder.StartNew(ProfilerCategory.Internal,"Main Thread");
                draws = ProfilerRecorder.StartNew(ProfilerCategory.Render,"Draw Calls Count");
                triangles = ProfilerRecorder.StartNew(ProfilerCategory.Render,"Triangles Count");
                QualitySettings.vSyncCount = 0;
                Application.targetFrameRate = -1;
                Metrics.Clear(); Metrics.Add("muestra;frame_ms;cpu_main_ms;draw_calls;triangulos");
                frames=0; lastFrame=-1;
                EditorApplication.update += Measure;
            }
            catch(Exception error) { Finish(error); }
        }

        private static void Verify(GameObject item, List<string> rows)
        {
            string id=item.name;
            var lod=item.GetComponent<LODGroup>();
            Require(lod != null, "LODGroup " + id);
            var levels=lod.GetLODs();
            Require(levels.Length==3 && levels.All(l=>l.renderers.Length>0), "tres LOD " + id);
            float[] thresholds={.45f,.15f,.02f};
            for(int i=0;i<3;i++) Require(Mathf.Approximately(levels[i].screenRelativeTransitionHeight,thresholds[i]), "umbrales " + id);
            var mats=levels.SelectMany(l=>l.renderers).SelectMany(r=>r.sharedMaterials).Distinct().ToArray();
            Require(mats.All(m=>m != null && m.shader != null && m.shader.isSupported && !ShaderUtil.ShaderHasError(m.shader)), "shader " + id);
            foreach (var mat in mats.Where(IsCutout))
                Require(mat.GetFloat(Hdrp ? "_AlphaCutoffEnable" : "_AlphaClip")>.5f &&
                    mat.GetFloat(Hdrp ? "_DoubleSidedEnable" : "_Cull")== (Hdrp ? 1:0), "recorte alfa " + id);
            var renderers=levels[0].renderers;
            var bounds=renderers.Select(r=>r.bounds).Aggregate((a,b)=>{a.Encapsulate(b);return a;});
            var body=item.GetComponent<Rigidbody>();
            if(body != null) body.isKinematic=true;
            Physics.SyncTransforms();
            bool dressing=CityCatalogPhysics.IsSurfaceDressing(id);
            var colliders=item.GetComponentsInChildren<Collider>();
            if(dressing)
            {
                Require(colliders.Length==0 && body==null,"decoración no bloqueante " + id);
                Walk(0,bounds.min.z-.9f,bounds.size.z+1.8f);
                Require(player.transform.position.z>bounds.max.z+.3f,"paso sobre decoración " + id);
            }
            else
            {
                Require(colliders.Length>0,"colisión " + id);
                Require(colliders.All(c=>c.enabled && !c.isTrigger && !CityCatalogPhysics.IsLowerLod(c.name)),"colisión LOD0 " + id);
                Walk(bounds.max.x+.65f,bounds.min.z-.9f,bounds.size.z+1.8f);
                Require(player.transform.position.z>bounds.max.z+.3f,"paso lateral " + id);
                // Rayo horizontal a través del centro de cada collider: comprueba volumen sólido.
                foreach(var collider in colliders)
                {
                    var b=collider.bounds;
                    Require(collider.Raycast(new Ray(new Vector3(b.center.x,b.center.y,b.min.z-.05f),Vector3.forward),out _,b.size.z+.1f),"volumen sólido " + id);
                }
            }
            string gravity="n/a", push="n/a";
            if(body != null)
            {
                var previous = Physics.simulationMode;
                var interpolation = body.interpolation;
                player.enabled = false;
                try
                {
                    Physics.simulationMode = SimulationMode.Script;
                    body.interpolation = RigidbodyInterpolation.None;
                    body.isKinematic = false;
                    body.position = Vector3.up * .4f;
                    body.linearVelocity = Vector3.zero;
                    body.angularVelocity = Vector3.zero;
                    Physics.SyncTransforms();
                    for (int i = 0; i < 100; i++) Physics.Simulate(.02f);
                    Require(body.position.y < .30f && body.position.y > -.12f, $"gravedad y suelo {id}: {body.position}");
                    var start = body.position;
                    body.WakeUp();
                    body.AddForce(Vector3.right * body.mass * 2.2f, ForceMode.Impulse);
                    float displacement = 0;
                    for (int i = 0; i < 40; i++)
                    {
                        Physics.Simulate(.02f);
                        displacement = Mathf.Max(displacement, Mathf.Abs(body.position.x - start.x));
                    }
                    Require(displacement > .04f, $"empuje {id}: {displacement:F4} m, velocidad {body.linearVelocity}");
                    gravity = "ok";
                    push = "ok";
                }
                finally
                {
                    Physics.simulationMode = previous;
                    body.isKinematic = true;
                    body.interpolation = interpolation;
                    item.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
                }
            }
            player.enabled=false;
            var center=lod.transform.TransformPoint(lod.localReferencePoint);
            float extent=Mathf.Max(lod.size,.08f);
            bool wall = int.Parse(id.Substring(5)) is >= 641 and <= 646;
            for(int i=0;i<3;i++)
            {
                // Captura automática a alturas de pantalla 0,7 / 0,3 / 0,08.
                float ratio=new[]{.70f,.30f,.08f}[i];
                float distance=extent/(2*ratio*Mathf.Tan(53*.5f*Mathf.Deg2Rad));
                var eye=center+new Vector3(.32f,-.73f,wall ? .60f : -.60f).normalized*distance;
                eye.y=center.y+distance*.58f;
                camera.fieldOfView=53;
                camera.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(center-eye));
                lod.ForceLOD(-1);
                Capture(id+"-LOD"+i);
            }
            rows.Add($"{id};{(dressing ? "paso libre":"volumen y desvío ok")};{gravity};{push};0.45/0.15/0.02;ok;3");
        }

        private static bool IsCutout(Material material)
        {
            string slug = Path.GetFileNameWithoutExtension(AssetDatabase.GetAssetPath(material));
            return slug.StartsWith("envscan_moss", StringComparison.Ordinal) || slug == "env_hojas_caidas";
        }

        private static void Walk(float x,float z,float distance)
        {
            player.enabled=false;
            player.transform.position=new Vector3(x,.94f,z);
            player.enabled=true;
            Physics.SyncTransforms();
            for(int i=0;i<Mathf.CeilToInt(distance/.04f);i++) player.Move(new Vector3(0,-.02f,.04f));
        }

        private static void Measure()
        {
            if(Time.frameCount==lastFrame){EditorApplication.QueuePlayerLoopUpdate();return;}
            lastFrame=Time.frameCount;
            try
            {
                camera.fieldOfView=60;
                var eye=new Vector3(-5+Mathf.Max(0,frames-120)*.08f,1.65f,-4);
                camera.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(new Vector3(0,-.12f,1)));
                camera.Render();
                if (frames >= 120)
                    Metrics.Add(FormattableString.Invariant($"{frames-120};{Time.unscaledDeltaTime*1000:F3};{main.LastValue*.000001:F3};{draws.LastValue};{triangles.LastValue}"));
                if(++frames>=210)
                {
                    File.WriteAllLines(Path.Combine(Evidence,"rendimiento.csv"),Metrics);
                    File.WriteAllText(Path.Combine(Evidence,"equipo.txt"),$"Unity {Application.unityVersion} {Pipeline}\n{SystemInfo.processorType}\n{SystemInfo.graphicsDeviceName} / {SystemInfo.graphicsDeviceType}\n1280x960; Play Mode; 120 instancias; CPU de editor; GPU no medida\n");
                    Capture("patio-vereda");Finish(null);return;
                }
                EditorApplication.QueuePlayerLoopUpdate();
            }
            catch(Exception error){Finish(error);}
        }

        private static void Capture(string name)
        {
            var old=RenderTexture.active;
            var image=new Texture2D(target.width,target.height,TextureFormat.RGB24,false);
            try
            {
                for(int i=0;i<3;i++) camera.Render();
                RenderTexture.active=target;
                image.ReadPixels(new Rect(0,0,target.width,target.height),0,0);image.Apply();
                File.WriteAllBytes(Path.Combine(Evidence,name+".png"),image.EncodeToPNG());
            }
            finally{RenderTexture.active=old;Object.DestroyImmediate(image);}
        }

        private static void Finish(Exception error)
        {
            SessionState.EraseBool(Key);EditorApplication.update-=Measure;
            main.Dispose();draws.Dispose();triangles.Dispose();
            if(camera != null) camera.targetTexture=null;
            if(target != null) Object.DestroyImmediate(target);
            if(error != null) Debug.LogException(error);
            if(Application.isBatchMode) EditorApplication.Exit(error==null ? 0:1);
            else EditorApplication.ExitPlaymode();
        }

        private static void Require(bool condition,string message)
        { if(!condition)throw new InvalidDataException("Ambientación · "+message); }
    }
}
