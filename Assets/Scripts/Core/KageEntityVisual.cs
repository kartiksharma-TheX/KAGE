using UnityEngine;

namespace Kage.Core
{
    /// <summary>
    /// Articulated dark-silhouette representation for KAGE until a custom rigged FBX is imported.
    /// Features a layered coat/cloak silhouette (no blocky floating capsule), subtle breathing,
    /// pendulum arm sway, slow posture lean, eerie head-tilt tracking, and a restrained pale
    /// eye glint visible only at close range in the dark.
    /// </summary>
    public class KageEntityVisual : MonoBehaviour
    {
        public Transform player;
        public float breathSpeed = 1.05f;
        public float breathAmount = 0.032f;
        public float headTrackSpeed = 2.2f;
        public float armSwaySpeed = 0.85f;

        private Transform _torso;
        private Transform _head;
        private Transform _armL;
        private Transform _armR;
        private Transform _cloak;
        private Renderer _eyeL;
        private Renderer _eyeR;
        private Material _eyeMat;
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
            var bodyMat = MakeDarkMat(shader, new Color(0.012f, 0.012f, 0.018f), 0.18f);
            var coatMat = MakeDarkMat(shader, new Color(0.020f, 0.022f, 0.030f), 0.28f); // wet raincoat sheen

            _eyeMat = new Material(shader);
            var glint = new Color(0.55f, 0.58f, 0.65f);
            if (_eyeMat.HasProperty("_BaseColor")) _eyeMat.SetColor("_BaseColor", glint);
            if (_eyeMat.HasProperty("_Color")) _eyeMat.SetColor("_Color", glint);

            // Grounded coat / cloak lower silhouette
            var cloakGo = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            cloakGo.name = "KAGE_Coat";
            Destroy(cloakGo.GetComponent<Collider>());
            cloakGo.transform.SetParent(transform);
            cloakGo.transform.localPosition = new Vector3(0f, 0.68f, 0f);
            cloakGo.transform.localScale = new Vector3(0.54f, 0.68f, 0.42f);
            cloakGo.GetComponent<Renderer>().sharedMaterial = coatMat;
            _cloak = cloakGo.transform;

            // Elongated upper torso
            var torsoGo = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            torsoGo.name = "KAGE_Torso";
            Destroy(torsoGo.GetComponent<Collider>());
            torsoGo.transform.SetParent(transform);
            torsoGo.transform.localPosition = new Vector3(0f, 1.32f, 0f);
            torsoGo.transform.localScale = new Vector3(0.42f, 0.56f, 0.28f);
            torsoGo.GetComponent<Renderer>().sharedMaterial = bodyMat;
            _torso = torsoGo.transform;
            _torsoBaseScale = _torso.localScale;

            // Narrow hunched shoulders
            var shoulders = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            shoulders.name = "KAGE_Shoulders";
            Destroy(shoulders.GetComponent<Collider>());
            shoulders.transform.SetParent(_torso);
            shoulders.transform.localPosition = new Vector3(0f, 0.55f, 0f);
            shoulders.transform.localRotation = Quaternion.Euler(0f, 0f, 90f);
            shoulders.transform.localScale = new Vector3(0.45f, 1.15f, 0.65f);
            shoulders.GetComponent<Renderer>().sharedMaterial = coatMat;

            // Unsettling head with subtle dark hair mass
            var headGo = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            headGo.name = "KAGE_Head";
            Destroy(headGo.GetComponent<Collider>());
            headGo.transform.SetParent(transform);
            headGo.transform.localPosition = new Vector3(0f, 2.02f, 0.05f);
            headGo.transform.localScale = new Vector3(0.26f, 0.32f, 0.27f);
            headGo.GetComponent<Renderer>().sharedMaterial = bodyMat;
            _head = headGo.transform;

            // Restrained pale eye glints (only visible up close)
            _eyeL = CreateEye("KAGE_Eye_L", new Vector3(-0.06f, 0.03f, 0.12f));
            _eyeR = CreateEye("KAGE_Eye_R", new Vector3(0.06f, 0.03f, 0.12f));

            // Articulated hanging arms
            _armL = CreateArm("KAGE_Arm_L", new Vector3(-0.30f, 1.24f, 0f), coatMat);
            _armR = CreateArm("KAGE_Arm_R", new Vector3(0.30f, 1.24f, 0f), coatMat);
        }

        private static Material MakeDarkMat(Shader shader, Color col, float smoothness)
        {
            var m = new Material(shader);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", col);
            if (m.HasProperty("_Color")) m.SetColor("_Color", col);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", smoothness);
            return m;
        }

        private Renderer CreateEye(string name, Vector3 localPos)
        {
            var e = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            e.name = name;
            Destroy(e.GetComponent<Collider>());
            e.transform.SetParent(_head);
            e.transform.localPosition = localPos;
            e.transform.localScale = new Vector3(0.025f, 0.018f, 0.015f);
            var r = e.GetComponent<Renderer>();
            r.sharedMaterial = _eyeMat;
            r.enabled = false;
            return r;
        }

        private Transform CreateArm(string name, Vector3 localPos, Material mat)
        {
            var arm = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            arm.name = name;
            Destroy(arm.GetComponent<Collider>());
            arm.transform.SetParent(transform);
            arm.transform.localPosition = localPos;
            arm.transform.localScale = new Vector3(0.11f, 0.58f, 0.11f);
            arm.GetComponent<Renderer>().sharedMaterial = mat;
            return arm.transform;
        }

        private void Update()
        {
            float t = Time.time;

            // Breathing torso expansion
            if (_torso != null)
            {
                float b = Mathf.Sin(t * breathSpeed) * breathAmount;
                _torso.localScale = new Vector3(
                    _torsoBaseScale.x * (1f + b),
                    _torsoBaseScale.y * (1f - b * 0.45f),
                    _torsoBaseScale.z * (1f + b));
            }

            // Subtle wet-coat sway
            if (_cloak != null)
            {
                float sway = Mathf.Sin(t * 0.7f) * 1.8f;
                _cloak.localRotation = Quaternion.Euler(0f, 0f, sway);
            }

            // Articulated pendulum arm sway
            float armSwing = Mathf.Sin(t * armSwaySpeed) * 4.5f;
            if (_armL != null) _armL.localRotation = Quaternion.Euler(armSwing, 0f, 4f);
            if (_armR != null) _armR.localRotation = Quaternion.Euler(-armSwing, 0f, -4f);

            // Eerie head-tilt tracking toward player + close-range eye glint
            if (_head != null && player != null)
            {
                Vector3 toPlayer = player.position - _head.position;
                float dist = toPlayer.magnitude;
                toPlayer.y *= 0.35f;
                if (toPlayer.sqrMagnitude > 0.01f)
                {
                    float tilt = Mathf.Lerp(10f, 18f, Mathf.InverseLerp(16f, 4f, dist));
                    var targetRot = Quaternion.LookRotation(toPlayer.normalized) * Quaternion.Euler(0f, 0f, tilt);
                    _head.rotation = Quaternion.Slerp(_head.rotation, targetRot, Time.deltaTime * headTrackSpeed);
                }

                bool showEyes = dist < 9.5f;
                if (_eyeL != null) _eyeL.enabled = showEyes;
                if (_eyeR != null) _eyeR.enabled = showEyes;
            }
        }
    }
}
