"""V12.4: subtle procedural 2D lighting finish, not a 3D lighting model."""
from functools import lru_cache
from PIL import Image, ImageChops


def create_lighting_finish_plan(scene):
    if not isinstance(scene, dict):
        raise ValueError("Scène invalide.")
    text = " ".join(str(scene.get(k, "")) for k in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    if any(word in text for word in ("nuit", "night", "nocturne")):
        return {"version": "12.4", "mode": "night", "strength": 0.09}
    if any(word in text for word in ("soleil", "sunset", "sunlight")):
        return {"version": "12.4", "mode": "sun", "strength": 0.06}
    return {"version": "12.4", "mode": "neutral", "strength": 0.0}


@lru_cache(maxsize=4)
def _light_mask(width, height, strength):
    small = Image.new("L", (64, 36))
    small.putdata([round(255 * (1 - strength * (x / 63) ** 2))
                   for y in range(36) for x in range(64)])
    return small.resize((width, height), Image.Resampling.BILINEAR)


def apply_lighting_finish(image, plan):
    if image.mode != "RGB" or not isinstance(plan, dict) or plan.get("version") != "12.4":
        raise ValueError("Image ou plan invalide.")
    strength = plan.get("strength")
    if type(strength) not in (int, float) or not 0 <= strength <= 0.1:
        raise ValueError("Intensité invalide.")
    if strength == 0:
        return image
    mask = _light_mask(image.width, image.height, strength)
    return ImageChops.multiply(image, mask.convert("RGB"))
