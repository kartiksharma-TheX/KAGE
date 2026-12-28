using UnityEngine;

namespace Kage.Core
{
    /// <summary>
    /// Procedural dark-silhouette representation for KAGE until a custom rigged character is imported.
    /// Tall, slightly elongated posture with subtle breathing sway and eerie head-tracking toward the player.
    /// </summary>
    public class KageEntityVisual : MonoBehaviour
    {
        public Transform player;
        public float breathSpeed = 1.15f;
        public float breathAmount = 0.028f;
        public float headTrackSpeed = 2.0f;

        private Transform _torso;
        private Transform _head;
        private Vector3 _torsoBaseScale;
        private bool _built;

        private void Start()
        {
            if (!_built) BuildSilhouette();
        }

        public void BuildSilhouette()
        {
            if (_built) return;
            _built = true;

            var shader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");
            var bodyMat = new Material(shader);
            var dark = new Color(0.015f, 0.015f, 0.022f);
            if (bodyMat.HasProperty("_BaseColor")) bodyMat.SetColor("_BaseColor", dark);
            if (bodyMat.HasProperty("_Color")) bodyMat.SetColor("_Color", dark);
            if (bodyMat.HasProperty("_Smoothness")) bodyMat.SetFloat("_Smoothness", 0.15f);

            // Tall elongated torso
            var torsoGo = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            torsoGo.name = "KAGE_Torso";
            Destroy(torsoGo.GetComponent<Collider>());
            torsoGo.transform.SetParent(transform);
            torsoGo.transform.localPosition = new Vector3(0f, 1.08f, 0f);
            torsoGo.transform.localScale = new Vector3(0.42f, 0.88f, 0.30f);
            torsoGo.GetComponent<Renderer>().sharedMaterial = bodyMat;
            _torso = torsoGo.transform;
            _torsoBaseScale = _torso.localScale;

            // Slightly oversized unsettling head
            var headGo = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            headGo.name = "KAGE_Head";
            Destroy(headGo.GetComponent<Collider>());
            headGo.transform.SetParent(transform);
            headGo.transform.localPosition = new Vector3(0f, 2.06f, 0f);
            headGo.transform.localScale = new Vector3(0.28f, 0.34f, 0.28f);
            headGo.GetComponent<Renderer>().sharedMaterial = bodyMat;
            _head = headGo.transform;

            // Elongated hanging arms
            CreateArm("KAGE_Arm_L", new Vector3(-0.28f, 1.15f, 0f), bodyMat);
            CreateArm("KAGE_Arm_R", new Vector3(0.28f, 1.15f, 0f), bodyMat);
        }

        private void CreateArm(string name, Vector3 localPos, Material mat)
        {
            var arm = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            arm.name = name;
            Destroy(arm.GetComponent<Collider>());
            arm.transform.SetParent(transform);
            arm.transform.localPosition = localPos;
            arm.transform.localScale = new Vector3(0.11f, 0.62f, 0.11f);
            arm.GetComponent<Renderer>().sharedMaterial = mat;
        }

        private void Update()
        {
            if (_torso != null)
            {
                float b = Mathf.Sin(Time.time * breathSpeed) * breathAmount;
                _torso.localScale = new Vector3(
                    _torsoBaseScale.x * (1f + b),
                    _torsoBaseScale.y * (1f - b * 0.5f),
                    _torsoBaseScale.z * (1f + b));
            }

            if (_head != null && player != null)
            {
                Vector3 toPlayer = player.position - _head.position;
                toPlayer.y *= 0.4f;
                if (toPlayer.sqrMagnitude > 0.01f)
                {
                    var targetRot = Quaternion.LookRotation(toPlayer.normalized) * Quaternion.Euler(0f, 0f, 12f);
                    _head.rotation = Quaternion.Slerp(_head.rotation, targetRot, Time.deltaTime * headTrackSpeed);
                }
            }
        }
    }
}
