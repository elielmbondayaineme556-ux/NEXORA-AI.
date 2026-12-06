"""NEXORA CHARACTER LIP-SYNC ENGINE V6.7.

Approximate mouth motion driven by narration timing and optional WAV energy.
WAV energy modulation is not word recognition or phoneme-level lip synchronization.
"""
from __future__ import annotations

import math

PACINGS = {"slow", "normal", "fast"}
EXPRESSIONS = {"neutral", "happy", "surprised", "concerned",
               "curious", "determined", "calm"}
SHAPES = {"closed", "open", "wide", "rounded"}


def get_character_lipsync_plan(
    progress: float = 0.0,
    speech_active: bool = False,
    pacing: str = "normal",
    expression: str = "neutral",
    audio_energy: float | None = None,
) -> dict:
    """Return a bounded mouth pose for an approximate active-speech interval."""
    if (not isinstance(progress, (int, float)) or isinstance(progress, bool)
            or not math.isfinite(progress)):
        raise TypeError("La progression de synchronisation doit être numérique.")
    if pacing not in PACINGS:
        raise ValueError("Rythme de synchronisation inconnu.")
    if expression not in EXPRESSIONS:
        raise ValueError("Expression de personnage inconnue.")
    if not isinstance(speech_active, bool):
        raise TypeError("speech_active doit être un booléen.")
    if audio_energy is not None and (
        not isinstance(audio_energy, (int, float)) or isinstance(audio_energy, bool)
        or not math.isfinite(audio_energy) or not 0.0 <= audio_energy <= 1.0
    ):
        raise ValueError("L’énergie audio doit être comprise entre 0 et 1.")

    position = max(0.0, min(1.0, float(progress)))
    if not speech_active:
        opening, shape = 0.0, "closed"
    else:
        frequency = {"slow": 4.0, "normal": 6.0, "fast": 8.0}[pacing]
        pulse = (0.5 + 0.5 * math.sin(position * math.tau * frequency))
        opening = 0.12 + 0.72 * pulse
        phase = (position * frequency) % 1.0
        if expression == "surprised" and pulse > 0.55:
            shape = "rounded"
        elif phase < 0.22:
            shape = "closed"
            opening *= 0.22
        elif phase < 0.48:
            shape = "wide"
        elif phase < 0.72:
            shape = "rounded"
        else:
            shape = "open"
        if audio_energy is not None:
            opening *= max(0.08, min(1.0, float(audio_energy)))
            if audio_energy < 0.08:
                shape = "closed"
        opening = max(0.0, min(0.84, opening))

    return {
        "module": "NEXORA CHARACTER LIP-SYNC ENGINE",
        "version": "6.7",
        "progress": position,
        "speech_active": speech_active,
        "mouth_opening": round(opening, 4),
        "mouth_shape": shape,
        "timing": "narration_segment_envelope_approximation",
        "phoneme_level": False,
        "audio_energy": round(float(audio_energy), 4) if audio_energy is not None else None,
    }


def validate_character_lipsync_plan(plan: dict) -> bool:
    """Validate a lip-sync plan before it reaches the character renderer."""
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA CHARACTER LIP-SYNC ENGINE":
        raise ValueError("Plan de synchronisation labiale invalide.")
    if plan.get("version") != "6.7" or plan.get("mouth_shape") not in SHAPES:
        raise ValueError("Version ou forme de bouche invalide.")
    opening = plan.get("mouth_opening")
    progress = plan.get("progress")
    if (not isinstance(opening, (int, float)) or isinstance(opening, bool)
            or not 0.0 <= opening <= 0.84):
        raise ValueError("Ouverture de bouche hors limites.")
    if (not isinstance(progress, (int, float)) or isinstance(progress, bool)
            or not 0.0 <= progress <= 1.0):
        raise ValueError("Progression labiale hors limites.")
    if plan.get("speech_active") is False and (opening != 0 or plan["mouth_shape"] != "closed"):
        raise ValueError("La bouche doit rester fermée pendant le silence.")
    return True
