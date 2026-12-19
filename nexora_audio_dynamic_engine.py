"""V11.4: bounded, scene-aware procedural music dynamics."""
import math
from nexora_cinematic_audio_engine import validate_cinematic_audio_engine_plan


def create_audio_dynamic_plan(engine, timeline):
    validate_cinematic_audio_engine_plan(engine)
    if not isinstance(timeline, list) or len(timeline) != len(engine["cues"]):
        raise ValueError("Chronologie dynamique invalide.")
    cues = []
    for cue, scene in zip(engine["cues"], timeline):
        if not isinstance(scene, dict):
            raise ValueError("Scène invalide.")
        text = " ".join(str(scene.get(k, "")) for k in
                        ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
        intense = any(w in text for w in ("combat", "action", "course", "poursuite", "fight", "rush"))
        calm = any(w in text for w in ("calme", "paisible", "silence", "repos", "calm", "quiet"))
        level = 0.12 if intense and not calm else 0.035 if calm and not intense else 0.075
        cues.append({"scene": cue["scene"], "start": cue["start_seconds"],
                     "end": cue["end_seconds"], "depth": level})
    plan = {"module": "NEXORA AUDIO DYNAMIC ENGINE", "version": "11.4",
            "duration": engine["duration_seconds"], "cues": cues}
    validate_audio_dynamic_plan(plan)
    return plan


def validate_audio_dynamic_plan(plan):
    def finite(x):
        return type(x) in (int, float) and math.isfinite(x)
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA AUDIO DYNAMIC ENGINE" or plan.get("version") != "11.4":
        raise ValueError("Plan dynamique invalide.")
    duration, cues = plan.get("duration"), plan.get("cues")
    if not finite(duration) or not 0 < duration <= 25 or not isinstance(cues, list) or not 1 <= len(cues) <= 5:
        raise ValueError("Durée invalide.")
    cursor = 0
    for i, cue in enumerate(cues, 1):
        if not isinstance(cue, dict) or cue.get("scene") != i:
            raise ValueError("Ordre invalide.")
        a, b, d = (cue.get(k) for k in ("start", "end", "depth"))
        if not all(finite(x) for x in (a, b, d)) or abs(a-cursor) > 0.001 or b <= a or b > duration + 0.001 or not 0 <= d <= 0.12:
            raise ValueError("Paramètres dynamiques invalides.")
        cursor = b
    if abs(cursor-duration) > 0.001:
        raise ValueError("Durée incohérente.")
    return True


def build_audio_dynamic_expression(plan):
    validate_audio_dynamic_plan(plan)
    # A smooth dip and recovery within each scene, unity at its edges.
    terms = []
    for cue in plan["cues"]:
        a, b, d = cue["start"], cue["end"], cue["depth"]
        terms.append(f"if(between(t,{a:.6f},{b:.6f}),"
                     f"1-{d:.6f}*sin(PI*(t-{a:.6f})/{b-a:.6f})^2,1)")
    return "*".join(f"({term})" for term in terms)
