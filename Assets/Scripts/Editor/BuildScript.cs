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
            SceneBuilder.Build(); // ensure the slice scene exists + is in build settings
            EditorUserBuildSettings.SetPlatformSettings("Android", "ScriptingBackend", "il2cpp");
            EditorUserBuildSettings.SetPlatformSettings("Android", "ApiCompatibilityLevel", "NETStandard");
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);

            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = EnabledScenes(),
                locationPathName = AndroidOut,
                target = BuildTarget.Android,
                options = BuildOptions.None,
            });
            Report(report, AndroidOut);
        }

        public static void BuildWindows()
        {
            SceneBuilder.Build(); // ensure the slice scene exists + is in build settings
            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Standalone, ScriptingImplementation.IL2CPP);
            Directory.CreateDirectory(Path.GetDirectoryName(WindowsOut));

            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = EnabledScenes(),
                locationPathName = WindowsOut,
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None,
            });
            Report(report, WindowsOut);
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
                EditorApplication.Exit(1);
            }
        }
    }
}
#endif
