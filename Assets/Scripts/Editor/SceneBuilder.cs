#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Kage.Player;
using Kage.Ai;
using Kage.Core;
using Kage.Puzzles;
using Kage.Save;
using Kage.Ui;
using Kage.Input;

namespace Kage.Editor
{
    /// <summary>
    /// Programmatically assembles the Tsukimori vertical-slice scene from KAGE's real PBR textures,
    /// 8-piece Japanese modular OBJ kit, and audio beds. Idempotent: rebuilds cleanly each run.
    /// </summary>
    public static class SceneBuilder
    {
        private const string ScenePath = "Assets/Scenes/Tsukimori_Street.unity";
        private const string MatDir = "Assets/Materials";

        [MenuItem("KAGE/Build Tsukimori Slice Scene")]
        public static void Build()
        {
            Directory.CreateDirectory("Assets/Scenes");
            Directory.CreateDirectory(MatDir);
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            // Build reusable PBR materials from Assets/Art/Textures/
            var matAsphalt = CreatePbrMaterial("Mat_WetAsphalt", "T_WetAsphalt", new Vector2(8f, 12f));
            var matCedar = CreatePbrMaterial("Mat_CedarWeathered", "T_CedarWeathered", new Vector2(2f, 2f));
            var matConcrete = CreatePbrMaterial("Mat_ConcreteBlock", "T_ConcreteBlock", new Vector2(6f, 2f));
            var matShoji = CreatePbrMaterial("Mat_ShojiPaper", "T_ShojiPaper", new Vector2(1f, 1f));
            var matTatami = CreatePbrMaterial("Mat_Tatami", "T_Tatami", new Vector2(1f, 1f));
            var matMetal = CreatePbrMaterial("Mat_RustedMetal", "T_RustedMetal", new Vector2(1f, 1f));

            BuildAtmosphereAndLighting();
            var lanternLights = BuildStreetAndShrine(matAsphalt, matCedar, matConcrete, matShoji, matTatami, matMetal);
            var dreadBed = BuildAudioBeds();
            var player = BuildPlayer();
            var mirror = BuildMirror(matMetal);
            var kage = BuildKage(player.transform);
            var checkpoint = BuildCheckpoint();
            BuildDirector(player.transform, mirror.transform, checkpoint.transform, lanternLights, dreadBed);
            var cam = player.GetComponentInChildren<Camera>();
            if (cam != null)
            {
                var ct = cam.gameObject.AddComponent<CinematicTension>();
                ct.targetCamera = cam;
                ct.player = player.transform;
                ct.dreadSource = kage.transform;

                var atmo = Object.FindObjectOfType<HorrorAtmosphere>();
                if (atmo != null) atmo.cameraTension = ct;
            }
            var vig = new GameObject("Tension_Vignette").AddComponent<TensionVignette>();
            vig.player = player.transform;
            vig.dreadSource = kage.transform;

            var rain = new GameObject("Rain_VFX").AddComponent<RainVfx>();
            rain.followTarget = player.transform;

            if (cam != null)
            {
                var intro = new GameObject("Opening_Cinematic").AddComponent<OpeningCinematic>();
                intro.playerController = player.GetComponent<FirstPersonController>();
                intro.cameraTransform = cam.transform;
                intro.lookTarget = mirror.transform;
            }
            BuildUi();

            AssetDatabase.SaveAssets();
            EditorSceneManager.SaveScene(scene, ScenePath);
            AddToBuildSettings(ScenePath);
            Debug.Log($"[KAGE] scene built: {ScenePath}");
        }

        private static Material CreatePbrMaterial(string matName, string texFamily, Vector2 tiling)
        {
            string matPath = $"{MatDir}/{matName}.mat";
            var shader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");
            var mat = new Material(shader);
            mat.name = matName;

            string dir = $"Assets/Art/Textures/{texFamily}";
            var baseColor = AssetDatabase.LoadAssetAtPath<Texture2D>($"{dir}/{texFamily}_BaseColor.png");
            var normal = AssetDatabase.LoadAssetAtPath<Texture2D>($"{dir}/{texFamily}_Normal.png");
            var mask = AssetDatabase.LoadAssetAtPath<Texture2D>($"{dir}/{texFamily}_MaskMap.png");

            if (baseColor != null)
            {
                if (mat.HasProperty("_BaseMap")) mat.SetTexture("_BaseMap", baseColor);
                if (mat.HasProperty("_MainTex")) mat.SetTexture("_MainTex", baseColor);
            }
            if (normal != null)
            {
                if (mat.HasProperty("_BumpMap")) mat.SetTexture("_BumpMap", normal);
            }
            if (mask != null && mat.HasProperty("_MetallicGlossMap"))
            {
                mat.SetTexture("_MetallicGlossMap", mask);
            }
            mat.mainTextureScale = tiling;
            if (mat.HasProperty("_BaseMap")) mat.SetTextureScale("_BaseMap", tiling);

            if (File.Exists(matPath)) AssetDatabase.DeleteAsset(matPath);
            AssetDatabase.CreateAsset(mat, matPath);
            return mat;
        }

        private static GameObject PlaceBlenderProp(string assetPath, string name, Vector3 pos, Quaternion rot, Vector3 scale, Material mat, Transform parent)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(assetPath);
            if (prefab == null) return null;
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            go.name = name;
            go.transform.SetParent(parent);
            go.transform.position = pos;
            go.transform.rotation = rot;
            go.transform.localScale = scale;
            if (mat != null)
                foreach (var r in go.GetComponentsInChildren<Renderer>())
                    r.sharedMaterial = mat;
            return go;
        }

        private static GameObject PlaceKitPiece(string kitName, Vector3 pos, Quaternion rot, Vector3 scale, Material mat, Transform parent)
        {
            string path = $"Assets/Art/Environments/{kitName}/{kitName}.obj";
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            GameObject go;
            if (prefab != null)
            {
                go = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            }
            go.name = kitName;
            go.transform.SetParent(parent);
            go.transform.position = pos;
            go.transform.rotation = rot;
            go.transform.localScale = scale;

            if (mat != null)
            {
                foreach (var r in go.GetComponentsInChildren<Renderer>())
                    r.sharedMaterial = mat;
            }
            return go;
        }

        private static void BuildAtmosphereAndLighting()
        {
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.05f, 0.06f, 0.09f);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogColor = new Color(0.03f, 0.04f, 0.06f);
            RenderSettings.fogDensity = 0.045f;

            var moon = new GameObject("Moonlight");
            var light = moon.AddComponent<Light>();
            light.type = LightType.Directional;
            light.color = new Color(0.50f, 0.58f, 0.82f);
            light.intensity = 0.42f;
            light.shadows = LightShadows.Soft;
            moon.transform.rotation = Quaternion.Euler(44f, -32f, 0f);
        }

        private static Light[] BuildStreetAndShrine(
            Material matAsphalt,
            Material matCedar,
            Material matConcrete,
            Material matShoji,
            Material matTatami,
            Material matMetal)
        {
            var env = new GameObject("Environment").transform;

            // Wet asphalt ground plane
            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Street_Ground";
            ground.transform.SetParent(env);
            ground.transform.localScale = new Vector3(4f, 1f, 6f);
            ground.GetComponent<Renderer>().sharedMaterial = matAsphalt;

            // Concrete street walls funneling the player north toward the mirror house
            var wallL = GameObject.CreatePrimitive(PrimitiveType.Cube);
            wallL.name = "Wall_L";
            wallL.transform.SetParent(env);
            wallL.transform.position = new Vector3(-7f, 1.8f, 0f);
            wallL.transform.localScale = new Vector3(0.8f, 3.6f, 36f);
            wallL.GetComponent<Renderer>().sharedMaterial = matConcrete;

            var wallR = GameObject.CreatePrimitive(PrimitiveType.Cube);
            wallR.name = "Wall_R";
            wallR.transform.SetParent(env);
            wallR.transform.position = new Vector3(7f, 1.8f, 0f);
            wallR.transform.localScale = new Vector3(0.8f, 3.6f, 36f);
            wallR.GetComponent<Renderer>().sharedMaterial = matConcrete;

            // Lantern pools guiding the player down the street (Blender Tōrō hero prop when available)
            float[] lanternZ = { 10f, 2f, -5f };
            var lights = new Light[lanternZ.Length];
            for (int i = 0; i < lanternZ.Length; i++)
            {
                float side = (i % 2 == 0) ? -4.5f : 4.5f;
                var lPos = new Vector3(side, 0f, lanternZ[i]);
                if (PlaceBlenderProp("Assets/Art/Props/Stone_Lantern_Toro.obj", $"Toro_Lantern_{i}", lPos, Quaternion.identity, Vector3.one, matConcrete, env) == null)
                    PlaceKitPiece("M_Lantern", lPos, Quaternion.identity, Vector3.one, matMetal, env);

                var bulb = new GameObject($"Lantern_Light_{i}");
                bulb.transform.SetParent(env);
                bulb.transform.position = lPos + new Vector3(0f, 2.2f, 0f);
                var pt = bulb.AddComponent<Light>();
                pt.type = LightType.Point;
                pt.color = new Color(1.0f, 0.72f, 0.36f);
                pt.intensity = 2.8f;
                pt.range = 10f;
                lights[i] = pt;
            }

            // Blender-generated Japanese Torii gate framing the shrine approach
            PlaceBlenderProp("Assets/Art/Props/Shrine_Torii.obj", "Shrine_Torii_Gate", new Vector3(0f, 0f, -6.5f), Quaternion.identity, Vector3.one, matCedar, env);

            // Mirror house / shrine at the end of the street using the modular Japanese OBJ kit
            var shrine = new GameObject("Mirror_Shrine").transform;
            shrine.SetParent(env);
            Vector3 origin = new Vector3(0f, 0f, -11f);

            PlaceKitPiece("M_Floor_Slab", origin, Quaternion.identity, new Vector3(2.2f, 1f, 2f), matCedar, shrine);
            PlaceKitPiece("M_Tatami_Mat", origin + new Vector3(0f, 0.08f, 0.4f), Quaternion.identity, new Vector3(1.5f, 1f, 1.5f), matTatami, shrine);
            PlaceKitPiece("M_Roof_Slab", origin + new Vector3(0f, 3.6f, 0f), Quaternion.identity, new Vector3(2.4f, 1f, 2.2f), matCedar, shrine);

            PlaceKitPiece("M_Pillar", origin + new Vector3(-3.2f, 0f, 1.8f), Quaternion.identity, Vector3.one, matCedar, shrine);
            PlaceKitPiece("M_Pillar", origin + new Vector3(3.2f, 0f, 1.8f), Quaternion.identity, Vector3.one, matCedar, shrine);
            PlaceKitPiece("M_Wall_Corner", origin + new Vector3(-3.6f, 0f, -1.6f), Quaternion.identity, Vector3.one, matCedar, shrine);
            PlaceKitPiece("M_Wall_Corner", origin + new Vector3(3.6f, 0f, -1.6f), Quaternion.Euler(0f, 90f, 0f), Vector3.one, matCedar, shrine);
            PlaceKitPiece("M_Wall_Straight", origin + new Vector3(0f, 0f, -2.0f), Quaternion.identity, new Vector3(2f, 1f, 1f), matCedar, shrine);
            PlaceKitPiece("M_Shoji_Panel", origin + new Vector3(-2.4f, 0f, 1.8f), Quaternion.identity, Vector3.one, matShoji, shrine);
            PlaceKitPiece("M_Shoji_Panel", origin + new Vector3(2.4f, 0f, 1.8f), Quaternion.identity, Vector3.one, matShoji, shrine);
            return lights;
        }

        private static AudioSource BuildAudioBeds()
        {
            var audioRoot = new GameObject("Audio_Beds").transform;
            AttachLoop(audioRoot, "Bed_Rain", "Assets/Audio/Beds/amb_rain_drizzle.ogg", 0.35f, false, Vector3.zero);
            AttachLoop(audioRoot, "Bed_Wind", "Assets/Audio/Beds/amb_wind_low.ogg", 0.25f, false, Vector3.zero);
            return AttachLoop(audioRoot, "Bed_Dread", "Assets/Audio/Music/muz_drone_dread.ogg", 0.45f, true, new Vector3(0f, 1.5f, -10f));
        }

        private static AudioSource AttachLoop(Transform parent, string name, string clipPath, float volume, bool spatial, Vector3 pos)
        {
            var clip = AssetDatabase.LoadAssetAtPath<AudioClip>(clipPath);
            if (clip == null) return null;
            var go = new GameObject(name);
            go.transform.SetParent(parent);
            go.transform.position = pos;
            var src = go.AddComponent<AudioSource>();
            src.clip = clip;
            src.loop = true;
            src.playOnAwake = true;
            src.volume = volume;
            src.spatialBlend = spatial ? 1f : 0f;
            src.maxDistance = 24f;
            return src;
        }

        private static GameObject BuildPlayer()
        {
            var player = new GameObject("Player");
            player.tag = "Player";
            player.transform.position = new Vector3(0f, 0.1f, 14f);

            var cc = player.AddComponent<CharacterController>();
            cc.height = 1.78f;
            cc.radius = 0.3f;

            player.AddComponent<FirstPersonController>();

            var camPivot = new GameObject("CameraPivot");
            camPivot.transform.SetParent(player.transform);
            camPivot.transform.localPosition = new Vector3(0f, 1.66f, 0f);

            var cam = new GameObject("Main Camera");
            cam.tag = "MainCamera";
            cam.transform.SetParent(camPivot.transform);
            var camera = cam.AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.02f, 0.03f, 0.05f);
            camera.farClipPlane = 120f;
            cam.AddComponent<AudioListener>();

            // Flashlight mounted under the camera
            var torch = new GameObject("Flashlight");
            torch.transform.SetParent(cam.transform);
            torch.transform.localPosition = new Vector3(0.18f, -0.12f, 0.25f);
            var spot = torch.AddComponent<Light>();
            spot.type = LightType.Spot;
            spot.color = new Color(1f, 0.94f, 0.80f);
            spot.spotAngle = 42f;
            spot.range = 24f;
            spot.intensity = 3.2f;
            torch.AddComponent<Flashlight>();

            player.AddComponent<Footsteps>();
            player.AddComponent<HeadBob>();
            player.AddComponent<MemoryRecorder>();
            return player;
        }

        private static GameObject BuildMirror(Material frameMat)
        {
            var mirror = new GameObject("Mirror");
            mirror.transform.position = new Vector3(0f, 1.6f, -10.5f);
            mirror.transform.rotation = Quaternion.Euler(0f, 0f, 0f);

            var mesh = mirror.AddComponent<MeshFilter>();
            mesh.mesh = new Mesh();
            var verts = new[] { new Vector3(-1.4f, -1.0f, 0), new Vector3(1.4f, -1.0f, 0), new Vector3(1.4f, 1.0f, 0), new Vector3(-1.4f, 1.0f, 0) };
            mesh.mesh.vertices = verts;
            mesh.mesh.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            mesh.mesh.RecalculateNormals();
            var mr = mirror.AddComponent<MeshRenderer>();
            if (frameMat != null) mr.sharedMaterial = frameMat;
            mirror.AddComponent<ReflectionPuzzle>();
            PlaceBlenderProp("Assets/Art/Props/Mirror_OrnateFrame.obj", "Mirror_Ornate_Frame", Vector3.zero, Quaternion.identity, Vector3.one, frameMat, mirror.transform);
            return mirror;
        }

        private static GameObject BuildKage(Transform player)
        {
            var kage = new GameObject("KAGE");
            kage.transform.position = new Vector3(0f, 0f, -6f);
            var body = kage.AddComponent<CapsuleCollider>();
            body.height = 1.9f;
            kage.AddComponent<KageBrain>();
            var visual = kage.AddComponent<KageEntityVisual>();
            visual.player = player;
            return kage;
        }

        private static GameObject BuildCheckpoint()
        {
            var cp = new GameObject("Checkpoint_Street01");
            cp.transform.position = new Vector3(0f, 1f, 10f);
            var col = cp.AddComponent<BoxCollider>();
            col.isTrigger = true;
            col.size = new Vector3(4f, 2f, 4f);
            cp.AddComponent<Checkpoint>();

            var portal = cp.AddComponent<ChapterPortal>();
            portal.targetSceneName = "School";
            portal.setFlagOnEnter = "chapter_street_complete";
            portal.requireInteractKey = true;

            return cp;
        }

        private static void BuildDirector(Transform player, Transform mirror, Transform checkpoint, Light[] lanternLights, AudioSource dreadBed)
        {
            var go = new GameObject("Slice_Director");
            var stinger = go.AddComponent<AudioSource>();
            stinger.playOnAwake = false;
            stinger.spatialBlend = 0f;

            var atmo = go.AddComponent<HorrorAtmosphere>();
            atmo.player = player;
            atmo.dreadSource = mirror;
            atmo.flickerLights = lanternLights;
            atmo.dreadBed = dreadBed;
            atmo.stingerSource = stinger;
            atmo.bellClip = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Audio/SFX/sfx_bell_distant.wav");
            atmo.swellClip = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Audio/SFX/sfx_kage_swell.wav");

            var dir = go.AddComponent<VerticalSliceDirector>();
            dir.player = player;
            dir.mirror = mirror;
            dir.checkpoint = checkpoint;
            dir.atmosphere = atmo;
        }

        private static void BuildUi()
        {
            var canvas = new GameObject("Canvas");
            canvas.AddComponent<Canvas>();
            canvas.AddComponent<UnityEngine.UI.CanvasScaler>();
            canvas.AddComponent<UnityEngine.UI.GraphicRaycaster>();

            new GameObject("ObjectiveTracker").AddComponent<ObjectiveTracker>();
            new GameObject("SubtitleSystem").AddComponent<SubtitleSystem>();
            new GameObject("TouchControls").AddComponent<TouchControls>();
            new GameObject("MenuSystem").AddComponent<MenuSystem>();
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
