using UnityEngine;

namespace Kage.Player
{
    /// <summary>
    /// Surface-aware footsteps. Distance-based (not time-based) so the cadence matches Ren's
    /// actual movement, and quieter when crouching. The surface underfoot is read from the
    /// collider the player is standing on, so concrete, gravel, wood and water sound different.
    /// </summary>
    [RequireComponent(typeof(FirstPersonController))]
    public sealed class Footsteps : MonoBehaviour
    {
        [Header("Cadence")]
        [SerializeField] private float walkStride = 2.1f;   // metres per step
        [SerializeField] private float runStride = 2.8f;
        [SerializeField] private float crouchStride = 1.4f;

        [Header("Audio")]
        [SerializeField] private AudioSource audioSource;
        [SerializeField] private AudioClip[] concreteSteps;
        [SerializeField] private AudioClip[] gravelSteps;
        [SerializeField] private AudioClip[] woodSteps;
        [SerializeField] private AudioClip[] waterSteps;

        private FirstPersonController _controller;
        private float _lastDistance;

        private void Awake()
        {
            _controller = GetComponent<FirstPersonController>();
            if (audioSource == null) audioSource = GetComponent<AudioSource>();
            _lastDistance = _controller.DistanceWalked;
        }

        private void Update()
        {
            float walked = _controller.DistanceWalked - _lastDistance;
            float stride = _controller.IsCrouching ? crouchStride
                         : _controller.IsRunning ? runStride : walkStride;

            if (walked >= stride)
            {
                _lastDistance = _controller.DistanceWalked;
                PlayStep();
            }
        }

        private void PlayStep()
        {
            if (audioSource == null) return;
            AudioClip[] bank = PickSurfaceBank();
            if (bank == null || bank.Length == 0) return;

            float volume = _controller.IsCrouching ? 0.25f
                         : _controller.IsRunning ? 1f : 0.6f;
            audioSource.PlayOneShot(bank[Random.Range(0, bank.Length)], volume);
        }

        private AudioClip[] PickSurfaceBank()
        {
            // Raycast down to find the surface Ren is standing on.
            if (Physics.Raycast(transform.position + Vector3.up * 0.1f, Vector3.down, out RaycastHit hit, 2f))
            {
                string tag = hit.collider.tag;
                if (tag == "SurfaceGravel") return gravelSteps;
                if (tag == "SurfaceWood") return woodSteps;
                if (tag == "SurfaceWater") return waterSteps;
            }
            return concreteSteps;
        }
    }
}
