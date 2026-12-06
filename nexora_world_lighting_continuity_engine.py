"""NEXORA WORLD LIGHTING CONTINUITY ENGINE V8.5.

Keeps the lighting identity of a recurring location stable across scenes.
The light remains a deterministic 2D rendering cue, not physical illumination.
"""
from __future__ import annotations

import math

from nexora_lighting_engine import get_scene_lighting_plan


_DIRECTIONS = {"upper_left", "upper_right", "side", "center"}


def _valid_color(value) -> bool:
    return (
        isinstance(value, (list, tuple)) and len(value) == 3
        and all(isinstance(channel, int) and not isinstance(channel, bool)
                and 0 <= channel <= 255 for channel in value)
    )


def _apply_explicit_override(base: dict, override) -> dict:
    result = dict(base)
    if override is None:
        return result
    if not isinstance(override, dict):
        raise ValueError("world_lighting doit être un objet.")
    if "color" in override:
        if not _valid_color(override["color"]):
            raise ValueError("La couleur d'éclairage doit être un RGB valide.")
        result["color"] = list(override["color"])
    if "direction" in override:
        if override["direction"] not in _DIRECTIONS:
            raise ValueError("Direction d'éclairage inconnue.")
        result["direction"] = override["direction"]
    if "intensity" in override:
        value = override["intensity"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 0.35:
            raise ValueError("L'intensité doit être comprise entre 0 et 0.35.")
        result["intensity"] = float(value)
    if "shadow_strength" in override:
        value = override["shadow_strength"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
            raise ValueError("La force des ombres doit être comprise entre 0 et 1.")
        result["shadow_strength"] = float(value)
    if "color_temperature" in override:
        value = override["color_temperature"]
        if isinstance(value, bool) or not isinstance(value, int) or not 1000 <= value <= 12000:
            raise ValueError("La température doit être comprise entre 1000 et 12000 K.")
        result["color_temperature"] = value
    if "lighting_type" in override:
        value = override["lighting_type"]
        if not isinstance(value, str) or not value.strip() or len(value) > 40:
            raise ValueError("Le type d'éclairage est invalide.")
        result["lighting_type"] = value.strip()
    return result


def create_world_lighting_plans(scenes: list[dict],
                                world_consistency_plans: list[dict]) -> list[dict]:
    """Build a stable lighting signature for each recurring location."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Une liste non vide de scènes est nécessaire.")
    if not isinstance(world_consistency_plans, list) or len(scenes) != len(world_consistency_plans):
        raise ValueError("Chaque scène doit posséder son plan de cohérence du monde.")
    canonical = {}
    plans = []
    for index, (scene, world_plan) in enumerate(zip(scenes, world_consistency_plans), start=1):
        if not isinstance(scene, dict) or not isinstance(world_plan, dict):
            raise TypeError("Les scènes et plans du monde doivent être des objets.")
        location_id = world_plan.get("location_id")
        if not isinstance(location_id, str) or not location_id:
            raise ValueError("Identifiant de lieu manquant.")
        if location_id not in canonical:
            base = get_scene_lighting_plan(scene, 0.25)
            base = _apply_explicit_override(base, scene.get("world_lighting"))
            canonical[location_id] = {
                "lighting_type": base["lighting_type"],
                "color": list(base["color"]),
                "intensity": float(base["intensity"]),
                "direction": base["direction"],
                "shadow_strength": float(base["shadow_strength"]),
                "color_temperature": int(base["color_temperature"]),
            }
        signature = canonical[location_id]
        plans.append({
            "version": "8.5",
            "module": "NEXORA WORLD LIGHTING CONTINUITY ENGINE",
            "scene_number": index,
            "location_id": location_id,
            **{
                key: (list(value) if isinstance(value, list) else value)
                for key, value in signature.items()
            },
            "continuity_applied": True,
            "deterministic": True,
        })
    return plans


def validate_world_lighting_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "8.5":
        return False
    if plan.get("module") != "NEXORA WORLD LIGHTING CONTINUITY ENGINE":
        return False
    if not isinstance(plan.get("location_id"), str) or not plan["location_id"]:
        return False
    if not isinstance(plan.get("lighting_type"), str) or not plan["lighting_type"]:
        return False
    if not _valid_color(plan.get("color")):
        return False
    if plan.get("direction") not in _DIRECTIONS:
        return False
    intensity = plan.get("intensity")
    shadow = plan.get("shadow_strength")
    temperature = plan.get("color_temperature")
    if isinstance(intensity, bool) or not isinstance(intensity, (int, float)) or not 0 <= intensity <= 0.35:
        return False
    if isinstance(shadow, bool) or not isinstance(shadow, (int, float)) or not 0 <= shadow <= 1:
        return False
    if isinstance(temperature, bool) or not isinstance(temperature, int) or not 1000 <= temperature <= 12000:
        return False
    return plan.get("continuity_applied") is True


def get_world_lighting_frame_plan(plan: dict, progress: float = 0.5) -> dict:
    """Add a restrained deterministic light pulse without changing its identity."""
    if not validate_world_lighting_plan(plan):
        raise ValueError("Plan de lumière cohérente invalide.")
    try:
        phase = float(progress)
        if not math.isfinite(phase):
            phase = 0.5
    except (TypeError, ValueError):
        phase = 0.5
    phase = max(0.0, min(1.0, phase))
    result = dict(plan)
    result["color"] = list(plan["color"])
    pulsed_intensity = plan["intensity"] * (0.92 + 0.08 * math.sin(phase * math.tau))
    result["intensity"] = round(max(0.0, min(0.35, pulsed_intensity)), 4)
    result["progress"] = round(phase, 4)
    return result
