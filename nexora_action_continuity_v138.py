"""V13.8 : raccord progressif des petits décalages de sprites 2D."""
import math

def blend_motion_offsets(current, previous, frame_index, window=6):
    """Raccorde les offsets uniquement ; ne change ni pose ni identité."""
    if not isinstance(current, dict):
        raise TypeError("Plan de mouvement invalide.")
    if isinstance(frame_index, bool) or not isinstance(frame_index, int) or frame_index < 0:
        raise ValueError("Image invalide.")
    if isinstance(window, bool) or not isinstance(window, int) or window < 1:
        raise ValueError("Fenêtre invalide.")
    result = dict(current)
    if previous is None or frame_index >= window:
        return result
    if not isinstance(previous, dict):
        raise TypeError("Plan précédent invalide.")
    t = frame_index / window
    weight = t * t * (3 - 2 * t)
    for key in ("horizontal_offset", "vertical_offset"):
        a, b = previous.get(key, 0), current.get(key, 0)
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in (a, b)):
            raise ValueError("Décalage invalide.")
        result[key] = round(a + weight * (b - a))
    return result
