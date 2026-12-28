using UnityEngine;
using UnityEngine.InputSystem;

namespace Kage.Player
{
    /// <summary>
    /// Ren's first-person movement. Keyboard/mouse and gamepad share one code path so PC and
    /// Android builds behave identically. Compile status: NOT YET COMPILED (no Unity in the
    /// authoring sandbox); first CI compile is the verification step.
    /// </summary>
    [RequireComponent(typeof(CharacterController))]
    public sealed class FirstPersonController : MonoBehaviour
    {
        [Header("References")]
        [SerializeField] private Transform cameraPivot;

        [Header("Movement")]
        [SerializeField] private float walkSpeed = 1.65f;
        [SerializeField] private float runSpeed = 3.4f;
        [SerializeField] private float crouchSpeed = 0.9f;
        [SerializeField] private float acceleration = 12f;
        [SerializeField] private float gravity = -18f;

        [Header("Look")]
        [SerializeField] private float mouseSensitivity = 0.12f;
        [SerializeField] private float stickSensitivity = 130f;
        [SerializeField] private float pitchLimit = 82f;

        [Header("Body")]
        [SerializeField] private float standHeight = 1.78f;
        [SerializeField] private float crouchHeight = 1.15f;
        [SerializeField] private float crouchLerp = 9f;

        public bool IsCrouching { get; private set; }
        public bool IsRunning { get; private set; }
        public float PlanarSpeed => new Vector2(_controller.velocity.x, _controller.velocity.z).magnitude;
        /// <summary>Distance accumulated for surface-aware footsteps.</summary>
        public float DistanceWalked { get; private set; }

        private CharacterController _controller;
        private Vector3 _planarVelocity;
        private float _verticalVelocity;
        private float _yaw;
        private float _pitch;
        private float _targetHeight;

        private void Awake()
        {
            _controller = GetComponent<CharacterController>();
            if (cameraPivot == null)
            {
                var pivot = transform.Find("CameraPivot");
                if (pivot != null) cameraPivot = pivot;
                else
                {
                    var cam = GetComponentInChildren<Camera>();
                    if (cam != null) cameraPivot = cam.transform;
                }
            }
            _targetHeight = standHeight;
            _controller.height = standHeight;
            _controller.center = new Vector3(0f, standHeight * 0.5f, 0f);
            _yaw = transform.eulerAngles.y;
            if (!Application.isMobilePlatform)
            {
                Cursor.lockState = CursorLockMode.Locked;
                Cursor.visible = false;
            }
        }

        private void Update()
        {
            ReadLook();
            ReadMove();
            ApplyCrouch();
        }

        private void ReadLook()
        {
            Vector2 look = Vector2.zero;
            if (Mouse.current != null && Cursor.lockState == CursorLockMode.Locked)
                look += Mouse.current.delta.ReadValue() * mouseSensitivity;
            if (Gamepad.current != null)
                look += Gamepad.current.rightStick.ReadValue() * stickSensitivity * Time.deltaTime;
            if (Touchscreen.current != null)
            {
                float halfW = Screen.width * 0.5f;
                foreach (var touch in Touchscreen.current.touches)
                {
                    if (!touch.press.isPressed) continue;
                    Vector2 pos = touch.position.ReadValue();
                    if (pos.x >= halfW)
                        look += touch.delta.ReadValue() * 0.16f;
                }
            }

            _yaw += look.x;
            _pitch = Mathf.Clamp(_pitch - look.y, -pitchLimit, pitchLimit);
            transform.rotation = Quaternion.Euler(0f, _yaw, 0f);
            if (cameraPivot != null)
                cameraPivot.localRotation = Quaternion.Euler(_pitch, 0f, 0f);
        }

        private void ReadMove()
        {
            Vector2 input = Vector2.zero;
            Keyboard kb = Keyboard.current;
            if (kb != null)
            {
                if (kb.wKey.isPressed || kb.upArrowKey.isPressed) input.y += 1f;
                if (kb.sKey.isPressed || kb.downArrowKey.isPressed) input.y -= 1f;
                if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) input.x += 1f;
                if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) input.x -= 1f;
                if (kb.leftCtrlKey.wasPressedThisFrame || kb.cKey.wasPressedThisFrame) ToggleCrouch();
                IsRunning = kb.leftShiftKey.isPressed && !IsCrouching && input.y > 0.1f;
            }
            if (Gamepad.current != null)
            {
                Vector2 stick = Gamepad.current.leftStick.ReadValue();
                if (stick.sqrMagnitude > input.sqrMagnitude) input = stick;
                if (Gamepad.current.buttonEast.wasPressedThisFrame) ToggleCrouch();
                if (Gamepad.current.leftStickButton.isPressed) IsRunning = !IsCrouching;
            }
            if (Touchscreen.current != null)
            {
                float halfW = Screen.width * 0.5f;
                foreach (var touch in Touchscreen.current.touches)
                {
                    if (!touch.press.isPressed) continue;
                    Vector2 pos = touch.position.ReadValue();
                    if (pos.x < halfW)
                    {
                        Vector2 start = touch.startPosition.ReadValue();
                        Vector2 drag = (pos - start) / Mathf.Max(60f, Screen.height * 0.12f);
                        if (drag.sqrMagnitude > input.sqrMagnitude) input = drag;
                    }
                }
            }
            if (input.sqrMagnitude > 1f) input.Normalize();

            float speed = IsCrouching ? crouchSpeed : IsRunning ? runSpeed : walkSpeed;
            Vector3 desired = (transform.right * input.x + transform.forward * input.y) * speed;
            _planarVelocity = Vector3.MoveTowards(_planarVelocity, desired, acceleration * Time.deltaTime);

            if (_controller.isGrounded && _verticalVelocity < 0f) _verticalVelocity = -2f;
            _verticalVelocity += gravity * Time.deltaTime;

            Vector3 motion = _planarVelocity + Vector3.up * _verticalVelocity;
            _controller.Move(motion * Time.deltaTime);
            DistanceWalked += PlanarSpeed * Time.deltaTime;
        }

        private void ToggleCrouch()
        {
            IsCrouching = !IsCrouching;
            _targetHeight = IsCrouching ? crouchHeight : standHeight;
        }

        private void ApplyCrouch()
        {
            float h = Mathf.Lerp(_controller.height, _targetHeight, crouchLerp * Time.deltaTime);
            _controller.height = h;
            _controller.center = new Vector3(0f, h * 0.5f, 0f);
            if (cameraPivot != null)
                cameraPivot.localPosition = new Vector3(0f, h - 0.12f, 0f);
        }
    }
}
