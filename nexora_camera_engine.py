"""NEXORA CAMERA ENGINE: deterministic camera moves for lightweight video rendering."""

from __future__ import annotations

import math
from PIL import Image


CAMERA_ALIASES = {
    "travelling_lent": "travel_forward",
    "panoramique": "pan_right",
    "suivi_lateral": "pan_left",
    "rapprochement_lent": "zoom_in",
    "plan_fixe": "static",
}
SUPPORTED_MOTIONS = {"static", "zoom_in", "zoom_out", "pan_left", "pan_right",
                     "travel_forward", "travel_backward"}


def normalize_camera_motion(motion: str | None) -> str:
    """Map storyboard camera labels to renderer-supported movements."""
    value = str(motion or "static").strip().lower()
    value = CAMERA_ALIASES.get(value, value)
    return value if value in SUPPORTED_MOTIONS else "static"


def get_camera_transform(motion: str | None, progress: float) -> dict:
    """Return a smooth normalized camera transform for progress in [0, 1]."""
    if isinstance(progress, bool) or not isinstance(progress, (int, float)):
        raise TypeError("La progression caméra doit être numérique.")
    if not math.isfinite(progress) or not 0 <= progress <= 1:
        raise ValueError("La progression caméra doit être comprise entre 0 et 1.")
    move = normalize_camera_motion(motion)
    eased = progress * progress * (3 - 2 * progress)
    scale = 1.0
    offset_x = 0.0
    offset_y = 0.0
    if move == "zoom_in":
        scale = 1.0 + 0.12 * eased
    elif move == "zoom_out":
        scale = 1.12 - 0.12 * eased
    elif move == "travel_forward":
        scale = 1.0 + 0.08 * eased
        offset_x = -10.0 * eased
    elif move == "travel_backward":
        scale = 1.08 - 0.08 * eased
        offset_x = 10.0 * eased
    elif move == "pan_left":
        offset_x = 24.0 * eased
    elif move == "pan_right":
        offset_x = -24.0 * eased
    return {"motion": move, "scale": round(scale, 5),
            "offset_x": round(offset_x, 3), "offset_y": round(offset_y, 3)}


def apply_camera_transform(image: Image.Image, transform: dict) -> Image.Image:
    """Apply a bounded scale/translation while preserving the original frame size."""
    if not isinstance(image, Image.Image):
        raise TypeError("L'image caméra doit être une image Pillow.")
    if not isinstance(transform, dict):
        raise TypeError("La transformation caméra doit être un objet.")
    scale = transform.get("scale", 1.0)
    offset_x = transform.get("offset_x", 0.0)
    offset_y = transform.get("offset_y", 0.0)
    if any(isinstance(value, bool) or not isinstance(value, (int, float))
           or not math.isfinite(value) for value in (scale, offset_x, offset_y)):
        raise ValueError("Transformation caméra invalide.")
    if not 0.85 <= scale <= 1.25 or abs(offset_x) > 80 or abs(offset_y) > 60:
        raise ValueError("Transformation caméra hors limites.")
    width, height = image.size
    if scale == 1.0 and offset_x == 0 and offset_y == 0:
        return image
    scaled_size = (max(1, round(width * scale)), max(1, round(height * scale)))
    resized = image.resize(scaled_size, Image.Resampling.LANCZOS)
    if scale >= 1.0:
        left = max(0, min(resized.width - width, round((resized.width - width) / 2 - offset_x)))
        top = max(0, min(resized.height - height, round((resized.height - height) / 2 - offset_y)))
        return resized.crop((left, top, left + width, top + height))
    canvas = Image.new(image.mode, (width, height), image.getpixel((0, 0)))
    left = round((width - resized.width) / 2 + offset_x)
    top = round((height - resized.height) / 2 + offset_y)
    canvas.paste(resized, (left, top))
    return canvas
