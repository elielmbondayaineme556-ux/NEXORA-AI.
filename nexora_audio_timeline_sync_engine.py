"""NEXORA AUDIO & TIMELINE SYNC ENGINE V9.4.

Aligns narration intervals and scene-performance timing to one global video clock.
Audio energy remains an optional signal envelope, not speech recognition.
"""
from __future__ import annotations

import math

MAX_SCENES = 5
MAX_TOTAL_SECONDS = 25.0


def create_audio_timeline_sync_plan(timeline, narration_segments=None, fps=12):
    if not isinstance(timeline, list) or not timeline or len(timeline) > MAX_SCENES:
        raise ValueError("La synchronisation exige entre 1 et 5 scènes.")
    if not isinstance(fps, int) or isinstance(fps, bool) or not 1 <= fps <= 60:
        raise ValueError("La fréquence d'images doit être comprise entre 1 et 60 FPS.")

    scene_tracks = []
    cursor = 0.0
    scene_by_number = {}
    for index, scene in enumerate(timeline, start=1):
        if not isinstance(scene, dict):
            raise TypeError("Chaque scène doit être un objet.")
        start = scene.get("start_seconds")
        end = scene.get("end_seconds")
        if (not isinstance(start, (int, float)) or isinstance(start, bool)
                or not isinstance(end, (int, float)) or isinstance(end, bool)
                or not math.isfinite(start) or not math.isfinite(end)
                or start != cursor or end <= start or end > MAX_TOTAL_SECONDS):
            raise ValueError("Les bornes temporelles des scènes sont invalides.")
        duration = end - start
        scene_number = scene.get("scene", index)
        if isinstance(scene_number, bool) or not isinstance(scene_number, int) or scene_number in scene_by_number:
            raise ValueError("L'identifiant de scène est invalide ou dupliqué.")
        scene_by_number[scene_number] = (start, end, index)
        scene_tracks.append({
            "scene": scene_number,
            "start_seconds": round(float(start), 3),
            "end_seconds": round(float(end), 3),
            "start_frame": int(round(start * fps)),
            "end_frame": int(round(end * fps)),
            "duration_seconds": round(float(duration), 3),
            "performance_cues": {
                "anticipation_seconds": round(start + duration * 0.2, 3),
                "main_action_seconds": round(start + duration * 0.5, 3),
                "settle_seconds": round(start + duration * 0.8, 3),
            },
        })
        cursor = end
    if cursor > MAX_TOTAL_SECONDS:
        raise ValueError("La durée synchronisée dépasse 25 secondes.")

    if narration_segments is None:
        narration_segments = []
    if not isinstance(narration_segments, list) or len(narration_segments) > MAX_SCENES:
        raise ValueError("La piste de narration doit contenir au maximum cinq segments.")

    normalized = []
    for index, segment in enumerate(narration_segments, start=1):
        if not isinstance(segment, dict):
            raise TypeError("Chaque segment vocal doit être un objet.")
        start = segment.get("start_seconds")
        end = segment.get("end_seconds")
        text = segment.get("text")
        scene_number = segment.get("scene", index)
        if (not isinstance(start, (int, float)) or isinstance(start, bool)
                or not isinstance(end, (int, float)) or isinstance(end, bool)
                or not math.isfinite(start) or not math.isfinite(end)
                or start < 0 or end <= start or end > cursor
                or not isinstance(text, str) or not text.strip()):
            raise ValueError("Un segment vocal possède des bornes ou un texte invalide.")
        if scene_number is None:
            scene_start, scene_end = 0.0, cursor
            scene_progress_start, scene_progress_end = start / cursor, end / cursor
        else:
            if isinstance(scene_number, bool) or not isinstance(scene_number, int) or scene_number not in scene_by_number:
                raise ValueError("Le segment vocal référence une scène inconnue.")
            scene_start, scene_end, _ = scene_by_number[scene_number]
            if start < scene_start or end > scene_end:
                raise ValueError("Le segment vocal doit rester dans les limites de sa scène.")
            scene_progress_start = (start - scene_start) / (scene_end - scene_start)
            scene_progress_end = (end - scene_start) / (scene_end - scene_start)
        normalized.append({
            **segment,
            "scene": scene_number,
            "start_seconds": round(float(start), 3),
            "end_seconds": round(float(end), 3),
            "duration_seconds": round(float(end - start), 3),
            "start_frame": int(round(start * fps)),
            "end_frame": int(math.ceil(end * fps)),
            "scene_progress_start": round(scene_progress_start, 4),
            "scene_progress_end": round(scene_progress_end, 4),
        })

    normalized.sort(key=lambda item: (item["start_seconds"], item["scene"]))
    for previous, current in zip(normalized, normalized[1:]):
        if current["start_seconds"] < previous["end_seconds"]:
            raise ValueError("Les segments vocaux ne doivent pas se chevaucher.")

    return {
        "module": "NEXORA AUDIO & TIMELINE SYNC ENGINE",
        "version": "9.4",
        "fps": fps,
        "total_duration_seconds": round(cursor, 3),
        "scene_tracks": scene_tracks,
        "narration_segments": normalized,
        "sync_mode": "global_timeline_audio_and_performance_cues",
        "phoneme_level": False,
        "status": "synchronized_plan_ready",
    }


def validate_audio_timeline_sync_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA AUDIO & TIMELINE SYNC ENGINE":
        raise ValueError("Le plan de synchronisation audio est invalide.")
    if plan.get("version") != "9.4" or plan.get("status") != "synchronized_plan_ready":
        raise ValueError("Version ou état du plan audio invalide.")
    fps = plan.get("fps")
    if isinstance(fps, bool) or not isinstance(fps, int) or not 1 <= fps <= 60:
        raise ValueError("La fréquence du plan audio est invalide.")
    tracks = plan.get("scene_tracks")
    segments = plan.get("narration_segments")
    if not isinstance(tracks, list) or not 1 <= len(tracks) <= MAX_SCENES:
        raise ValueError("Les pistes de scènes sont invalides.")
    if not isinstance(segments, list) or len(segments) > MAX_SCENES:
        raise ValueError("Les segments de narration sont invalides.")
    cursor = 0.0
    for track in tracks:
        if not isinstance(track, dict) or track.get("start_seconds") != round(cursor, 3):
            raise ValueError("Les pistes de scènes ne sont pas continues.")
        end = track.get("end_seconds")
        if not isinstance(end, (int, float)) or isinstance(end, bool) or end <= cursor:
            raise ValueError("Une piste de scène possède une durée invalide.")
        cursor = end
    if round(cursor, 3) != plan.get("total_duration_seconds"):
        raise ValueError("La durée totale audio/vidéo est incohérente.")
    previous_end = -1.0
    for segment in segments:
        if not isinstance(segment, dict):
            raise ValueError("Un segment vocal est invalide.")
        start, end = segment.get("start_seconds"), segment.get("end_seconds")
        if (not isinstance(start, (int, float)) or not isinstance(end, (int, float))
                or start < previous_end or end <= start or end > cursor):
            raise ValueError("Les intervalles vocaux sont invalides ou se chevauchent.")
        previous_end = end
    return True
