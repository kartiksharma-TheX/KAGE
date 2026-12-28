using UnityEngine;

namespace Kage.Core
{
    /// <summary>
    /// Atmospheric falling rain VFX using a player-tracking ParticleSystem.
    /// Zero external asset dependencies; tuned for dark Japanese street lighting.
    /// </summary>
    public class RainVfx : MonoBehaviour
    {
        public Transform followTarget;
        public float spawnHeight = 14f;
        public float radius = 14f;
        public int maxParticles = 900;
        public float emissionRate = 320f;

        private ParticleSystem _ps;

        private void Awake()
        {
            BuildRain();
        }

        private void BuildRain()
        {
            var go = new GameObject("Rain_Particles");
            go.transform.SetParent(transform);
            _ps = go.AddComponent<ParticleSystem>();

            var main = _ps.main;
            main.loop = true;
            main.playOnAwake = true;
            main.maxParticles = maxParticles;
            main.startLifetime = 1.15f;
            main.startSpeed = 16f;
            main.startSize = 0.045f;
            main.startColor = new Color(0.68f, 0.76f, 0.90f, 0.32f);
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.gravityModifier = 0.6f;

            var emission = _ps.emission;
            emission.rateOverTime = emissionRate;

            var shape = _ps.shape;
            shape.shapeType = ParticleSystemShapeType.Box;
            shape.scale = new Vector3(radius * 2f, 0.5f, radius * 2f);

            var vel = _ps.velocityOverLifetime;
            vel.enabled = true;
            vel.x = new ParticleSystem.MinMaxCurve(1.2f);
            vel.z = new ParticleSystem.MinMaxCurve(-0.8f);

            // Slight wind angle pointing downward
            go.transform.rotation = Quaternion.Euler(90f, 0f, 0f);

            var renderer = go.GetComponent<ParticleSystemRenderer>();
            renderer.renderMode = ParticleSystemRenderMode.Stretch;
            renderer.lengthScale = 6.5f;
            renderer.velocityScale = 0.08f;

            var shader = Shader.Find("Particles/Standard Unlit")
                         ?? Shader.Find("Universal Render Pipeline/Particles/Unlit")
                         ?? Shader.Find("Sprites/Default");
            if (shader != null)
            {
                var mat = new Material(shader);
                mat.color = new Color(0.70f, 0.78f, 0.92f, 0.32f);
                renderer.material = mat;
            }
        }

        private void LateUpdate()
        {
            if (followTarget == null || _ps == null) return;
            _ps.transform.position = followTarget.position + new Vector3(0f, spawnHeight, 0f);
        }
    }
}
