"""NEXORA CHARACTER EMOTION PERFORMANCE ENGINE V6.8.

Coordinates a deterministic emotional arc with narration emphasis.
This is a procedural acting curve, not emotion recognition from voice or video.
"""
from __future__ import annotations

import math

EXPRESSIONS = {"neutral", "happy", "surprised", "concerned", "curious", "determined", "calm"}
PACINGS = {"slow", "normal", "fast"}


def get_character_emotion_performance_plan(
    expression: str = "neutral",
    progress: float = 0.0,
    pacing: str = "normal",
    audio_energy: float | None = None,
) -> dict:
    """Return a bounded expressive intensity curve for one scene frame."""
    if expression not in EXPRESSIONS:
        raise ValueError("Expression émotionnelle inconnue.")
    if pacing not in PACINGS:
        raise ValueError("Rythme émotionnel inconnu.")
    if (not isinstance(progress, (int, float)) or isinstance(progress, bool)
            or not math.isfinite(progress)):
        raise TypeError("La progression émotionnelle doit être numérique.")
    if audio_energy is not None and (
        not isinstance(audio_energy, (int, float)) or isinstance(audio_energy, bool)
        or not math.isfinite(audio_energy) or not 0.0 <= audio_energy <= 1.0
    ):
        raise ValueError("L'énergie audio doit être comprise entre 0 et 1.")

    p = max(0.0, min(1.0, float(progress)))
    # Smooth, staged acting arc: anticipation, build, hold, release.
    if p < 0.18:
        phase = "anticipation"
        raw = 0.35 + 0.35 * (p / 0.18)
    elif p < 0.58:
        phase = "build"
        raw = 0.70 + 0.30 * ((p - 0.18) / 0.40)
    elif p < 0.78:
        phase = "hold"
        raw = 1.0
    else:
        phase = "release"
        raw = 1.0 - 0.45 * ((p - 0.78) / 0.22)

    expression_weight = {
        "neutral": 0.55, "happy": 0.90, "surprised": 1.0,
        "concerned": 0.85, "curious": 0.78, "determined": 0.92,
        "calm": 0.62,
    }[expression]
    pacing_weight = {"slow": 0.92, "normal": 1.0, "fast": 1.08}[pacing]
    intensity = max(0.0, min(1.0, raw * expression_weight * pacing_weight))
    if audio_energy is None:
        vocal_emphasis = 0.0
    else:
        vocal_emphasis = max(0.0, min(1.0, float(audio_energy)))
    mouth_emphasis = max(0.65, min(1.15, 0.78 + intensity * 0.22 + vocal_emphasis * 0.15))
    return {
        "module": "NEXORA CHARACTER EMOTION PERFORMANCE ENGINE",
        "version": "6.8",
        "expression": expression,
        "phase": phase,
        "progress": round(p, 4),
        "intensity": round(intensity, 4),
        "mouth_emphasis": round(mouth_emphasis, 4),
        "audio_energy": round(vocal_emphasis, 4) if audio_energy is not None else None,
        "method": "procedural_scene_arc_with_optional_audio_energy",
    }


def validate_character_emotion_performance_plan(plan: dict) -> bool:
    """Validate expressive intensity and mouth emphasis bounds."""
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA CHARACTER EMOTION PERFORMANCE ENGINE":
        raise ValueError("Plan de performance émotionnelle invalide.")
    if plan.get("version") != "6.8" or plan.get("phase") not in {
        "anticipation", "build", "hold", "release"
    }:
        raise ValueError("Version ou phase émotionnelle invalide.")
    for key, low, high in (("intensity", 0.0, 1.0), ("mouth_emphasis", 0.65, 1.15),
                           ("progress", 0.0, 1.0)):
        value = plan.get(key)
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not low <= value <= high:
            raise ValueError("Valeur de performance émotionnelle hors limites.")
    return True
