"""NEXORA AUDIO WAVEFORM ANALYZER V10.2.

Measures decoded PCM samples from a WAV file using only the Python standard
library. This reports sample peak/RMS, not codec-independent true peak.
"""
from __future__ import annotations

import math
import wave

MAX_DURATION_SECONDS = 30.0
MAX_CHANNELS = 2
SUPPORTED_SAMPLE_WIDTHS = {1, 2, 3, 4}


def analyze_wav_file(path, clipping_threshold=0.999):
    if (not isinstance(clipping_threshold, (int, float))
            or isinstance(clipping_threshold, bool)
            or not math.isfinite(clipping_threshold)
            or not 0.90 <= clipping_threshold <= 1.0):
        raise ValueError("Seuil d'écrêtage invalide.")
    try:
        audio = wave.open(str(path), "rb")
    except (OSError, wave.Error, EOFError) as exc:
        raise ValueError("Fichier WAV PCM illisible.") from exc

    with audio:
        channels = audio.getnchannels()
        sample_width = audio.getsampwidth()
        sample_rate = audio.getframerate()
        frame_count = audio.getnframes()
        compression = audio.getcomptype()
        if compression != "NONE" or channels not in (1, 2):
            raise ValueError("Format audio non pris en charge : PCM mono ou stéréo requis.")
        if sample_width not in SUPPORTED_SAMPLE_WIDTHS:
            raise ValueError("Profondeur PCM non prise en charge.")
        if not 8000 <= sample_rate <= 192000:
            raise ValueError("Fréquence d'échantillonnage invalide.")
        duration = frame_count / float(sample_rate)
        if frame_count <= 0 or not 0 < duration <= MAX_DURATION_SECONDS:
            raise ValueError("Durée WAV invalide ou supérieure à 30 secondes.")

        scale = float(1 << (8 * sample_width - 1))
        sample_count = 0
        clipped_count = 0
        peak = 0.0
        sum_squares = 0.0
        sum_samples = 0.0
        while True:
            chunk = audio.readframes(4096)
            if not chunk:
                break
            step = sample_width
            for offset in range(0, len(chunk), step):
                raw = chunk[offset:offset + step]
                if len(raw) != step:
                    raise ValueError("Bloc PCM incomplet.")
                if sample_width == 1:
                    integer = raw[0] - 128
                else:
                    integer = int.from_bytes(raw, "little", signed=True)
                value = integer / scale
                magnitude = abs(value)
                peak = max(peak, magnitude)
                sum_squares += value * value
                sum_samples += value
                sample_count += 1

    if sample_count == 0:
        raise ValueError("Aucun échantillon audio exploitable.")
    rms = math.sqrt(sum_squares / sample_count)
    dc_offset = sum_samples / sample_count
    # Re-read is intentionally avoided; clipping count is derived in a second
    # bounded streaming pass to keep peak/RMS arithmetic simple and explicit.
    with wave.open(str(path), "rb") as audio:
        while True:
            chunk = audio.readframes(4096)
            if not chunk:
                break
            for offset in range(0, len(chunk), sample_width):
                raw = chunk[offset:offset + sample_width]
                integer = raw[0] - 128 if sample_width == 1 else int.from_bytes(
                    raw, "little", signed=True
                )
                if abs(integer / scale) >= clipping_threshold:
                    clipped_count += 1

    def dbfs(value):
        return round(20.0 * math.log10(max(value, 1e-12)), 2)

    warnings = []
    if clipped_count:
        warnings.append("sample_clipping_detected")
    if rms < 0.003:
        warnings.append("audio_level_very_low")
    if rms > 0.40:
        warnings.append("audio_level_high")
    if abs(dc_offset) > 0.02:
        warnings.append("dc_offset_above_recommended_range")
    return {
        "module": "NEXORA AUDIO WAVEFORM ANALYZER",
        "version": "10.2",
        "status": "waveform_measured",
        "format": "pcm",
        "sample_rate_hz": sample_rate,
        "channels": channels,
        "sample_width_bits": sample_width * 8,
        "duration_seconds": round(duration, 3),
        "sample_count": sample_count,
        "peak_linear": round(peak, 6),
        "peak_dbfs": dbfs(peak),
        "rms_linear": round(rms, 6),
        "rms_dbfs": dbfs(rms),
        "dc_offset": round(dc_offset, 6),
        "clipped_sample_count": clipped_count,
        "clipped_sample_ratio": round(clipped_count / sample_count, 8),
        "clipping_threshold": clipping_threshold,
        "warnings": warnings,
        "true_peak_measured": False,
        "method": "streaming_pcm_sample_analysis",
    }


def validate_waveform_report(report):
    if not isinstance(report, dict) or report.get("module") != "NEXORA AUDIO WAVEFORM ANALYZER":
        raise ValueError("Rapport de forme d'onde invalide.")
    if report.get("version") != "10.2" or report.get("status") != "waveform_measured":
        raise ValueError("Version ou état du rapport invalide.")
    if report.get("format") != "pcm" or report.get("true_peak_measured") is not False:
        raise ValueError("Format ou portée de mesure invalide.")
    samples = report.get("sample_count")
    if isinstance(samples, bool) or not isinstance(samples, int) or samples <= 0:
        raise ValueError("Nombre d'échantillons invalide.")
    for key in ("peak_linear", "rms_linear", "dc_offset", "clipped_sample_ratio"):
        value = report.get(key)
        if (not isinstance(value, (int, float)) or isinstance(value, bool)
                or not math.isfinite(value)):
            raise ValueError("Mesure audio non finie.")
    if not 0 <= report["peak_linear"] <= 1.0 or not 0 <= report["rms_linear"] <= 1.0:
        raise ValueError("Niveau audio hors limites.")
    if not 0 <= report["clipped_sample_ratio"] <= 1:
        raise ValueError("Ratio d'écrêtage invalide.")
    if report["clipped_sample_count"] < 0 or report["clipped_sample_count"] > samples:
        raise ValueError("Nombre d'échantillons écrêtés invalide.")
    if not isinstance(report.get("warnings"), list):
        raise ValueError("Avertissements audio invalides.")
    return True
