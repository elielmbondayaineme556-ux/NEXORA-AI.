"""NEXORA AUDIO QUALITY ENGINE V10.1.

Reviews the planned mix structure and gain bounds. It does not inspect rendered
waveform samples, so it never claims measured loudness or detected clipping.
"""
from __future__ import annotations

import math

MAX_SCENES = 5
MAX_DURATION_SECONDS = 25.0


def _number(value, name):
    if (not isinstance(value, (int, float)) or isinstance(value, bool)
            or not math.isfinite(value)):
        raise ValueError(f"{name} doit être un nombre fini.")
    return float(value)


def create_audio_quality_plan(experience_plan):
    from nexora_cinematic_audio_experience import validate_cinematic_audio_experience_plan

    validate_cinematic_audio_experience_plan(experience_plan)
    scenes = experience_plan["scene_schedule"]
    mix = experience_plan["mix"]
    limiter = mix["master_limiter"]
    warnings = []
    reports = []
    narration_count = 0
    for scene in scenes:
        base = _number(scene["music_base_gain"], "Gain musical")
        peak = _number(scene["music_peak_gain"], "Gain musical de crête")
        narration_count += len(scene["narration_segments"])
        scene_warnings = []
        if peak > 0.24:
            scene_warnings.append("music_peak_near_planned_ceiling")
        if scene["narration_segments"] and not mix["ambient_volume_expression"]:
            scene_warnings.append("narration_ducking_expression_missing")
        reports.append({
            "scene": scene["scene"],
            "music_gain_range": [round(base, 3), round(peak, 3)],
            "narration_present": bool(scene["narration_segments"]),
            "checks": {
                "music_gain_bounded": 0 <= base <= peak <= 0.30,
                "scene_timing_valid": scene["end_seconds"] > scene["start_seconds"],
            },
            "warnings": scene_warnings,
        })
        warnings.extend(
            {"scene": scene["scene"], "code": code} for code in scene_warnings
        )

    if limiter.get("enabled") is not True or limiter.get("limit") != 0.95:
        warnings.append({"scene": None, "code": "master_limiter_configuration_review"})
    if narration_count and not mix["ambient_volume_expression"]:
        warnings.append({"scene": None, "code": "narration_mix_expression_missing"})

    return {
        "module": "NEXORA AUDIO QUALITY ENGINE",
        "version": "10.1",
        "status": "planned_mix_review_complete",
        "art_mode": experience_plan["art_mode"],
        "duration_seconds": experience_plan["duration_seconds"],
        "scene_count": len(scenes),
        "analysis_scope": "validated_mix_plan_only",
        "waveform_measured": False,
        "loudness_measured": False,
        "true_peak_measured": False,
        "limiter_configured": limiter.get("enabled") is True,
        "limiter_ceiling": limiter.get("limit"),
        "narration_segment_count": narration_count,
        "scene_reports": reports,
        "warnings": warnings,
        "recommendations": [
            "Écouter le MP4 exporté sur plusieurs appareils.",
            "Mesurer le loudness intégré et le true peak sur le fichier audio final avant une diffusion professionnelle.",
        ],
        "method": "deterministic_plan_validation",
        "note": "Contrôle du plan de mixage uniquement ; aucun échantillon audio n'est mesuré dans cette version.",
    }


def validate_audio_quality_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA AUDIO QUALITY ENGINE":
        raise ValueError("Plan de qualité audio invalide.")
    if plan.get("version") != "10.1" or plan.get("status") != "planned_mix_review_complete":
        raise ValueError("Version ou état du contrôle audio invalide.")
    if plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique invalide.")
    duration = _number(plan.get("duration_seconds"), "Durée")
    scenes = plan.get("scene_reports")
    if not 0 < duration <= MAX_DURATION_SECONDS or not isinstance(scenes, list):
        raise ValueError("Chronologie du contrôle audio invalide.")
    if not 1 <= len(scenes) <= MAX_SCENES or plan.get("scene_count") != len(scenes):
        raise ValueError("Nombre de scènes invalide.")
    if plan.get("analysis_scope") != "validated_mix_plan_only":
        raise ValueError("Portée d'analyse invalide.")
    if any(plan.get(key) is not False for key in
           ("waveform_measured", "loudness_measured", "true_peak_measured")):
        raise ValueError("La mesure audio ne peut pas être revendiquée.")
    if plan.get("limiter_configured") is not True or plan.get("limiter_ceiling") != 0.95:
        raise ValueError("Configuration du limiteur invalide.")
    count = plan.get("narration_segment_count")
    if isinstance(count, bool) or not isinstance(count, int) or not 0 <= count <= MAX_SCENES:
        raise ValueError("Nombre de segments vocaux invalide.")
    previous = 0
    for index, report in enumerate(scenes, 1):
        if not isinstance(report, dict) or report.get("scene") != index:
            raise ValueError("Rapport de scène invalide.")
        gains = report.get("music_gain_range")
        if not isinstance(gains, list) or len(gains) != 2:
            raise ValueError("Plage de gain absente.")
        base, peak = (_number(gains[0], "Gain de base"), _number(gains[1], "Gain de crête"))
        if not 0 <= base <= peak <= 0.30:
            raise ValueError("Gain musical hors limites.")
        checks = report.get("checks")
        if (not isinstance(checks, dict) or checks.get("music_gain_bounded") is not True
                or checks.get("scene_timing_valid") is not True):
            raise ValueError("Contrôle de scène non validé.")
        if not isinstance(report.get("warnings"), list):
            raise ValueError("Avertissements de scène invalides.")
        previous += int(report.get("narration_present") is True)
    if previous > count or not isinstance(plan.get("warnings"), list):
        raise ValueError("Rapport de narration incohérent.")
    if not isinstance(plan.get("recommendations"), list) or len(plan["recommendations"]) < 1:
        raise ValueError("Recommandations audio absentes.")
    return True
