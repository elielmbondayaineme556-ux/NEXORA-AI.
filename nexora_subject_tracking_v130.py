"""V13.0: modest camera framing from the existing composition anchor."""
import math

def track_subject(transform, anchor, size):
    """Use the planned anchor, not image recognition; preserve camera bounds."""
    if not isinstance(transform, dict):
        raise TypeError("Transformation invalide.")
    result = dict(transform)
    if anchor is None:
        return result
    x, y = anchor
    width, height = size
    if width <= 0 or height <= 0 or not all(math.isfinite(v) for v in (x, y)):
        raise ValueError("Ancrage invalide.")
    # A small correction only; the camera renderer clamps the crop to the frame.
    dx = max(-8.0, min(8.0, (width * 0.5 - x) * 0.06))
    dy = max(-5.0, min(5.0, (height * 0.5 - y) * 0.04))
    result["offset_x"] = max(-80.0, min(80.0, result.get("offset_x", 0.0) + dx))
    result["offset_y"] = max(-60.0, min(60.0, result.get("offset_y", 0.0) + dy))
    return result
