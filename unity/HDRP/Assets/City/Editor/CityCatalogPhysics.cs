using System;
using System.Collections.Generic;
using System.Linq;
using Unity.Collections;
using UnityEditor;
using UnityEngine;

namespace CityCatalog.Editor
{
    internal static class CityCatalogPhysics
    {
        // Masa aproximada en kg, para objetos sueltos en la configuración del modelo.
        // Los objetos instalados o pesados no llevan Rigidbody aunque sean pequeños.
        private static readonly Dictionary<string, float> Masses = new()
        {
            ["city-008"] = 6f,    // Perchero de pie
            ["city-009"] = 4f,    // Paragüero
            ["city-029"] = 19f,   // Sillón individual
            ["city-030"] = 12f,   // Mesa ratona
            ["city-031"] = 5f,    // Mesa lateral
            ["city-033"] = 12f,   // Televisor con base
            ["city-034"] = 0.15f, // Control remoto con pilas
            ["city-035"] = 6f,    // Equipo de audio
            ["city-039"] = 12f,   // Planta de interior con maceta y tierra
            ["city-040"] = 2f,    // Maceta de cerámica
            ["city-042"] = 5f,    // Silla de comedor
            ["city-045"] = 5f,    // Lámpara de pie
            ["city-048"] = 9f,    // Horno eléctrico de sobremesa
            ["city-049"] = 12f,   // Microondas
            ["city-054"] = 1.4f,  // Tostadora
            ["city-055"] = 1f,    // Pava eléctrica vacía
            ["city-056"] = 3.5f,  // Cafetera
            ["city-057"] = 2.8f,  // Licuadora
            ["city-058"] = 3.2f,  // Procesadora
            ["city-059"] = 0.8f,  // Tabla de cortar
            ["city-060"] = 1.2f,  // Escurridor con vajilla
            ["city-065"] = 10f,   // Mesa de luz
            ["city-069"] = 12f,   // Silla de oficina
            ["city-070"] = 13f,   // Computadora con monitor y periféricos
            ["city-071"] = 2.5f,  // Velador
            ["city-097"] = 9f,    // Matafuego portátil cargado
            ["city-138"] = 9f,    // Contenedor vacío
            ["city-140"] = 17f,   // Carrito de limpieza
            ["city-147"] = 7f,    // Puf
            ["city-156"] = 3f,    // Proyector de mesa
            ["city-157"] = 7f,    // Pantalla de proyección con trípode
            ["city-199"] = 0.7f,  // Aspersor portátil
            ["city-335"] = 3.5f,  // Cono con base de goma
            ["city-336"] = 10f,   // Barril vial vacío
            ["city-450"] = 1.8f,  // Pala
            ["city-456"] = 0.9f,  // Regadera vacía
            ["city-502"] = 6f,    // Pizarra de cafetería
            ["city-511"] = 16f,   // Pupitre doble
            ["city-513"] = 18f,   // Pizarra sobre ruedas
            ["city-514"] = 20f,   // Carro de medicación vacío
            ["city-516"] = 9f,    // Biombo plegable
            ["city-517"] = 5f,    // Soporte de suero
            ["city-518"] = 17f,   // Archivador móvil vacío
            ["city-522"] = 15f,   // Atril
            // Pasos 24 a 28 (PR-H, PR-K1 y revisión humana).
            ["city-141"] = 30f,   // Lustradora de pisos
            ["city-202"] = 25f,   // Enrollador de cobertor con el rollo
            ["city-206"] = 7f,    // Reposera de aluminio
            ["city-207"] = 12f,   // Sombrilla con base
            ["city-208"] = 20f,   // Hamaca con soporte de caño
            ["city-212"] = 15f,   // Cucha para perro
            ["city-213"] = 0.8f,  // Comedero doble con alimento
            ["city-214"] = 3f,    // Bebedero con agua
            ["city-215"] = 2.5f,  // Jaula para aves
            ["city-216"] = 3f,    // Tendedero plegable
            ["city-219"] = 55f,   // Contenedor de 1100 L vacío
            ["city-220"] = 8f,    // Compostera vacía
            ["city-229"] = 15f,   // Carrito de supermercado
            ["city-414"] = 13f,   // Contenedor de orgánicos de 240 L vacío
            // Paso 29 (PR-K2).
            ["city-444"] = 4f,    // Bebedero para aves con trípode y agua
            ["city-448"] = 12f,   // Tolva de fertilizante cargada a medias
            ["city-449"] = 18f,   // Carretilla vacía
            // Paso 30 (PR-K3).
            ["city-451"] = 1.2f,  // Rastrillo
            ["city-452"] = 1.4f,  // Azada
            ["city-453"] = .25f,  // Tijera de podar
            ["city-454"] = 28f,   // Cortacésped a explosión
            ["city-455"] = 4.5f,  // Sopladora de hojas
            ["city-461"] = .8f,   // Reflector de jardín en estaca
            ["city-462"] = .6f,   // Luminaria solar de sendero
            // Pasos 32 a 37 (PR-L, PR-J y PR-I).
            ["city-498"] = 4.5f,   // Pila de tres canastos de compras
            ["city-500"] = 9f,     // Balanza de mostrador
            ["city-505"] = 14f,    // Perchero circular con prendas
            ["city-507"] = 32f,    // Carrito de bandejas
            ["city-509"] = 22f,    // Cortadora de fiambre
            ["city-365"] = 8f,     // Exhibidor de cartón con cajas
            ["city-540"] = 24f,    // Dos tramos de valla plegable
            ["city-292"] = 85f,    // Mezcladora de cemento portátil
            ["city-294"] = 75f,    // Baño químico vacío
            ["city-222"] = 9f,     // Bicicleta infantil
            ["city-223"] = 3.5f,   // Monopatín infantil
            ["city-224"] = 6f,     // Triciclo infantil
            ["city-225"] = 135f,   // Motocicleta de 150 cc
            ["city-228"] = 260f,   // Remolque de carga vacío
            ["city-371"] = 20f,    // Patinete eléctrico
            ["city-372"] = 120f,   // Moto de delivery con caja
            ["city-374"] = 45f,    // Bicicleta de carga
            ["city-375"] = 70f,    // Triciclo de reparto
            ["city-376"] = 220f,   // Motocicleta policial
            ["city-595"] = 6f,     // Bolsa de residuos
            ["city-596"] = 4f,
            ["city-597"] = 2f,
            ["city-625"] = .6f,    // Caja de cartón
            ["city-647"] = 12f,    // Barril cervecero vacío
            ["city-648"] = 5f,     // Cajón con botellas
            ["city-649"] = 18f,    // Mesa alta
            ["city-650"] = 6f,     // Banqueta
            ["city-651"] = .4f,    // Bandeja con vasos
            ["city-653"] = .3f,    // Cenicero
            ["city-007"] = 9f,     // Zapatero vacío
            ["city-010"] = 12f,    // Consola de recibidor
            ["city-146"] = 28f,    // Banco de espera
            ["city-152"] = 3f,     // Switch de red
            ["city-153"] = 1.2f,   // Router empresarial
            ["city-198"] = 3f,     // Manguera de jardín enrollada
            ["city-205"] = 15f,    // Mesa de jardín
            ["city-218"] = 6f,     // Cesto domiciliario vacío
            ["city-290"] = 12f,    // Valla de obra portátil
            ["city-366"] = 5f,     // Banderola con base
            ["city-519"] = 3f,     // Divisor acústico de escritorio
            ["city-571"] = 9f,     // Monstera con tierra y maceta
            ["city-572"] = 7f,     // Sansevieria con tierra y maceta
            ["city-573"] = 16f,    // Ficus lira con tierra y maceta
            ["city-574"] = 7f,     // Zamioculca con tierra y maceta
            ["city-575"] = 5f,     // Helecho con tierra y maceta
            ["city-583"] = 14f,    // Estrelicia con tierra y maceta
            ["city-584"] = 5f,     // Calatea con tierra y maceta
            ["city-585"] = 5f,     // Espatifilo con tierra y maceta
            ["city-586"] = 4f,     // Anturio con tierra y maceta
            ["city-587"] = 3f,     // Cinta con tierra y maceta
            ["city-588"] = 8f,     // Aspidistra con tierra y maceta
            ["city-610"] = .65f,   // Pila de revistas
            ["city-629"] = .010f,  // Vaso descartable aplastado
            ["city-630"] = .015f,  // Lata vacía aplastada
            ["city-665"] = 2f,     // Defensa inflable
            ["city-669"] = .85f,   // Pala simple de madera
            ["city-670"] = 1.05f,  // Pala doble desmontable
        };

        // Conserva pendientes, arcos y pasos libres en las piezas cuya caja taparía el paso.
        private static readonly HashSet<string> MeshCollision = new()
        {
            "city-090", "city-093", "city-235", "city-236", "city-240", "city-328",
            "city-399", "city-400", "city-406", "city-486", "city-490", "city-491", "city-494",
            "city-200", "city-401", "city-407", "city-419", "city-420", "city-422", "city-436", "city-446",
            "city-457", "city-475", "city-478", "city-479", "city-480",
            "city-537", "city-538", "city-382", "city-317", "city-318", "city-319", "city-320", "city-291",
            "city-300", "city-304", "city-274", "city-165", "city-161", "city-241", "city-244", "city-249",
            "city-250", "city-251", "city-252", "city-253", "city-255", "city-258", "city-264", "city-267",
            "city-269",
            // Paso 44: fachadas con vanos reales. Las piezas van agrupadas por material (muro, carpintería, molduras),
            // y la caja de cada grupo taparía la vereda bajo balcones y marquesinas.
            "city-162", "city-163", "city-164", "city-242", "city-243", "city-245", "city-246", "city-247",
            "city-248", "city-254", "city-256", "city-257", "city-259", "city-260", "city-261", "city-263",
            "city-265", "city-266", "city-268",
            "city-655", "city-656", "city-657", "city-658", "city-663", "city-666", "city-667", "city-668",
        };

        internal static float MassKg(Entry entry) => Masses.TryGetValue(entry.id, out float mass) ? mass : 0f;

        internal static bool IsLowerLod(string name) =>
            name.EndsWith("_LOD1", StringComparison.Ordinal) || name.EndsWith("_LOD2", StringComparison.Ordinal);

        internal static bool IsVegetation(Entry entry) =>
            entry.id.StartsWith("city-", StringComparison.Ordinal) &&
            int.TryParse(entry.id.Substring(5), out int number) && number >= 571 && number <= 594;

        // Mantener el tratamiento visual de la ambientación aunque algunas piezas tengan física.
        internal static bool UsesDressingRendering(string id) =>
            id.StartsWith("city-", StringComparison.Ordinal) && int.TryParse(id.Split(' ')[0].Substring(5), out int number) &&
            ((number >= 603 && number <= 624) || (number >= 629 && number <= 640) || number == 652);

        internal static bool IsSurfaceDressing(string id) =>
            UsesDressingRendering(id) && !Masses.ContainsKey(id.Split(' ')[0]);

        internal static void Configure(GameObject root, Entry entry)
        {
            if (IsSurfaceDressing(entry.id)) return;
            var filters = root.GetComponentsInChildren<MeshFilter>()
                .Where(f => f.sharedMesh != null && f.TryGetComponent<MeshRenderer>(out _) && !IsLowerLod(f.name)).ToArray();
            if (entry.interaction == "aether")
            {
                foreach (string name in new[] { "Carrocería_LOD0", "Panel curvo de techo_LOD0",
                             "Parabrisas laminado_LOD0", "Luneta térmica_LOD0" })
                {
                    var filter = filters.Single(f => f.name == name);
                    filter.gameObject.AddComponent<MeshCollider>().sharedMesh = filter.sharedMesh;
                }
                ConfigurePieces(entry, filters.Where(f => f.name.StartsWith("Rueda ", StringComparison.Ordinal)).ToArray());
            }
            else if (IsVegetation(entry))
            {
                ConfigureVegetation(root, filters);
            }
            else if (entry.id == "city-193")
            {
                // La sección del tronco a 70 cm excluye las raíces extendidas y la copa.
                Bounds trunk = SliceBounds(root, filters, 0.55f, 0.85f);
                var capsule = root.AddComponent<CapsuleCollider>();
                capsule.center = new Vector3(trunk.center.x, 1.25f, trunk.center.z);
                capsule.radius = Mathf.Min(trunk.extents.x, trunk.extents.z);
                capsule.height = 2.5f;
                return;
            }
            else if (entry.id == "city-039")
            {
                // La maceta sostiene el objeto; la copa no forma una caja sólida.
                Bounds pot = SliceBounds(root, filters, -0.01f, 0.25f);
                var box = root.AddComponent<BoxCollider>();
                box.center = pot.center;
                box.size = pot.size;
            }
            else if (entry.vehicleFinishes?.Length > 0)
            {
                // Solo volúmenes estructurales: las franjas, cristales laterales y ópticas no son obstáculos.
                string[] pieces = entry.id switch
                {
                    "city-227" => new[] { "Carrocería", "Rueda", "Panel curvo de techo", "Parabrisas laminado",
                                         "Luneta térmica", "Defensa tubular", "Piso de caja" },
                    "city-280" or "city-373" or "city-675" =>
                        new[] { "Chapa estampada del furgón", "Rueda reforzada", "Paso metálico trasero", "Hoja posterior" },
                    _ => new[] { "Carrocería", "Rueda", "Panel curvo de techo", "Parabrisas laminado", "Luneta térmica" },
                };
                var shell = filters.Where(f => pieces.Any(p => f.name.StartsWith(p, StringComparison.Ordinal))).ToArray();
                if (shell.Length < 5) throw new InvalidOperationException("Falta la carrocería de " + entry.id);
                ConfigurePieces(entry, shell);
            }
            else ConfigurePieces(entry, filters);

            float mass = MassKg(entry);
            if (mass <= 0f) return;
            var body = root.AddComponent<Rigidbody>();
            body.mass = mass;
            body.interpolation = RigidbodyInterpolation.Interpolate;
            body.collisionDetectionMode = CollisionDetectionMode.ContinuousSpeculative;
        }

        private static void ConfigureVegetation(GameObject root, MeshFilter[] filters)
        {
            var pot = filters.SingleOrDefault(filter => filter.name == "Maceta_LOD0");
            if (pot != null)
            {
                var bounds = pot.sharedMesh.bounds;
                var box = pot.gameObject.AddComponent<BoxCollider>();
                box.center = bounds.center;
                box.size = bounds.size;
                return;
            }

            var trunk = filters.Single(filter => filter.name == "Tronco_LOD0");
            var section = SliceBounds(root, new[] { trunk }, 0.05f, 1.25f);
            var capsule = root.AddComponent<CapsuleCollider>();
            capsule.radius = Mathf.Min(section.extents.x, section.extents.z);
            capsule.height = Mathf.Max(capsule.radius * 2, Mathf.Min(2.2f, trunk.sharedMesh.bounds.size.y));
            capsule.center = new Vector3(section.center.x, capsule.height * .5f, section.center.z);
        }

        private static void ConfigurePieces(Entry entry, MeshFilter[] filters)
        {
            bool meshCollision = MeshCollision.Contains(entry.id);
            bool nautical = entry.category == "Náutica y costa";
            bool vehicle = IsLandVehicle(entry.id);
            var pieces = filters.Where(f => !f.name.StartsWith("Planta", StringComparison.OrdinalIgnoreCase) &&
                !f.name.StartsWith("Tierra", StringComparison.OrdinalIgnoreCase) &&
                !f.name.StartsWith("Suciedad", StringComparison.Ordinal) &&
                !f.name.Contains("leaf", StringComparison.OrdinalIgnoreCase) &&
                !f.name.Contains("leaves", StringComparison.OrdinalIgnoreCase) &&
                (!nautical || !NauticalDetail(f.name)) &&
                (!vehicle || !VehicleDetail(f.name)) &&
                (entry.id != "city-269" || !ParkingDetail(f.name)) &&
                f.GetComponent<MeshRenderer>().bounds.size.magnitude >= 0.03f).ToArray();
            // Las piezas diminutas y las plantas también necesitan colisión; usar su pieza principal.
            if (pieces.Length == 0 && filters.Length > 0)
                pieces = new[] { filters.OrderByDescending(f => f.GetComponent<MeshRenderer>().bounds.size.sqrMagnitude).First() };
            if (pieces.Length == 0) throw new InvalidOperationException("Sin malla para colisión: " + entry.id);

            foreach (var piece in pieces)
            {
                var mesh = piece.sharedMesh;
                if ((entry.id == "city-299" && piece.name.StartsWith("Módulo de cocina", StringComparison.Ordinal)) ||
                    ((entry.id is "city-280" or "city-373" or "city-675") &&
                        piece.name.StartsWith("Chapa estampada del furgón", StringComparison.Ordinal)) ||
                    meshCollision && (!nautical ||
                    piece.name.StartsWith("Casco", StringComparison.Ordinal) ||
                    piece.name.StartsWith("Cubierta", StringComparison.Ordinal) ||
                    piece.name.StartsWith("Flotador", StringComparison.Ordinal) ||
                    piece.name.StartsWith("Cuerpo", StringComparison.Ordinal) ||
                    piece.name.StartsWith("Coronamiento", StringComparison.Ordinal) ||
                    piece.name.StartsWith("Bloque irregular", StringComparison.Ordinal) ||
                    piece.name.StartsWith("Filtro", StringComparison.Ordinal) ||
                    piece.name.StartsWith("Collar", StringComparison.Ordinal)))
                {
                    piece.gameObject.AddComponent<MeshCollider>().sharedMesh = mesh;
                    continue;
                }
                var box = piece.gameObject.AddComponent<BoxCollider>();
                box.center = mesh.bounds.center;
                Vector3 scale = piece.transform.lossyScale;
                // Evita cajas degeneradas en superficies planas (mínimo 1 mm en el mundo).
                box.size = Vector3.Max(mesh.bounds.size, new Vector3(
                    MinimumSize(scale.x), MinimumSize(scale.y), MinimumSize(scale.z)));
            }
        }

        private static bool IsLandVehicle(string id) =>
            int.TryParse(id.Substring(5), out int number) &&
            (number is >= 222 and <= 228 or >= 275 and <= 288 or 299 or 313 or 314 or >= 371 and <= 379 or >= 671 and <= 675);

        private static bool VehicleDetail(string name) =>
            name.StartsWith("Banda de rodadura", StringComparison.Ordinal) ||
            name.StartsWith("Tuercas de rueda", StringComparison.Ordinal) ||
            name.StartsWith("Burlete", StringComparison.Ordinal) ||
            name.StartsWith("Limpiaparabrisas", StringComparison.Ordinal) ||
            name.StartsWith("Franja lateral", StringComparison.Ordinal) ||
            name.StartsWith("Librea", StringComparison.Ordinal) ||
            name.StartsWith("Leyenda", StringComparison.Ordinal) ||
            name.StartsWith("Nervio interior de tapa", StringComparison.Ordinal);

        private static bool ParkingDetail(string name)
        {
            // Thin paint and ceiling fixtures must not catch the player at the ramp seams.
            return name.StartsWith("Demarcación", StringComparison.Ordinal) ||
                name.StartsWith("Luminarias", StringComparison.Ordinal) ||
                name.StartsWith("Difusores", StringComparison.Ordinal);
        }

        private static bool NauticalDetail(string name) =>
            name.StartsWith("Borde de bañera", StringComparison.Ordinal) ||
            name.StartsWith("Junta de tambucho", StringComparison.Ordinal) ||
            name.StartsWith("Borda", StringComparison.Ordinal) ||
            name.StartsWith("Guardamancebo", StringComparison.Ordinal) ||
            name.StartsWith("Jarcia", StringComparison.Ordinal) ||
            name.StartsWith("Defensa longitudinal", StringComparison.Ordinal) ||
            name.StartsWith("Franja", StringComparison.Ordinal);

        private static Bounds SliceBounds(GameObject root, MeshFilter[] filters, float minHeight, float maxHeight)
        {
            var bounds = new Bounds();
            bool found = false;
            foreach (var filter in filters)
            {
                var toRoot = root.transform.worldToLocalMatrix * filter.transform.localToWorldMatrix;
                using var data = MeshUtility.AcquireReadOnlyMeshData(filter.sharedMesh);
                using var vertices = new NativeArray<Vector3>(data[0].vertexCount, Allocator.Temp);
                data[0].GetVertices(vertices);
                foreach (var vertex in vertices)
                {
                    Vector3 local = toRoot.MultiplyPoint3x4(vertex);
                    if (local.y < minHeight || local.y > maxHeight) continue;
                    if (found) bounds.Encapsulate(local);
                    else { bounds = new Bounds(local, Vector3.zero); found = true; }
                }
            }
            if (!found || bounds.extents.x <= 0f || bounds.extents.z <= 0f)
                throw new InvalidOperationException("No se encontró la base de " + root.name);
            return bounds;
        }

        private static float MinimumSize(float scale) => 0.001f / Mathf.Max(Mathf.Abs(scale), 0.0001f);
    }
}
