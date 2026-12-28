using UnityEngine;

namespace Kage.Core
{
    /// <summary>
    /// Orchestrates the Tsukimori Street vertical slice loop:
    /// 1) Walk down the lantern-lit street to the Mirror Shrine.
    /// 2) Approach the mirror to trigger the distant bell + dread tightening.
    /// 3) Interact (or get within arm's reach) to trigger the authored blackout + swell scare beat.
    /// 4) Return to the street checkpoint to complete the slice.
    /// </summary>
    public class VerticalSliceDirector : MonoBehaviour
    {
        public Transform player;
        public Transform mirror;
        public Transform checkpoint;
        public HorrorAtmosphere atmosphere;

        private bool _reachedShrine;
        private bool _triggeredMirrorScare;
        private bool _sliceComplete;

        private void Start()
        {
            GameState.Objectives.Add("slice_find_shrine");
        }

        private void Update()
        {
            if (player == null || _sliceComplete) return;

            if (!_reachedShrine && mirror != null)
            {
                float d = Vector3.Distance(player.position, mirror.position);
                if (d < 10f)
                {
                    _reachedShrine = true;
                    GameState.Flags.Set("shrine_reached", true);
                    GameState.Objectives.Complete("slice_find_shrine");
                    GameState.Objectives.Add("slice_inspect_mirror");
                    if (atmosphere != null) atmosphere.PlayDistantBell();
                }
            }
            else if (!_triggeredMirrorScare && mirror != null)
            {
                float d = Vector3.Distance(player.position, mirror.position);
                bool interact = UnityEngine.Input.GetKeyDown(KeyCode.E);
                if (d < 3.2f || (d < 5.5f && interact))
                {
                    _triggeredMirrorScare = true;
                    GameState.Flags.Set("mirror_scare_triggered", true);
                    GameState.Objectives.Complete("slice_inspect_mirror");
                    GameState.Objectives.Add("slice_escape_street");
                    if (atmosphere != null) atmosphere.TriggerBlackout(1.8f);
                }
            }
            else if (_triggeredMirrorScare && checkpoint != null)
            {
                float d = Vector3.Distance(player.position, checkpoint.position);
                if (d < 3.5f)
                {
                    _sliceComplete = true;
                    GameState.Flags.Set("slice_complete", true);
                    GameState.Objectives.Complete("slice_escape_street");
                }
            }
        }
    }
}
