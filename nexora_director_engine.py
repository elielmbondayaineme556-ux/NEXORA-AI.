"""NEXORA DIRECTOR ENGINE: deterministic coordination of scene production choices."""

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


def create_director_plan(scenes: list, motion_plan: list | None = None) -> dict:
    """Coordinate camera, transitions, character expression and pacing per scene.

    This is a deterministic planning layer, not a trained generative model.
    """
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Le réalisateur doit recevoir au moins une scène.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène du réalisateur doit être un objet.")
    if motion_plan is not None:
        if not isinstance(motion_plan, list):
            raise TypeError("Le plan de mouvement doit être une liste.")
        if len(motion_plan) != len(scenes):
            raise ValueError("Le nombre de mouvements doit correspondre aux scènes.")
        if any(not isinstance(item, dict) for item in motion_plan):
            raise TypeError("Chaque mouvement doit être un objet.")

    sequence = []
    for index, scene in enumerate(scenes, start=1):
        motion = motion_plan[index - 1] if motion_plan is not None else {}
        camera = scene.get("camera_motion") or scene.get("camera_suggestion") or motion.get("camera_motion")
        transition = scene.get("transition") or ("fade" if index == len(scenes) else "crossfade")
        duration = scene.get("duration_seconds")
        sequence.append({
            "scene": index,
            "title": str(scene.get("title") or f"Scène {index}")[:100],
            "duration_seconds": round(float(duration), 2) if isinstance(duration, (int, float)) and not isinstance(duration, bool) else None,
            "pacing": infer_scene_pacing(scene),
            "camera_motion": normalize_camera_motion(camera),
            "transition": normalize_transition(transition),
            "character_expression": get_scene_expression(scene),
            "shot": create_cinematic_shot_plan(scene, index),
            "visual_direction": str(scene.get("visual_direction") or scene.get("visual_prompt") or "")[:240],
        })

    pace_counts = {pace: sum(item["pacing"] == pace for item in sequence)
                   for pace in ("slow", "normal", "fast")}
    overall = max(pace_counts, key=lambda pace: (pace_counts[pace], pace == "normal"))
    return {
        "module": "NEXORA DIRECTOR",
        "status": "director_plan_ready",
        "planning_type": "deterministic_rules",
        "scene_count": len(sequence),
        "overall_pacing": overall,
        "sequence": sequence,
        "coordination": ["camera", "shot_selection", "transitions", "character", "scene_pacing"],
        "production_note": (
            "Le réalisateur coordonne les modules existants avec des règles explicites. "
            "Il ne s'agit pas encore d'un modèle d'IA entraîné."
        ),
    }


def validate_director_plan(plan: dict) -> bool:
    """Validate ordering and supported production values."""
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA DIRECTOR":
        raise ValueError("Le plan du réalisateur est invalide.")
    sequence = plan.get("sequence")
    if not isinstance(sequence, list) or not sequence:
        raise ValueError("Le plan du réalisateur doit contenir une séquence.")
    for expected, item in enumerate(sequence, start=1):
        if not isinstance(item, dict) or item.get("scene") != expected:
            raise ValueError("L'ordre des scènes du réalisateur est invalide.")
        if not isinstance(item.get("shot"), dict) or item["shot"].get("module") != "NEXORA CINEMATIC SHOT DIRECTOR":
            raise ValueError("Le plan de cadrage d’une scène est invalide.")
        if item.get("pacing") not in {"slow", "normal", "fast"}:
            raise ValueError("Le rythme d'une scène est invalide.")
        if item.get("transition") not in {"cut", "crossfade", "fade", "wipe_left", "wipe_right", "slide_left", "slide_right"}:
            raise ValueError("Une transition du réalisateur est invalide.")
    if plan.get("scene_count") != len(sequence):
        raise ValueError("Le nombre de scènes du réalisateur est incohérent.")
    return True
