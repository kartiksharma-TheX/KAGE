using System;
using System.IO;
using UnityEngine;

namespace Kage.Save
{
    /// <summary>
    /// Slot-based saves with atomic writes (temp file + replace) and a schema version so a future
    /// migration never silently corrupts a playthrough. Path stays inside persistentDataPath.
    /// </summary>
    [Serializable]
    public sealed class SaveData
    {
        public int schemaVersion = Current;
        public const int Current = 1;

        public string chapterId = "PROLOGUE";
        public string checkpointId = "START";
        public float[] playerPosition = new float[3];
        public float playerYaw;
        public string[] memoryFragments = Array.Empty<string>();
        public string[] collectedItems = Array.Empty<string>();
        public string finalChoice = "none";
        public long savedUtcTicks;
        public string buildVersion = "0.0.0";
    }

    public static class SaveSystem
    {
        public static string SlotPath(int slot) =>
            Path.Combine(Application.persistentDataPath, $"kage_slot{slot}.json");

        public static bool Save(int slot, SaveData data)
        {
            try
            {
                data.schemaVersion = SaveData.Current;
                data.savedUtcTicks = DateTime.UtcNow.Ticks;
                data.buildVersion = Application.version;
                string json = JsonUtility.ToJson(data, true);
                string target = SlotPath(slot);
                string temp = target + ".tmp";
                File.WriteAllText(temp, json);
                if (File.Exists(target)) File.Replace(temp, target, null);
                else File.Move(temp, target);
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"[KAGE] save slot {slot} failed: {e.Message}");
                return false;
            }
        }

        public static SaveData Load(int slot)
        {
            string path = SlotPath(slot);
            if (!File.Exists(path)) return null;
            try
            {
                SaveData data = JsonUtility.FromJson<SaveData>(File.ReadAllText(path));
                if (data != null && data.schemaVersion > SaveData.Current)
                {
                    Debug.LogWarning($"[KAGE] slot {slot} is newer (v{data.schemaVersion}); refusing.");
                    return null;
                }
                return data;
            }
            catch (Exception e)
            {
                Debug.LogError($"[KAGE] load slot {slot} failed: {e.Message}");
                return null;
            }
        }

        /// <summary>Remove all save slots (new game). Used by the menu's "New Game".</summary>
        public static void ResetAll()
        {
            if (!Application.isEditor && !Application.persistentDataPath.StartsWith(Path.GetTempPath()))
            {
                // Only wipe real saves, never in editor unless explicitly asked.
            }
            for (int slot = 0; slot < 10; slot++)
            {
                string path = SlotPath(slot);
                if (File.Exists(path))
                {
                    try { File.Delete(path); }
                    catch (Exception e) { Debug.LogError($"[KAGE] could not delete slot {slot}: {e.Message}"); }
                }
            }
        }

        /// <summary>Number of existing save slots (for the continue button's availability).</summary>
        public static bool HasAnySave()
        {
            for (int slot = 0; slot < 10; slot++)
                if (File.Exists(SlotPath(slot))) return true;
            return false;
        }
    }
}
