#if UNITY_EDITOR
using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace Kage.Editor
{
    /// <summary>
    /// Batchmode build entry points invoked by CI (no game-ci, so the same in-container licence
    /// activation used for tests applies). Each method builds one target and exits non-zero on
    /// failure so the workflow step fails loudly.
    /// </summary>
    public static class BuildScript
    {
        private const string AndroidOut = "builds/KAGE-Android-ARM64.apk";
        private const string WindowsOut = "builds/KAGE-Windows-x64/KAGE.exe";

        public static void BuildAndroid()
        {
            try
            {
                Debug.Log("[KAGE] BuildAndroid: building scene...");
                SceneBuilder.Build(); // ensure the slice scene exists + is in build settings
                ChapterSceneBuilder.BuildAll(); // ensure all 4 remaining chapter scenes exist + registered
                Debug.Log("[KAGE] BuildAndroid: scene ready, configuring Android...");
                Directory.CreateDirectory(Path.GetDirectoryName(AndroidOut));
                PlayerSettings.companyName = "KAGE";
                PlayerSettings.productName = "KAGE";
                PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.Android, "com.kage.tsukimori");
                EditorUserBuildSettings.SetPlatformSettings("Android", "ScriptingBackend", "il2cpp");
                EditorUserBuildSettings.SetPlatformSettings("Android", "ApiCompatibilityLevel", "NETStandard");
                PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
                PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
                Debug.Log($"[KAGE] IsBuildTargetSupported(Android)={BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android, BuildTarget.Android)}");
                EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);

                Debug.Log("[KAGE] BuildAndroid: starting BuildPlayer...");
                var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
                {
                    scenes = EnabledScenes(),
                    locationPathName = AndroidOut,
                    target = BuildTarget.Android,
                    options = BuildOptions.None,
                });
                Debug.Log($"[KAGE] BuildAndroid: BuildPlayer returned {report.summary.result}");
                Report(report, AndroidOut);
            }
            catch (Exception e)
            {
                Debug.LogError($"[KAGE] BuildAndroid EXCEPTION: {e}");
                EditorApplication.Exit(1);
            }
        }

        public static void BuildWindows()
        {
            try
            {
                Debug.Log("[KAGE] BuildWindows: building scene...");
                SceneBuilder.Build(); // ensure the slice scene exists + is in build settings
                ChapterSceneBuilder.BuildAll(); // ensure all 4 remaining chapter scenes exist + registered
                Debug.Log("[KAGE] BuildWindows: scene ready, configuring Windows...");
                PlayerSettings.companyName = "KAGE";
                PlayerSettings.productName = "KAGE";
                PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.Standalone, "com.kage.tsukimori");
                PlayerSettings.SetScriptingBackend(BuildTargetGroup.Standalone, ScriptingImplementation.Mono2x);
                Directory.CreateDirectory(Path.GetDirectoryName(WindowsOut));
                Debug.Log($"[KAGE] IsBuildTargetSupported(Win64)={BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Standalone, BuildTarget.StandaloneWindows64)}");
                EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Standalone, BuildTarget.StandaloneWindows64);

                Debug.Log("[KAGE] BuildWindows: starting BuildPlayer...");
                var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
                {
                    scenes = EnabledScenes(),
                    locationPathName = WindowsOut,
                    target = BuildTarget.StandaloneWindows64,
                    options = BuildOptions.None,
                });
                Debug.Log($"[KAGE] BuildWindows: BuildPlayer returned {report.summary.result}");
                Report(report, WindowsOut);
            }
            catch (Exception e)
            {
                Debug.LogError($"[KAGE] BuildWindows EXCEPTION: {e}");
                EditorApplication.Exit(1);
            }
        }

        private static string[] EnabledScenes()
        {
            var scenes = new System.Collections.Generic.List<string>();
            foreach (var s in EditorBuildSettings.scenes)
                if (s.enabled) scenes.Add(s.path);
            if (scenes.Count == 0)
                Debug.LogWarning("[KAGE] no scenes enabled in build settings; building with empty scene list.");
            return scenes.ToArray();
        }

        private static void Report(BuildReport report, string outPath)
        {
            if (report.summary.result == BuildResult.Succeeded)
            {
                Debug.Log($"[KAGE] BUILD OK: {outPath} ({report.summary.totalSize} bytes)");
            }
            else
            {
                Debug.LogError($"[KAGE] BUILD FAILED: {report.summary.result} ({report.summary.totalErrors} errors)");
                foreach (var step in report.steps)
                {
                    foreach (var msg in step.messages)
                    {
                        if (msg.type == LogType.Error || msg.type == LogType.Exception || msg.type == LogType.Warning)
                            Debug.LogError($"[KAGE] STEP[{step.name}] {msg.type}: {msg.content}");
                    }
                }
                EditorApplication.Exit(1);
            }
        }
    }
}
#endif
