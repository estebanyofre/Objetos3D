"""Procesa la biblioteca PBR. Uso: blender -b --factory-startup --python tools/build_library.py -- <evidencia.json>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbr
stats = pbr.process_all(sys.argv[sys.argv.index("--") + 1])
for s in stats:
    print(s["slug"], s["resolucion"], s["densidad_px_por_m"], "px/m", s["color_medio_srgb"], "fuera30-240:", s["pct_pixeles_fuera_30_240"], "%", "rug", s["rugosidad_media"], "met", s["metalicidad_media"])
