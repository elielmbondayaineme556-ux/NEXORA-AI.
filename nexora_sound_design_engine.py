"""NEXORA SOUND DESIGN ENGINE V9.5.

Creates a deterministic, lightweight sound-mix plan for procedural ambience and narration.
It does not claim to generate recorded instruments or a library of sound effects.
"""
from __future__ import annotations

import math

MAX_SCENES = 5
MAX_DURATION_SECONDS = 25.0
ART_MODES = {"cinema_realiste", "manga_animation"}
STYLES = {"cosmic", "neon", "sunset", "minimal"}
MOODS = {
    "wonder": {"keywords": ("myst", "merveille", "découvr", "decouvr", "magique", "lumière", "lumiere", "étoile", "etoile"), "gain": 0.17, "profile": "airy"},
    "tension": {"keywords": ("mystère", "mystere", "secret", "attend", "inqui", "suspense", "danger"), "gain": 0.13, "profile": "low"},
    "joy": {"keywords": ("joie", "heureux", "fête", "fete", "célébr", "celebr", "sourire"), "gain": 0.18, "profile": "bright"},
    "action": {"keywords": ("combat", "course", "poursuite", "affront", "action", "explosion"), "gain": 0.15, "profile": "pulse"},
    "calm": {"keywords": ("calme", "paisible", "repos", "silence", "doucement"), "gain": 0.11, "profile": "soft"},
    "balanced": {"keywords": (), "gain": 0.16, "profile": "balanced"},
}


def _scene_text(scene):
    return " ".join(str(scene.get(key, "")) for key in ("title", "description", "visual_prompt", "visual_direction", "mood")).lower()


def create_sound_design_plan(timeline, art_mode="cinema_realiste", style="cosmic"):
    if not isinstance(timeline, list) or not 1 <= len(timeline) <= MAX_SCENES:
        raise ValueError("Le design sonore exige entre une et cinq scènes.")
    if art_mode not in ART_MODES or style not in STYLES:
        raise ValueError("Mode artistique ou style audio inconnu.")
    tracks = []
    cursor = 0.0
    for index, scene in enumerate(timeline, start=1):
        if not isinstance(scene, dict):
            raise TypeError("Chaque scène doit être un objet.")
        start, end = scene.get("start_seconds"), scene.get("end_seconds")
        if (not isinstance(start, (int, float)) or isinstance(start, bool)
                or not isinstance(end, (int, float)) or isinstance(end, bool)
                or not math.isfinite(start) or not math.isfinite(end)
                or start != cursor or end <= start or end > MAX_DURATION_SECONDS):
            raise ValueError("Les bornes temporelles audio sont invalides.")
        text = _scene_text(scene)
        mood = next((name for name, spec in MOODS.items()
                     if any(keyword in text for keyword in spec["keywords"])), "balanced")
        spec = MOODS[mood]
        gain = spec["gain"]
        if art_mode == "manga_animation" and spec["profile"] in {"bright", "pulse"}:
            gain = min(0.20, gain + 0.01)
        transition = scene.get("transition", "crossfade")
        if transition not in {"cut", "crossfade", "fade", "wipe_left", "wipe_right", "slide_left", "slide_right"}:
            raise ValueError("Transition audio inconnue.")
        tracks.append({
            "scene": index,
            "start_seconds": round(float(start), 3),
            "end_seconds": round(float(end), 3),
            "mood": mood,
            "ambience_profile": spec["profile"],
            "ambient_gain": round(gain, 3),
            "narration_gain": 1.0,
            "transition": transition,
            "transition_audio": "short_fade" if transition in {"fade", "crossfade"} else "clean_cut",
        })
        cursor = end
    if cursor > MAX_DURATION_SECONDS:
        raise ValueError("La durée sonore dépasse 25 secondes.")
    return {
        "module": "NEXORA SOUND DESIGN ENGINE",
        "version": "9.5",
        "art_mode": art_mode,
        "style": style,
        "total_duration_seconds": round(cursor, 3),
        "master_gain": 1.0,
        "ambient_track": "original_procedural_ambient_tone",
        "narration_track": "optional_synthesized_voice",
        "tracks": tracks,
        "effects_policy": "planned_cues_only_no_external_effect_library",
        "status": "sound_design_plan_ready",
    }


def validate_sound_design_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA SOUND DESIGN ENGINE":
        raise ValueError("Le plan sonore est invalide.")
    if plan.get("version") != "9.5" or plan.get("status") != "sound_design_plan_ready":
        raise ValueError("Version ou état du plan sonore invalide.")
    tracks = plan.get("tracks")
    if not isinstance(tracks, list) or not 1 <= len(tracks) <= MAX_SCENES:
        raise ValueError("Les pistes sonores sont invalides.")
    cursor = 0.0
    for track in tracks:
        if not isinstance(track, dict) or track.get("start_seconds") != round(cursor, 3):
            raise ValueError("Les pistes sonores ne sont pas continues.")
        start, end, gain = track.get("start_seconds"), track.get("end_seconds"), track.get("ambient_gain")
        if (not isinstance(end, (int, float)) or end <= start
                or not isinstance(gain, (int, float)) or not 0.0 <= gain <= 0.25
                or track.get("narration_gain") != 1.0):
            raise ValueError("Un niveau ou intervalle sonore est invalide.")
        cursor = end
    if round(cursor, 3) != plan.get("total_duration_seconds"):
        raise ValueError("La durée du plan sonore est incohérente.")
    return True


def build_ambient_volume_expression(plan):
    """Return a safe FFmpeg expression built only from validated numeric track values."""
    validate_sound_design_plan(plan)
    expression = f"{plan['tracks'][-1]['ambient_gain']:.3f}"
    for track in reversed(plan["tracks"][:-1]):
        start = track["start_seconds"]
        end = track["end_seconds"]
        gain = track["ambient_gain"]
        expression = (
            f"if(between(t,{start:.3f},{end:.3f}),{gain:.3f},{expression})"
        )
    return expression
