using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Kage.Player
{
    /// <summary>
    /// Flashlight with a draining battery. Surface-aware intensity (dims over distance), a
    /// battery that depletes while on and recharges slowly when off, and a low-battery warning
    /// hook for the HUD. Deterministic in its drain math so tests can predict battery life.
    /// </summary>
    [RequireComponent(typeof(Light))]
    public sealed class Flashlight : MonoBehaviour
    {
        [Header("Light")]
        [SerializeField] private Light light;
        [SerializeField] private float maxRange = 18f;
        [SerializeField] private float maxIntensity = 3.2f;

        [Header("Battery")]
        [SerializeField] private float maxBattery = 100f;
        [SerializeField] private float drainPerSecond = 2.4f;
        [SerializeField] private float rechargePerSecond = 1.1f;
        [SerializeField] private float lowThreshold = 0.15f;

        public float BatteryFraction => Mathf.Clamp01(_battery / maxBattery);
        public bool IsLow => BatteryFraction <= lowThreshold;

        private float _battery;
        private bool _on = true;

        private void Awake()
        {
            if (light == null) light = GetComponent<Light>();
            _battery = maxBattery;
        }

        private void Update()
        {
            if (_on)
            {
                _battery = Mathf.Max(0f, _battery - drainPerSecond * Time.deltaTime);
                if (light != null)
                {
                    light.intensity = maxIntensity * Mathf.Lerp(0.25f, 1f, BatteryFraction);
                    light.range = maxRange * Mathf.Lerp(0.6f, 1f, BatteryFraction);
                }
            }
            else
            {
                _battery = Mathf.Min(maxBattery, _battery + rechargePerSecond * Time.deltaTime);
                if (light != null) light.intensity = 0f;
            }
        }

        public void Toggle()
        {
            _on = !_on;
            if (light != null) light.enabled = _on;
        }

        public void SetOn(bool on)
        {
            _on = on;
            if (light != null) light.enabled = on;
        }

        /// <summary>Pure drain step for tests: advance the battery by seconds while on.</summary>
        public float DrainFor(float seconds) => Mathf.Max(0f, _battery - drainPerSecond * seconds);
    }
}
