using UnityEngine;

namespace Kage.Puzzles
{
    /// <summary>
    /// The mirror shows a fully authored second world. A planar-reflection camera mirrors the main
    /// camera across the mirror plane and renders to a RenderTexture shown on the mirror surface.
    /// Objects placed on the "MirrorWorld" layer are rendered ONLY by the reflection camera
    /// (the main camera culls that layer), so the second world exists only inside the mirror —
    /// the player sees it nowhere else. The puzzle is solved by aligning a mirror-world object
    /// with its target as seen in the reflection, revealing a hidden clue.
    ///
    /// This is the signature KAGE set-piece: the reflection is not a trick, it is a place.
    /// </summary>
    [RequireComponent(typeof(MeshRenderer))]
    public sealed class ReflectionPuzzle : MonoBehaviour
    {
        [Header("Mirror")]
        [SerializeField] private Camera mainCamera;
        [SerializeField] private Camera reflectionCamera;
        [SerializeField] private Transform mirrorPlane;
        [SerializeField] private int textureSize = 1024;

        [Header("Second world")]
        [Tooltip("Objects on this layer render only in the reflection.")]
        [SerializeField] private LayerMask mirrorWorldLayer = 1 << 8;
        [SerializeField] private Transform mirrorWorldRoot;

        [Header("Targets")]
        [SerializeField] private Transform reflectedObject;   // visible ONLY in the reflection
        [SerializeField] private Transform solveTarget;        // where the reflection must align

        [Header("Solve")]
        [SerializeField] private string solveClueId = "clue_reflection_solved";
        [SerializeField] private float solveThreshold = 0.15f;

        private RenderTexture _rt;
        private bool _solved;

        public bool Solved => _solved;

        private void OnEnable()
        {
            if (reflectionCamera == null || mirrorPlane == null) return;

            _rt = new RenderTexture(textureSize, textureSize, 24, RenderTextureFormat.ARGB32);
            _rt.Create();
            reflectionCamera.targetTexture = _rt;

            // The reflection camera renders the mirror world; the main camera must not.
            reflectionCamera.cullingMask = mirrorWorldLayer;
            if (mainCamera != null) mainCamera.cullingMask &= ~mirrorWorldLayer;

            // Show the reflection on the mirror surface.
            var renderer = GetComponent<MeshRenderer>();
            if (renderer != null)
            {
                var mat = new Material(Shader.Find("Unlit/Texture"));
                mat.mainTexture = _rt;
                renderer.material = mat;
            }
        }

        private void OnDisable()
        {
            if (reflectionCamera != null) reflectionCamera.targetTexture = null;
            if (_rt != null) _rt.Release();
        }

        private void Update()
        {
            if (_solved || reflectionCamera == null || mainCamera == null) return;

            UpdateReflectionCamera();
            reflectionCamera.Render();

            if (reflectedObject == null || solveTarget == null) return;

            // Align check: is the reflected object's mirrored position near the solve target?
            Vector3 reflectedPos = MirrorPoint(reflectedObject.position);
            if (Vector3.Distance(reflectedPos, solveTarget.position) <= solveThreshold)
            {
                _solved = true;
                GameState.Flags.Set(solveClueId, true);
                GameState.Objectives.Complete("solve_reflection_puzzle");
                if (reflectedObject != null) reflectedObject.gameObject.SetActive(false);
                Debug.Log($"[KAGE] reflection puzzle solved — clue '{solveClueId}' revealed.");
            }
        }

        /// <summary>
        /// Place the reflection camera at the main camera's position mirrored across the mirror
        /// plane, with orientation mirrored too, so it renders what the mirror "sees".
        /// </summary>
        private void UpdateReflectionCamera()
        {
            Vector3 n = mirrorPlane.forward; // mirror normal (unit)
            Vector3 p0 = mirrorPlane.position;

            Vector3 camPos = mainCamera.transform.position;
            Vector3 fwd = mainCamera.transform.forward;
            Vector3 up = mainCamera.transform.up;

            Vector3 rPos = ReflectPoint(camPos, p0, n);
            Vector3 rFwd = ReflectDirection(fwd, n);
            Vector3 rUp = ReflectDirection(up, n);

            reflectionCamera.transform.position = rPos;
            reflectionCamera.transform.rotation = Quaternion.LookRotation(rFwd, rUp);
        }

        /// <summary>Reflect a point across the mirror plane.</summary>
        public Vector3 MirrorPoint(Vector3 point)
        {
            return ReflectPoint(point, mirrorPlane.position, mirrorPlane.forward);
        }

        private static Vector3 ReflectPoint(Vector3 point, Vector3 planePoint, Vector3 normal)
        {
            float dist = Vector3.Dot(point - planePoint, normal);
            return point - 2f * dist * normal;
        }

        private static Vector3 ReflectDirection(Vector3 dir, Vector3 normal)
        {
            return dir - 2f * Vector3.Dot(dir, normal) * normal;
        }
    }
}
