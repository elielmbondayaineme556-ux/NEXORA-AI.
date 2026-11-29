"""NEXORA CHARACTER ENGINE: lightweight recurring 2D characters."""
from __future__ import annotations
import hashlib
import math
from PIL import ImageDraw


def create_character_profile(scenes: list[dict]) -> dict:
    """Create one stable character profile shared by every scene in a video."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Une liste de scènes est nécessaire.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène doit être un objet.")
    description = " ".join(
        str(scene.get(key, "")) for scene in scenes
        for key in ("title", "story_beat", "visual_prompt", "visual_direction")
    ).lower()
    if any(word in description for word in ("robot", "androïde", "android", "machine")):
        archetype, label = "robot", "Compagnon robot"
    elif any(word in description for word in (
        "exploratrice", "explorateur", "astronaute", "voyageuse",
        "voyageur", "aventurière", "aventurier", "pilote"
    )):
        archetype, label = "explorer", "Explorateur"
    else:
        archetype, label = "protagonist", "Personnage principal"
    digest = hashlib.sha256(description.encode("utf-8")).digest()
    suit = (70 + digest[0] % 100, 95 + digest[1] % 100, 135 + digest[2] % 100)
    accent = (150 + digest[3] % 100, 150 + digest[4] % 100, 170 + digest[5] % 80)
    return {
        "character_id": hashlib.sha256((archetype + description).encode("utf-8")).hexdigest()[:12],
        "archetype": archetype, "label": label,
        "suit_color": suit, "accent_color": accent,
        "consistency": "same_profile_all_scenes",
    }


def draw_character(draw: ImageDraw.ImageDraw, profile: dict, x: int, y: int,
                   scale: float = 1.0, progress: float = 0.0) -> None:
    """Draw a small illustrated character with a subtle walking motion."""
    if not isinstance(profile, dict) or profile.get("archetype") not in {
        "robot", "explorer", "protagonist"
    }:
        raise ValueError("Profil de personnage NEXORA invalide.")
    if scale <= 0:
        raise ValueError("L'échelle doit être positive.")
    suit, accent = tuple(profile["suit_color"]), tuple(profile["accent_color"])
    bob = int(3 * math.sin(progress * math.tau))
    y += bob
    if profile["archetype"] == "robot":
        draw.rounded_rectangle((x - 20*scale, y - 55*scale, x + 20*scale, y - 17*scale),
                               radius=max(2, int(7*scale)), fill=accent + (255,))
        draw.rectangle((x - 11*scale, y - 40*scale, x - 5*scale, y - 34*scale),
                       fill=(20, 28, 45, 255))
        draw.rectangle((x + 5*scale, y - 40*scale, x + 11*scale, y - 34*scale),
                       fill=(20, 28, 45, 255))
    else:
        draw.ellipse((x - 15*scale, y - 58*scale, x + 15*scale, y - 28*scale),
                     fill=accent + (255,), outline=(235, 240, 255, 255),
                     width=max(1, int(2*scale)))
        if profile["archetype"] == "explorer":
            draw.arc((x - 18*scale, y - 61*scale, x + 18*scale, y - 25*scale),
                     180, 360, fill=(235, 240, 255, 255), width=max(2, int(3*scale)))
        draw.rounded_rectangle((x - 17*scale, y - 28*scale, x + 17*scale, y + 15*scale),
                               radius=max(2, int(7*scale)), fill=suit + (255,))
        if profile["archetype"] == "explorer":
            draw.rounded_rectangle((x + 13*scale, y - 22*scale, x + 23*scale, y + 10*scale),
                                   radius=max(2, int(3*scale)), fill=accent + (255,))
    limb = max(2, int(5*scale))
    stride = int(5*scale * math.sin(progress * math.tau))
    draw.line((x - 9*scale, y + 12*scale, x - 12*scale - stride, y + 35*scale),
              fill=suit + (255,), width=limb)
    draw.line((x + 9*scale, y + 12*scale, x + 12*scale + stride, y + 35*scale),
              fill=suit + (255,), width=limb)
    draw.line((x - 14*scale, y - 18*scale, x - 25*scale, y - 2*scale),
              fill=accent + (255,), width=limb)
    draw.line((x + 14*scale, y - 18*scale, x + 25*scale, y - 2*scale),
              fill=accent + (255,), width=limb)
