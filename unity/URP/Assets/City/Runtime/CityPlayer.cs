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
        private float movementDeltaTime;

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
            Move(move, Time.deltaTime);
            if (Input.GetKeyDown(KeyCode.E)) Interact();
        }

        public void Interact()
        {
            if (!Physics.Raycast(view.transform.position, view.transform.forward, out var hit, 3f)) return;
            var aether = hit.collider.GetComponentInParent<CityAether>();
            if (aether != null)
            {
                if (!aether.TryToggleDoor(hit.collider)) aether.ToggleHeadlights();
                return;
            }
            var interaction = hit.collider.GetComponentInParent<CityInteraction>();
            var lights = hit.collider.GetComponentInParent<CityVehicleLights>();
            if (interaction != null && (lights == null || interaction.Controls(hit.collider)))
                interaction.Toggle();
            else if (lights != null)
                lights.Toggle();
            else
                hit.collider.GetComponentInParent<CityBeacon>()?.Toggle();
        }

        internal void Move(Vector3 input, float deltaTime)
        {
            Vector3 move = Vector3.ClampMagnitude(input, 1) * speed;
            walkingDirection = move.normalized;
            movementDeltaTime = deltaTime;
            pushedBodies.Clear();
            verticalSpeed = controller.isGrounded ? -1 : verticalSpeed + Physics.gravity.y * deltaTime;
            move.y = verticalSpeed;
            controller.Move(move * deltaTime);

            // La cápsula redondeada puede pasar por encima de residuos que quedan a ras del suelo.
            if (!controller.isGrounded || walkingDirection == Vector3.zero) return;
            Bounds bounds = controller.bounds;
            var foot = new Vector3(bounds.center.x, bounds.min.y - controller.skinWidth + .016f, bounds.center.z);
            if (Physics.SphereCast(foot, .012f, walkingDirection, out RaycastHit hit,
                controller.radius, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) &&
                hit.rigidbody != null && hit.rigidbody.mass < .1f)
                Push(hit.rigidbody, walkingDirection, 1f);
        }

        private void OnControllerColliderHit(ControllerColliderHit hit)
        {
            var body = hit.rigidbody;
            // No aplicar empuje a objetos bajo los pies ni al pasar de costado.
            if (body == null || body.isKinematic || Mathf.Abs(hit.normal.y) > 0.6f) return;
            Vector3 away = Vector3.ProjectOnPlane(-hit.normal, Vector3.up).normalized;
            Push(body, away, Vector3.Dot(walkingDirection, away));
        }

        private void Push(Rigidbody body, Vector3 direction, float contact)
        {
            if (body.isKinematic || contact < .2f) return;
            float speedLimit = Mathf.Min(speed, .8f + body.mass * 4f);
            float speedLeft = speedLimit - Vector3.Dot(body.linearVelocity, direction);
            if (speedLeft <= 0f || !pushedBodies.Add(body)) return;
            // El mismo empuje produce menos aceleración en los objetos más pesados.
            float impulse = Mathf.Min(pushForce * contact * movementDeltaTime, body.mass * speedLeft);
            body.AddForce(direction * impulse, ForceMode.Impulse);
        }
    }
}
