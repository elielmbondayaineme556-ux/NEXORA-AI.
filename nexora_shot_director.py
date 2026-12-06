"""NEXORA CINEMATIC SHOT DIRECTOR V5.9.

Selects simple, deterministic shot framing from storyboard meaning.
This is a rule-based 2D shot planner, not a trained film-generation model.
"""
from __future__ import annotations

from nexora_character_engine import get_scene_expression
from nexora_cinematic_action_engine import create_cinematic_action_plan


_ESTABLISHING_WORDS = (
    "panorama", "paysage", "horizon", "ville au loin", "cité au loin",
    "planète", "forêt", "océan", "désert", "immense", "arrive sur",
)


def create_cinematic_shot_plan(scene: dict, scene_number: int = 1,
                               art_mode: str = "cinema_realiste") -> dict:
    """Choose a reproducible shot type using action, emotion and scene context."""
    if not isinstance(scene, dict):
        raise TypeError("La scène du réalisateur de plans doit être un objet.")
    if isinstance(scene_number, bool) or not isinstance(scene_number, int) or scene_number < 1:
        raise ValueError("Le numéro de scène doit être un entier positif.")
    if art_mode not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique inconnu.")

    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    action = create_cinematic_action_plan(scene, 0.5, art_mode)
    emotion = get_scene_expression(scene)

    if action["enabled"]:
        shot_type, framing, scale = "action_dynamic", "dynamic_medium_wide", 1.025
        reason = "action_scene"
    elif emotion in {"surprised", "concerned", "curious", "happy", "determined"}:
        shot_type, framing, scale = "emotional_close_up", "close_up", 1.055
        reason = "character_emotion"
    elif scene_number == 1 or any(word in text for word in _ESTABLISHING_WORDS):
        shot_type, framing, scale = "establishing_wide", "wide", 0.975
        reason = "world_and_location"
    else:
        shot_type, framing, scale = "character_medium", "medium", 1.0
        reason = "story_continuity"

    return {
        "module": "NEXORA CINEMATIC SHOT DIRECTOR",
        "version": "5.9",
        "scene": scene_number,
        "shot_type": shot_type,
        "framing": framing,
        "emotion": emotion,
        "art_mode": art_mode,
        "scale_factor": scale,
        "selection_reason": reason,
        "visual_language": (
            "manga_panel_emphasis" if art_mode == "manga_animation"
            else "cinematic_lens_emphasis"
        ),
        "planning_type": "deterministic_rules",
    }
