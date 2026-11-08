using System.Collections.Generic;
using UnityEngine;

namespace CityCatalog
{
    [RequireComponent(typeof(CharacterController))]
    public sealed class CityPlayer : MonoBehaviour
    {
        public Camera view;
        public float speed = 4f;
        public float mouseSensitivity = 2f;
        [SerializeField, Min(0)] private float pushForce = 160f;
        private readonly HashSet<Rigidbody> pushedBodies = new();
        private CharacterController controller;
        private float pitch;
        private float verticalSpeed;
        private Vector3 walkingDirection;

        private void Awake()
        {
            controller = GetComponent<CharacterController>();
            Cursor.lockState = CursorLockMode.Locked;
        }

        private void Update()
        {
            if (Input.GetKeyDown(KeyCode.Escape)) Cursor.lockState = CursorLockMode.None;
            if (Input.GetMouseButtonDown(0)) Cursor.lockState = CursorLockMode.Locked;
            if (Cursor.lockState == CursorLockMode.Locked)
            {
                transform.Rotate(0, Input.GetAxis("Mouse X") * mouseSensitivity, 0);
                pitch = Mathf.Clamp(pitch - Input.GetAxis("Mouse Y") * mouseSensitivity, -85, 85);
                view.transform.localRotation = Quaternion.Euler(pitch, 0, 0);
            }
            Vector3 move = transform.right * Input.GetAxisRaw("Horizontal") + transform.forward * Input.GetAxisRaw("Vertical");
            move = Vector3.ClampMagnitude(move, 1) * speed;
            walkingDirection = move.normalized;
            pushedBodies.Clear();
            verticalSpeed = controller.isGrounded ? -1 : verticalSpeed + Physics.gravity.y * Time.deltaTime;
            move.y = verticalSpeed;
            controller.Move(move * Time.deltaTime);
            if (Input.GetKeyDown(KeyCode.E) && Physics.Raycast(view.transform.position, view.transform.forward, out var hit, 3f))
                hit.collider.GetComponentInParent<CityInteraction>()?.Toggle();
        }

        private void OnControllerColliderHit(ControllerColliderHit hit)
        {
            var body = hit.rigidbody;
            // No aplicar empuje a objetos bajo los pies ni al pasar de costado.
            if (body == null || body.isKinematic || Mathf.Abs(hit.normal.y) > 0.6f) return;
            Vector3 away = Vector3.ProjectOnPlane(-hit.normal, Vector3.up).normalized;
            float contact = Vector3.Dot(walkingDirection, away);
            float speedLeft = speed - Vector3.Dot(body.linearVelocity, away);
            if (contact < 0.2f || speedLeft <= 0f || !pushedBodies.Add(body)) return;
            // El mismo empuje produce menos aceleración en los objetos más pesados.
            float impulse = Mathf.Min(pushForce * contact * Time.deltaTime, body.mass * speedLeft);
            body.AddForce(away * impulse, ForceMode.Impulse);
        }
    }
}
