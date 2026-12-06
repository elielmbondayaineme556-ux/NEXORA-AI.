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
        "happy": ("heureux", "heureuse", "joie", "joyeusement", "avec joie", "sourit", "sourire", "content", "contente", "ravi"),
        "surprised": ("surpris", "surprise", "étonné", "étonnée", "étonnement", "découvre", "découverte", "incroyable"),
        "concerned": ("inquiet", "inquiète", "peur", "danger", "problème", "triste", "préoccupé"),
        "curious": ("curieux", "curieuse", "se demande", "cherche à comprendre", "intrigué", "intriguée"),
        "determined": ("déterminé", "déterminée", "détermination", "avec détermination", "courage", "résolu", "résolue", "décide d'avancer"),
        "calm": ("calme", "paisible", "serein", "sereine", "tranquille", "apaisé", "apaisée"),
    }
    for expression, words in expressions.items():
        if any(word in text for word in words):
            return expression
    return "neutral"



def get_scene_emotion_plan(scene: dict) -> dict:
    """Coordinate a scene's facial emotion, body pose and prop gesture."""
    if not isinstance(scene, dict):
        return {"emotion": "neutral", "pose": "standing", "gesture": "idle",
                "interaction": None, "module": "NEXORA CHARACTER EMOTION ENGINE"}
    emotion = get_scene_expression(scene)
    pose = get_scene_pose(scene)
    interaction = get_scene_interaction(scene)
    gesture_by_action = {
        "hold": "hold_prop", "show": "present_prop",
        "inspect": "inspect_prop", "touch": "reach_to_prop",
    }
    if interaction is not None:
        gesture = gesture_by_action[interaction["action"]]
    else:
        gesture = {
            "walking": "walk_cycle", "pointing": "point",
            "celebrating": "celebrate", "standing": "idle",
        }[pose]
    return {
        "emotion": emotion, "pose": pose, "gesture": gesture,
        "interaction": interaction,
        "module": "NEXORA CHARACTER EMOTION ENGINE",
    }



def draw_character(draw: ImageDraw.ImageDraw, profile: dict, x: int, y: int,
                   scale: float = 1.0, progress: float = 0.0,
                   expression: str = "neutral", pose: str = "standing",
                   interaction: dict | None = None,
                   gesture: str | None = None,
                   art_mode: str = "cinema_realiste",
                   pacing: str = "normal",
                   mouth_opening: float = 0.0,
                   mouth_shape: str = "closed",
                   body_language_plan: dict | None = None,
                   gaze_direction: str = "forward",
                   gesture_plan: dict | None = None) -> None:
    """Draw a recurring 2D character with simple accessory and facial expression."""
    if not isinstance(profile, dict) or profile.get("archetype") not in {
        "robot", "explorer", "protagonist"
    }:
        raise ValueError("Profil de personnage NEXORA invalide.")
    if scale <= 0:
        raise ValueError("L'échelle doit être positive.")
    if gaze_direction not in {"left", "right", "forward"}:
        raise ValueError("Direction de regard invalide.")
    if (not isinstance(mouth_opening, (int, float)) or isinstance(mouth_opening, bool)
            or not 0.0 <= mouth_opening <= 0.84):
        raise ValueError("L'ouverture de bouche doit être comprise entre 0 et 0.84.")
    if mouth_shape not in {"closed", "open", "wide", "rounded"}:
        raise ValueError("Forme de bouche inconnue.")
    if expression not in {"neutral", "happy", "surprised", "concerned",
                          "curious", "determined", "calm"}:
        raise ValueError("Expression de personnage inconnue.")
    if pose not in {"standing", "walking", "pointing", "celebrating"}:
        raise ValueError("Pose de personnage inconnue.")
    if interaction is not None:
        if not isinstance(interaction, dict) or interaction.get("action") not in {
            "hold", "show", "inspect", "touch"
        } or not isinstance(interaction.get("name"), str):
            raise ValueError("Interaction de personnage invalide.")
    gesture_aliases = {
        "hold": "hold_prop", "show": "present_prop",
        "inspect": "inspect_prop", "touch": "reach_to_prop",
    }
    if gesture is None:
        gesture = gesture_aliases.get(interaction["action"], "idle") if interaction else {
            "walking": "walk_cycle", "pointing": "point",
            "celebrating": "celebrate", "standing": "idle",
        }[pose]
    if gesture not in {"idle", "walk_cycle", "point", "celebrate",
                       "hold_prop", "present_prop", "inspect_prop", "reach_to_prop"}:
        raise ValueError("Geste de personnage inconnu.")
    if interaction is not None and gesture not in {
        "hold_prop", "present_prop", "inspect_prop", "reach_to_prop"
    }:
        raise ValueError("Le geste ne correspond pas à l'interaction avec l'objet.")
    from nexora_character_eye_engine import get_character_eye_plan
    from nexora_character_body_language_engine import (
        get_character_body_language_plan, validate_character_body_language_plan,
    )
    if body_language_plan is None:
        body_language_plan = get_character_body_language_plan(
            expression, progress, pacing
        )
    if not validate_character_body_language_plan(body_language_plan):
        raise ValueError("Plan de langage corporel invalide.")
    eye_plan = get_character_eye_plan(progress, pacing, expression)
    eye_opening = eye_plan["eye_opening"]
    gaze_x = eye_plan["gaze_x"] * scale
    if gaze_direction == "left":
        gaze_x -= 1.5 * scale
    elif gaze_direction == "right":
        gaze_x += 1.5 * scale
    gaze_y = eye_plan["gaze_y"] * scale
    suit, accent = tuple(profile["suit_color"]), tuple(profile["accent_color"])
    phase = (progress % 1.0) * math.tau * 2
    bob_amount = 3.0 if pose == "walking" else 1.5
    if pose == "celebrating":
        bob_amount = 2.5
    bob = int(round(bob_amount * math.sin(phase)))
    y += bob
    body_lean = body_language_plan["body_lean"] * 18.0 * scale
    head_tilt_offset = body_language_plan["head_tilt"] * 8.0 * scale
    if gesture_plan is not None:
        from nexora_character_gesture_engine import validate_character_gesture_plan
        if not validate_character_gesture_plan(gesture_plan):
            raise ValueError("Plan de geste invalide.")
        head_tilt_offset += gesture_plan["head_nod"] * scale
    head = (x - 15*scale + body_lean * 0.35, y - 58*scale + head_tilt_offset,
            x + 15*scale + body_lean * 0.35, y - 28*scale + head_tilt_offset)
    if profile["archetype"] == "robot":
        draw.rounded_rectangle((x - 20*scale, y - 55*scale, x + 20*scale, y - 17*scale),
                               radius=max(2, int(7*scale)), fill=accent + (255,))
        eye_y = y - 39*scale + gaze_y + head_tilt_offset
        eye_color = (20, 28, 45, 255)
        for eye_x in (x - 8*scale, x + 8*scale):
            if eye_opening <= 0.35:
                draw.line((eye_x - 3*scale, eye_y, eye_x + 3*scale, eye_y),
                          fill=eye_color, width=max(1, int(2*scale)))
            else:
                half_height = 3*scale*eye_opening
                draw.ellipse((eye_x - 3*scale + gaze_x, eye_y - half_height,
                              eye_x + 3*scale + gaze_x, eye_y + half_height),
                             fill=eye_color)
        mouth_y = y - 27*scale
        if mouth_opening > 0.04:
            mouth_width = (8 if mouth_shape == "wide" else 5) * scale
            mouth_height = max(2.0, 8 * scale * mouth_opening)
            draw.ellipse((x - mouth_width, mouth_y - mouth_height / 2,
                          x + mouth_width, mouth_y + mouth_height / 2),
                         fill=(20, 28, 45, 255))
        else:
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
        eye_y = y - 45*scale + gaze_y + head_tilt_offset
        eye_radius = 2.3 if expression in {"surprised", "curious"} else 1.8
        eye_offset = 1.0*scale if expression == "curious" else 0.0
        for eye_x in (x - 6*scale, x + 6*scale):
            center_x = eye_x + gaze_x
            if eye_opening <= 0.35:
                draw.line((center_x - eye_radius*scale, eye_y - eye_offset,
                           center_x + eye_radius*scale, eye_y - eye_offset),
                          fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
            else:
                half_height = eye_radius*scale*eye_opening
                draw.ellipse((center_x - eye_radius*scale, eye_y - half_height - eye_offset,
                              center_x + eye_radius*scale, eye_y + half_height - eye_offset),
                             fill=(25, 32, 48, 255))
        mouth_y = y - 37*scale
        if expression == "curious":
            draw.line((x - 10*scale, eye_y - 7*scale, x - 3*scale, eye_y - 8*scale),
                      fill=(65, 48, 45, 255), width=max(1, int(2*scale)))
            draw.line((x + 3*scale, eye_y - 5*scale, x + 10*scale, eye_y - 7*scale),
                      fill=(65, 48, 45, 255), width=max(1, int(2*scale)))
        elif expression == "determined":
            draw.line((x - 10*scale, eye_y - 5*scale, x - 3*scale, eye_y - 2*scale),
                      fill=(65, 48, 45, 255), width=max(1, int(2*scale)))
            draw.line((x + 3*scale, eye_y - 2*scale, x + 10*scale, eye_y - 5*scale),
                      fill=(65, 48, 45, 255), width=max(1, int(2*scale)))
        elif expression == "calm":
            draw.arc((x - 10*scale, eye_y - 3*scale, x - 2*scale, eye_y + 3*scale),
                     10, 170, fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
            draw.arc((x + 2*scale, eye_y - 3*scale, x + 10*scale, eye_y + 3*scale),
                     10, 170, fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
        if mouth_opening > 0.04:
            mouth_width = (7 if mouth_shape == "wide" else 4.5) * scale
            mouth_height = max(2.0, 8 * scale * mouth_opening)
            draw.ellipse((x - mouth_width, mouth_y - mouth_height / 2,
                          x + mouth_width, mouth_y + mouth_height / 2),
                         fill=(35, 25, 34, 255), outline=(25, 32, 48, 255),
                         width=max(1, int(1.5*scale)))
        elif expression == "happy":
            draw.arc((x - 6*scale, mouth_y - 3*scale, x + 6*scale, mouth_y + 5*scale),
                     5, 175, fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
        elif expression == "surprised":
            draw.ellipse((x - 2*scale, mouth_y, x + 2*scale, mouth_y + 5*scale),
                         outline=(25, 32, 48, 255), width=max(1, int(2*scale)))
        elif expression == "concerned":
            draw.arc((x - 6*scale, mouth_y, x + 6*scale, mouth_y + 8*scale),
                     185, 350, fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
        elif expression == "determined":
            draw.line((x - 5*scale, mouth_y + 3*scale, x + 5*scale, mouth_y + 3*scale),
                      fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
        elif expression == "calm":
            draw.arc((x - 5*scale, mouth_y - 1*scale, x + 5*scale, mouth_y + 5*scale),
                     5, 175, fill=(25, 32, 48, 255), width=max(1, int(2*scale)))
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
    from nexora_character_expression_renderer import draw_expression_details
    draw_expression_details(draw, x, y, scale, expression, art_mode,
                            profile["archetype"], progress=progress)
    torso_shift = body_lean
    draw.rounded_rectangle((x - 17*scale + torso_shift, y - 28*scale,
                             x + 17*scale + torso_shift, y + 15*scale),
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
    arm_swing = (5.0 * scale * math.sin(phase)
                 * body_language_plan["arm_swing"])
    if pose == "celebrating":
        lift = 3.0 * scale * math.sin(phase)
        left_hand = (x - 30*scale, y - 42*scale - lift)
        right_hand = (x + 30*scale, y - 42*scale - lift)
    elif interaction is not None:
        gesture_wave = (math.sin(phase) * 2.5 * scale
                        * body_language_plan["gesture_intensity"])
        gesture_reach = 5.0 * scale * math.sin(phase * 0.5)
        left_hand = (x - 25*scale, y - 2*scale + arm_swing * 0.2)
        if gesture == "present_prop":
            right_hand = (x + 39*scale, y - 37*scale - gesture_wave)
        elif gesture == "inspect_prop":
            right_hand = (x + 32*scale, y - 43*scale + gesture_wave)
        elif gesture == "reach_to_prop":
            right_hand = (x + 31*scale + gesture_reach, y - 14*scale - gesture_wave)
        else:
            right_hand = (x + 36*scale, y - 27*scale + gesture_wave * 0.25)
    elif pose == "pointing":
        left_hand = (x - 25*scale, y - 2*scale + arm_swing * 0.35)
        right_hand = (x + 36*scale, y - 27*scale)
    else:
        swing = arm_swing if pose == "walking" else 0.0
        left_hand = (x - 25*scale, y - 2*scale - swing)
        right_hand = (x + 25*scale, y - 2*scale + swing)
    if gesture_plan is not None:
        lift = gesture_plan["arm_lift"] * scale
        reach = gesture_plan["arm_reach"] * scale
        cue = gesture_plan["gesture"]
        if cue == "open_hand":
            right_hand = (x + 31*scale + reach, y - 17*scale - lift)
        elif cue == "small_nod":
            left_hand = (x - 25*scale, y - 2*scale - lift * 0.18)
            right_hand = (x + 25*scale, y - 2*scale - lift * 0.18)
        elif cue == "group_attention":
            left_hand = (x - 29*scale - reach * 0.3, y - 12*scale - lift * 0.35)
    shoulder_shift = body_lean
    draw.line((x - 14*scale + shoulder_shift, y - 18*scale, *left_hand), fill=accent + (255,), width=limb)
    draw.line((x + 14*scale + shoulder_shift, y - 18*scale, *right_hand), fill=accent + (255,), width=limb)
    if interaction is not None:
        px, py = right_hand[0] + 8*scale, right_hand[1] - 4*scale
        name = interaction["name"].lower()
        if any(word in name for word in ("carte", "livre", "carnet")):
            draw.rectangle((px - 9*scale, py - 7*scale, px + 9*scale, py + 7*scale),
                           fill=(205, 177, 125, 255), outline=accent + (255,))
            draw.line((px, py - 5*scale, px, py + 5*scale),
                      fill=(80, 58, 42, 255), width=max(1, int(scale)))
        elif any(word in name for word in ("cristal", "gemme")):
            draw.polygon([(px, py - 10*scale), (px + 7*scale, py),
                          (px, py + 10*scale), (px - 7*scale, py)],
                         fill=accent + (255,), outline=(245, 248, 255, 255))
        elif any(word in name for word in ("cle", "clé")):
            draw.ellipse((px - 6*scale, py - 6*scale, px + 6*scale, py + 6*scale),
                         outline=(235, 210, 135, 255), width=max(2, int(3*scale)))
            draw.line((px + 5*scale, py, px + 14*scale, py),
                      fill=(235, 210, 135, 255), width=max(2, int(3*scale)))
        elif "fleur" in name:
            draw.ellipse((px - 5*scale, py - 9*scale, px + 5*scale, py + 1*scale),
                         fill=(238, 140, 175, 255))
            draw.ellipse((px - 9*scale, py - 4*scale, px + 1*scale, py + 6*scale),
                         fill=(238, 140, 175, 255))
            draw.ellipse((px + 1*scale, py - 4*scale, px + 9*scale, py + 6*scale),
                         fill=(238, 140, 175, 255))
            draw.ellipse((px - 3*scale, py - 3*scale, px + 3*scale, py + 3*scale),
                         fill=(255, 220, 120, 255))
        else:
            draw.ellipse((px - 7*scale, py - 7*scale, px + 7*scale, py + 7*scale),
                         fill=accent + (255,), outline=(245, 248, 255, 255))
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


def get_scene_interaction(scene: dict) -> dict | None:
    """Plan a deterministic character/prop interaction from explicit scene cues."""
    if not isinstance(scene, dict):
        raise TypeError("La scène doit être un objet.")
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    action_cues = (
        ("hold", ("tient", "porte", "saisit", "garde dans ses mains", "prend")),
        ("show", ("montre", "présente", "presente", "brandit")),
        ("inspect", ("regarde", "observe", "examine", "contemple")),
        ("touch", ("touche", "effleure")),
    )
    action = next((name for name, cues in action_cues
                   if any(cue in text for cue in cues)), None)
    if action is None:
        return None
    references = scene.get("asset_refs", [])
    if not isinstance(references, list):
        return None
    object_cues = {
        "carte": ("carte", "map"), "livre": ("livre", "book"),
        "carnet": ("carnet", "notebook"), "cristal": ("cristal", "gemme", "crystal"),
        "clé": ("clé", "cle", "key"), "fleur": ("fleur", "flower"),
        "lampe": ("lampe", "lumière", "lumiere", "light"),
    }
    for asset in references:
        if not isinstance(asset, dict) or asset.get("category") != "prop":
            continue
        asset_id, name = asset.get("asset_id"), asset.get("name")
        if not isinstance(asset_id, str) or not isinstance(name, str):
            continue
        label = name.lower()
        cues = next((values for key, values in object_cues.items()
                     if key in label or label in key), (label,))
        if any(cue in text for cue in cues):
            return {"action": action, "asset_id": asset_id, "name": name,
                    "side": "right", "module": "NEXORA CHARACTER INTERACTION"}
    return None


def get_scene_interaction_plan(scene: dict) -> dict:
    """Coordinate a grounded interaction with a catalog prop or known environment."""
    empty = {"target_type": "none", "action": "none", "target_id": None,
             "target_name": None, "gesture": "idle", "focus_hint": "none",
             "module": "NEXORA CHARACTER SCENE INTERACTION"}
    if not isinstance(scene, dict):
        return empty.copy()
    prop = get_scene_interaction(scene)
    if prop is not None:
        gesture = {"hold": "hold_prop", "show": "present_prop",
                   "inspect": "inspect_prop", "touch": "reach_to_prop"}[prop["action"]]
        return {"target_type": "prop", "action": prop["action"],
                "target_id": prop["asset_id"], "target_name": prop["name"],
                "gesture": gesture, "focus_hint": "character_hand",
                "module": "NEXORA CHARACTER SCENE INTERACTION"}
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    world = scene.get("world_design")
    if not isinstance(world, dict):
        return empty.copy()
    world_id = world.get("world_id")
    world_name = world.get("environment_label") or world.get("environment")
    if not isinstance(world_id, str) or not isinstance(world_name, str):
        return empty.copy()
    observe = ("observe le paysage", "regarde le paysage", "admire le paysage",
               "regarde le ciel", "observe le ciel", "admire la ville",
               "regarde l'océan", "regarde l ocean", "observe l'océan",
               "contemple la forêt", "contemple la foret", "observe les montagnes")
    approach = ("s'approche du décor", "s'approche du paysage",
                "avance vers le décor", "avance vers le paysage")
    action = ("approach" if any(cue in text for cue in approach) else
              "observe" if any(cue in text for cue in observe) else None)
    if action is None:
        return empty.copy()
    return {"target_type": "environment", "action": action,
            "target_id": world_id, "target_name": world_name,
            "gesture": "point" if action == "observe" else "walk_cycle",
            "focus_hint": "environment_center",
            "module": "NEXORA CHARACTER SCENE INTERACTION"}
