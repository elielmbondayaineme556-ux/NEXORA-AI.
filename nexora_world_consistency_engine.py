"""NEXORA WORLD CONSISTENCY ENGINE V8.3.

Keeps procedural 2D environment signatures stable for scenes sharing a location ID.
This is deterministic art direction, not neural image generation.
"""
from __future__ import annotations

import re

from nexora_scene_environment_generator import (
    create_scene_environment_plan,
    validate_scene_environment_plan,
)


def _location_key(scene: dict, fallback_theme: str) -> tuple[str, str]:
    for field in ("location_id", "environment_id", "world_id"):
        value = scene.get(field)
        if isinstance(value, str) and value.strip():
            raw = value.strip()
            return f"{field}:{raw.casefold()}", raw
    for field in ("location_name", "place_name", "environment_setting"):
        value = scene.get(field)
        if isinstance(value, str) and value.strip():
            raw = value.strip()
            return f"place:{raw.casefold()}", raw
    return f"theme:{fallback_theme}", fallback_theme


def _explicit_palette(scene: dict, base: dict) -> dict:
    supplied = scene.get("environment_palette", scene.get("world_palette"))
    if supplied is None:
        return {key: tuple(value) for key, value in base.items()}
    if not isinstance(supplied, dict):
        raise ValueError("La palette explicite doit être un objet.")
    result = {key: tuple(value) for key, value in base.items()}
    for key, value in supplied.items():
        if key not in result:
            continue
        if not isinstance(value, (list, tuple)) or len(value) != 3:
            raise ValueError("Chaque couleur doit contenir trois canaux RGB.")
        if any(isinstance(channel, bool) or not isinstance(channel, int)
               or not 0 <= channel <= 255 for channel in value):
            raise ValueError("Les canaux RGB doivent être des entiers entre 0 et 255.")
        result[key] = tuple(value)
    return result


def create_world_consistency_plans(scenes: list[dict],
                                   art_mode: str = "cinema_realiste") -> list[dict]:
    """Create one stable environment signature per explicit place across scenes."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Une liste non vide de scènes est nécessaire.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène doit être un objet.")
    if art_mode not in {"cinema_realiste", "manga_animation"}:
        art_mode = "cinema_realiste"

    canonical = {}
    plans = []
    for index, scene in enumerate(scenes, start=1):
        base = create_scene_environment_plan(scene, art_mode)
        location_key, location_label = _location_key(scene, base["theme"])
        if location_key not in canonical:
            palette = _explicit_palette(scene, base["palette"])
            signature = {
                "theme": base["theme"],
                "palette": palette,
                "horizon": base["horizon"],
                "landmark_count": base["landmark_count"],
            }
            canonical[location_key] = signature
        signature = canonical[location_key]
        environment_plan = dict(base)
        environment_plan.update({
            "theme": signature["theme"],
            "palette": {key: tuple(value) for key, value in signature["palette"].items()},
            "horizon": signature["horizon"],
            "landmark_count": signature["landmark_count"],
        })
        if not validate_scene_environment_plan(environment_plan):
            raise ValueError("Le plan de décor cohérent est invalide.")
        safe_id = re.sub(r"[^a-z0-9_-]+", "_", location_key.casefold()).strip("_")[:80]
        plans.append({
            "version": "8.3",
            "module": "NEXORA WORLD CONSISTENCY ENGINE",
            "scene_number": index,
            "location_id": safe_id or f"location_{index}",
            "location_label": location_label,
            "theme": signature["theme"],
            "art_mode": art_mode,
            "palette": {key: tuple(value) for key, value in signature["palette"].items()},
            "horizon": signature["horizon"],
            "landmark_count": signature["landmark_count"],
            "continuity_applied": True,
            "environment_plan": environment_plan,
            "deterministic": True,
        })
    return plans


def validate_world_consistency_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "8.3":
        return False
    if plan.get("module") != "NEXORA WORLD CONSISTENCY ENGINE":
        return False
    if not isinstance(plan.get("location_id"), str) or not plan["location_id"]:
        return False
    if plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        return False
    if not isinstance(plan.get("continuity_applied"), bool) or not plan["continuity_applied"]:
        return False
    environment_plan = plan.get("environment_plan")
    if not validate_scene_environment_plan(environment_plan):
        return False
    return (
        plan.get("theme") == environment_plan.get("theme")
        and plan.get("palette") == environment_plan.get("palette")
        and plan.get("horizon") == environment_plan.get("horizon")
    )
