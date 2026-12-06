"""NEXORA CINEMATIC AUDIO EXPERIENCE V10.0: unified scene-aware audio orchestration."""
from __future__ import annotations
import math

MAX_SCENES = 5
MAX_DURATION_SECONDS = 25.0
ART_MODES = {"cinema_realiste", "manga_animation"}


def _number(value, name):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
        raise ValueError(f"{name} doit être un nombre fini.")
    return float(value)


def create_cinematic_audio_experience_plan(
    timeline, sound_design_plan, sound_effects_plan, music_plan,
    music_direction_plan, audio_master_plan, audio_sync_plan,
):
    from nexora_sound_design_engine import validate_sound_design_plan
    from nexora_sound_effects_engine import validate_sound_effects_plan
    from nexora_music_generation_engine import validate_music_plan
    from nexora_cinematic_music_director import validate_cinematic_music_direction_plan
    from nexora_audio_master_engine import validate_audio_master_plan
    from nexora_audio_timeline_sync_engine import validate_audio_timeline_sync_plan

    if not isinstance(timeline, list) or not 1 <= len(timeline) <= MAX_SCENES:
        raise ValueError("L'expérience audio exige une à cinq scènes.")
    checks = (
        (sound_design_plan, "NEXORA SOUND DESIGN ENGINE", validate_sound_design_plan),
        (sound_effects_plan, "NEXORA SOUND EFFECTS ENGINE", validate_sound_effects_plan),
        (music_plan, "NEXORA MUSIC GENERATION ENGINE", validate_music_plan),
        (music_direction_plan, "NEXORA CINEMATIC MUSIC DIRECTOR", validate_cinematic_music_direction_plan),
        (audio_master_plan, "NEXORA AUDIO MASTER ENGINE", validate_audio_master_plan),
        (audio_sync_plan, "NEXORA AUDIO & TIMELINE SYNC ENGINE", validate_audio_timeline_sync_plan),
    )
    for plan, module, validator in checks:
        if not isinstance(plan, dict) or plan.get("module") != module:
            raise ValueError(f"Plan requis absent : {module}.")
        validator(plan)

    art_mode = sound_design_plan.get("art_mode")
    if art_mode not in ART_MODES:
        raise ValueError("Mode artistique audio invalide.")
    if any(p.get("art_mode") != art_mode for p in
           (sound_effects_plan, music_plan, music_direction_plan, audio_master_plan)):
        raise ValueError("Les modes artistiques des pistes audio diffèrent.")

    duration = _number(timeline[-1].get("end_seconds"), "Durée totale")
    if not 0 < duration <= MAX_DURATION_SECONDS:
        raise ValueError("Durée audio hors limites.")
    duration_fields = (
        (sound_design_plan, "total_duration_seconds"),
        (sound_effects_plan, "duration_seconds"),
        (music_direction_plan, "duration_seconds"),
        (audio_master_plan, "duration_seconds"),
        (audio_sync_plan, "total_duration_seconds"),
    )
    for plan, key in duration_fields:
        if abs(_number(plan.get(key), key) - duration) > 0.001:
            raise ValueError(f"La piste {key} n'est pas alignée.")

    ambience = sound_design_plan["tracks"]
    scores = music_direction_plan["scenes"]
    if len(ambience) != len(timeline) or len(scores) != len(timeline):
        raise ValueError("Le nombre de scènes audio ne correspond pas au storyboard.")
    effects = sound_effects_plan["events"]
    narration = audio_sync_plan["narration_segments"]
    schedule = []
    cursor = 0.0
    for index, (scene, bed, score) in enumerate(zip(timeline, ambience, scores), 1):
        start = _number(scene.get("start_seconds"), "Début")
        end = _number(scene.get("end_seconds"), "Fin")
        if abs(start - cursor) > 0.001 or end <= start:
            raise ValueError("Chronologie du storyboard discontinue.")
        if (abs(_number(bed.get("start_seconds"), "Début ambiance") - start) > 0.001
                or abs(_number(bed.get("end_seconds"), "Fin ambiance") - end) > 0.001
                or score.get("scene") != index
                or abs(_number(score.get("start_seconds"), "Début musique") - start) > 0.001
                or abs(_number(score.get("end_seconds"), "Fin musique") - end) > 0.001):
            raise ValueError("Une piste audio ne correspond pas à sa scène.")
        schedule.append({
            "scene": index, "start_seconds": round(start, 3),
            "end_seconds": round(end, 3), "mood": bed["mood"],
            "ambience_profile": bed["ambience_profile"],
            "music_cue": score["cue"], "music_base_gain": score["base_gain"],
            "music_peak_gain": score["peak_gain"],
            "sound_effects": [
                {"cue": e["cue"], "kind": e["kind"],
                 "start_seconds": e["start_seconds"],
                 "duration_seconds": e["duration_seconds"]}
                for e in effects if e.get("scene") == index
            ],
            "narration_segments": [
                {"start_seconds": v["start_seconds"], "end_seconds": v["end_seconds"]}
                for v in narration if v["start_seconds"] < end and v["end_seconds"] > start
            ],
            "transition": bed["transition"],
        })
        cursor = end

    return {
        "module": "NEXORA CINEMATIC AUDIO EXPERIENCE", "version": "10.0",
        "status": "cinematic_audio_experience_ready", "art_mode": art_mode,
        "duration_seconds": round(duration, 3), "scene_count": len(schedule),
        "scene_schedule": schedule,
        "layers": ["ambience", "sound_effects", "music", "optional_narration"],
        "mix": {
            "ambient_volume_expression": audio_master_plan["ambient_volume_expression"],
            "effects_volume_expression": audio_master_plan["effects_volume_expression"],
            "music_volume_expression": music_direction_plan["music_volume_expression"],
            "master_limiter": dict(audio_master_plan["master_limiter"]),
            "voice_gain": audio_master_plan["voice_gain"],
        },
        "narration_sync": {"fps": audio_sync_plan["fps"],
                           "segment_count": len(narration), "phoneme_level": False},
        "method": "deterministic_scene_aware_audio_orchestration",
        "note": "Coordination procédurale des pistes existantes ; pas de mastering mesuré ni de sons enregistrés réalistes.",
    }


def validate_cinematic_audio_experience_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA CINEMATIC AUDIO EXPERIENCE":
        raise ValueError("Plan d'expérience audio invalide.")
    if plan.get("version") != "10.0" or plan.get("status") != "cinematic_audio_experience_ready":
        raise ValueError("Version ou état invalide.")
    if plan.get("art_mode") not in ART_MODES:
        raise ValueError("Mode artistique invalide.")
    duration = _number(plan.get("duration_seconds"), "Durée")
    scenes = plan.get("scene_schedule")
    if not 0 < duration <= MAX_DURATION_SECONDS or not isinstance(scenes, list) or not 1 <= len(scenes) <= MAX_SCENES:
        raise ValueError("Chronologie invalide.")
    if plan.get("scene_count") != len(scenes):
        raise ValueError("Nombre de scènes incohérent.")
    cursor = 0.0
    for index, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict) or scene.get("scene") != index:
            raise ValueError("Ordre des scènes invalide.")
        start = _number(scene.get("start_seconds"), "Début")
        end = _number(scene.get("end_seconds"), "Fin")
        base = _number(scene.get("music_base_gain"), "Gain de base")
        peak = _number(scene.get("music_peak_gain"), "Gain de crête")
        if abs(start - cursor) > 0.001 or end <= start or end > duration + 0.001:
            raise ValueError("Chronologie discontinue.")
        if not 0 <= base <= 0.25 or not base <= peak <= 0.30:
            raise ValueError("Gain musical hors limites.")
        if not isinstance(scene.get("sound_effects"), list) or not isinstance(scene.get("narration_segments"), list):
            raise ValueError("Événements audio invalides.")
        cursor = end
    if abs(cursor - duration) > 0.001:
        raise ValueError("Durée des scènes incohérente.")
    if plan.get("layers") != ["ambience", "sound_effects", "music", "optional_narration"]:
        raise ValueError("Couches audio invalides.")
    mix = plan.get("mix")
    if not isinstance(mix, dict):
        raise ValueError("Mixage absent.")
    for key in ("ambient_volume_expression", "effects_volume_expression", "music_volume_expression"):
        if not isinstance(mix.get(key), str) or not mix[key] or len(mix[key]) > 12000:
            raise ValueError("Expression de mixage invalide.")
    limiter = mix.get("master_limiter")
    if not isinstance(limiter, dict) or limiter.get("enabled") is not True or limiter.get("limit") != 0.95:
        raise ValueError("Limiteur maître invalide.")
    if mix.get("voice_gain") != 1.0:
        raise ValueError("Gain vocal invalide.")
    sync = plan.get("narration_sync")
    if (not isinstance(sync, dict) or sync.get("phoneme_level") is not False
            or isinstance(sync.get("fps"), bool) or not isinstance(sync.get("fps"), int)
            or not 1 <= sync["fps"] <= 60
            or isinstance(sync.get("segment_count"), bool)
            or not isinstance(sync.get("segment_count"), int)
            or not 0 <= sync["segment_count"] <= MAX_SCENES):
        raise ValueError("Synchronisation de narration invalide.")
    return True
