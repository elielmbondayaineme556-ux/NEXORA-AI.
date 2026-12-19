"""V11.0: scene-level cinematic audio cue sheet (procedural planning)."""
import math
from nexora_cinematic_audio_experience import validate_cinematic_audio_experience_plan


def create_cinematic_audio_engine_plan(experience):
    validate_cinematic_audio_experience_plan(experience)
    cues = []
    for scene in experience["scene_schedule"]:
        start, end = scene["start_seconds"], scene["end_seconds"]
        fade = round(min(0.25, (end - start) / 3), 6)
        cues.append({
            "scene": scene["scene"], "start_seconds": start, "end_seconds": end,
            "mood": scene["mood"], "music_cue": scene["music_cue"],
            "ambience_profile": scene["ambience_profile"],
            "transition": scene["transition"], "fade_seconds": fade,
            "effects_count": len(scene["sound_effects"]),
            "narration_count": len(scene["narration_segments"]),
        })
    plan = {"module": "NEXORA CINEMATIC AUDIO ENGINE", "version": "11.0",
            "art_mode": experience["art_mode"],
            "duration_seconds": experience["duration_seconds"], "cues": cues,
            "note": "Feuille de conduite procédurale ; les fondus proposés ne sont pas appliqués au mix."}
    validate_cinematic_audio_engine_plan(plan)
    return plan


def validate_cinematic_audio_engine_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA CINEMATIC AUDIO ENGINE" or plan.get("version") != "11.0":
        raise ValueError("Plan audio V11.0 invalide.")
    def number(x):
        return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
    duration = plan.get("duration_seconds")
    cues = plan.get("cues")
    if not number(duration) or not 0 < duration <= 25 or not isinstance(cues, list) or not 1 <= len(cues) <= 5:
        raise ValueError("Durée ou scènes invalides.")
    if plan.get("art_mode") not in ("cinema_realiste", "manga_animation"):
        raise ValueError("Mode artistique invalide.")
    cursor = 0
    for index, cue in enumerate(cues, 1):
        if not isinstance(cue, dict) or cue.get("scene") != index:
            raise ValueError("Ordre des scènes invalide.")
        start, end, fade = (cue.get(k) for k in ("start_seconds", "end_seconds", "fade_seconds"))
        if not all(number(v) for v in (start, end, fade)) or abs(start-cursor) > 0.001 or end <= start or end > duration + 0.001 or not 0 <= fade <= min(0.25, (end-start)/2):
            raise ValueError("Chronologie ou fondu invalide.")
        for key in ("effects_count", "narration_count"):
            if type(cue.get(key)) is not int or cue[key] < 0:
                raise ValueError("Nombre de pistes invalide.")
        cursor = end
    if abs(cursor-duration) > 0.001:
        raise ValueError("Durée incohérente.")
    return True
