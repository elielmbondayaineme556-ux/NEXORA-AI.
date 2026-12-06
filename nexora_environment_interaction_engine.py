"""NEXORA ENVIRONMENT INTERACTION ENGINE V7.6.

Plans character attention toward explicitly described environmental features.
It uses existing storyboard/world metadata only and performs bounded 2D gaze cues.
"""
from __future__ import annotations

import math


def _scene_text(scene):
    return " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()


def create_environment_interaction_plan(scene: dict, layout: list,
                                        progress: float = 0.0) -> dict:
    if not isinstance(scene, dict) or not isinstance(layout, list):
        raise TypeError("La scène et la disposition doivent être valides.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress):
        raise TypeError("La progression doit être un nombre fini.")
    phase = max(0.0, min(1.0, float(progress)))
    text = _scene_text(scene)
    focus = scene.get("environment_focus")
    if isinstance(focus, dict):
        label = str(focus.get("label", focus.get("name", "élément du décor"))).strip()[:80]
        raw_x = focus.get("screen_x", focus.get("x"))
        target_x = raw_x if isinstance(raw_x, (int, float)) and not isinstance(raw_x, bool) and math.isfinite(raw_x) and 0 <= raw_x <= 640 else None
        source = "explicit_environment_focus"
    elif isinstance(focus, str) and focus.strip():
        label, target_x, source = focus.strip()[:80], None, "explicit_environment_focus"
    else:
        cues = (
            (("paysage", "landscape", "horizon", "panorama"), "paysage"),
            (("fenêtre", "window", "vitre"), "fenêtre"),
            (("porte", "door", "entrée"), "porte"),
            (("ciel", "sky", "nuages", "clouds"), "ciel"),
            (("forêt", "forest", "arbres", "trees"), "forêt"),
            (("mer", "océan", "ocean", "vagues", "waves"), "étendue d'eau"),
        )
        match = next(((words, label) for words, label in cues
                      if any(word in text for word in words)), None)
        if match is None:
            label, target_x, source = None, None, "none"
        else:
            label, target_x, source = match[1], None, "storyboard_environment_cue"
    actors = []
    for item in layout[:8]:
        if not isinstance(item, dict) or not isinstance(item.get("character_id"), str):
            continue
        x = item.get("x", 320)
        x = float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else 320.0
        gaze = "forward"
        if label and target_x is not None:
            gaze = "right" if target_x > x + 1 else "left" if target_x < x - 1 else "forward"
        actors.append({
            "character_id": item["character_id"],
            "attention_target": label,
            "gaze_direction": gaze,
            "attention_intensity": round(0.25 + 0.35 * math.sin(math.pi * phase), 3) if label else 0.0,
        })
    plan = {
        "version": "7.6",
        "module": "NEXORA ENVIRONMENT INTERACTION ENGINE",
        "progress": round(phase, 4),
        "attention_target": label,
        "target_screen_x": target_x,
        "target_source": source,
        "actors": actors,
        "capability": "storyboard_environment_attention_and_2d_gaze",
        "limitation": "no_visual_scene_understanding_or_3d_environment_perception",
    }
    if not validate_environment_interaction_plan(plan):
        raise ValueError("Plan d'interaction avec l'environnement invalide.")
    return plan


def validate_environment_interaction_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "7.6":
        return False
    if plan.get("target_source") not in {"explicit_environment_focus", "storyboard_environment_cue", "none"}:
        return False
    target_x = plan.get("target_screen_x")
    if target_x is not None and (
        isinstance(target_x, bool) or not isinstance(target_x, (int, float))
        or not math.isfinite(target_x) or not 0 <= target_x <= 640
    ):
        return False
    target = plan.get("attention_target")
    if target is not None and not isinstance(target, str):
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
        intensity = actor.get("attention_intensity")
        if isinstance(intensity, bool) or not isinstance(intensity, (int, float)) or not math.isfinite(intensity) or not 0 <= intensity <= 1:
            return False
        if actor.get("attention_target") != target:
            return False
    return True
