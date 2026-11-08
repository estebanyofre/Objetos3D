using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace CityCatalog.Library.Editor
{
    /// <summary>Navegador de la biblioteca: busca por nombre, ID o categoría y coloca el prefab en la escena.</summary>
    public sealed class CityLibraryWindow : EditorWindow
    {
        [Serializable] private sealed class Asset { public string id; public string name; public string category; public string description; public bool interactive; public float[] dimensions; }
        [Serializable] private sealed class Manifest { public Asset[] assets; }

        private List<Asset> assets = new List<Asset>();
        private string[] categories = new string[0];
        private int category;
        private string search = "";
        private Vector2 scroll;
        private readonly Dictionary<string, Texture2D> thumbs = new Dictionary<string, Texture2D>();

        [MenuItem("Ciudad/Biblioteca de objetos")]
        public static void Open() => GetWindow<CityLibraryWindow>("Biblioteca de la ciudad").Show();

        private void OnEnable() => Load();

        private void Load()
        {
            string path = CityLibraryPaths.Content + "/manifest.json";
            var text = AssetDatabase.LoadAssetAtPath<TextAsset>(path);
            if (text == null) { assets.Clear(); return; }
            var manifest = JsonUtility.FromJson<Manifest>(text.text);
            assets = manifest.assets.Where(a => AssetDatabase.LoadAssetAtPath<GameObject>(CityLibraryPaths.Prefab(a.id)) != null)
                .OrderBy(a => a.category).ThenBy(a => a.name).ToList();
            categories = new[] { "Todas" }.Concat(assets.Select(a => a.category).Distinct().OrderBy(c => c)).ToArray();
        }

        private void OnGUI()
        {
            using (new EditorGUILayout.HorizontalScope(EditorStyles.toolbar))
            {
                category = EditorGUILayout.Popup(category, categories, EditorStyles.toolbarPopup, GUILayout.Width(170));
                search = EditorGUILayout.TextField(search, EditorStyles.toolbarSearchField);
                if (GUILayout.Button("Recargar", EditorStyles.toolbarButton, GUILayout.Width(70))) Load();
            }
            if (assets.Count == 0)
            {
                EditorGUILayout.HelpBox("No se encontró el contenido de la biblioteca en " + CityLibraryPaths.Content + ".", MessageType.Warning);
                return;
            }
            var shown = assets.Where(a => (category == 0 || a.category == categories[category]) &&
                (search.Length == 0 || a.name.IndexOf(search, StringComparison.OrdinalIgnoreCase) >= 0 ||
                 a.id.IndexOf(search, StringComparison.OrdinalIgnoreCase) >= 0 ||
                 (a.description ?? "").IndexOf(search, StringComparison.OrdinalIgnoreCase) >= 0)).ToList();
            EditorGUILayout.LabelField($"{shown.Count} de {assets.Count} objetos · clic: seleccionar · doble clic o arrastrar: colocar en la escena", EditorStyles.miniLabel);
            const float cell = 128f;
            int columns = Mathf.Max(1, (int)((position.width - 20) / (cell + 8)));
            scroll = EditorGUILayout.BeginScrollView(scroll);
            for (int i = 0; i < shown.Count; i += columns)
            {
                using (new EditorGUILayout.HorizontalScope())
                {
                    for (int j = i; j < Mathf.Min(i + columns, shown.Count); j++) DrawCell(shown[j], cell);
                }
            }
            EditorGUILayout.EndScrollView();
        }

        private void DrawCell(Asset asset, float cell)
        {
            using (new EditorGUILayout.VerticalScope(GUILayout.Width(cell)))
            {
                Rect rect = GUILayoutUtility.GetRect(cell, cell);
                var thumb = Thumbnail(asset.id);
                if (thumb != null) GUI.DrawTexture(rect, thumb, ScaleMode.ScaleToFit);
                else EditorGUI.DrawRect(rect, new Color(.2f, .2f, .2f));
                string size = asset.dimensions != null && asset.dimensions.Length == 3 ? $"{asset.dimensions[0]:0.##} × {asset.dimensions[1]:0.##} × {asset.dimensions[2]:0.##} m" : "";
                GUILayout.Label(new GUIContent(asset.name, $"{asset.id}\n{asset.description}\n{size}"), EditorStyles.wordWrappedMiniLabel, GUILayout.Width(cell));
                var e = Event.current;
                if (!rect.Contains(e.mousePosition)) return;
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(CityLibraryPaths.Prefab(asset.id));
                if (e.type == EventType.MouseDown && e.clickCount == 2) { Place(prefab); e.Use(); }
                else if (e.type == EventType.MouseDown) { EditorGUIUtility.PingObject(prefab); Selection.activeObject = prefab; }
                else if (e.type == EventType.MouseDrag)
                {
                    DragAndDrop.PrepareStartDrag();
                    DragAndDrop.objectReferences = new UnityEngine.Object[] { prefab };
                    DragAndDrop.StartDrag(asset.name);
                    e.Use();
                }
            }
        }

        private Texture2D Thumbnail(string id)
        {
            if (!thumbs.TryGetValue(id, out var tex))
                thumbs[id] = tex = AssetDatabase.LoadAssetAtPath<Texture2D>(CityLibraryPaths.Content + "/Thumbnails/" + id + ".png");
            return tex;
        }

        private static void Place(GameObject prefab)
        {
            if (prefab == null) return;
            var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            var view = SceneView.lastActiveSceneView;
            if (view != null) instance.transform.position = new Vector3(view.pivot.x, 0f, view.pivot.z);
            Undo.RegisterCreatedObjectUndo(instance, "Colocar " + prefab.name);
            Selection.activeGameObject = instance;
        }
    }

    internal static class CityLibraryPaths
    {
        /// <summary>Carpeta Content del paquete, sea cual sea el nombre (URP o HDRP) con que se instaló.</summary>
        public static string Content
        {
            get
            {
                var info = UnityEditor.PackageManager.PackageInfo.FindForAssembly(typeof(CityLibraryPaths).Assembly);
                return (info != null ? info.assetPath : "Packages/com.objetos3d.ciudad") + "/Content";
            }
        }

        public static string Prefab(string id) => Content + "/Prefabs/" + id + ".prefab";
    }

    /// <summary>Comprobación por CLI: carga todos los prefabs del paquete y cuenta referencias rotas.</summary>
    public static class CityLibraryCheck
    {
        public static void Run()
        {
            var guids = AssetDatabase.FindAssets("t:Prefab", new[] { CityLibraryPaths.Content + "/Prefabs" });
            int prefabs = 0, missingScripts = 0, missingMaterials = 0, errorShaders = 0, missingMeshes = 0;
            var broken = new List<string>();
            foreach (string guid in guids)
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                if (prefab == null) { broken.Add(path); continue; }
                prefabs++;
                int scripts = prefab.GetComponentsInChildren<Transform>(true).Sum(t => GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject));
                var renderers = prefab.GetComponentsInChildren<Renderer>(true);
                int nullMats = renderers.Sum(r => r.sharedMaterials.Count(m => m == null));
                int errors = renderers.SelectMany(r => r.sharedMaterials).Count(m => m != null && (m.shader == null || m.shader.name == "Hidden/InternalErrorShader"));
                int meshes = prefab.GetComponentsInChildren<MeshFilter>(true).Count(f => f.sharedMesh == null);
                missingScripts += scripts; missingMaterials += nullMats; errorShaders += errors; missingMeshes += meshes;
                if (scripts + nullMats + errors + meshes > 0) broken.Add(path);
            }
            string json = "{\"contenido\":\"" + CityLibraryPaths.Content + "\",\"prefabs\":" + prefabs + ",\"scriptsFaltantes\":" + missingScripts +
                ",\"materialesFaltantes\":" + missingMaterials + ",\"shadersConError\":" + errorShaders + ",\"mallasFaltantes\":" + missingMeshes +
                ",\"conProblemas\":[" + string.Join(",", broken.Select(b => "\"" + b + "\"")) + "]}";
            string report = Environment.GetEnvironmentVariable("CITY_LIBRARY_REPORT");
            if (!string.IsNullOrEmpty(report)) File.WriteAllText(report, json);
            Debug.Log("Biblioteca: " + json);
        }
    }
}
