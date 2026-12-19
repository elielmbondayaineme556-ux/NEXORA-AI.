"""NEXORA V13.6: coordination temporelle des plans procéduraux."""
import math


def scene_rhythm(progress, pacing="normal"):
    """Return a smooth emphasis curve, zero at both ends of the shot."""
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress) or not 0 <= progress <= 1:
        raise ValueError("Progression invalide.")
    peaks = {"slow": 0.60, "normal": 0.50, "fast": 0.38}
    peak = peaks.get(pacing, 0.50)
    t = progress / peak if progress <= peak else (1 - progress) / (1 - peak)
    return t * t * (3 - 2 * t)


def coordinate_scene_camera(transform, progress, pacing="normal"):
    """Add restrained rhythm to the existing camera without changing shot endpoints."""
    if not isinstance(transform, dict):
        raise TypeError("Transformation caméra invalide.")
    scale = transform.get("scale", 1.0)
    if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not math.isfinite(scale) or not 0.85 <= scale <= 1.25:
        raise ValueError("Échelle invalide.")
    result = dict(transform)
    emphasis = scene_rhythm(progress, pacing)
    result["scale"] = min(1.25, scale + 0.006 * emphasis)
    result["scene_rhythm"] = round(emphasis, 5)
    result["scene_director_version"] = "13.6"
    return result
