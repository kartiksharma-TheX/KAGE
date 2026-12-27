using UnityEngine;
using UnityEngine.UI;

namespace Kage.Ui
{
    /// <summary>
    /// Subtitle system: text-only dialogue (no voice acting, per project rules). Shows a speaker
    /// name + line, supports queueing multiple lines, auto-advance by duration, and manual skip.
    /// Captions are always on; the system never hides dialogue behind a toggle.
    /// </summary>
    public sealed class SubtitleSystem : MonoBehaviour
    {
        [SerializeField] private Text speakerText;
        [SerializeField] private Text lineText;
        [SerializeField] private float defaultLineDuration = 4.5f;

        private readonly System.Collections.Generic.Queue<SubtitleLine> _queue =
            new System.Collections.Generic.Queue<SubtitleLine>();
        private float _remaining;

        private sealed class SubtitleLine
        {
            public string speaker;
            public string text;
            public float duration;
        }

        public bool IsShowing => _queue.Count > 0;

        public void Queue(string speaker, string text, float? duration = null)
        {
            _queue.Enqueue(new SubtitleLine
            {
                speaker = speaker,
                text = text,
                duration = duration ?? defaultLineDuration,
            });
            if (_remaining <= 0f) ShowNext();
        }

        public void Clear()
        {
            _queue.Clear();
            _remaining = 0f;
            Hide();
        }

        /// <summary>Skip the current line (first press advances, matching the "no skip on first view"
        /// cutscene rule being a separate concern — subtitles always allow skip).</summary>
        public void Skip()
        {
            if (_queue.Count > 0) ShowNext();
        }

        private void Update()
        {
            if (_queue.Count == 0) return;
            _remaining -= Time.deltaTime;
            if (_remaining <= 0f) ShowNext();
        }

        private void ShowNext()
        {
            if (_queue.Count == 0) { Hide(); return; }
            var line = _queue.Dequeue();
            if (speakerText != null) speakerText.text = string.IsNullOrEmpty(line.speaker) ? "" : line.speaker;
            if (lineText != null) lineText.text = line.text;
            _remaining = line.duration;
        }

        private void Hide()
        {
            if (speakerText != null) speakerText.text = "";
            if (lineText != null) lineText.text = "";
        }
    }
}
