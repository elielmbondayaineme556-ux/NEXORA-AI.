"""V11.6: continuous scene-boundary gain envelopes for music and ambience."""
import math
from nexora_cinematic_audio_engine import validate_cinematic_audio_engine_plan


def create_audio_continuity_plan(engine):
    validate_cinematic_audio_engine_plan(engine)
    cues = engine["cues"]
    boundaries = []
    for left, right in zip(cues, cues[1:]):
        t = left["end_seconds"]
        same = left["ambience_profile"] == right["ambience_profile"]
        same_music = left["music_cue"] == right["music_cue"]
        width = min(0.20, (t-left["start_seconds"])/3,
                    (right["end_seconds"]-t)/3)
        boundaries.append({"time": t, "width": width,
                           "ambience_gain": 1.0 if same else 0.8,
                           "music_gain": 1.0 if same_music else 0.85})
    return {"module": "NEXORA AUDIO CONTINUITY ENGINE", "version": "11.6",
            "duration": engine["duration_seconds"], "boundaries": boundaries}


def build_continuity_expression(plan, track):
    if track not in ("ambience", "music") or not isinstance(plan, dict):
        raise ValueError("Piste invalide.")
    if plan.get("module") != "NEXORA AUDIO CONTINUITY ENGINE" or plan.get("version") != "11.6":
        raise ValueError("Plan invalide.")
    duration = plan.get("duration")
    def finite(x):
        return type(x) in (int, float) and math.isfinite(x)
    if not finite(duration) or not 0 < duration <= 25:
        raise ValueError("Durée invalide.")
    boundaries = plan.get("boundaries")
    if not isinstance(boundaries, list) or len(boundaries) > 4:
        raise ValueError("Frontières invalides.")
    parts = []
    previous_end = 0
    for boundary in boundaries:
        if not isinstance(boundary, dict):
            raise ValueError("Frontière invalide.")
        t, w, g = (boundary.get(k) for k in ("time", "width", track+"_gain"))
        if not all(finite(x) for x in (t, w, g)) or not (0 < w <= 0.2 and 0.7 <= g <= 1 and previous_end <= t-w and t+w <= duration):
            raise ValueError("Enveloppe invalide.")
        previous_end = t+w
        if g == 1:
            continue
        # A continuous V-shaped envelope, returning to unity outside the window.
        parts.append(f"if(between(t,{t-w:.6f},{t+w:.6f}),{g:.6f}+{1-g:.6f}*abs(t-{t:.6f})/{w:.6f},1)")
    return "*".join(f"({part})" for part in parts) or "1"
