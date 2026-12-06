"""NEXORA MUSIC GENERATION ENGINE V9.8: original procedural soundtrack."""
from __future__ import annotations

import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 22050
MAX_DURATION_SECONDS = 25.0
MAX_SCENES = 5
MOODS = {
    "wonder": {"scale": (0, 2, 4, 7, 9), "root": 220.0, "tempo": 92, "brightness": 0.8},
    "tension": {"scale": (0, 1, 3, 5, 7, 8, 10), "root": 110.0, "tempo": 76, "brightness": 0.35},
    "joy": {"scale": (0, 2, 4, 5, 7, 9, 11), "root": 261.63, "tempo": 118, "brightness": 0.9},
    "action": {"scale": (0, 2, 3, 5, 7, 8, 10), "root": 146.83, "tempo": 124, "brightness": 0.65},
    "calm": {"scale": (0, 2, 4, 7, 9), "root": 174.61, "tempo": 68, "brightness": 0.45},
    "balanced": {"scale": (0, 2, 4, 5, 7, 9, 11), "root": 196.0, "tempo": 96, "brightness": 0.6},
}
KEYWORDS = {
    "wonder": ("merveille", "découvr", "decouvr", "magique", "étoile", "etoile", "myst"),
    "tension": ("mystère", "mystere", "secret", "suspense", "inqui", "attend"),
    "joy": ("joie", "joyeux", "joyeuse", "heureux", "heureuse", "fête", "fete", "célébr", "celebr", "sourire"),
    "action": ("combat", "course", "poursuite", "action", "affront", "mouvement"),
    "calm": ("calme", "paisible", "repos", "silence", "doucement"),
}


def _scene_mood(scene):
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "description", "visual_direction", "visual_prompt", "mood")).lower()
    return next((mood for mood, words in KEYWORDS.items()
                 if any(word in text for word in words)), "balanced")


def create_music_plan(timeline, art_mode="cinema_realiste", seed=0):
    if art_mode not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique inconnu.")
    if not isinstance(timeline, list) or not 1 <= len(timeline) <= MAX_SCENES:
        raise ValueError("La musique exige une à cinq scènes.")
    if not isinstance(seed, int) or isinstance(seed, bool) or not 0 <= seed <= 999999:
        raise ValueError("Graine musicale invalide.")
    sections = []
    cursor = 0.0
    for index, scene in enumerate(timeline, 1):
        if not isinstance(scene, dict):
            raise TypeError("Chaque scène doit être un objet.")
        start, end = scene.get("start_seconds"), scene.get("end_seconds")
        if (not isinstance(start, (int, float)) or isinstance(start, bool)
                or not isinstance(end, (int, float)) or isinstance(end, bool)
                or not math.isfinite(start) or not math.isfinite(end)
                or abs(float(start) - cursor) > 0.001 or end <= start
                or end > MAX_DURATION_SECONDS):
            raise ValueError("Chronologie musicale invalide.")
        mood = _scene_mood(scene)
        profile = MOODS[mood]
        # A stable motif is selected from a scale; the seed changes its rotation only.
        rotation = (seed + index * 2) % len(profile["scale"])
        motif = [profile["scale"][(rotation + step * 2) % len(profile["scale"])]
                 for step in range(4)]
        sections.append({
            "scene": index, "start_seconds": round(float(start), 3),
            "end_seconds": round(float(end), 3), "mood": mood,
            "root_hz": profile["root"], "scale_semitones": list(profile["scale"]),
            "motif_semitones": motif, "tempo_bpm": profile["tempo"],
            "brightness": profile["brightness"],
        })
        cursor = float(end)
    return {
        "module": "NEXORA MUSIC GENERATION ENGINE", "version": "9.8",
        "art_mode": art_mode, "seed": seed, "duration_seconds": round(cursor, 3),
        "sample_rate": SAMPLE_RATE, "sections": sections,
        "status": "music_plan_ready",
        "audio_type": "original_procedural_melodic_score",
        "note": "Composition algorithmique originale ; aucun morceau ou artiste existant n'est reproduit.",
    }


def validate_music_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA MUSIC GENERATION ENGINE":
        raise ValueError("Plan musical invalide.")
    if plan.get("version") != "9.8" or plan.get("status") != "music_plan_ready":
        raise ValueError("Version ou état musical invalide.")
    if plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique invalide.")
    sections = plan.get("sections")
    if not isinstance(sections, list) or not 1 <= len(sections) <= MAX_SCENES:
        raise ValueError("Sections musicales invalides.")
    cursor = 0.0
    for section in sections:
        if not isinstance(section, dict):
            raise ValueError("Section musicale invalide.")
        start, end, root = section.get("start_seconds"), section.get("end_seconds"), section.get("root_hz")
        if (not all(isinstance(v, (int, float)) and not isinstance(v, bool)
                    and math.isfinite(v) for v in (start, end, root))
                or abs(start - cursor) > 0.001 or end <= start or end > MAX_DURATION_SECONDS
                or not 60 <= root <= 500):
            raise ValueError("Bornes ou fréquence musicale hors limites.")
        if section.get("mood") not in MOODS or not isinstance(section.get("motif_semitones"), list):
            raise ValueError("Motif musical invalide.")
        if len(section["motif_semitones"]) != 4 or any(
            not isinstance(note, int) or not 0 <= note <= 11
            for note in section["motif_semitones"]
        ):
            raise ValueError("Notes du motif invalides.")
        if not isinstance(section.get("tempo_bpm"), int) or not 50 <= section["tempo_bpm"] <= 160:
            raise ValueError("Tempo musical invalide.")
        cursor = end
    if abs(cursor - float(plan.get("duration_seconds", -1))) > 0.001:
        raise ValueError("Durée musicale incohérente.")
    return True


def create_music_track(output_path, plan):
    validate_music_plan(plan)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    total_samples = int(round(plan["duration_seconds"] * SAMPLE_RATE))
    sections = plan["sections"]
    with wave.open(str(destination), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        chunk_size = 2048
        for chunk_start in range(0, total_samples, chunk_size):
            chunk_end = min(total_samples, chunk_start + chunk_size)
            frames = bytearray()
            for sample_index in range(chunk_start, chunk_end):
                t = sample_index / SAMPLE_RATE
                section = next((item for item in sections
                                if item["start_seconds"] <= t < item["end_seconds"]), sections[-1])
                local = max(0.0, t - section["start_seconds"])
                beat = 60.0 / section["tempo_bpm"]
                step = int(local / (beat * 0.5)) % 4
                note = section["motif_semitones"][step]
                root = section["root_hz"]
                melody_hz = root * (2.0 ** (note / 12.0)) * 2.0
                chord_hz = root * (2.0 ** (section["scale_semitones"][2] / 12.0))
                beat_phase = (local % beat) / beat
                pluck = math.exp(-5.0 * beat_phase)
                pad = 0.45 + 0.55 * math.sin(math.pi * min(1.0, local / 1.2))
                melody = math.sin(2 * math.pi * melody_hz * t) * pluck * (0.25 + section["brightness"] * 0.18)
                harmony = math.sin(2 * math.pi * chord_hz * t) * 0.10
                bass = math.sin(2 * math.pi * root * 0.5 * t) * 0.12
                fade_in = min(1.0, local / 0.18)
                fade_out = min(1.0, max(0.0, (section["end_seconds"] - t) / 0.25))
                sample = (melody + harmony + bass) * pad * fade_in * fade_out * 0.42
                value = int(max(-0.85, min(0.85, sample)) * 32767)
                frames.extend(struct.pack("<h", value))
            wav_file.writeframesraw(frames)
    return {
        "status": "completed", "format": "wav", "sample_rate": SAMPLE_RATE,
        "duration_seconds": plan["duration_seconds"],
        "section_count": len(sections), "audio_type": "original_procedural_melody",
    }
