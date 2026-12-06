"""NEXORA CHARACTER BODY LANGUAGE ENGINE V6.9.

Deterministic, bounded expressive posture cues for lightweight 2D characters.
"""
from __future__ import annotations

import math

EXPRESSIONS = {
    "neutral": (0.0, 0.0, 0.55),
    "happy": (-0.08, 0.16, 0.82),
    "surprised": (0.02, -0.18, 0.92),
    "concerned": (0.12, 0.12, 0.72),
    "curious": (-0.10, -0.12, 0.68),
    "determined": (0.16, 0.04, 0.88),
    "calm": (-0.04, 0.02, 0.42),
}
PACINGS = {"slow": 0.65, "normal": 1.0, "fast": 1.2}


def get_character_body_language_plan(
    expression: str = "neutral",
    progress: float = 0.0,
    pacing: str = "normal",
    audio_energy: float | None = None,
) -> dict:
    """Return a reproducible pose, head inclination and gesture envelope."""
    if expression not in EXPRESSIONS:
        raise ValueError("Expression corporelle inconnue.")
    if pacing not in PACINGS:
        raise ValueError("Rythme corporel inconnu.")
    if not isinstance(progress, (int, float)) or isinstance(progress, bool):
        raise TypeError("La progression doit être numérique.")
    if audio_energy is not None and (
        not isinstance(audio_energy, (int, float)) or isinstance(audio_energy, bool)
    ):
        raise TypeError("L'énergie audio doit être numérique.")
    if audio_energy is not None and not 0.0 <= audio_energy <= 1.0:
        raise ValueError("L'énergie audio doit être comprise entre 0 et 1.")

    progress = min(1.0, max(0.0, float(progress)))
    lean, head_tilt, base_intensity = EXPRESSIONS[expression]
    phase = "anticipation" if progress < 0.2 else (
        "build" if progress < 0.48 else (
            "hold" if progress < 0.78 else "release"
        )
    )
    phase_scale = {"anticipation": 0.72, "build": 1.0,
                   "hold": 0.9, "release": 0.62}[phase]
    intensity = min(1.0, max(0.0, base_intensity * PACINGS[pacing] * phase_scale))
    if audio_energy is not None:
        intensity = min(1.0, intensity * (0.85 + 0.15 * audio_energy))
    gesture = {
        "happy": "open_arms", "surprised": "hands_lift",
        "concerned": "protective_close", "curious": "attentive_reach",
        "determined": "confident_set", "calm": "relaxed",
        "neutral": "resting",
    }[expression]
    plan = {
        "version": "6.9",
        "module": "NEXORA CHARACTER BODY LANGUAGE ENGINE",
        "progress": round(progress, 4),
        "phase": phase,
        "posture": "upright" if expression in {"happy", "determined"} else (
            "slightly_forward" if expression in {"curious", "concerned"} else "relaxed"
        ),
        "gesture": gesture,
        "body_lean": round(lean * intensity, 4),
        "head_tilt": round(head_tilt * intensity, 4),
        "gesture_intensity": round(intensity, 4),
        "arm_swing": round((0.25 + intensity * 0.75) * PACINGS[pacing], 4),
        "audio_reactive": audio_energy is not None,
    }
    if not validate_character_body_language_plan(plan):
        raise ValueError("Plan corporel invalide.")
    return plan


def validate_character_body_language_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "6.9":
        return False
    if plan.get("phase") not in {"anticipation", "build", "hold", "release"}:
        return False
    if plan.get("gesture") not in {
        "open_arms", "hands_lift", "protective_close", "attentive_reach",
        "confident_set", "relaxed", "resting",
    }:
        return False
    for key, low, high in (
        ("progress", 0.0, 1.0), ("body_lean", -0.2, 0.2),
        ("head_tilt", -0.2, 0.2), ("gesture_intensity", 0.0, 1.0),
        ("arm_swing", 0.0, 2.0),
    ):
        value = plan.get(key)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            return False
        if not low <= value <= high:
            return False
    return True
