using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace CityCatalog.Editor
{
    // Evidencia visual en motor (parte de U2): capturas desde la escena piloto, a 1,65 m de altura de ojos.
    public static class CityCatalogCapture
    {
        // Vistas de la escena piloto del paso 12 (casa de dos ambientes, ojos a 1,65 m).
        private static readonly (string name, Vector3 eye, Vector3 target)[] Views =
        {
            ("dormitorio-cama", new Vector3(1.5f, 1.65f, -0.4f), new Vector3(-1.2f, 0.5f, 0.6f)),
            ("dormitorio-placard", new Vector3(-0.4f, 1.65f, -1.4f), new Vector3(1.0f, 1.0f, 1.5f)),
            ("comedor", new Vector3(5.5f, 1.65f, -1.4f), new Vector3(4.2f, 0.7f, 0.8f)),
            ("comedor-hacia-dormitorio", new Vector3(5.4f, 1.65f, 1.2f), new Vector3(1.0f, 1.0f, -0.2f)),
            ("entrada", new Vector3(4f, 1.65f, -4.8f), new Vector3(4f, 1.2f, -1.8f)),
            ("calle-mobiliario", new Vector3(-2f, 1.65f, -3.2f), new Vector3(0f, 1.2f, -8f)),
            ("calle-plaza", new Vector3(6f, 1.65f, -3.5f), new Vector3(8f, 0.8f, -8f)),
        };

        [MenuItem("Ciudad/Capturar vistas de evidencia")]
        public static void Capture()
        {
            bool hdrp = GraphicsSettings.defaultRenderPipeline != null && GraphicsSettings.defaultRenderPipeline.GetType().Name.Contains("HD");
            string pipeline = hdrp ? "HDRP" : "URP";
            EditorSceneManager.OpenScene("Assets/City/Generated/EscenaPiloto.unity");
            var sun = Object.FindAnyObjectByType<Light>();
            if (sun != null)
            {
                sun.intensity = hdrp ? 30000f : 1.4f;   // HDRP usa lux físicos
                sun.transform.rotation = Quaternion.Euler(40, -140, 0);
                sun.shadows = LightShadows.Soft;
            }
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.45f, 0.48f, 0.52f);
            string outDir = Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Catalogo/registro/evidencias/" + (System.Environment.GetEnvironmentVariable("CITY_EVIDENCIA") ?? "paso-10-unity") + "/capturas"));
            Directory.CreateDirectory(outDir);
            var go = new GameObject("Cámara de evidencia");
            var cam = go.AddComponent<Camera>();
            cam.fieldOfView = 60;
            cam.nearClipPlane = 0.02f;
            var rt = new RenderTexture(1600, 1000, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4 };
            cam.targetTexture = rt;
            foreach (var view in Views)
            {
                go.transform.position = view.eye;
                go.transform.LookAt(view.target);
                for (int i = 0; i < 8; i++) cam.Render();   // varias pasadas para estabilizar exposición y sombras
                RenderTexture.active = rt;
                var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
                tex.Apply();
                File.WriteAllBytes(Path.Combine(outDir, $"{pipeline}-{view.name}.png"), tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
            }
            RenderTexture.active = null;
            cam.targetTexture = null;
            Object.DestroyImmediate(rt);
            Object.DestroyImmediate(go);
            Debug.Log($"Ciudad: {Views.Length} capturas {pipeline} en {outDir}");
        }
    }
}
