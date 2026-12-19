"""V13.2: bounded RGB balance across scene boundaries (procedural)."""
from PIL import ImageStat

WINDOW = 6
MAX_SHIFT = 4

def create_visual_balance(previous, current):
    """Estimate small channel offsets; do not override intentional scene changes."""
    if current.mode != "RGB":
        raise ValueError("Image RGB requise.")
    if previous is None:
        return (0, 0, 0)
    if previous.mode != "RGB" or previous.size != current.size:
        raise ValueError("Images RGB de même taille requises.")
    def means(im):
        return ImageStat.Stat(im.resize((32, 18))).mean
    a, b = means(previous), means(current)
    delta = [a[i] - b[i] for i in range(3)]
    # Remove common brightness shift: V12.2 already handles luminance.
    common = sum(delta) / 3
    return tuple(max(-MAX_SHIFT, min(MAX_SHIFT, round(d - common))) for d in delta)

def apply_visual_balance(image, offsets, frame_index):
    if image.mode != "RGB" or frame_index < 0 or len(offsets) != 3:
        raise ValueError("Paramètres invalides.")
    if any(not isinstance(v, int) or abs(v) > MAX_SHIFT for v in offsets):
        raise ValueError("Correction hors limites.")
    if frame_index >= WINDOW or not any(offsets):
        return image
    strength = 1 - frame_index / WINDOW
    lut = [max(0, min(255, i + round(offset * strength)))
           for offset in offsets for i in range(256)]
    return image.point(lut)
