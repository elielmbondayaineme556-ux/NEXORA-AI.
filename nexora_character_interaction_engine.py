"""NEXORA CHARACTER INTERACTION ENGINE V7.2.

Coordinates non-contact visual interactions for a procedural 2D scene cast.
"""
from __future__ import annotations


def create_character_interaction_plan(scene: dict, performance_plan: dict,
                                      layout: list, progress: float = 0.0) -> dict:
    if not isinstance(scene, dict) or not isinstance(performance_plan, dict) or not isinstance(layout, list):
        raise TypeError("Invalid interaction inputs.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)):
        raise TypeError("Progress must be numeric.")
    progress = max(0.0, min(1.0, float(progress)))
    if len(layout) < 2:
        return {"version": "7.2", "actors": [], "phase": "solo"}
    positions = {item["character_id"]: item["x"] for item in layout}
    speaker = performance_plan.get("speaker_id")
    speaker_x = positions.get(speaker)
    center = sum(positions.values()) / len(positions)
    actors = []
    for item in layout:
        cid = item["character_id"]
        role = item.get("role", "observer")
        x = positions[cid]
        target_x = speaker_x if role != "speaker" and speaker_x is not None else center
        if abs(target_x - x) < 1:
            target_x = center
        gaze = "right" if target_x > x else "left" if target_x < x else "forward"
        if role == "speaker":
            reaction = "speaking"
            gesture = "open_hand" if 0.2 <= progress <= 0.78 else "rest"
        elif role == "listener":
            reaction = "attentive" if progress < 0.72 else "responding"
            gesture = "small_nod" if 0.28 <= progress <= 0.78 else "rest"
        else:
            reaction = "subtle_reaction"
            gesture = "group_attention"
        intensity = 0.72 if role == "speaker" else 0.46 if role == "listener" else 0.24
        actors.append({
            "character_id": cid, "gaze_direction": gaze, "reaction": reaction,
            "gesture_cue": gesture, "interaction_intensity": round(intensity, 3),
            "target_character_id": speaker if role != "speaker" else None,
        })
    plan = {
        "version": "7.2", "module": "NEXORA CHARACTER INTERACTION ENGINE",
        "phase": performance_plan.get("phase", "exchange"),
        "progress": round(progress, 4), "actors": actors,
    }
    if not validate_character_interaction_plan(plan):
        raise ValueError("Invalid character interaction plan.")
    return plan


def validate_character_interaction_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "7.2":
        return False
    if plan.get("phase") not in {"solo", "opening", "exchange", "response"}:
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
        if actor.get("gaze_direction") not in {"left", "right", "forward"}:
            return False
        if actor.get("reaction") not in {"speaking", "attentive", "responding", "subtle_reaction"}:
            return False
        if actor.get("gesture_cue") not in {"open_hand", "small_nod", "group_attention", "rest"}:
            return False
        value = actor.get("interaction_intensity")
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 1:
            return False
    return True
