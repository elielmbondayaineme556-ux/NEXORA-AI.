"""V11.9: short master-edge fades to soften export boundaries."""
import math


def create_sound_polish_plan(duration):
    if type(duration) not in (int, float) or not math.isfinite(duration) or not 0 < duration <= 25:
        raise ValueError("Durée invalide.")
    fade = min(0.02, duration / 4)
    return {"module": "NEXORA CINEMATIC SOUND POLISH", "version": "11.9",
            "duration": duration, "fade_seconds": fade}


def build_sound_polish_filter(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA CINEMATIC SOUND POLISH" or plan.get("version") != "11.9":
        raise ValueError("Plan de finition invalide.")
    d, f = plan.get("duration"), plan.get("fade_seconds")
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in (d, f)) or not 0 < d <= 25 or not 0 < f <= min(0.02, d/4):
        raise ValueError("Fondu invalide.")
    return f"[limited]afade=t=in:st=0:d={f:.9f},afade=t=out:st={d-f:.9f}:d={f:.9f}[aout]"
