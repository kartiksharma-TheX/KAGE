using UnityEngine;
using UnityEngine.SceneManagement;

namespace Kage.Core
{
    /// <summary>
    /// Trigger volume that transitions the player to the next KAGE chapter scene,
    /// optionally setting a GameState flag (e.g. completing a memory or escaping).
    /// </summary>
    [RequireComponent(typeof(Collider))]
    public class ChapterPortal : MonoBehaviour
    {
        public string targetSceneName;
        public string setFlagOnEnter;
        public bool requireInteractKey = false;

        private bool _playerInside;
        private bool _loading;

        private void Awake()
        {
            var col = GetComponent<Collider>();
            if (col != null) col.isTrigger = true;
        }

        private void OnTriggerEnter(Collider other)
        {
            if (!other.CompareTag("Player")) return;
            _playerInside = true;
            if (!requireInteractKey) Transition();
        }

        private void OnTriggerExit(Collider other)
        {
            if (!other.CompareTag("Player")) return;
            _playerInside = false;
        }

        private void Update()
        {
            if (_playerInside && requireInteractKey && UnityEngine.Input.GetKeyDown(KeyCode.E))
                Transition();
        }

        private void Transition()
        {
            if (_loading || string.IsNullOrEmpty(targetSceneName)) return;
            _loading = true;
            if (!string.IsNullOrEmpty(setFlagOnEnter))
                GameState.Flags.Set(setFlagOnEnter, true);
            SceneManager.LoadScene(targetSceneName);
        }
    }
}
