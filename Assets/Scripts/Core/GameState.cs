using System.Collections.Generic;

namespace Kage
{
    /// <summary>
    /// Global, serialisable game state: flags and the objective tracker. Kept framework-free so it
    /// can be driven from both runtime gameplay and EditMode tests without a scene.
    /// </summary>
    public static class GameState
    {
        private static readonly Dictionary<string, bool> _flags = new Dictionary<string, bool>();
        private static readonly List<string> _objectives = new List<string>();

        public static class Flags
        {
            public static bool Has(string key) => _flags.TryGetValue(key, out var v) && v;

            public static void Set(string key, bool value) => _flags[key] = value;

            public static void Clear() => _flags.Clear();
        }

        public static class Objectives
        {
            public static void Add(string objectiveId)
            {
                if (!_objectives.Contains(objectiveId)) _objectives.Add(objectiveId);
            }

            public static bool IsComplete(string objectiveId) => _objectives.Contains(objectiveId);

            public static void Complete(string objectiveId)
            {
                if (_objectives.Contains(objectiveId)) _objectives.Remove(objectiveId);
            }

            public static IReadOnlyList<string> Active => _objectives;

            public static void Clear() => _objectives.Clear();
        }
    }
}
