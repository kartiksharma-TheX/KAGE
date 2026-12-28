using UnityEngine;
using UnityEngine.UI;

namespace Kage.Core
{
    /// <summary>
    /// Lightweight procedural dread vignette overlay (no external PostProcessing dependency).
    /// Smoothly darkens the edges of the screen as the player approaches KAGE or the Mirror,
    /// with a faint heartbeat pulse during close dread beats.
    /// </summary>
    public class TensionVignette : MonoBehaviour
    {
        public Transform player;
        public Transform dreadSource;
        public float maxDistance = 24f;
        public float minDistance = 3.5f;
        [Range(0f, 1f)] public float baseAlpha = 0.28f;
        [Range(0f, 1f)] public float maxAlpha = 0.78f;

        private Image _overlay;
        private Texture2D _tex;

        private void Awake()
        {
            BuildOverlay();
        }

        private void BuildOverlay()
        {
            var canvasGo = new GameObject("TensionVignetteCanvas");
            canvasGo.transform.SetParent(transform);
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 50;

            var imgGo = new GameObject("VignetteImage");
            imgGo.transform.SetParent(canvasGo.transform);
            _overlay = imgGo.AddComponent<Image>();
            _overlay.raycastTarget = false;

            var rt = _overlay.rectTransform;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;

            const int size = 128;
            _tex = new Texture2D(size, size, TextureFormat.RGBA32, false);
            _tex.wrapMode = TextureWrapMode.Clamp;
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float nx = (x / (float)(size - 1)) * 2f - 1f;
                    float ny = (y / (float)(size - 1)) * 2f - 1f;
                    float dist = Mathf.Sqrt(nx * nx + ny * ny);
                    float a = Mathf.Clamp01(Mathf.InverseLerp(0.45f, 1.25f, dist));
                    a = a * a;
                    _tex.SetPixel(x, y, new Color(0f, 0f, 0f, a));
                }
            }
            _tex.Apply();

            var sprite = Sprite.Create(_tex, new Rect(0, 0, size, size), new Vector2(0.5f, 0.5f));
            _overlay.sprite = sprite;
            _overlay.color = new Color(1f, 1f, 1f, baseAlpha);
        }

        private void Update()
        {
            if (_overlay == null || player == null || dreadSource == null) return;
            float dist = Vector3.Distance(player.position, dreadSource.position);
            float t = Mathf.InverseLerp(maxDistance, minDistance, dist);
            t = t * t;
            float pulse = (t > 0.35f) ? Mathf.Sin(Time.time * Mathf.Lerp(2.5f, 5.5f, t)) * 0.06f * t : 0f;
            float alpha = Mathf.Clamp01(Mathf.Lerp(baseAlpha, maxAlpha, t) + pulse);
            _overlay.color = new Color(1f, 1f, 1f, alpha);
        }

        private void OnDestroy()
        {
            if (_tex != null) Destroy(_tex);
        }
    }
}
