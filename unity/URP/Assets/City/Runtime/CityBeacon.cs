using System;
using UnityEngine;

namespace CityCatalog
{
    public sealed class CityBeacon : MonoBehaviour
    {
        [SerializeField] private Renderer[] lenses;
        [SerializeField] private Color signalColor;
        [SerializeField] private bool lit = true;
        private MaterialPropertyBlock properties;

        public bool IsLit => lit;

        public bool IsConfigured => lenses != null && lenses.Length == 3 &&
            Array.TrueForAll(lenses, lens => lens != null);

        public void Configure(Renderer[] renderers, Color color)
        {
            lenses = renderers;
            signalColor = color;
        }

        private void Awake() => SetLit(lit);

        public void Toggle() => SetLit(!lit);

        public void SetLit(bool value)
        {
            lit = value;
            properties ??= new MaterialPropertyBlock();
            foreach (var lens in lenses)
            {
                bool hdrp = lens.sharedMaterial.HasProperty("_EmissiveColor");
                lens.GetPropertyBlock(properties);
                properties.SetColor(hdrp ? "_EmissiveColor" : "_EmissionColor",
                    value ? signalColor * (hdrp ? 250f : 2.5f) : Color.black);
                lens.SetPropertyBlock(properties);
            }
        }
    }
}
