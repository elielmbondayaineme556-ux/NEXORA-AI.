"""NEXORA CHARACTER ART ENGINE V5.6.

Adds deterministic, low-cost finishing details to reusable character sprites.
It preserves the existing character profile and does not generate learned artwork.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

_ALLOWED_MODES = {"cinema_realiste", "manga_animation"}


def create_character_art_plan(character_profile: dict, art_mode: str = "cinema_realiste") -> dict:
    """Describe the character finishing pass without mutating its identity."""
    if not isinstance(character_profile, dict):
        raise TypeError("Le profil du personnage doit être un objet.")
    if not isinstance(character_profile.get("character_id"), str):
        raise ValueError("Le profil doit contenir un identifiant de personnage.")
    if art_mode not in _ALLOWED_MODES:
        raise ValueError("Mode artistique du personnage inconnu.")
    return {
        "module": "NEXORA CHARACTER ART ENGINE",
        "version": "5.6",
        "character_id": character_profile["character_id"],
        "mode": art_mode,
        "details": ["garment_seams", "collar_trim", "sleeve_accents", "facial_finish"],
        "identity_preserved": True,
        "capability": "deterministic_character_sprite_finishing",
        "limitation": "procedural_2d_details_not_a_trained_character_model",
    }


def apply_character_art_details(image: Image.Image, character_profile: dict,
                                art_mode: str = "cinema_realiste") -> Image.Image:
    """Draw restrained clothing and face accents over an existing transparent sprite."""
    create_character_art_plan(character_profile, art_mode)
    if not isinstance(image, Image.Image) or image.mode != "RGBA":
        raise TypeError("Le sprite doit être une image RGBA.")
    width, height = image.size
    scale = min(width / 128.0, height / 160.0)
    x, y = width / 2.0, height * 0.68
    accent = tuple(character_profile["accent_color"])
    suit = tuple(character_profile["suit_color"])
    ink = (28, 34, 48, 210) if art_mode == "manga_animation" else (235, 240, 250, 135)
    draw = ImageDraw.Draw(image, "RGBA")
    line = max(1, round(scale * (2 if art_mode == "manga_animation" else 1)))
    # Clothing panel and collar are deliberately simple, stable geometric details.
    draw.line((x - 8*scale, y - 17*scale, x - 5*scale, y + 10*scale),
              fill=ink, width=line)
    draw.line((x + 8*scale, y - 17*scale, x + 5*scale, y + 10*scale),
              fill=ink, width=line)
    draw.line((x - 6*scale, y - 25*scale, x, y - 19*scale, x + 6*scale, y - 25*scale),
              fill=accent + (230,), width=max(1, round(2*scale)))
    draw.line((x - 15*scale, y - 13*scale, x - 11*scale, y - 8*scale),
              fill=accent + (210,), width=line)
    draw.line((x + 15*scale, y - 13*scale, x + 11*scale, y - 8*scale),
              fill=accent + (210,), width=line)
    # Small face highlights add definition without changing expression geometry.
    if character_profile.get("archetype") != "robot":
        draw.arc((x - 12*scale, y - 57*scale, x + 12*scale, y - 33*scale),
                 205, 335, fill=ink, width=line)
        if art_mode == "manga_animation":
            draw.ellipse((x - 9*scale, y - 47*scale, x - 7*scale, y - 45*scale),
                         fill=(255, 255, 255, 220))
            draw.ellipse((x + 5*scale, y - 47*scale, x + 7*scale, y - 45*scale),
                         fill=(255, 255, 255, 220))
    if art_mode == "manga_animation":
        draw.line((x - 16*scale, y - 27*scale, x + 16*scale, y - 27*scale),
                  fill=ink, width=line)
        draw.line((x - 13*scale, y + 12*scale, x + 13*scale, y + 12*scale),
                  fill=accent + (190,), width=line)
    else:
        draw.line((x - 4*scale, y + 2*scale, x + 4*scale, y + 2*scale),
                  fill=(255, 255, 255, 95), width=line)
    return image
