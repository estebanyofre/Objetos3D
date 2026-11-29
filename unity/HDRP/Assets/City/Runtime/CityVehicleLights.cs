using System;
using UnityEngine;

namespace CityCatalog
{
    public sealed class CityVehicleLights : MonoBehaviour
    {
        [Serializable]
        public struct Lens
        {
            public Renderer renderer;
            public int slot;
            public string emissionProperty;
            public Color emission;
        }

        [SerializeField] private Lens[] lenses = Array.Empty<Lens>();
        [SerializeField] private bool lit;
        [SerializeField] private Color tint = Color.white;
        private MaterialPropertyBlock properties;

        public bool IsLit => lit;
        public bool IsConfigured => lenses.Length > 0 &&
            Array.TrueForAll(lenses, lens => lens.renderer != null);

        public void Configure(Lens[] targets) => lenses = targets;

        private void Awake() => SetLit(lit);

        public void Toggle() => SetLit(!lit);

        public void SetColor(Color value)
        {
            tint = value;
            SetLit(lit);
        }

        public void SetLit(bool value)
        {
            lit = value;
            properties ??= new MaterialPropertyBlock();
            foreach (var lens in lenses)
            {
                lens.renderer.GetPropertyBlock(properties, lens.slot);
                properties.SetColor(lens.emissionProperty, value ? lens.emission * tint : Color.black);
                lens.renderer.SetPropertyBlock(properties, lens.slot);
            }
        }
    }
}
