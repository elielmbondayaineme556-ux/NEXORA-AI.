"""V12.2: gentle, bounded brightness continuity at scene boundaries."""
from PIL import Image, ImageStat

WINDOW = 8


def create_scene_continuity(previous, current):
    """Estimate a small luminance correction from two RGB frames."""
    if previous is None:
        return 0.0
    if previous.mode != "RGB" or current.mode != "RGB" or previous.size != current.size:
        raise ValueError("Images RGB de même taille requises.")
    def luminance(image):
        sample = image.resize((32, 18)).convert("L")
        return ImageStat.Stat(sample).mean[0]
    return max(-6.0, min(6.0, luminance(previous) - luminance(current)))


def apply_scene_continuity(image, correction, frame_index):
    """Fade correction out over the first frames; leave later frames untouched."""
    if image.mode != "RGB" or not -6 <= correction <= 6 or frame_index < 0:
        raise ValueError("Paramètres de continuité invalides.")
    if frame_index >= WINDOW or correction == 0:
        return image
    shift = round(correction * (1 - frame_index / WINDOW))
    lut = [max(0, min(255, i + shift)) for i in range(256)]
    return image.point(lut * 3)
