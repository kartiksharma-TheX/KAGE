using UnityEngine;

namespace Kage.Core
{
    /// <summary>
    /// Final chapter controller inside Reflection_Shrine.
    /// Confronting KAGE triggers Ending C (Last Reflection).
    /// Leaving via the shrine exit triggers Ending A (Dawn) if memories + mirror are resolved,
    /// or Ending B (Empty Village) otherwise.
    /// </summary>
    public class ShrineEndingController : MonoBehaviour
    {
        public Transform player;
        public Transform kage;
        public Transform shrineExit;
        public HorrorAtmosphere atmosphere;
        public EndingScreen endingScreen;

        private bool _resolved;

        private void Update()
        {
            if (_resolved || player == null) return;

            if (kage != null && Vector3.Distance(player.position, kage.position) < 2.8f)
            {
                _resolved = true;
                GameState.Flags.Set("kage_confronted", true);
                if (atmosphere != null) atmosphere.TriggerBlackout(2.2f);
                CommitAndLog();
                return;
            }

            if (shrineExit != null && Vector3.Distance(player.position, shrineExit.position) < 3.2f)
            {
                _resolved = true;
                GameState.Flags.Set("shrine_escaped", true);
                CommitAndLog();
            }
        }

        private void CommitAndLog()
        {
            var ending = EndingSystem.EvaluateEnding();
            EndingSystem.CommitEnding(ending);
            Debug.Log($"[KAGE] Ending reached: {EndingSystem.GetEndingTitle(ending)}");
            if (endingScreen != null) endingScreen.Show(ending);
        }
    }
}
