using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace CityCatalog.Editor
{
    // Capturas de las uniones entre muros, parapetos, fajas, zócalos y frontones de las casas de verificación.
    // Uso: Unity -batchmode -projectPath unity/HDRP -executeMethod CityCatalog.Editor.HouseJointCapture.Run -quit
    public static class HouseJointCapture
    {
        private static readonly (string name, Vector3 eye, Vector3 target)[] Flat =
        {
            ("plana-general", new Vector3(24, 9, -10), new Vector3(8, 1.5f, 5)),
            ("plana-esquina-azotea", new Vector3(18.2f, 4.4f, -2.2f), new Vector3(16, 3.2f, 0)),
            ("plana-esquina-zocalo", new Vector3(17.8f, 1.0f, -1.8f), new Vector3(16, .4f, 0)),
            ("plana-esquina-concava", new Vector3(6, 2.2f, 11), new Vector3(8, 2.2f, 4)),
            ("plana-parapeto-concavo", new Vector3(6, 5.5f, 10), new Vector3(8, 3.3f, 4)),
            ("plana-interior", new Vector3(13, 1.65f, 3.5f), new Vector3(16, 1.5f, 0))
        };

        private static readonly (string name, Vector3 eye, Vector3 target)[] Upper =
        {
            ("alta-general", new Vector3(26, 12, -12), new Vector3(8, 3, 6)),
            ("alta-faja", new Vector3(1, 3.8f, 15.5f), new Vector3(4, 3.1f, 12)),
            ("alta-fronton", new Vector3(8, 7.5f, 17.5f), new Vector3(8, 7, 12)),
            ("alta-parapeto", new Vector3(18.5f, 5.5f, -3), new Vector3(16, 3.3f, 0)),
            ("alta-esquina-ladrillo", new Vector3(17.8f, 1.4f, -1.8f), new Vector3(16, 1, 0))
        };

        public static void Run()
        {
            string output = Environment.GetEnvironmentVariable("CITY_HOUSE_EVIDENCE");
            if (string.IsNullOrEmpty(output))
                output = Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Catalogo/registro/evidencias/paso-43-uniones"));
            Directory.CreateDirectory(output);
            var flat = HouseVerification.Example(false);
            flat.name = "Captura · Uniones planta baja";
            // Pintura exterior en la esquina sudeste para revisar la continuidad de la terminación.
            flat.paints.Add(new HouseWallPaint { edge = new HouseEdge(0, 3, 0, true), positive = false, material = "pintura_antracita" });
            flat.paints.Add(new HouseWallPaint { edge = new HouseEdge(0, 4, 0, false), positive = true, material = "pintura_antracita" });
            var upper = HouseVerification.Example(true);
            upper.name = "Captura · Uniones dos pisos";
            Capture(flat, Flat, output);
            Capture(upper, Upper, output);
            Debug.Log("Uniones de casas · capturas en " + output);
        }

        private static void Capture(HousePlan plan, (string name, Vector3 eye, Vector3 target)[] views, string output)
        {
            string path = HouseBuild.Publish(plan, out _);
            try
            {
                EditorSceneManager.OpenScene(path + "/Recorrido.unity");
                bool hdrp = GraphicsSettings.defaultRenderPipeline?.GetType().Name.Contains("HD") == true;
                string pipeline = hdrp ? "HDRP" : "URP";
                var holder = new GameObject("Cámara de captura");
                var camera = holder.AddComponent<Camera>();
                camera.fieldOfView = 55;
                camera.nearClipPlane = .02f;
                var target = new RenderTexture(1600, 1000, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4 };
                camera.targetTexture = target;
                foreach (var view in views)
                {
                    holder.transform.position = view.eye;
                    holder.transform.LookAt(view.target);
                    for (int i = 0; i < 8; i++) camera.Render();
                    RenderTexture.active = target;
                    var texture = new Texture2D(target.width, target.height, TextureFormat.RGB24, false);
                    texture.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0);
                    texture.Apply();
                    File.WriteAllBytes(Path.Combine(output, $"{pipeline}-{view.name}.png"), texture.EncodeToPNG());
                    Object.DestroyImmediate(texture);
                }
                RenderTexture.active = null;
                camera.targetTexture = null;
                Object.DestroyImmediate(target);
                Object.DestroyImmediate(holder);
            }
            finally
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                AssetDatabase.DeleteAsset(path);
            }
        }
    }
}
