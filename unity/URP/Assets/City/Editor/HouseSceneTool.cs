using UnityEditor;
using UnityEditor.EditorTools;
using UnityEditor.Overlays;
using UnityEditor.ShortcutManagement;
using UnityEngine;

namespace CityCatalog.Editor
{
    // Herramienta global de la Scene view: edita la casa en modo Edit, sin entrar en Play.
    [EditorTool("Construcción de casa")]
    internal sealed class HouseSceneTool : EditorTool
    {
        private GUIContent icon;

        public override GUIContent toolbarIcon
        {
            get
            {
                if (icon != null) return icon;
                var image = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/City/Generated/Thumbnails/city-482.png");
                icon = image != null ? new GUIContent(image, "Construcción de casa · modo de los Sims")
                    : new GUIContent("Casa", "Construcción de casa · modo de los Sims");
                return icon;
            }
        }

        [MenuItem("Ciudad/Modo construcción en la escena")]
        public static void Activate()
        {
            if (SceneView.lastActiveSceneView == null) EditorWindow.GetWindow<SceneView>();
            SceneView.lastActiveSceneView?.Focus();
            ToolManager.SetActiveTool<HouseSceneTool>();
        }

        public static bool IsActive => ToolManager.activeToolType == typeof(HouseSceneTool);

        public override void OnActivated() => HouseBuildMode.Begin();

        public override void OnWillBeDeactivated() => HouseBuildMode.End();

        public override void OnToolGUI(EditorWindow window)
        {
            if (window is SceneView view) HouseBuildMode.SceneGUI(view);
        }
    }

    // Mientras la herramienta está activa, sus atajos tienen prioridad sobre los globales (W, E, Q, Supr...).
    internal sealed class HouseBuildShortcuts : IShortcutContext
    {
        public bool active => HouseSceneTool.IsActive && EditorWindow.focusedWindow is SceneView;
    }

    [Overlay(typeof(SceneView), "ciudad-construccion-casa", "Construcción de casa", true)]
    internal sealed class HouseBuildOverlay : IMGUIOverlay, ITransientOverlay
    {
        public bool visible => HouseSceneTool.IsActive;

        public override void OnGUI() => HouseBuildMode.OverlayGUI();
    }
}
