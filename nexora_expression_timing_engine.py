"""NEXORA EXPRESSION TIMING ENGINE V6.4.

Creates a lightweight, deterministic expression-intensity envelope for each scene.
"""
from __future__ import annotations

EXPRESSIONS = {"neutral", "happy", "surprised", "concerned", "curious", "determined", "calm"}
PACING = {"slow", "normal", "fast"}


def get_expression_timing_plan(expression: str, progress: float,
                               pacing: str = "normal") -> dict:
    """Return an eased expression envelope for normalized scene progress."""
    if expression not in EXPRESSIONS:
        raise ValueError("Expression faciale inconnue.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)):
        raise TypeError("La progression doit être numérique.")
    if pacing not in PACING:
        raise ValueError("Rythme de scène inconnu.")
    progress = max(0.0, min(1.0, float(progress)))
    if expression == "neutral":
        strength = 0.0
        phase = "neutral"
    else:
        # Faster scenes reach their expressive peak earlier; slower scenes hold it longer.
        peak_start, peak_end, release_end = {
            "fast": (0.12, 0.48, 0.82),
            "normal": (0.18, 0.52, 0.92),
            "slow": (0.24, 0.62, 1.0),
        }[pacing]
        if progress < peak_start:
            phase = "anticipation"
            strength = 0.0
        elif progress < peak_end:
            phase = "expression_rise"
            t = (progress - peak_start) / (peak_end - peak_start)
            strength = t * t * (3.0 - 2.0 * t)
        elif progress < release_end:
            phase = "hold"
            strength = 1.0
        else:
            phase = "release"
            t = (progress - release_end) / max(1e-9, 1.0 - release_end)
            strength = 1.0 - (t * t * (3.0 - 2.0 * t))
    base = {
        "neutral": 0.0, "happy": 0.55, "surprised": 0.9,
        "concerned": 0.65, "curious": 0.6, "determined": 0.7, "calm": 0.25,
    }[expression]
    return {
        "module": "NEXORA EXPRESSION TIMING ENGINE",
        "version": "6.4",
        "expression": expression,
        "progress": round(progress, 4),
        "pacing": pacing,
        "phase": phase,
        "expression_strength": round(strength, 4),
        "accent_opacity": round(base * strength, 4),
        "timing_model": "deterministic_eased_envelope",
    }
