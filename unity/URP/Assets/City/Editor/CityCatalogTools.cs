using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace CityCatalog.Editor
{
    [Serializable] public sealed class Catalog { public Entry[] assets; }
    [Serializable] public sealed class Entry
    {
        public string id, name, category, description, status, fbx, thumbnail, interaction;
        public bool interactive;
        public float[] dimensions;
        public int triangleCount;
        public MaterialProfile[] materialProfiles;
        public VehicleFinishEntry[] vehicleFinishes;
    }
    [Serializable] public sealed class VehicleFinishEntry { public string id, label, slug; }
    [Serializable] public sealed class MaterialProfile
    {
        public string name, slug;
        public float[] color, emission;
        public float roughness, metallic, emissionStrength;
        public bool textured, transparent, doubleSided, alphaClip;
        public TextureSet textures;
    }
    [Serializable] public sealed class TextureSet
    {
        public string baseColor, normal, maskMap, metallicSmoothness, aO;
    }

    public static class CityCatalogTools
    {
        private const string ProductionRoot = "Assets/City/Generated";
        private static string Root => previewDirectory == null ? ProductionRoot : ProductionRoot + "/ReferenceVehiclePilot";
        private static string previewDirectory;
        private static string Workspace => Path.GetFullPath(Path.Combine(Application.dataPath, "../../.."));
        private static string CatalogDir => Path.Combine(Workspace, "Catalogo");
        private static string Manifest => Path.Combine(previewDirectory ?? CatalogDir, "manifest.json");

        public static void ImportReferenceVehiclePilot()
        {
            string path = Environment.GetEnvironmentVariable("CITY_VEHICLE_PREVIEW");
            if (string.IsNullOrWhiteSpace(path))
                throw new InvalidDataException("CITY_VEHICLE_PREVIEW debe apuntar a la carpeta del piloto.");
            previewDirectory = Path.GetFullPath(path);
            try
            {
                Import(createScene: false);
                var preview = JsonUtility.FromJson<Catalog>(File.ReadAllText(Manifest));
                CityCatalogValidation.ValidateSelection(preview.assets.Select(entry => entry.id).ToHashSet(), Root);
            }
            finally { previewDirectory = null; }
        }

        private static string ModelSource(Entry entry, string file) => previewDirectory == null
            ? Path.Combine(CatalogDir, "assets", entry.id, file)
            : Path.Combine(previewDirectory, entry.id, file);

        [MenuItem("Ciudad/Importar catálogo y crear escena")]
        public static void ImportCatalog() => Import(createScene: true);

        [MenuItem("Ciudad/Importar prefabs del catálogo")]
        public static void ImportPrefabs() => Import(createScene: false);

        public static void ImportPrefabsAndValidatePhysics()
        {
            ImportPrefabs();
            CityCatalogValidation.ValidatePhysics();
        }

        private static void Import(bool createScene)
        {
            if (!File.Exists(Manifest)) throw new FileNotFoundException("Falta el manifiesto", Manifest);
            var catalog = JsonUtility.FromJson<Catalog>(File.ReadAllText(Manifest));
            if (catalog?.assets == null) throw new InvalidDataException("El manifiesto debe contener assets.");
            var selected = (Environment.GetEnvironmentVariable("CITY_ASSET_IDS") ?? "")
                .Split(',').Select(id => id.Trim()).Where(id => id.Length > 0).ToHashSet();
            var entries = selected.Count == 0 ? catalog.assets : catalog.assets.Where(entry => selected.Contains(entry.id)).ToArray();
            if (selected.Count > 0 && (entries.Length != selected.Count ||
                entries.Any(entry => !File.Exists(ModelSource(entry, "model.fbx")))))
                throw new InvalidDataException("CITY_ASSET_IDS debe contener IDs de modelos exportados.");
            Directory.CreateDirectory(Root);
            Directory.CreateDirectory(Root + "/Models");
            Directory.CreateDirectory(Root + "/Prefabs");
            Directory.CreateDirectory(Root + "/Controllers");
            Directory.CreateDirectory(Root + "/Thumbnails");
            Directory.CreateDirectory(Root + "/Materials");
            File.Copy(Manifest, Root + "/manifest.json", true);
            AssetDatabase.Refresh();
            if (previewDirectory == null) ConfigurePipeline();
            processed.Clear();
            int imported = 0;
            var preview = EditorSceneManager.NewPreviewScene();
            try
            {
                foreach (Entry entry in entries)
                {
                    string source = ModelSource(entry, "model.fbx");
                    if (!File.Exists(source)) continue;
                    string model = Root + "/Models/" + entry.id + ".fbx";
                    if (CopyIfChanged(source, model) || AssetImporter.GetAtPath(model) == null)
                        AssetDatabase.ImportAsset(model, ImportAssetOptions.ForceSynchronousImport);
                    string image = ModelSource(entry, "thumbnail.png");
                    if (File.Exists(image)) CopyIfChanged(image, Root + "/Thumbnails/" + entry.id + ".png");
                    var importer = (ModelImporter)AssetImporter.GetAtPath(model);
                    // Evita desenvolver UV2 en las mallas más pesadas (por ejemplo, árboles fotoescaneados).
                    // Los vehículos con acabados intercambiables usan sondas en vez de lightmaps estáticos.
                    bool lightmapUV = entry.triangleCount <= 150000 && !(entry.vehicleFinishes?.Length > 0);
                    if (importer.animationType != ModelImporterAnimationType.Generic || !importer.importAnimation ||
                        importer.generateSecondaryUV != lightmapUV || importer.importNormals != ModelImporterNormals.Import ||
                        !importer.useFileScale || importer.globalScale != 1f)
                    {
                        importer.animationType = ModelImporterAnimationType.Generic;
                        importer.importAnimation = true;
                        importer.generateSecondaryUV = lightmapUV;
                        importer.importNormals = ModelImporterNormals.Import;
                        importer.useFileScale = true;
                        importer.globalScale = 1f;
                        importer.SaveAndReimport();
                    }
                    CreatePrefab(entry, model, preview);
                    imported++;
                    if (imported % 25 == 0) Debug.Log($"Ciudad: {imported} prefabs generados ({entry.id}).");
                }
            }
            finally { EditorSceneManager.ClosePreviewScene(preview); }
            if (createScene && (selected.Count == 0 || !File.Exists(Root + "/EscenaPiloto.unity"))) CreateScene();
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log($"Ciudad: {imported} modelos importados de {catalog.assets.Length} entradas.");
        }

        private static bool CopyIfChanged(string source, string target)
        {
            var from = new FileInfo(source);
            var to = new FileInfo(target);
            if (to.Exists && from.Length == to.Length && from.LastWriteTimeUtc == to.LastWriteTimeUtc) return false;
            File.Copy(source, target, true);
            return true;
        }

        public static void ImportAndValidate()
        {
            ImportCatalog();
            CityCatalogValidation.Validate();
            CityCatalogCapture.Capture();
        }

        private static void CreatePrefab(Entry entry, string modelPath, UnityEngine.SceneManagement.Scene preview)
        {
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(modelPath);
            if (model == null) throw new InvalidDataException("Modelo no importado: " + entry.id);
            var root = (GameObject)PrefabUtility.InstantiatePrefab(model, preview);
            root.name = entry.id + " " + entry.name;
            foreach (var renderer in root.GetComponentsInChildren<MeshRenderer>())
            {
                var filter = renderer.GetComponent<MeshFilter>();
                if (filter == null || filter.sharedMesh == null) continue;
                renderer.sharedMaterials = renderer.sharedMaterials.Select(m => ConvertMaterial(m, entry)).ToArray();
            }
            CityCatalogPhysics.Configure(root, entry);
            ConfigureLods(root, CityCatalogPhysics.IsVegetation(entry) || CityCatalogPhysics.UsesDressingRendering(entry.id));
            if (entry.interaction == "aether")
                ConfigureAether(root);
            else if (HasVehicleLights(entry.id))
                ConfigureVehicleLights(root);
            if (entry.vehicleFinishes?.Length > 0)
                ConfigureVehicleFinishes(root, entry);
            if (entry.interaction == "linterna")
            {
                var lenses = root.GetComponentsInChildren<MeshRenderer>()
                    .Where(renderer => renderer.name.StartsWith("LinternaLente_LOD", StringComparison.Ordinal)).ToArray();
                var color = entry.id == "city-659" ? new Color(.08f, 1f, .23f) : new Color(1f, .048f, .022f);
                string lensPath = Root + "/Materials/" + entry.id + "-linterna.mat";
                if (lenses.Length != 3) throw new InvalidDataException("Faltan lentes por LOD: " + entry.id);
                var lens = AssetDatabase.LoadAssetAtPath<Material>(lensPath);
                if (lens == null)
                {
                    lens = new Material(lenses[0].sharedMaterial);
                    AssetDatabase.CreateAsset(lens, lensPath);
                }
                lens.CopyPropertiesFromMaterial(lenses[0].sharedMaterial);
                if (IsHdrp)
                {
                    lens.SetColor("_EmissiveColor", color * 250f);
                    lens.SetColor("_EmissiveColorLDR", color);
                }
                else
                {
                    lens.SetColor("_EmissionColor", color * 2.5f);
                    lens.EnableKeyword("_EMISSION");
                }
                EditorUtility.SetDirty(lens);
                foreach (var renderer in lenses) renderer.sharedMaterial = lens;
                root.AddComponent<CityBeacon>().Configure(lenses, color);
            }
            else if (entry.interactive && entry.interaction != "aether")
            {
                AnimationClip clip = AssetDatabase.LoadAllAssetsAtPath(modelPath).OfType<AnimationClip>()
                    .Where(c => !c.name.StartsWith("__preview__", StringComparison.Ordinal)).OrderByDescending(c => c.length).FirstOrDefault();
                if (clip == null) Debug.LogWarning("Falta animación para " + entry.id);
                else
                {
                    string path = Root + "/Controllers/" + entry.id + ".controller";
                    var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
                    if (controller == null) controller = AnimatorController.CreateAnimatorControllerAtPath(path);
                    var machine = controller.layers[0].stateMachine;
                    var state = machine.states.Select(s => s.state).FirstOrDefault(s => s.name == "Motion");
                    if (state == null) state = machine.AddState("Motion");
                    state.motion = clip;
                    EditorUtility.SetDirty(state);
                    // Unity redefine == null en sus objetos: "??" no sirve para componentes ausentes.
                    var animator = root.GetComponent<Animator>();
                    if (animator == null) animator = root.AddComponent<Animator>();
                    animator.runtimeAnimatorController = controller;
                    var moving = AnimationUtility.GetCurveBindings(clip)
                        .Where(binding => binding.type == typeof(Transform) && Varies(clip, binding))
                        .Select(binding => string.IsNullOrEmpty(binding.path) ? root.transform : root.transform.Find(binding.path))
                        .Where(target => target != null)
                        .SelectMany(target => target.GetComponentsInChildren<Collider>())
                        .Distinct().ToArray();
                    root.AddComponent<CityInteraction>().Configure(moving, Mathf.Max(clip.length * 0.5f, 0.01f));
                    if (moving.Length == 0) Debug.LogWarning("Sin colisionadores móviles identificados para " + entry.id);
                }
            }
            PrefabUtility.SaveAsPrefabAsset(root, Root + "/Prefabs/" + entry.id + ".prefab", out bool saved);
            UnityEngine.Object.DestroyImmediate(root);
            if (!saved) throw new IOException("No se pudo guardar el prefab: " + entry.id);
        }

        internal static bool HasVehicleLights(string id) =>
            id is "city-225" or "city-226" or "city-227" or "city-228" or
                  "city-275" or "city-276" or "city-277" or "city-278" or
                  "city-279" or "city-280" or "city-281" or "city-282" or "city-283" or
                  "city-284" or "city-287" or "city-288" or "city-299" or "city-314" or
                  "city-371" or "city-372" or "city-373" or "city-374" or "city-375" or
                  "city-376" or "city-377" or "city-378" or "city-379" or "city-658" or
                  "city-671" or "city-672" or "city-673" or "city-674" or "city-675";

        private static void ConfigureAether(GameObject root)
        {
            var transforms = root.GetComponentsInChildren<Transform>();
            var renderers = root.GetComponentsInChildren<MeshRenderer>();
            var corners = Enum.GetNames(typeof(CityAether.Corner));
            Transform Pivot(string name) => transforms.Single(t => t.name == name);
            MeshRenderer Surface(string name) => renderers.Single(r => r.name == name + "_LOD0");
            Vector3 front = (Pivot("AetherWheelFrontLeft").position - Pivot("AetherWheelRearLeft").position).normalized;
            Vector3 up = root.transform.up;
            Vector3 right = Vector3.Cross(up, front).normalized;
            CityAether.Joint Joint(string name, Vector3 axis, BoxCollider collider = null)
            {
                var joint = Pivot(name);
                return new CityAether.Joint { pivot = joint, axis = joint.InverseTransformDirection(axis), collider = collider };
            }
            var doors = corners.Select(corner =>
            {
                string name = "AetherDoor" + corner;
                var hinge = Pivot(name);
                var collider = hinge.gameObject.AddComponent<BoxCollider>();
                var skin = Surface("AetherDoorSkin" + corner);
                var glass = hinge.GetComponentsInChildren<MeshRenderer>().Single(renderer =>
                    renderer.name.StartsWith("Ventanilla lateral curva", StringComparison.Ordinal) && renderer.name.EndsWith("_LOD0"));
                var bounds = new Bounds(hinge.InverseTransformPoint(skin.bounds.center), Vector3.zero);
                foreach (var part in new[] { skin, glass })
                {
                    var meshBounds = part.GetComponent<MeshFilter>().sharedMesh.bounds;
                    foreach (int x in new[] { -1, 1 })
                        foreach (int y in new[] { -1, 1 })
                            foreach (int z in new[] { -1, 1 })
                                bounds.Encapsulate(hinge.InverseTransformPoint(part.transform.TransformPoint(meshBounds.center +
                                    Vector3.Scale(meshBounds.extents, new Vector3(x, y, z)))));
                }
                collider.center = bounds.center;
                collider.size = bounds.size;
                float direction = Vector3.Dot(Vector3.Cross(up, -front), hinge.position - root.transform.position);
                return Joint(name, up * Mathf.Sign(direction), collider);
            }).ToArray();
            var wheels = corners.Select(corner => Joint("AetherWheel" + corner, right)).ToArray();
            var steering = corners.Take(2).Select(corner => Joint("AetherSteer" + corner, up)).ToArray();

            string emission = IsHdrp ? "_EmissiveColor" : "_EmissionColor";
            var channels = new[]
            {
                ("Head", CityAether.Channel.Headlights), ("Tail", CityAether.Channel.Headlights),
                ("Brake", CityAether.Channel.Brake), ("Reverse", CityAether.Channel.Reverse),
                ("TurnFront", CityAether.Channel.LeftSignal), ("TurnRear", CityAether.Channel.LeftSignal),
            };
            var lenses = (from channel in channels
                          from side in new[] { "Left", "Right" }
                          from lod in Enumerable.Range(0, 3)
                          let lensName = $"Aether{channel.Item1}{side}_LOD{lod}"
                          let renderer = renderers.Single(r => r.name == lensName)
                          let authored = renderer.sharedMaterial.GetColor(emission)
                          let intensity = channel.Item1 switch
                          {
                              "Head" => IsHdrp ? 140f : 2.6f,
                              "Tail" => IsHdrp ? 24f : .65f,
                              "Brake" => IsHdrp ? 90f : 2.2f,
                              "Reverse" => IsHdrp ? 85f : 2.0f,
                              _ => IsHdrp ? 100f : 2.4f,
                          }
                          let color = authored * (intensity / Mathf.Max(.001f, authored.maxColorComponent))
                          select new CityAether.Lens
                          {
                              renderer = renderer, slot = 0, emission = color,
                              channel = channel.Item2 == CityAether.Channel.LeftSignal && side == "Right"
                                  ? CityAether.Channel.RightSignal : channel.Item2,
                          }).ToArray();
            if (lenses.Any(lens => lens.emission.maxColorComponent <= .001f))
                throw new InvalidDataException("El Aether tiene una óptica sin emisión configurada.");
            var beams = new[] { "Left", "Right" }.Select(side =>
            {
                var beam = new GameObject("AetherBeam" + side).AddComponent<Light>();
                beam.transform.SetParent(root.transform, false);
                beam.transform.SetPositionAndRotation(Surface("AetherHead" + side).bounds.center + front * .025f,
                    Quaternion.LookRotation(front - up * .070f, up));
                beam.type = LightType.Spot;
                beam.range = 24f;
                beam.spotAngle = 47f;
                beam.innerSpotAngle = 24f;
                beam.intensity = IsHdrp ? 1350f : 4f;
                beam.enabled = false;
                return beam;
            }).ToArray();
            root.AddComponent<CityAether>().Configure(doors, wheels, steering, lenses, beams, emission);
        }

        private static void ConfigureVehicleLights(GameObject root)
        {
            string emission = IsHdrp ? "_EmissiveColor" : "_EmissionColor";
            var targets = root.GetComponentsInChildren<MeshRenderer>()
                .Where(renderer => IsVehicleLens(renderer.name))
                .SelectMany(renderer => renderer.sharedMaterials
                    .Select((material, slot) => (material, slot))
                    .Where(item => item.material != null && item.material.HasProperty(emission) &&
                        item.material.GetColor(emission).maxColorComponent > 0.001f)
                    .Select(item => new CityVehicleLights.Lens
                    {
                        renderer = renderer,
                        slot = item.slot,
                        emissionProperty = emission,
                        emission = item.material.GetColor(emission)
                    })).ToArray();
            if (targets.Length == 0)
                throw new InvalidDataException("Faltan materiales emisivos en " + root.name);
            root.AddComponent<CityVehicleLights>().Configure(targets);
        }

        private static bool IsVehicleLens(string name) =>
            name.StartsWith("Faro", StringComparison.Ordinal) ||
            name.StartsWith("Cristal de óptica", StringComparison.Ordinal) ||
            name.StartsWith("Vidrio de faro", StringComparison.Ordinal) ||
            name.StartsWith("Piloto", StringComparison.Ordinal) ||
            name.StartsWith("Luz trasera", StringComparison.Ordinal) ||
            name.StartsWith("Luz de navegación", StringComparison.Ordinal) ||
            name.StartsWith("Baliza", StringComparison.Ordinal) ||
            name.StartsWith("Barra de luces", StringComparison.Ordinal);

        private static bool Varies(AnimationClip clip, EditorCurveBinding binding)
        {
            var curve = AnimationUtility.GetEditorCurve(clip, binding);
            if (curve == null || curve.length < 2) return false;
            float first = curve.keys[0].value;
            return curve.keys.Any(key => Mathf.Abs(key.value - first) > 0.0001f);
        }

        private static bool IsHdrp => GraphicsSettings.defaultRenderPipeline != null && GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD");
        private static readonly System.Collections.Generic.HashSet<string> processed = new System.Collections.Generic.HashSet<string>();

        private static void ConfigureLods(GameObject root, bool crossFade)
        {
            var renderers = root.GetComponentsInChildren<MeshRenderer>();
            // Calcos de suciedad de fachada (paso 45): translúcidos a 6 mm del muro; sin sombra propia ni sondas.
            foreach (var decal in renderers.Where(r => r.gameObject.name.StartsWith("Suciedad", System.StringComparison.Ordinal)))
            {
                decal.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                decal.allowOcclusionWhenDynamic = false;
            }
            Renderer[] Level(int i) => renderers.Where(r => r.gameObject.name.EndsWith("_LOD" + i)).Cast<Renderer>().ToArray();
            var lod0 = Level(0);
            if (lod0.Length == 0) return;
            var group = root.GetComponent<LODGroup>();
            if (group == null) group = root.AddComponent<LODGroup>();
            var lods = new[] { new LOD(0.45f, lod0), new LOD(0.15f, Level(1)), new LOD(0.02f, Level(2)) };
            if (crossFade)
            {
                group.fadeMode = LODFadeMode.CrossFade;
                for (int i = 0; i < lods.Length; i++) lods[i].fadeTransitionWidth = 0.10f;
            }
            group.SetLODs(lods);
            group.RecalculateBounds();
        }

        private static Texture2D ImportTexture(string relative, bool color, bool normal, bool preserveAlpha = false)
        {
            if (string.IsNullOrEmpty(relative)) return null;
            string source = Path.Combine(CatalogDir, relative);
            if (!File.Exists(source)) { Debug.LogError("Falta textura " + source); return null; }
            string target = Root + "/" + relative.Replace('\\', '/');
            Directory.CreateDirectory(Path.GetDirectoryName(target));
            if (CopyIfChanged(source, target) || AssetImporter.GetAtPath(target) == null)
                AssetDatabase.ImportAsset(target, ImportAssetOptions.ForceSynchronousImport);
            var importer = (TextureImporter)AssetImporter.GetAtPath(target);
            var type = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            if (importer.textureType != type || importer.sRGBTexture != color || importer.maxTextureSize != 4096 ||
                !importer.mipmapEnabled || importer.anisoLevel != 8 || importer.textureCompression != TextureImporterCompression.CompressedHQ ||
                (preserveAlpha && (!importer.mipMapsPreserveCoverage || importer.alphaTestReferenceValue != 0.5f)))
            {
                importer.textureType = type;
                importer.sRGBTexture = color;
                importer.maxTextureSize = 4096;
                importer.mipmapEnabled = true;
                importer.anisoLevel = 8;
                importer.textureCompression = TextureImporterCompression.CompressedHQ;
                if (preserveAlpha)
                {
                    importer.mipMapsPreserveCoverage = true;
                    importer.alphaTestReferenceValue = 0.5f;
                }
                importer.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(target);
        }

        private static void ConfigureVehicleFinishes(GameObject root, Entry entry)
        {
            var options = entry.vehicleFinishes.Select(finish =>
            {
                var profile = entry.materialProfiles?.FirstOrDefault(p => p.slug == finish.slug);
                if (profile == null) throw new InvalidDataException($"Falta perfil de acabado {finish.slug} en {entry.id}.");
                return new CityVehicleFinish.Finish
                {
                    id = finish.id, label = finish.label, material = ConvertMaterial(profile.name, profile),
                };
            }).ToArray();
            var slots = root.GetComponentsInChildren<MeshRenderer>(true)
                .SelectMany(renderer => renderer.sharedMaterials.Select((material, index) => (material, index))
                    .Where(slot => slot.material == options[0].material)
                    .Select(slot => new CityVehicleFinish.Slot { renderer = renderer, index = slot.index })).ToArray();
            var finishes = root.AddComponent<CityVehicleFinish>();
            finishes.Configure(options, slots);
            if (!finishes.IsConfigured) throw new InvalidDataException($"Acabados sin asignar en {entry.id}.");
        }

        private static Material ConvertMaterial(Material original, Entry entry)
        {
            if (original == null) return null;
            var profile = entry.materialProfiles?.FirstOrDefault(p => p.name == original.name);
            return ConvertMaterial(original.name, profile, original, entry);
        }

        private static Material ConvertMaterial(string name, MaterialProfile profile, Material original = null, Entry entry = null)
        {
            string key = !string.IsNullOrEmpty(profile?.slug) ? profile.slug : entry?.id + "_" + name;
            string safe = string.Concat(key.Select(c => char.IsLetterOrDigit(c) || c == '_' ? c : '_'));
            // Un material por slug, compartido por todos los assets que lo usan.
            string path = Root + "/Materials/" + safe + ".mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material != null && processed.Contains(path)) return material;
            var shader = Shader.Find(IsHdrp ? "HDRP/Lit" : "Universal Render Pipeline/Lit");
            if (shader == null) { Debug.LogError("Shader de pipeline no disponible para " + name); return original; }
            if (material == null)
            {
                material = new Material(shader) { name = profile?.name ?? name };
                AssetDatabase.CreateAsset(material, path);
            }
            material.shader = shader;
            processed.Add(path);
            if (profile == null) { EditorUtility.SetDirty(material); return material; }
            var color = profile.color?.Length >= 4 ? new Color(profile.color[0], profile.color[1], profile.color[2], profile.color[3]) : Color.white;
            if (profile.textured && profile.textures != null)
            {
                var baseMap = ImportTexture(profile.textures.baseColor, true, false,
                    profile.alphaClip && entry != null && (CityCatalogPhysics.IsVegetation(entry) || CityCatalogPhysics.UsesDressingRendering(entry.id)));
                var normalMap = ImportTexture(profile.textures.normal, false, true);
                if (IsHdrp)
                {
                    material.SetTexture("_BaseColorMap", baseMap);
                    material.SetColor("_BaseColor", Color.white);
                    material.SetTexture("_NormalMap", normalMap);
                    material.SetTexture("_MaskMap", ImportTexture(profile.textures.maskMap, false, false));
                    material.SetFloat("_MetallicRemapMin", 0); material.SetFloat("_MetallicRemapMax", 1);
                    material.SetFloat("_SmoothnessRemapMin", 0); material.SetFloat("_SmoothnessRemapMax", 1);
                    material.SetFloat("_AORemapMin", 0); material.SetFloat("_AORemapMax", 1);
                }
                else
                {
                    material.SetTexture("_BaseMap", baseMap);
                    material.SetColor("_BaseColor", Color.white);
                    material.SetTexture("_BumpMap", normalMap);
                    material.EnableKeyword("_NORMALMAP");
                    material.SetTexture("_MetallicGlossMap", ImportTexture(profile.textures.metallicSmoothness, false, false));
                    material.EnableKeyword("_METALLICSPECGLOSSMAP");
                    material.SetFloat("_Smoothness", 1f);
                    material.SetFloat("_SmoothnessTextureChannel", 0);
                    material.SetTexture("_OcclusionMap", ImportTexture(profile.textures.aO, false, false));
                    material.EnableKeyword("_OCCLUSIONMAP");
                }
            }
            else
            {
                material.SetColor("_BaseColor", color);
                if (material.HasProperty("_Metallic")) material.SetFloat("_Metallic", profile.metallic);
                if (material.HasProperty("_Smoothness")) material.SetFloat("_Smoothness", 1f - profile.roughness);
            }
            if (profile.transparent)
            {
                if (IsHdrp) { material.SetFloat("_SurfaceType", 1); material.SetFloat("_BlendMode", 0); }
                else
                {
                    material.SetFloat("_Surface", 1); material.SetFloat("_Blend", 0);
                    material.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha); material.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                    material.SetFloat("_ZWrite", 0);
                    material.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                    material.renderQueue = (int)RenderQueue.Transparent;
                }
            }
            if (profile.alphaClip)
            {
                // Hojas y follaje fotoescaneados: recorte alfa (canal A del color base).
                if (IsHdrp) { material.SetFloat("_AlphaCutoffEnable", 1); material.SetFloat("_AlphaCutoff", 0.5f); }
                else
                {
                    material.SetFloat("_AlphaClip", 1); material.SetFloat("_Cutoff", 0.5f);
                    material.EnableKeyword("_ALPHATEST_ON");
                    material.renderQueue = (int)RenderQueue.AlphaTest;
                }
            }
            if (profile.doubleSided)
            {
                if (IsHdrp) material.SetFloat("_DoubleSidedEnable", 1);
                else material.SetFloat("_Cull", (float)CullMode.Off);
            }
            if (profile.emission?.Length >= 3 && profile.emissionStrength > 0)
            {
                var emission = new Color(profile.emission[0], profile.emission[1], profile.emission[2]);
                if (IsHdrp) { material.SetColor("_EmissiveColor", emission * profile.emissionStrength * 400f); material.SetColor("_EmissiveColorLDR", emission); }
                else { material.SetColor("_EmissionColor", emission * profile.emissionStrength); material.EnableKeyword("_EMISSION"); }
            }
#if CITY_HDRP
            UnityEditor.Rendering.HighDefinition.HDShaderUtils.ResetMaterialKeywords(material);
#endif
            EditorUtility.SetDirty(material);
            return material;
        }

        private static void ConfigurePipeline()
        {
            PlayerSettings.colorSpace = ColorSpace.Linear;
            string pipelinePath = Root + "/Pipeline.asset";
            var pipeline = AssetDatabase.LoadAssetAtPath<RenderPipelineAsset>(pipelinePath);
            if (pipeline == null)
            {
#if CITY_HDRP
                pipeline = ScriptableObject.CreateInstance<UnityEngine.Rendering.HighDefinition.HDRenderPipelineAsset>();
#else
                var renderer = ScriptableObject.CreateInstance<UnityEngine.Rendering.Universal.UniversalRendererData>();
                AssetDatabase.CreateAsset(renderer, Root + "/Renderer.asset");
                pipeline = UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset.Create(renderer);
#endif
                AssetDatabase.CreateAsset(pipeline, pipelinePath);
            }
            GraphicsSettings.defaultRenderPipeline = pipeline;
            QualitySettings.renderPipeline = pipeline;
        }

        // La escena piloto (distribución de la casa y control de superposiciones) vive en CityCatalogScene.cs.
        private static void CreateScene() => CityCatalogScene.Create();
    }

    public sealed class CityCatalogWindow : EditorWindow
    {
        private const int PageSize = 25;
        private const string Generated = "Assets/City/Generated";
        private Catalog catalog;
        private System.Collections.Generic.HashSet<string> prefabIds;
        private string query = "";
        private int page;
        private Vector2 scroll;
        [MenuItem("Ciudad/Buscar catálogo")]
        public static void Open() => GetWindow<CityCatalogWindow>("Catálogo ciudad");
        private void OnEnable()
        {
            var manifest = AssetDatabase.LoadAssetAtPath<TextAsset>(Generated + "/manifest.json");
            catalog = manifest != null ? JsonUtility.FromJson<Catalog>(manifest.text) : null;
            prefabIds = AssetDatabase.IsValidFolder(Generated + "/Prefabs") ?
                AssetDatabase.FindAssets("t:Prefab", new[] { Generated + "/Prefabs" })
                    .Select(guid => Path.GetFileNameWithoutExtension(AssetDatabase.GUIDToAssetPath(guid))).ToHashSet() : new();
        }
        private void OnFocus() => OnEnable();

        private void OnGUI()
        {
            string search = EditorGUILayout.TextField("Buscar", query);
            if (search != query) { query = search; page = 0; scroll = Vector2.zero; }
            if (GUILayout.Button("Actualizar catálogo")) OnEnable();
            if (catalog?.assets == null) { EditorGUILayout.HelpBox("Ejecutá Ciudad > Importar prefabs del catálogo.", MessageType.Info); return; }
            int available = catalog.assets.Count(entry => prefabIds.Contains(entry.id));
            EditorGUILayout.LabelField($"{available} prefabs disponibles · {catalog.assets.Length - available} pendientes");
            var matches = catalog.assets.Where(entry => (entry.name + " " + entry.category + " " + entry.id)
                .IndexOf(query.Trim(), StringComparison.OrdinalIgnoreCase) >= 0).ToArray();
            if (matches.Length == 0) { EditorGUILayout.LabelField("No se encontraron objetos."); return; }
            int pages = (matches.Length + PageSize - 1) / PageSize;
            page = Mathf.Clamp(page, 0, pages - 1);
            using (new EditorGUILayout.HorizontalScope())
            {
                using (new EditorGUI.DisabledScope(page == 0))
                    if (GUILayout.Button("Anterior")) { page--; scroll = Vector2.zero; }
                GUILayout.Label($"{page + 1} / {pages}");
                using (new EditorGUI.DisabledScope(page >= pages - 1))
                    if (GUILayout.Button("Siguiente")) { page++; scroll = Vector2.zero; }
            }
            scroll = EditorGUILayout.BeginScrollView(scroll);
            foreach (Entry entry in matches.Skip(page * PageSize).Take(PageSize))
            {
                EditorGUILayout.BeginHorizontal("box");
                var thumb = AssetDatabase.LoadAssetAtPath<Texture2D>(Generated + "/Thumbnails/" + entry.id + ".png");
                GUILayout.Box(thumb != null ? thumb : Texture2D.grayTexture, GUILayout.Width(70), GUILayout.Height(70));
                EditorGUILayout.BeginVertical();
                EditorGUILayout.LabelField(entry.id + " · " + entry.name, EditorStyles.boldLabel);
                var prefab = prefabIds.Contains(entry.id) ?
                    AssetDatabase.LoadAssetAtPath<GameObject>(Generated + "/Prefabs/" + entry.id + ".prefab") : null;
                var body = prefab != null ? prefab.GetComponent<Rigidbody>() : null;
                string state = prefab == null ? (entry.status == "pendiente" ? "Sin modelo" : "Prefab pendiente de importar") :
                    body != null ? $"Empujable · {body.mass:0.##} kg" : "Fijo";
                EditorGUILayout.LabelField(entry.category + " · " + state);
                EditorGUILayout.LabelField(entry.description, EditorStyles.wordWrappedLabel);
                if (prefab != null && GUILayout.Button("Localizar prefab")) { Selection.activeObject = prefab; EditorGUIUtility.PingObject(prefab); }
                EditorGUILayout.EndVertical();
                EditorGUILayout.EndHorizontal();
            }
            EditorGUILayout.EndScrollView();
        }
    }
}
