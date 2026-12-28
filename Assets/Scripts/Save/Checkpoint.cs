using UnityEngine;

namespace Kage.Save
{
    /// <summary>
    /// A checkpoint volume. When Ren enters, it writes a save (position + flags) and fires a
    /// one-shot "safe" beat — the quiet moment before the next authored scare. Checkpoints are
    /// the game's mercy system: brutal intensity, but never unfair.
    /// </summary>
    [RequireComponent(typeof(Collider))]
    public sealed class Checkpoint : MonoBehaviour
    {
        [SerializeField] private string checkpointId = "cp_street_01";
        [SerializeField] private int slot = 0;
        [SerializeField] private bool autoSave = true;

        private bool _fired;

        private void Reset()
        {
            var col = GetComponent<Collider>();
            col.isTrigger = true;
        }

        private void OnTriggerEnter(Collider other)
        {
            if (_fired || !other.CompareTag("Player")) return;
            _fired = true;

            var data = new SaveData
            {
                sceneName = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name,
                playerPosition = other.transform.position,
                playerRotation = other.transform.rotation,
                checkpointId = checkpointId,
                playTimeSeconds = Time.time,
            };

            if (autoSave) SaveSystem.Save(slot, data);

            // Quiet beat: clear active objectives so the player breathes before the next one.
            GameState.Objectives.Clear();

            Debug.Log($"[KAGE] checkpoint '{checkpointId}' reached — saved to slot {slot}.");
        }
    }
}
