namespace Kage.Core
{
    public enum KageChapter
    {
        TsukimoriStreet,
        School,
        MoriResidence,
        SilentForest,
        ReflectionShrine
    }

    public enum KageEnding
    {
        None,
        Dawn,           // Ending A: memories complete + mirror aligned + escaped
        EmptyVillage,   // Ending B: escaped without resolving the reflection
        LastReflection  // Ending C: stayed / confronted KAGE inside the mirror shrine
    }

    /// <summary>
    /// Evaluates KAGE's canonical 3-ending structure from GameState flags
    /// and tracks chapter progression across the five locations.
    /// </summary>
    public static class EndingSystem
    {
        public static KageEnding EvaluateEnding()
        {
            if (GameState.Flags.Has("kage_confronted"))
                return KageEnding.LastReflection;

            if (GameState.Flags.Has("memories_complete") &&
                GameState.Flags.Has("mirror_aligned") &&
                GameState.Flags.Has("shrine_escaped"))
                return KageEnding.Dawn;

            if (GameState.Flags.Has("shrine_escaped"))
                return KageEnding.EmptyVillage;

            return KageEnding.None;
        }

        public static void CommitEnding(KageEnding ending)
        {
            switch (ending)
            {
                case KageEnding.Dawn:
                    GameState.Flags.Set("ending_dawn", true);
                    break;
                case KageEnding.EmptyVillage:
                    GameState.Flags.Set("ending_empty_village", true);
                    break;
                case KageEnding.LastReflection:
                    GameState.Flags.Set("ending_last_reflection", true);
                    break;
            }
        }

        public static string GetEndingTitle(KageEnding ending)
        {
            switch (ending)
            {
                case KageEnding.Dawn: return "Ending A — Dawn";
                case KageEnding.EmptyVillage: return "Ending B — Empty Village";
                case KageEnding.LastReflection: return "Ending C — Last Reflection";
                default: return string.Empty;
            }
        }
    }
}
