"""NEXORA CHARACTER SCENE PERFORMANCE ENGINE V7.0.

Coordinates dialogue turns and non-violent expressive reactions across a scene cast.
This is a deterministic 2D acting planner, not multi-character 3D animation.
"""
from __future__ import annotations

VALID_EMOTIONS = {"neutral", "happy", "surprised", "concerned", "curious", "determined", "calm"}


def _cast_from_scene(scene: dict, characters=None) -> list:
    source = characters
    if source is None:
        source = scene.get("characters", scene.get("cast", []))
    if isinstance(source, int):
        source = [{"name": f"character_{i + 1}"} for i in range(max(0, min(source, 8)))]
    if not isinstance(source, (list, tuple)):
        source = []
    cast = []
    seen = set()
    for index, item in enumerate(source[:8]):
        if isinstance(item, str):
            name, emotion = item.strip(), "neutral"
        elif isinstance(item, dict):
            name = str(item.get("name", item.get("id", f"character_{index + 1}"))).strip()
            emotion = item.get("emotion", "neutral")
        else:
            continue
        if not name:
            name = f"character_{index + 1}"
        if name in seen:
            name = f"{name}_{index + 1}"
        seen.add(name)
        if emotion not in VALID_EMOTIONS:
            emotion = "neutral"
        cast.append({"id": name, "emotion": emotion})
    return cast


def create_scene_performance_plan(scene: dict, progress: float = 0.0,
                                  characters=None) -> dict:
    """Create coordinated speaker/listener cues for up to eight scene characters."""
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un dictionnaire.")
    if not isinstance(progress, (int, float)) or isinstance(progress, bool):
        raise TypeError("La progression doit être numérique.")
    progress = min(1.0, max(0.0, float(progress)))
    cast = _cast_from_scene(scene, characters)
    speaker_name = scene.get("speaker")
    speaker_index = next(
        (i for i, person in enumerate(cast) if person["id"] == speaker_name), 0
    ) if cast else None
    phase = "opening" if progress < 0.25 else (
        "exchange" if progress < 0.72 else "response"
    )
    actors = []
    for index, person in enumerate(cast):
        is_speaker = index == speaker_index and phase != "response"
        if len(cast) == 1:
            role, gaze, reaction = "solo", "forward", "expressive"
        elif is_speaker:
            role, gaze, reaction = "speaker", "toward_partner", "speaking"
        elif index == (speaker_index + 1) % len(cast):
            role, gaze, reaction = "listener", "toward_speaker", (
                "attentive" if phase != "response" else "responding"
            )
        else:
            role, gaze, reaction = "observer", "toward_group", "subtle_reaction"
        actors.append({
            "character_id": person["id"],
            "role": role,
            "emotion": person["emotion"],
            "gaze_target": gaze,
            "reaction": reaction,
            "gesture_intensity": round(
                (0.72 if role == "speaker" else 0.42 if role == "listener" else 0.22)
                * (0.75 if phase == "opening" else 1.0 if phase == "exchange" else 0.82), 4
            ),
            "turn_weight": 1.0 if role == "speaker" else 0.55 if role == "listener" else 0.2,
        })
    plan = {
        "version": "7.0",
        "module": "NEXORA CHARACTER SCENE PERFORMANCE ENGINE",
        "progress": round(progress, 4),
        "phase": phase,
        "cast_size": len(actors),
        "speaker_id": cast[speaker_index]["id"] if speaker_index is not None else None,
        "actors": actors,
        "coordination": "dialogue_turns_and_reactive_listening",
    }
    if not validate_scene_performance_plan(plan):
        raise ValueError("Plan de jeu de scène invalide.")
    return plan


def validate_scene_performance_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "7.0":
        return False
    if plan.get("phase") not in {"opening", "exchange", "response"}:
        return False
    actors = plan.get("actors")
    if not isinstance(actors, list) or len(actors) > 8:
        return False
    if plan.get("cast_size") != len(actors):
        return False
    ids = set()
    for actor in actors:
        if not isinstance(actor, dict):
            return False
        character_id = actor.get("character_id")
        if not isinstance(character_id, str) or not character_id or character_id in ids:
            return False
        ids.add(character_id)
        if actor.get("role") not in {"solo", "speaker", "listener", "observer"}:
            return False
        if actor.get("gaze_target") not in {"forward", "toward_partner", "toward_speaker", "toward_group"}:
            return False
        if actor.get("reaction") not in {"expressive", "speaking", "attentive", "responding", "subtle_reaction"}:
            return False
        for key in ("gesture_intensity", "turn_weight"):
            value = actor.get(key)
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 1:
                return False
    return True
