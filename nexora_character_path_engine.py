"""NEXORA CHARACTER PATH ENGINE V5.3.

Builds a deterministic, bounded 2D Bézier path from an existing movement plan.
It does not invent destinations, perform obstacle navigation, or use a trained model.
"""
from __future__ import annotations

import math

from nexora_character_movement_engine import get_character_movement_plan


def _safe_progress(progress: float) -> float:
    if (not isinstance(progress, (int, float)) or isinstance(progress, bool)
            or not math.isfinite(progress)):
        return 0.0
    return max(0.0, min(1.0, float(progress)))


def get_character_path_plan(
    scene: dict, progress: float, movement_plan: dict | None = None
) -> dict:
    """Return the sampled position and metadata for one character path frame."""
    phase = _safe_progress(progress)
    if not isinstance(scene, dict):
        scene = {}
    movement = movement_plan if isinstance(movement_plan, dict) else (
        get_character_movement_plan(scene, phase)
    )
    action = movement.get("action", "idle")
    direction = movement.get("direction", "none")
    try:
        end_x = float(movement.get("displacement_x", 0.0))
        end_y = float(movement.get("displacement_y", 0.0))
    except (TypeError, ValueError):
        end_x, end_y = 0.0, 0.0
    if not math.isfinite(end_x):
        end_x = 0.0
    if not math.isfinite(end_y):
        end_y = 0.0
    end_x = max(-32.0, min(32.0, end_x))
    end_y = max(-14.0, min(0.0, end_y))

    # A small, action-specific control-point offset creates a gentle curved path.
    curve_y = (-6.0 if action in {"lateral", "approach"} else -2.0) if action not in {"idle", "stop"} else 0.0
    curve_x = 0.0
    if direction == "left":
        curve_x = -4.0
    elif direction == "right":
        curve_x = 4.0
    control_x = max(-16.0, min(16.0, end_x * 0.35 + curve_x))
    control_y = max(-10.0, min(0.0, end_y * 0.35 + curve_y))

    eased = phase * phase * (3.0 - 2.0 * phase)
    inverse = 1.0 - eased
    offset_x = 2.0 * inverse * eased * control_x + eased * eased * end_x
    offset_y = 2.0 * inverse * eased * control_y + eased * eased * end_y
    offset_x = max(-32.0, min(32.0, offset_x))
    offset_y = max(-14.0, min(0.0, offset_y))

    return {
        "module": "NEXORA CHARACTER PATH ENGINE",
        "version": "5.3",
        "action": action,
        "direction": direction,
        "progress": phase,
        "eased_progress": round(eased, 4),
        "path_type": "quadratic_bezier" if action not in {"idle", "stop"} else "stationary",
        "start": [0.0, 0.0],
        "control": [round(control_x, 3), round(control_y, 3)],
        "end": [round(end_x, 3), round(end_y, 3)],
        "offset_x": round(offset_x, 3),
        "offset_y": round(offset_y, 3),
        "target_id": movement.get("target_id"),
        "continuity": "preserve_existing_character_identity_and_movement_target",
        "capability": "deterministic_bounded_2d_bezier_character_paths",
        "limitation": "rule_based_2d_paths_without_obstacle_navigation_or_a_trained_model",
    }
