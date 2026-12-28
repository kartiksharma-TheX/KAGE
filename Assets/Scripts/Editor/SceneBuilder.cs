#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Kage.Player;
using Kage.Ai;
using Kage.Puzzles;
using Kage.Save;
using Kage.Ui;
using Kage.Input;

namespace Kage.Editor
{
    /// <summary>
    /// Programmatically assembles the Tsukimori vertical-slice scene (no hand-authored .unity YAML).
    /// Run in batchmode by CI before the build, or from the Editor menu. Idempotent: it rebuilds the
    /// scene from scratch each run so the slice is always in a known-good state.
    /// </summary>
    public static class SceneBuilder
    {
        private const string ScenePath = "Assets/Scenes/Tsukimori_Street.unity";

        [MenuItem("KAGE/Build Tsukimori Slice Scene")]
        public static void Build()
        {
            Directory.CreateDirectory("Assets/Scenes");
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            BuildLighting();
            BuildGroundAndStreet();
            BuildPlayer();
            BuildMirror();
            BuildKage();
            BuildCheckpoint();
            BuildUi();

            EditorSceneManager.SaveScene(scene, ScenePath);
            AddToBuildSettings(ScenePath);
            Debug.Log($"[KAGE] scene built: {ScenePath}");
        }

        private static void BuildLighting()
        {
            var moon = new GameObject("Moonlight");
            var light = moon.AddComponent<Light>();
            light.type = LightType.Directional;
            light.color = new Color(0.55f, 0.62f, 0.85f);
            light.intensity = 0.35f;
            moon.transform.rotation = Quaternion.Euler(48f, -30f, 0f);

            var ambient = new GameObject("Ambient");
            var amb = ambient.AddComponent<Light>();
            amb.type = LightType.Directional;
            amb.color = new Color(0.2f, 0.22f, 0.3f);
            amb.intensity = 0.12f;
            amb.transform.rotation = Quaternion.Euler(-30f, 120f, 0f);
        }

        private static void BuildGroundAndStreet()
        {
            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Street_Ground";
            ground.transform.localScale = new Vector3(6f, 1f, 6f); // 60m x 60m
            ground.tag = "SurfaceGravel";

            // A row of simple house volumes (kit pieces are swapped in by artists later).
            for (int i = 0; i < 5; i++)
            {
                var house = GameObject.CreatePrimitive(PrimitiveType.Cube);
                house.name = $"House_{i}";
                house.transform.position = new Vector3(-14f + i * 7f, 2f, -18f);
                house.transform.localScale = new Vector3(5f, 4f, 5f);
            }
            // Street walls to funnel the player toward the mirror house.
            var wallL = GameObject.CreatePrimitive(PrimitiveType.Cube);
            wallL.name = "Wall_L";
            wallL.transform.position = new Vector3(-8f, 2f, 0f);
            wallL.transform.localScale = new Vector3(1f, 4f, 40f);
            var wallR = GameObject.CreatePrimitive(PrimitiveType.Cube);
            wallR.name = "Wall_R";
            wallR.transform.position = new Vector3(8f, 2f, 0f);
            wallR.transform.localScale = new Vector3(1f, 4f, 40f);
        }

        private static void BuildPlayer()
        {
            var player = new GameObject("Player");
            player.tag = "Player";
            player.transform.position = new Vector3(0f, 0.1f, 14f);

            var cc = player.AddComponent<CharacterController>();
            cc.height = 1.78f;
            cc.radius = 0.3f;

            var fpc = player.AddComponent<FirstPersonController>();

            var camPivot = new GameObject("CameraPivot");
            camPivot.transform.SetParent(player.transform);
            camPivot.transform.localPosition = new Vector3(0f, 1.66f, 0f);

            var cam = new GameObject("Main Camera");
            cam.tag = "MainCamera";
            cam.transform.SetParent(camPivot.transform);
            var camera = cam.AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = Color.black;
            camera.farClipPlane = 120f;

            // Flashlight mounted under the camera.
            var torch = new GameObject("Flashlight");
            torch.transform.SetParent(cam.transform);
            torch.transform.localPosition = new Vector3(0.18f, -0.12f, 0.25f);
            var spot = torch.AddComponent<Light>();
            spot.type = LightType.Spot;
            spot.color = new Color(1f, 0.95f, 0.82f);
            spot.spotAngle = 38f;
            torch.AddComponent<Flashlight>();

            player.AddComponent<Footsteps>();
            player.AddComponent<HeadBob>();
            player.AddComponent<MemoryRecorder>();
        }

        private static void BuildMirror()
        {
            var mirror = new GameObject("Mirror");
            mirror.transform.position = new Vector3(0f, 1.6f, -10f);
            mirror.transform.rotation = Quaternion.Euler(0f, 0f, 0f); // faces +Z (toward player)
            var mesh = mirror.AddComponent<MeshFilter>();
            mesh.mesh = new Mesh();
            // Simple quad for the mirror surface.
            var verts = new[] { new Vector3(-1.5f, -1f, 0), new Vector3(1.5f, -1f, 0), new Vector3(1.5f, 1f, 0), new Vector3(-1.5f, 1f, 0) };
            mesh.mesh.vertices = verts;
            mesh.mesh.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            mesh.mesh.RecalculateNormals();
            mirror.AddComponent<MeshRenderer>();
            mirror.AddComponent<ReflectionPuzzle>();
        }

        private static void BuildKage()
        {
            var kage = new GameObject("KAGE");
            kage.transform.position = new Vector3(0f, 0f, -6f);
            var body = kage.AddComponent<CapsuleCollider>();
            body.height = 1.9f;
            kage.AddComponent<KageBrain>();
        }

        private static void BuildCheckpoint()
        {
            var cp = new GameObject("Checkpoint_Street01");
            cp.transform.position = new Vector3(0f, 1f, 10f);
            var col = cp.AddComponent<BoxCollider>();
            col.isTrigger = true;
            col.size = new Vector3(4f, 2f, 4f);
            cp.AddComponent<Checkpoint>();
        }

        private static void BuildUi()
        {
            var canvas = new GameObject("Canvas");
            canvas.AddComponent<Canvas>();
            canvas.AddComponent<UnityEngine.UI.CanvasScaler>();
            canvas.AddComponent<UnityEngine.UI.GraphicRaycaster>();

            var tracker = new GameObject("ObjectiveTracker");
            tracker.AddComponent<ObjectiveTracker>();
            var subs = new GameObject("SubtitleSystem");
            subs.AddComponent<SubtitleSystem>();
            var touch = new GameObject("TouchControls");
            touch.AddComponent<TouchControls>();
            var menu = new GameObject("MenuSystem");
            menu.AddComponent<MenuSystem>();
        }

        private static void AddToBuildSettings(string path)
        {
            var scenes = new System.Collections.Generic.List<EditorBuildSettingsScene>();
            foreach (var s in EditorBuildSettings.scenes)
                if (s.path != path) scenes.Add(s);
            scenes.Add(new EditorBuildSettingsScene(path, true));
            EditorBuildSettings.scenes = scenes.ToArray();
        }
    }
}
#endif
