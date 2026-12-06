"""NEXORA WORLD DETAIL ENGINE V8.4.

Adds small, deterministic, bounded 2D set-dressing details to procedural places.
"""
from __future__ import annotations

import hashlib


_DETAIL_CATALOG = {
    "city": ("street_lamp", "sign", "bench", "window_glow"),
    "forest": ("mushroom", "flower", "rock", "fallen_log"),
    "ocean": ("boat", "seabird", "buoy", "shore_rock"),
    "desert": ("cactus", "rock", "dry_shrub", "dune_marker"),
    "mountains": ("pine", "boulder", "trail_marker", "snow_patch"),
    "interior": ("table", "chair", "wall_frame", "plant"),
    "fantasy": ("crystal", "glowing_orb", "ancient_pillar", "rune_stone"),
}


def create_world_detail_plan(scene: dict, environment_plan: dict,
                             scene_number: int = 1,
                             art_mode: str = "cinema_realiste") -> dict:
    if not isinstance(scene, dict) or not isinstance(environment_plan, dict):
        raise TypeError("La scène et le plan de décor doivent être des objets.")
    theme = environment_plan.get("theme")
    if theme not in _DETAIL_CATALOG:
        theme = "mountains"
    if art_mode not in {"cinema_realiste", "manga_animation"}:
        art_mode = "cinema_realiste"
    if isinstance(scene_number, bool) or not isinstance(scene_number, int) or scene_number < 1:
        scene_number = 1

    seed_text = "|".join((
        str(scene.get("location_id") or scene.get("environment_id") or
            scene.get("world_id") or scene.get("location_name") or theme),
        str(scene.get("detail_seed", "default")),
        str(theme),
    ))
    digest = hashlib.sha256(seed_text.encode("utf-8")).digest()
    catalog = _DETAIL_CATALOG[theme]
    requested = scene.get("environment_details")
    if isinstance(requested, list):
        selected = [item for item in requested if isinstance(item, str) and item in catalog]
        selected = list(dict.fromkeys(selected))[:4]
    else:
        selected = [catalog[digest[index] % len(catalog)] for index in range(3)]
        selected = list(dict.fromkeys(selected))
    placements = []
    for index, kind in enumerate(selected):
        x = 48 + digest[index + 4] % 545
        y = 150 + digest[index + 8] % 145
        placements.append({
            "kind": kind,
            "x": int(x),
            "y": int(y),
            "scale": round(0.75 + (digest[index + 12] % 50) / 100, 2),
            "layer": "foreground" if y > 245 else "midground",
        })
    return {
        "version": "8.4",
        "module": "NEXORA WORLD DETAIL ENGINE",
        "theme": theme,
        "art_mode": art_mode,
        "scene_number": scene_number,
        "details": placements,
        "detail_count": len(placements),
        "deterministic": True,
        "limitation": "bounded_procedural_2d_set_dressing",
    }


def validate_world_detail_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "8.4":
        return False
    if plan.get("module") != "NEXORA WORLD DETAIL ENGINE":
        return False
    if plan.get("theme") not in _DETAIL_CATALOG:
        return False
    if plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        return False
    details = plan.get("details")
    if not isinstance(details, list) or len(details) > 4:
        return False
    if plan.get("detail_count") != len(details):
        return False
    for item in details:
        if not isinstance(item, dict) or item.get("kind") not in _DETAIL_CATALOG[plan["theme"]]:
            return False
        if any(isinstance(item.get(key), bool) or not isinstance(item.get(key), int)
               for key in ("x", "y")):
            return False
        if not 0 <= item["x"] <= 640 or not 0 <= item["y"] <= 360:
            return False
        if not isinstance(item.get("scale"), (int, float)) or not 0.5 <= item["scale"] <= 1.5:
            return False
        if item.get("layer") not in {"foreground", "midground"}:
            return False
    return True


def draw_world_detail_plan(draw, plan: dict,
                           width: int = 640, height: int = 360) -> None:
    if not validate_world_detail_plan(plan) or width < 1 or height < 1:
        return
    manga = plan["art_mode"] == "manga_animation"
    accent = (245, 211, 130, 225) if manga else (210, 190, 145, 190)
    dark = (30, 38, 48, 225)
    for item in plan["details"]:
        x = min(width - 1, max(0, int(item["x"] * width / 640)))
        y = min(height - 1, max(0, int(item["y"] * height / 360)))
        scale = item["scale"]
        size = max(3, int(10 * scale))
        kind = item["kind"]
        if kind in {"street_lamp", "trail_marker", "ancient_pillar"}:
            draw.line((x, y - size * 2, x, y + size), fill=accent, width=2)
            draw.ellipse((x - 3, y - size * 2 - 3, x + 3, y - size * 2 + 3), fill=accent)
        elif kind in {"sign", "wall_frame", "rune_stone"}:
            draw.rectangle((x - size, y - size, x + size, y + size // 2),
                           outline=accent, width=2)
            if kind == "rune_stone":
                draw.line((x, y - size // 2, x - 3, y + size // 3), fill=accent, width=2)
        elif kind in {"bench", "fallen_log", "table"}:
            draw.line((x - size, y, x + size, y), fill=dark, width=3)
            draw.line((x - size // 2, y, x - size // 2, y + size // 2), fill=dark, width=2)
            draw.line((x + size // 2, y, x + size // 2, y + size // 2), fill=dark, width=2)
        elif kind in {"window_glow", "glowing_orb", "buoy"}:
            draw.ellipse((x - size // 2, y - size // 2, x + size // 2, y + size // 2), fill=accent)
        elif kind in {"mushroom", "flower", "dry_shrub", "plant"}:
            draw.line((x, y, x, y + size), fill=(55, 105, 72, 220), width=2)
            draw.ellipse((x - size // 2, y - size, x + size // 2, y), fill=accent)
        elif kind in {"rock", "shore_rock", "boulder", "snow_patch"}:
            draw.ellipse((x - size, y - size // 2, x + size, y + size // 2),
                         fill=(135, 143, 145, 180), outline=accent if manga else None)
        elif kind in {"boat", "seabird"}:
            draw.line((x - size, y, x + size, y), fill=accent, width=2)
            draw.line((x, y - size, x, y), fill=accent, width=2)
        elif kind in {"cactus", "pine"}:
            draw.line((x, y - size, x, y + size), fill=(66, 119, 79, 230), width=3)
            draw.line((x - size // 2, y, x, y), fill=(66, 119, 79, 230), width=2)
        elif kind == "chair":
            draw.line((x - size // 2, y - size, x + size // 2, y - size), fill=dark, width=2)
            draw.line((x - size // 2, y - size, x - size // 2, y + size), fill=dark, width=2)
            draw.line((x - size // 2, y, x + size // 2, y), fill=dark, width=2)
        elif kind == "crystal":
            draw.polygon([(x, y - size), (x + size // 2, y),
                          (x, y + size), (x - size // 2, y)],
                         fill=accent, outline=(255, 255, 255, 180))
        else:
            draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=accent)
