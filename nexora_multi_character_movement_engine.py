"""NEXORA MULTI-CHARACTER MOVEMENT ENGINE V7.4.

Coordinates bounded 2D stage movement for an existing scene cast.
Only explicit scene movement cues produce translation.
"""
from __future__ import annotations

import math


def create_multi_character_movement_plan(scene: dict, performance_plan: dict,
                                         layout: list, progress: float = 0.0) -> dict:
    if not isinstance(scene, dict) or not isinstance(performance_plan, dict) or not isinstance(layout, list):
        raise TypeError("La scène, le plan de jeu et la disposition doivent être valides.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress):
        raise TypeError("La progression doit être un nombre fini.")
    phase = max(0.0, min(1.0, float(progress)))
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    if any(cue in text for cue in ("recule", "reculent", "s’éloigne", "s eloigne", "s'éloigne", "prend ses distances")):
        action = "retreat"
    elif any(cue in text for cue in ("s’approche", "s approche", "s'approche", "se rapproche", "avance vers", "viennent vers")):
        action = "approach"
    elif any(cue in text for cue in ("se décale à gauche", "se deplace a gauche", "se déplace à gauche")):
        action = "side_left"
    elif any(cue in text for cue in ("se décale à droite", "se deplace a droite", "se déplace à droite")):
        action = "side_right"
    else:
        action = "hold"
    eased = phase * phase * (3.0 - 2.0 * phase)
    positions = {item.get("character_id"): float(item.get("x", 0)) for item in layout}
    speaker_id = performance_plan.get("speaker_id")
    speaker_x = positions.get(speaker_id)
    actors = []
    for item in layout:
        cid = item.get("character_id")
        x = positions.get(cid, 0.0)
        role = item.get("role", "observer")
        dx = 0.0
        if action in {"approach", "retreat"} and speaker_x is not None and role != "speaker":
            toward = 1.0 if speaker_x > x else -1.0 if speaker_x < x else 0.0
            dx = toward * (12.0 if action == "approach" else -10.0) * eased
        elif action in {"side_left", "side_right"} and role == "speaker":
            dx = (-10.0 if action == "side_left" else 10.0) * eased
        target_x = max(42.0, min(598.0, x + dx))
        actors.append({"character_id": cid, "role": role, "action": action,
                       "base_x": round(x, 3), "offset_x": round(target_x - x, 3),
                       "x": round(target_x, 3), "y_offset": 0.0})
    plan = {"version": "7.4", "module": "NEXORA MULTI-CHARACTER MOVEMENT ENGINE",
            "action": action, "progress": round(phase, 4),
            "eased_progress": round(eased, 4), "actors": actors,
            "capability": "bounded_role_aware_2d_stage_movement",
            "limitation": "procedural_2d_staging_without_3d_navigation_or_obstacle_avoidance"}
    if not validate_multi_character_movement_plan(plan):
        raise ValueError("Plan de déplacement multi-personnage invalide.")
    return plan


def validate_multi_character_movement_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "7.4":
        return False
    if plan.get("action") not in {"approach", "retreat", "side_left", "side_right", "hold"}:
        return False
    actors = plan.get("actors")
    if not isinstance(actors, list) or len(actors) > 8:
        return False
    seen = set()
    for actor in actors:
        if not isinstance(actor, dict):
            return False
        cid = actor.get("character_id")
        if not isinstance(cid, str) or not cid or cid in seen:
            return False
        seen.add(cid)
        for key, low, high in (("base_x", 42.0, 598.0), ("x", 42.0, 598.0),
                               ("offset_x", -32.0, 32.0), ("y_offset", -14.0, 14.0)):
            value = actor.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
                return False
    return True
