"""NEXORA CINEMATIC MUSIC DIRECTOR V9.9.

Directs the existing procedural score over a bounded scene timeline.
This is deterministic storyboard-based automation, not learned composition.
"""
from __future__ import annotations

import math

MAX_SCENES = 5
MAX_DURATION_SECONDS = 25.0
NARRATION_DUCK_GAIN = 0.08
MOOD_PEAKS = {
    "wonder": 0.27,
    "tension": 0.25,
    "joy": 0.26,
    "action": 0.30,
    "calm": 0.18,
    "balanced": 0.22,
}
CUES = {
    "opening": ("début", "commence", "arrive", "ouverture", "opening", "intro"),
    "reveal": ("découvr", "decouvr", "révèle", "revele", "apparition", "reveal"),
    "tension": ("mystère", "mystere", "secret", "suspense", "inqui", "menace"),
    "action": ("combat", "course", "poursuite", "action", "affront", "mouvement"),
    "quiet": ("calme", "silence", "repos", "paisible", "émotion", "emotion", "souvenir"),
    "ending": ("fin", "termine", "conclusion", "adieu", "final", "ending"),
}


def _finite(value, label):
    if (not isinstance(value, (int, float)) or isinstance(value, bool)
            or not math.isfinite(value)):
        raise ValueError(f"{label} doit être un nombre fini.")
    return float(value)


def _cue_for_scene(scene, mood):
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "description", "visual_direction", "visual_prompt", "mood")).lower()
    for cue, words in CUES.items():
        if any(word in text for word in words):
            return cue
    return mood if mood in MOOD_PEAKS else "balanced"


def _gains(cue, mood):
    peak = MOOD_PEAKS.get(mood, 0.22)
    if cue == "action":
        peak = max(peak, 0.30)
    elif cue == "reveal":
        peak = max(peak, 0.27)
    elif cue == "tension":
        peak = max(peak, 0.25)
    elif cue == "quiet":
        peak = min(peak, 0.18)
    elif cue == "ending":
        peak = min(peak, 0.20)
    elif cue == "opening":
        peak = min(peak, 0.22)
    return 0.10, round(max(0.16, min(0.30, peak)), 3)


def create_cinematic_music_direction_plan(timeline, music_plan, narration_segments=None):
    if not isinstance(timeline, list) or not 1 <= len(timeline) <= MAX_SCENES:
        raise ValueError("La direction musicale exige une à cinq scènes.")
    if not isinstance(music_plan, dict) or music_plan.get("module") != "NEXORA MUSIC GENERATION ENGINE":
        raise ValueError("Le plan musical V9.8 est requis.")
    if music_plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique du plan musical invalide.")
    sections = music_plan.get("sections")
    if not isinstance(sections, list) or len(sections) != len(timeline):
        raise ValueError("Les sections musicales ne correspondent pas aux scènes.")
    plans = []
    cursor = 0.0
    for index, (scene, section) in enumerate(zip(timeline, sections), start=1):
        if not isinstance(scene, dict) or not isinstance(section, dict):
            raise ValueError("Scène ou section musicale invalide.")
        start = _finite(scene.get("start_seconds"), "Début de scène")
        end = _finite(scene.get("end_seconds"), "Fin de scène")
        if (abs(start - cursor) > 0.001 or end <= start or end > MAX_DURATION_SECONDS
                or abs(_finite(section.get("start_seconds"), "Début musical") - start) > 0.001
                or abs(_finite(section.get("end_seconds"), "Fin musicale") - end) > 0.001):
            raise ValueError("La chronologie musicale doit être continue et alignée.")
        mood = section.get("mood", "balanced")
        cue = _cue_for_scene(scene, mood)
        base, peak = _gains(cue, mood)
        duration = end - start
        build = round(min(1.0, max(0.18, duration * 0.28)), 3)
        release = round(min(0.9, max(0.16, duration * 0.22)), 3)
        plans.append({
            "scene": index, "start_seconds": round(start, 3),
            "end_seconds": round(end, 3), "cue": cue, "mood": mood,
            "base_gain": base, "peak_gain": peak,
            "build_seconds": build, "release_seconds": release,
            "peak_progress": 0.62, "motif_continuity": "shared_score_timing",
        })
        cursor = end

    intervals = []
    if narration_segments is not None:
        if not isinstance(narration_segments, list) or len(narration_segments) > MAX_SCENES:
            raise ValueError("Segments de narration invalides.")
        for segment in narration_segments:
            if not isinstance(segment, dict):
                raise ValueError("Segment de narration invalide.")
            start = _finite(segment.get("start_seconds"), "Début de narration")
            end = _finite(segment.get("end_seconds"), "Fin de narration")
            if start < 0 or end <= start or end > cursor + 0.001:
                raise ValueError("Intervalle de narration hors chronologie.")
            intervals.append({"start_seconds": round(start, 3), "end_seconds": round(end, 3)})
        intervals.sort(key=lambda item: item["start_seconds"])
        for previous, current in zip(intervals, intervals[1:]):
            if current["start_seconds"] < previous["end_seconds"] - 0.001:
                raise ValueError("Les segments de narration ne doivent pas se chevaucher.")

    expression = "0.100"
    for item in reversed(plans):
        start, end = item["start_seconds"], item["end_seconds"]
        build, release = item["build_seconds"], item["release_seconds"]
        envelope = (
            f"max(0,min(1,min((t-{start:.3f})/{build:.3f},"
            f"({end:.3f}-t)/{release:.3f})))"
        )
        gain = (f"({item['base_gain']:.3f}+"
                f"({item['peak_gain'] - item['base_gain']:.3f})*{envelope})")
        expression = f"if(between(t,{start:.3f},{end:.3f}),{gain},{expression})"
    for interval in reversed(intervals):
        start, end = interval["start_seconds"], interval["end_seconds"]
        expression = (
            f"if(between(t,{start:.3f},{end:.3f}),"
            f"{NARRATION_DUCK_GAIN:.3f},{expression})"
        )

    return {
        "module": "NEXORA CINEMATIC MUSIC DIRECTOR",
        "version": "9.9",
        "art_mode": music_plan["art_mode"],
        "duration_seconds": round(cursor, 3),
        "scenes": plans,
        "narration_intervals": intervals,
        "narration_duck_gain": NARRATION_DUCK_GAIN,
        "music_volume_expression": expression,
        "status": "cinematic_music_direction_ready",
        "method": "deterministic_storyboard_cues",
        "note": "Direction musicale procédurale ; le motif V9.8 est conservé et son intensité est automatisée.",
    }


def validate_cinematic_music_direction_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA CINEMATIC MUSIC DIRECTOR":
        raise ValueError("Plan de direction musicale invalide.")
    if plan.get("version") != "9.9" or plan.get("status") != "cinematic_music_direction_ready":
        raise ValueError("Version ou état du directeur musical invalide.")
    if plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique invalide.")
    scenes = plan.get("scenes")
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= MAX_SCENES:
        raise ValueError("Plans de scène invalides.")
    cursor = 0.0
    for index, item in enumerate(scenes, start=1):
        if not isinstance(item, dict) or item.get("scene") != index:
            raise ValueError("Ordre des scènes invalide.")
        start = _finite(item.get("start_seconds"), "Début")
        end = _finite(item.get("end_seconds"), "Fin")
        base = _finite(item.get("base_gain"), "Gain de base")
        peak = _finite(item.get("peak_gain"), "Gain de crête")
        build = _finite(item.get("build_seconds"), "Montée")
        release = _finite(item.get("release_seconds"), "Relâchement")
        if (abs(start - cursor) > 0.001 or end <= start or end > MAX_DURATION_SECONDS
                or not 0.08 <= base <= 0.16 or not base <= peak <= 0.30
                or build <= 0 or release <= 0 or build > end - start or release > end - start
                or item.get("cue") not in set(CUES) | set(MOOD_PEAKS)):
            raise ValueError("Bornes de direction musicale hors limites.")
        cursor = end
    if abs(_finite(plan.get("duration_seconds"), "Durée") - cursor) > 0.001:
        raise ValueError("Durée du plan musical incohérente.")
    intervals = plan.get("narration_intervals")
    if not isinstance(intervals, list) or len(intervals) > MAX_SCENES:
        raise ValueError("Intervalles de narration invalides.")
    previous_end = 0.0
    for interval in intervals:
        if not isinstance(interval, dict):
            raise ValueError("Intervalle de narration invalide.")
        start = _finite(interval.get("start_seconds"), "Début de narration")
        end = _finite(interval.get("end_seconds"), "Fin de narration")
        if start < previous_end - 0.001 or start < 0 or end <= start or end > cursor + 0.001:
            raise ValueError("Intervalle de narration incohérent.")
        previous_end = end
    if plan.get("narration_duck_gain") != NARRATION_DUCK_GAIN:
        raise ValueError("Atténuation de narration invalide.")
    expression = plan.get("music_volume_expression")
    if not isinstance(expression, str) or not expression or len(expression) > 12000:
        raise ValueError("Expression de volume musical absente ou trop longue.")
    return True
