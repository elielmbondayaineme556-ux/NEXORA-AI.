"""NEXORA SOUND EFFECTS ENGINE V9.6: original, lightweight procedural cues."""
from __future__ import annotations

import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 22050
MAX_DURATION_SECONDS = 25.0
MAX_EVENTS = 15
CUE_PROFILES = {
    "wonder": {"kind": "chime", "frequency": 660.0, "gain": 0.16},
    "movement": {"kind": "whoosh", "frequency": 240.0, "gain": 0.12},
    "action": {"kind": "pulse", "frequency": 150.0, "gain": 0.14},
    "transition": {"kind": "sweep", "frequency": 330.0, "gain": 0.10},
    "calm": {"kind": "soft_tone", "frequency": 440.0, "gain": 0.07},
}


def create_sound_effects_plan(timeline, art_mode="cinema_realiste"):
    if art_mode not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique inconnu.")
    if not isinstance(timeline, list) or not 1 <= len(timeline) <= 5:
        raise ValueError("La chronologie doit contenir une à cinq scènes.")
    events = []
    cursor = 0.0
    for index, scene in enumerate(timeline, start=1):
        if not isinstance(scene, dict):
            raise TypeError("Chaque scène doit être un objet.")
        start, end = scene.get("start_seconds"), scene.get("end_seconds")
        if (not isinstance(start, (int, float)) or isinstance(start, bool)
                or not isinstance(end, (int, float)) or isinstance(end, bool)
                or not math.isfinite(start) or not math.isfinite(end)
                or start != cursor or end <= start or end > MAX_DURATION_SECONDS):
            raise ValueError("Chronologie des effets sonores invalide.")
        text = " ".join(str(scene.get(key, "")) for key in
                        ("title", "description", "visual_direction", "visual_prompt", "mood")).lower()
        explicit = scene.get("sound_cues", [])
        if explicit is not None and not isinstance(explicit, list):
            raise TypeError("sound_cues doit être une liste.")
        cue_names = []
        if any(word in text for word in ("découvr", "decouvr", "merveille", "magique", "étoile", "etoile", "lumière", "lumiere")):
            cue_names.append("wonder")
        if any(word in text for word in ("marche", "court", "course", "poursuite", "mouvement", "avance", "déplac", "deplac")):
            cue_names.append("movement")
        if any(word in text for word in ("combat", "action", "affront", "explosion")):
            cue_names.append("action")
        if any(word in text for word in ("calme", "paisible", "repos", "silence")):
            cue_names.append("calm")
        for cue in explicit:
            if cue not in CUE_PROFILES:
                raise ValueError("Type d'effet sonore explicite inconnu.")
            cue_names.append(cue)
        if index > 1 and scene.get("transition", "crossfade") in {
            "crossfade", "fade", "wipe_left", "wipe_right", "slide_left", "slide_right"
        }:
            cue_names.append("transition")
        for cue in dict.fromkeys(cue_names):
            profile = CUE_PROFILES[cue]
            duration = 0.42 if cue in {"wonder", "transition"} else 0.32
            event_start = min(float(end) - 0.05, float(start) + (0.25 if cue != "transition" else 0.0))
            if event_start < 0 or event_start + duration > end:
                duration = max(0.08, float(end) - event_start)
            if len(events) >= MAX_EVENTS:
                break
            gain = profile["gain"] * (1.08 if art_mode == "manga_animation" and cue in {"wonder", "action"} else 1.0)
            events.append({
                "scene": index, "cue": cue, "kind": profile["kind"],
                "start_seconds": round(event_start, 3),
                "duration_seconds": round(min(duration, 0.6), 3),
                "frequency": profile["frequency"], "gain": round(min(gain, 0.18), 3),
            })
        cursor = end
    return {
        "module": "NEXORA SOUND EFFECTS ENGINE", "version": "9.6",
        "art_mode": art_mode, "duration_seconds": round(cursor, 3),
        "events": events, "status": "effects_plan_ready",
        "note": "Effets synthétiques abstraits et non réalistes ; aucun enregistrement externe.",
    }


def validate_sound_effects_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA SOUND EFFECTS ENGINE" or plan.get("version") != "9.6":
        raise ValueError("Plan d'effets sonores invalide.")
    if plan.get("status") != "effects_plan_ready" or plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("État ou mode artistique invalide.")
    duration = plan.get("duration_seconds")
    events = plan.get("events")
    if (not isinstance(duration, (int, float)) or not 0 < duration <= MAX_DURATION_SECONDS
            or not isinstance(events, list) or len(events) > MAX_EVENTS):
        raise ValueError("Durée ou nombre d'effets invalide.")
    for event in events:
        if not isinstance(event, dict) or event.get("cue") not in CUE_PROFILES:
            raise ValueError("Événement sonore inconnu.")
        start, length, gain, frequency = (event.get("start_seconds"), event.get("duration_seconds"),
                                          event.get("gain"), event.get("frequency"))
        if (not all(isinstance(v, (int, float)) and not isinstance(v, bool)
                    and math.isfinite(v) for v in (start, length, gain, frequency))
                or start < 0 or length <= 0 or start + length > duration + 0.001
                or not 0 <= gain <= 0.18 or not 40 <= frequency <= 1200):
            raise ValueError("Paramètres d'effet hors limites.")
    return True


def create_sound_effects_track(output_path: str | Path, plan: dict):
    validate_sound_effects_plan(plan)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    total_samples = int(round(plan["duration_seconds"] * SAMPLE_RATE))
    effects = plan["events"]
    with wave.open(str(destination), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        chunk_size = 2048
        for chunk_start in range(0, total_samples, chunk_size):
            chunk_end = min(total_samples, chunk_start + chunk_size)
            frames = bytearray()
            for sample_index in range(chunk_start, chunk_end):
                time_value = sample_index / SAMPLE_RATE
                mixed = 0.0
                for event in effects:
                    local = time_value - event["start_seconds"]
                    length = event["duration_seconds"]
                    if 0 <= local <= length:
                        phase = local / max(length, 0.001)
                        envelope = math.sin(math.pi * phase) ** 2
                        frequency = event["frequency"]
                        kind = event["kind"]
                        if kind == "chime":
                            tone = (math.sin(2 * math.pi * frequency * local)
                                    + 0.45 * math.sin(2 * math.pi * frequency * 1.5 * local)) * 0.5
                        elif kind == "whoosh":
                            tone = math.sin(2 * math.pi * (frequency * local + 180 * local * local))
                        elif kind == "sweep":
                            tone = math.sin(2 * math.pi * (frequency * local + 260 * local * local))
                        elif kind == "pulse":
                            tone = math.sin(2 * math.pi * frequency * local) * (0.35 + 0.65 * abs(math.sin(2 * math.pi * 7 * local)))
                        else:
                            tone = math.sin(2 * math.pi * frequency * local)
                        mixed += tone * envelope * event["gain"]
                value = int(max(-0.95, min(0.95, mixed)) * 32767)
                frames.extend(struct.pack("<h", value))
            wav_file.writeframesraw(frames)
    return {
        "status": "completed", "format": "wav", "sample_rate": SAMPLE_RATE,
        "duration_seconds": plan["duration_seconds"], "event_count": len(effects),
        "audio_type": "original_procedural_sound_effects",
    }
