"""NEXORA RENDER: prepares a timeline manifest for a future video renderer.

This module creates metadata only. It does not generate or encode video.
"""


def create_render_manifest(plan: dict, motion_plan: list[dict], output_format: str = "mp4") -> dict:
    """Combine storyboard and motion instructions into a chronological manifest."""
    if not isinstance(plan, dict):
        raise TypeError("Le plan de scènes doit être un objet.")
    if not isinstance(motion_plan, list):
        raise TypeError("Le plan de mouvement doit être une liste.")
    if output_format not in {"mp4", "webm"}:
        raise ValueError("Format de sortie non pris en charge.")

    scenes = plan.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Le storyboard doit contenir au moins une scène.")
    if len(scenes) != len(motion_plan):
        raise ValueError("Chaque scène doit avoir une consigne de mouvement.")

    timeline = []
    cursor = 0

    for scene, motion in zip(scenes, motion_plan):
        if not isinstance(scene, dict) or not isinstance(motion, dict):
            raise TypeError("Chaque scène et mouvement doit être un objet.")
        duration = scene.get("duration_seconds", 5)
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0:
            raise ValueError("La durée de chaque scène doit être un nombre positif.")

        start = cursor
        end = start + duration
        timeline.append({
            "scene": scene.get("scene", len(timeline) + 1),
            "title": scene.get("title", "Scène"),
            "start_seconds": start,
            "end_seconds": end,
            "duration_seconds": duration,
            "visual_prompt": scene.get("story_beat", ""),
            "visual_direction": scene.get("visual_direction", ""),
            "camera_suggestion": scene.get("camera_suggestion", ""),
            "camera_motion": motion.get("camera_motion", ""),
            "subject_motion": motion.get("subject_motion", ""),
            "motion_description": motion.get("description", ""),
            "transition": scene.get("transition", "crossfade"),
            "transition_to_next": scene.get("transition_to_next", "crossfade"),
            "world_design": dict(scene.get("world_design", {})) if isinstance(scene.get("world_design"), dict) else {},
            "asset_ids": list(scene.get("asset_ids", [])) if isinstance(scene.get("asset_ids"), list) else [],
            "asset_refs": [dict(asset) for asset in scene.get("asset_refs", []) if isinstance(asset, dict)] if isinstance(scene.get("asset_refs"), list) else []
        })
        cursor = end

    return {
        "project": "NEXORA AI",
        "manifest_version": "0.1",
        "render_status": "not_rendered",
        "output": {"format": output_format, "file": None},
        "duration_seconds": cursor,
        "scene_count": len(timeline),
        "timeline": timeline,
        "note": "Manifeste de préparation uniquement : aucun fichier vidéo n'a été rendu."
    }
