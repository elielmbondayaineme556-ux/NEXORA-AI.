"""NEXORA MULTI-CHARACTER SCENE RENDERER V7.1.

Creates a deterministic screen layout for multiple procedural 2D characters.
"""
from __future__ import annotations


def create_multi_character_layout(scene: dict, performance_plan: dict,
                                  width: int = 640, height: int = 360) -> list:
    """Return stable, separated character placements for a scene cast."""
    if not isinstance(scene, dict) or not isinstance(performance_plan, dict):
        raise TypeError("La scène et le plan de performance doivent être des objets.")
    actors = performance_plan.get("actors", [])
    if not isinstance(actors, list) or not 2 <= len(actors) <= 8:
        return []
    if not isinstance(width, int) or not isinstance(height, int) or width < 240 or height < 180:
        raise ValueError("Dimensions de rendu invalides.")
    source = scene.get("characters", scene.get("cast", []))
    if isinstance(source, int):
        source = [{"name": f"character_{i + 1}"} for i in range(max(0, min(source, 8)))]
    if not isinstance(source, (list, tuple)):
        source = []
    descriptors = {}
    for index, item in enumerate(source[:8]):
        if isinstance(item, str):
            name, description = item.strip(), item
        elif isinstance(item, dict):
            name = str(item.get("name", item.get("id", f"character_{index + 1}"))).strip()
            description = str(item.get("description", item.get("visual_description", item.get("appearance", name))))
        else:
            continue
        if name:
            descriptors[name] = description
    count = len(actors)
    if count == 2:
        xs = [round(width * 0.33), round(width * 0.67)]
    else:
        margin = max(48, round(width * (0.12 if count <= 4 else 0.09)))
        xs = [round(margin + i * (width - 2 * margin) / (count - 1))
              for i in range(count)]
    scale = 0.82 if count <= 3 else 0.68 if count <= 5 else 0.56
    baseline = min(height - 145, round(height * 0.49))
    return [{
        "character_id": actor["character_id"],
        "description": descriptors.get(actor["character_id"], actor["character_id"]),
        "x": xs[index], "y": baseline, "scale": scale,
        "emotion": actor.get("emotion", "neutral"),
        "role": actor.get("role", "observer"),
        "gaze_target": actor.get("gaze_target", "forward"),
    } for index, actor in enumerate(actors)]
