"""NEXORA ASSET ENGINE: deterministic registry of reusable procedural assets.

The catalog contains references and drawing hints only; it does not create image files.
"""
from __future__ import annotations

import re


def _stable_token(value: str) -> str:
    token = re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")
    return token or "item"


def build_asset_catalog(world_blueprint: dict, character_profile: dict | None = None) -> dict:
    """Build a JSON-friendly, stable catalog from a world blueprint."""
    if not isinstance(world_blueprint, dict):
        raise TypeError("Le plan de monde doit être un objet.")
    if world_blueprint.get("module") != "NEXORA WORLD ENGINE":
        raise ValueError("Le plan de monde NEXORA est invalide.")
    if character_profile is not None and not isinstance(character_profile, dict):
        raise TypeError("Le profil du personnage doit être un objet.")

    world_id = world_blueprint.get("world_id")
    layers = world_blueprint.get("background_layers", [])
    objects = world_blueprint.get("reusable_objects", [])
    continuity = world_blueprint.get("continuity", {})
    if not isinstance(world_id, str) or not world_id.strip():
        raise ValueError("L'identifiant du monde est invalide.")
    if not isinstance(layers, list) or not isinstance(objects, list):
        raise ValueError("Les calques et objets du monde doivent être des listes.")
    if not isinstance(continuity, dict):
        raise ValueError("Les données de continuité du monde sont invalides.")

    assets = []
    seen = set()

    def add_asset(asset_id, category, name, source_id=None, renderer_hint=None):
        if not isinstance(asset_id, str) or not asset_id.strip():
            raise ValueError("Un identifiant d'asset est invalide.")
        if asset_id in seen:
            return
        seen.add(asset_id)
        assets.append({
            "asset_id": asset_id,
            "category": category,
            "name": name,
            "source_id": source_id,
            "renderer_hint": renderer_hint or "procedural_2d"
        })

    for layer in layers:
        if not isinstance(layer, dict):
            raise TypeError("Chaque calque doit être un objet.")
        layer_id = layer.get("layer_id")
        role = layer.get("role", "background")
        if not isinstance(layer_id, str) or not isinstance(role, str):
            raise ValueError("Un calque doit posséder un identifiant et un rôle textuels.")
        add_asset(f"asset_{_stable_token(layer_id)}", "background", role, layer_id, "parallax_layer")

    for obj in objects:
        if not isinstance(obj, dict):
            raise TypeError("Chaque objet réutilisable doit être un objet.")
        object_id = obj.get("object_id")
        name = obj.get("name", "objet")
        if not isinstance(object_id, str) or not isinstance(name, str):
            raise ValueError("Un objet réutilisable doit posséder un identifiant et un nom textuels.")
        add_asset(f"asset_{_stable_token(object_id)}", "prop", name, object_id, "simple_procedural_prop")

    subjects = continuity.get("main_subjects", [])
    if not isinstance(subjects, list):
        raise ValueError("Les sujets principaux doivent être une liste.")
    for subject in subjects:
        if not isinstance(subject, str) or not subject.strip():
            raise ValueError("Un sujet principal est invalide.")
        token = _stable_token(subject)
        add_asset(f"asset_character_{token}", "character", subject.strip(), None, "consistent_2d_character")

    if character_profile:
        profile_id = character_profile.get("character_id") or character_profile.get("profile_id")
        profile_name = character_profile.get("name", "personnage")
        if profile_id is not None and not isinstance(profile_id, str):
            raise ValueError("L'identifiant du profil de personnage est invalide.")
        if not isinstance(profile_name, str):
            raise ValueError("Le nom du personnage est invalide.")
        if profile_id:
            add_asset(f"asset_character_{_stable_token(profile_id)}", "character", profile_name,
                      profile_id, "character_profile_reference")

    return {
        "module": "NEXORA ASSET ENGINE",
        "version": "2.7",
        "catalog_id": f"nexora_assets_{_stable_token(world_id)}",
        "world_id": world_id,
        "asset_count": len(assets),
        "assets": assets,
        "reuse_policy": "stable_ids_across_scenes",
        "capability": "procedural_asset_catalog_only",
        "note": "Catalogue de références réutilisables : les assets sont des descriptions et identifiants, pas des fichiers image générés."
    }


def apply_asset_catalog_to_scenes(scenes: list[dict], catalog: dict) -> list[dict]:
    """Attach only catalog asset IDs relevant to each scene's world design."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Une liste de scènes est nécessaire.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène doit être un objet.")
    if not isinstance(catalog, dict) or catalog.get("module") != "NEXORA ASSET ENGINE":
        raise ValueError("Le catalogue NEXORA ASSET ENGINE est invalide.")
    assets = catalog.get("assets")
    if not isinstance(assets, list):
        raise ValueError("La liste des assets est invalide.")

    valid_ids = {asset.get("asset_id") for asset in assets if isinstance(asset, dict)}
    background_ids = [asset["asset_id"] for asset in assets
                      if isinstance(asset, dict) and asset.get("category") == "background"]
    prop_ids = [asset["asset_id"] for asset in assets
                if isinstance(asset, dict) and asset.get("category") == "prop"]
    character_ids = [asset["asset_id"] for asset in assets
                     if isinstance(asset, dict) and asset.get("category") == "character"]

    annotated = []
    for scene in scenes:
        item = dict(scene)
        world_design = item.get("world_design", {})
        if not isinstance(world_design, dict):
            world_design = {}
        expected_world = world_design.get("world_id")
        if expected_world and expected_world != catalog.get("world_id"):
            raise ValueError("Le catalogue ne correspond pas au monde de la scène.")
        requested = set()
        requested.update(f"asset_{_stable_token(value)}" for value in world_design.get("layer_ids", []))
        requested.update(f"asset_{_stable_token(value)}" for value in world_design.get("object_ids", []))
        requested.update(character_ids)
        selected_ids = [asset_id for asset_id in background_ids + prop_ids + character_ids
                        if asset_id in valid_ids and (asset_id in requested or asset_id in character_ids)]
        item["asset_ids"] = selected_ids
        item["asset_refs"] = [
            {
                "asset_id": asset["asset_id"],
                "category": asset["category"],
                "name": asset["name"],
                "source_id": asset.get("source_id"),
                "renderer_hint": asset.get("renderer_hint", "procedural_2d")
            }
            for asset in assets
            if isinstance(asset, dict) and asset.get("asset_id") in selected_ids
        ]
        annotated.append(item)
    return annotated
