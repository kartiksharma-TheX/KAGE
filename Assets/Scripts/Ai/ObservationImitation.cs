using System;
using UnityEngine;

namespace Kage.Ai
{
    /// <summary>
    /// KAGE's Observation → Imitation state machine — the signature AI of KAGE: THE LAST
    /// REFLECTION. KAGE watches the player (Observation) and, once it has enough signal, mirrors
    /// the player's own behaviour (Imitation) to close distance, then Reveals.
    ///
    /// The transition logic is deliberately PURE and DETERMINISTIC: it depends only on the
    /// observations fed in, never on Time.time, Random, or frame order. This makes it unit-testable
    /// from EditMode (see ObservationImitationTests) and replayable for the encounter director.
    /// The <see cref="KageBrain"/> MonoBehaviour is a thin Unity wrapper that samples the world and
    /// feeds <see cref="Step"/> each frame.
    /// </summary>
    public enum KageState
    {
        Idle,
        Observing,
        Imitating,
        Revealed,
    }

    /// <summary>Observation signal fed into the brain each tick.</summary>
    [Serializable]
    public struct KageObservation
    {
        /// <summary>True when the player is within line of sight of KAGE.</summary>
        public bool PlayerVisible;
        /// <summary>True when the player is currently looking at KAGE.</summary>
        public bool PlayerLookingAtKage;
        /// <summary>Normalised distance to the player (0 = touching, 1 = very far).</summary>
        public float Distance;
        /// <summary>True when KAGE has a recorded behaviour to imitate this tick.</summary>
        public bool HasImitableBehaviour;
    }

    public sealed class ObservationImitation
    {
        public KageState State { get; private set; } = KageState.Idle;

        // Deterministic counters (no RNG, no Time).
        private int _observeTicks;
        private int _imitateTicks;
        private int _ignoreTicks;

        public const int ObserveTicksToImitate = 3;   // sustained observation arms imitation
        public const int ImitateTicksToReveal = 4;    // sustained imitation triggers the reveal
        public const int LookAwayTicksToReset = 5;    // player looks away long enough -> back to observe

        public ObservationImitation() { }

        public void Reset()
        {
            State = KageState.Idle;
            _observeTicks = 0;
            _imitateTicks = 0;
            _ignoreTicks = 0;
        }

        /// <summary>
        /// Advance the machine one tick from the given observation. Pure: same input sequence always
        /// yields the same state sequence.
        /// </summary>
        public KageState Step(KageObservation obs)
        {
            switch (State)
            {
                case KageState.Idle:
                    State = obs.PlayerVisible ? KageState.Observing : KageState.Idle;
                    break;

                case KageState.Observing:
                    if (!obs.PlayerVisible)
                    {
                        // lost the player: start a brief ignore window before fully resetting
                        _ignoreTicks++;
                        if (_ignoreTicks >= LookAwayTicksToReset)
                        {
                            Reset();
                        }
                    }
                    else
                    {
                        _ignoreTicks = 0;
                        if (obs.PlayerLookingAtKage)
                        {
                            // player is staring — KAGE holds still and keeps observing
                            _observeTicks++;
                        }
                        else
                        {
                            // player is not watching — observation accumulates toward imitation
                            _observeTicks++;
                        }

                        if (_observeTicks >= ObserveTicksToImitate && obs.HasImitableBehaviour)
                            State = KageState.Imitating;
                    }
                    break;

                case KageState.Imitating:
                    if (!obs.PlayerVisible || !obs.HasImitableBehaviour)
                    {
                        // imitation broken — fall back to observing
                        State = KageState.Observing;
                        _observeTicks = Mathf.Max(_observeTicks - 1, 0);
                        _imitateTicks = 0;
                    }
                    else
                    {
                        _imitateTicks++;
                        if (_imitateTicks >= ImitateTicksToReveal)
                            State = KageState.Revealed;
                    }
                    break;

                case KageState.Revealed:
                    // terminal for this encounter; director decides when to start a new one
                    break;
            }

            return State;
        }
    }

    /// <summary>
    /// MonoBehaviour wrapper: samples the world each frame and drives a pure
    /// <see cref="ObservationImitation"/> brain. Keeping the logic in the plain class is what makes
    /// it deterministic and testable; this wrapper only reads Unity state.
    /// </summary>
    [RequireComponent(typeof(Transform))]
    public sealed class KageBrain : MonoBehaviour
    {
        [Header("Target")]
        [SerializeField] private Transform player;
        [SerializeField] private float observeRange = 12f;
        [SerializeField] private float imitateRange = 6f;

        [Header("Vision")]
        [SerializeField] private float fieldOfView = 110f;

        private readonly ObservationImitation _brain = new ObservationImitation();
        private Vector3 _lastPlayerPos;
        private bool _hasLastPos;

        public KageState CurrentState => _brain.State;

        private void Reset()
        {
            player = GameObject.FindGameObjectWithTag("Player")?.transform;
        }

        private void Update()
        {
            if (player == null) return;

            float dist = Vector3.Distance(transform.position, player.position);
            KageObservation obs = new KageObservation
            {
                PlayerVisible = dist <= observeRange && HasLineOfSight(player.position),
                PlayerLookingAtKage = IsPlayerLookingAt(dist),
                Distance = Mathf.Clamp01(dist / observeRange),
                HasImitableBehaviour = dist <= imitateRange && _hasLastPos &&
                    (player.position - _lastPlayerPos).sqrMagnitude > 1e-4f,
            };
            _brain.Step(obs);

            _lastPlayerPos = player.position;
            _hasLastPos = true;
        }

        private bool HasLineOfSight(Vector3 target)
        {
            return !Physics.Raycast(transform.position, (target - transform.position).normalized,
                                    Vector3.Distance(transform.position, target),
                                    (int)(1u << LayerMask.NameToLayer("KageVision")),
                                    QueryTriggerInteraction.Collide);
        }

        private bool IsPlayerLookingAt(float distance)
        {
            if (player == null) return false;
            Vector3 dir = transform.position - player.position;
            float angle = Vector3.Angle(dir.normalized, player.forward);
            return angle < fieldOfView * 0.5f;
        }

        public void ResetEncounter() => _brain.Reset();
    }
}
