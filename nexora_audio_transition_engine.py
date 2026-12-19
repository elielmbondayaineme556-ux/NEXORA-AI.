"""V11.1: bounded scene-edge gain envelope for ambience and music."""
from nexora_cinematic_audio_engine import validate_cinematic_audio_engine_plan


def create_audio_transition_plan(engine):
    validate_cinematic_audio_engine_plan(engine)
    cues = []
    for cue in engine["cues"]:
        a, b = cue["start_seconds"], cue["end_seconds"]
        fade = min(cue["fade_seconds"], (b-a)/3)
        cues.append({"scene": cue["scene"], "start": a, "end": b, "fade": fade})
    return {"module": "NEXORA AUDIO TRANSITION ENGINE", "version": "11.1",
            "duration": engine["duration_seconds"], "cues": cues}


def build_audio_transition_expression(plan):
    import math
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA AUDIO TRANSITION ENGINE" or plan.get("version") != "11.1":
        raise ValueError("Plan de transition invalide.")
    def finite(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    duration, cues = plan.get("duration"), plan.get("cues")
    if not finite(duration) or not 0 < duration <= 25 or not isinstance(cues, list) or not 1 <= len(cues) <= 5:
        raise ValueError("Chronologie invalide.")
    cursor = 0
    parts = []
    for i, cue in enumerate(cues, 1):
        if not isinstance(cue, dict) or cue.get("scene") != i:
            raise ValueError("Ordre invalide.")
        a,b,f = (cue.get(k) for k in ("start","end","fade"))
        if not all(finite(v) for v in (a,b,f)) or abs(a-cursor)>0.001 or b<=a or b>duration+0.001 or not 0<=f<=min(0.25,(b-a)/2):
            raise ValueError("Fondu invalide.")
        # Linear dips at internal boundaries; narration and effects stay untouched.
        if f > 0:
            if i > 1:
                parts.append(f"if(between(t,{a:.6f},{a+f:.6f}),0.65+0.35*(t-{a:.6f})/{f:.6f},1)")
            if i < len(cues):
                parts.append(f"if(between(t,{b-f:.6f},{b:.6f}),1-0.35*(t-{b-f:.6f})/{f:.6f},1)")
        cursor = b
    if abs(cursor-duration)>0.001:
        raise ValueError("Durée incohérente.")
    return "*".join(f"({p})" for p in parts) or "1"
