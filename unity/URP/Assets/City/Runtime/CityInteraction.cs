using UnityEngine;

namespace CityCatalog
{
    // Samples the imported open-and-close clip so interaction can reverse at any time.
    [RequireComponent(typeof(Animator))]
    public sealed class CityInteraction : MonoBehaviour
    {
        [SerializeField] private string stateName = "Motion";
        [SerializeField] private float durationSeconds = 1.0f;
        [SerializeField] private Collider[] movingColliders;
        private Animator animator;
        private float progress;
        private bool opening;
        private bool moving;

        public int MovingColliderCount => movingColliders?.Length ?? 0;

        public void Configure(Collider[] colliders, float duration)
        {
            movingColliders = colliders;
            durationSeconds = duration;
        }

        private void Awake()
        {
            animator = GetComponent<Animator>();
            animator.speed = 0;
            Sample(0);
        }

        public void Toggle()
        {
            opening = !opening;
            moving = true;
        }

        public bool Controls(Collider collider) => movingColliders != null &&
            System.Array.IndexOf(movingColliders, collider) >= 0;

        private void Update()
        {
            if (!moving) return;
            float previous = progress;
            progress = Mathf.MoveTowards(progress, opening ? 0.5f : 1f, Time.deltaTime / Mathf.Max(durationSeconds, 0.01f) * 0.5f);
            Sample(progress);
            // Closing stops if the moving geometry reaches the player.
            if (!opening && PlayerOverlaps())
            {
                progress = previous;
                Sample(progress);
                moving = false;
                opening = true;
                return;
            }
            if (Mathf.Approximately(progress, opening ? 0.5f : 1f))
            {
                moving = false;
                if (!opening) { progress = 0; Sample(0); }
            }
        }

        private void Sample(float normalizedTime)
        {
            animator.Play(stateName, 0, normalizedTime);
            animator.Update(0);
            Physics.SyncTransforms();
        }

        private bool PlayerOverlaps()
        {
            var player = FindAnyObjectByType<CityPlayer>();
            if (player == null) return false;
            var capsule = player.GetComponent<CharacterController>();
            foreach (var box in movingColliders)
            {
                if (box != null && box.bounds.Intersects(capsule.bounds)) return true;
            }
            return false;
        }
    }
}
