"""NEXORA IMAGE VARIATION ENGINE V4.3.

Plans deterministic visual variants while preserving each catalog asset's identity.
This is a procedural palette/style planner, not a learned image model.
"""
from __future__ import annotations

import hashlib


MAX_VARIATIONS = 6


def _variation_index(value):
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError("L'indice de variation doit être un entier.")
    if not 0 <= value < MAX_VARIATIONS:
        raise ValueError("L'indice de variation doit être compris entre 0 et 5.")
    return value


def get_asset_variation_plan(asset_ref, variation_index=0):
    """Build a stable identity key and a repeatable palette variant."""
    if not isinstance(asset_ref, dict):
        raise TypeError("La référence d'asset doit être un objet.")
    asset_id = asset_ref.get("asset_id")
    category = asset_ref.get("category")
    if not isinstance(asset_id, str) or not asset_id.strip():
        raise ValueError("L'identifiant de l'asset est invalide.")
    if category not in {"background", "prop", "character"}:
        raise ValueError("La catégorie de l'asset est inconnue.")
    index = _variation_index(variation_index)
    identity = hashlib.sha256(asset_id.encode("utf-8")).hexdigest()[:16]
    digest = hashlib.sha256(f"{asset_id}:{index}".encode("utf-8")).digest()
    palette = [65 + digest[channel] % 150 for channel in range(3)]
    accent = [min(255, channel + 65) for channel in palette]
    return {
        "module": "NEXORA IMAGE VARIATION ENGINE",
        "version": "4.3",
        "asset_id": asset_id,
        "identity_key": identity,
        "variation_index": index,
        "variation_key": f"{identity}:v{index}",
        "palette": palette,
        "accent": accent,
        "category": category,
        "identity_policy": "stable_asset_identity_across_variations",
        "capability": "deterministic_procedural_palette_variations",
        "limitation": "2d_palette_variation_only_not_a_trained_image_model",
    }


def get_scene_asset_variation_plans(asset_refs, variation_index=0):
    """Plan the same requested variation for each unique asset in a scene."""
    if not isinstance(asset_refs, list):
        raise TypeError("Les références de scène doivent être une liste.")
    if len(asset_refs) > 128:
        raise ValueError("Une scène ne peut pas contenir plus de 128 références.")
    plans = {}
    for asset_ref in asset_refs:
        plan = get_asset_variation_plan(asset_ref, variation_index)
        plans.setdefault(plan["asset_id"], plan)
    return plans
