"""V10.6: gentle dialogue filtering before mixing; no speech recognition."""
import math


def create_voice_clarity_plan(duration):
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or not 0 < duration <= 25:
        raise ValueError("Durée de voix invalide.")
    return {"module": "NEXORA AUDIO VOICE CLARITY ENGINE", "version": "10.6",
            "duration": float(duration), "highpass_hz": 80, "presence_db": 1.5,
            "fade_seconds": min(0.02, duration / 4)}


def validate_voice_clarity_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA AUDIO VOICE CLARITY ENGINE" or plan.get("version") != "10.6":
        raise ValueError("Plan voix invalide.")
    expected = create_voice_clarity_plan(plan.get("duration"))
    if plan != expected:
        raise ValueError("Paramètres voix invalides.")
    return True


def build_voice_clarity_filter(plan):
    validate_voice_clarity_plan(plan)
    d = plan["duration"]
    fade = plan["fade_seconds"]
    return (f"highpass=f=80,equalizer=f=2500:t=q:w=1:g=1.5,"
            f"afade=t=in:st=0:d={fade:.6f},"
            f"afade=t=out:st={d-fade:.6f}:d={fade:.6f}")
