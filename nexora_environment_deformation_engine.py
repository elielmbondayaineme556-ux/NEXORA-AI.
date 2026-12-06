"""NEXORA ENVIRONMENT DEFORMATION ENGINE V8.1.

Produces restrained, fictional 2D set-deformation cues from explicit storyboard
events. It is a visual effect planner, not a damage or structural simulation.
"""
from __future__ import annotations

import math


_ALLOWED_EVENTS = {"deformation", "crumble", "break_apart"}
_ALLOWED_MATERIALS = {"stone", "wood", "glass", "generic"}


def create_environment_deformation_plan(scene: dict, progress: float = 0.0) -> dict:
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un dictionnaire valide.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress):
        raise ValueError("La progression doit être un nombre fini.")
    phase = max(0.0, min(1.0, float(progress)))
    declared = scene.get("environment_events", [])
    events = []
    if isinstance(declared, list):
        for index, event in enumerate(declared[:4]):
            if not isinstance(event, dict) or event.get("type") not in _ALLOWED_EVENTS:
                continue
            x, y = event.get("x", 320), event.get("y", 180)
            if isinstance(x, bool) or not isinstance(x, (int, float)):
                continue
            if isinstance(y, bool) or not isinstance(y, (int, float)):
                continue
            x, y = max(0, min(639, int(x))), max(0, min(359, int(y)))
            material = event.get("material", "generic")
            if material not in _ALLOWED_MATERIALS:
                material = "generic"
            envelope = max(0.0, min(1.0, phase * 1.8))
            if event["type"] == "deformation":
                amount = round(5.0 * envelope, 3)
                fragments = []
            else:
                amount = round(8.0 * envelope, 3)
                fragments = []
                if phase >= 0.25:
                    for piece in range(4):
                        angle = (piece * math.tau / 4.0) + index * 0.37
                        distance = min(18.0, (phase - 0.25) * 24.0)
                        fragments.append({
                            "x": round(max(0.0, min(639.0, x + math.cos(angle) * distance)), 2),
                            "y": round(max(0.0, min(359.0, y + math.sin(angle) * distance)), 2),
                            "size": 3 + (piece % 2),
                        })
            events.append({
                "id": str(event.get("id", f"deformation_{index + 1}"))[:48],
                "type": event["type"], "material": material,
                "x": x, "y": y, "amount": amount,
                "crack_count": 2 if event["type"] in {"deformation", "break_apart"} else 0,
                "fragments": fragments,
                "opacity": int(150 * envelope),
            })
    plan = {
        "version": "8.1",
        "module": "NEXORA ENVIRONMENT DEFORMATION ENGINE",
        "progress": round(phase, 4),
        "events": events,
        "active": bool(events),
        "style": "fictional_non_graphic_cinematic_set_effect",
        "limitation": "procedural_2d_overlay_without_structural_or_physical_damage_simulation",
    }
    if not validate_environment_deformation_plan(plan):
        raise ValueError("Plan de déformation environnementale invalide.")
    return plan


def validate_environment_deformation_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "8.1":
        return False
    events = plan.get("events")
    if not isinstance(events, list) or len(events) > 4:
        return False
    for event in events:
        if not isinstance(event, dict) or event.get("type") not in _ALLOWED_EVENTS:
            return False
        if event.get("material") not in _ALLOWED_MATERIALS:
            return False
        if not 0 <= event.get("x", -1) <= 639 or not 0 <= event.get("y", -1) <= 359:
            return False
        if not 0 <= event.get("amount", -1) <= 8 or not 0 <= event.get("opacity", -1) <= 150:
            return False
        if not 0 <= event.get("crack_count", -1) <= 2:
            return False
        fragments = event.get("fragments")
        if not isinstance(fragments, list) or len(fragments) > 4:
            return False
        for fragment in fragments:
            if not isinstance(fragment, dict):
                return False
            if not 0 <= fragment.get("x", -1) <= 639 or not 0 <= fragment.get("y", -1) <= 359:
                return False
            if not 1 <= fragment.get("size", 0) <= 4:
                return False
    return plan.get("active") == bool(events)


def draw_environment_deformation(draw, plan: dict) -> None:
    if not validate_environment_deformation_plan(plan):
        return
    palette = {
        "stone": (190, 190, 185, 180),
        "wood": (155, 112, 78, 185),
        "glass": (195, 225, 245, 190),
        "generic": (205, 205, 205, 170),
    }
    for event in plan["events"]:
        x, y = event["x"], event["y"]
        color = palette[event["material"]]
        alpha = event["opacity"]
        if event["type"] in {"deformation", "break_apart"}:
            draw.line((x - 7, y - 5, x, y, x + 5, y - 8),
                      fill=(*color[:3], alpha), width=2)
            if event["crack_count"] > 1:
                draw.line((x, y, x - 4, y + 8),
                          fill=(*color[:3], alpha), width=1)
        if event["type"] == "crumble":
            draw.arc((x - 9, y - 7, x + 9, y + 7), 190, 350,
                     fill=(*color[:3], alpha), width=2)
        for fragment in event["fragments"]:
            fx, fy, size = fragment["x"], fragment["y"], fragment["size"]
            draw.polygon([(fx, fy - size), (fx + size, fy + size),
                          (fx - size, fy + size)],
                         fill=(*color[:3], alpha))
