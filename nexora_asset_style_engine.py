"""NEXORA ASSET STYLE ENGINE V4.4.

Selects a deterministic palette variation from explicit scene context and visual style.
This is rule-based art direction, not a trained image model.
"""
from __future__ import annotations

import hashlib


_STYLES = {"cosmic", "neon", "sunset", "minimal"}
_STYLE_INDEX = {"cosmic": 0, "neon": 1, "sunset": 2, "minimal": 3}
_THEME_WORDS = {
    "space": ("espace", "planete", "planète", "etoile", "étoile", "cosmos"),
    "city": ("ville", "urbain", "immeuble", "rue", "cite", "cité"),
    "nature": ("foret", "forêt", "arbre", "jardin", "nature", "feuille"),
    "ocean": ("ocean", "océan", "mer", "vague", "bateau", "plage"),
    "desert": ("desert", "désert", "sable", "dune", "aride"),
    "village": ("village", "maison", "villageois", "campagne"),
}
_THEME_OFFSET = {"space": 0, "city": 1, "nature": 2, "ocean": 3,
                 "desert": 4, "village": 5, "abstract": 0}


def _text(value):
    return value if isinstance(value, str) else ""


def _scene_text(scene):
    fields = ("title", "story_beat", "visual_prompt", "visual_direction",
              "environment", "mood", "atmosphere")
    return " ".join(_text(scene.get(field)) for field in fields).lower()


def _detect_theme(text):
    for theme, words in _THEME_WORDS.items():
        if any(word in text for word in words):
            return theme
    return "abstract"


def get_scene_asset_style_plan(scene, visual_style="cosmic"):
    """Choose a repeatable asset palette variant without changing stable asset IDs."""
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un objet.")
    if not isinstance(visual_style, str):
        raise TypeError("Le style visuel doit être un texte.")
    style = visual_style.strip().lower()
    if style not in _STYLES:
        raise ValueError("Le style visuel doit être cosmic, neon, sunset ou minimal.")
    text = _scene_text(scene)
    theme = _detect_theme(text)
    mood_offset = 1 if any(word in text for word in ("joyeux", "heureux", "lumineux", "festif")) else 0
    mood_offset += 1 if any(word in text for word in ("mysterieux", "mystérieux", "sombre", "nuit")) else 0
    cue_key = hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]
    variation_index = (_STYLE_INDEX[style] + _THEME_OFFSET[theme] + mood_offset) % 6
    return {
        "module": "NEXORA ASSET STYLE ENGINE",
        "version": "4.4",
        "visual_style": style,
        "environment": theme,
        "variation_index": variation_index,
        "context_key": cue_key,
        "identity_policy": "stable_asset_id_contextual_palette_variation",
        "capability": "deterministic_scene_aware_asset_palette_selection",
        "limitation": "rule_based_2d_palette_selection_not_a_trained_image_model",
    }
