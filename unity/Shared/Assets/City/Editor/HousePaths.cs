using UnityEditor;

namespace CityCatalog.Editor
{
    // Rutas del constructor de casas. En los proyectos de origen el catálogo está en Assets/City/Generated; dentro del
    // paquete UPM (tools/export_unity_package.py) está en Packages/<paquete>/Content y las casas se publican en Assets.
    internal static class HousePaths
    {
        private static bool resolved;
        private static string package;

        /// <summary>Carpeta del paquete UPM que contiene este código, o null en los proyectos de origen.</summary>
        public static string Package
        {
            get
            {
                if (!resolved)
                {
                    package = UnityEditor.PackageManager.PackageInfo.FindForAssembly(typeof(HousePaths).Assembly)?.assetPath;
                    resolved = true;
                }
                return package;
            }
        }

        public static string Catalog => Package != null ? Package + "/Content" : "Assets/City/Generated";

        // Los paquetes pueden ser de solo lectura: las casas publicadas van siempre al proyecto.
        public static string Outputs => Package != null ? "Assets/Ciudad/Casas" : Catalog + "/Casas";

        public static string SceneTemplate => Package != null ? Package + "/Editor/Casas/CasaVacia.unity" : "Assets/City/Editor/CasaVacia.unity";

        public static string Prefab(string id) => $"{Catalog}/Prefabs/{id}.prefab";

        public static string Material(string slug) => $"{Catalog}/Materials/{slug}.mat";

        public static string Thumbnail(string id) => $"{Catalog}/Thumbnails/{id}.png";

        /// <summary>Crea la carpeta y sus padres si faltan (AssetDatabase.CreateFolder crea un solo nivel).</summary>
        public static void EnsureFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path)) return;
            int cut = path.LastIndexOf('/');
            EnsureFolder(path.Substring(0, cut));
            AssetDatabase.CreateFolder(path.Substring(0, cut), path.Substring(cut + 1));
        }
    }
}
