"""NEXORA CHARACTER ENGINE: consistent, customizable lightweight 2D characters."""
from __future__ import annotations
import hashlib
import math
from PIL import ImageDraw

COLOR_PRESETS = {
    "rouge": (190, 65, 78), "bleu": (65, 112, 190),
    "vert": (65, 145, 105), "orange": (205, 125, 55),
    "violet": (135, 85, 175), "noir": (55, 62, 78),
    "rose": (195, 105, 150), "jaune": (190, 155, 55),
}


def create_character_profile(scenes: list[dict]) -> dict:
    """Create a stable character identity from the complete storyboard."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Une liste de scènes est nécessaire.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène doit être un objet.")
    description = " ".join(
        str(scene.get(key, "")) for scene in scenes
        for key in ("title", "story_beat", "visual_prompt", "visual_direction")
    ).lower()
    if any(word in description for word in ("robot", "androïde", "android", "machine")):
        archetype, label = "robot", "Compagnon robot"
    elif any(word in description for word in (
        "exploratrice", "explorateur", "astronaute", "voyageuse",
        "voyageur", "aventurière", "aventurier", "pilote"
    )):
        archetype, label = "explorer", "Explorateur"
    else:
        archetype, label = "protagonist", "Personnage principal"
    digest = hashlib.sha256(description.encode("utf-8")).digest()
    color_name = next((name for name in COLOR_PRESETS if name in description), None)
    suit = COLOR_PRESETS[color_name] if color_name else (
        70 + digest[0] % 100, 95 + digest[1] % 100, 135 + digest[2] % 100
    )
    accent = (150 + digest[3] % 100, 150 + digest[4] % 100, 170 + digest[5] % 80)
    if any(word in description for word in ("sac à dos", "sac", "backpack")):
        accessory = "backpack"
    elif any(word in description for word in ("chapeau", "casquette", "hat")):
        accessory = "hat"
    elif archetype == "robot":
        accessory = "antenna"
    elif archetype == "explorer":
        accessory = "backpack"
    else:
        accessory = "none"
    return {
        "character_id": hashlib.sha256((archetype + description).encode("utf-8")).hexdigest()[:12],
        "archetype": archetype, "label": label,
        "suit_color": suit, "accent_color": accent,
        "color_name": color_name or "personnalisée",
        "accessory": accessory,
        "consistency": "same_profile_all_scenes",
    }


def get_scene_expression(scene: dict) -> str:
    """Select a simple expression for one scene without changing identity."""
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    expressions = {
        "happy": ("heureux", "heureuse", "joie", "sourit", "sourire", "content", "contente"),
        "surprised": ("surpris", "surprise", "étonné", "étonnée", "découvre", "découverte"),
        "concerned": ("inquiet", "inquiète", "peur", "danger", "problème", "triste"),
    }
    for expression, words in expressions.items():
        if any(word in text for word in words):
            return expression
    return "neutral"


def draw_character(draw: ImageDraw.ImageDraw, profile: dict, x: int, y: int,
                   scale: float = 1.0, progress: float = 0.0,
                   expression: str = "neutral", pose: str = "standing") -> None:
    """Draw a recurring 2D character with simple accessory and facial expression."""
    if not isinstance(profile, dict) or profile.get("archetype") not in {
        "robot", "explorer", "protagonist"
    }:
        raise ValueError("Profil de personnage NEXORA invalide.")
    if scale <= 0:
        raise ValueError("L'échelle doit être positive.")
    if expression not in {"neutral", "happy", "surprised", "concerned"}:
        raise ValueError("Expression de personnage inconnue.")
    if pose not in {"standing", "walking", "pointing", "celebrating"}:
        raise ValueError("Pose de personnage inconnue.")
    suit, accent = tuple(profile["suit_color"]), tuple(profile["accent_color"])
    phase = (progress % 1.0) * math.tau * 2
    bob_amount = 3.0 if pose == "walking" else 1.5
    if pose == "celebrating":
        bob_amount = 2.5
    bob = int(round(bob_amount * math.sin(phase)))
    y += bob
    head = (x - 15*scale, y - 58*scale, x + 15*scale, y - 28*scale)
    if profile["archetype"] == "robot":
        draw.rounded_rectangle((x - 20*scale, y - 55*scale, x + 20*scale, y - 17*scale),
                               radius=max(2, int(7*scale)), fill=accent + (255,))
        eye_y = y - 39*scale
        draw.ellipse((x - 11*scale, eye_y - 3*scale, x - 5*scale, eye_y + 3*scale),
                     fill=(20, 28, 45, 255))
        draw.ellipse((x + 5*scale, eye_y - 3*scale, x + 11*scale, eye_y + 3*scale),
                     fill=(20, 28, 45, 255))
        mouth_y = y - 27*scale
        draw.line((x - 6*scale, mouth_y, x + 6*scale, mouth_y),
                  fill=(20, 28, 45, 255), width=max(1, int(2*scale)))
        if profile.get("accessory") == "antenna":
            draw.line((x, y - 55*scale, x, y - 68*scale),
                      fill=accent + (255,), width=max(2, int(3*scale)))
            draw.ellipse((x - 4*scale, y - 73*scale, x + 4*scale, y - 65*scale),
                         fill=suit + (255,))
    else:
        draw.ellipse(head, fill=accent + (255,),
                     outline=(235, 240, 255, 255), width=max(1, int(2*scale)))
        eye_y = y - 45*scale
        for eye_x in (x - 6*scale, x + 6*scale):
            draw.ellipse((eye_x - 1.8*scale, eye_y - 1.8*scale,
                          eye_x + 1.8*scale, eye_y + 1.8*scale),
                         fill=(25, 32, 48, 255))
        mouth_y = y - 37*scale
        if expression == "happy":
            draw.arc((x - 6*scale, mouth_y - 3*scale, x + 6*scale, mouth_y + 5*scale),
                     5, 175, fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
        elif expression == "surprised":
            draw.ellipse((x - 2*scale, mouth_y, x + 2*scale, mouth_y + 5*scale),
                         outline=(25, 32, 48, 255), width=max(1, int(2*scale)))
        elif expression == "concerned":
            draw.arc((x - 6*scale, mouth_y, x + 6*scale, mouth_y + 8*scale),
                     185, 350, fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
        else:
            draw.line((x - 4*scale, mouth_y + 2*scale, x + 4*scale, mouth_y + 2*scale),
                      fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
        if profile["archetype"] == "explorer":
            draw.arc((x - 18*scale, y - 61*scale, x + 18*scale, y - 25*scale),
                     180, 360, fill=(235, 240, 255, 255), width=max(2, int(3*scale)))
        if profile.get("accessory") == "hat":
            draw.rectangle((x - 19*scale, y - 59*scale, x + 19*scale, y - 54*scale),
                           fill=suit + (255,))
            draw.rectangle((x - 11*scale, y - 70*scale, x + 11*scale, y - 58*scale),
                           fill=suit + (255,))
    draw.rounded_rectangle((x - 17*scale, y - 28*scale, x + 17*scale, y + 15*scale),
                           radius=max(2, int(7*scale)), fill=suit + (255,))
    if profile.get("accessory") == "backpack":
        draw.rounded_rectangle((x + 13*scale, y - 22*scale, x + 24*scale, y + 10*scale),
                               radius=max(2, int(3*scale)), fill=accent + (255,))
    limb = max(2, int(5*scale))
    stride = 7.0 * scale * math.sin(phase) if pose == "walking" else 0.0
    left_foot = (x - 12*scale - stride, y + 34*scale + max(0, stride * 0.35))
    right_foot = (x + 12*scale + stride, y + 34*scale + max(0, -stride * 0.35))
    draw.line((x - 9*scale, y + 12*scale, *left_foot), fill=suit + (255,), width=limb)
    draw.line((x + 9*scale, y + 12*scale, *right_foot), fill=suit + (255,), width=limb)
    arm_swing = 5.0 * scale * math.sin(phase)
    if pose == "celebrating":
        lift = 3.0 * scale * math.sin(phase)
        left_hand = (x - 30*scale, y - 42*scale - lift)
        right_hand = (x + 30*scale, y - 42*scale - lift)
    elif pose == "pointing":
        left_hand = (x - 25*scale, y - 2*scale + arm_swing * 0.35)
        right_hand = (x + 34*scale, y - 27*scale)
    else:
        swing = arm_swing if pose == "walking" else 0.0
        left_hand = (x - 25*scale, y - 2*scale - swing)
        right_hand = (x + 25*scale, y - 2*scale + swing)
    draw.line((x - 14*scale, y - 18*scale, *left_hand), fill=accent + (255,), width=limb)
    draw.line((x + 14*scale, y - 18*scale, *right_hand), fill=accent + (255,), width=limb)
    for hand_x, hand_y in (left_hand, right_hand):
        draw.ellipse((hand_x - 3*scale, hand_y - 3*scale,
                      hand_x + 3*scale, hand_y + 3*scale), fill=accent + (255,))


def get_scene_pose(scene: dict) -> str:
    """Choose a deterministic body pose from explicit scene wording."""
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un objet.")
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    cues = (
        ("celebrating", ("célèbre", "célébration", "victoire", "triomphe", "fête")),
        ("pointing", ("montre", "désigne", "pointe", "indique", "observe au loin")),
        ("walking", ("marche", "avance", "court", "voyage", "se déplace", "explore")),
    )
    for pose, words in cues:
        if any(word in text for word in words):
            return pose
    return "standing"
