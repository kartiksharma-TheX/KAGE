using UnityEngine;

namespace Kage.Interaction
{
    /// <summary>Anything the player can look at and use. Prompt text is localisation-ready.</summary>
    public interface IInteractable
    {
        string PromptKey { get; }
        bool CanInteract { get; }
        void Interact(GameObject actor);
    }

    /// <summary>
    /// Camera-forward probe. Emits the hovered prompt so the HUD never hardcodes strings, and
    /// keeps interaction fair by requiring line of sight on the Interactable layer.
    /// </summary>
    public sealed class InteractionProbe : MonoBehaviour
    {
        [SerializeField] private Transform origin;
        [SerializeField] private float reach = 2.2f;
        [SerializeField] private LayerMask mask = ~0;

        public IInteractable Hovered { get; private set; }

        private void Update()
        {
            Hovered = null;
            if (origin == null) return;
            if (Physics.Raycast(origin.position, origin.forward, out RaycastHit hit, reach, mask,
                                QueryTriggerInteraction.Collide))
                Hovered = hit.collider.GetComponentInParent<IInteractable>();

            if (Hovered != null && Hovered.CanInteract && UsePressed())
                Hovered.Interact(gameObject);
        }

        private static bool UsePressed()
        {
            var kb = UnityEngine.InputSystem.Keyboard.current;
            var pad = UnityEngine.InputSystem.Gamepad.current;
            return (kb != null && kb.eKey.wasPressedThisFrame) ||
                   (pad != null && pad.buttonSouth.wasPressedThisFrame);
        }
    }
}
