"""NEXORA WORLD ENGINE: deterministic 2D environment blueprints.

This module plans reusable visual layers; it does not generate artwork or use a trained model.
"""
from __future__ import annotations

_ENVIRONMENTS = {
    "space": {"label": "Espace", "palette": ["deep_navy", "violet", "starlight"], "layers": ["nebula_backdrop", "distant_planets", "orbital_landmarks", "foreground_particles"]},
    "city": {"label": "Ville", "palette": ["midnight_blue", "concrete", "neon_accent"], "layers": ["skyline_backdrop", "distant_buildings", "street_architecture", "foreground_lights"]},
    "nature": {"label": "Nature", "palette": ["forest_green", "earth", "soft_sky"], "layers": ["sky_canopy", "distant_hills", "trees_and_plants", "foreground_grass"]},
    "ocean": {"label": "Océan", "palette": ["ocean_blue", "teal", "foam"], "layers": ["open_water_backdrop", "distant_horizon", "wave_bands", "foreground_spray"]},
    "desert": {"label": "Désert", "palette": ["sand", "amber", "warm_sky"], "layers": ["warm_sky", "distant_dunes", "near_dunes", "foreground_sand"]},
    "village": {"label": "Village", "palette": ["warm_earth", "leaf_green", "soft_sky"], "layers": ["village_sky", "distant_roofs", "houses_and_paths", "foreground_plants"]},
    "unspecified": {"label": "Décor à préciser", "palette": ["charcoal", "slate", "soft_light"], "layers": ["neutral_backdrop", "distant_shapes", "midground_shapes", "foreground_accents"]},
}
_STYLE_PALETTES = {
    "cinematic": ["cinematic_contrast", "muted_tones"],
    "realistic": ["natural_tones", "balanced_light"],
    "animation_2d": ["illustrated_flat", "clean_outlines"],
    "anime": ["anime_saturated", "cel_shading"],
    "pixel_art": ["pixel_palette", "limited_colors"],
    "watercolor": ["watercolor_wash", "soft_edges"],
    "neon": ["neon_glow", "dark_contrast"],
}


def _unique(values, field):
    if not isinstance(values, list):
        raise TypeError(f"Le champ {field} doit être une liste.")
    result = []
    for value in values:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Le champ {field} contient une valeur invalide.")
        item = value.strip().lower()
        if item not in result:
            result.append(item)
    return result


def build_world(prompt: str, prompt_analysis: dict | None = None,
                story_memory: dict | None = None) -> dict:
    """Build a stable, JSON-serializable 2D world blueprint from explicit cues."""
    if not isinstance(prompt, str):
        raise TypeError("Le prompt doit être un texte.")
    cleaned = " ".join(prompt.strip().split())
    if not cleaned:
        raise ValueError("Le prompt ne peut pas être vide.")
    if len(cleaned) > 4000:
        raise ValueError("Le prompt dépasse 4000 caractères.")
    if prompt_analysis is not None and not isinstance(prompt_analysis, dict):
        raise TypeError("L'analyse du prompt doit être un objet.")
    if story_memory is not None and (
        not isinstance(story_memory, dict)
        or story_memory.get("module") != "NEXORA MEMORY ENGINE"
        or not isinstance(story_memory.get("world_bible"), dict)
    ):
        raise ValueError("La mémoire narrative est invalide.")

    analysis = prompt_analysis or {}
    environments = _unique(analysis.get("environments", []), "environments")
    styles = _unique(analysis.get("visual_styles", []), "visual_styles")
    moods = _unique(analysis.get("moods", []), "moods")
    lighting = _unique(analysis.get("lighting", []), "lighting")
    memory_world = (story_memory or {}).get("world_bible", {})
    environment = environments[0] if environments else memory_world.get("primary_environment")
    if environment not in _ENVIRONMENTS:
        environment = "unspecified"
    profile = _ENVIRONMENTS[environment]
    visual_style = styles[0] if styles else "animation_2d"
    palette = list(profile["palette"])
    palette.extend(_STYLE_PALETTES.get(visual_style, []))
    objects = _unique(memory_world.get("persistent_objects", []), "persistent_objects") if memory_world else []
    subjects = _unique(memory_world.get("main_subjects", []), "main_subjects") if memory_world else []
    layers = [
        {"layer_id": f"{environment}_{index + 1}", "role": role, "parallax_depth": round(0.15 + index * 0.25, 2)}
        for index, role in enumerate(profile["layers"])
    ]
    return {
        "module": "NEXORA WORLD ENGINE",
        "version": "2.3",
        "status": "world_blueprint_ready",
        "world_id": f"nexora_world_{environment}",
        "environment": environment,
        "environment_label": profile["label"],
        "visual_style": visual_style,
        "palette_tokens": palette,
        "background_layers": layers,
        "reusable_objects": [
            {"object_id": f"prop_{index + 1}_{name}", "name": name}
            for index, name in enumerate(objects)
        ],
        "continuity": {
            "main_subjects": subjects,
            "moods": moods,
            "lighting": lighting,
            "same_environment_across_scenes": True,
            "reuse_layer_ids": True,
            "explicit_prompt_cues_only": True,
        },
        "capability": "2d_environment_blueprint_only",
        "note": "Plan 2D déterministe : les calques et accessoires sont décrits, pas encore dessinés par un modèle génératif."
    }


def apply_world_to_scenes(scenes: list[dict], world: dict) -> list[dict]:
    """Attach the same reusable world blueprint to copied scene dictionaries."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Une liste de scènes est nécessaire.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène doit être un objet.")
    if not isinstance(world, dict) or world.get("module") != "NEXORA WORLD ENGINE":
        raise ValueError("Le plan de monde NEXORA est invalide.")
    annotated = []
    for scene in scenes:
        item = dict(scene)
        item["world_design"] = {
            "world_id": world["world_id"],
            "environment": world["environment"],
            "visual_style": world["visual_style"],
            "palette_tokens": list(world["palette_tokens"]),
            "layer_ids": [layer["layer_id"] for layer in world["background_layers"]],
            "object_ids": [obj["object_id"] for obj in world["reusable_objects"]],
        }
        annotated.append(item)
    return annotated
