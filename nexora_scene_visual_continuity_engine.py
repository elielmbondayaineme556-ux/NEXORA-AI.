"""NEXORA SCENE VISUAL CONTINUITY ENGINE V8.8.

Carries stable visual signatures and shot-to-shot continuity cues across a storyboard.
It orchestrates existing procedural plans; it does not infer pixels or train a model.
"""
from __future__ import annotations

def create_scene_visual_continuity_plans(
    scenes: list[dict],
    world_plans: list[dict],
    composition_plans: list[dict] | None = None,
) -> list[dict]:
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Une liste non vide de scènes est nécessaire.")
    if not isinstance(world_plans, list) or len(world_plans) != len(scenes):
        raise ValueError("Un plan de monde par scène est nécessaire.")
    if composition_plans is None:
        composition_plans = [{} for _ in scenes]
    if not isinstance(composition_plans, list) or len(composition_plans) != len(scenes):
        raise ValueError("Un plan de composition par scène est nécessaire.")
    plans = []
    previous = None
    for index, (scene, world, composition) in enumerate(zip(scenes, world_plans, composition_plans), start=1):
        if not isinstance(scene, dict) or not isinstance(world, dict) or not isinstance(composition, dict):
            raise TypeError("Les entrées de continuité doivent être des objets.")
        location_id = world.get("location_id")
        environment = world.get("environment_plan")
        if not isinstance(location_id, str) or not location_id or not isinstance(environment, dict):
            raise ValueError("La signature du lieu est invalide.")
        palette = environment.get("palette")
        if not isinstance(palette, dict):
            raise ValueError("La palette du lieu est invalide.")
        signature = {
            "location_id": location_id,
            "theme": environment.get("theme"),
            "palette": {key: tuple(value) for key, value in palette.items()},
            "horizon": environment.get("horizon"),
            "landmark_count": environment.get("landmark_count"),
            "art_mode": environment.get("art_mode"),
        }
        same_location = previous is not None and previous["location_id"] == location_id
        if index == 1:
            transition = "opening"
        elif same_location:
            transition = "continuity_cut"
        else:
            transition = "location_change"
        framing = composition.get("framing", "balanced_storytelling")
        if framing not in {"environment_first", "face_first", "balanced_storytelling"}:
            framing = "balanced_storytelling"
        continuity = {
            "version": "8.8",
            "module": "NEXORA SCENE VISUAL CONTINUITY ENGINE",
            "scene_number": index,
            "location_id": location_id,
            "transition": transition,
            "same_location_as_previous": bool(same_location),
            "visual_signature": signature,
            "framing": framing,
            "continuity_fields": ["theme", "palette", "horizon", "landmark_count", "art_mode"],
            "match_signature": bool(same_location and previous == signature),
            "deterministic": True,
            "limitation": "storyboard_metadata_continuity_not_visual_ai_tracking",
        }
        plans.append(continuity)
        previous = signature
    return plans


def validate_scene_visual_continuity_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "8.8":
        return False
    if plan.get("module") != "NEXORA SCENE VISUAL CONTINUITY ENGINE":
        return False
    if not isinstance(plan.get("location_id"), str) or not plan["location_id"]:
        return False
    if plan.get("transition") not in {"opening", "continuity_cut", "location_change"}:
        return False
    if not isinstance(plan.get("same_location_as_previous"), bool):
        return False
    signature = plan.get("visual_signature")
    if not isinstance(signature, dict):
        return False
    if signature.get("location_id") != plan["location_id"]:
        return False
    if not isinstance(signature.get("palette"), dict):
        return False
    if plan.get("framing") not in {"environment_first", "face_first", "balanced_storytelling"}:
        return False
    return isinstance(plan.get("continuity_fields"), list) and len(plan["continuity_fields"]) == 5
