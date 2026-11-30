"""NEXORA TEXTURE ENGINE V3.8: lightweight procedural surface details."""

from __future__ import annotations

import math


_TEXTURES = {
    "space": ("stellar_grain", (185, 205, 245), "dots"),
    "city": ("architectural_lines", (185, 190, 220), "grid"),
    "nature": ("organic_veins", (185, 220, 170), "veins"),
    "ocean": ("water_ripples", (155, 215, 235), "ripples"),
    "desert": ("sand_contours", (235, 195, 145), "contours"),
    "village": ("earthen_surfaces", (220, 195, 155), "brick"),
    "abstract": ("geometric_grain", (190, 200, 230), "geometry"),
}


def get_scene_texture_plan(scene: dict | None, progress: float = 0.5) -> dict:
    """Return a stable, bounded texture recipe based on the scene environment."""
    if not isinstance(scene, dict):
        scene = {}
    try:
        phase = float(progress)
        if not math.isfinite(phase):
            phase = 0.5
    except (TypeError, ValueError):
        phase = 0.5
    phase = max(0.0, min(1.0, phase))

    world = scene.get("world_design")
    theme = world.get("environment") if isinstance(world, dict) else None
    if theme not in _TEXTURES:
        prompt = " ".join(str(scene.get(key, "")) for key in
                          ("title", "visual_prompt", "visual_direction")).lower()
        cues = {
            "space": ("espace", "planète", "étoile", "galaxie"),
            "city": ("ville", "urbain", "immeuble", "néon"),
            "nature": ("forêt", "arbre", "prairie", "fleur"),
            "ocean": ("océan", "mer", "vague", "bateau"),
            "desert": ("désert", "sable", "dune"),
            "village": ("village", "maison", "campagne"),
        }
        theme = next((name for name, words in cues.items()
                      if any(word in prompt for word in words)), "abstract")

    name, color, pattern = _TEXTURES[theme]
    marks = []
    for index in range(18):
        x = 24 + (index * 83) % 592
        y = 30 + (index * 41) % 145
        marks.append({
            "id": f"texture-{index + 1:02d}",
            "x": x,
            "y": y,
            "size": 3 + index % 4,
            "opacity": 24 + (index % 4) * 7,
        })
    return {
        "module": "NEXORA TEXTURE ENGINE",
        "theme": theme,
        "texture": name,
        "pattern": pattern,
        "progress": round(phase, 4),
        "color": list(color),
        "opacity": 0.22,
        "marks": marks,
        "capability": "deterministic_procedural_surface_details",
    }


def draw_scene_textures(draw, plan: dict) -> None:
    """Draw restrained texture marks only in the upper environment area."""
    if not isinstance(plan, dict):
        return
    raw_color = plan.get("color", [190, 200, 225])
    if not isinstance(raw_color, (list, tuple)) or len(raw_color) != 3:
        raw_color = (190, 200, 225)
    color = tuple(max(0, min(255, int(value))) for value in raw_color)
    pattern = plan.get("pattern", "dots")
    marks = plan.get("marks", [])
    if not isinstance(marks, list):
        return
    for mark in marks[:24]:
        if not isinstance(mark, dict):
            continue
        try:
            x = max(8, min(632, int(mark.get("x", 0))))
            y = max(8, min(190, int(mark.get("y", 0))))
            size = max(2, min(7, int(mark.get("size", 3))))
            alpha = max(0, min(90, int(mark.get("opacity", 30))))
        except (TypeError, ValueError):
            continue
        if pattern in ("ripples", "contours"):
            draw.arc((x - size * 2, y - size, x + size * 2, y + size),
                     start=5, end=175, fill=color + (alpha,), width=1)
        elif pattern == "grid":
            draw.line((x - size, y, x + size, y), fill=color + (alpha,), width=1)
            draw.line((x, y - size, x, y + size), fill=color + (alpha,), width=1)
        elif pattern == "veins":
            draw.line((x - size, y + size, x + size, y - size),
                      fill=color + (alpha,), width=1)
            draw.line((x, y, x + size, y + size), fill=color + (alpha,), width=1)
        elif pattern == "brick":
            draw.rectangle((x - size, y - 2, x + size, y + 2),
                           outline=color + (alpha,), width=1)
        else:
            draw.ellipse((x, y, x + 2, y + 2), fill=color + (alpha,))
