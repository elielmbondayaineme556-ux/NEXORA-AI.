"""NEXORA AUDIO MASTER ENGINE V9.7.

Builds a deterministic, bounded master-mix plan for ambience, procedural effects,
and optional narration. It prepares FFmpeg volume expressions; it does not promise
a measured broadcast loudness target.
"""
from __future__ import annotations

import math

MAX_DURATION_SECONDS = 25.0
MAX_SCENES = 5
AMBIENT_DUCK_FACTOR = 0.42
EFFECTS_DUCK_FACTOR = 0.72
MASTER_LIMIT = 0.95


def _number(value, name):
    if (not isinstance(value, (int, float)) or isinstance(value, bool)
            or not math.isfinite(value)):
        raise ValueError(f"{name} doit être un nombre fini.")
    return float(value)


def create_audio_master_plan(sound_design_plan, sound_effects_plan, narration_segments=None):
    if not isinstance(sound_design_plan, dict) or sound_design_plan.get("module") != "NEXORA SOUND DESIGN ENGINE":
        raise ValueError("Plan d'ambiance sonore invalide.")
    if not isinstance(sound_effects_plan, dict) or sound_effects_plan.get("module") != "NEXORA SOUND EFFECTS ENGINE":
        raise ValueError("Plan d'effets sonores invalide.")
    duration = _number(sound_design_plan.get("total_duration_seconds"), "Durée")
    effects_duration = _number(sound_effects_plan.get("duration_seconds"), "Durée des effets")
    if not 0 < duration <= MAX_DURATION_SECONDS or abs(duration - effects_duration) > 0.01:
        raise ValueError("Les durées des pistes audio ne correspondent pas.")
    tracks = sound_design_plan.get("tracks")
    if not isinstance(tracks, list) or not 1 <= len(tracks) <= MAX_SCENES:
        raise ValueError("Les pistes d'ambiance sont invalides.")
    cursor = 0.0
    for track in tracks:
        if not isinstance(track, dict):
            raise ValueError("Piste d'ambiance invalide.")
        start = _number(track.get("start_seconds"), "Début de piste")
        end = _number(track.get("end_seconds"), "Fin de piste")
        gain = _number(track.get("ambient_gain"), "Gain d'ambiance")
        if abs(start - cursor) > 0.001 or end <= start or end > duration + 0.001 or not 0 <= gain <= 0.25:
            raise ValueError("Bornes ou gain d'ambiance hors limites.")
        cursor = end
    if abs(cursor - duration) > 0.001:
        raise ValueError("La durée des pistes d'ambiance est incohérente.")
    if not isinstance(sound_effects_plan.get("events"), list) or len(sound_effects_plan["events"]) > 15:
        raise ValueError("Événements d'effets sonores invalides.")
    intervals = []
    if narration_segments is not None:
        if not isinstance(narration_segments, list) or len(narration_segments) > MAX_SCENES:
            raise ValueError("Les segments de narration sont invalides.")
        for segment in narration_segments:
            if not isinstance(segment, dict):
                raise ValueError("Segment de narration invalide.")
            start = _number(segment.get("start_seconds"), "Début de narration")
            end = _number(segment.get("end_seconds"), "Fin de narration")
            if start < 0 or end <= start or end > duration + 0.001:
                raise ValueError("Intervalle de narration hors chronologie.")
            intervals.append({"start_seconds": round(start, 3), "end_seconds": round(end, 3)})
    intervals.sort(key=lambda item: item["start_seconds"])
    for previous, current in zip(intervals, intervals[1:]):
        if current["start_seconds"] < previous["end_seconds"] - 0.001:
            raise ValueError("Les segments de narration ne doivent pas se chevaucher.")
    ambient = f"{tracks[-1]['ambient_gain']:.3f}"
    for track in reversed(tracks[:-1]):
        ambient = (f"if(between(t,{track['start_seconds']:.3f},"
                   f"{track['end_seconds']:.3f}),{track['ambient_gain']:.3f},{ambient})")
    effects = "0.720"
    for interval in reversed(intervals):
        start, end = interval["start_seconds"], interval["end_seconds"]
        ambient = f"if(between(t,{start:.3f},{end:.3f}),({ambient})*{AMBIENT_DUCK_FACTOR:.3f},{ambient})"
        effects = f"if(between(t,{start:.3f},{end:.3f}),{EFFECTS_DUCK_FACTOR:.3f},{effects})"
    return {
        "module": "NEXORA AUDIO MASTER ENGINE",
        "version": "9.7",
        "duration_seconds": round(duration, 3),
        "art_mode": sound_design_plan.get("art_mode", "cinema_realiste"),
        "narration_intervals": intervals,
        "ambient_volume_expression": ambient,
        "effects_volume_expression": effects,
        "ambient_duck_factor": AMBIENT_DUCK_FACTOR,
        "effects_duck_factor": EFFECTS_DUCK_FACTOR,
        "master_limiter": {"enabled": True, "limit": MASTER_LIMIT},
        "voice_gain": 1.0,
        "status": "audio_master_plan_ready",
        "note": "Mixage déterministe avec réserve de niveau ; aucune mesure de loudness normalisée.",
    }


def validate_audio_master_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA AUDIO MASTER ENGINE":
        raise ValueError("Plan de mixage maître invalide.")
    if plan.get("version") != "9.7" or plan.get("status") != "audio_master_plan_ready":
        raise ValueError("Version ou état du mixage maître invalide.")
    duration = _number(plan.get("duration_seconds"), "Durée")
    if not 0 < duration <= MAX_DURATION_SECONDS:
        raise ValueError("Durée du mixage hors limites.")
    if plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique invalide.")
    if plan.get("ambient_duck_factor") != AMBIENT_DUCK_FACTOR or plan.get("effects_duck_factor") != EFFECTS_DUCK_FACTOR:
        raise ValueError("Atténuation de narration invalide.")
    limiter = plan.get("master_limiter")
    if not isinstance(limiter, dict) or limiter.get("enabled") is not True or limiter.get("limit") != MASTER_LIMIT:
        raise ValueError("Limiteur maître invalide.")
    if plan.get("voice_gain") != 1.0:
        raise ValueError("Gain vocal invalide.")
    intervals = plan.get("narration_intervals")
    if not isinstance(intervals, list) or len(intervals) > MAX_SCENES:
        raise ValueError("Intervalles de narration invalides.")
    previous_end = 0.0
    for interval in intervals:
        if not isinstance(interval, dict):
            raise ValueError("Intervalle de narration invalide.")
        start = _number(interval.get("start_seconds"), "Début de narration")
        end = _number(interval.get("end_seconds"), "Fin de narration")
        if start < previous_end - 0.001 or start < 0 or end <= start or end > duration + 0.001:
            raise ValueError("Intervalle de narration incohérent.")
        previous_end = end
    if not isinstance(plan.get("ambient_volume_expression"), str) or not isinstance(plan.get("effects_volume_expression"), str):
        raise ValueError("Expressions de mixage absentes.")
    return True
