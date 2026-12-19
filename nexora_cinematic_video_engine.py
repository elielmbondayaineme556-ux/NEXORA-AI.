"""V12.0: lightweight, deterministic cinematic shot finishing."""
from functools import lru_cache
from PIL import Image, ImageChops


def create_cinematic_finish_plan(scene):
    if not isinstance(scene, dict):
        raise ValueError("Scène invalide.")
    style = str(scene.get("style", "")).lower()
    strength = 0.10 if "anime" in style else 0.16
    return {"version": "12.0", "strength": strength}


@lru_cache(maxsize=8)
def _mask(width, height, strength):
    # Generate a small radial mask once, then resize for each output size.
    small = Image.new("L", (64, 36))
    pixels = []
    for y in range(36):
        for x in range(64):
            radius = ((x - 31.5) / 31.5) ** 2 + ((y - 17.5) / 17.5) ** 2
            shade = 1 - strength * max(0, (radius - 0.35) / 1.65)
            pixels.append(round(255 * shade))
    small.putdata(pixels)
    return small.resize((width, height), Image.Resampling.BILINEAR)


def apply_cinematic_finish(image, plan):
    if not isinstance(plan, dict) or plan.get("version") != "12.0":
        raise ValueError("Plan de finition invalide.")
    strength = plan.get("strength")
    if type(strength) not in (float, int) or not 0 <= strength <= 0.2:
        raise ValueError("Intensité invalide.")
    if image.mode != "RGB":
        raise ValueError("Image RGB requise.")
    mask = _mask(image.width, image.height, strength)
    return ImageChops.multiply(image, mask.convert("RGB"))
