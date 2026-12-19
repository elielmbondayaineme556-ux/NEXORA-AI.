"""NEXORA V12.9: lightweight, approximate depth of field."""
from PIL import Image, ImageFilter

def apply_depth_of_field(image, scene):
    """Soften the upper background region; this is not semantic segmentation."""
    if not isinstance(image, Image.Image):
        raise TypeError("Image Pillow attendue.")
    if not isinstance(scene, dict):
        raise TypeError("Scene attendue.")
    if image.mode != "RGB" or min(image.size) < 8:
        return image
    width, height = image.size
    # A small mask keeps the effect inexpensive; foreground stays sharp.
    mask = Image.new("L", (1, 64))
    mask.putdata([round(75 * max(0.0, 1.0 - y / 38.0)) for y in range(64)])
    mask = mask.resize((width, height), Image.Resampling.BILINEAR)
    softened = image.filter(ImageFilter.GaussianBlur(radius=1.5))
    return Image.composite(softened, image, mask)
