using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace Kage.Core
{
    /// <summary>
    /// Minimal fade-to-black ending screen displayed when the player reaches
    /// Ending A (Dawn), Ending B (Empty Village), or Ending C (Last Reflection).
    /// Press R to restart from Tsukimori_Street.
    /// </summary>
    public class EndingScreen : MonoBehaviour
    {
        public string firstSceneName = "Tsukimori_Street";
        public float fadeSpeed = 0.8f;

        private Image _backdrop;
        private Text _titleText;
        private Text _hintText;
        private bool _showing;
        private float _alpha;

        public void Show(KageEnding ending)
        {
            if (_showing) return;
            _showing = true;
            BuildUi(EndingSystem.GetEndingTitle(ending));
        }

        private void BuildUi(string title)
        {
            var canvasGo = new GameObject("EndingCanvas");
            canvasGo.transform.SetParent(transform);
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 100;

            var bgGo = new GameObject("Backdrop");
            bgGo.transform.SetParent(canvasGo.transform);
            _backdrop = bgGo.AddComponent<Image>();
            _backdrop.color = new Color(0f, 0f, 0f, 0f);
            var bgRt = _backdrop.rectTransform;
            bgRt.anchorMin = Vector2.zero;
            bgRt.anchorMax = Vector2.one;
            bgRt.offsetMin = Vector2.zero;
            bgRt.offsetMax = Vector2.zero;

            var font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");

            var titleGo = new GameObject("EndingTitle");
            titleGo.transform.SetParent(canvasGo.transform);
            _titleText = titleGo.AddComponent<Text>();
            _titleText.font = font;
            _titleText.fontSize = 36;
            _titleText.alignment = TextAnchor.MiddleCenter;
            _titleText.color = new Color(0.92f, 0.92f, 0.95f, 0f);
            _titleText.text = title;
            var tRt = _titleText.rectTransform;
            tRt.anchorMin = new Vector2(0.1f, 0.48f);
            tRt.anchorMax = new Vector2(0.9f, 0.62f);
            tRt.offsetMin = Vector2.zero;
            tRt.offsetMax = Vector2.zero;

            var hintGo = new GameObject("RestartHint");
            hintGo.transform.SetParent(canvasGo.transform);
            _hintText = hintGo.AddComponent<Text>();
            _hintText.font = font;
            _hintText.fontSize = 18;
            _hintText.alignment = TextAnchor.MiddleCenter;
            _hintText.color = new Color(0.75f, 0.75f, 0.80f, 0f);
            _hintText.text = "Press R to return to Tsukimori";
            var hRt = _hintText.rectTransform;
            hRt.anchorMin = new Vector2(0.2f, 0.36f);
            hRt.anchorMax = new Vector2(0.8f, 0.44f);
            hRt.offsetMin = Vector2.zero;
            hRt.offsetMax = Vector2.zero;
        }

        private void Update()
        {
            if (!_showing) return;

            _alpha = Mathf.Clamp01(_alpha + Time.deltaTime * fadeSpeed);
            if (_backdrop != null) _backdrop.color = new Color(0f, 0f, 0f, _alpha);
            if (_titleText != null) _titleText.color = new Color(0.92f, 0.92f, 0.95f, _alpha);
            if (_hintText != null) _hintText.color = new Color(0.75f, 0.75f, 0.80f, _alpha * 0.85f);

            if (_alpha >= 0.8f && UnityEngine.Input.GetKeyDown(KeyCode.R))
            {
                GameState.Flags.Clear();
                SceneManager.LoadScene(firstSceneName);
            }
        }
    }
}
