"""NEXORA Cinematic Camera Engine V12.7: bounded camera smoothing."""
import math

def refine_camera_v127(transform, progress):
    """Preserve director framing while adding a subtle eased vertical arc."""
    if not isinstance(transform, dict):
        raise TypeError("Transformation caméra invalide")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress) or not 0 <= progress <= 1:
        raise ValueError("Progression caméra invalide")
    result = dict(transform)
    # Zero at both ends: no additional discontinuity at scene boundaries.
    arc = math.sin(math.pi * progress) ** 2
    y = result.get("offset_y", 0.0)
    result["offset_y"] = round(max(-60.0, min(60.0, y + 2.0 * arc)), 3)
    result["camera_engine_version"] = "12.7"
    return result
