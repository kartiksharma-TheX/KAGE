using UnityEngine;
using UnityEngine.UI;
using System.Text;
using System.Collections.Generic;

namespace Kage.Ui
{
    /// <summary>
    /// Objective tracker: reads <see cref="GameState.Objectives"/> and renders the active objective
    /// list to a Text UI. Updates only when the active set changes, to avoid per-frame string churn.
    /// </summary>
    public sealed class ObjectiveTracker : MonoBehaviour
    {
        [SerializeField] private Text objectiveText;

        private readonly StringBuilder _sb = new StringBuilder();
        private readonly List<string> _last = new List<string>();

        private void Update()
        {
            var active = GameState.Objectives.Active;
            bool changed = active.Count != _last.Count;
            if (!changed)
            {
                for (int i = 0; i < active.Count; i++)
                    if (active[i] != _last[i]) { changed = true; break; }
            }
            if (!changed) return;

            _sb.Clear();
            _last.Clear();
            _last.AddRange(active);
            if (active.Count == 0)
            {
                objectiveText.text = "";
                return;
            }
            for (int i = 0; i < active.Count; i++)
            {
                _sb.Append(i + 1).Append(". ").Append(active[i]).Append('\n');
            }
            objectiveText.text = _sb.ToString();
        }
    }
}
