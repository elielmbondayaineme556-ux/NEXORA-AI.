"""NEXORA CHARACTER ASSET GENERATOR V4.6.

Builds reusable deterministic RGBA character sprites from the existing NEXORA
character profile and renderer. This is procedural 2D artwork, not a trained model.
"""
from __future__ import annotations

import math
from PIL import Image, ImageDraw

from nexora_character_engine import (
    draw_character,
    get_scene_emotion_plan,
)
from nexora_character_style_engine import get_character_style_profile
from nexora_character_art_engine import apply_character_art_details, create_character_art_plan


_ALLOWED_POSES = {"standing", "walking", "pointing", "celebrating"}
_ALLOWED_EXPRESSIONS = {
    "neutral", "happy", "surprised", "concerned",
    "curious", "determined", "calm",
}


def generate_character_sprite(
    character_profile: dict,
    pose: str = "standing",
    expression: str = "neutral",
    visual_style: str = "cosmic",
    size: tuple[int, int] = (128, 160),
    progress: float = 0.0,
    art_mode: str = "cinema_realiste",
    mouth_opening: float = 0.0,
    mouth_shape: str = "closed",
) -> Image.Image:
    """Return one transparent reusable sprite while preserving character identity."""
    if not isinstance(character_profile, dict):
        raise TypeError("Le profil du personnage doit être un objet.")
    if pose not in _ALLOWED_POSES:
        raise ValueError("Pose de personnage inconnue.")
    if expression not in _ALLOWED_EXPRESSIONS:
        raise ValueError("Expression de personnage inconnue.")
    if (not isinstance(size, (tuple, list)) or len(size) != 2
            or any(not isinstance(v, int) or isinstance(v, bool)
                   or not 64 <= v <= 512 for v in size)):
        raise ValueError("La taille doit contenir deux entiers entre 64 et 512.")

    if (not isinstance(progress, (int, float)) or isinstance(progress, bool)
            or not math.isfinite(progress) or not 0.0 <= progress <= 1.0):
        raise ValueError("La progression doit être comprise entre 0 et 1.")

    styled = get_character_style_profile(character_profile, visual_style)
    width, height = size
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image, "RGBA")
    draw_character(
        draw, styled, width // 2, round(height * 0.68),
        scale=min(width / 128, height / 160), progress=float(progress),
        expression=expression, pose=pose,
        mouth_opening=mouth_opening, mouth_shape=mouth_shape,
    )
    apply_character_art_details(image, styled, art_mode)
    return image


def generate_character_sprite_set(
    character_profile: dict,
    scenes: list[dict] | None = None,
    visual_style: str = "cosmic",
    size: tuple[int, int] = (128, 160),
    art_mode: str = "cinema_realiste",
) -> dict:
    """Create deduplicated pose/expression sprites for a character's scenes."""
    if not isinstance(character_profile, dict):
        raise TypeError("Le profil du personnage doit être un objet.")
    if scenes is None:
        scenes = []
    if not isinstance(scenes, list) or any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Les scènes doivent être une liste d'objets.")
    if len(scenes) > 5:
        raise ValueError("Un jeu de sprites accepte au maximum cinq scènes.")

    variants = {}
    for scene in scenes:
        plan = get_scene_emotion_plan(scene)
        pose = plan["pose"]
        expression = plan["emotion"]
        key = f"{pose}_{expression}"
        if key not in variants:
            variants[key] = generate_character_sprite(
                character_profile, pose, expression, visual_style, size, art_mode=art_mode
            )

    if not variants:
        variants["standing_neutral"] = generate_character_sprite(
            character_profile, visual_style=visual_style, size=size, art_mode=art_mode
        )

    return {
        "module": "NEXORA CHARACTER ASSET GENERATOR",
        "version": "4.6",
        "character_id": character_profile.get("character_id"),
        "visual_style": visual_style,
        "art_direction": create_character_art_plan(character_profile, art_mode),
        "identity_preserved": True,
        "sprite_count": len(variants),
        "sprites": variants,
        "sprite_assets": [
            {"sprite_id": f"{character_profile.get('character_id')}:{key}",
             "pose": key.rsplit("_", 1)[0],
             "expression": key.rsplit("_", 1)[1],
             "format": "RGBA", "transparent_background": True}
            for key in variants
        ],
        "identity_policy": "stable_character_id_and_profile_across_all_sprite_variants",
        "capability": "reusable_procedural_2d_character_pose_expression_sprites",
        "limitation": "procedural_2d_sprites_not_a_trained_character_generation_model",
    }
