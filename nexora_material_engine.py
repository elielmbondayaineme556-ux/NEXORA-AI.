"""NEXORA MATERIAL ENGINE V3.9: deterministic 2D material cues."""

from __future__ import annotations

import math


_MATERIALS = {
    "wood": ("wood_grain", (174, 119, 72), "grain"),
    "metal": ("brushed_metal", (180, 195, 210), "brushed"),
    "stone": ("stone_mottling", (165, 170, 178), "mottle"),
    "glass": ("glass_reflections", (160, 220, 235), "reflection"),
    "water": ("water_surface", (100, 190, 225), "ripple"),
    "fabric": ("woven_fabric", (205, 165, 185), "woven"),
    "earth": ("earth_grain", (190, 145, 105), "grain"),
}

_CUES = {
    "wood": ("bois", "branche", "tronc", "planche", "table en bois", "porte en bois"),
    "metal": ("métal", "metal", "acier", "fer", "robot", "machine", "métallique"),
    "stone": ("pierre", "rocher", "roche", "falaise", "mur de pierre"),
    "glass": ("verre", "vitre", "fenêtre", "cristal", "miroir"),
    "water": ("eau", "océan", "mer", "rivière", "lac", "vague", "pluie"),
    "fabric": ("tissu", "vêtement", "cape", "rideau", "drap", "étoffe"),
    "earth": ("terre", "sol", "sable", "argile", "boue", "désert"),
}


def get_scene_material_plan(scene: dict | None, progress: float = 0.5) -> dict:
    """Select explicit materials from scene text and return bounded drawing cues."""
    if not isinstance(scene, dict):
        scene = {}
    try:
        phase = float(progress)
        if not math.isfinite(phase):
            phase = 0.5
    except (TypeError, ValueError):
        phase = 0.5
    phase = max(0.0, min(1.0, phase))
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "visual_prompt", "visual_direction", "description")).lower()

    detected = [name for name, words in _CUES.items()
                if any(word in text for word in words)]
    if not detected:
        world = scene.get("world_design")
        theme = world.get("environment") if isinstance(world, dict) else None
        defaults = {
            "space": ["glass", "metal"],
            "city": ["glass", "metal", "stone"],
            "nature": ["wood", "earth", "water"],
            "ocean": ["water", "stone", "glass"],
            "desert": ["earth", "stone"],
            "village": ["wood", "stone", "earth"],
        }
        detected = defaults.get(theme, ["stone", "glass"])
    detected = detected[:3]

    surfaces = []
    for index, material in enumerate(detected):
        texture, color, pattern = _MATERIALS[material]
        surfaces.append({
            "id": f"surface-{material}",
            "material": material,
            "texture": texture,
            "pattern": pattern,
            "color": list(color),
            "x": 70 + index * 205,
            "y": 68 + (index % 2) * 42,
            "size": 13 + (index * 3),
            "opacity": 34,
        })
    return {
        "module": "NEXORA MATERIAL ENGINE",
        "materials": detected,
        "surfaces": surfaces,
        "progress": round(phase, 4),
        "capability": "deterministic_2d_material_appearance_cues",
        "limitation": "stylized_2d_material_cues_not_physical_PBR",
    }


def draw_scene_materials(draw, plan: dict) -> None:
    """Draw small, subtle material swatches in the upper environment region."""
    if not isinstance(plan, dict):
        return
    surfaces = plan.get("surfaces", [])
    if not isinstance(surfaces, list):
        return
    for surface in surfaces[:3]:
        if not isinstance(surface, dict):
            continue
        raw_color = surface.get("color", [180, 190, 200])
        if not isinstance(raw_color, (list, tuple)) or len(raw_color) != 3:
            continue
        try:
            color = tuple(max(0, min(255, int(value))) for value in raw_color)
            x = max(24, min(616, int(surface.get("x", 100))))
            y = max(24, min(185, int(surface.get("y", 80))))
            size = max(8, min(22, int(surface.get("size", 12))))
            alpha = max(0, min(70, int(surface.get("opacity", 30))))
        except (TypeError, ValueError):
            continue
        pattern = surface.get("pattern")
        if pattern == "grain":
            for offset in (-5, 0, 5):
                draw.arc((x - size, y + offset - 3, x + size, y + offset + 3),
                         0, 180, fill=color + (alpha,), width=1)
        elif pattern == "brushed":
            for offset in range(-size, size + 1, 5):
                draw.line((x - size, y + offset, x + size, y + offset),
                          fill=color + (alpha,), width=1)
        elif pattern == "mottle":
            for offset in (-5, 0, 5):
                draw.ellipse((x + offset - 3, y - 3, x + offset + 3, y + 3),
                             outline=color + (alpha,), width=1)
        elif pattern in ("reflection", "ripple"):
            draw.arc((x - size, y - 5, x + size, y + 5), 5, 175,
                     fill=color + (alpha,), width=2)
            draw.arc((x - size + 4, y + 1, x + size - 4, y + 9), 5, 175,
                     fill=color + (alpha,), width=1)
        elif pattern == "woven":
            for offset in range(-size, size + 1, 6):
                draw.line((x + offset, y - 7, x + offset, y + 7),
                          fill=color + (alpha,), width=1)
                draw.line((x - 7, y + offset // 2, x + 7, y + offset // 2),
                          fill=color + (alpha,), width=1)
