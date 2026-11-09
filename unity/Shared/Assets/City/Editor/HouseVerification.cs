using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace CityCatalog.Editor
{
    public static class HouseVerification
    {
        private static void Check(bool condition, string label)
        {
            if (!condition) throw new InvalidOperationException("Constructor de casas: " + label);
            Debug.Log("Constructor de casas · OK · " + label);
        }

        public static void Run()
        {
            Verify();
            HouseBuildModeVerification.Run();
        }

        public static void VerifyEntranceEditing()
        {
            var plan = Example(false);
            var side = new HouseEdge(0, 4, 0, false);
            var ground = plan.Cells(0);
            Check(plan.Allowed(side, ground).Contains(HouseOpening.Entrada), "entrada en un lateral exterior accesible");
            Check(!plan.Allowed(new HouseEdge(0, 0, 0, false), ground).Contains(HouseOpening.Portón),
                "la cochera conserva el portón al frente");
            plan.SetOpening(side, HouseOpening.Entrada, false);
            Check(plan.openings.Count(item => item.kind == HouseOpening.Entrada) == 1 && plan.Validate().Count == 0,
                "cambiar la entrada reemplaza la anterior y conserva los recorridos");
            plan.SetOpening(side, HouseOpening.Muro, false);
            var errors = plan.Validate();
            Check(errors.Count == 1 && errors[0].Contains("entrada", StringComparison.OrdinalIgnoreCase),
                "una entrada ausente se informa una sola vez");
            var previous = plan.openings.ToArray();
            plan.CompleteOpenings();
            Check(plan.Validate().Count == 0 && previous.All(plan.openings.Contains),
                "completar repone la entrada y conserva las aberturas existentes");
            var completed = JsonUtility.ToJson(plan);
            plan.CompleteOpenings();
            Check(completed == JsonUtility.ToJson(plan), "completar aberturas es repetible");
        }

        internal static (string flat, string upper) Verify()
        {
            VerifyEntranceEditing();
            VerifyVisualOpenings();
            var flat = Example(false);
            var upper = Example(true);
            var proposal = Clone(flat);
            proposal.Suggest();
            Check(proposal.Validate().Count == 0, "propuesta de una planta válida");
            var stable = JsonUtility.ToJson(proposal);
            proposal.Suggest();
            Check(stable == JsonUtility.ToJson(proposal), "propuesta repetible");
            proposal = Clone(upper);
            proposal.Suggest();
            Check(proposal.Validate().Count == 0, "propuesta de dos plantas válida · " + string.Join(" | ", proposal.Validate()));
            proposal.width = proposal.depth = 1;
            proposal.Suggest();
            Check(proposal.Validate().Any(error => error.Contains("falta ubicar")), "programa que no entra");

            var disconnected = Clone(flat);
            disconnected.openings.RemoveAll(item => item.kind == HouseOpening.Puerta);
            Check(disconnected.Validate().Any(error => error.Contains("sin recorrido")), "ambiente desconectado");
            var invalidUpper = Clone(upper);
            invalidUpper.rooms.Last().x = 4;
            invalidUpper.rooms.Last().z = 3;
            invalidUpper.SuggestOpenings();
            Check(invalidUpper.Validate().Any(error => error.Contains("falta apoyo")), "planta alta fuera de apoyo");
            invalidUpper = Clone(upper);
            invalidUpper.rooms.First(room => room.floor == 1).x = 3;
            invalidUpper.rooms.First(room => room.floor == 1).z = 1;
            Check(invalidUpper.Validate().Any(error => error.Contains("huella rectangular")), "techo a dos aguas sobre una planta no rectangular");

            var layout = BuildPreview(flat, out var warnings);
            var fixture = layout.First(item => item.placed);
            flat.furnishings.Add(new HouseFurnishing { room = fixture.room, slot = fixture.slot, x = fixture.x, z = fixture.z, yaw = fixture.yaw });
            var restored = Clone(flat);
            Check(JsonUtility.ToJson(restored) == JsonUtility.ToJson(flat), "JSON conserva medidas, ambientes, aberturas y ajuste de mueble");
            Check(Clone(upper).Stair == upper.Stair, "JSON conserva la escalera y la planta alta");
            Check(layout.Count(item => item.placed) > 8, $"amoblamiento esencial · {layout.Count(item => item.placed)} objetos");
            var invalidFurniture = Clone(flat);
            var entry = invalidFurniture.openings.Single(item => item.kind == HouseOpening.Entrada);
            var inside = HousePlan.Owner(invalidFurniture.Cells(0), entry.edge.Positive);
            if (inside == 0) inside = HousePlan.Owner(invalidFurniture.Cells(0), entry.edge.Negative);
            invalidFurniture.furnishings.RemoveAll(item => item.room == inside && item.slot == 0);
            var pivot = entry.edge.Center + entry.edge.Normal * (entry.intoPositive ? .50f : -.50f);
            invalidFurniture.furnishings.Add(new HouseFurnishing { room = inside, slot = 0, x = pivot.x, z = pivot.y });
            Check(PreviewErrors(invalidFurniture).Any(error => error.Contains("barrido")), "mueble en el barrido de la entrada");
            Check(PreviewErrors(flat, id => id == "city-481" ? null : HouseBuild.Prefab(id))
                .Any(error => error.Contains("city-481")), "prefab obligatorio ausente");

            string flatPath = HouseBuild.Publish(restored, out var flatWarnings);
            string upperPath = HouseBuild.Publish(upper, out var upperWarnings);
            Inspect(flat, flatPath);
            Inspect(upper, upperPath);
            string pipeline = GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD") ? "HDRP" : "URP";
            string evidence = Environment.GetEnvironmentVariable("CITY_HOUSE_EVIDENCE");
            if (!string.IsNullOrEmpty(evidence))
            {
                Directory.CreateDirectory(evidence);
                File.WriteAllText(Path.Combine(evidence, pipeline + ".md"), $"# Constructor de casas · {pipeline}\n\n" +
                    $"- Unity {Application.unityVersion}. Pruebas de editor completadas.\n" +
                    $"- Propuesta de uno y dos pisos, ida y vuelta JSON, seis escenarios negativos y dos entregas inspeccionadas.\n" +
                    $"- Se verificaron mallas, materiales, presencia del jugador FPS, paso físico por aberturas, poses y colisión del portón, y alturas de la escalera.\n" +
                    $"- Casa plana: `{flatPath}`. Casa con planta alta: `{upperPath}`.\n" +
                    $"- Avisos: {string.Join(" | ", flatWarnings.Concat(upperWarnings).DefaultIfEmpty("ninguno"))}.\n");
                File.WriteAllText(Path.Combine(evidence, "CasaPlana.json"), JsonUtility.ToJson(restored, true));
                File.WriteAllText(Path.Combine(evidence, "CasaAlta.json"), JsonUtility.ToJson(upper, true));
            }
            foreach (var warning in warnings.Concat(flatWarnings).Concat(upperWarnings).Distinct())
                Debug.LogWarning("Constructor de casas · " + warning);
            return (flatPath, upperPath);
        }

        public static void VerifyVisualOpenings()
        {
            var plan = new HousePlan { width = 2, depth = 1 };
            plan.rooms.Add(new HouseRoomSpec { id = 1, kind = HouseRoom.Living, width = 2, placed = true });
            var first = new HouseEdge(0, 0, 1, true);
            var second = first.At(1);
            var panel = new HouseAperture { edge = first, kind = HouseOpening.Ventana, assetId = "city-562", offset = 2 };
            var small = new HouseAperture { edge = first, kind = HouseOpening.Ventana, assetId = "city-554", offset = -1.25f, sill = 1.25f };
            var cells = plan.Cells(0);
            Check(plan.CanPlaceOpening(panel, cells, null, out _) && panel.Touches(first) && panel.Touches(second),
                "ventanal de 4,50 m sobre dos módulos");
            Check(!plan.CanPlaceOpening(new HouseAperture { edge = first, kind = HouseOpening.Ventana, assetId = "city-562" }, cells, null, out _),
                "marco ancho fuera del extremo del muro");
            plan.PlaceOpening(panel, null);
            Check(plan.CanPlaceOpening(small, cells, null, out _), "dos marcos separados en el mismo módulo");
            plan.PlaceOpening(small, null);
            Check(!plan.CanPlaceOpening(small, cells, null, out _), "superposición de marcos rechazada");
            plan.SetOpening(new HouseEdge(0, 0, 0, true), HouseOpening.Entrada, true);
            var reopened = Clone(plan);
            Check(reopened.Validate().Count == 0 && reopened.openings[0].assetId == "city-562" &&
                reopened.openings[1].sill == 1.25f, "JSON conserva modelo, posición y altura");

            var scene = EditorSceneManager.NewPreviewScene();
            try
            {
                using var build = new HouseBuild(plan, scene);
                build.Assemble();
                Check(build.Errors.Count == 0, "generación con aberturas del catálogo · " + string.Join(" | ", build.Errors));
                var actual = build.Root.GetComponentsInChildren<Transform>().Single(item => item.name.StartsWith("city-562 ·", StringComparison.Ordinal));
                Check(Mathf.Abs(actual.position.x - 4) < .01f && actual.GetComponent<CityInteraction>() != null,
                    "ventanal centrado en la junta y con interacción de catálogo");
                Check(!WallContains(build, first, new Vector3(3.5f, 1.5f, 4)) &&
                    !WallContains(build, second, new Vector3(4.5f, 1.5f, 4)) &&
                    WallContains(build, second, new Vector3(7.5f, 1.5f, 4)), "colisión recortada en los dos tramos y conservada fuera del hueco");
                plan.openings.Remove(panel);
                using var restored = new HouseBuild(plan, scene);
                restored.Assemble();
                Check(WallContains(restored, second, new Vector3(4.5f, 1.5f, 4)), "el muro se recompone al quitar el marco");
            }
            finally { EditorSceneManager.ClosePreviewScene(scene); }
        }

        private static bool WallContains(HouseBuild build, HouseEdge edge, Vector3 point) =>
            build.WallObjects[edge].GetComponentsInChildren<BoxCollider>()
                .Where(item => !item.name.StartsWith("city-", StringComparison.Ordinal) &&
                    item.GetComponentInParent<CityInteraction>() == null)
                .Any(item =>
                {
                    var local = item.transform.InverseTransformPoint(point) - item.center;
                    return Mathf.Abs(local.x) < item.size.x / 2 && Mathf.Abs(local.y) < item.size.y / 2 && Mathf.Abs(local.z) < item.size.z / 2;
                });

        private static HousePlacedFurniture[] BuildPreview(HousePlan plan, out string[] warnings)
        {
            var scene = EditorSceneManager.NewPreviewScene();
            try
            {
                using var build = new HouseBuild(plan, scene);
                build.Assemble();
                Check(build.Errors.Count == 0, "vista 3D sin errores · " + string.Join(" | ", build.Errors));
                warnings = build.Warnings.ToArray();
                return build.Furniture.ToArray();
            }
            finally { EditorSceneManager.ClosePreviewScene(scene); }
        }

        private static string[] PreviewErrors(HousePlan plan, Func<string, GameObject> prefabs = null)
        {
            var scene = EditorSceneManager.NewPreviewScene();
            try
            {
                using var build = new HouseBuild(plan, scene, prefabs: prefabs);
                build.Assemble();
                return build.Errors.ToArray();
            }
            finally { EditorSceneManager.ClosePreviewScene(scene); }
        }

        private static void Inspect(HousePlan plan, string path)
        {
            var scenePath = path + "/Recorrido.unity";
            var editable = HousePlan.Read(File.ReadAllText(HouseBuild.PlanPathForScene(scenePath)));
            Check(JsonUtility.ToJson(editable) == JsonUtility.ToJson(plan), plan.name + " · plano editable junto al recorrido");
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path + "/Casa.prefab");
            Check(prefab != null && prefab.GetComponentsInChildren<MeshFilter>().All(item => item.sharedMesh != null),
                plan.name + " · prefab con mallas persistidas");
            Check(prefab.GetComponentsInChildren<MeshRenderer>().All(item => item.sharedMaterials.All(material =>
                material != null && material.shader != null && material.shader.name != "Hidden/InternalErrorShader")),
                plan.name + " · materiales de pipeline");
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Additive);
            try
            {
                var roots = scene.GetRootGameObjects();
                var player = roots.Select(item => item.GetComponent<CityPlayer>()).Single(item => item != null);
                Check(player.view != null && player.GetComponent<CharacterController>().stepOffset >= .25f, plan.name + " · jugador FPS");
                var house = roots.Single(item => item.name == plan.name);
                var doors = house.GetComponentsInChildren<CityInteraction>();
                foreach (var door in doors)
                {
                    var clip = door.GetComponent<Animator>().runtimeAnimatorController.animationClips.Single();
                    clip.SampleAnimation(door.gameObject, clip.length / 2);
                }
                Physics.SyncTransforms();
                var physics = scene.GetPhysicsScene();
                var gate = plan.openings.SingleOrDefault(item => item.kind == HouseOpening.Portón);
                if (gate != null)
                {
                    var item = doors.Single(door => door.name.StartsWith("city-167", StringComparison.Ordinal));
                    var clip = item.GetComponent<Animator>().runtimeAnimatorController.animationClips.Single();
                    var leaf = item.transform.Find("Hoja animada");
                    Check(leaf != null && leaf.localPosition.y > 2.10f && Quaternion.Angle(leaf.localRotation, Quaternion.identity) > 80f,
                        "portón de catálogo · pose abierta y hoja por encima del paso");
                    Check(CrossingFree(physics, gate), "portón abierto · paso libre");
                    clip.SampleAnimation(item.gameObject, 0);
                    Physics.SyncTransforms();
                    Check(!CrossingFree(physics, gate), "portón cerrado · hoja con colisión");
                    clip.SampleAnimation(item.gameObject, clip.length / 2);
                    Physics.SyncTransforms();
                }
                foreach (var opening in plan.openings.Where(item => item.kind is HouseOpening.Puerta or HouseOpening.Entrada))
                    Check(CrossingFree(physics, opening), "paso con cápsula · " + opening.edge);
                if (plan.floors == 2)
                {
                    float tread = (HousePlan.StairEnd - HousePlan.StairStart) / 17;
                    var origin = plan.Stair.min * 4;
                    for (int step = 0; step < 17; step++)
                    {
                        float along = HousePlan.StairStart + (step + .5f) * tread;
                        var p = plan.stairAlongZ ? new Vector2(origin.x + 2, origin.y + along) : new Vector2(origin.x + along, origin.y + 2);
                        float expected = HousePlan.Storey / 18 * (step + 1);
                        if (!physics.Raycast(HouseBuild.Point(p, expected + .12f), Vector3.down, out var hit, .15f) ||
                            Mathf.Abs(hit.point.y - expected) > .012f)
                            throw new InvalidOperationException($"Escalera: falta colisión en el peldaño {step + 1}.");
                    }
                    Check(true, "escalera · diecisiete huellas y salida a +3,25 m");
                }
            }
            finally { EditorSceneManager.CloseScene(scene, true); }
        }

        internal static bool CrossingFree(PhysicsScene physics, HouseAperture aperture)
        {
            var normal = HouseBuild.Point(aperture.edge.Normal);
            var center = HouseBuild.Point(aperture.edge.Center, aperture.edge.floor * HousePlan.Storey);
            const float radius = .33f;
            var start = center - normal * .65f;
            return !physics.CapsuleCast(start + Vector3.up * .39f, start + Vector3.up * 1.43f, radius,
                normal, out _, 1.3f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
        }

        private static HousePlan Clone(HousePlan plan) => HousePlan.Read(JsonUtility.ToJson(plan));

        internal static HousePlan Example(bool upper)
        {
            var plan = new HousePlan { width = 5, depth = 4, name = upper ? "Verificación · Dos pisos" : "Verificación · Planta baja" };
            void Room(HouseRoom kind, int x, int z, int level = 0, int depth = 1) => plan.rooms.Add(
                new HouseRoomSpec { id = plan.rooms.Count + 1, kind = kind, x = x, z = z, floor = level, depth = depth, placed = true });

            Room(HouseRoom.Cochera, 0, 0, depth: 2);
            Room(HouseRoom.Living, 1, 0);
            Room(HouseRoom.Comedor, 2, 0);
            Room(HouseRoom.Cocina, 3, 0);
            Room(HouseRoom.Baño, 3, 1);
            if (upper)
            {
                plan.floors = 2;
                plan.style = HouseStyle.LadrilloVisto;
                (plan.hasStair, plan.stairX, plan.stairZ) = (true, 1, 1);
                Room(HouseRoom.Dormitorio, 1, 2);
                Room(HouseRoom.Living, 2, 2);
                Room(HouseRoom.Dormitorio, 1, 2, 1);
                Room(HouseRoom.Baño, 2, 2, 1);
            }
            else Room(HouseRoom.Dormitorio, 2, 1);
            plan.SuggestOpenings();
            Check(plan.Validate().Count == 0, plan.name + " · fixture válido · " + string.Join(" | ", plan.Validate()));
            return plan;
        }
    }
}
