#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Kage.Core;
using Kage.Player;
using Kage.Ai;
using Kage.Puzzles;

namespace Kage.Editor
{
    /// <summary>
    /// Generates the four remaining KAGE chapter scenes using the shared PBR materials,
    /// modular Japanese OBJ kit, atmospheric lighting/fog presets, and audio beds.
    /// </summary>
    public static class ChapterSceneBuilder
    {
        private static readonly string[] Scenes =
        {
            "Assets/Scenes/School.unity",
            "Assets/Scenes/Mori_Residence.unity",
            "Assets/Scenes/Silent_Forest.unity",
            "Assets/Scenes/Reflection_Shrine.unity"
        };

        [MenuItem("KAGE/Build All Chapter Scenes")]
        public static void BuildAll()
        {
            Directory.CreateDirectory("Assets/Scenes");
            BuildSchool();
            BuildMoriResidence();
            BuildSilentForest();
            BuildReflectionShrine();
            Debug.Log("[KAGE] All 4 chapter scenes built.");
        }

        private static void BuildSchool()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            SetAtmosphere(new Color(0.04f, 0.05f, 0.06f), new Color(0.02f, 0.03f, 0.04f), 0.055f);
            AddLight("Fluorescent_A", new Vector3(0f, 3.2f, 4f), new Color(0.75f, 0.88f, 0.82f), 2.4f, 12f);
            AddLight("Fluorescent_B", new Vector3(0f, 3.2f, -6f), new Color(0.70f, 0.82f, 0.78f), 1.8f, 10f);

            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "School_Floor";
            floor.transform.localScale = new Vector3(2f, 1f, 5f);
            ApplyMat(floor, "Assets/Materials/Mat_ConcreteBlock.mat");

            AddBed("Bed_Hum", "Assets/Audio/Beds/amb_electrical_hum.ogg", 0.35f);
            AddPlayer(new Vector3(0f, 0.1f, 12f));
            AddPortal("Portal_To_Mori", new Vector3(0f, 1f, -12f), "Mori_Residence", "chapter_school_complete");

            SaveAndRegister(scene, Scenes[0]);
        }

        private static void BuildMoriResidence()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            SetAtmosphere(new Color(0.05f, 0.04f, 0.04f), new Color(0.03f, 0.02f, 0.02f), 0.048f);
            AddLight("Hall_Lantern", new Vector3(0f, 2.2f, 0f), new Color(1.0f, 0.70f, 0.34f), 2.8f, 11f);

            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Mori_Tatami_Floor";
            floor.transform.localScale = new Vector3(3f, 1f, 3f);
            ApplyMat(floor, "Assets/Materials/Mat_Tatami.mat");

            AddBed("Bed_Rain", "Assets/Audio/Beds/amb_rain_drizzle.ogg", 0.35f);
            AddPlayer(new Vector3(0f, 0.1f, 8f));
            AddPortal("Portal_To_Forest", new Vector3(0f, 1f, -8f), "Silent_Forest", "memories_complete");

            SaveAndRegister(scene, Scenes[1]);
        }

        private static void BuildSilentForest()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            SetAtmosphere(new Color(0.03f, 0.04f, 0.07f), new Color(0.02f, 0.03f, 0.05f), 0.068f);

            var moon = new GameObject("Forest_Moon");
            var l = moon.AddComponent<Light>();
            l.type = LightType.Directional;
            l.color = new Color(0.45f, 0.56f, 0.85f);
            l.intensity = 0.38f;
            moon.transform.rotation = Quaternion.Euler(40f, -25f, 0f);

            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Forest_Ground";
            ground.transform.localScale = new Vector3(6f, 1f, 6f);
            ApplyMat(ground, "Assets/Materials/Mat_WetAsphalt.mat");

            AddBed("Bed_Forest", "Assets/Audio/Beds/amb_forest_night.ogg", 0.45f);
            AddBed("Bed_Wind", "Assets/Audio/Beds/amb_wind_low.ogg", 0.30f);
            var forestPlayer = AddPlayer(new Vector3(0f, 0.1f, 16f));
            var forestRain = new GameObject("Forest_Rain_VFX").AddComponent<RainVfx>();
            forestRain.followTarget = forestPlayer.transform;
            AddPortal("Portal_To_Shrine", new Vector3(0f, 1f, -14f), "Reflection_Shrine", "chapter_forest_complete");

            SaveAndRegister(scene, Scenes[2]);
        }

        private static void BuildReflectionShrine()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            SetAtmosphere(new Color(0.02f, 0.03f, 0.05f), new Color(0.01f, 0.02f, 0.04f), 0.060f);
            AddLight("Shrine_Glow", new Vector3(0f, 2.5f, -6f), new Color(0.55f, 0.68f, 1.0f), 2.5f, 12f);

            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Shrine_Floor";
            floor.transform.localScale = new Vector3(3f, 1f, 3f);
            ApplyMat(floor, "Assets/Materials/Mat_CedarWeathered.mat");

            var mirror = new GameObject("Shrine_Mirror");
            mirror.transform.position = new Vector3(0f, 1.6f, -8f);
            mirror.AddComponent<MeshFilter>().mesh = new Mesh();
            mirror.AddComponent<MeshRenderer>();
            mirror.AddComponent<ReflectionPuzzle>();

            var kage = new GameObject("KAGE");
            kage.transform.position = new Vector3(0f, 0f, -5f);
            kage.AddComponent<CapsuleCollider>().height = 1.9f;
            kage.AddComponent<KageBrain>();
            var kageVisual = kage.AddComponent<KageEntityVisual>();

            AddBed("Bed_Dread", "Assets/Audio/Music/muz_drone_dread.ogg", 0.55f);
            var player = AddPlayer(new Vector3(0f, 0.1f, 10f));
            kageVisual.player = player.transform;

            var exit = new GameObject("Shrine_Exit");
            exit.transform.position = new Vector3(0f, 0.5f, 14f);

            var enderGo = new GameObject("Shrine_Ending_Controller");
            var ender = enderGo.AddComponent<ShrineEndingController>();
            var endScreen = enderGo.AddComponent<EndingScreen>();
            ender.player = player.transform;
            ender.kage = kage.transform;
            ender.shrineExit = exit.transform;
            ender.endingScreen = endScreen;

            var shrineVig = new GameObject("Shrine_Tension_Vignette").AddComponent<TensionVignette>();
            shrineVig.player = player.transform;
            shrineVig.dreadSource = kage.transform;

            SaveAndRegister(scene, Scenes[3]);
        }

        private static void SetAtmosphere(Color ambient, Color fogColor, float fogDensity)
        {
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = ambient;
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogColor = fogColor;
            RenderSettings.fogDensity = fogDensity;
        }

        private static void AddLight(string name, Vector3 pos, Color color, float intensity, float range)
        {
            var go = new GameObject(name);
            go.transform.position = pos;
            var pt = go.AddComponent<Light>();
            pt.type = LightType.Point;
            pt.color = color;
            pt.intensity = intensity;
            pt.range = range;
        }

        private static void ApplyMat(GameObject go, string matPath)
        {
            var mat = AssetDatabase.LoadAssetAtPath<Material>(matPath);
            if (mat != null)
            {
                var r = go.GetComponent<Renderer>();
                if (r != null) r.sharedMaterial = mat;
            }
        }

        private static void AddBed(string name, string clipPath, float vol)
        {
            var clip = AssetDatabase.LoadAssetAtPath<AudioClip>(clipPath);
            if (clip == null) return;
            var go = new GameObject(name);
            var src = go.AddComponent<AudioSource>();
            src.clip = clip;
            src.loop = true;
            src.playOnAwake = true;
            src.volume = vol;
            src.spatialBlend = 0f;
        }

        private static GameObject AddPlayer(Vector3 pos)
        {
            var player = new GameObject("Player");
            player.tag = "Player";
            player.transform.position = pos;
            player.AddComponent<CharacterController>().height = 1.78f;
            player.AddComponent<FirstPersonController>();
            player.AddComponent<Footsteps>();
            player.AddComponent<HeadBob>();
            player.AddComponent<MemoryRecorder>();

            var cam = new GameObject("Main Camera");
            cam.tag = "MainCamera";
            cam.transform.SetParent(player.transform);
            cam.transform.localPosition = new Vector3(0f, 1.66f, 0f);
            cam.AddComponent<Camera>();
            cam.AddComponent<AudioListener>();
            return player;
        }

        private static void AddPortal(string name, Vector3 pos, string targetScene, string flagOnEnter)
        {
            var go = new GameObject(name);
            go.transform.position = pos;
            var col = go.AddComponent<BoxCollider>();
            col.isTrigger = true;
            col.size = new Vector3(4f, 2.5f, 2f);
            var p = go.AddComponent<ChapterPortal>();
            p.targetSceneName = targetScene;
            p.setFlagOnEnter = flagOnEnter;
        }

        private static void SaveAndRegister(UnityEngine.SceneManagement.Scene scene, string path)
        {
            EditorSceneManager.SaveScene(scene, path);
            var list = new List<EditorBuildSettingsScene>();
            foreach (var s in EditorBuildSettings.scenes)
                if (s.path != path) list.Add(s);
            list.Add(new EditorBuildSettingsScene(path, true));
            EditorBuildSettings.scenes = list.ToArray();
        }
    }
}
#endif
