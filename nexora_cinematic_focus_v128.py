"""NEXORA V12.8: lightweight cinematic focus finish."""
from PIL import Image, ImageFilter

def apply_cinematic_focus(image, scene):
    """Apply mild global sharpening, not depth-aware lens simulation."""
    if not isinstance(image, Image.Image):
        raise TypeError("Image Pillow attendue.")
    if not isinstance(scene, dict):
        raise TypeError("Scene attendue.")
    if image.mode not in ("RGB", "L"):
        return image
    return image.filter(ImageFilter.UnsharpMask(radius=1.2, percent=45, threshold=4))
