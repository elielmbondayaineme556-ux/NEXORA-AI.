"""NEXORA V10.5: bounded pre-export master gain and limiter."""
import math
from nexora_audio_master_engine import validate_audio_master_plan


def create_audio_auto_mix_plan(master):
    validate_audio_master_plan(master)
    return {
        "module": "NEXORA AUDIO AUTO-MIX ENGINE",
        "version": "10.5",
        "status": "ready",
        "master_gain": 0.95,
        "limiter": 0.95,
        "automatic_loudness_normalization": False,
    }


def validate_audio_auto_mix_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA AUDIO AUTO-MIX ENGINE" or plan.get("version") != "10.5" or plan.get("status") != "ready":
        raise ValueError("Plan auto-mix invalide.")
    for key, low, high in (("master_gain", 0.8, 1.0), ("limiter", 0.5, 0.95)):
        value = plan.get(key)
        if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value) or not low <= value <= high:
            raise ValueError("Niveau auto-mix hors limites.")
    if plan.get("automatic_loudness_normalization") is not False:
        raise ValueError("Normalisation automatique non prise en charge.")
    return True


def build_audio_auto_mix_filter(plan):
    validate_audio_auto_mix_plan(plan)
    # Disable limiter auto-level so the reserved headroom is retained.
    return (f"[mixed]volume={plan['master_gain']:.3f},"
            f"alimiter=limit={plan['limiter']:.3f}:level=0:latency=1[aout]")
