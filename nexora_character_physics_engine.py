"""NEXORA CHARACTER PHYSICS ENGINE V5.1.

Small deterministic spring-like secondary motion for procedural 2D characters.
The bounded analytic response avoids stateful simulation and heavy dependencies.
"""
from __future__ import annotations

import math

from nexora_character_motion_engine import get_scene_character_motion_plan


def get_character_physics_plan(scene: dict, progress: float) -> dict:
    """Calculate subtle bounded inertia, lean and settling for a scene frame."""
    if (not isinstance(progress, (int, float)) or isinstance(progress, bool)
            or not math.isfinite(progress)):
        progress = 0.0
    progress = max(0.0, min(1.0, float(progress)))
    motion = get_scene_character_motion_plan(scene, progress)
    phase = motion["phase"]
    action = motion["motion"]

    # A damped oscillation gives a spring-like response without accumulated state.
    envelope = math.exp(-3.2 * progress)
    oscillation = math.sin(progress * math.tau * 2.0) * envelope
    if action == "walk_cycle":
        lean = 1.8 * math.sin(phase)
        bounce = 1.4 * abs(math.sin(phase))
        settle = 0.0
    elif action in {"point", "interact", "celebrate"}:
        lean = (1.5 if action != "celebrate" else -1.2) * math.sin(math.pi * progress)
        bounce = 1.2 * abs(oscillation)
        settle = 1.6 * oscillation
    else:
        lean = 0.0
        bounce = 0.35 * abs(oscillation)
        settle = oscillation

    return {
        "module": "NEXORA CHARACTER PHYSICS ENGINE",
        "version": "5.1",
        "motion": action,
        "progress": progress,
        "lean_degrees": round(max(-2.0, min(2.0, lean)), 3),
        "bounce_offset": round(max(0.0, min(2.0, bounce)), 3),
        "settle_offset": round(max(-2.0, min(2.0, settle)), 3),
        "spring_response": "bounded_analytic_damped_oscillation",
        "capability": "lightweight_secondary_motion_and_inertia",
        "limitation": "procedural_2d_effects_not_physical_simulation_or_trained_model",
    }
