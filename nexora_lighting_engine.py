"""NEXORA LIGHTING ENGINE V3.5: deterministic lightweight scene-lighting plans."""

from __future__ import annotations

import math


_LIGHTING = {
    "space": ("moonlight", (112, 139, 210), 0.24, "upper_right", 0.28, 7200),
    "city": ("neon", (92, 112, 230), 0.22, "side", 0.22, 6800),
    "nature": ("daylight", (255, 225, 166), 0.20, "upper_left", 0.18, 5400),
    "ocean": ("sunset", (255, 177, 120), 0.23, "upper_right", 0.20, 4200),
    "desert": ("sunset", (255, 190, 125), 0.25, "upper_left", 0.24, 3900),
    "village": ("daylight", (255, 220, 160), 0.19, "upper_left", 0.17, 5200),
    "abstract": ("ambient", (175, 190, 225), 0.12, "center", 0.10, 6000),
}


def get_scene_lighting_plan(scene: dict | None, progress: float = 0.5) -> dict:
    """Build a stable lighting plan from scene text and its existing world metadata."""
    if not isinstance(scene, dict):
        scene = {}
    try:
        phase = float(progress)
        if not math.isfinite(phase):
            phase = 0.5
    except (TypeError, ValueError):
        phase = 0.5
    phase = max(0.0, min(1.0, phase))

    world = scene.get("world_design")
    environment = world.get("environment") if isinstance(world, dict) else None
    if environment not in _LIGHTING:
        text = " ".join(str(scene.get(key, "")) for key in
                        ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
        if any(word in text for word in ("nuit", "lune", "étoile", "night", "moon")):
            environment = "space"
        elif any(word in text for word in ("néon", "enseigne", "électrique", "neon")):
            environment = "city"
        elif any(word in text for word in ("coucher de soleil", "crépuscule", "sunset")):
            environment = "desert"
        elif any(word in text for word in ("océan", "mer", "vague", "bateau")):
            environment = "ocean"
        elif any(word in text for word in ("forêt", "arbre", "prairie", "fleur")):
            environment = "nature"
        elif any(word in text for word in ("village", "maison", "villageois")):
            environment = "village"
        else:
            environment = "abstract"

    lighting_type, color, intensity, direction, shadow, temperature = _LIGHTING[environment]
    # A gentle deterministic breathing variation avoids a completely static light.
    pulse = 0.92 + 0.08 * math.sin(phase * math.tau)
    return {
        "module": "NEXORA LIGHTING ENGINE",
        "environment": environment,
        "lighting_type": lighting_type,
        "color": list(color),
        "intensity": round(intensity * pulse, 4),
        "direction": direction,
        "shadow_strength": shadow,
        "color_temperature": temperature,
        "progress": round(phase, 4),
        "capability": "deterministic_procedural_lighting_plan",
    }
