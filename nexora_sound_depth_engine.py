"""V10.9: bounded distance cues for procedural stereo effects."""
import math
from nexora_spatial_audio_engine import build_spatial_audio_filter


def create_sound_depth_plan(spatial):
    build_spatial_audio_filter(spatial)
    events = []
    for i, event in enumerate(spatial["events"]):
        distance = (0.2, 0.55, 0.85)[i % 3]
        events.append({"start": event["start"], "end": event["end"],
                       "distance": distance, "gain": round(1 - 0.5 * distance, 3)})
    return {"module": "NEXORA SOUND DEPTH ENGINE", "version": "10.9",
            "duration": spatial["duration"], "events": events}


def build_sound_depth_filter(plan):
    def finite(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA SOUND DEPTH ENGINE" or plan.get("version") != "10.9":
        raise ValueError("Plan de profondeur invalide.")
    duration, events = plan.get("duration"), plan.get("events")
    if not finite(duration) or not 0 < duration <= 25 or not isinstance(events, list) or len(events) > 15:
        raise ValueError("Durée ou événements invalides.")
    gain = "1"
    for event in reversed(events):
        if not isinstance(event, dict):
            raise ValueError("Événement invalide.")
        a, b, d, g = (event.get(k) for k in ("start", "end", "distance", "gain"))
        if not all(finite(v) for v in (a,b,d,g)) or not 0 <= a < b <= duration + 0.001 or not 0 <= d <= 1 or not 0.5 <= g <= 1 or abs(g - (1 - 0.5*d)) > 0.001:
            raise ValueError("Profondeur hors limites.")
        gain = f"if(between(t,{a:.6f},{b:.6f}),{g:.3f},{gain})"
    return f"volume='{gain}':eval=frame"
