"""NEXORA SCENE ENVIRONMENT GENERATOR V8.2.

Builds lightweight, deterministic 2D environment layouts from scene descriptions.
This is procedural art direction, not neural image generation.
"""
from __future__ import annotations

import math


_PALETTES = {
    "forest": {"sky": (48, 79, 86), "far": (49, 91, 75), "near": (29, 67, 52), "accent": (116, 158, 100)},
    "city": {"sky": (48, 58, 82), "far": (79, 91, 112), "near": (37, 45, 63), "accent": (235, 184, 105)},
    "ocean": {"sky": (63, 105, 133), "far": (48, 111, 139), "near": (26, 76, 111), "accent": (191, 218, 222)},
    "desert": {"sky": (151, 111, 85), "far": (185, 135, 87), "near": (116, 76, 56), "accent": (242, 195, 117)},
    "mountains": {"sky": (77, 103, 132), "far": (105, 125, 143), "near": (53, 70, 91), "accent": (209, 218, 221)},
    "interior": {"sky": (55, 54, 68), "far": (91, 76, 67), "near": (47, 42, 43), "accent": (220, 164, 100)},
    "fantasy": {"sky": (75, 64, 112), "far": (102, 84, 139), "near": (47, 57, 91), "accent": (194, 161, 231)},
}
_CUES = {
    "forest": ("forest", "forêt", "woodland", "jungle", "bois"),
    "city": ("city", "ville", "urbain", "street", "rue", "building", "immeuble"),
    "ocean": ("ocean", "océan", "sea", "mer", "beach", "plage", "coast", "côte"),
    "desert": ("desert", "désert", "dune", "sand", "sable"),
    "mountains": ("mountain", "montagne", "mountainous", "summit", "sommet"),
    "interior": ("interior", "intérieur", "room", "chambre", "hall", "salle", "castle", "château"),
    "fantasy": ("fantasy", "magique", "magic", "enchanted", "enchante", "imaginaire"),
}


def create_scene_environment_plan(scene: dict, art_mode: str = "cinema_realiste") -> dict:
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un dictionnaire valide.")
    if art_mode not in {"cinema_realiste", "manga_animation"}:
        art_mode = "cinema_realiste"
    text = " ".join(
        str(scene.get(key, "")) for key in
        ("title", "story_beat", "visual_prompt", "visual_direction", "description", "environment_setting")
    ).lower()
    explicit = str(scene.get("environment_setting", "")).lower()
    source = explicit if explicit else text
    theme = "fantasy" if any(word in source for word in _CUES["fantasy"]) else "mountains"
    for candidate, words in _CUES.items():
        if any(word in source for word in words):
            theme = candidate
            break
    palette = _PALETTES[theme]
    if art_mode == "manga_animation":
        palette = {
            "sky": tuple(min(255, int(v * 1.12 + 12)) for v in palette["sky"]),
            "far": tuple(min(255, int(v * 1.12 + 12)) for v in palette["far"]),
            "near": tuple(min(255, int(v * 1.08 + 8)) for v in palette["near"]),
            "accent": palette["accent"],
        }
    plan = {
        "version": "8.2",
        "module": "NEXORA SCENE ENVIRONMENT GENERATOR",
        "theme": theme,
        "art_mode": art_mode,
        "palette": palette,
        "horizon": 218 if theme in {"city", "interior"} else 235,
        "landmark_count": 3 if theme in {"city", "mountains"} else 2,
        "detail_level": "stylized" if art_mode == "manga_animation" else "subtle",
        "deterministic": True,
        "limitation": "procedural_2d_environment_layout_not_neural_image_generation",
    }
    return plan


def validate_scene_environment_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "8.2":
        return False
    if plan.get("theme") not in _PALETTES:
        return False
    if plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        return False
    palette = plan.get("palette")
    if not isinstance(palette, dict) or set(palette) != {"sky", "far", "near", "accent"}:
        return False
    for color in palette.values():
        if not isinstance(color, (tuple, list)) or len(color) != 3:
            return False
        if any(isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 255 for v in color):
            return False
    return isinstance(plan.get("horizon"), int) and 150 <= plan["horizon"] <= 270 and 1 <= plan.get("landmark_count", 0) <= 4


def draw_scene_environment_plan(draw, plan: dict, width: int = 640, height: int = 360) -> None:
    if not validate_scene_environment_plan(plan):
        return
    palette = plan["palette"]
    horizon = plan["horizon"]
    theme = plan["theme"]
    manga = plan["art_mode"] == "manga_animation"
    draw.rectangle((0, horizon, width, height), fill=tuple(palette["near"]) + (105,))
    if theme in {"mountains", "fantasy"}:
        peaks = [(0, horizon + 10), (95, horizon - 72), (185, horizon + 2),
                 (310, horizon - 88), (445, horizon + 1), (555, horizon - 62), (width, horizon + 5)]
        draw.polygon(peaks + [(width, height), (0, height)], fill=tuple(palette["far"]) + (190,))
        if manga:
            draw.line(peaks, fill=tuple(palette["accent"]) + (210,), width=2)
    elif theme == "city":
        for index, x in enumerate((24, 112, 218, 338, 455, 548)):
            top = horizon - (36 + (index * 17 % 63))
            w = 42 + (index % 2) * 14
            draw.rectangle((x, top, x + w, horizon + 20), fill=tuple(palette["far"]) + (220,))
            if manga:
                draw.line((x, top, x + w, top), fill=tuple(palette["accent"]) + (220,), width=2)
            for wy in range(top + 12, horizon, 18):
                draw.rectangle((x + 9, wy, x + 13, wy + 5), fill=tuple(palette["accent"]) + (150,))
                draw.rectangle((x + 25, wy, x + 29, wy + 5), fill=tuple(palette["accent"]) + (150,))
    elif theme == "forest":
        for x in (22, 102, 205, 398, 515, 590):
            top = horizon - (42 + (x % 5) * 9)
            draw.rectangle((x - 3, top + 25, x + 3, height), fill=tuple(palette["near"]) + (230,))
            draw.ellipse((x - 27, top - 4, x + 27, top + 48), fill=tuple(palette["far"]) + (230,))
    elif theme == "ocean":
        for row in range(3):
            y = horizon + 18 + row * 28
            for x in range(16 + row * 13, width, 86):
                draw.arc((x, y, x + 48, y + 12), 190, 345,
                         fill=tuple(palette["accent"]) + (145,), width=2)
    elif theme == "desert":
        draw.ellipse((width - 130, 45, width - 70, 105), fill=tuple(palette["accent"]) + (205,))
        draw.arc((-60, horizon - 35, 340, horizon + 85), 190, 350,
                 fill=tuple(palette["far"]) + (230,), width=8)
    else:
        draw.rectangle((48, 52, width - 48, horizon + 4), outline=tuple(palette["accent"]) + (190,), width=3)
        draw.rectangle((75, 76, width - 75, horizon - 18), outline=tuple(palette["far"]) + (210,), width=2)
    if theme not in {"desert", "interior"}:
        draw.ellipse((48, 48, 92, 92), fill=tuple(palette["accent"]) + (185,))
    if manga:
        draw.line((0, horizon, width, horizon), fill=tuple(palette["accent"]) + (125,), width=2)
