"""NEXORA SCENE COMPOSITION ENGINE V4.1.

Creates deterministic 2D layout anchors for a scene. This is a lightweight
composition planner, not an image-generation or learned vision model.
"""

from __future__ import annotations

import math


def _progress(value: float) -> float:
    try:
        result = float(value)
        if not math.isfinite(result):
            result = 0.5
    except (TypeError, ValueError):
        result = 0.5
    return max(0.0, min(1.0, result))


def _text(scene: dict) -> str:
    return " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction", "description")).lower()


def get_scene_composition_plan(scene: dict | None, progress: float = 0.5) -> dict:
    """Return stable subject/focal anchors and protected caption bounds."""
    if not isinstance(scene, dict):
        scene = {}
    phase = _progress(progress)
    prompt = _text(scene)

    if any(word in prompt for word in ("à droite", "a droite", "sur la droite", "côté droit")):
        layout, subject_x, focal_x = "subject_right", 470, 165
    elif any(word in prompt for word in ("à gauche", "a gauche", "sur la gauche", "côté gauche")):
        layout, subject_x, focal_x = "subject_left", 145, 500
    elif any(word in prompt for word in ("au centre", "au milieu", "centré", "centree", "centrée")):
        layout, subject_x, focal_x = "centered", 315, 500
    else:
        layout, subject_x, focal_x = "balanced", 145, 500

    if any(word in prompt for word in ("gros plan", "portrait", "visage")):
        shot_scale = "close"
        subject_y = 145
    elif any(word in prompt for word in ("plan large", "panorama", "paysage")):
        shot_scale = "wide"
        subject_y = 166
    else:
        shot_scale = "medium"
        subject_y = 160

    # Keep anchors within the illustrated upper canvas, above the caption panel.
    focal_y = 118 + int(round(math.sin(phase * math.tau) * 5))
    return {
        "module": "NEXORA SCENE COMPOSITION ENGINE",
        "version": "4.1",
        "layout": layout,
        "shot_scale": shot_scale,
        "subject_anchor": [subject_x, subject_y],
        "focal_anchor": [focal_x, focal_y],
        "safe_text_bounds": [24, 205, 616, 336],
        "upper_visual_bounds": [0, 0, 640, 204],
        "progress": round(phase, 4),
        "focus": "subject" if layout != "balanced" else "environment_and_subject",
        "capability": "deterministic_2d_scene_layout",
        "limitation": "rule_based_composition_not_a_trained_visual_model",
    }
