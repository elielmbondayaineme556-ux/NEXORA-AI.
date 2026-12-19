"""V11.7: scene-aware gain bridges for the continuous music and ambience beds."""
from nexora_cinematic_audio_engine import validate_cinematic_audio_engine_plan


def create_audio_scene_bridge_plan(engine):
    validate_cinematic_audio_engine_plan(engine)
    cues = engine["cues"]
    bridges = []
    for left, right in zip(cues, cues[1:]):
        t = left["end_seconds"]
        width = min(0.35, (t-left["start_seconds"])/3,
                    (right["end_seconds"]-t)/3)
        same_amb = left["ambience_profile"] == right["ambience_profile"]
        same_music = left["music_cue"] == right["music_cue"]
        bridges.append({"time": t, "width": width,
                        "ambience_floor": 1.0 if same_amb else 0.88,
                        "music_floor": 1.0 if same_music else 0.92})
    return {"module": "NEXORA AUDIO SCENE BRIDGE", "version": "11.7",
            "duration": engine["duration_seconds"], "bridges": bridges}


def build_scene_bridge_expression(plan, track):
    """Smooth cosine dip around a boundary; does not crossfade separate sources."""
    import math
    def finite(x):
        return type(x) in (int, float) and math.isfinite(x)
    if track not in ("music", "ambience") or not isinstance(plan, dict):
        raise ValueError("Piste invalide.")
    if plan.get("module") != "NEXORA AUDIO SCENE BRIDGE" or plan.get("version") != "11.7":
        raise ValueError("Plan invalide.")
    duration, bridges = plan.get("duration"), plan.get("bridges")
    if not finite(duration) or not 0 < duration <= 25 or not isinstance(bridges, list) or len(bridges) > 4:
        raise ValueError("Chronologie invalide.")
    parts = []
    previous_end = 0
    for bridge in bridges:
        if not isinstance(bridge, dict):
            raise ValueError("Pont invalide.")
        t, w, g = (bridge.get(k) for k in ("time", "width", track+"_floor"))
        if not all(finite(x) for x in (t,w,g)) or not (0 < w <= 0.35 and 0.8 <= g <= 1 and previous_end <= t-w and t+w <= duration):
            raise ValueError("Pont hors limites.")
        previous_end = t+w
        if g < 1:
            parts.append(f"if(between(t,{t-w:.9f},{t+w:.9f}),{g:.6f}+{1-g:.6f}*(1-cos(PI*(t-{t:.9f})/{w:.9f}))/2,1)")
    return "*".join(f"({p})" for p in parts) or "1"
