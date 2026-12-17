using System;
using UnityEngine;

namespace CityCatalog
{
    public sealed class CityAether : MonoBehaviour
    {
        public enum Corner { FrontLeft, FrontRight, RearLeft, RearRight }
        public enum TurnSignal { Off, Left, Right }
        public enum Channel { Headlights, Brake, Reverse, LeftSignal, RightSignal }

        [Serializable]
        public struct Joint
        {
            public Transform pivot;
            public Vector3 axis;
            public BoxCollider collider;
        }

        [Serializable]
        public struct Lens
        {
            public Renderer renderer;
            public int slot;
            public Color emission;
            public Channel channel;
        }

        [SerializeField] private Joint[] doors;
        [SerializeField] private Joint[] wheels;
        [SerializeField] private Joint[] steering;
        [SerializeField] private Lens[] lenses;
        [SerializeField] private Light[] beams;
        [SerializeField] private string emissionProperty;
        private Quaternion[] doorRest, wheelRest, steeringRest;
        private readonly float[] openings = new float[4];
        private readonly bool[] doorTargets = new bool[4];
        private readonly Collider[] obstructions = new Collider[16];
        private MaterialPropertyBlock properties;
        private bool headlights, brake, reverse, signalLit;
        private TurnSignal signal;
        private float signalStart;

        public bool IsConfigured => ValidJoints(doors, 4) && ValidJoints(wheels, 4) &&
            ValidJoints(steering, 2) && Array.TrueForAll(doors, door => door.collider != null) &&
            Array.TrueForAll(wheels, wheel => wheel.collider == null) && beams?.Length == 2 &&
            Array.TrueForAll(beams, beam => beam != null) && !string.IsNullOrEmpty(emissionProperty) &&
            lenses?.Length == 36 && Array.TrueForAll(lenses, lens => lens.renderer != null);

        private static bool ValidJoints(Joint[] joints, int count) => joints?.Length == count &&
            Array.TrueForAll(joints, joint => joint.pivot != null && joint.axis.sqrMagnitude > .99f);

        public void Configure(Joint[] doorJoints, Joint[] wheelJoints, Joint[] steeringJoints,
            Lens[] lightLenses, Light[] headlightBeams, string property)
        {
            doors = doorJoints;
            wheels = wheelJoints;
            steering = steeringJoints;
            lenses = lightLenses;
            beams = headlightBeams;
            emissionProperty = property;
        }

        private void Awake()
        {
            doorRest = RestPoses(doors);
            wheelRest = RestPoses(wheels);
            steeringRest = RestPoses(steering);
            RefreshLights();
        }

        private static Quaternion[] RestPoses(Joint[] joints) => Array.ConvertAll(joints, joint => joint.pivot.localRotation);

        private static void Rotate(Joint joint, Quaternion rest, float degrees) =>
            joint.pivot.localRotation = rest * Quaternion.AngleAxis(degrees, joint.axis);

        private void Update()
        {
            for (int i = 0; i < doors.Length; i++)
            {
                float target = doorTargets[i] ? 64f : 0f;
                if (openings[i] == target) continue;
                float next = Mathf.MoveTowards(openings[i], target, 105f * Time.deltaTime);
                Rotate(doors[i], doorRest[i], next);
                if (next < openings[i] && ClosingIsBlocked(doors[i].collider))
                    Rotate(doors[i], doorRest[i], openings[i]);
                else
                    openings[i] = next;
            }
            bool flash = signal != TurnSignal.Off && Mathf.Repeat(Time.time - signalStart, .8f) < .4f;
            if (flash == signalLit) return;
            signalLit = flash;
            RefreshLights();
        }

        private bool ClosingIsBlocked(BoxCollider box)
        {
            var frame = box.transform;
            Vector3 scale = frame.lossyScale;
            var halfSize = Vector3.Scale(box.size * .5f,
                new Vector3(Mathf.Abs(scale.x), Mathf.Abs(scale.y), Mathf.Abs(scale.z)));
            int count = Physics.OverlapBoxNonAlloc(frame.TransformPoint(box.center), halfSize, obstructions,
                frame.rotation, Physics.AllLayers, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < count; i++)
            {
                var other = obstructions[i];
                if (!other.transform.IsChildOf(transform) && !Physics.GetIgnoreLayerCollision(box.gameObject.layer, other.gameObject.layer) &&
                    !Physics.GetIgnoreCollision(box, other)) return true;
            }
            return false;
        }

        public bool TryToggleDoor(Collider hit)
        {
            int index = Array.FindIndex(doors, door => door.collider == hit);
            if (index < 0) return false;
            ToggleDoor((Corner)index);
            return true;
        }

        public void ToggleDoor(Corner door) => SetDoorOpen(door, !doorTargets[(int)door]);
        public void SetDoorOpen(Corner door, bool open) => doorTargets[(int)door] = open;

        public void SetWheelRotation(Corner wheel, float degrees) =>
            Rotate(wheels[(int)wheel], wheelRest[(int)wheel], degrees);

        public void SetSteering(float degrees)
        {
            for (int i = 0; i < steering.Length; i++)
                Rotate(steering[i], steeringRest[i], Mathf.Clamp(degrees, -32f, 32f));
        }

        public void ToggleHeadlights() => SetHeadlights(!headlights);
        public void SetHeadlights(bool on) { headlights = on; RefreshLights(); }
        public void SetBrakeLights(bool on) { brake = on; RefreshLights(); }
        public void SetReverseLights(bool on) { reverse = on; RefreshLights(); }

        public void SetTurnSignal(TurnSignal side)
        {
            if (signal == side) return;
            signal = side;
            signalStart = Time.time;
            signalLit = side != TurnSignal.Off;
            RefreshLights();
        }

        private void RefreshLights()
        {
            properties ??= new MaterialPropertyBlock();
            foreach (var lens in lenses)
            {
                bool on = lens.channel switch
                {
                    Channel.Headlights => headlights,
                    Channel.Brake => brake,
                    Channel.Reverse => reverse,
                    Channel.LeftSignal => signalLit && signal == TurnSignal.Left,
                    Channel.RightSignal => signalLit && signal == TurnSignal.Right,
                    _ => false,
                };
                lens.renderer.GetPropertyBlock(properties, lens.slot);
                properties.SetColor(emissionProperty, on ? lens.emission : Color.black);
                lens.renderer.SetPropertyBlock(properties, lens.slot);
            }
            foreach (var beam in beams) beam.enabled = headlights;
        }
    }
}
