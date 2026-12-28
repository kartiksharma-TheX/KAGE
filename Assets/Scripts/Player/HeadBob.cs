using UnityEngine;

namespace Kage.Player
{
    /// <summary>
    /// Subtle first-person head-bob tied to Ren's planar speed. Amplitude scales with speed and
    /// is disabled entirely when the player enables "Reduced motion" in accessibility — the
    /// horror must never be gated behind discomfort.
    /// </summary>
    [RequireComponent(typeof(FirstPersonController))]
    public sealed class HeadBob : MonoBehaviour
    {
        [SerializeField] private Transform cameraPivot;
        [SerializeField] private float amplitude = 0.035f;
        [SerializeField] private float frequency = 9f;

        private FirstPersonController _controller;
        private float _phase;
        private Vector3 _baseLocalPosition;

        private void Awake()
        {
            _controller = GetComponent<FirstPersonController>();
            if (cameraPivot != null) _baseLocalPosition = cameraPivot.localPosition;
        }

        private void LateUpdate()
        {
            if (cameraPivot == null) return;
            if (PlayerPrefs.GetInt("kage_reducedmotion", 0) == 1)
            {
                cameraPivot.localPosition = _baseLocalPosition;
                return;
            }

            float speed = _controller.PlanarSpeed;
            if (speed < 0.1f)
            {
                cameraPivot.localPosition = _baseLocalPosition;
                return;
            }

            _phase += Time.deltaTime * frequency * (0.6f + speed * 0.25f);
            float bob = Mathf.Sin(_phase) * amplitude * Mathf.Clamp01(speed / 2f);
            cameraPivot.localPosition = _baseLocalPosition + Vector3.up * bob;
        }
    }
}
