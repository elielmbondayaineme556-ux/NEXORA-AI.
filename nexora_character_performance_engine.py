"""NEXORA CHARACTER PERFORMANCE ENGINE V6.1.

Shapes a character's scene timing into anticipation, main action and recovery.
Uses explicit storyboard cues and bounded deterministic curves, not learned motion.
"""
from __future__ import annotations

import math

from nexora_character_engine import get_scene_emotion_plan


def get_character_performance_plan(scene: dict, progress: float,
                                   pacing: str = "normal") -> dict:
    """Return a bounded acting phase and eased motion clock for one frame."""
    if not isinstance(scene, dict):
        raise TypeError("La scène du personnage doit être un objet.")
    if pacing not in {"slow", "normal", "fast"}:
        raise ValueError("Le rythme de jeu du personnage est invalide.")
    if (not isinstance(progress, (int, float)) or isinstance(progress, bool)
            or not math.isfinite(progress)):
        progress = 0.0
    progress = max(0.0, min(1.0, float(progress)))

    if progress < 0.18:
        phase = "anticipation"
        local = progress / 0.18
        motion_progress = 0.12 * local
    elif progress < 0.82:
        phase = "main_action"
        local = (progress - 0.18) / 0.64
        motion_progress = 0.12 + 0.76 * local
    else:
        phase = "recovery"
        local = (progress - 0.82) / 0.18
        motion_progress = 0.88 + 0.12 * local

    eased = local * local * (3.0 - 2.0 * local)
    emotion = get_scene_emotion_plan(scene)
    base_energy = {
        "standing": 0.35, "walking": 0.72,
        "pointing": 0.58, "celebrating": 0.9,
    }.get(emotion["pose"], 0.35)
    pacing_scale = {"slow": 0.72, "normal": 1.0, "fast": 1.12}[pacing]
    intensity = max(0.0, min(1.0, base_energy * pacing_scale))
    if phase == "anticipation":
        phase_weight = 0.25 + 0.75 * eased
    elif phase == "recovery":
        phase_weight = 1.0 - 0.35 * eased
    else:
        phase_weight = 1.0
    return {
        "module": "NEXORA CHARACTER PERFORMANCE ENGINE",
        "version": "6.1",
        "phase": phase,
        "progress": round(progress, 4),
        "phase_progress": round(eased, 4),
        "motion_progress": round(max(0.0, min(1.0, motion_progress)), 4),
        "emotion": emotion["emotion"],
        "pose": emotion["pose"],
        "gesture": emotion["gesture"],
        "interaction": emotion["interaction"],
        "acting_intensity": round(intensity, 4),
        "performance_weight": round(max(0.0, min(1.0, phase_weight)), 4),
        "pacing": pacing,
        "continuity": "same_character_identity_across_scene",
        "planning_type": "deterministic_timing_curves",
        "limitation": "procedural_2d_performance_not_a_learned_acting_model",
    }
