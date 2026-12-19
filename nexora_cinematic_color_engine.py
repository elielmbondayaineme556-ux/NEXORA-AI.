"""V12.3: subtle, deterministic RGB color grading."""
from PIL import Image, ImageEnhance


def create_color_plan(scene):
    if not isinstance(scene, dict):
        raise ValueError("Scène invalide.")
    text = " ".join(str(scene.get(k, "")) for k in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    if any(word in text for word in ("nuit", "nocturne", "night")):
        return {"version": "12.3", "mood": "night", "gains": (0.98, 1.0, 1.04), "saturation": 0.97}
    if any(word in text for word in ("coucher de soleil", "sunset", "aurore")):
        return {"version": "12.3", "mood": "warm", "gains": (1.04, 1.0, 0.97), "saturation": 1.03}
    return {"version": "12.3", "mood": "neutral", "gains": (1.0, 1.0, 1.0), "saturation": 1.0}


def apply_color_grade(image, plan):
    if image.mode != "RGB" or plan.get("version") != "12.3":
        raise ValueError("Image ou plan colorimétrique invalide.")
    gains = plan.get("gains")
    saturation = plan.get("saturation")
    if (not isinstance(gains, (tuple, list)) or len(gains) != 3
            or any(type(g) not in (int, float) or not 0.95 <= g <= 1.05 for g in gains)
            or type(saturation) not in (int, float) or not 0.95 <= saturation <= 1.05):
        raise ValueError("Réglages colorimétriques invalides.")
    if tuple(gains) == (1.0, 1.0, 1.0) and saturation == 1.0:
        return image
    lut = [max(0, min(255, round(i * gain))) for gain in gains for i in range(256)]
    result = image.point(lut)
    return ImageEnhance.Color(result).enhance(saturation) if saturation != 1.0 else result
