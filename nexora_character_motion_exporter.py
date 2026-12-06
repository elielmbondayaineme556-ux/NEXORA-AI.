"""NEXORA CHARACTER MOTION EXPORTER V4.9.

Creates lightweight, deterministic PNG frame sequences for planned character motions.
This is procedural 2D animation, not a trained motion model.
"""
from __future__ import annotations

from io import BytesIO
import json
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image

from nexora_character_asset_generator import generate_character_sprite

_FRAME_PROGRESS = (0.0, 0.33, 0.66, 1.0)
_SAFE_ID = re.compile(r"[^a-zA-Z0-9_-]+")


def create_character_motion_archive(character_profile: dict, scenes: list[dict],
                                     visual_style: str = "cosmic") -> bytes:
    """Return a ZIP containing four RGBA PNG frames for each planned scene."""
    if not isinstance(character_profile, dict):
        raise TypeError("Le profil du personnage doit être un objet.")
    if not isinstance(scenes, list) or not scenes or len(scenes) > 5:
        raise ValueError("Il faut fournir entre une et cinq scènes.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène doit être un objet.")
    raw_id = str(character_profile.get("character_id") or "character")
    safe_id = _SAFE_ID.sub("_", raw_id).strip("_-")[:48] or "character"
    manifest_scenes = []
    frames = []
    for scene_index, scene in enumerate(scenes, start=1):
        from nexora_character_engine import get_scene_emotion_plan
        plan = get_scene_emotion_plan(scene)
        pose, expression = plan["pose"], plan["emotion"]
        frame_names = []
        for frame_index, progress in enumerate(_FRAME_PROGRESS):
            sprite = generate_character_sprite(
                character_profile, pose=pose, expression=expression,
                visual_style=visual_style, progress=progress,
            )
            filename = f"{safe_id}_scene_{scene_index:02d}_frame_{frame_index:02d}.png"
            buffer = BytesIO()
            sprite.save(buffer, format="PNG", optimize=True)
            frames.append((filename, buffer.getvalue()))
            frame_names.append(filename)
        manifest_scenes.append({
            "scene": scene_index, "pose": pose, "expression": expression,
            "frame_count": len(frame_names), "progress": list(_FRAME_PROGRESS),
            "frames": frame_names,
        })
    manifest = {
        "project": "NEXORA AI", "module": "NEXORA CHARACTER MOTION EXPORTER",
        "version": "4.9", "character_id": raw_id, "safe_character_id": safe_id,
        "visual_style": visual_style, "scene_count": len(scenes),
        "frame_count": len(frames), "frames_per_scene": len(_FRAME_PROGRESS),
        "format": "PNG", "mode": "RGBA", "scenes": manifest_scenes,
        "capability": "deterministic_reusable_2d_character_motion_frames",
        "limitation": "procedural_2d_frames_not_a_trained_motion_or_video_model",
    }
    archive_buffer = BytesIO()
    with ZipFile(archive_buffer, "w", compression=ZIP_DEFLATED) as archive:
        for filename, data in frames:
            info = ZipInfo(filename)
            info.date_time = (2020, 1, 1, 0, 0, 0)
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, data)
        info = ZipInfo("motion_manifest.json")
        info.date_time = (2020, 1, 1, 0, 0, 0)
        info.compress_type = ZIP_DEFLATED
        archive.writestr(info, json.dumps(
            manifest, ensure_ascii=False, sort_keys=True, indent=2
        ).encode("utf-8"))
    return archive_buffer.getvalue()
