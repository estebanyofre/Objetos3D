using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace CityCatalog.Editor
{
    // Control U1 de Catalogo/registro/CRITERIOS-AAA.md: inspecciona cada prefab generado y escribe un informe JSON.
    public static class CityCatalogValidation
    {
        private const string Root = "Assets/City/Generated";

        private static string F(float v) => v.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture);

        [MenuItem("Ciudad/Validar física del catálogo")]
        public static void ValidatePhysics() => ValidatePhysicsSelection(null);

        internal static void ValidatePhysicsSelection(HashSet<string> ids)
        {
            string catalogDir = Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Catalogo"));
            var catalog = JsonUtility.FromJson<Catalog>(File.ReadAllText(Path.Combine(catalogDir, "manifest.json")));
            var problems = new List<string>();
            var report = new List<string> { "id;estado;cajas;mallas;capsulas;masaKg;resultado" };
            int available = 0, pushable = 0, pending = 0;
            foreach (var entry in catalog.assets.Where(entry => ids == null || ids.Contains(entry.id)))
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/{entry.id}.prefab");
                bool exported = File.Exists(Path.Combine(catalogDir, "assets", entry.id, "model.fbx"));
                if (!exported && prefab == null)
                {
                    pending++;
                    report.Add($"{entry.id};sin modelo;;;;;");
                    continue;
                }
                if (exported != (prefab != null))
                {
                    string reason = exported ? "falta prefab" : "prefab sin modelo fuente";
                    problems.Add($"{entry.id}: {reason}");
                    report.Add($"{entry.id};{reason};;;;;error");
                    continue;
                }
                available++;
                var colliders = prefab.GetComponentsInChildren<Collider>(true);
                var bodies = prefab.GetComponentsInChildren<Rigidbody>(true);
                var body = prefab.GetComponent<Rigidbody>();
                float expectedMass = CityCatalogPhysics.MassKg(entry);
                if (body != null) pushable++;
                bool bodyOk = expectedMass == 0f ? bodies.Length == 0 :
                    bodies.Length == 1 && body != null && !body.isKinematic && body.useGravity &&
                    body.detectCollisions && Mathf.Approximately(body.mass, expectedMass);
                bool collidersOk = colliders.Length > 0 && colliders.All(c => c.enabled && !c.isTrigger &&
                    !CityCatalogPhysics.IsLowerLod(c.name) && (c switch
                    {
                        BoxCollider box => box.size.x > 0f && box.size.y > 0f && box.size.z > 0f,
                        MeshCollider mesh => mesh.sharedMesh != null && (body == null || mesh.convex),
                        CapsuleCollider capsule => capsule.radius > 0f && capsule.height >= capsule.radius * 2f,
                        _ => false,
                    }));
                if (CityCatalogPhysics.IsSurfaceDressing(entry.id))
                    collidersOk = colliders.Length == 0 && bodies.Length == 0;
                if (!bodyOk || !collidersOk)
                    problems.Add($"{entry.id}: colisión válida={collidersOk}, masa y Rigidbody válidos={bodyOk}");
                report.Add(string.Join(";", entry.id, CityCatalogPhysics.IsSurfaceDressing(entry.id) ? "decoración sin colisión" : body != null ? "empujable" : "fijo",
                    colliders.OfType<BoxCollider>().Count(), colliders.OfType<MeshCollider>().Count(), colliders.OfType<CapsuleCollider>().Count(),
                    body != null ? body.mass.ToString("0.###", CultureInfo.InvariantCulture) : "",
                    bodyOk && collidersOk ? "ok" : "error"));
            }
            string pipeline = GraphicsSettings.defaultRenderPipeline != null && GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD") ? "HDRP" : "URP";
            string folder = Path.Combine(catalogDir, "registro/evidencias", Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "prefabs-fisica-unity");
            Directory.CreateDirectory(folder);
            File.WriteAllLines(Path.Combine(folder, $"fisica-{pipeline}.csv"), report);
            Debug.Log($"Ciudad: física {pipeline}: {available} prefabs, {pushable} empujables, {pending} sin modelo, {problems.Count} errores.");
            if (problems.Count > 0) throw new InvalidDataException(string.Join("\n", problems));
        }

        [MenuItem("Ciudad/Validar prefabs")]
        public static void Validate() => ValidateSelection(null);

        internal static void ValidateSelection(HashSet<string> ids, string assetRoot = Root)
        {
            string pipeline = GraphicsSettings.defaultRenderPipeline != null && GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD") ? "HDRP" : "URP";
            string[] texProps = pipeline == "HDRP" ? new[] { "_BaseColorMap", "_NormalMap", "_MaskMap" } : new[] { "_BaseMap", "_BumpMap", "_MetallicGlossMap", "_OcclusionMap" };
            var sb = new StringBuilder();
            sb.Append("{\"pipeline\":\"").Append(pipeline).Append("\",\"unity\":\"").Append(Application.unityVersion).Append("\",\"prefabs\":[");
            int problems = 0;
            var manifest = JsonUtility.FromJson<Catalog>(File.ReadAllText(assetRoot + "/manifest.json"));
            var finishCounts = manifest.assets.Where(entry => entry.vehicleFinishes?.Length > 0)
                .ToDictionary(entry => entry.id, entry => entry.vehicleFinishes.Length);
            var aetherSizes = manifest.assets.Where(entry => entry.interaction == "aether")
                .ToDictionary(entry => entry.id, entry => entry.dimensions);
            var paths = Directory.GetFiles(assetRoot + "/Prefabs", "*.prefab")
                .Where(path => ids == null || ids.Contains(Path.GetFileNameWithoutExtension(path))).OrderBy(p => p).ToArray();
            for (int i = 0; i < paths.Length; i++)
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(paths[i].Replace('\\', '/'));
                var renderers = prefab.GetComponentsInChildren<MeshRenderer>(true);
                var lod = prefab.GetComponentsInChildren<LODGroup>(true);
                int[] perLevel = lod.Length > 0 ? lod[0].GetLODs().Select(l => l.renderers.Count(r => r != null)).ToArray() : new int[0];
                var materials = renderers.SelectMany(r => r.sharedMaterials).Where(m => m != null).Distinct().ToArray();
                var plain = new[] { "vidrio", "difusor", "led_", "lente_", "cafe", "agua", "malla", "brasas",
                                    "interior_", "cielorraso", "estor", "policarbonato" }; // materiales físicos sin textura por diseño (pbr.PLAIN; paso 44: interiores de fachada)
                var missing = materials.Where(m => !plain.Any(p => m.name.ToLowerInvariant().StartsWith(p)))
                    .Where(m => texProps.Any(p => m.HasProperty(p) && m.GetTexture(p) == null)).Select(m => m.name).ToArray();
                int colliders = prefab.GetComponentsInChildren<Collider>(true).Length;
                bool animator = prefab.GetComponent<Animator>() != null;
                var interactionComponent = prefab.GetComponent<CityInteraction>();
                bool interaction = interactionComponent != null;
                string id = Path.GetFileNameWithoutExtension(paths[i]);
                var finishes = prefab.GetComponent<CityVehicleFinish>();
                bool finishesOk = finishCounts.TryGetValue(id, out int finishCount)
                    ? finishes != null && finishes.IsConfigured && finishes.Count == finishCount &&
                      Enumerable.Range(0, finishCount).All(index => texProps.All(property =>
                          finishes.GetMaterial(index).GetTexture(property) != null)) && finishes.UsesFinish(0)
                    : finishes == null;
                if (assetRoot != Root && finishesOk && finishes != null)
                    finishesOk = VerifyFinishSwitch(prefab);
                var beacon = prefab.GetComponent<CityBeacon>();
                bool beaconOk = id is "city-659" or "city-660" ? beacon != null && beacon.IsConfigured : beacon == null;
                var vehicleLights = prefab.GetComponent<CityVehicleLights>();
                var aether = prefab.GetComponent<CityAether>();
                bool isAether = aetherSizes.TryGetValue(id, out var aetherSize);
                bool aetherOk = isAether ? aether != null && aether.IsConfigured : aether == null;
                bool lightsOk = CityCatalogTools.HasVehicleLights(id) && !isAether
                    ? vehicleLights != null && vehicleLights.IsConfigured
                    : vehicleLights == null;
                bool vanDoors = (id is "city-280" or "city-373" or "city-675") && finishCounts.ContainsKey(id);
                bool openingOk = (id is "city-299" or "city-655" or "city-658") || vanDoors
                    ? animator && interaction
                    : animator == interaction;
                if (vanDoors)
                    openingOk &= interactionComponent?.MovingColliderCount == 2;
                bool boardingOk = id is not ("city-655" or "city-656") ||
                    prefab.GetComponentsInChildren<Transform>().Any(child => child.name == "BoardingPoint");
                var bounds = renderers.Select(r => r.bounds).Aggregate((a, b) => { a.Encapsulate(b); return a; });
                if (isAether)
                {
                    // Los montantes inclinados expanden los AABB de sus renderers aunque la malla no lo haga.
                    bounds = AetherMeshBounds(renderers);
                    aetherOk &= aetherSize?.Length == 3 && Mathf.Abs(bounds.min.y) < .025f &&
                        Vector3.Distance(bounds.size, new Vector3(aetherSize[0], aetherSize[2], aetherSize[1])) < .025f;
                }
                bool collisionOk = CityCatalogPhysics.IsSurfaceDressing(prefab.name) ? colliders == 0 : colliders > 0;
                bool ok = perLevel.Length == 3 && perLevel.All(n => n > 0) && missing.Length == 0 &&
                    collisionOk && openingOk && beaconOk && boardingOk && lightsOk && finishesOk && aetherOk;
                if (!ok) problems++;
                sb.Append(i == 0 ? "" : ",").Append("{\"prefab\":\"").Append(Path.GetFileNameWithoutExtension(paths[i]))
                  .Append("\",\"renderers\":").Append(renderers.Length)
                  .Append(",\"lodGroups\":").Append(lod.Length)
                  .Append(",\"renderersPorLod\":[").Append(string.Join(",", perLevel)).Append("]")
                  .Append(",\"materiales\":").Append(materials.Length)
                  .Append(",\"materialesSinMapas\":[").Append(string.Join(",", missing.Select(m => "\"" + m + "\""))).Append("]")
                  .Append(",\"colisionadores\":").Append(colliders)
                  .Append(",\"animator\":").Append(animator ? "true" : "false")
                  .Append(",\"interaccion\":").Append(interaction ? "true" : "false")
                  .Append(",\"linterna\":").Append(beacon != null ? "true" : "false")
                  .Append(",\"lucesVehiculo\":").Append(vehicleLights != null ? "true" : "false")
                  .Append(",\"aetherConfigurado\":").Append(aether != null && aetherOk ? "true" : "false")
                  .Append(",\"acabadosVehiculo\":").Append(finishes?.Count ?? 0)
                  .Append(",\"medidas\":[").Append(bounds.size.x.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture)).Append(",")
                  .Append(bounds.size.y.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture)).Append(",")
                  .Append(bounds.size.z.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture)).Append("]")
                  .Append(",\"min\":[").Append(F(bounds.min.x)).Append(",").Append(F(bounds.min.y)).Append(",").Append(F(bounds.min.z)).Append("]")
                  .Append(",\"max\":[").Append(F(bounds.max.x)).Append(",").Append(F(bounds.max.y)).Append(",").Append(F(bounds.max.z)).Append("]")
                  .Append(",\"correcto\":").Append(ok ? "true" : "false").Append("}");
            }
            sb.Append("],\"conProblemas\":").Append(problems).Append("}");
            string outDir = Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Catalogo/registro/evidencias/" + (System.Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "paso-10-unity")));
            Directory.CreateDirectory(outDir);
            File.WriteAllText(Path.Combine(outDir, "validacion-" + pipeline + ".json"), sb.ToString());
            Debug.Log($"Ciudad: validación {pipeline}: {paths.Length} prefabs, {problems} con problemas.");
        }

        private static Bounds AetherMeshBounds(MeshRenderer[] renderers)
        {
            var bounds = new Bounds();
            bool first = true;
            foreach (var renderer in renderers.Where(renderer => renderer.name.EndsWith("_LOD0", StringComparison.Ordinal)))
            {
                var matrix = renderer.localToWorldMatrix;
                foreach (var local in renderer.GetComponent<MeshFilter>().sharedMesh.vertices)
                {
                    var world = matrix.MultiplyPoint3x4(local);
                    if (first) { bounds = new Bounds(world, Vector3.zero); first = false; }
                    else bounds.Encapsulate(world);
                }
            }
            return bounds;
        }

        private static bool VerifyFinishSwitch(GameObject prefab)
        {
            var instance = UnityEngine.Object.Instantiate(prefab);
            try
            {
                var finishes = instance.GetComponent<CityVehicleFinish>();
                foreach (int index in Enumerable.Range(0, finishes.Count).Reverse())
                {
                    string id = finishes.GetId(index);
                    if (!finishes.SetFinish(id) || finishes.CurrentId != id || !finishes.UsesFinish(index))
                        return false;
                }
                return !finishes.SetFinish("") && finishes.UsesFinish(0);
            }
            finally { UnityEngine.Object.DestroyImmediate(instance); }
        }
    }
}
