"""NEXORA CINEMATIC LIGHT & ATMOSPHERE DIRECTOR V8.9.

Coordinates existing deterministic light and atmosphere plans using storyboard mood cues.
"""
from __future__ import annotations

import math


_CUES = {
    "mystery": ("mystery", "mysterious", "mystère", "secret", "secretive"),
    "dramatic": ("dramatic", "dramatique", "tension", "danger", "suspense"),
    "warm": ("warm", "chaleureux", "sunrise", "sunset", "aube", "coucher de soleil"),
    "hopeful": ("hope", "hopeful", "espoir", "victory", "victoire", "inspiring"),
}


def create_cinematic_light_atmosphere_plan(
    scene: dict, lighting_plan: dict, atmosphere_plan: dict, progress: float = 0.5
) -> dict:
    if not isinstance(scene, dict) or not isinstance(lighting_plan, dict) or not isinstance(atmosphere_plan, dict):
        raise TypeError("La scène et les plans de lumière et d'atmosphère doivent être des objets.")
    try:
        phase = float(progress)
    except (TypeError, ValueError):
        phase = 0.5
    if not math.isfinite(phase):
        phase = 0.5
    phase = max(0.0, min(1.0, phase))
    prompt = " ".join(str(scene.get(key, "")) for key in
                      ("title", "story_beat", "visual_prompt", "visual_direction", "description")).lower()
    mood = next((name for name, words in _CUES.items()
                 if any(word in prompt for word in words)), "balanced")
    multipliers = {
        "mystery": (0.92, 1.08),
        "dramatic": (1.06, 1.04),
        "warm": (1.04, 0.94),
        "hopeful": (1.08, 0.96),
        "balanced": (1.0, 1.0),
    }
    light_factor, atmosphere_factor = multipliers[mood]
    # A restrained rise and fall creates a gentle story beat without flashing.
    arc = 0.97 + 0.03 * math.sin(phase * math.pi)
    return {
        "version": "8.9",
        "module": "NEXORA CINEMATIC LIGHT & ATMOSPHERE DIRECTOR",
        "mood": mood,
        "progress": round(phase, 4),
        "light_factor": light_factor * arc,
        "atmosphere_factor": atmosphere_factor * arc,
        "lighting_type": lighting_plan.get("lighting_type", "ambient"),
        "atmosphere_effect": atmosphere_plan.get("effect", "soft_haze"),
        "deterministic": True,
        "limitation": "bounded_storyboard_mood_cues_not_learned_cinematic_lighting",
    }


def validate_cinematic_light_atmosphere_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "8.9":
        return False
    if plan.get("module") != "NEXORA CINEMATIC LIGHT & ATMOSPHERE DIRECTOR":
        return False
    if plan.get("mood") not in {"mystery", "dramatic", "warm", "hopeful", "balanced"}:
        return False
    for key in ("light_factor", "atmosphere_factor"):
        value = plan.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0.85 <= value <= 1.12:
            return False
    return (
        isinstance(plan.get("progress"), (int, float))
        and 0 <= plan["progress"] <= 1
        and isinstance(plan.get("deterministic"), bool)
        and plan["deterministic"]
    )
