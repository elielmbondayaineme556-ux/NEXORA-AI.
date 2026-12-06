"""NEXORA ENVIRONMENT ATTENTION TIMING ENGINE V7.7.

Shapes when a character notices and observes an explicitly identified scene feature.
This is deterministic timing metadata, not visual perception or autonomous acting.
"""
from __future__ import annotations

import math


def get_environment_attention_timing_plan(attention_target: str | None,
                                          progress: float = 0.0,
                                          base_intensity: float = 1.0) -> dict:
    if attention_target is not None and (not isinstance(attention_target, str) or not attention_target.strip()):
        raise ValueError("La cible d'attention doit être un texte non vide ou None.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress):
        raise ValueError("La progression doit être un nombre fini.")
    if isinstance(base_intensity, bool) or not isinstance(base_intensity, (int, float)) or not math.isfinite(base_intensity):
        raise ValueError("L'intensité doit être un nombre fini.")
    phase = max(0.0, min(1.0, float(progress)))
    intensity = max(0.0, min(1.0, float(base_intensity)))
    if not attention_target:
        stage, envelope = "inactive", 0.0
    elif phase < 0.2:
        stage, envelope = "anticipation", phase / 0.2
    elif phase < 0.4:
        stage, envelope = "orientation", 1.0
    elif phase < 0.8:
        stage, envelope = "observation", 1.0
    else:
        stage, envelope = "release", (1.0 - phase) / 0.2
    envelope = max(0.0, min(1.0, envelope))
    plan = {
        "version": "7.7",
        "module": "NEXORA ENVIRONMENT ATTENTION TIMING ENGINE",
        "attention_target": attention_target.strip() if attention_target else None,
        "progress": round(phase, 4),
        "stage": stage,
        "attention_envelope": round(envelope, 4),
        "effective_intensity": round(intensity * envelope, 4),
        "capability": "deterministic_environment_attention_timing",
        "limitation": "timing_cues_only_without_learned_perception_or_autonomous_performance",
    }
    if not validate_environment_attention_timing_plan(plan):
        raise ValueError("Plan temporel d'attention invalide.")
    return plan


def validate_environment_attention_timing_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "7.7":
        return False
    if plan.get("stage") not in {"inactive", "anticipation", "orientation", "observation", "release"}:
        return False
    target = plan.get("attention_target")
    if target is not None and (not isinstance(target, str) or not target.strip()):
        return False
    for key in ("progress", "attention_envelope", "effective_intensity"):
        value = plan.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 1:
            return False
    if (target is None) != (plan.get("stage") == "inactive"):
        return False
    return True
