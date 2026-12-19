"""V12.6: subtle procedural atmospheric tint for RGB frames (2D prototype)."""
from functools import lru_cache
from PIL import Image


def create_atmosphere_plan(scene):
    if not isinstance(scene, dict):
        raise ValueError("Scène invalide.")
    text = " ".join(str(scene.get(k, "")) for k in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    if any(w in text for w in ("nuit", "night", "nocturne")):
        mood, tint, strength = "night", (35, 53, 90), 0.07
    elif any(w in text for w in ("soleil", "sunset", "coucher", "golden")):
        mood, tint, strength = "warm", (240, 165, 95), 0.06
    elif any(w in text for w in ("brouillard", "fog", "brume", "mist")):
        mood, tint, strength = "mist", (190, 205, 215), 0.09
    else:
        mood, tint, strength = "neutral", (180, 190, 200), 0.015
    return {"version": "12.6", "mood": mood, "tint": tint, "strength": strength}


@lru_cache(maxsize=4)
def _overlay(width, height, tint):
    return Image.new("RGB", (width, height), tint)


def apply_atmosphere_finish(image, plan):
    if image.mode != "RGB" or not isinstance(plan, dict) or plan.get("version") != "12.6":
        raise ValueError("Image ou plan invalide.")
    strength = plan.get("strength")
    tint = plan.get("tint")
    if type(strength) not in (int, float) or not 0 <= strength <= 0.1:
        raise ValueError("Intensité invalide.")
    if not isinstance(tint, (tuple, list)) or len(tint) != 3 or any(
        type(c) is not int or not 0 <= c <= 255 for c in tint
    ):
        raise ValueError("Teinte invalide.")
    return Image.blend(image, _overlay(image.width, image.height, tuple(tint)), strength)
