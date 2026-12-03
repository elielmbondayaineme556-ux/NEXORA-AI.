"""NEXORA IMAGE ASSET GENERATOR V4.2.

Creates small deterministic RGBA illustrations from NEXORA's typed asset references.
This is procedural 2D artwork, not a trained image-generation model.
"""
from __future__ import annotations

import hashlib
from functools import lru_cache

from PIL import Image, ImageDraw
from nexora_image_variation_engine import get_asset_variation_plan


_ALLOWED_CATEGORIES = {"background", "prop", "character"}


def _validate_size(size):
    if (not isinstance(size, (tuple, list)) or len(size) != 2
            or any(not isinstance(value, int) or isinstance(value, bool)
                   or value < 16 or value > 512 for value in size)):
        raise ValueError("La taille d'image doit contenir deux entiers entre 16 et 512.")
    return int(size[0]), int(size[1])


def _palette(asset_id, variation_index=0):
    digest = hashlib.sha256(f"{asset_id}:{variation_index}".encode("utf-8")).digest()
    base = tuple(65 + digest[index] % 150 for index in range(3))
    light = tuple(min(255, value + 65) for value in base)
    dark = tuple(max(0, value - 35) for value in base)
    return base, light, dark


@lru_cache(maxsize=128)
def _cached_asset(asset_id, category, name, width, height, variation_index):
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image, "RGBA")
    base, light, dark = _palette(asset_id, variation_index)
    label = name.lower()
    margin = max(3, min(width, height) // 12)
    cx, cy = width // 2, height // 2

    if category == "character":
        head = max(5, min(width, height) // 7)
        draw.ellipse((cx-head, margin, cx+head, margin+2*head),
                     fill=(238, 190, 150, 255), outline=dark+(255,), width=2)
        draw.rounded_rectangle((cx-width//5, margin+2*head,
                                cx+width//5, height-margin),
                               radius=max(3, width//12), fill=base+(255,),
                               outline=light+(255,), width=2)
        draw.line((cx-width//5, cy, margin, height-margin),
                  fill=dark+(255,), width=max(2, width//18))
        draw.line((cx+width//5, cy, width-margin, height-margin),
                  fill=dark+(255,), width=max(2, width//18))
    elif category == "background":
        draw.rectangle((0, height//2, width, height), fill=dark+(175,))
        draw.ellipse((width//2, margin, width-margin, height//2+margin),
                     fill=light+(130,))
        draw.polygon([(0, height*2//3), (width//3, height//3),
                      (width*2//3, height*2//3), (width, height//2),
                      (width, height), (0, height)], fill=base+(180,))
        for x in range(margin, width, max(8, width//5)):
            draw.ellipse((x, margin, x+2, margin+2), fill=light+(220,))
    elif any(word in label for word in ("carte", "livre", "carnet", "book")):
        draw.rounded_rectangle((margin, margin, width-margin, height-margin),
                               radius=max(2, width//16), fill=(190, 151, 100, 255),
                               outline=light+(255,), width=2)
        draw.line((cx, margin+3, cx, height-margin-3), fill=dark+(255,), width=2)
        for row in range(3):
            y = margin + height//4 + row*max(4, height//8)
            draw.line((margin+5, y, cx-3, y), fill=dark+(210,), width=1)
    elif any(word in label for word in ("cristal", "gemme", "crystal")):
        draw.polygon([(cx, margin), (width-margin, cy), (cx, height-margin),
                      (margin, cy)], fill=base+(240,), outline=light+(255,))
        draw.polygon([(cx, margin), (cx, height-margin), (margin, cy)],
                     fill=light+(170,))
    elif any(word in label for word in ("cle", "clé", "key")):
        radius = max(4, width//7)
        draw.ellipse((margin, cy-radius, margin+2*radius, cy+radius),
                     outline=(235, 205, 125, 255), width=max(3, width//12))
        draw.line((margin+2*radius, cy, width-margin, cy),
                  fill=(235, 205, 125, 255), width=max(3, width//12))
        draw.line((width-margin-5, cy, width-margin-5, cy+height//6),
                  fill=(235, 205, 125, 255), width=2)
    elif "fleur" in label or "flower" in label:
        radius = max(4, width//8)
        for dx, dy in ((0, -radius), (radius, 0), (0, radius), (-radius, 0)):
            draw.ellipse((cx+dx-radius, cy+dy-radius, cx+dx+radius, cy+dy+radius),
                         fill=(225, 125, 165, 245))
        draw.ellipse((cx-radius//2, cy-radius//2, cx+radius//2, cy+radius//2),
                     fill=(255, 218, 110, 255))
        draw.line((cx, cy+radius, cx, height-margin), fill=(95, 175, 105, 255), width=3)
    elif "lampe" in label or "lumiere" in label or "lumière" in label:
        draw.ellipse((cx-width//5, margin, cx+width//5, cy+height//8),
                     fill=(255, 218, 130, 235), outline=light+(255,), width=2)
        draw.line((cx, cy+height//8, cx, height-margin), fill=base+(255,), width=4)
        draw.line((cx-width//5, height-margin, cx+width//5, height-margin),
                  fill=dark+(255,), width=3)
    else:
        draw.ellipse((margin, margin, width-margin, height-margin),
                     fill=base+(220,), outline=light+(255,), width=2)
        draw.ellipse((cx-width//8, cy-height//8, cx+width//8, cy+height//8),
                     fill=light+(220,))
    # A tiny palette marker makes every category visibly reflect its variation.
    marker_radius = max(2, min(width, height) // 18)
    marker_x = margin + marker_radius + (variation_index * 7) % max(
        1, width - 2 * (margin + marker_radius)
    )
    marker_y = margin + marker_radius
    draw.ellipse((marker_x - marker_radius, marker_y - marker_radius,
                  marker_x + marker_radius, marker_y + marker_radius),
                 fill=light + (235,), outline=dark + (255,), width=1)
    return image


def generate_asset_image(asset_ref, size=(96, 96), variation_index=0):
    """Generate one reusable transparent illustration from a typed asset reference."""
    if not isinstance(asset_ref, dict):
        raise TypeError("La référence d'asset doit être un objet.")
    asset_id = asset_ref.get("asset_id")
    category = asset_ref.get("category")
    name = asset_ref.get("name", "asset")
    if not isinstance(asset_id, str) or not asset_id.strip():
        raise ValueError("L'identifiant de l'asset est invalide.")
    if category not in _ALLOWED_CATEGORIES:
        raise ValueError("La catégorie de l'asset est inconnue.")
    if not isinstance(name, str):
        raise TypeError("Le nom de l'asset doit être un texte.")
    width, height = _validate_size(size)
    variation = get_asset_variation_plan(asset_ref, variation_index)["variation_index"]
    return _cached_asset(asset_id, category, name, width, height, variation).copy()


def generate_scene_asset_images(asset_refs, size=(96, 96), variation_index=0):
    """Generate a stable-ID keyed image set, ignoring duplicate IDs after first use."""
    if not isinstance(asset_refs, list):
        raise TypeError("Les références de scène doivent être une liste.")
    if len(asset_refs) > 128:
        raise ValueError("Une scène ne peut pas contenir plus de 128 références.")
    images = {}
    for asset_ref in asset_refs:
        image = generate_asset_image(asset_ref, size=size, variation_index=variation_index)
        images.setdefault(asset_ref["asset_id"], image)
    return images



def generate_asset_variations(asset_ref, count=3, size=(96, 96)):
    """Return up to six deterministic palette variants of the same stable asset."""
    if not isinstance(count, int) or isinstance(count, bool):
        raise TypeError("Le nombre de variations doit être un entier.")
    if not 1 <= count <= 6:
        raise ValueError("Le nombre de variations doit être compris entre 1 et 6.")
    return [
        generate_asset_image(asset_ref, size=size, variation_index=index)
        for index in range(count)
    ]
