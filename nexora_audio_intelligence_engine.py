"""NEXORA AUDIO INTELLIGENCE ENGINE V10.3.

Interprets measured V10.2 PCM waveform data and proposes conservative,
non-destructive mix actions. It does not alter or re-render the exported file.
"""
from __future__ import annotations

import math

from nexora_audio_waveform_analyzer import validate_waveform_report

MAX_GAIN = 1.10
MIN_GAIN = 0.85


def create_audio_intelligence_plan(waveform_report, quality_plan=None):
    if not isinstance(waveform_report, dict):
        raise ValueError("Rapport de forme d'onde manquant.")
    if waveform_report.get("status") == "unavailable":
        return {
            "module": "NEXORA AUDIO INTELLIGENCE ENGINE",
            "version": "10.3",
            "status": "analysis_unavailable",
            "diagnostics": [],
            "recommendations": [
                "Relancer l'analyse lorsque la piste audio du MP4 pourra être extraite."
            ],
            "suggested_master_gain": 1.0,
            "requires_rerender": False,
            "waveform_measured": False,
            "loudness_measured": False,
            "true_peak_measured": False,
            "method": "safe_unavailable_fallback",
        }
    validate_waveform_report(waveform_report)
    if quality_plan is not None:
        from nexora_audio_quality_engine import validate_audio_quality_plan
        validate_audio_quality_plan(quality_plan)

    rms = float(waveform_report["rms_linear"])
    peak = float(waveform_report["peak_linear"])
    dc = abs(float(waveform_report["dc_offset"]))
    clipped = int(waveform_report["clipped_sample_count"])
    diagnostics = []
    recommendations = []
    suggested_gain = 1.0
    requires_rerender = False

    if clipped > 0:
        diagnostics.append("sample_clipping_detected")
        recommendations.append(
            "Réduire le niveau des sources ou du bus maître, puis refaire un export ; "
            "les échantillons déjà écrêtés ne peuvent pas être restaurés par cette analyse."
        )
        suggested_gain = 0.85
        requires_rerender = True
    elif peak >= 0.98:
        diagnostics.append("limited_headroom")
        recommendations.append(
            "Conserver une marge de sécurité en réduisant légèrement le niveau du mixage avant export."
        )
        suggested_gain = 0.90
        requires_rerender = True

    if rms == 0:
        diagnostics.append("digital_silence")
        recommendations.append(
            "Vérifier que la piste audio attendue est bien présente avant de modifier le gain."
        )
    elif rms < 0.003:
        diagnostics.append("audio_level_very_low")
        recommendations.append(
            "Vérifier les niveaux des pistes et la présence de la narration ; une hausse de gain "
            "ne doit être appliquée qu'après écoute du bruit de fond."
        )
        if clipped == 0 and peak < 0.98:
            suggested_gain = 1.10
            requires_rerender = True
    elif rms > 0.40:
        diagnostics.append("audio_level_high")
        recommendations.append(
            "Réduire modérément les niveaux des pistes avant un nouvel export."
        )
        suggested_gain = min(suggested_gain, 0.90)
        requires_rerender = True

    if dc > 0.02:
        diagnostics.append("dc_offset_above_recommended_range")
        recommendations.append(
            "Vérifier la chaîne audio et appliquer une correction d'offset continu adaptée avant export."
        )
        requires_rerender = True

    if not diagnostics:
        diagnostics.append("no_major_sample_level_issue_detected")
        recommendations.append(
            "Aucun problème majeur détecté selon les seuils internes ; effectuer tout de même une écoute de contrôle."
        )

    return {
        "module": "NEXORA AUDIO INTELLIGENCE ENGINE",
        "version": "10.3",
        "status": "attention_required" if requires_rerender or diagnostics != [
            "no_major_sample_level_issue_detected"
        ] else "analysis_complete",
        "diagnostics": diagnostics,
        "recommendations": recommendations,
        "suggested_master_gain": round(max(MIN_GAIN, min(MAX_GAIN, suggested_gain)), 2),
        "requires_rerender": requires_rerender,
        "waveform_measured": True,
        "loudness_measured": False,
        "true_peak_measured": False,
        "sample_peak_dbfs": waveform_report["peak_dbfs"],
        "sample_rms_dbfs": waveform_report["rms_dbfs"],
        "clipped_sample_count": clipped,
        "dc_offset": waveform_report["dc_offset"],
        "quality_plan_reviewed": quality_plan is not None,
        "method": "deterministic_pcm_diagnostics",
        "note": "Recommandations uniquement : aucun changement n'est appliqué au MP4 exporté.",
    }


def validate_audio_intelligence_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA AUDIO INTELLIGENCE ENGINE":
        raise ValueError("Plan d'intelligence audio invalide.")
    if plan.get("version") != "10.3":
        raise ValueError("Version du plan audio invalide.")
    if plan.get("status") not in {"analysis_unavailable", "analysis_complete", "attention_required"}:
        raise ValueError("État du diagnostic audio invalide.")
    if plan.get("waveform_measured") is not (plan["status"] != "analysis_unavailable"):
        raise ValueError("État de mesure incohérent.")
    if plan.get("loudness_measured") is not False or plan.get("true_peak_measured") is not False:
        raise ValueError("Mesure LUFS ou true peak non autorisée.")
    gain = plan.get("suggested_master_gain")
    if (not isinstance(gain, (int, float)) or isinstance(gain, bool)
            or not math.isfinite(gain) or not MIN_GAIN <= gain <= MAX_GAIN):
        raise ValueError("Gain recommandé hors limites.")
    if not isinstance(plan.get("diagnostics"), list) or not isinstance(plan.get("recommendations"), list):
        raise ValueError("Diagnostics ou recommandations invalides.")
    if not isinstance(plan.get("requires_rerender"), bool):
        raise ValueError("Indicateur de nouvel export invalide.")
    if plan["status"] == "analysis_unavailable":
        if plan["diagnostics"] or plan["requires_rerender"] or gain != 1.0:
            raise ValueError("Repli d'analyse indisponible incohérent.")
    elif not plan["diagnostics"] or not plan["recommendations"]:
        raise ValueError("Diagnostic audio incomplet.")
    return True
