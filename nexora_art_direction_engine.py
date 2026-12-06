"""NEXORA ART DIRECTION ENGINE V5.4.

Defines two coordinated visual pipelines. This is deterministic art direction,
not photorealistic generation or a trained image model.
"""
from __future__ import annotations

MODES = {
    "cinema_realiste": {
        "label": "CINEMA RÉALISTE",
        "pipeline": "NEXORA CINEMA ENGINE",
        "rendering_priorities": ["naturalistic_lighting", "depth_and_atmosphere",
                                 "cinematic_composition", "material_detail"],
        "lighting": "motivated_cinematic",
        "linework": "none",
        "texture": "subtle_material_texture",
        "composition": "cinematic_wide",
        "palette": "natural_filmic",
        "motion": "smooth_camera_and_character_motion",
        "target": "film_and_series_scenes",
    },
    "manga_animation": {
        "label": "MANGA / DESSIN ANIMÉ",
        "pipeline": "NEXORA ARTIST ENGINE",
        "rendering_priorities": ["clear_silhouette", "expressive_faces",
                                 "controlled_linework", "cel_shading"],
        "lighting": "stylized_cel_lighting",
        "linework": "clean_ink_contours",
        "texture": "illustrated_texture",
        "composition": "dynamic_panel_inspired",
        "palette": "illustration_adaptive",
        "motion": "readable_key_poses_and_animation",
        "target": "manga_and_animated_scenes",
    },
}


def create_art_direction_plan(mode="cinema_realiste"):
    """Return a validated, serializable art-direction profile."""
    if not isinstance(mode, str):
        raise TypeError("Le mode artistique doit être un texte.")
    key = mode.strip().lower()
    if key not in MODES:
        raise ValueError("Mode inconnu : choisir cinema_realiste ou manga_animation.")
    profile = MODES[key]
    return {
        "module": "NEXORA ART DIRECTION ENGINE",
        "version": "5.4",
        "mode": key,
        **{name: list(value) if isinstance(value, list) else value
           for name, value in profile.items()},
        "identity_policy": "preserve_character_and_world_ids_across_scenes",
        "capability": "deterministic_dual_pipeline_art_direction",
        "limitation": (
            "style_profile_only_procedural_renderer_not_photorealistic_ai_or_trained_model"
        ),
    }
