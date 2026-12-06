"""NEXORA ENVIRONMENT REACTION ENGINE V7.8.

Converts explicitly described environmental changes into bounded reaction cues.
The module plans metadata only; existing atmosphere rendering remains responsible
for visual weather/light effects.
"""
from __future__ import annotations

import math


_CUES = (
    (("pluie", "rain", "averse", "drizzle"), "rain", "shelter_attention"),
    (("vent", "wind", "rafale", "gust"), "wind", "windward_orientation"),
    (("brouillard", "fog", "brume", "mist"), "fog", "reduced_visibility_attention"),
    (("éclair", "lightning", "flash"), "light_flash", "brief_visual_reaction"),
    (("lumière change", "light changes", "s'assombrit", "darkens"), "light_shift", "light_source_attention"),
)


def _environment_text(scene: dict) -> str:
    return " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()


def create_environment_reaction_plan(scene: dict, progress: float = 0.0) -> dict:
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un dictionnaire valide.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress):
        raise ValueError("La progression doit être un nombre fini.")
    phase = max(0.0, min(1.0, float(progress)))
    explicit = scene.get("environment_changes")
    changes = []
    source = "none"
    if isinstance(explicit, list):
        source = "explicit_scene_changes"
        for item in explicit[:6]:
            if isinstance(item, str):
                raw = item.strip().lower()
                match = next((entry for entry in _CUES if any(word in raw for word in entry[0])), None)
                if match:
                    changes.append({"change": match[1], "reaction": match[2]})
            elif isinstance(item, dict):
                raw = str(item.get("type", item.get("description", ""))).lower()
                match = next((entry for entry in _CUES if any(word in raw for word in entry[0])), None)
                if match:
                    changes.append({"change": match[1], "reaction": match[2]})
    else:
        source = "storyboard_environment_cue"
        text = _environment_text(scene)
        match = next((entry for entry in _CUES if any(word in text for word in entry[0])), None)
        if match:
            changes.append({"change": match[1], "reaction": match[2]})
    unique = []
    seen = set()
    for item in changes:
        if item["change"] not in seen:
            seen.add(item["change"])
            unique.append(item)
    active = bool(unique)
    envelope = math.sin(math.pi * phase) if active else 0.0
    plan = {
        "version": "7.8",
        "module": "NEXORA ENVIRONMENT REACTION ENGINE",
        "progress": round(phase, 4),
        "source": source if active else "none",
        "active": active,
        "changes": unique,
        "reaction_intensity": round(max(0.0, min(1.0, envelope)), 4),
        "capability": "storyboard_driven_environment_reaction_cues",
        "limitation": "no_autonomous_visual_perception_or_new_weather_asset_generation",
    }
    if not validate_environment_reaction_plan(plan):
        raise ValueError("Plan de réaction environnementale invalide.")
    return plan


def validate_environment_reaction_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "7.8":
        return False
    if plan.get("source") not in {"explicit_scene_changes", "storyboard_environment_cue", "none"}:
        return False
    if not isinstance(plan.get("active"), bool):
        return False
    changes = plan.get("changes")
    if not isinstance(changes, list) or len(changes) > 6:
        return False
    allowed = {entry[1]: entry[2] for entry in _CUES}
    seen = set()
    for item in changes:
        if not isinstance(item, dict):
            return False
        change = item.get("change")
        if change not in allowed or item.get("reaction") != allowed[change] or change in seen:
            return False
        seen.add(change)
    if plan["active"] != bool(changes) or (not changes and plan["source"] != "none"):
        return False
    intensity = plan.get("reaction_intensity")
    if isinstance(intensity, bool) or not isinstance(intensity, (int, float)) or not math.isfinite(intensity) or not 0 <= intensity <= 1:
        return False
    progress = plan.get("progress")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress) or not 0 <= progress <= 1:
        return False
    return True
