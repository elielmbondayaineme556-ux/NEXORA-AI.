"""V12.1: bounded, deterministic framing cadence for cinematic shots."""
import math


def refine_shot_transform(transform, shot, progress):
    """Return a copy with a subtle framing cadence; preserve camera motion."""
    if not isinstance(transform, dict) or not isinstance(shot, dict):
        raise ValueError("Transformation et plan requis.")
    if shot.get("module") != "NEXORA CINEMATIC SHOT DIRECTOR":
        raise ValueError("Plan de cadrage invalide.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress) or not 0 <= progress <= 1:
        raise ValueError("Progression invalide.")
    scale = transform.get("scale")
    if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not math.isfinite(scale) or not 0.9 <= scale <= 1.24:
        raise ValueError("Échelle invalide.")
    # A gentle ease-in/ease-out, with no extra movement for action shots.
    strength = {"emotional_close_up": 0.012, "establishing_wide": -0.008}.get(shot.get("shot_type"), 0.0)
    eased = progress * progress * (3 - 2 * progress)
    result = dict(transform)
    result["scale"] = round(max(0.9, min(1.24, scale * (1 + strength * eased))), 5)
    result["shot_engine_version"] = "12.1"
    return result
