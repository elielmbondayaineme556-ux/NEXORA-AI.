"""NEXORA ENVIRONMENT PHYSICS ENGINE V8.0.

A bounded, deterministic 2D response layer for explicitly declared
environmental objects. This is a lightweight visual approximation, not a
physical simulation.
"""
from __future__ import annotations

import math


def create_environment_physics_plan(
    scene: dict, animation_plan: dict, progress: float = 0.0
) -> dict:
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un dictionnaire valide.")
    if not isinstance(animation_plan, dict):
        raise TypeError("Le plan d'animation doit être un dictionnaire valide.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress):
        raise ValueError("La progression doit être un nombre fini.")
    phase = max(0.0, min(1.0, float(progress)))
    effects = animation_plan.get("effects", [])
    wind = next((item for item in effects if item.get("type") == "wind"), None)
    rain = next((item for item in effects if item.get("type") == "rain"), None)
    wind_force = 0.0 if wind is None else max(-1.0, min(1.0, wind.get("sway", 0) / 8.0))
    # A damped response lags the force slightly, avoiding rigid synchronized motion.
    response = wind_force * (1.0 - math.exp(-4.0 * phase)) * 0.82
    declared = scene.get("environment_objects", [])
    objects = []
    if isinstance(declared, list):
        for index, item in enumerate(declared[:8]):
            if not isinstance(item, dict):
                continue
            kind = item.get("type")
            if kind not in {"leaf", "cloth", "paper", "branch"}:
                continue
            x, y = item.get("x", 320), item.get("y", 180)
            if isinstance(x, bool) or not isinstance(x, (int, float)):
                continue
            if isinstance(y, bool) or not isinstance(y, (int, float)):
                continue
            x, y = max(0, min(639, int(x))), max(0, min(359, int(y)))
            multiplier = {"leaf": 1.0, "cloth": 0.8, "paper": 1.25, "branch": 0.55}[kind]
            objects.append({
                "id": str(item.get("id", f"environment_object_{index + 1}"))[:48],
                "type": kind, "x": x, "y": y,
                "rotation": round(max(-18.0, min(18.0, response * 18.0 * multiplier)), 3),
                "displacement": round(max(-12.0, min(12.0, response * 12.0 * multiplier)), 3),
            })
    surface = scene.get("environment_surface")
    ripples = []
    if rain is not None and surface == "water":
        for index in range(3):
            x = (index * 193 + int(phase * 71)) % 640
            y = 235 + index * 24
            ripples.append({"x": x, "y": y, "radius": 3 + index})
    plan = {
        "version": "8.0",
        "module": "NEXORA ENVIRONMENT PHYSICS ENGINE",
        "progress": round(phase, 4),
        "wind_force": round(wind_force, 4),
        "damped_response": round(response, 4),
        "objects": objects,
        "water_ripples": ripples,
        "active": bool(objects or ripples),
        "capability": "bounded_deterministic_2d_environmental_response",
        "limitation": "visual_approximation_without_collision_or_fluid_simulation",
    }
    if not validate_environment_physics_plan(plan):
        raise ValueError("Plan physique environnemental invalide.")
    return plan


def validate_environment_physics_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "8.0":
        return False
    if not -1.0 <= plan.get("wind_force", 99) <= 1.0:
        return False
    if not -1.0 <= plan.get("damped_response", 99) <= 1.0:
        return False
    objects, ripples = plan.get("objects"), plan.get("water_ripples")
    if not isinstance(objects, list) or len(objects) > 8:
        return False
    if not isinstance(ripples, list) or len(ripples) > 3:
        return False
    for item in objects:
        if not isinstance(item, dict) or item.get("type") not in {"leaf", "cloth", "paper", "branch"}:
            return False
        if not 0 <= item.get("x", -1) <= 639 or not 0 <= item.get("y", -1) <= 359:
            return False
        if not -18 <= item.get("rotation", 99) <= 18 or not -12 <= item.get("displacement", 99) <= 12:
            return False
    for ripple in ripples:
        if not isinstance(ripple, dict) or not 0 <= ripple.get("x", -1) <= 639:
            return False
        if not 0 <= ripple.get("y", -1) <= 359 or not 1 <= ripple.get("radius", 0) <= 8:
            return False
    return plan.get("active") == bool(objects or ripples)


def draw_environment_physics(draw, plan: dict) -> None:
    if not validate_environment_physics_plan(plan):
        return
    for item in plan["objects"]:
        x, y = item["x"], item["y"]
        dx = int(round(item["displacement"]))
        color = (116, 165, 104, 210) if item["type"] in {"leaf", "branch"} else (225, 220, 195, 210)
        if item["type"] == "branch":
            draw.line((x, y + 8, x + dx, y - 8), fill=color, width=3)
        else:
            draw.line((x, y, x + dx + 4, y - 3), fill=color, width=2)
    for ripple in plan["water_ripples"]:
        x, y, radius = ripple["x"], ripple["y"], ripple["radius"]
        draw.arc((x - radius, y - 2, x + radius, y + 2), 190, 350,
                 fill=(205, 232, 245, 150), width=1)
