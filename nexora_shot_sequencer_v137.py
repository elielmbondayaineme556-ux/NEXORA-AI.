"""V13.7 : variations de cadrage procédurales, sans coupe supplémentaire."""
import math

def shot_profile(scene_index):
    if isinstance(scene_index, bool) or not isinstance(scene_index, int) or scene_index < 1:
        raise ValueError("Indice de scène invalide.")
    return ("ensemble", "moyen", "rapproche")[ (scene_index - 1) % 3 ]

def sequence_camera(transform, scene_index, progress):
    if not isinstance(transform, dict):
        raise TypeError("Transformation invalide.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress) or not 0 <= progress <= 1:
        raise ValueError("Progression invalide.")
    scale = transform.get("scale", 1.0)
    if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not math.isfinite(scale) or not 0.85 <= scale <= 1.25:
        raise ValueError("Échelle invalide.")
    profile = shot_profile(scene_index)
    # Enveloppe nulle aux extrémités pour préserver les transitions existantes.
    envelope = math.sin(math.pi * progress) ** 2 if 0 < progress < 1 else 0.0
    delta = {"ensemble": -0.008, "moyen": 0.0, "rapproche": 0.012}[profile]
    result = dict(transform)
    result["scale"] = max(0.85, min(1.25, scale + delta * envelope))
    result["shot_sequence_profile"] = profile
    result["shot_sequence_version"] = "13.7"
    return result
