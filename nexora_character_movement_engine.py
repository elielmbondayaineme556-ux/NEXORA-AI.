"""NEXORA CHARACTER MOVEMENT ENGINE V5.2.

Deterministic, bounded character translation driven only by explicit scene cues.
No learned movement model or invented destination is used.
"""
from __future__ import annotations

import math


def _scene_text(scene: dict) -> str:
    return " ".join(
        str(scene.get(key, ""))
        for key in ("title", "story_beat", "visual_prompt", "visual_direction")
    ).lower()


def get_character_movement_plan(scene: dict, progress: float) -> dict:
    """Return a stable, bounded 2D movement plan for one scene frame."""
    if not isinstance(scene, dict):
        scene = {}
    if (not isinstance(progress, (int, float)) or isinstance(progress, bool)
            or not math.isfinite(progress)):
        progress = 0.0
    progress = max(0.0, min(1.0, float(progress)))
    text = _scene_text(scene)

    stop_cues = ("s'arrête", "s’arrete", "s'arrête", "s'arrêter",
                 "s'immobilise", "reste immobile", "stoppe", "s'arrête de marcher")
    left_cues = ("va vers la gauche", "marche vers la gauche",
                 "se déplace à gauche", "se deplace a gauche",
                 "se dirige à gauche", "se dirige a gauche")
    right_cues = ("va vers la droite", "marche vers la droite",
                  "se déplace à droite", "se deplace a droite",
                  "se dirige à droite", "se dirige a droite")
    approach_cues = ("s'approche", "s’approche", "avance vers",
                     "se dirige vers", "avance en direction de")
    walk_cues = ("marche", "avance", "se déplace", "se deplace")

    target = {"target_type": "none", "target_id": None, "target_name": None}
    if any(cue in text for cue in stop_cues):
        action, direction = "stop", "none"
    elif any(cue in text for cue in left_cues):
        action, direction = "lateral", "left"
    elif any(cue in text for cue in right_cues):
        action, direction = "lateral", "right"
    elif any(cue in text for cue in approach_cues):
        action, direction = "approach", "forward"
        try:
            from nexora_character_engine import get_scene_interaction_plan
            candidate = get_scene_interaction_plan(scene)
            if candidate.get("target_type") != "none" and candidate.get("target_id"):
                target = {
                    "target_type": candidate.get("target_type"),
                    "target_id": candidate.get("target_id"),
                    "target_name": candidate.get("target_name"),
                }
        except (ImportError, TypeError, ValueError):
            pass
    elif any(cue in text for cue in walk_cues):
        action, direction = "walk", "forward"
    else:
        action, direction = "idle", "none"

    eased = progress * progress * (3.0 - 2.0 * progress)
    displacement_x = 0.0
    displacement_y = 0.0
    if action == "lateral":
        displacement_x = (-32.0 if direction == "left" else 32.0) * eased
    elif action == "approach":
        displacement_y = -14.0 * eased
    elif action == "walk":
        displacement_y = -8.0 * eased

    return {
        "module": "NEXORA CHARACTER MOVEMENT ENGINE",
        "version": "5.2",
        "action": action,
        "direction": direction,
        "progress": progress,
        "eased_progress": round(eased, 4),
        "displacement_x": round(max(-32.0, min(32.0, displacement_x)), 3),
        "displacement_y": round(max(-14.0, min(0.0, displacement_y)), 3),
        "target_type": target["target_type"],
        "target_id": target["target_id"],
        "target_name": target["target_name"],
        "continuity": "preserve_existing_character_profile_and_scene_identity",
        "capability": "deterministic_bounded_2d_character_translation",
        "limitation": "rule_based_2d_movement_not_navigation_or_a_trained_model",
    }
}
