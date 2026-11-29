"""NEXORA TRANSITION ENGINE: lightweight transitions between rendered scenes."""
from __future__ import annotations
from PIL import Image, ImageDraw

SUPPORTED_TRANSITIONS = {"cut", "crossfade", "fade", "wipe_left", "wipe_right", "slide_left", "slide_right"}

def normalize_transition(name: str | None) -> str:
    value = str(name or "crossfade").strip().lower()
    aliases = {"fondu": "crossfade", "fondu_enchaine": "crossfade", "fondu_noir": "fade",
               "glissement_gauche": "slide_left", "glissement_droite": "slide_right",
               "balayage_gauche": "wipe_left", "balayage_droite": "wipe_right"}
    value = aliases.get(value, value)
    return value if value in SUPPORTED_TRANSITIONS else "crossfade"

def apply_transition(previous: Image.Image | None, current: Image.Image,
                     transition: str | None, progress: float) -> Image.Image:
    """Blend or reveal the incoming frame while keeping its exact dimensions."""
    if not isinstance(current, Image.Image):
        raise TypeError("L'image entrante doit être une image Pillow.")
    if previous is not None and (not isinstance(previous, Image.Image) or previous.size != current.size or previous.mode != current.mode):
        raise ValueError("Les images de transition doivent avoir le même format.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)):
        raise TypeError("La progression de transition doit être numérique.")
    if not 0 <= progress <= 1:
        raise ValueError("La progression de transition doit être comprise entre 0 et 1.")
    kind = normalize_transition(transition)
    if previous is None or kind == "cut" or progress >= 1:
        return current
    if progress <= 0:
        return previous
    width, height = current.size
    if kind == "crossfade":
        return Image.blend(previous, current, float(progress))
    if kind == "fade":
        incoming = Image.blend(Image.new(current.mode, current.size, (0, 0, 0)), current, float(progress))
        return Image.blend(previous, incoming, float(progress))
    if kind.startswith("wipe"):
        reveal = Image.new("L", current.size, 0)
        draw = ImageDraw.Draw(reveal)
        extent = round(width * progress)
        if kind == "wipe_left":
            draw.rectangle((0, 0, extent, height), fill=255)
        else:
            draw.rectangle((width - extent, 0, width, height), fill=255)
        return Image.composite(current, previous, reveal)
    offset = round(width * (1.0 - progress))
    canvas = previous.copy()
    if kind == "slide_left":
        canvas.paste(current.crop((offset, 0, width, height)), (0, 0))
        canvas.paste(current.crop((0, 0, offset, height)), (width - offset, 0))
    else:
        canvas.paste(current.crop((0, 0, width - offset, height)), (offset, 0))
        canvas.paste(current.crop((width - offset, 0, width, height)), (0, 0))
    return canvas

def apply_fade_out(image: Image.Image, frame_index: int, frames_in_scene: int,
                   transition_frames: int = 3) -> Image.Image:
    """Fade the final scene to black without altering frame dimensions."""
    if frames_in_scene <= 0 or transition_frames <= 0:
        raise ValueError("Les paramètres du fondu doivent être positifs.")
    opacity = min(1.0, max(0.0, (frames_in_scene - frame_index - 1) / transition_frames))
    if opacity >= 1.0:
        return image
    return Image.blend(Image.new(image.mode, image.size, (0, 0, 0)), image, opacity)
