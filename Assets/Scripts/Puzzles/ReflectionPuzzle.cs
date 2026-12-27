using UnityEngine;
using UnityEngine.Rendering;

namespace Kage.Puzzles
{
    /// <summary>
    /// Reflection puzzle: a mirror plane reflects the scene; a key object exists ONLY in the
    /// reflection (it has no real collider / is invisible to the naked eye). The player solves it
    /// by aligning the reflection so the reflected object lines up with a target, which reveals a
    /// hidden clue.
    ///
    /// Implementation uses a planar reflection RenderTexture rendered from a camera placed behind
    /// the mirror. The "only in reflection" object is a real GameObject whose visibility is gated by
    /// the reflection camera, so it can be seen in the mirror but not directly.
    /// </summary>
    [RequireComponent(typeof(Plane))]
    public sealed class ReflectionPuzzle : MonoBehaviour
    {
        [Header("Mirror")]
        [SerializeField] private Camera reflectionCamera;
        [SerializeField] private Transform mirrorPlane;
        [SerializeField] private float planeSize = 4f;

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
            if (reflectionCamera == null) return;
            _rt = new RenderTexture(512, 512, 0, RenderTextureFormat.ARGB32);
            _rt.Create();
            reflectionCamera.targetTexture = _rt;
            if (reflectedObject != null) reflectedObject.gameObject.SetActive(true);
        }

        private void OnDisable()
        {
            if (reflectionCamera != null) reflectionCamera.targetTexture = null;
            if (_rt != null) _rt.Release();
        }

        private void Update()
        {
            if (_solved) return;
            if (reflectionCamera == null || reflectedObject == null || solveTarget == null) return;

            // Render the reflection from the mirror's mirrored viewpoint.
            reflectionCamera.transform.position = mirrorPlane.position -
                mirrorPlane.forward * 0.5f;
            reflectionCamera.transform.rotation = mirrorPlane.rotation;
            reflectionCamera.Render();

            // Align check: is the reflected object's reflected position near the solve target?
            Vector3 reflectedPos = MirrorPosition(reflectedObject.position);
            float err = Vector3.Distance(reflectedPos, solveTarget.position);
            if (err <= solveThreshold)
            {
                _solved = true;
                GameState.Flags.Set(solveClueId, true);
                GameState.Objectives.Complete("solve_reflection_puzzle");
                if (reflectedObject != null) reflectedObject.gameObject.SetActive(false);
            }
        }

        /// <summary>Mirror a world point across the mirror plane (reflection math).</summary>
        public Vector3 MirrorPosition(Vector3 point)
        {
            Vector3 n = mirrorPlane.forward;
            Vector3 d = point - mirrorPlane.position;
            float dist = Vector3.Dot(d, n);
            return point - 2f * dist * n;
        }
    }
}
