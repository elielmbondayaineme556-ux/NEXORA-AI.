"""NEXORA VISUAL QUALITY ENGINE V4.0: deterministic visual-plan coordinator.

This module harmonizes existing lightweight visual plans. It does not render
pixels itself and does not use a trained generative model.
"""

from __future__ import annotations

import math

from nexora_lighting_engine import get_scene_lighting_plan
from nexora_depth_engine import get_scene_depth_plan
from nexora_atmosphere_engine import get_scene_atmosphere_plan
from nexora_texture_engine import get_scene_texture_plan
from nexora_material_engine import get_scene_material_plan


def _safe_progress(progress: float) -> float:
    try:
        value = float(progress)
        if not math.isfinite(value):
            value = 0.5
    except (TypeError, ValueError):
        value = 0.5
    return max(0.0, min(1.0, value))


def _scene_text(scene: dict) -> str:
    return " ".join(
        str(scene.get(key, ""))
        for key in ("title", "story_beat", "visual_prompt", "visual_direction", "description")
    ).lower()


def get_scene_visual_quality_plan(scene: dict | None, progress: float = 0.5) -> dict:
    """Coordinate existing visual engines into one stable per-scene quality plan."""
    if not isinstance(scene, dict):
        scene = {}
    phase = _safe_progress(progress)

    lighting = get_scene_lighting_plan(scene, phase)
    depth = get_scene_depth_plan(scene, phase)
    atmosphere = get_scene_atmosphere_plan(scene, phase)
    texture = get_scene_texture_plan(scene, phase)
    material = get_scene_material_plan(scene, phase)

    theme = depth.get("theme", "abstract")
    text = _scene_text(scene)
    subject_cues = ("personnage", "exploratrice", "explorateur", "robot", "héros",
                    "personne", "portrait", "character")
    subject_focus = any(cue in text for cue in subject_cues)
    profile = "subject_focused" if subject_focus else (
        "environment_focused" if theme != "abstract" else "balanced"
    )

    # A shared, conservative composition policy keeps the lower caption panel clear.
    balance = {
        "subject_priority": 0.62 if subject_focus else 0.48,
        "background_priority": 0.38 if subject_focus else 0.52,
        "detail_strength": 0.82 if subject_focus else 1.0,
        "protected_text_top": 205,
    }
    components = {
        "lighting": lighting,
        "depth": depth,
        "atmosphere": atmosphere,
        "texture": texture,
        "material": material,
    }
    return {
        "module": "NEXORA VISUAL QUALITY ENGINE",
        "version": "4.0",
        "profile": profile,
        "theme": theme,
        "progress": round(phase, 4),
        "component_status": {name: isinstance(plan, dict) for name, plan in components.items()},
        "scene_balance": balance,
        "components": components,
        "capability": "deterministic_visual_plan_coordination",
        "limitation": "procedural_coordinator_not_a_trained_visual_generation_model",
    }
