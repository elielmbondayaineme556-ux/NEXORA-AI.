"""NEXORA DEPTH ENGINE V3.6: deterministic lightweight 2.5D depth layers."""

from __future__ import annotations

import math


_THEMES = {
    "space": ((22, 34, 78), (13, 22, 53), (7, 12, 31)),
    "city": ((73, 63, 110), (42, 35, 75), (18, 15, 38)),
    "nature": ((116, 151, 117), (61, 105, 76), (25, 57, 48)),
    "ocean": ((70, 126, 165), (28, 91, 132), (12, 48, 82)),
    "desert": ((190, 132, 94), (135, 83, 62), (78, 45, 42)),
    "village": ((145, 157, 126), (88, 117, 84), (39, 68, 54)),
    "abstract": ((80, 100, 145), (47, 64, 105), (23, 34, 66)),
}


def get_scene_depth_plan(scene: dict | None, progress: float = 0.5) -> dict:
    """Return stable depth layers and parallax speeds for a scene."""
    if not isinstance(scene, dict):
        scene = {}
    try:
        value = float(progress)
        if not math.isfinite(value):
            value = 0.5
    except (TypeError, ValueError):
        value = 0.5
    value = max(0.0, min(1.0, value))
    world = scene.get("world_design")
    theme = world.get("environment") if isinstance(world, dict) else None
    if theme not in _THEMES:
        prompt = " ".join(str(scene.get(key, "")) for key in
                          ("title", "visual_prompt", "visual_direction")).lower()
        if any(word in prompt for word in ("océan", "mer", "vague", "bateau")):
            theme = "ocean"
        elif any(word in prompt for word in ("ville", "immeuble", "néon")):
            theme = "city"
        elif any(word in prompt for word in ("désert", "sable", "dune")):
            theme = "desert"
        elif any(word in prompt for word in ("forêt", "arbre", "prairie")):
            theme = "nature"
        elif any(word in prompt for word in ("village", "maison")):
            theme = "village"
        elif any(word in prompt for word in ("espace", "planète", "étoile")):
            theme = "space"
        else:
            theme = "abstract"
    return {
        "module": "NEXORA DEPTH ENGINE",
        "theme": theme,
        "progress": round(value, 4),
        "layers": [
            {"id": "background", "depth": 0.15, "parallax": 0.12, "color": list(_THEMES[theme][0])},
            {"id": "midground", "depth": 0.50, "parallax": 0.35, "color": list(_THEMES[theme][1])},
            {"id": "foreground", "depth": 0.85, "parallax": 0.70, "color": list(_THEMES[theme][2])},
        ],
        "capability": "deterministic_2_5d_parallax_layers",
    }
