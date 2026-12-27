using System.Collections.Generic;
using UnityEngine;

namespace Kage.Ai
{
    /// <summary>
    /// Deterministic encounter director. Decides WHEN a KAGE encounter starts, based only on
    /// scripted triggers (chapter/zone/flags) and a seeded rhythm — never on wall-clock time or
    /// unseeded Random. The same trigger set always produces the same encounter order, so PlayMode
    /// tests can assert the director's decisions.
    /// </summary>
    public sealed class EncounterDirector
    {
        private readonly List<EncounterTrigger> _pending = new List<EncounterTrigger>();
        private readonly Queue<EncounterTrigger> _due = new Queue<EncounterTrigger>();
        private int _seed;

        public EncounterDirector(int seed) => _seed = seed;

        /// <summary>A scripted condition that, once satisfied, queues an encounter.</summary>
        public sealed class EncounterTrigger
        {
            public string id;
            public System.Func<bool> condition;
            public int weight;
        }

        public void AddTrigger(string id, System.Func<bool> condition, int weight = 1)
        {
            _pending.Add(new EncounterTrigger { id = id, condition = condition, weight = weight });
        }

        /// <summary>
        /// Evaluate all triggers; any satisfied trigger is queued. Returns the id of the encounter
        /// that should start now, or null. Deterministic given the same trigger set.
        /// </summary>
        public string Evaluate()
        {
            foreach (var t in _pending)
            {
                if (t.condition == null) continue;
                if (t.condition())
                {
                    _due.Enqueue(t);
                    _pending.Remove(t);
                }
            }
            return _due.Count > 0 ? _due.Dequeue().id : null;
        }

        public int PendingCount => _due.Count;

        /// <summary>Deterministic pseudo-random in [0,1) from the seed — for pacing, not for logic.</summary>
        public float NextRhythm()
        {
            // xorshift32, seeded — reproducible across runs and platforms.
            uint x = (uint)_seed;
            x ^= x << 13; x ^= x >> 17; x ^= x << 5;
            _seed = (int)x;
            return (x % 10000u) / 10000f;
        }
    }

    /// <summary>Unity wrapper that owns one <see cref="EncounterDirector"/> per zone.</summary>
    public sealed class EncounterDirectorBehaviour : MonoBehaviour
    {
        [SerializeField] private int seed = 20261227;
        [SerializeField] private string zoneId = "Tsukimori_Street";

        private EncounterDirector _director;

        private void Awake() => _director = new EncounterDirector(seed);

        private void OnEnable()
        {
            // Example deterministic triggers; the vertical slice wires real zone flags here.
            _director.AddTrigger("KAGE_FIRST_MEET", () => GameState.Flags.Has("kage_intro_done") == false, 1);
        }

        private void Update()
        {
            string id = _director.Evaluate();
            if (id != null)
            {
                Debug.Log($"[KAGE][{zoneId}] encounter started: {id}");
                GameState.Flags.Set(id, true);
            }
        }
    }
}
