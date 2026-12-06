"""NEXORA CHARACTER MOTION ENGINE V5.0.

Deterministic per-frame motion coordination for reusable 2D character sprites.
No learned motion model is used.
"""
from __future__ import annotations

import math

_ALLOWED_MOTIONS = {"idle", "walk_cycle", "point", "celebrate", "interact"}


def get_scene_character_motion_plan(scene: dict, progress: float) -> dict:
    """Return a bounded, repeatable motion state for one scene frame."""
    if not isinstance(scene, dict):
        scene = {}
    if (not isinstance(progress, (int, float)) or isinstance(progress, bool)
            or not math.isfinite(progress)):
        progress = 0.0
    progress = max(0.0, min(1.0, float(progress)))
    from nexora_character_engine import get_scene_emotion_plan
    emotion = get_scene_emotion_plan(scene)
    pose = emotion.get("pose", "standing")
    gesture = emotion.get("gesture", "idle")
    if pose == "walking":
        motion = "walk_cycle"
    elif pose == "pointing":
        motion = "point"
    elif pose == "celebrating":
        motion = "celebrate"
    elif emotion.get("interaction") is not None:
        motion = "interact"
    else:
        motion = "idle"
    eased = progress * progress * (3.0 - 2.0 * progress)
    phase = (progress * math.tau * (2.0 if motion == "walk_cycle" else 1.0))
    if motion == "walk_cycle":
        sprite_progress = (phase % math.tau) / math.tau
        vertical_offset = round(abs(math.sin(phase)) * 2.0)
        horizontal_offset = round(math.sin(phase) * 2.0)
    elif motion == "celebrate":
        sprite_progress = eased
        vertical_offset = round(-3.0 * math.sin(math.pi * eased))
        horizontal_offset = 0
    elif motion in {"point", "interact"}:
        sprite_progress = eased
        vertical_offset = round(-1.5 * math.sin(math.pi * eased))
        horizontal_offset = round(1.5 * math.sin(math.pi * eased))
    else:
        sprite_progress = eased
        vertical_offset = round(math.sin(progress * math.tau) * 1.0)
        horizontal_offset = 0
    return {
        "module": "NEXORA CHARACTER MOTION ENGINE",
        "version": "5.0",
        "motion": motion,
        "pose": pose,
        "expression": emotion.get("emotion", "neutral"),
        "gesture": gesture,
        "progress": progress,
        "sprite_progress": max(0.0, min(1.0, sprite_progress)),
        "vertical_offset": max(-3, min(3, vertical_offset)),
        "horizontal_offset": max(-2, min(2, horizontal_offset)),
        "phase": phase,
        "continuity": "same_character_profile_and_scene_motion_plan",
        "capability": "deterministic_frame_synchronized_2d_motion",
        "limitation": "procedural_motion_not_a_trained_motion_model",
    }
