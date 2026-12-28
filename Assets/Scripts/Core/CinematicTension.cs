using UnityEngine;

namespace Kage.Core
{
    /// <summary>
    /// Subtle diegetic camera tension system: narrows FOV slightly as dread rises near KAGE/Mirror
    /// and supports brief micro-shakes during authored scare beats.
    /// </summary>
    public class CinematicTension : MonoBehaviour
    {
        public Camera targetCamera;
        public Transform player;
        public Transform dreadSource;

        public float baseFov = 62f;
        public float dreadFov = 54f;
        public float maxDistance = 24f;
        public float minDistance = 3.5f;

        private float _shakeTimer;
        private float _shakeIntensity;
        private Vector3 _baseLocalPos;

        private void Awake()
        {
            if (targetCamera == null) targetCamera = GetComponent<Camera>();
            _baseLocalPos = transform.localPosition;
        }

        public void TriggerShake(float duration = 0.45f, float intensity = 0.06f)
        {
            if (PlayerPrefs.GetInt("ReducedMotion", 0) == 1) return;
            _shakeTimer = duration;
            _shakeIntensity = intensity;
        }

        private void Update()
        {
            if (targetCamera != null && player != null && dreadSource != null)
            {
                float dist = Vector3.Distance(player.position, dreadSource.position);
                float t = Mathf.InverseLerp(maxDistance, minDistance, dist);
                t = t * t;
                float desiredFov = Mathf.Lerp(baseFov, dreadFov, t);
                targetCamera.fieldOfView = Mathf.Lerp(targetCamera.fieldOfView, desiredFov, Time.deltaTime * 3.0f);
            }

            if (_shakeTimer > 0f)
            {
                _shakeTimer -= Time.deltaTime;
                transform.localPosition = _baseLocalPos + Random.insideUnitSphere * _shakeIntensity;
                if (_shakeTimer <= 0f)
                    transform.localPosition = _baseLocalPos;
            }
        }
    }
}
