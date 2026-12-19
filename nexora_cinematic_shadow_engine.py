"""V12.5: procedural 2D edge shading, not physical 3D shadows."""
from functools import lru_cache
from PIL import Image, ImageChops


def create_shadow_plan(scene):
    if not isinstance(scene, dict):
        raise ValueError("Scène invalide.")
    text = " ".join(str(scene.get(k, "")) for k in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    strength = 0.08 if any(w in text for w in ("nuit", "night", "nocturne")) else 0.035
    return {"version": "12.5", "strength": strength}


@lru_cache(maxsize=4)
def _shadow_mask(width, height, strength):
    small = Image.new("L", (64, 36))
    small.putdata([round(255 * (1 - strength * (y / 35) ** 2))
                   for y in range(36) for x in range(64)])
    return small.resize((width, height), Image.Resampling.BILINEAR)


def apply_shadow_finish(image, plan):
    if image.mode != "RGB" or not isinstance(plan, dict) or plan.get("version") != "12.5":
        raise ValueError("Image ou plan invalide.")
    strength = plan.get("strength")
    if type(strength) not in (int, float) or not 0 <= strength <= 0.1:
        raise ValueError("Intensité invalide.")
    return ImageChops.multiply(image, _shadow_mask(image.width, image.height, strength).convert("RGB"))
