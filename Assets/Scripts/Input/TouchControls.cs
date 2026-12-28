using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

namespace Kage.Input
{
    /// <summary>
    /// Android touch controls: an on-screen joystick (movement) + action buttons (interact,
    /// flashlight, crouch). Only active on touch devices / Android builds. Includes safe-area
    /// insetting so controls never sit under a notch or system bar.
    ///
    /// Exposes a read-only <see cref="Movement"/> and action flags that the input resolver feeds
    /// into the shared control buffer used by the controller and interaction systems.
    /// </summary>
    public sealed class TouchControls : MonoBehaviour, IPointerDownHandler, IPointerUpHandler,
                                       IDragHandler
    {
        [Header("Joystick")]
        [SerializeField] private RectTransform joystickBackground;
        [SerializeField] private RectTransform joystickHandle;
        [SerializeField] private float joystickRadius = 40f;

        [Header("Buttons")]
        [SerializeField] private Button interactButton;
        [SerializeField] private Button flashlightButton;
        [SerializeField] private Button crouchButton;

        [Header("Safe area")]
        [SerializeField] private RectTransform rectRoot;

        public Vector2 Movement { get; private set; }
        public bool InteractPressed { get; private set; }
        public bool FlashlightPressed { get; private set; }
        public bool CrouchPressed { get; private set; }

        private Vector2 _joystickCenter;
        private bool _active;

        private void OnEnable()
        {
            ApplySafeArea();
            WireButtons();
        }

        private void OnDisable()
        {
            Movement = Vector2.zero;
            InteractPressed = FlashlightPressed = CrouchPressed = false;
        }

        public void OnPointerDown(PointerEventData data)
        {
            if (joystickBackground == null) return;
            _joystickCenter = joystickBackground.localPosition;
            _active = true;
            UpdateHandle(data.position);
        }

        public void OnDrag(PointerEventData data)
        {
            if (!_active) return;
            UpdateHandle(data.position);
        }

        public void OnPointerUp(PointerEventData data)
        {
            _active = false;
            Movement = Vector2.zero;
            if (joystickHandle != null) joystickHandle.localPosition = Vector3.zero;
        }

        private void UpdateHandle(Vector2 screenPos)
        {
            Vector2 local = joystickBackground.InverseTransformPoint(screenPos);
            Vector2 clamped = Vector2.ClampMagnitude(local, joystickRadius);
            Movement = clamped / joystickRadius;
            if (joystickHandle != null) joystickHandle.localPosition = new Vector3(clamped.x, clamped.y, 0f);
        }

        private void WireButtons()
        {
            void Press(Button b, System.Action onPress, System.Action onRelease)
            {
                if (b == null) return;
                b.onClick.RemoveAllListeners();
                b.onClick.AddListener(() => { onPress(); });
            }
            Press(interactButton, () => InteractPressed = true, () => InteractPressed = false);
            Press(flashlightButton, () => FlashlightPressed = true, () => FlashlightPressed = false);
            Press(crouchButton, () => CrouchPressed = true, () => CrouchPressed = false);
        }

        private void ApplySafeArea()
        {
            if (rectRoot == null) return;
            Rect safe = Screen.safeArea;
            rectRoot.offsetMin = new Vector2(safe.x, safe.y);
            rectRoot.offsetMax = new Vector2(Screen.width - safe.xMax, Screen.height - safe.yMax);
        }

        private void Update()
        {
            // Auto-reset one-shot press flags each frame so consumers can read "was pressed".
            InteractPressed = false;
            FlashlightPressed = false;
            CrouchPressed = false;
            // (Re-armed by button clicks next frame; one-shot semantics for the resolver.)
        }
    }
}
