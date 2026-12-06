"""NEXORA CHARACTER CONTINUITY ENGINE V6.2.

Tracks stable character identity and expressive continuity across storyboard scenes.
The plan is deterministic metadata; it does not infer hidden thoughts or use a learned model.
"""
from __future__ import annotations

from nexora_character_engine import (
    create_character_profile,
    get_scene_emotion_plan,
)


def create_character_continuity_plan(scenes: list[dict]) -> dict:
    """Create a sequence-level identity, expression and pose continuity plan."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Une séquence de scènes est nécessaire.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène doit être un objet.")

    profile = create_character_profile(scenes)
    sequence = []
    previous = None
    for index, scene in enumerate(scenes, start=1):
        acting = get_scene_emotion_plan(scene)
        emotion = acting["emotion"]
        pose = acting["pose"]
        gesture = acting["gesture"]
        if previous is None:
            transition = "opening"
            score = 1.0
        elif previous["emotion"] == emotion and previous["pose"] == pose:
            transition = "held"
            score = 1.0
        elif previous["emotion"] == emotion:
            transition = "pose_change"
            score = 0.9
        elif "neutral" in {previous["emotion"], emotion} or "calm" in {previous["emotion"], emotion}:
            transition = "soft_expression_change"
            score = 0.75
        else:
            transition = "clear_expression_change"
            score = 0.55

        sequence.append({
            "scene": index,
            "character_id": profile["character_id"],
            "emotion": emotion,
            "pose": pose,
            "gesture": gesture,
            "previous_emotion": previous["emotion"] if previous else None,
            "previous_pose": previous["pose"] if previous else None,
            "transition": transition,
            "continuity_score": score,
            "identity_policy": "same_character_profile",
        })
        previous = {"emotion": emotion, "pose": pose}

    return {
        "module": "NEXORA CHARACTER CONTINUITY ENGINE",
        "version": "6.2",
        "planning_type": "deterministic_sequence_analysis",
        "character_id": profile["character_id"],
        "scene_count": len(sequence),
        "identity_consistent": len({item["character_id"] for item in sequence}) == 1,
        "sequence": sequence,
        "limitation": "continuity_metadata_and_rules_not_learned_visual_identity_tracking",
    }


def validate_character_continuity_plan(plan: dict) -> bool:
    """Validate sequence order, identity stability and supported transitions."""
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA CHARACTER CONTINUITY ENGINE":
        raise ValueError("Le plan de continuité du personnage est invalide.")
    sequence = plan.get("sequence")
    if not isinstance(sequence, list) or not sequence:
        raise ValueError("Le plan de continuité doit contenir une séquence.")
    character_id = plan.get("character_id")
    if not isinstance(character_id, str) or not character_id:
        raise ValueError("L'identité du personnage est absente.")
    allowed = {"opening", "held", "pose_change", "soft_expression_change", "clear_expression_change"}
    for expected, item in enumerate(sequence, start=1):
        if not isinstance(item, dict) or item.get("scene") != expected:
            raise ValueError("L'ordre de continuité des scènes est invalide.")
        if item.get("character_id") != character_id:
            raise ValueError("L'identité du personnage change dans la séquence.")
        if item.get("transition") not in allowed:
            raise ValueError("La transition expressive est invalide.")
        score = item.get("continuity_score")
        if not isinstance(score, (int, float)) or isinstance(score, bool) or not 0 <= score <= 1:
            raise ValueError("Le score de continuité doit être compris entre 0 et 1.")
    if plan.get("scene_count") != len(sequence) or plan.get("identity_consistent") is not True:
        raise ValueError("Les métadonnées de continuité sont incohérentes.")
    return True
