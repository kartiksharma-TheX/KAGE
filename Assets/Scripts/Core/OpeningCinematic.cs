using UnityEngine;
using Kage.Player;

namespace Kage.Core
{
    /// <summary>
    /// Smooth 5.5s opening dolly reveal shot on Tsukimori Street.
    /// Temporarily disables FirstPersonController while gliding down the wet street
    /// toward the Mirror Shrine, then seamlessly restores player control.
    /// Press Space or Escape to skip.
    /// </summary>
    public class OpeningCinematic : MonoBehaviour
    {
        public FirstPersonController playerController;
        public Transform cameraTransform;
        public Transform lookTarget;
        public float duration = 5.5f;
        public Vector3 startOffset = new Vector3(0f, 0.35f, 4.5f);

        private float _elapsed;
        private bool _playing;
        private Vector3 _endLocalPos;
        private Quaternion _endLocalRot;

        private void Start()
        {
            if (cameraTransform == null || playerController == null) return;
            _endLocalPos = cameraTransform.localPosition;
            _endLocalRot = cameraTransform.localRotation;
            playerController.enabled = false;
            _playing = true;
        }

        private void Update()
        {
            if (!_playing) return;

            if (UnityEngine.Input.GetKeyDown(KeyCode.Space) || UnityEngine.Input.GetKeyDown(KeyCode.Escape))
            {
                Finish();
                return;
            }

            _elapsed += Time.deltaTime;
            float t = Mathf.Clamp01(_elapsed / duration);
            // Smoothstep ease-in-out
            float s = t * t * (3f - 2f * t);

            Vector3 startPos = _endLocalPos + startOffset;
            cameraTransform.localPosition = Vector3.Lerp(startPos, _endLocalPos, s);

            if (lookTarget != null)
            {
                var targetRot = Quaternion.LookRotation((lookTarget.position - cameraTransform.position).normalized);
                cameraTransform.rotation = Quaternion.Slerp(targetRot, cameraTransform.parent.rotation * _endLocalRot, s * s);
            }

            if (t >= 1f) Finish();
        }

        private void Finish()
        {
            _playing = false;
            if (cameraTransform != null)
            {
                cameraTransform.localPosition = _endLocalPos;
                cameraTransform.localRotation = _endLocalRot;
            }
            if (playerController != null)
                playerController.enabled = true;
            enabled = false;
        }
    }
}
