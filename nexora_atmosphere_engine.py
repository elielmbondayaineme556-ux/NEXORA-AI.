"""NEXORA ATMOSPHERE ENGINE V3.7: deterministic, lightweight scene ambience."""

from __future__ import annotations

import math


_THEMES = {
    "space": ("star_particles", (190, 215, 255), 0.72),
    "city": ("urban_haze", (180, 165, 220), 0.38),
    "nature": ("pollen_mist", (210, 232, 190), 0.42),
    "ocean": ("sea_spray", (170, 220, 238), 0.48),
    "desert": ("dust_haze", (235, 190, 135), 0.46),
    "village": ("ambient_dust", (225, 211, 170), 0.32),
    "abstract": ("soft_haze", (185, 200, 235), 0.24),
}


def get_scene_atmosphere_plan(scene: dict | None, progress: float = 0.5) -> dict:
    """Build a deterministic atmosphere plan without randomness or heavy assets."""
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
    if theme not in _THEMES:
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

    effect, color, intensity = _THEMES[theme]
    particles = []
    for index in range(10):
        # Fixed coordinates and bounded drift keep output reproducible.
        x0 = (37 + index * 67) % 620
        y = 24 + (index * 29) % 145
        speed = 7 + (index % 4) * 3
        x = int((x0 + phase * speed * (1 if index % 2 == 0 else -1)) % 620) + 10
        particles.append({
            "id": f"atmosphere-{index + 1:02d}",
            "x": x,
            "y": y,
            "radius": 1 + index % 2,
            "opacity": int(45 + intensity * 105),
        })

    return {
        "module": "NEXORA ATMOSPHERE ENGINE",
        "theme": theme,
        "effect": effect,
        "progress": round(phase, 4),
        "intensity": intensity,
        "color": list(color),
        "particles": particles,
        "capability": "deterministic_lightweight_atmospheric_particles_and_haze",
    }


def draw_scene_atmosphere(draw, plan: dict) -> None:
    """Draw subtle atmosphere cues in the upper scene, clear of character and title panel."""
    if not isinstance(plan, dict):
        return
    color = plan.get("color", [190, 205, 225])
    if not isinstance(color, (list, tuple)) or len(color) != 3:
        color = (190, 205, 225)
    color = tuple(max(0, min(255, int(channel))) for channel in color)
    intensity = max(0.0, min(1.0, float(plan.get("intensity", 0.2))))
    haze_alpha = int(8 + intensity * 18)
    draw.ellipse((30, 18, 610, 174), fill=color + (haze_alpha,))
    particles = plan.get("particles", [])
    if not isinstance(particles, list):
        return
    for particle in particles[:16]:
        if not isinstance(particle, dict):
            continue
        try:
            x = max(0, min(639, int(particle.get("x", 0))))
            y = max(0, min(190, int(particle.get("y", 0))))
            radius = max(1, min(3, int(particle.get("radius", 1))))
            opacity = max(0, min(150, int(particle.get("opacity", 60))))
        except (TypeError, ValueError):
            continue
        draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                     fill=color + (opacity,))
