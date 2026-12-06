"""NEXORA AUDIO ACTIVITY ENGINE V6.7.

Build a lightweight per-video-frame RMS envelope from synthesized narration WAV files.
This measures signal energy only; it does not recognize words or phonemes.
"""
from __future__ import annotations

import math
import wave
from array import array
from pathlib import Path


def build_audio_activity_track(audio_path: str | Path, fps: int = 12) -> list[float]:
    """Read a PCM WAV file and return normalized RMS energy for each video frame."""
    if not isinstance(fps, int) or isinstance(fps, bool) or not 1 <= fps <= 60:
        raise ValueError("La fréquence d'analyse doit être comprise entre 1 et 60 FPS.")
    with wave.open(str(audio_path), "rb") as source:
        channels = source.getnchannels()
        sample_width = source.getsampwidth()
        sample_rate = source.getframerate()
        frame_count = source.getnframes()
        if channels < 1 or sample_width not in (1, 2, 3, 4) or sample_rate <= 0:
            raise ValueError("Format WAV non pris en charge.")
        raw = source.readframes(frame_count)

    if sample_width == 1:
        values = array("B", raw)
        samples = [float(value - 128) for value in values]
    elif sample_width == 2:
        values = array("h")
        values.frombytes(raw)
        if __import__("sys").byteorder != "little":
            values.byteswap()
        samples = [float(value) for value in values]
    elif sample_width == 4:
        values = array("i")
        values.frombytes(raw)
        if __import__("sys").byteorder != "little":
            values.byteswap()
        samples = [float(value) for value in values]
    else:
        samples = []
        for index in range(0, len(raw) - 2, 3):
            chunk = raw[index:index + 3]
            integer = int.from_bytes(chunk, "little", signed=False)
            if integer & 0x800000:
                integer -= 1 << 24
            samples.append(float(integer))

    if not samples:
        return []
    mono = []
    for index in range(0, len(samples), channels):
        group = samples[index:index + channels]
        if group:
            mono.append(sum(group) / len(group))

    window_size = max(1, int(round(sample_rate / fps)))
    rms_values = []
    for start in range(0, len(mono), window_size):
        window = mono[start:start + window_size]
        rms_values.append(math.sqrt(sum(value * value for value in window) / len(window)))
    peak = max(rms_values, default=0.0)
    if peak <= 0.0:
        return [0.0 for _ in rms_values]
    return [max(0.0, min(1.0, value / peak)) for value in rms_values]


def get_audio_activity(track: list[float], elapsed_seconds: float, fps: int = 12) -> float:
    """Return the normalized audio energy at a timestamp."""
    if not isinstance(track, list):
        raise TypeError("La piste d'activité doit être une liste.")
    if not isinstance(elapsed_seconds, (int, float)) or isinstance(elapsed_seconds, bool):
        raise TypeError("Le temps audio doit être numérique.")
    if not isinstance(fps, int) or isinstance(fps, bool) or fps <= 0:
        raise ValueError("La fréquence FPS doit être positive.")
    if not track:
        return 0.0
    index = max(0, min(len(track) - 1, int(max(0.0, elapsed_seconds) * fps)))
    value = track[index]
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0.0 <= value <= 1.0:
        raise ValueError("Valeur d'activité audio invalide.")
    return float(value)
