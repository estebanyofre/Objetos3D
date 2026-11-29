using System;
using System.Linq;
using UnityEngine;

namespace CityCatalog
{
    [DisallowMultipleComponent]
    public sealed class CityVehicleFinish : MonoBehaviour
    {
        [Serializable] public struct Finish
        {
            public string id, label;
            public Material material;
        }

        [Serializable] public struct Slot
        {
            public MeshRenderer renderer;
            public int index;
        }

        [SerializeField] private Finish[] finishes = Array.Empty<Finish>();
        [SerializeField] private Slot[] slots = Array.Empty<Slot>();

        public int Count => finishes.Length;
        public string CurrentId { get; private set; }
        public bool IsConfigured => finishes.Length is >= 2 and <= 6 &&
            finishes.All(f => !string.IsNullOrEmpty(f.id) && f.material != null) &&
            finishes.Select(f => f.id).Distinct().Count() == finishes.Length &&
            slots.Length > 0 && slots.All(s => s.renderer != null &&
                s.index >= 0 && s.index < s.renderer.sharedMaterials.Length) &&
            slots.Any(s => s.renderer.name.EndsWith("_LOD0", StringComparison.Ordinal)) &&
            slots.Any(s => s.renderer.name.EndsWith("_LOD1", StringComparison.Ordinal)) &&
            slots.Any(s => s.renderer.name.EndsWith("_LOD2", StringComparison.Ordinal));

        public Material GetMaterial(int index) => finishes[index].material;
        public string GetId(int index) => finishes[index].id;

        public bool UsesFinish(int index) =>
            slots.All(slot => slot.renderer.sharedMaterials[slot.index] == finishes[index].material);

        public void Configure(Finish[] options, Slot[] targets)
        {
            finishes = options;
            slots = targets;
        }

        private void Awake()
        {
            if (finishes.Length > 0) CurrentId = finishes[0].id;
        }

        public bool SetFinish(string id)
        {
            int index = Array.FindIndex(finishes, option => option.id == id);
            if (index < 0 || finishes[index].material == null) return false;
            foreach (var slot in slots)
            {
                var materials = slot.renderer.sharedMaterials;
                materials[slot.index] = finishes[index].material;
                slot.renderer.sharedMaterials = materials;
            }
            CurrentId = id;
            return true;
        }
    }
}
