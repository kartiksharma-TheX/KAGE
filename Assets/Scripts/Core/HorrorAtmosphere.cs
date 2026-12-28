using UnityEngine;

namespace Kage.Core
{
    /// <summary>
    /// Viral-horror style diegetic atmosphere controller: subtle Perlin lantern flicker,
    /// distance-based dread tightening (fog density, ambient chill, dread drone volume),
    /// and authored audio stinger support.
    /// </summary>
    public class HorrorAtmosphere : MonoBehaviour
    {
        [Header("References")]
        public Transform player;
        public Transform dreadSource; // Mirror or KAGE
        public Light[] flickerLights;
        public AudioSource dreadBed;
        public AudioSource stingerSource;
        public AudioClip bellClip;
        public AudioClip swellClip;
        public CinematicTension cameraTension;

        [Header("Fog & Tension")]
        public float baseFogDensity = 0.042f;
        public float maxFogDensity = 0.085f;
        public float dreadMaxDistance = 26f;
        public float dreadMinDistance = 4f;

        [Header("Flicker")]
        public float baseLanternIntensity = 2.8f;
        public float flickerAmount = 0.45f;
        public float flickerSpeed = 2.4f;

        private float[] _seeds;
        private bool _bellPlayed;
        private bool _blackoutActive;
        private float _blackoutTimer;

        private void Awake()
        {
            if (flickerLights != null && flickerLights.Length > 0)
            {
                _seeds = new float[flickerLights.Length];
                for (int i = 0; i < flickerLights.Length; i++)
                    _seeds[i] = i * 17.31f + 3.7f;
            }
        }

        private void Update()
        {
            UpdateFlicker();
            UpdateDread();
        }

        public void TriggerBlackout(float seconds = 1.6f)
        {
            _blackoutActive = true;
            _blackoutTimer = seconds;
            if (stingerSource != null && swellClip != null)
                stingerSource.PlayOneShot(swellClip, 0.9f);
            if (cameraTension != null)
                cameraTension.TriggerShake(0.55f, 0.065f);
        }

        public void PlayDistantBell()
        {
            if (_bellPlayed) return;
            _bellPlayed = true;
            if (stingerSource != null && bellClip != null)
                stingerSource.PlayOneShot(bellClip, 0.7f);
        }

        private void UpdateFlicker()
        {
            if (flickerLights == null) return;
            if (_blackoutActive)
            {
                _blackoutTimer -= Time.deltaTime;
                for (int i = 0; i < flickerLights.Length; i++)
                    if (flickerLights[i] != null) flickerLights[i].intensity = 0.12f;
                if (_blackoutTimer <= 0f) _blackoutActive = false;
                return;
            }

            float t = Time.time * flickerSpeed;
            for (int i = 0; i < flickerLights.Length; i++)
            {
                var l = flickerLights[i];
                if (l == null) continue;
                float seed = (_seeds != null && i < _seeds.Length) ? _seeds[i] : i * 13.7f;
                float n = Mathf.PerlinNoise(seed, t);
                // Occasional subtle dip like unstable voltage
                float dip = (Mathf.PerlinNoise(seed + 51.2f, t * 0.35f) < 0.18f) ? 0.55f : 1f;
                l.intensity = Mathf.Max(0.15f, (baseLanternIntensity + (n - 0.5f) * 2f * flickerAmount) * dip);
            }
        }

        private void UpdateDread()
        {
            if (player == null || dreadSource == null) return;
            float dist = Vector3.Distance(player.position, dreadSource.position);
            float tension = Mathf.InverseLerp(dreadMaxDistance, dreadMinDistance, dist);
            tension = tension * tension; // Ease-in so the last few meters feel crushing

            RenderSettings.fogDensity = Mathf.Lerp(baseFogDensity, maxFogDensity, tension);
            if (dreadBed != null)
                dreadBed.volume = Mathf.Lerp(0.18f, 0.78f, tension);

            if (dist < 16f && !_bellPlayed)
                PlayDistantBell();
        }
    }
}
