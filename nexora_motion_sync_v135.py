"""V13.5: smooth planned subject anchors within each scene."""
import math

def smooth_anchor(previous, current, weight=0.35):
    """Return a filtered anchor; None resets tracking. No image recognition."""
    if not isinstance(weight, (int, float)) or isinstance(weight, bool) or not 0 < weight <= 1:
        raise ValueError("Poids invalide.")
    if current is None:
        return None
    def valid(point):
        return isinstance(point, (tuple, list)) and len(point) == 2 and all(
            isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in point)
    if not valid(current) or (previous is not None and not valid(previous)):
        raise ValueError("Ancrage invalide.")
    if previous is None:
        return tuple(current)
    return tuple(previous[i] + weight * (current[i] - previous[i]) for i in range(2))
