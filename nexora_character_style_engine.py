"""NEXORA CHARACTER STYLE ENGINE V4.5.

Applies a stable, video-wide art direction palette to an existing character profile.
Character identity, silhouette, archetype and accessories are preserved.
This is deterministic procedural styling, not a trained model.
"""
from __future__ import annotations


_STYLE_PALETTES = {
    "cosmic": {"suit": (76, 103, 166), "accent": (157, 190, 255),
               "shadow": (35, 48, 88), "label": "Cosmique"},
    "neon": {"suit": (112, 48, 132), "accent": (255, 91, 198),
             "shadow": (54, 22, 76), "label": "Néon"},
    "sunset": {"suit": (177, 88, 55), "accent": (255, 190, 116),
               "shadow": (93, 45, 43), "label": "Coucher de soleil"},
    "minimal": {"suit": (74, 112, 105), "accent": (190, 221, 207),
                "shadow": (37, 62, 60), "label": "Minimaliste"},
}


def _color(value, field):
    if (not isinstance(value, (list, tuple)) or len(value) != 3
            or any(not isinstance(channel, int) or isinstance(channel, bool)
                   or not 0 <= channel <= 255 for channel in value)):
        raise ValueError("Couleur invalide dans le profil du personnage : " + field)
    return tuple(value)


def _blend(original, target, target_weight=0.62):
    return tuple(
        max(0, min(255, round(source * (1.0 - target_weight) + target_channel * target_weight)))
        for source, target_channel in zip(original, target)
    )


def get_character_style_profile(character_profile, visual_style="cosmic"):
    """Return a styled copy while retaining the source character identity."""
    if not isinstance(character_profile, dict):
        raise TypeError("Le profil du personnage doit être un objet.")
    style = visual_style.strip().lower() if isinstance(visual_style, str) else None
    if style not in _STYLE_PALETTES:
        raise ValueError("Style visuel inconnu pour le personnage.")
    if not isinstance(character_profile.get("character_id"), str):
        raise ValueError("Le profil doit contenir un identifiant de personnage.")
    base_suit = _color(character_profile.get("suit_color"), "suit_color")
    base_accent = _color(character_profile.get("accent_color"), "accent_color")
    palette = _STYLE_PALETTES[style]
    styled = dict(character_profile)
    styled["suit_color"] = _blend(base_suit, palette["suit"])
    styled["accent_color"] = _blend(base_accent, palette["accent"])
    styled["character_style"] = {
        "module": "NEXORA CHARACTER STYLE ENGINE",
        "version": "4.5",
        "style": style,
        "label": palette["label"],
        "shadow_color": palette["shadow"],
        "identity_preserved": True,
        "identity_policy": "stable_character_id_silhouette_and_accessories",
    }
    return styled


def get_character_style_plan(character_profile, visual_style="cosmic"):
    """Expose a compact, serializable style plan for the render manifest."""
    styled = get_character_style_profile(character_profile, visual_style)
    metadata = styled["character_style"]
    return {
        "module": metadata["module"],
        "version": metadata["version"],
        "character_id": character_profile["character_id"],
        "style": metadata["style"],
        "label": metadata["label"],
        "suit_color": list(styled["suit_color"]),
        "accent_color": list(styled["accent_color"]),
        "shadow_color": list(metadata["shadow_color"]),
        "identity_preserved": True,
        "identity_policy": metadata["identity_policy"],
        "capability": "stable_character_identity_with_video_wide_style_palette",
        "limitation": "deterministic_2d_palette_styling_not_a_trained_character_model",
    }
