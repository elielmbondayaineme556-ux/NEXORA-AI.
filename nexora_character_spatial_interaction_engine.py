"""NEXORA CHARACTER SPATIAL INTERACTION ENGINE V7.5.

Coordinates character attention and optional staging around explicitly supplied scene objects.
This is bounded 2D screen-space logic; it does not invent props or perform 3D navigation.
"""
from __future__ import annotations

import math


def _key(value):
    return " ".join(str(value or "").strip().lower().split())


def _objects_from_scene(scene):
    source = scene.get("objects", scene.get("props", []))
    if not isinstance(source, list):
        return []
    objects = []
    seen = set()
    for index, item in enumerate(source[:24]):
        if isinstance(item, str):
            label, object_id, x = item.strip(), item.strip(), None
        elif isinstance(item, dict):
            label = str(item.get("label", item.get("name", item.get("description", "")))).strip()
            object_id = str(item.get("id", label or f"object_{index + 1}")).strip()
            raw_x = item.get("screen_x", item.get("x"))
            x = raw_x if isinstance(raw_x, (int, float)) and not isinstance(raw_x, bool) and math.isfinite(raw_x) and 0 <= raw_x <= 640 else None
        else:
            continue
        if not label and not object_id:
            continue
        identity = _key(object_id or label)
        if identity and identity not in seen:
            seen.add(identity)
            objects.append({"object_id": object_id or label, "label": label or object_id, "x": x})
    return objects


def create_character_spatial_interaction_plan(scene: dict, layout: list,
                                               interaction_plan: dict | None = None,
                                               progress: float = 0.0) -> dict:
    if not isinstance(scene, dict) or not isinstance(layout, list):
        raise TypeError("La scène et la disposition doivent être valides.")
    if interaction_plan is not None and not isinstance(interaction_plan, dict):
        raise TypeError("Le plan d'interaction doit être un objet.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress):
        raise TypeError("La progression doit être un nombre fini.")
    phase = max(0.0, min(1.0, float(progress)))
    objects = _objects_from_scene(scene)
    requested = scene.get("focus_object", scene.get("interaction_target"))
    requested_key = _key(requested)
    target = next((obj for obj in objects
                   if requested_key and requested_key in {_key(obj["object_id"]), _key(obj["label"])}), None)
    movement_text = " ".join(str(scene.get(key, "")) for key in
                             ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    stage_near = any(term in movement_text for term in
                     ("s'approche de la porte", "s’approche de la porte", "s'approche de la table",
                      "s’approche de la table", "approach the object", "move toward the object"))
    eased = phase * phase * (3.0 - 2.0 * phase)
    interactions = {
        item.get("character_id"): item for item in
        (interaction_plan.get("actors", []) if isinstance(interaction_plan, dict) else [])
        if isinstance(item, dict)
    }
    actors = []
    for item in layout:
        cid = item.get("character_id")
        if not isinstance(cid, str) or not cid:
            continue
        actor_interaction = interactions.get(cid, {})
        base_x = float(item.get("x", 0))
        actor_target = item.get("focus_object")
        actor_key = _key(actor_target) or requested_key
        actor_object = next((obj for obj in objects
                             if actor_key and actor_key in {_key(obj["object_id"]), _key(obj["label"])}), None)
        gaze = actor_interaction.get("gaze_direction", "forward")
        target_x = actor_object.get("x") if actor_object else None
        if target_x is not None:
            gaze = "right" if target_x > base_x + 1 else "left" if target_x < base_x - 1 else "forward"
        offset_x = 0.0
        if stage_near and target_x is not None:
            direction = 1.0 if target_x > base_x else -1.0
            offset_x = direction * min(8.0, abs(target_x - base_x) * 0.08) * eased
        actors.append({
            "character_id": cid, "focus_object_id": actor_object["object_id"] if actor_object else None,
            "gaze_direction": gaze, "base_x": round(base_x, 3),
            "offset_x": round(offset_x, 3),
            "x": round(max(42.0, min(598.0, base_x + offset_x)), 3),
        })
    plan = {
        "version": "7.5", "module": "NEXORA CHARACTER SPATIAL INTERACTION ENGINE",
        "progress": round(phase, 4),
        "target_object_id": target["object_id"] if target else None,
        "explicit_object_count": len(objects), "actors": actors,
        "capability": "explicit_object_focus_and_bounded_2d_staging",
        "limitation": "screen_space_only_without_3d_depth_or_collision_simulation",
    }
    if not validate_character_spatial_interaction_plan(plan):
        raise ValueError("Plan spatial invalide.")
    return plan


def validate_character_spatial_interaction_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "7.5":
        return False
    if not isinstance(plan.get("explicit_object_count"), int) or not 0 <= plan["explicit_object_count"] <= 24:
        return False
    if plan.get("target_object_id") is not None and not isinstance(plan["target_object_id"], str):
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
        if actor.get("focus_object_id") is not None and not isinstance(actor.get("focus_object_id"), str):
            return False
        for key, low, high in (("base_x", 0.0, 640.0), ("x", 42.0, 598.0), ("offset_x", -8.0, 8.0)):
            value = actor.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
                return False
    return True
