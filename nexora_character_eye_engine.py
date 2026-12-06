"""NEXORA CHARACTER EYE ANIMATION ENGINE V6.5.

Adds deterministic blink timing and expression-led gaze direction to 2D characters.
"""
from __future__ import annotations

EXPRESSIONS = {"neutral", "happy", "surprised", "concerned", "curious", "determined", "calm"}
PACING = {"slow", "normal", "fast"}


def get_character_eye_plan(progress: float, pacing: str = "normal",
                            expression: str = "neutral") -> dict:
    """Return bounded blink and gaze values for normalized scene progress."""
    if isinstance(progress, bool) or not isinstance(progress, (int, float)):
        raise TypeError("La progression des yeux doit être numérique.")
    if pacing not in PACING:
        raise ValueError("Rythme de scène inconnu.")
    if expression not in EXPRESSIONS:
        raise ValueError("Expression faciale inconnue.")
    progress = max(0.0, min(1.0, float(progress)))
    centers = {
        "fast": (0.28, 0.70),
        "normal": (0.36, 0.78),
        "slow": (0.46,),
    }[pacing]
    half_width = 0.045 if pacing != "slow" else 0.05
    blink = max((max(0.0, 1.0 - abs(progress - center) / half_width)
                 for center in centers), default=0.0)
    gaze = {
        "curious": (0.22, -0.18, "upper_right"),
        "surprised": (0.0, -0.12, "up"),
        "concerned": (0.0, 0.16, "down"),
        "calm": (0.0, 0.08, "soft_down"),
        "happy": (0.0, 0.0, "forward"),
        "determined": (0.0, 0.0, "forward"),
        "neutral": (0.0, 0.0, "forward"),
    }[expression]
    return {
        "module": "NEXORA CHARACTER EYE ANIMATION ENGINE",
        "version": "6.5",
        "progress": round(progress, 4),
        "pacing": pacing,
        "expression": expression,
        "blink_strength": round(blink, 4),
        "eye_opening": round(1.0 - blink, 4),
        "gaze_x": gaze[0],
        "gaze_y": gaze[1],
        "gaze_direction": gaze[2],
        "timing_model": "deterministic_scene_blink_envelope",
    }


def validate_character_eye_plan(plan: dict) -> bool:
    """Validate generated eye animation metadata."""
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA CHARACTER EYE ANIMATION ENGINE":
        raise ValueError("Le plan d'animation des yeux est invalide.")
    if plan.get("version") != "6.5":
        raise ValueError("Version du plan des yeux inconnue.")
    if plan.get("pacing") not in PACING or plan.get("expression") not in EXPRESSIONS:
        raise ValueError("Le rythme ou l'expression des yeux est invalide.")
    for key in ("progress", "blink_strength", "eye_opening"):
        value = plan.get(key)
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 1:
            raise ValueError("Les valeurs d'animation des yeux doivent être comprises entre 0 et 1.")
    if abs(plan["eye_opening"] - (1.0 - plan["blink_strength"])) > 0.001:
        raise ValueError("L'ouverture des yeux ne correspond pas au clignement.")
    if plan.get("gaze_direction") not in {"upper_right", "up", "down", "soft_down", "forward"}:
        raise ValueError("Direction du regard inconnue.")
    return True
