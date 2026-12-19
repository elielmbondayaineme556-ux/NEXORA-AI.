"""V13.3: procedural action pacing for cinematic camera motion."""
import math

def create_action_plan(scene):
    text = " ".join(str(scene.get(k, "")) for k in ("description", "action", "title", "text")).lower()
    energetic = any(word in text for word in ("course", "courir", "poursuite", "action", "run", "chase", "combat"))
    return {"intensity": 1.0 if energetic else 0.35, "version": "13.3"}

def refine_action_camera(transform, plan, progress):
    if not isinstance(transform, dict) or not math.isfinite(progress) or not 0 <= progress <= 1:
        raise ValueError("Paramètres caméra invalides.")
    intensity = float(plan["intensity"])
    if not 0 <= intensity <= 1:
        raise ValueError("Intensité invalide.")
    result = dict(transform)
    # Smooth acceleration and deceleration; no extra displacement at scene edges.
    pulse = math.sin(math.pi * progress) ** 2
    result["offset_y"] = max(-60.0, min(60.0, float(result.get("offset_y", 0)) + 3 * intensity * pulse))
    return result
