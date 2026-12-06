"""NEXORA CINEMATIC SCENE DIRECTOR V6.0.

Coordinates shot variety, pacing, transitions and emotional continuity across
an ordered sequence. This is deterministic production logic, not a trained model.
"""
from __future__ import annotations

from nexora_camera_engine import normalize_camera_motion
from nexora_character_engine import get_scene_expression
from nexora_transition_engine import normalize_transition
from nexora_shot_director import create_cinematic_shot_plan


PACE_KEYWORDS = {
    "fast": ("rapidement", "soudain", "vite", "course", "explose", "urgence", "action"),
    "slow": ("calme", "doucement", "lentement", "paisible", "silence", "contemple"),
}


def _scene_text(scene: dict) -> str:
    fields = ("title", "story_beat", "visual_prompt", "visual_direction")
    return " ".join(str(scene.get(field, "")) for field in fields).lower()


def infer_scene_pacing(scene: dict) -> str:
    """Infer a simple, transparent pacing label from scene wording."""
    text = _scene_text(scene)
    if any(word in text for word in PACE_KEYWORDS["fast"]):
        return "fast"
    if any(word in text for word in PACE_KEYWORDS["slow"]):
        return "slow"
    duration = scene.get("duration_seconds")
    if isinstance(duration, (int, float)) and not isinstance(duration, bool):
        if duration >= 7:
            return "slow"
        if duration <= 3:
            return "fast"
    return "normal"


def _vary_shot(shot: dict, previous_type: str | None) -> dict:
    """Avoid repeating an identical framing when a simple alternative exists."""
    if not previous_type or shot["shot_type"] != previous_type:
        return shot
    alternatives = {
        "action_dynamic": ("character_medium", "medium", 1.0),
        "emotional_close_up": ("character_medium", "medium", 1.0),
        "establishing_wide": ("character_medium", "medium", 1.0),
        "character_medium": ("establishing_wide", "wide", 0.975),
    }
    alternative = alternatives.get(shot["shot_type"])
    if alternative is None:
        return shot
    shot = dict(shot)
    shot["shot_type"], shot["framing"], shot["scale_factor"] = alternative
    shot["selection_reason"] = "sequence_shot_variety"
    return shot


def _choose_transition(scene: dict, pacing: str, is_last: bool) -> tuple[str, str]:
    """Preserve explicit transitions; otherwise infer a restrained default."""
    explicit = scene.get("transition")
    if explicit:
        return normalize_transition(explicit), "explicit_storyboard"
    if is_last:
        return "fade", "sequence_end"
    if pacing == "fast":
        return "cut", "fast_pacing"
    return "crossfade", "smooth_continuity"


def create_director_plan(scenes: list, motion_plan: list | None = None,
                         art_mode: str = "cinema_realiste") -> dict:
    """Build a deterministic, continuity-aware plan for an ordered scene sequence."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Le réalisateur doit recevoir au moins une scène.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène du réalisateur doit être un objet.")
    if art_mode not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique inconnu.")
    if motion_plan is not None:
        if not isinstance(motion_plan, list):
            raise TypeError("Le plan de mouvement doit être une liste.")
        if len(motion_plan) != len(scenes):
            raise ValueError("Le nombre de mouvements doit correspondre aux scènes.")
        if any(not isinstance(item, dict) for item in motion_plan):
            raise TypeError("Chaque mouvement doit être un objet.")

    sequence = []
    previous_shot = None
    previous_emotion = None
    for index, scene in enumerate(scenes, start=1):
        motion = motion_plan[index - 1] if motion_plan is not None else {}
        camera = scene.get("camera_motion") or scene.get("camera_suggestion") or motion.get("camera_motion")
        pacing = infer_scene_pacing(scene)
        emotion = get_scene_expression(scene)
        shot = _vary_shot(create_cinematic_shot_plan(scene, index, art_mode), previous_shot)
        transition, transition_reason = _choose_transition(scene, pacing, index == len(scenes))
        duration = scene.get("duration_seconds")
        sequence.append({
            "scene": index,
            "title": str(scene.get("title") or f"Scène {index}")[:100],
            "duration_seconds": round(float(duration), 2)
                if isinstance(duration, (int, float)) and not isinstance(duration, bool) else None,
            "pacing": pacing,
            "pacing_intensity": {"slow": 0.35, "normal": 0.6, "fast": 0.9}[pacing],
            "camera_motion": normalize_camera_motion(camera),
            "transition": transition,
            "transition_reason": transition_reason,
            "character_expression": emotion,
            "emotional_continuity": (
                "maintained" if previous_emotion == emotion else
                "changed" if previous_emotion is not None else "opening"
            ),
            "shot": shot,
            "visual_direction": str(scene.get("visual_direction") or scene.get("visual_prompt") or "")[:240],
        })
        previous_shot = shot["shot_type"]
        previous_emotion = emotion

    pace_counts = {pace: sum(item["pacing"] == pace for item in sequence)
                   for pace in ("slow", "normal", "fast")}
    overall = max(pace_counts, key=lambda pace: (pace_counts[pace], pace == "normal"))
    return {
        "module": "NEXORA DIRECTOR",
        "version": "6.0",
        "status": "scene_sequence_plan_ready",
        "planning_type": "deterministic_rules",
        "art_mode": art_mode,
        "scene_count": len(sequence),
        "overall_pacing": overall,
        "sequence": sequence,
        "coordination": [
            "camera", "shot_selection", "shot_variety", "transitions",
            "character_emotion", "scene_pacing", "sequence_continuity"
        ],
        "production_note": (
            "Le directeur coordonne les modules existants avec des règles explicites. "
            "Il ne s'agit pas encore d'un modèle d'IA vidéo entraîné."
        ),
    }


def validate_director_plan(plan: dict) -> bool:
    """Validate order, shot metadata and supported production values."""
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA DIRECTOR":
        raise ValueError("Le plan du réalisateur est invalide.")
    sequence = plan.get("sequence")
    if not isinstance(sequence, list) or not sequence:
        raise ValueError("Le plan du réalisateur doit contenir une séquence.")
    if plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Le mode artistique du réalisateur est invalide.")
    for expected, item in enumerate(sequence, start=1):
        if not isinstance(item, dict) or item.get("scene") != expected:
            raise ValueError("L'ordre des scènes du réalisateur est invalide.")
        shot = item.get("shot")
        if not isinstance(shot, dict) or shot.get("module") != "NEXORA CINEMATIC SHOT DIRECTOR":
            raise ValueError("Le plan de cadrage d’une scène est invalide.")
        if shot.get("art_mode") != plan["art_mode"]:
            raise ValueError("Le mode artistique du plan de cadrage est incohérent.")
        if item.get("pacing") not in {"slow", "normal", "fast"}:
            raise ValueError("Le rythme d'une scène est invalide.")
        if item.get("transition") not in {"cut", "crossfade", "fade", "wipe_left", "wipe_right", "slide_left", "slide_right"}:
            raise ValueError("Une transition du réalisateur est invalide.")
        if item.get("transition_reason") not in {"explicit_storyboard", "sequence_end", "fast_pacing", "smooth_continuity"}:
            raise ValueError("La raison de transition est invalide.")
        if item.get("emotional_continuity") not in {"opening", "maintained", "changed"}:
            raise ValueError("La continuité émotionnelle est invalide.")
    if plan.get("scene_count") != len(sequence):
        raise ValueError("Le nombre de scènes du réalisateur est incohérent.")
    return True
