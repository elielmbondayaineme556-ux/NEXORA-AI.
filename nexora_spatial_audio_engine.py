"""V10.8: stereo placement of procedural effects by scene, not 3D audio."""
import math
from nexora_sound_effects_engine import validate_sound_effects_plan


def create_spatial_audio_plan(effects):
    validate_sound_effects_plan(effects)
    events = []
    for event in effects["events"]:
        scene = event["scene"]
        pan = (-0.35, 0.35, 0.0)[(scene - 1) % 3]
        events.append({"start": event["start_seconds"],
                       "end": event["start_seconds"] + event["duration_seconds"],
                       "pan": pan})
    return {"module": "NEXORA SPATIAL AUDIO ENGINE", "version": "10.8",
            "duration": effects["duration_seconds"], "events": events}


def build_spatial_audio_filter(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA SPATIAL AUDIO ENGINE" or plan.get("version") != "10.8":
        raise ValueError("Plan spatial invalide.")
    duration = plan.get("duration")
    def finite(v):
        return isinstance(v, (float, int)) and not isinstance(v, bool) and math.isfinite(v)
    if not finite(duration) or not 0 < duration <= 25:
        raise ValueError("Durée invalide.")
    events = plan.get("events")
    if not isinstance(events, list) or len(events) > 15:
        raise ValueError("Événements invalides.")
    # Select the first matching event when events overlap.
    pan = "0"
    for event in reversed(events):
        if not isinstance(event, dict):
            raise ValueError("Événement invalide.")
        a, b, p = event.get("start"), event.get("end"), event.get("pan")
        if not all(finite(v) for v in (a,b,p)) or not 0 <= a < b <= duration + 0.001 or not -0.35 <= p <= 0.35:
            raise ValueError("Position sonore hors limites.")
        pan = f"if(between(t,{a:.6f},{b:.6f}),{p:.2f},{pan})"
    # Mono effects are converted to stereo first. Preserve both channels.
    return (f"aformat=channel_layouts=stereo,aeval="
            f"'val(0)*(1-max(0,{pan}))|val(1)*(1+min(0,{pan}))':c=stereo")
