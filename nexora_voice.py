"""NEXORA VOICE: narration-script planning for future speech synthesis."""

from __future__ import annotations

MAX_SCENES = 5
MAX_SCENE_WORDS = 24
DEFAULT_WORDS_PER_MINUTE = 135


def create_narration_script(scenes: list, words_per_minute: int = DEFAULT_WORDS_PER_MINUTE) -> dict:
    """Prepare concise timed narration text; does not synthesize a voice recording."""
    if not isinstance(scenes, list) or not scenes or len(scenes) > MAX_SCENES:
        raise ValueError("Le script vocal doit contenir entre 1 et 5 scènes.")
    if (not isinstance(words_per_minute, int) or isinstance(words_per_minute, bool)
            or not 80 <= words_per_minute <= 220):
        raise ValueError("Le débit doit être compris entre 80 et 220 mots par minute.")

    narration = []
    cursor = 0.0
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise TypeError("Chaque scène doit être un objet.")
        duration = scene.get("duration_seconds", 5)
        if (not isinstance(duration, (int, float)) or isinstance(duration, bool)
                or duration <= 0):
            raise ValueError("La durée de chaque scène doit être positive.")
        title = str(scene.get("title") or f"Scène {index}").strip()
        description = str(scene.get("visual_prompt") or scene.get("visual_direction") or "").strip()
        text = " ".join((title + ". " + description).split())
        words = text.split()[:MAX_SCENE_WORDS]
        text = " ".join(words)
        spoken_seconds = len(words) * 60 / words_per_minute
        start = cursor
        end = cursor + min(float(duration), spoken_seconds)
        narration.append({
            "scene": index,
            "start_seconds": round(start, 2),
            "end_seconds": round(end, 2),
            "duration_seconds": round(end - start, 2),
            "text": text,
            "word_count": len(words),
        })
        cursor += float(duration)

    return {
        "project": "NEXORA AI",
        "module": "NEXORA VOICE",
        "status": "script_ready_audio_not_generated",
        "words_per_minute": words_per_minute,
        "scene_count": len(narration),
        "total_scene_duration_seconds": round(cursor, 2),
        "narration": narration,
        "full_text": " ".join(item["text"] for item in narration),
        "note": "Script de narration préparé. Aucun fichier vocal n'est encore synthétisé."
    }
