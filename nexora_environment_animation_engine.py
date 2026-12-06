"""NEXORA ENVIRONMENT ANIMATION ENGINE V7.9.

Creates deterministic, bounded 2D weather and ambience overlays from explicit
storyboard cues. Effects are lightweight and support both art directions.
"""
from __future__ import annotations

import math

from nexora_environment_reaction_engine import create_environment_reaction_plan


def create_environment_animation_plan(
    scene: dict, progress: float = 0.0, art_mode: str = "cinema_realiste"
) -> dict:
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un dictionnaire valide.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress):
        raise ValueError("La progression doit être un nombre fini.")
    if art_mode not in {"cinema_realiste", "manga_animation"}:
        raise ValueError("Mode artistique inconnu.")
    phase = max(0.0, min(1.0, float(progress)))
    reaction = create_environment_reaction_plan(scene, phase)
    changes = {item["change"] for item in reaction["changes"]}
    intensity = reaction["reaction_intensity"]
    manga = art_mode == "manga_animation"
    effects = []
    if "rain" in changes:
        drops = []
        for index in range(10 if manga else 7):
            x = (index * 83 + int(phase * 96)) % 640
            y = (index * 47 + int(phase * 210)) % 360
            drops.append({"x": x, "y": y, "length": 12 if manga else 8,
                          "opacity": 125 if manga else 85})
        effects.append({"type": "rain", "drops": drops,
                        "angle": 5 if manga else 2})
    if "wind" in changes:
        effects.append({"type": "wind", "sway": round(math.sin(phase * math.tau) * (8 if manga else 5), 3),
                        "streaks": 4 if manga else 2})
    if "fog" in changes:
        effects.append({"type": "fog", "opacity": int((32 if manga else 24) * intensity),
                        "drift": int(phase * 24)})
    if "light_flash" in changes:
        pulse = max(0.0, math.sin(math.pi * phase))
        effects.append({"type": "light_flash", "opacity": int((55 if manga else 35) * pulse)})
    if "light_shift" in changes:
        effects.append({"type": "light_shift", "opacity": int((24 if manga else 16) * intensity)})
    plan = {
        "version": "7.9",
        "module": "NEXORA ENVIRONMENT ANIMATION ENGINE",
        "progress": round(phase, 4),
        "art_mode": art_mode,
        "active": bool(effects),
        "intensity": round(max(0.0, min(1.0, intensity)), 4),
        "effects": effects,
        "capability": "deterministic_storyboard_driven_2d_environment_effects",
        "limitation": "procedural_overlay_not_physical_weather_simulation",
    }
    if not validate_environment_animation_plan(plan):
        raise ValueError("Plan d'animation environnementale invalide.")
    return plan


def validate_environment_animation_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "7.9":
        return False
    if plan.get("art_mode") not in {"cinema_realiste", "manga_animation"}:
        return False
    effects = plan.get("effects")
    if not isinstance(effects, list) or len(effects) > 5:
        return False
    allowed = {"rain", "wind", "fog", "light_flash", "light_shift"}
    seen = set()
    for effect in effects:
        if not isinstance(effect, dict) or effect.get("type") not in allowed:
            return False
        if effect["type"] in seen:
            return False
        seen.add(effect["type"])
        if effect["type"] == "rain":
            drops = effect.get("drops")
            if not isinstance(drops, list) or len(drops) > 10:
                return False
            for drop in drops:
                if not isinstance(drop, dict):
                    return False
                if not 0 <= drop.get("x", -1) <= 639 or not 0 <= drop.get("y", -1) <= 359:
                    return False
                if not 1 <= drop.get("length", 0) <= 16 or not 0 <= drop.get("opacity", -1) <= 150:
                    return False
        elif effect["type"] == "wind":
            if not -8 <= effect.get("sway", 99) <= 8 or not 0 <= effect.get("streaks", -1) <= 4:
                return False
        elif effect["type"] in {"fog", "light_flash", "light_shift"}:
            if not 0 <= effect.get("opacity", -1) <= 55:
                return False
    return plan.get("active") == bool(effects)


def draw_environment_animation(draw, plan: dict) -> None:
    """Draw small translucent overlays; callers supply an RGBA-capable draw context."""
    if not validate_environment_animation_plan(plan):
        return
    manga = plan["art_mode"] == "manga_animation"
    for effect in plan["effects"]:
        kind = effect["type"]
        if kind == "rain":
            color = (205, 225, 255, 145 if manga else 105)
            for drop in effect["drops"]:
                x, y, length = drop["x"], drop["y"], drop["length"]
                draw.line((x, y, x - effect["angle"], y + length),
                          fill=color, width=2 if manga else 1)
        elif kind == "wind":
            color = (220, 238, 245, 115 if manga else 75)
            for index in range(effect["streaks"]):
                y = 95 + index * 34
                x = int((index * 151 + plan["progress"] * 180) % 640)
                draw.arc((x - 28, y, x + 28, y + 12), 190, 345,
                         fill=color, width=2 if manga else 1)
        elif kind == "fog" and effect["opacity"]:
            alpha = effect["opacity"]
            for band in range(2):
                x = (effect["drift"] + band * 270) % 640
                draw.ellipse((x - 130, 190 + band * 28, x + 180, 275 + band * 28),
                             fill=(205, 215, 225, alpha))
        elif kind in {"light_flash", "light_shift"} and effect["opacity"]:
            alpha = effect["opacity"]
            tint = (220, 232, 255, alpha) if kind == "light_flash" else (25, 35, 55, alpha)
            draw.rectangle((0, 0, 639, 359), fill=tint)
