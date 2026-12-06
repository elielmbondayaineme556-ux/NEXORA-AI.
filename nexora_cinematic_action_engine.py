"""NEXORA CINEMATIC ACTION ENGINE V5.7.

Creates non-graphic, stylized visual accents for fictional action sequences.
It does not model real fighting techniques or physical harm.
"""
from __future__ import annotations

import math
from PIL import ImageDraw

_ACTION_WORDS = (
    "combat", "affrontement", "duel", "bataille", "confrontation",
    "fight", "battle", "showdown", "action spectaculaire",
)


def create_cinematic_action_plan(scene: dict, progress: float = 0.0,
                                 art_mode: str = "cinema_realiste") -> dict:
    """Return a deterministic, bounded visual plan for a fictional action scene."""
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un objet.")
    if not isinstance(progress, (int, float)) or isinstance(progress, bool):
        raise ValueError("La progression doit être numérique.")
    if not math.isfinite(progress) or not 0.0 <= progress <= 1.0:
        raise ValueError("La progression doit être comprise entre 0 et 1.")
    if art_mode not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique inconnu.")
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    enabled = any(word in text for word in _ACTION_WORDS)
    phase = min(1.0, max(0.0, float(progress)))
    pulse = math.sin(phase * math.pi * 6.0)
    return {
        "module": "NEXORA CINEMATIC ACTION ENGINE",
        "version": "5.7",
        "enabled": enabled,
        "mode": art_mode,
        "progress": round(phase, 4),
        "phase": "build" if phase < 0.3 else "climax" if phase < 0.72 else "release",
        "energy": round(0.35 + 0.65 * abs(pulse), 4) if enabled else 0.0,
        "camera_language": "dynamic_push_and_reframe" if enabled else "standard",
        "visual_effects": ["stylized_speed_lines", "light_pulse", "impact_rings"] if enabled else [],
        "safety_style": "fictional_non_graphic_choreography",
    }


def draw_cinematic_action_effects(draw: ImageDraw.ImageDraw, plan: dict,
                                  accent: tuple[int, int, int]) -> None:
    """Draw restrained graphic motion cues in the upper scene area only."""
    if not isinstance(plan, dict) or not plan.get("enabled"):
        return
    progress = float(plan["progress"])
    energy = float(plan["energy"])
    pulse = math.sin(progress * math.pi * 6.0)
    cx = 320 + int(70 * math.sin(progress * math.pi * 2.0))
    cy = 112 + int(16 * math.cos(progress * math.pi * 2.0))
    alpha = max(35, min(150, int(55 + 90 * energy)))
    width = 3 if plan["mode"] == "manga_animation" else 2
    # Abstract speed streaks and concentric light rings suggest cinematic movement.
    for index in range(5):
        offset = index * 13
        start_x = max(12, cx - 120 - offset + int(progress * 35))
        end_x = min(628, cx - 35 - offset + int(progress * 35))
        y = cy - 48 + index * 19 + int(pulse * 5)
        draw.line((start_x, y, end_x, y - 10), fill=accent + (alpha,), width=width)
    radius = 22 + int(12 * energy)
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius),
                 outline=accent + (alpha,), width=width)
    if plan["mode"] == "manga_animation":
        for angle in range(0, 360, 45):
            radians = math.radians(angle)
            inner = radius + 7
            outer = radius + 18
            draw.line((cx + math.cos(radians) * inner,
                       cy + math.sin(radians) * inner,
                       cx + math.cos(radians) * outer,
                       cy + math.sin(radians) * outer),
                      fill=(250, 245, 255, alpha), width=2)
