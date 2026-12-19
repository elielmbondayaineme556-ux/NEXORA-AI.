"""V13.4: smooth, bounded camera motion envelope for procedural scenes."""
import math

def refine_motion_v134(transform, progress):
    """Add a smooth push at the action peak; preserve scene endpoints."""
    if not isinstance(transform, dict):
        raise TypeError("Transformation caméra invalide.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress) or not 0 <= progress <= 1:
        raise ValueError("Progression invalide.")
    result = dict(transform)
    scale = result.get("scale", 1.0)
    if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not math.isfinite(scale) or not 0.85 <= scale <= 1.25:
        raise ValueError("Échelle invalide.")
    envelope = math.sin(math.pi * progress) ** 2
    strength = 0.012 if result.get("action_enabled") else 0.004
    result["scale"] = min(1.25, scale + strength * envelope)
    result["motion_director_version"] = "13.4"
    return result
