"""NEXORA CHARACTER GESTURE ANIMATION ENGINE V7.3.

Produces bounded, deterministic 2D gesture motion for a scene character.
"""
from __future__ import annotations
import math

GESTURES = {"open_hand", "small_nod", "group_attention", "rest"}

def get_character_gesture_plan(gesture: str, progress: float = 0.0, intensity: float = 0.5) -> dict:
    """Return small arm/head offsets for one visual gesture cue."""
    if gesture not in GESTURES:
        raise ValueError("Geste NEXORA inconnu.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)):
        raise TypeError("La progression doit être numérique.")
    if isinstance(intensity, bool) or not isinstance(intensity, (int, float)):
        raise TypeError("L’intensité doit être numérique.")
    progress = max(0.0, min(1.0, float(progress)))
    intensity = max(0.0, min(1.0, float(intensity)))
    envelope = math.sin(math.pi * progress)
    pulse = 0.5 + 0.5 * math.sin(progress * math.tau * 2.0)
    if gesture == "open_hand":
        arm_lift, arm_reach, head_nod = 10.0 * envelope * intensity, 5.0 * envelope * intensity, 0.0
    elif gesture == "small_nod":
        arm_lift, arm_reach = 1.5 * envelope * intensity, 0.0
        head_nod = 2.8 * envelope * pulse * intensity
    elif gesture == "group_attention":
        arm_lift, arm_reach, head_nod = 3.5 * envelope * intensity, 2.0 * envelope * intensity, 0.8 * envelope * intensity
    else:
        arm_lift = arm_reach = head_nod = 0.0
    return {"version": "7.3", "gesture": gesture, "progress": round(progress, 4),
            "intensity": round(intensity, 4), "arm_lift": round(min(10.0, max(0.0, arm_lift)), 4),
            "arm_reach": round(min(5.0, max(0.0, arm_reach)), 4),
            "head_nod": round(min(2.8, max(0.0, head_nod)), 4)}

def validate_character_gesture_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "7.3" or plan.get("gesture") not in GESTURES:
        return False
    for key, upper in (("progress", 1.0), ("intensity", 1.0), ("arm_lift", 10.0), ("arm_reach", 5.0), ("head_nod", 2.8)):
        value = plan.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0.0 <= value <= upper:
            return False
    return True
