"""NEXORA AUDIO: lightweight original procedural ambience for prototype videos."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path


SAMPLE_RATE = 22050
MAX_DURATION_SECONDS = 25


def create_ambient_track(output_path: str | Path, duration_seconds: float,
                         style: str = "cosmic") -> dict:
    """Write a quiet, original synthesized ambience WAV; no external music is used."""
    if not isinstance(duration_seconds, (int, float)) or isinstance(duration_seconds, bool):
        raise TypeError("La durée audio doit être numérique.")
    if duration_seconds <= 0 or duration_seconds > MAX_DURATION_SECONDS:
        raise ValueError("La durée audio doit être comprise entre 0 et 25 secondes.")

    palettes = {
        "cosmic": (110.0, 164.81, 220.0),
        "neon": (130.81, 196.0, 261.63),
        "sunset": (98.0, 146.83, 196.0),
        "minimal": (146.83, 220.0, 293.66),
    }
    if style not in palettes:
        raise ValueError("Style audio inconnu.")

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    sample_count = int(round(duration_seconds * SAMPLE_RATE))
    frequencies = palettes[style]
    chunk_size = 4096

    with wave.open(str(destination), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)

        for start in range(0, sample_count, chunk_size):
            end = min(sample_count, start + chunk_size)
            samples = bytearray()
            for index in range(start, end):
                time_seconds = index / SAMPLE_RATE
                fade_in = min(1.0, time_seconds / 0.8)
                remaining = duration_seconds - time_seconds
                fade_out = min(1.0, remaining / 1.0)
                envelope = min(fade_in, fade_out)
                tone = (
                    0.50 * math.sin(2 * math.pi * frequencies[0] * time_seconds)
                    + 0.30 * math.sin(2 * math.pi * frequencies[1] * time_seconds)
                    + 0.20 * math.sin(2 * math.pi * frequencies[2] * time_seconds)
                )
                value = int(max(-1.0, min(1.0, tone * envelope * 0.12)) * 32767)
                samples.extend(struct.pack("<h", value))
            wav_file.writeframesraw(samples)

    return {
        "audio_status": "completed",
        "format": "wav",
        "sample_rate": SAMPLE_RATE,
        "duration_seconds": duration_seconds,
        "audio_type": "original_procedural_ambient_tone",
        "style": style,
        "note": "Ambiance synthétique originale, sans musique ni enregistrement externe."
    }
