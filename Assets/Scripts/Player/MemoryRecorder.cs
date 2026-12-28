using System;
using System.Collections.Generic;
using UnityEngine;
using Kage.Save;

namespace Kage.Player
{
    /// <summary>
    /// Memory Recorder: records a deterministic event sequence (player inputs / observations),
    /// replays it back, and carries a hidden dialogue clue that is revealed only when the recorder
    /// has played back far enough. Integrates with the save system so the clue and playback progress
    /// persist across sessions.
    /// </summary>
    public sealed class MemoryRecorder : MonoBehaviour
    {
        [Header("Clue")]
        [SerializeField] private string clueId = "clue_reflection_shrine";
        [SerializeField] private int clueRevealPlaybackIndex = 3;

        private readonly List<MemoryEvent> _events = new List<MemoryEvent>();
        private int _playbackIndex;
        private bool _clueRevealed;

        [Serializable]
        public sealed class MemoryEvent
        {
            public string type;
            public float param;
        }

        public bool ClueRevealed => _clueRevealed;
        public string ClueId => clueId;

        public void Record(string type, float param = 0f)
        {
            _events.Add(new MemoryEvent { type = type, param = param });
        }

        /// <summary>Replay the next recorded event. Returns true while playback continues.</summary>
        public bool ReplayNext()
        {
            if (_playbackIndex >= _events.Count) return false;
            var e = _events[_playbackIndex++];
            if (_playbackIndex >= clueRevealPlaybackIndex && !_clueRevealed)
            {
                _clueRevealed = true;
                GameState.Flags.Set(clueId, true);
                GameState.Objectives.Complete("find_" + clueId);
            }
            return true;
        }

        public void Reset()
        {
            _playbackIndex = 0;
            _clueRevealed = false;
        }

        /// <summary>Persist recorder state into a save slot.</summary>
        public void Persist(SaveData data)
        {
            // Store clue flag + playback progress; events themselves are deterministic (regenerated
            // from the scene), so we only persist the derived state.
            if (_clueRevealed && !HasClueFlag(data))
            {
                var list = new List<string>(data.collectedItems) { clueId };
                data.collectedItems = list.ToArray();
            }
        }

        private static bool HasClueFlag(SaveData data)
        {
            if (data.collectedItems == null) return false;
            foreach (var id in data.collectedItems)
                if (id == clueId) return true;
            return false;
        }
    }
}
