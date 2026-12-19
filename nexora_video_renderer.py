"""NEXORA VIDEO CORE: original, lightweight procedural motion-graphics renderer.

This first renderer creates a real MP4 from storyboard scenes using animated graphic
elements and typography. It is not a learned text-to-video model and does not create
photorealistic AI imagery.
"""

from __future__ import annotations

import hashlib
import math
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg
from nexora_audio import create_ambient_track
from nexora_sound_design_engine import (
    create_sound_design_plan, validate_sound_design_plan,
    build_ambient_volume_expression,
)
from nexora_sound_effects_engine import (
    create_sound_effects_plan, validate_sound_effects_plan,
    create_sound_effects_track,
)
from nexora_audio_master_engine import (
    create_audio_master_plan, validate_audio_master_plan,
)
from nexora_music_generation_engine import (
    create_music_plan, validate_music_plan, create_music_track,
)
from nexora_cinematic_music_director import (
    create_cinematic_music_direction_plan,
    validate_cinematic_music_direction_plan,
)
from nexora_cinematic_audio_experience import (
    create_cinematic_audio_experience_plan,
    validate_cinematic_audio_experience_plan,
)
from nexora_audio_quality_engine import (
    create_audio_quality_plan, validate_audio_quality_plan,
)
from nexora_audio_waveform_analyzer import (
    analyze_wav_file, validate_waveform_report,
)
from nexora_speech_engine import synthesize_narration
from nexora_character_engine import (create_character_profile, draw_character,
                                      get_scene_expression, get_scene_pose,
                                      get_scene_interaction, get_scene_emotion_plan,
                                      get_scene_interaction_plan)
from nexora_camera_engine import (get_camera_transform, apply_camera_transform, normalize_camera_motion,
                                  get_cinematic_camera_transform)
from nexora_transition_engine import apply_transition, apply_fade_out, normalize_transition
from nexora_director_engine import create_director_plan, validate_director_plan, infer_scene_pacing
from nexora_lighting_engine import get_scene_lighting_plan
from nexora_cinematic_light_atmosphere_director import (
    create_cinematic_light_atmosphere_plan, validate_cinematic_light_atmosphere_plan,
)
from nexora_depth_engine import get_scene_depth_plan
from nexora_atmosphere_engine import get_scene_atmosphere_plan, draw_scene_atmosphere
from nexora_texture_engine import get_scene_texture_plan, draw_scene_textures
from nexora_material_engine import get_scene_material_plan, draw_scene_materials
from nexora_visual_quality_engine import get_scene_visual_quality_plan
from nexora_scene_composition_engine import get_scene_composition_plan
from nexora_cinematic_composition_engine import (
    create_cinematic_composition_plan, validate_cinematic_composition_plan,
)
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter, ImageOps
from nexora_art_direction_engine import create_art_direction_plan
from nexora_image_asset_generator import generate_scene_asset_images
from nexora_asset_style_engine import get_scene_asset_style_plan
from nexora_character_style_engine import get_character_style_profile, get_character_style_plan
from nexora_character_asset_generator import generate_character_sprite, generate_character_sprite_set
from nexora_character_motion_engine import get_scene_character_motion_plan
from nexora_character_performance_engine import get_character_performance_plan
from nexora_character_continuity_engine import (
    create_character_continuity_plan, validate_character_continuity_plan,
)
from nexora_character_eye_engine import get_character_eye_plan
from nexora_character_lipsync_engine import get_character_lipsync_plan, validate_character_lipsync_plan
from nexora_audio_activity_engine import build_audio_activity_track, get_audio_activity
from nexora_audio_timeline_sync_engine import (
    create_audio_timeline_sync_plan, validate_audio_timeline_sync_plan,
)
from nexora_character_scene_performance_engine import (
    create_scene_performance_plan, validate_scene_performance_plan,
)
from nexora_multi_character_renderer import create_multi_character_layout
from nexora_multi_character_movement_engine import (
    create_multi_character_movement_plan, validate_multi_character_movement_plan,
)
from nexora_character_interaction_engine import (
    create_character_interaction_plan, validate_character_interaction_plan,
)
from nexora_character_spatial_interaction_engine import (
    create_character_spatial_interaction_plan, validate_character_spatial_interaction_plan,
)
from nexora_environment_interaction_engine import (
    create_environment_interaction_plan, validate_environment_interaction_plan,
)
from nexora_environment_attention_timing_engine import (
    get_environment_attention_timing_plan, validate_environment_attention_timing_plan,
)
from nexora_environment_reaction_engine import (
    create_environment_reaction_plan, validate_environment_reaction_plan,
)
from nexora_environment_animation_engine import (
    create_environment_animation_plan, draw_environment_animation,
    validate_environment_animation_plan,
)
from nexora_environment_physics_engine import (
    create_environment_physics_plan, draw_environment_physics,
    validate_environment_physics_plan,
)
from nexora_environment_deformation_engine import (
    create_environment_deformation_plan, draw_environment_deformation,
    validate_environment_deformation_plan,
)
from nexora_scene_environment_generator import (
    create_scene_environment_plan, draw_scene_environment_plan,
    validate_scene_environment_plan,
)
from nexora_scene_visual_continuity_engine import (
    create_scene_visual_continuity_plans, validate_scene_visual_continuity_plan,
)
from nexora_world_consistency_engine import (
    create_world_consistency_plans, validate_world_consistency_plan,
)
from nexora_depth_parallax_engine import (
    create_depth_parallax_plan, apply_depth_parallax, validate_depth_parallax_plan,
)
from nexora_world_detail_engine import (
    create_world_detail_plan, draw_world_detail_plan, validate_world_detail_plan,
)
from nexora_world_lighting_continuity_engine import (
    create_world_lighting_plans, get_world_lighting_frame_plan,
    validate_world_lighting_plan,
)
from nexora_character_body_language_engine import (
    get_character_body_language_plan, validate_character_body_language_plan,
)
from nexora_character_emotion_performance_engine import (
    get_character_emotion_performance_plan, validate_character_emotion_performance_plan,
)
from nexora_character_physics_engine import get_character_physics_plan
from nexora_character_movement_engine import get_character_movement_plan
from nexora_character_path_engine import get_character_path_plan
from nexora_cinematic_action_engine import create_cinematic_action_plan, draw_cinematic_action_effects


WIDTH = 640
HEIGHT = 360
FPS = 12
MAX_SCENES = 5
MAX_DURATION_SECONDS = 25
VIDEO_CODEC = "libx264"
TRANSITION_FRAMES = 3


def _font(size: int):
    """Load a common system font, falling back to Pillow's built-in font."""
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    words = str(text or "").split()
    if not words:
        return ["Une nouvelle scène"]
    lines = []
    current = words[0]
    for word in words[1:]:
        candidate = current + " " + word
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines[:4]


VISUAL_STYLES = {
    "cosmic": {"deep": (8, 14, 35), "accent": (94, 145, 255), "label": "Cosmique"},
    "neon": {"deep": (24, 8, 35), "accent": (255, 74, 190), "label": "Néon"},
    "sunset": {"deep": (48, 19, 24), "accent": (255, 157, 78), "label": "Coucher de soleil"},
    "minimal": {"deep": (20, 27, 35), "accent": (111, 207, 181), "label": "Minimaliste"},
}


def _scene_palette(scene: dict, style: str = "cosmic") -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    if style not in VISUAL_STYLES:
        raise ValueError("Style visuel inconnu.")
    base = VISUAL_STYLES[style]
    seed = str(scene.get("title", "")) + str(scene.get("visual_prompt", ""))
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    deep = tuple(max(0, min(255, channel + digest[index] % 13 - 6))
                 for index, channel in enumerate(base["deep"]))
    accent = tuple(max(0, min(255, channel + digest[index + 3] % 31 - 15))
                   for index, channel in enumerate(base["accent"]))
    return deep, accent


def _scene_theme(scene: dict) -> str:
    """Use the planned world environment, falling back to scene text."""
    world_design = scene.get("world_design")
    if isinstance(world_design, dict):
        planned = world_design.get("environment")
        if planned in {"space", "city", "nature", "ocean", "desert", "village"}:
            return planned
    text = " ".join(str(scene.get(key, "")) for key in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    themes = {
        "space": ("planète", "planet", "espace", "étoile", "galaxie", "cosmos", "astronaute"),
        "city": ("ville", "cité", "immeuble", "rue", "urbain", "building", "city"),
        "nature": ("forêt", "arbre", "jungle", "montagne", "prairie", "nature", "fleur"),
        "ocean": ("océan", "mer", "plage", "vague", "bateau", "sous-marin", "eau"),
        "desert": ("désert", "sable", "dune", "canyon", "aride"),
    }
    for theme, keywords in themes.items():
        if any(keyword in text for keyword in keywords):
            return theme
    return "abstract"


def _draw_scene_environment(draw: ImageDraw.ImageDraw, theme: str,
                            accent: tuple[int, int, int], progress: float) -> None:
    """Draw a compact, theme-specific illustrated environment above the title panel."""
    shift = int(progress * 34)
    if theme == "space":
        draw.ellipse((390 - shift, 24, 540 - shift, 174),
                     fill=(95, 111, 165, 230), outline=accent + (230,), width=3)
        draw.arc((360 - shift, 65, 565 - shift, 145), 180, 355,
                 fill=accent + (220,), width=4)
        for x, y in ((90, 45), (180, 110), (570, 38), (310, 75)):
            draw.ellipse((x, y, x + 4, y + 4), fill=(240, 244, 255, 220))
    elif theme == "city":
        skyline = [(25, 112, 82, 205), (92, 75, 153, 205), (165, 125, 220, 205),
                   (235, 92, 288, 205), (305, 48, 375, 205), (395, 105, 450, 205),
                   (470, 70, 535, 205), (550, 120, 615, 205)]
        for index, (x1, y1, x2, y2) in enumerate(skyline):
            x1 -= shift // 2
            x2 -= shift // 2
            draw.rectangle((x1, y1, x2, y2), fill=(13, 20, 39, 235),
                           outline=accent + (130,), width=1)
            for wx in range(x1 + 9, x2 - 5, 16):
                for wy in range(y1 + 12, y2 - 8, 22):
                    draw.rectangle((wx, wy, wx + 4, wy + 7), fill=accent + (150,))
    elif theme == "nature":
        draw.ellipse((390 - shift, 34, 510 - shift, 154),
                     fill=(95, 145, 100, 210), outline=accent + (180,), width=2)
        draw.polygon([(0, 190), (110 - shift, 75), (225 - shift, 190)],
                     fill=(35, 85, 72, 230))
        draw.polygon([(180, 190), (360 - shift, 92), (520 - shift, 190)],
                     fill=(48, 105, 80, 230))
        draw.rectangle((0, 178, WIDTH, 205), fill=(25, 65, 55, 220))
    elif theme == "ocean":
        draw.ellipse((445 - shift, 28, 535 - shift, 118),
                     fill=(255, 190, 115, 230))
        for row in range(4):
            y = 118 + row * 19
            points = []
            for x in range(-20, WIDTH + 30, 20):
                points.append((x, y + int(5 * math.sin((x + shift + row * 17) / 42))))
            draw.line(points, fill=accent + (190 - row * 20,), width=3)
    elif theme == "desert":
        draw.ellipse((455 - shift, 28, 525 - shift, 98),
                     fill=(255, 190, 120, 225))
        draw.polygon([(0, 190), (150 - shift, 100), (330 - shift, 190)],
                     fill=(135, 82, 65, 235))
        draw.polygon([(220, 190), (430 - shift, 82), (640, 190)],
                     fill=(170, 105, 70, 225))
        draw.line((0, 185, WIDTH, 185), fill=accent + (120,), width=2)
    elif theme == "village":
        draw.ellipse((475 - shift, 30, 555 - shift, 110),
                     fill=(255, 205, 130, 220))
        for x, y, width, height in ((65, 120, 92, 76), (205, 95, 112, 101),
                                    (385, 125, 105, 71), (525, 105, 80, 91)):
            x -= shift // 3
            draw.rectangle((x, y, x + width, y + height),
                           fill=(116, 77, 58, 235), outline=accent + (210,), width=2)
            draw.polygon([(x - 8, y), (x + width // 2, y - 42),
                          (x + width + 8, y)], fill=(78, 54, 52, 245))
            draw.rectangle((x + width // 2 - 10, y + 34,
                            x + width // 2 + 10, y + height), fill=(45, 37, 42, 230))
        draw.rectangle((0, 190, WIDTH, 205), fill=(48, 91, 59, 230))
    else:
        for ring in range(4):
            inset = ring * 18
            draw.arc((250 + inset - shift, 15 + inset, 390 + inset - shift,
                      155 + inset), 190, 350, fill=accent + (100,), width=2)



def _environment_animation_plan(theme: str, progress: float) -> dict:
    """Return deterministic lightweight motion parameters for the current environment."""
    phase = max(0.0, min(1.0, float(progress)))
    return {
        "module": "NEXORA ENVIRONMENT ANIMATION ENGINE",
        "theme": theme if theme in {"space", "city", "nature", "ocean", "desert", "village"} else "abstract",
        "progress": round(phase, 4),
        "drift": round(phase * 36.0, 3),
        "wave_phase": round(phase * math.tau, 4),
        "motion": {
            "space": "star_drift",
            "city": "window_pulse",
            "nature": "cloud_and_leaf_drift",
            "ocean": "wave_oscillation",
            "desert": "sand_drift",
            "village": "cloud_drift",
            "abstract": "ambient_orbit",
        }.get(theme, "ambient_orbit"),
    }


def _draw_environment_animation(draw: ImageDraw.ImageDraw, theme: str,
                                accent: tuple[int, int, int], progress: float) -> None:
    """Add low-cost, deterministic environmental motion cues to each rendered frame."""
    phase = max(0.0, min(1.0, float(progress)))
    drift = int(phase * 42)
    if theme in {"nature", "village"}:
        for x, y, width in ((70, 42, 46), (260, 58, 58), (500, 34, 42)):
            cx = (x + drift) % (WIDTH + 90) - 45
            draw.ellipse((cx, y, cx + width, y + 15), fill=(235, 241, 246, 75))
            draw.ellipse((cx + 12, y - 7, cx + width - 8, y + 13),
                         fill=(235, 241, 246, 75))
        if theme == "nature":
            sway = int(3 * math.sin(phase * math.tau))
            for x in (42, 580):
                draw.line((x, 200, x + sway, 176), fill=(92, 155, 104, 220), width=3)
                draw.ellipse((x - 7 + sway, 174, x + 7 + sway, 183),
                             fill=(105, 178, 115, 210))
    elif theme == "ocean":
        for row in range(3):
            y = 130 + row * 22
            offset = int(8 * math.sin(phase * math.tau + row))
            for x in range(-10, WIDTH, 80):
                draw.arc((x + offset, y, x + 48 + offset, y + 12),
                         190, 345, fill=(220, 245, 250, 145), width=2)
    elif theme == "desert":
        for index, y in enumerate((148, 173, 190)):
            x = (index * 173 + drift * (index + 1)) % (WIDTH + 60) - 30
            draw.line((x, y, x + 26, y - 2), fill=(242, 205, 145, 115), width=2)
    elif theme == "city":
        pulse = 100 + int(45 * (0.5 + 0.5 * math.sin(phase * math.tau * 2)))
        for x, y in ((48, 132), (116, 96), (250, 113), (327, 68),
                     (420, 124), (490, 90), (565, 139)):
            draw.rectangle((x, y, x + 4, y + 7), fill=accent + (pulse,))
    elif theme == "space":
        for index, (x, y) in enumerate(((75, 55), (210, 34), (335, 105),
                                        (525, 64), (600, 155))):
            px = (x + drift * (index % 2 + 1)) % WIDTH
            glow = 130 + int(100 * (0.5 + 0.5 * math.sin(phase * math.tau + index)))
            draw.ellipse((px, y, px + 3, y + 3), fill=(245, 248, 255, glow))
    else:
        orbit = int(6 * math.sin(phase * math.tau))
        draw.arc((245 + orbit, 20, 395 + orbit, 170), 195, 345,
                 fill=accent + (95,), width=2)


def _draw_catalog_assets(draw: ImageDraw.ImageDraw, scene: dict,
                         accent: tuple[int, int, int], progress: float,
                         skip_asset_ids: set[str] | None = None) -> list[str]:
    """Draw simple props using typed references supplied by NEXORA ASSET ENGINE."""
    references = scene.get("asset_refs", [])
    if not isinstance(references, list):
        return []
    drawn = []
    prop_index = 0
    for asset in references:
        if not isinstance(asset, dict) or asset.get("category") != "prop":
            continue
        asset_id = asset.get("asset_id")
        name = asset.get("name")
        if isinstance(skip_asset_ids, set) and asset_id in skip_asset_ids:
            continue
        if not isinstance(asset_id, str) or not isinstance(name, str):
            continue
        label = name.lower()
        px = 500 + (prop_index % 4) * 28 - int(progress * 12)
        py = 154 + (prop_index % 2) * 24
        if any(word in label for word in ("cristal", "gemme")):
            draw.polygon([(px, py - 12), (px + 9, py), (px, py + 12),
                          (px - 9, py)], fill=accent + (215,),
                         outline=(245, 248, 255, 235))
        elif any(word in label for word in ("carte", "livre", "carnet")):
            draw.rectangle((px - 10, py - 9, px + 10, py + 9),
                           fill=(205, 177, 125, 240), outline=accent + (235,))
            draw.line((px, py - 7, px, py + 7), fill=(80, 58, 42, 240), width=1)
        elif any(word in label for word in ("cle", "clé")):
            draw.ellipse((px - 7, py - 7, px + 7, py + 7),
                         outline=(235, 210, 135, 245), width=3)
            draw.line((px + 6, py, px + 17, py), fill=(235, 210, 135, 245), width=3)
        elif "fleur" in label:
            draw.ellipse((px - 5, py - 10, px + 5, py),
                         fill=(238, 140, 175, 235))
            draw.ellipse((px - 10, py - 5, px, py + 5),
                         fill=(238, 140, 175, 235))
            draw.ellipse((px, py - 5, px + 10, py + 5),
                         fill=(238, 140, 175, 235))
            draw.ellipse((px - 3, py - 3, px + 3, py + 3),
                         fill=(255, 220, 120, 255))
            draw.line((px, py + 4, px, py + 17), fill=(100, 190, 125, 240), width=2)
        elif any(word in label for word in ("lampe", "lumiere", "lumière")):
            draw.ellipse((px - 9, py - 9, px + 9, py + 9),
                         fill=(255, 218, 130, 180), outline=accent + (240,), width=2)
        else:
            draw.ellipse((px - 8, py - 8, px + 8, py + 8),
                         outline=accent + (235,), width=2)
        drawn.append(asset_id)
        prop_index += 1
    return drawn



def _composite_catalog_asset_images(image: Image.Image, scene: dict,
                                    progress: float,
                                    skip_asset_ids: set[str] | None = None,
                                    variation_index: int = 0):
    """Composite generated transparent prop sprites from stable catalog references."""
    references = scene.get("asset_refs", [])
    if not isinstance(references, list):
        return image, []
    props = [ref for ref in references
             if isinstance(ref, dict) and ref.get("category") == "prop"
             and isinstance(ref.get("asset_id"), str)
             and isinstance(ref.get("name"), str)
             and not (isinstance(skip_asset_ids, set)
                      and ref.get("asset_id") in skip_asset_ids)]
    if not props:
        return image, []
    images = generate_scene_asset_images(props, size=(42, 42),
                                         variation_index=variation_index)
    canvas = image.convert("RGBA")
    drawn = []
    prop_index = 0
    for asset in props:
        asset_id = asset["asset_id"]
        px = 500 + (prop_index % 4) * 28 - int(progress * 12)
        py = 154 + (prop_index % 2) * 24
        sprite = images[asset_id]
        canvas.alpha_composite(sprite, (px - sprite.width // 2, py - sprite.height // 2))
        drawn.append(asset_id)
        prop_index += 1
    return canvas.convert("RGB"), drawn



def _apply_scene_lighting(image: Image.Image, plan: dict) -> Image.Image:
    """Apply a subtle low-cost color wash and directional light without external assets."""
    color = plan.get("color", [180, 190, 220])
    if not isinstance(color, (list, tuple)) or len(color) != 3:
        color = (180, 190, 220)
    color = tuple(max(0, min(255, int(channel))) for channel in color)
    intensity = max(0.0, min(0.35, float(plan.get("intensity", 0.12))))
    overlay = Image.new("RGBA", image.size, color + (int(18 + intensity * 42),))
    light = Image.new("RGBA", image.size, (0, 0, 0, 0))
    light_draw = ImageDraw.Draw(light, "RGBA")
    direction = plan.get("direction", "center")
    if direction == "upper_left":
        points = [(0, 0), (int(WIDTH * 0.72), 0), (int(WIDTH * 0.32), HEIGHT), (0, HEIGHT)]
    elif direction == "upper_right":
        points = [(int(WIDTH * 0.28), 0), (WIDTH, 0), (WIDTH, HEIGHT), (int(WIDTH * 0.68), HEIGHT)]
    elif direction == "side":
        points = [(0, 0), (int(WIDTH * 0.30), 0), (int(WIDTH * 0.52), HEIGHT), (0, HEIGHT)]
    else:
        points = [(int(WIDTH * 0.25), 0), (int(WIDTH * 0.75), 0),
                  (int(WIDTH * 0.90), HEIGHT), (int(WIDTH * 0.10), HEIGHT)]
    light_draw.polygon(points, fill=color + (int(8 + intensity * 35),))
    overlay = Image.alpha_composite(overlay, light)
    return Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")



def _draw_depth_layers(draw: ImageDraw.ImageDraw, plan: dict) -> None:
    """Draw three restrained landscape planes to create a lightweight 2.5D cue."""
    layers = plan.get("layers", [])
    if not isinstance(layers, list) or len(layers) != 3:
        return
    progress = max(0.0, min(1.0, float(plan.get("progress", 0.5))))
    shapes = [
        ([(-80, 190), (90, 118), (235, 178), (390, 105), (720, 190), (720, 360), (-80, 360)], 0.12),
        ([(-80, 250), (100, 190), (250, 235), (430, 175), (720, 250), (720, 360), (-80, 360)], 0.35),
        ([(-80, 300), (120, 255), (270, 290), (470, 245), (720, 305), (720, 360), (-80, 360)], 0.70),
    ]
    for layer, (points, speed) in zip(layers, shapes):
        color = layer.get("color", [40, 50, 70])
        if not isinstance(color, (list, tuple)) or len(color) != 3:
            color = [40, 50, 70]
        color = tuple(max(0, min(255, int(channel))) for channel in color)
        shift = int((progress - 0.5) * 24 * speed)
        shifted = [(x - shift, y) for x, y in points]
        draw.polygon(shifted, fill=color + (115,))



def _make_frame(scene: dict, scene_number: int, scene_count: int, frame_index: int,
                frames_in_scene: int, style: str = "cosmic",
                character_profile: dict | None = None,
                character_sprite_set: dict | None = None,
                art_mode: str = "cinema_realiste",
                speech_progress: float = 0.0,
                speech_active: bool = False,
                audio_energy: float | None = None,
                world_consistency_plan: dict | None = None,
                world_lighting_plan: dict | None = None,
                previous_motion: dict | None = None) -> Image.Image:
    progress = frame_index / max(frames_in_scene - 1, 1)
    scene_performance_plan = create_scene_performance_plan(scene, progress)
    if not validate_scene_performance_plan(scene_performance_plan):
        raise ValueError("Plan de performance de scène invalide.")
    deep, accent = _scene_palette(scene, style)
    image = Image.new("RGB", (WIDTH, HEIGHT), deep)
    draw = ImageDraw.Draw(image, "RGBA")

    # Subtle layered background.
    for band in range(18):
        y0 = band * 20
        shade = tuple(min(255, channel + band // 2) for channel in deep)
        draw.rectangle((0, y0, WIDTH, y0 + 20), fill=shade + (255,))

    # Build a deterministic 2D set from the scene description before adding motion.
    scene_environment_plan = (
        world_consistency_plan.get("environment_plan")
        if isinstance(world_consistency_plan, dict) else None
    ) or create_scene_environment_plan(scene, art_mode)
    if not validate_scene_environment_plan(scene_environment_plan):
        raise ValueError("Plan de décor de scène invalide.")
    draw_scene_environment_plan(draw, scene_environment_plan, WIDTH, HEIGHT)
    world_detail_plan = create_world_detail_plan(
        scene, scene_environment_plan, scene_number, art_mode
    )
    if not validate_world_detail_plan(world_detail_plan):
        raise ValueError("Plan de détails du décor invalide.")
    draw_world_detail_plan(draw, world_detail_plan, WIDTH, HEIGHT)

    # Existing environment animation and scene-specific overlays remain layered above the set.
    theme = _scene_theme(scene)
    _draw_scene_environment(draw, theme, accent, progress)
    action_plan = create_cinematic_action_plan(scene, progress, art_mode)
    draw_cinematic_action_effects(draw, action_plan, accent)
    composition_plan = get_scene_composition_plan(scene, progress)
    cast_value = scene.get("characters", 1)
    cast_count = len(cast_value) if isinstance(cast_value, list) else (cast_value if isinstance(cast_value, int) and not isinstance(cast_value, bool) else 1)
    cast_count = max(1, min(8, cast_count))
    cinematic_composition_plan = create_cinematic_composition_plan(
        scene, composition_plan, progress, cast_count
    )
    if not validate_cinematic_composition_plan(cinematic_composition_plan):
        raise ValueError("Plan de composition cinématographique invalide.")
    composition_plan = {**composition_plan, "subject_anchor": cinematic_composition_plan["subject_anchor"]}
    visual_quality_plan = get_scene_visual_quality_plan(scene, progress)
    components = visual_quality_plan["components"]
    depth_plan = components["depth"]
    _draw_depth_layers(draw, depth_plan)
    _draw_environment_animation(draw, theme, accent, progress)
    environment_animation_plan = create_environment_animation_plan(scene, progress, art_mode)
    if not validate_environment_animation_plan(environment_animation_plan):
        raise ValueError("Plan d'animation environnementale invalide.")
    draw_environment_animation(draw, environment_animation_plan)
    environment_physics_plan = create_environment_physics_plan(
        scene, environment_animation_plan, progress
    )
    if not validate_environment_physics_plan(environment_physics_plan):
        raise ValueError("Plan physique environnemental invalide.")
    draw_environment_physics(draw, environment_physics_plan)
    environment_deformation_plan = create_environment_deformation_plan(scene, progress)
    if not validate_environment_deformation_plan(environment_deformation_plan):
        raise ValueError("Plan de déformation environnementale invalide.")
    draw_environment_deformation(draw, environment_deformation_plan)
    lighting_plan = components["lighting"]
    if isinstance(world_lighting_plan, dict):
        lighting_plan = get_world_lighting_frame_plan(world_lighting_plan, progress)
    atmosphere_plan = components["atmosphere"]
    cinematic_ambience_plan = create_cinematic_light_atmosphere_plan(
        scene, lighting_plan, atmosphere_plan, progress
    )
    if not validate_cinematic_light_atmosphere_plan(cinematic_ambience_plan):
        raise ValueError("Plan cinématographique lumière-atmosphère invalide.")
    lighting_plan = dict(lighting_plan)
    lighting_plan["intensity"] = max(0.0, min(1.0,
        float(lighting_plan.get("intensity", 0.2)) * cinematic_ambience_plan["light_factor"]))
    atmosphere_plan = dict(atmosphere_plan)
    atmosphere_plan["intensity"] = max(0.0, min(1.0,
        float(atmosphere_plan.get("intensity", 0.2)) * cinematic_ambience_plan["atmosphere_factor"]))
    image = _apply_scene_lighting(image, lighting_plan)
    draw = ImageDraw.Draw(image, "RGBA")
    draw_scene_atmosphere(draw, atmosphere_plan)
    texture_plan = components["texture"]
    draw_scene_textures(draw, texture_plan)
    material_plan = components["material"]
    draw_scene_materials(draw, material_plan)

    # The selected prop is attached to the character hand instead of being duplicated.
    performance_plan = (
        get_character_performance_plan(scene, progress, infer_scene_pacing(scene))
        if character_profile is not None else None
    )
    emotion_plan = get_scene_emotion_plan(scene) if character_profile is not None else None
    body_language_plan = (
        get_character_body_language_plan(
            emotion_plan["emotion"], progress, infer_scene_pacing(scene)
        ) if emotion_plan else None
    )
    if body_language_plan is not None and not validate_character_body_language_plan(body_language_plan):
        raise ValueError("Plan de langage corporel invalide.")
    acting_progress = performance_plan["motion_progress"] if performance_plan else progress
    character_motion_plan = (
        get_scene_character_motion_plan(scene, acting_progress)
        if character_profile is not None else None
    )
    if character_motion_plan is not None and previous_motion is not None:
        from nexora_action_continuity_v138 import blend_motion_offsets
        character_motion_plan = blend_motion_offsets(character_motion_plan, previous_motion, frame_index)
    character_physics_plan = (
        get_character_physics_plan(scene, acting_progress)
        if character_profile is not None else None
    )
    character_movement_plan = (
        get_character_movement_plan(scene, progress)
        if character_profile is not None else None
    )
    character_path_plan = (
        get_character_path_plan(scene, progress, character_movement_plan)
        if character_profile is not None else None
    )
    interaction = emotion_plan["interaction"] if emotion_plan else None
    lipsync_plan = (
        get_character_lipsync_plan(
            speech_progress, speech_active, infer_scene_pacing(scene),
            emotion_plan["emotion"] if emotion_plan else "neutral",
            audio_energy=audio_energy
        ) if character_profile is not None else None
    )
    if lipsync_plan is not None:
        validate_character_lipsync_plan(lipsync_plan)
    skip_ids = {interaction["asset_id"]} if interaction else set()
    asset_style_plan = get_scene_asset_style_plan(scene, style)
    image, generated_asset_ids = _composite_catalog_asset_images(
        image, scene, progress, skip_asset_ids=skip_ids,
        variation_index=asset_style_plan["variation_index"]
    )
    draw = ImageDraw.Draw(image, "RGBA")

    # V7.1: render a real cast of distinct 2D characters when the scene defines 2+ actors.
    cast_layout = create_multi_character_layout(scene, scene_performance_plan)
    cast_movement_plan = create_multi_character_movement_plan(
        scene, scene_performance_plan, cast_layout, progress
    )
    if not validate_multi_character_movement_plan(cast_movement_plan):
        raise ValueError("Plan de déplacement multi-personnage invalide.")
    movement_by_id = {item["character_id"]: item for item in cast_movement_plan["actors"]}
    interaction_plan = create_character_interaction_plan(scene, scene_performance_plan, cast_layout, progress)
    if not validate_character_interaction_plan(interaction_plan):
        raise ValueError("Plan d'interaction invalide.")
    interaction_by_id = {item["character_id"]: item for item in interaction_plan["actors"]}
    spatial_plan = create_character_spatial_interaction_plan(
        scene, cast_layout, interaction_plan, progress
    )
    if not validate_character_spatial_interaction_plan(spatial_plan):
        raise ValueError("Plan spatial invalide.")
    spatial_by_id = {item["character_id"]: item for item in spatial_plan["actors"]}
    environment_plan = create_environment_interaction_plan(scene, cast_layout, progress)
    if not validate_environment_interaction_plan(environment_plan):
        raise ValueError("Plan d'interaction avec l'environnement invalide.")
    environment_by_id = {item["character_id"]: item for item in environment_plan["actors"]}
    if len(cast_layout) >= 2:
        for actor_layout in cast_layout:
            actor_interaction = interaction_by_id[actor_layout["character_id"]]
            actor_scene = {"title": actor_layout["character_id"],
                           "story_beat": actor_layout["description"]}
            actor_profile = get_character_style_profile(
                create_character_profile([actor_scene]), style
            )
            actor_emotion = actor_layout["emotion"]
            actor_body_plan = get_character_body_language_plan(
                actor_emotion, progress, infer_scene_pacing(scene)
            )
            if not validate_character_body_language_plan(actor_body_plan):
                raise ValueError("Plan corporel multi-personnage invalide.")
            actor_is_speaker = actor_layout["role"] == "speaker"
            actor_lipsync = get_character_lipsync_plan(
                speech_progress if actor_is_speaker else 0.0,
                speech_active if actor_is_speaker else False,
                infer_scene_pacing(scene), actor_emotion,
                audio_energy=audio_energy if actor_is_speaker else None,
            )
            validate_character_lipsync_plan(actor_lipsync)
            from nexora_character_gesture_engine import get_character_gesture_plan
            actor_gesture_plan = get_character_gesture_plan(
                actor_interaction["gesture_cue"], progress,
                actor_interaction["interaction_intensity"],
            )
            actor_movement = movement_by_id[actor_layout["character_id"]]
            actor_spatial = spatial_by_id[actor_layout["character_id"]]
            draw_character(
                draw, actor_profile,
                max(42.0, min(598.0, actor_movement["x"] + actor_spatial["offset_x"])),
                actor_layout["y"] + actor_movement["y_offset"],
                scale=actor_layout["scale"], progress=progress,
                expression=actor_emotion, pose="standing", art_mode=art_mode,
                pacing=infer_scene_pacing(scene),
                mouth_opening=actor_lipsync["mouth_opening"],
                mouth_shape=actor_lipsync["mouth_shape"],
                body_language_plan=actor_body_plan,
                gaze_direction=(
                    environment_by_id[actor_layout["character_id"]]["gaze_direction"]
                    if environment_plan["attention_target"] else actor_spatial["gaze_direction"]
                ),
                gesture_plan=actor_gesture_plan,
            )
    # Preserve the established single-character renderer and sprite path unchanged.
    elif character_profile is not None:
        subject_x, subject_y = composition_plan["subject_anchor"]
        moved_subject_x = max(56, min(WIDTH - 56, subject_x + character_path_plan["offset_x"]))
        moved_subject_y = max(80, min(HEIGHT - 65, subject_y + character_path_plan["offset_y"]))
        if isinstance(character_sprite_set, dict):
            sprite_key = f"{character_motion_plan['pose']}_{character_motion_plan['expression']}"
            if sprite_key in character_sprite_set.get("sprites", {}):
                sprite = generate_character_sprite(
                    character_profile, pose=character_motion_plan["pose"],
                    expression=character_motion_plan["expression"], visual_style=style,
                    progress=character_motion_plan["sprite_progress"], art_mode=art_mode,
                    mouth_opening=lipsync_plan["mouth_opening"],
                    mouth_shape=lipsync_plan["mouth_shape"],
                )
                sprite_width = 112
                sprite_height = max(1, round(sprite.height * sprite_width / sprite.width))
                sprite = sprite.resize((sprite_width, sprite_height), Image.Resampling.LANCZOS)
                sprite = sprite.rotate(-character_physics_plan["lean_degrees"],
                    resample=Image.Resampling.BICUBIC, expand=False)
                sprite_left = int(moved_subject_x - sprite_width / 2 + character_motion_plan["horizontal_offset"])
                physics_y = character_physics_plan["settle_offset"] - character_physics_plan["bounce_offset"]
                sprite_top = int(moved_subject_y - sprite_height * 0.68
                    + character_motion_plan["vertical_offset"] + physics_y)
                image.paste(sprite, (sprite_left, sprite_top), sprite)
            else:
                styled_character_profile = get_character_style_profile(character_profile, style)
                draw_character(draw, styled_character_profile, moved_subject_x, moved_subject_y,
                    scale=1.0, progress=progress, expression=emotion_plan["emotion"],
                    pose=emotion_plan["pose"], interaction=interaction,
                    gesture=emotion_plan["gesture"], art_mode=art_mode,
                    pacing=infer_scene_pacing(scene), mouth_opening=lipsync_plan["mouth_opening"],
                    mouth_shape=lipsync_plan["mouth_shape"], body_language_plan=body_language_plan)
        else:
            styled_character_profile = get_character_style_profile(character_profile, style)
            draw_character(draw, styled_character_profile, moved_subject_x, moved_subject_y,
                scale=1.0, progress=progress, expression=emotion_plan["emotion"],
                pose=emotion_plan["pose"], interaction=interaction, gesture=emotion_plan["gesture"],
                art_mode=art_mode, pacing=infer_scene_pacing(scene),
                mouth_opening=lipsync_plan["mouth_opening"],
                mouth_shape=lipsync_plan["mouth_shape"], body_language_plan=body_language_plan)

    # The moving foreground subject adds a gentle parallax/camera-motion illusion.
    focal_x, focal_y = composition_plan["focal_anchor"]
    center_x = int(focal_x - progress * 42)
    center_y = int(focal_y + math.sin(progress * math.tau) * 12)
    radius = 48 + int(7 * math.sin(progress * math.tau))
    draw.ellipse((center_x - 85, center_y - 85, center_x + 85, center_y + 85),
                 outline=accent + (100,), width=2)
    draw.ellipse((center_x - radius, center_y - radius,
                  center_x + radius, center_y + radius),
                 fill=accent + (210,))
    draw.ellipse((center_x - radius // 2, center_y - radius // 2,
                  center_x + radius // 2, center_y + radius // 2),
                 fill=(235, 242, 255, 230))

    if style == "minimal":
        for line in range(5):
            y = 34 + line * 25
            draw.line((28, y, WIDTH - 28, y), fill=accent + (35,), width=1)
    else:
        for star in range(18):
            x = (star * 97 + frame_index * (2 + star % 3)) % WIDTH
            y = (star * 53 + 29) % HEIGHT
            draw.ellipse((x, y, x + 2, y + 2), fill=(220, 232, 255, 150))

    # Bottom panel and readable scene text.
    draw.rounded_rectangle((24, 205, 616, 336), radius=18, fill=(5, 10, 22, 220),
                           outline=accent + (180,), width=2)
    small_font = _font(15)
    title_font = _font(25)
    body_font = _font(17)
    draw.text((46, 220), f"NEXORA AI  /  SCÈNE {scene_number:02d} SUR {scene_count:02d}",
              font=small_font, fill=accent + (255,))
    title = str(scene.get("title") or "Scène NEXORA")[:70]
    draw.text((46, 244), title, font=title_font, fill=(248, 250, 255, 255))

    description = str(scene.get("visual_prompt") or scene.get("visual_direction") or "")
    lines = _wrap_text(draw, description, body_font, 540)
    for line_index, line in enumerate(lines[:3]):
        draw.text((46, 282 + line_index * 19), line, font=body_font,
                  fill=(205, 216, 235, 255))

    return _apply_art_direction(image, art_mode)



def _apply_art_direction(image: Image.Image, mode: str = "cinema_realiste") -> Image.Image:
    """Apply a lightweight final image treatment for the selected art pipeline."""
    profile = create_art_direction_plan(mode)
    result = image.convert("RGB")
    if profile["mode"] == "manga_animation":
        # Reduce tonal noise and add clean, restrained ink-like contours.
        result = ImageOps.posterize(result, 4)
        edges = ImageOps.grayscale(result.filter(ImageFilter.FIND_EDGES))
        edges = ImageOps.autocontrast(edges)
        edge_mask = edges.point(lambda value: 190 if value > 72 else 0)
        ink = Image.new("RGB", result.size, (24, 27, 38))
        result = Image.composite(ink, result, edge_mask)
        result = ImageEnhance.Color(result).enhance(1.12)
        result = ImageEnhance.Contrast(result).enhance(1.08)
    else:
        result = ImageEnhance.Color(result).enhance(1.08)
        result = ImageEnhance.Contrast(result).enhance(1.07)
        result = ImageEnhance.Sharpness(result).enhance(1.12)
        # Discreet cinematic letterbox bars, kept clear of the storyboard text panel.
        overlay = ImageDraw.Draw(result)
        overlay.rectangle((0, 0, result.width, 5), fill=(0, 0, 0))
        overlay.rectangle((0, result.height - 6, result.width, result.height), fill=(0, 0, 0))
    return result



def _apply_scene_fade(image: Image.Image, frame_index: int, frames_in_scene: int,
                      transition_frames: int = TRANSITION_FRAMES) -> Image.Image:
    """Apply a short fade from/to black at each scene boundary."""
    if frames_in_scene <= 0 or transition_frames <= 0:
        raise ValueError("Les paramètres de transition doivent être positifs.")
    fade_in = min(1.0, (frame_index + 1) / transition_frames)
    fade_out = min(1.0, (frames_in_scene - frame_index) / transition_frames)
    opacity = max(0.0, min(1.0, fade_in, fade_out))
    if opacity >= 1.0:
        return image
    black = Image.new("RGB", image.size, (0, 0, 0))
    return Image.blend(black, image, opacity)


def render_manifest_to_mp4(manifest: dict, output_path: str | Path,
                           style: str = "cosmic", narration_text: str | None = None,
                           narration_segments: list | None = None) -> dict:
    """Render a small MP4 motion-graphics video using a selected visual style."""
    if style not in VISUAL_STYLES:
        raise ValueError("Style visuel inconnu. Choisis cosmic, neon, sunset ou minimal.")
    if not isinstance(manifest, dict):
        raise TypeError("Le manifeste de rendu doit être un objet.")
    if manifest.get("project") != "NEXORA AI":
        raise ValueError("Le manifeste ne provient pas de NEXORA AI.")
    output_settings = manifest.get("output")
    if not isinstance(output_settings, dict) or output_settings.get("format") != "mp4":
        raise ValueError("Le moteur vidéo prototype prend actuellement en charge MP4 uniquement.")

    timeline = manifest.get("timeline")
    if not isinstance(timeline, list) or not timeline:
        raise ValueError("Le manifeste doit contenir au moins une scène.")
    if len(timeline) > MAX_SCENES:
        raise ValueError("Le prototype accepte au maximum cinq scènes.")

    total_duration = manifest.get("duration_seconds")
    if (not isinstance(total_duration, (int, float)) or isinstance(total_duration, bool)
            or total_duration <= 0 or total_duration > MAX_DURATION_SECONDS):
        raise ValueError("La durée doit être comprise entre 0 et 25 secondes.")

    expected_start = 0
    for scene in timeline:
        if not isinstance(scene, dict):
            raise TypeError("Chaque scène doit être un objet.")
        start = scene.get("start_seconds")
        end = scene.get("end_seconds")
        if (not isinstance(start, (int, float)) or isinstance(start, bool)
                or not isinstance(end, (int, float)) or isinstance(end, bool)
                or start != expected_start or end <= start):
            raise ValueError("La chronologie des scènes est invalide.")
        expected_start = end
    if expected_start != total_duration:
        raise ValueError("La durée totale ne correspond pas à la chronologie.")

    art_mode = manifest.get("art_direction", {}).get("mode", "cinema_realiste")
    sound_design_plan = create_sound_design_plan(timeline, art_mode=art_mode, style=style)
    validate_sound_design_plan(sound_design_plan)
    ambient_volume_expression = build_ambient_volume_expression(sound_design_plan)
    sound_effects_plan = create_sound_effects_plan(timeline, art_mode=art_mode)
    validate_sound_effects_plan(sound_effects_plan)
    from nexora_cinematic_sound_director import direct_cinematic_sound
    sound_effects_plan, cinematic_sound_director_plan = direct_cinematic_sound(sound_effects_plan, timeline)
    music_plan = create_music_plan(timeline, art_mode=art_mode)
    validate_music_plan(music_plan)
    world_consistency_plans = create_world_consistency_plans(timeline, art_mode)
    if any(not validate_world_consistency_plan(plan) for plan in world_consistency_plans):
        raise ValueError("Plan de cohérence des lieux invalide.")
    world_lighting_plans = create_world_lighting_plans(
        timeline, world_consistency_plans
    )
    if any(not validate_world_lighting_plan(plan) for plan in world_lighting_plans):
        raise ValueError("Plan de continuité lumineuse invalide.")

    director_plan = create_director_plan(
        timeline, art_mode=manifest.get("art_direction", {}).get("mode", "cinema_realiste")
    )
    validate_director_plan(director_plan)
    character_continuity_plan = create_character_continuity_plan(timeline)
    validate_character_continuity_plan(character_continuity_plan)
    character_profile = create_character_profile(timeline)
    character_sprite_set = generate_character_sprite_set(
        character_profile, timeline, visual_style=style,
        art_mode=manifest.get("art_direction", {}).get("mode", "cinema_realiste")
    )

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    audio_path = destination.with_suffix(".audio.wav")
    effects_path = destination.with_suffix(".effects.wav")
    music_path = destination.with_suffix(".music.wav")
    voice_paths = []
    audio_info = create_ambient_track(audio_path, total_duration, style=style)
    from nexora_audio_atmosphere_engine import create_atmosphere_plan, apply_atmosphere
    atmosphere_audio_plan = create_atmosphere_plan(timeline, [_scene_theme(scene) for scene in timeline])
    atmosphere_audio_info = apply_atmosphere(audio_path, atmosphere_audio_plan)
    sound_effects_info = create_sound_effects_track(effects_path, sound_effects_plan)
    music_info = create_music_track(music_path, music_plan)
    speech_info = {
        "speech_status": "not_requested" if narration_text is None and narration_segments is None else "unavailable",
        "engine": None, "segments_completed": 0, "segments": [],
        "note": "Aucune narration vocale demandée."
    }
    segments = narration_segments
    completed = []
    if narration_text is not None and segments is None:
        segments = [{"scene": None, "start_seconds": 0, "end_seconds": total_duration,
                     "duration_seconds": total_duration, "text": narration_text}]
    audio_timeline_sync_plan = create_audio_timeline_sync_plan(timeline, segments, fps=FPS)
    validate_audio_timeline_sync_plan(audio_timeline_sync_plan)
    segments = audio_timeline_sync_plan["narration_segments"]
    audio_master_plan = create_audio_master_plan(
        sound_design_plan, sound_effects_plan, segments
    )
    validate_audio_master_plan(audio_master_plan)
    music_direction_plan = create_cinematic_music_direction_plan(
        timeline, music_plan, segments
    )
    validate_cinematic_music_direction_plan(music_direction_plan)
    cinematic_audio_experience_plan = create_cinematic_audio_experience_plan(
        timeline, sound_design_plan, sound_effects_plan, music_plan,
        music_direction_plan, audio_master_plan, audio_timeline_sync_plan,
    )
    validate_cinematic_audio_experience_plan(cinematic_audio_experience_plan)
    from nexora_cinematic_audio_engine import create_cinematic_audio_engine_plan
    cinematic_audio_engine_plan = create_cinematic_audio_engine_plan(cinematic_audio_experience_plan)
    from nexora_audio_transition_engine import create_audio_transition_plan, build_audio_transition_expression
    audio_transition_plan = create_audio_transition_plan(cinematic_audio_engine_plan)
    transition_expression = build_audio_transition_expression(audio_transition_plan)
    from nexora_audio_continuity_engine import create_audio_continuity_plan, build_continuity_expression
    audio_continuity_plan = create_audio_continuity_plan(cinematic_audio_engine_plan)
    from nexora_audio_scene_bridge import create_audio_scene_bridge_plan, build_scene_bridge_expression
    audio_scene_bridge = create_audio_scene_bridge_plan(cinematic_audio_engine_plan)
    ambience_bridge = build_scene_bridge_expression(audio_scene_bridge, "ambience")
    music_bridge = build_scene_bridge_expression(audio_scene_bridge, "music")
    ambience_continuity = build_continuity_expression(audio_continuity_plan, "ambience")
    music_continuity = build_continuity_expression(audio_continuity_plan, "music")
    audio_quality_plan = create_audio_quality_plan(cinematic_audio_experience_plan)
    validate_audio_quality_plan(audio_quality_plan)
    completed = []
    if segments is not None:
        if not isinstance(segments, list) or len(segments) > MAX_SCENES:
            raise ValueError("La narration doit contenir au maximum cinq segments.")
        for index, segment in enumerate(segments, start=1):
            if not isinstance(segment, dict):
                raise TypeError("Chaque segment de narration doit être un objet.")
            start = segment.get("start_seconds")
            end = segment.get("end_seconds")
            text = segment.get("text")
            if (not isinstance(start, (int, float)) or isinstance(start, bool)
                    or not isinstance(end, (int, float)) or isinstance(end, bool)
                    or start < 0 or end <= start or end > total_duration
                    or not isinstance(text, str) or not text.strip()):
                raise ValueError("Un segment de narration possède des paramètres invalides.")
            voice_path = destination.with_name(destination.stem + f".voice_{index:02d}.wav")
            result = synthesize_narration(text, voice_path)
            segment_info = {
                "scene": segment.get("scene", index),
                "start_seconds": round(float(start), 2),
                "duration_seconds": round(float(end - start), 2),
                "speech_status": result["speech_status"],
                "engine": result.get("engine"),
            }
            speech_info["segments"].append(segment_info)
            if result["speech_status"] == "completed":
                voice_paths.append(voice_path)
                completed.append((voice_path, float(start), float(end - start)))
        speech_info["segments_completed"] = len(completed)
        engines = [item["engine"] for item in speech_info["segments"] if item["engine"]]
        speech_info["engine"] = engines[0] if engines else None
        speech_info["speech_status"] = "completed" if completed else "unavailable"
        speech_info["note"] = (
            "Narration synthétisée par scène et placée sur la chronologie."
            if completed else "Aucun segment vocal n'a pu être synthétisé ; seule l'ambiance sonore sera utilisée."
        )

    voice_activity = []
    for voice_path, start, duration in completed:
        try:
            voice_activity.append((start, duration, build_audio_activity_track(voice_path, FPS)))
        except (OSError, ValueError, wave.Error):
            voice_activity.append((start, duration, []))

    command = [
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24",
        "-r", str(FPS), "-i", "-", "-i", str(audio_path),
        "-i", str(effects_path), "-i", str(music_path),
    ]
    for voice_path in voice_paths:
        command.extend(["-i", str(voice_path)])
    from nexora_audio_auto_mix_engine import create_audio_auto_mix_plan, build_audio_auto_mix_filter
    audio_auto_mix_plan = create_audio_auto_mix_plan(audio_master_plan)
    from nexora_audio_voice_clarity_engine import create_voice_clarity_plan, build_voice_clarity_filter
    voice_clarity_plans = []
    from nexora_cinematic_audio_mixer import create_cinematic_mixer_plan, mixer_gain_expression
    cinematic_mixer = create_cinematic_mixer_plan(audio_master_plan)
    from nexora_cinematic_sound_polish import create_sound_polish_plan, build_sound_polish_filter
    sound_polish = create_sound_polish_plan(total_duration)
    polish_filter = build_sound_polish_filter(sound_polish)
    audio_mix = cinematic_audio_experience_plan["mix"]
    from nexora_dialogue_music_balance_engine import create_dialogue_music_balance_plan, build_dialogue_music_balance_expression
    dialogue_music_balance = create_dialogue_music_balance_plan(audio_master_plan)
    balance_expression = build_dialogue_music_balance_expression(dialogue_music_balance)
    music_volume_expression = f"({audio_mix['music_volume_expression']})*({balance_expression})"
    from nexora_audio_spatial_engine import create_audio_spatial_engine_plan
    from nexora_spatial_audio_engine import build_spatial_audio_filter
    from nexora_sound_depth_engine import build_sound_depth_filter
    audio_spatial_engine_plan = create_audio_spatial_engine_plan(sound_effects_plan, timeline)
    spatial_audio_plan = audio_spatial_engine_plan["spatial"]
    sound_depth_plan = audio_spatial_engine_plan["depth"]
    spatial_filter = build_spatial_audio_filter(spatial_audio_plan)
    depth_filter = build_sound_depth_filter(sound_depth_plan)
    from nexora_audio_dynamic_engine import create_audio_dynamic_plan, build_audio_dynamic_expression
    audio_dynamic_plan = create_audio_dynamic_plan(cinematic_audio_engine_plan, timeline)
    dynamic_expression = build_audio_dynamic_expression(audio_dynamic_plan)
    filters = [
        f"[1:a]volume='({audio_mix['ambient_volume_expression']})*({ambience_continuity})*({ambience_bridge})*({mixer_gain_expression(cinematic_mixer, 'ambience')})':eval=frame[bg]",
        f"[2:a]volume='{audio_mix['effects_volume_expression']}*({mixer_gain_expression(cinematic_mixer, 'effects')})':eval=frame,{spatial_filter},{depth_filter}[sfx]",
        f"[3:a]volume='({music_volume_expression})*({music_continuity})*({music_bridge})*({mixer_gain_expression(cinematic_mixer, 'music')})*({dynamic_expression})':eval=frame[music]",
    ]
    if voice_paths:
        mix_inputs = ["[bg]", "[sfx]", "[music]"]
        for index, (voice_path, start, duration) in enumerate(completed, start=4):
            delay_ms = int(round(start * 1000))
            clarity_plan = create_voice_clarity_plan(duration)
            voice_clarity_plans.append(clarity_plan)
            filters.append(
                f"[{index}:a]atrim=duration={duration:.3f},asetpts=PTS-STARTPTS,"
                f"{build_voice_clarity_filter(clarity_plan)},"
                f"adelay={delay_ms}|{delay_ms},volume=1.0[v{index}]"
            )
            mix_inputs.append(f"[v{index}]")
        filters.append(
            "".join(mix_inputs) +
            f"amix=inputs={len(mix_inputs)}:duration=first:dropout_transition=2[mixed];" +
            build_audio_auto_mix_filter(audio_auto_mix_plan).replace("[aout]", "[limited]") + ";" + polish_filter
        )
        command.extend([
            "-filter_complex", ";".join(filters),
            "-map", "0:v:0", "-map", "[aout]",
        ])
    else:
        filters.append(
            "[bg][sfx][music]amix=inputs=3:duration=first:dropout_transition=2[mixed];" +
            build_audio_auto_mix_filter(audio_auto_mix_plan).replace("[aout]", "[limited]") + ";" + polish_filter
        )
        command.extend([
            "-filter_complex", ";".join(filters),
            "-map", "0:v:0", "-map", "[aout]",
        ])
    command.extend([
        "-c:v", VIDEO_CODEC, "-preset", "ultrafast",
        "-c:a", "aac", "-b:a", "96k", "-shortest",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(destination)
    ])

    process = subprocess.Popen(command, stdin=subprocess.PIPE,
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        previous_frame = None
        visual_balance = (0, 0, 0)
        for scene_index, scene in enumerate(timeline, start=1):
            director_scene = director_plan["sequence"][scene_index - 1]
            duration = scene["end_seconds"] - scene["start_seconds"]
            frame_count = max(1, int(round(duration * FPS)))
            continuity_correction = 0.0
            smoothed_subject_anchor = None
            outgoing_scene_frame = previous_frame.copy() if previous_frame is not None else None
            previous_motion = None
            if scene_index > 1 and character_profile is not None:
                prior_scene = timeline[scene_index - 2]
                prior_performance = get_character_performance_plan(prior_scene, 1.0, infer_scene_pacing(prior_scene))
                previous_motion = get_scene_character_motion_plan(prior_scene, prior_performance["motion_progress"])
            for frame_index in range(frame_count):
                absolute_time = float(scene["start_seconds"]) + frame_index / FPS
                active_segment = next((
                    item for item in (segments or [])
                    if float(item["start_seconds"]) <= absolute_time < float(item["end_seconds"])
                ), None)
                audio_energy = 0.0
                if active_segment is not None:
                    speech_progress = (
                        absolute_time - float(active_segment["start_seconds"])
                    ) / max(float(active_segment["end_seconds"]) - float(active_segment["start_seconds"]), 0.001)
                    for voice_start, voice_duration, activity_track in voice_activity:
                        if voice_start <= absolute_time < voice_start + voice_duration:
                            audio_energy = get_audio_activity(
                                activity_track, absolute_time - voice_start, FPS
                            )
                            break
                else:
                    speech_progress = 0.0
                frame = _make_frame(scene, scene_index, len(timeline),
                                    frame_index, frame_count, style=style,
                                    character_profile=character_profile,
                                    character_sprite_set=character_sprite_set,
                                    art_mode=manifest.get("art_direction", {}).get("mode", "cinema_realiste"),
                                    speech_progress=speech_progress,
                                    speech_active=active_segment is not None,
                                    audio_energy=audio_energy,
                                    world_consistency_plan=world_consistency_plans[scene_index - 1],
                                    world_lighting_plan=world_lighting_plans[scene_index - 1],
                                    previous_motion=previous_motion)
                camera_motion = director_scene["camera_motion"]
                camera_transform = get_cinematic_camera_transform(
                    scene, frame_index / max(frame_count - 1, 1),
                    base_motion=camera_motion,
                    art_mode=manifest.get("art_direction", {}).get("mode", "cinema_realiste"),
                    shot_plan=director_scene.get("shot"),
                )
                from nexora_cinematic_shot_engine import refine_shot_transform
                camera_transform = refine_shot_transform(
                    camera_transform, director_scene["shot"],
                    frame_index / max(frame_count - 1, 1),
                )
                from nexora_cinematic_camera_v127 import refine_camera_v127
                camera_transform = refine_camera_v127(camera_transform, frame_index / max(frame_count - 1, 1))
                from nexora_action_camera_v133 import create_action_plan, refine_action_camera
                camera_transform = refine_action_camera(
                    camera_transform, create_action_plan(scene),
                    frame_index / max(frame_count - 1, 1))
                from nexora_motion_director_v134 import refine_motion_v134
                camera_transform = refine_motion_v134(
                    camera_transform, frame_index / max(frame_count - 1, 1))
                from nexora_cinematic_scene_director_v136 import coordinate_scene_camera
                camera_transform = coordinate_scene_camera(
                    camera_transform, frame_index / max(frame_count - 1, 1),
                    infer_scene_pacing(scene))
                from nexora_shot_sequencer_v137 import sequence_camera
                camera_transform = sequence_camera(
                    camera_transform, scene_index, frame_index / max(frame_count - 1, 1))
                if character_profile is not None:
                    from nexora_subject_tracking_v130 import track_subject
                    tracking_progress = frame_index / max(frame_count - 1, 1)
                    base_composition = get_scene_composition_plan(scene, tracking_progress)
                    cast_value = scene.get("characters", 1)
                    cast_count = len(cast_value) if isinstance(cast_value, list) else (cast_value if isinstance(cast_value, int) and not isinstance(cast_value, bool) else 1)
                    tracking_composition = create_cinematic_composition_plan(scene, base_composition, tracking_progress, max(1, min(8, cast_count)))
                    if validate_cinematic_composition_plan(tracking_composition):
                        from nexora_motion_sync_v135 import smooth_anchor
                        smoothed_subject_anchor = smooth_anchor(
                            smoothed_subject_anchor, tracking_composition["subject_anchor"])
                        camera_transform = track_subject(camera_transform, smoothed_subject_anchor, frame.size)
                frame = apply_camera_transform(frame, camera_transform)
                parallax_plan = create_depth_parallax_plan(scene, frame_index / max(frame_count - 1, 1), camera_transform)
                if not validate_depth_parallax_plan(parallax_plan):
                    raise ValueError("Plan de parallaxe invalide.")
                frame = apply_depth_parallax(frame, parallax_plan)
                from nexora_cinematic_video_engine import create_cinematic_finish_plan, apply_cinematic_finish
                from nexora_cinematic_color_engine import create_color_plan, apply_color_grade
                from nexora_cinematic_lighting_engine import create_lighting_finish_plan, apply_lighting_finish
                frame = apply_lighting_finish(frame, create_lighting_finish_plan(scene))
                from nexora_cinematic_shadow_engine import create_shadow_plan, apply_shadow_finish
                frame = apply_shadow_finish(frame, create_shadow_plan(scene))
                from nexora_cinematic_atmosphere_engine import create_atmosphere_plan, apply_atmosphere_finish
                frame = apply_atmosphere_finish(frame, create_atmosphere_plan(scene))
                frame = apply_color_grade(frame, create_color_plan(scene))
                from nexora_cinematic_focus_v128 import apply_cinematic_focus
                frame = apply_cinematic_focus(frame, scene)
                from nexora_depth_of_field_v129 import apply_depth_of_field
                frame = apply_depth_of_field(frame, scene)
                frame = apply_cinematic_finish(frame, create_cinematic_finish_plan(scene))
                from nexora_cinematic_scene_continuity import create_scene_continuity, apply_scene_continuity
                if frame_index == 0 and scene_index > 1:
                    continuity_correction = create_scene_continuity(previous_frame, frame)
                from nexora_visual_balance_v132 import create_visual_balance, apply_visual_balance
                if frame_index == 0:
                    visual_balance = create_visual_balance(previous_frame, frame)
                frame = apply_visual_balance(frame, visual_balance, frame_index)
                frame = apply_scene_continuity(frame, continuity_correction, frame_index)
                if scene_index == 1:
                    frame = _apply_scene_fade(frame, frame_index, frame_count)
                elif frame_index < TRANSITION_FRAMES:
                    transition_kind = director_scene["transition"]
                    from nexora_camera_transition_v131 import apply_camera_transition
                    frame = apply_camera_transition(outgoing_scene_frame, frame, transition_kind,
                                                    frame_index, TRANSITION_FRAMES)
                if scene_index == len(timeline):
                    frame = apply_fade_out(frame, frame_index, frame_count, TRANSITION_FRAMES)
                previous_frame = frame.copy()
                if process.stdin is None:
                    raise RuntimeError("Le flux vidéo n'est pas disponible.")
                process.stdin.write(frame.tobytes())
        if process.stdin:
            process.stdin.close()
        error_output = process.stderr.read() if process.stderr else b""
        return_code = process.wait()
        if return_code != 0:
            raise RuntimeError("Échec de l'encodage vidéo : " +
                               error_output.decode("utf-8", errors="replace")[-500:])
    except Exception:
        if process.poll() is None:
            process.kill()
        process.wait()
        destination.unlink(missing_ok=True)
        audio_path.unlink(missing_ok=True)
        effects_path.unlink(missing_ok=True)
        music_path.unlink(missing_ok=True)
        for voice_path in voice_paths:
            voice_path.unlink(missing_ok=True)
        raise
    finally:
        audio_path.unlink(missing_ok=True)
        for voice_path in voice_paths:
            voice_path.unlink(missing_ok=True)

    if not destination.exists() or destination.stat().st_size == 0:
        raise RuntimeError("Le fichier vidéo n'a pas été créé correctement.")

    waveform_path = destination.with_name(destination.stem + ".waveform_analysis.wav")
    audio_waveform_report = {
        "module": "NEXORA AUDIO WAVEFORM ANALYZER",
        "version": "10.2",
        "status": "unavailable",
        "reason": "L'extraction audio du MP4 n'a pas abouti.",
        "true_peak_measured": False,
    }
    try:
        extraction = subprocess.run(
            [
                ffmpeg, "-y", "-loglevel", "error", "-i", str(destination),
                "-vn", "-ac", "2", "-ar", "22050", "-c:a", "pcm_s16le",
                "-f", "wav", str(waveform_path),
            ],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            timeout=30, check=False,
        )
        if extraction.returncode == 0 and waveform_path.exists():
            audio_waveform_report = analyze_wav_file(waveform_path)
            validate_waveform_report(audio_waveform_report)
    except (OSError, subprocess.SubprocessError, ValueError, wave.Error):
        audio_waveform_report["reason"] = "Analyse indisponible ; le rendu vidéo reste conservé."
    finally:
        waveform_path.unlink(missing_ok=True)

    from nexora_audio_intelligence_engine import (
        create_audio_intelligence_plan, validate_audio_intelligence_plan,
    )
    audio_intelligence_plan = create_audio_intelligence_plan(
        audio_waveform_report, audio_quality_plan
    )
    validate_audio_intelligence_plan(audio_intelligence_plan)

    return {
        "render_status": "completed",
        "renderer": "NEXORA VIDEO CORE",
        "video_type": "procedural_motion_graphics",
        "visual_style": style,
        "visual_style_label": VISUAL_STYLES[style]["label"],
        "art_direction": create_art_direction_plan(
            manifest.get("art_direction", {}).get("mode", "cinema_realiste")
        ),
        "character": {
            "character_id": character_profile["character_id"],
            "continuity_module": "NEXORA CHARACTER CONTINUITY ENGINE V6.2",
            "continuity_plan": character_continuity_plan,
            "eye_animation_module": "NEXORA CHARACTER EYE ANIMATION ENGINE V6.5",
            "lip_sync_module": "NEXORA CHARACTER LIP-SYNC ENGINE V6.7",
            "lip_sync_mode": "wav_audio_energy_and_narration_timing_approximation",
            "audio_analysis_module": "NEXORA AUDIO ACTIVITY ENGINE V6.7",
            "emotion_performance_module": "NEXORA CHARACTER EMOTION PERFORMANCE ENGINE V6.8",
            "body_language_module": "NEXORA CHARACTER BODY LANGUAGE ENGINE V6.9",
            "scene_performance_module": "NEXORA CHARACTER SCENE PERFORMANCE ENGINE V7.0",
            "multi_character_movement_module": "NEXORA MULTI-CHARACTER MOVEMENT ENGINE V7.4",
            "character_spatial_interaction_module": "NEXORA CHARACTER SPATIAL INTERACTION ENGINE V7.5",
            "environment_interaction_module": "NEXORA ENVIRONMENT INTERACTION ENGINE V7.6",
            "environment_interaction_plans": [
                create_environment_interaction_plan(
                    scene, create_multi_character_layout(
                        scene, create_scene_performance_plan(scene, 0.5)
                    ), 0.5
                ) for scene in timeline
            ],
            "environment_attention_timing_module": "NEXORA ENVIRONMENT ATTENTION TIMING ENGINE V7.7",
            "environment_reaction_module": "NEXORA ENVIRONMENT REACTION ENGINE V7.8",
            "environment_reaction_plans": [
                create_environment_reaction_plan(scene, 0.5)
                for scene in timeline
            ],
            "environment_attention_timing_plans": [
                get_environment_attention_timing_plan(
                    environment_plan["attention_target"], 0.5,
                    max((actor["attention_intensity"] for actor in environment_plan["actors"]), default=0.0)
                ) for environment_plan in [
                    create_environment_interaction_plan(
                        scene, create_multi_character_layout(
                            scene, create_scene_performance_plan(scene, 0.5)
                        ), 0.5
                    ) for scene in timeline
                ]
            ],
            "character_spatial_interaction_plans": [
                create_character_spatial_interaction_plan(
                    scene, create_multi_character_layout(
                        scene, create_scene_performance_plan(scene, 0.5)
                    ), create_character_interaction_plan(
                        scene, create_scene_performance_plan(scene, 0.5),
                        create_multi_character_layout(
                            scene, create_scene_performance_plan(scene, 0.5)
                        ), 0.5
                    ), 0.5
                ) for scene in timeline
            ],
            "multi_character_movement_plans": [
                create_multi_character_movement_plan(
                    scene, create_scene_performance_plan(scene, 0.5),
                    create_multi_character_layout(
                        scene, create_scene_performance_plan(scene, 0.5)
                    ), 0.5
                ) for scene in timeline
            ],
            "scene_performance_plans": [
                create_scene_performance_plan(scene, 0.5)
                for scene in timeline
            ],
            "body_language_plans": [
                get_character_body_language_plan(
                    get_scene_expression(scene), 0.5, infer_scene_pacing(scene)
                ) for scene in timeline
            ],
            "emotion_performance_plans": [
                get_character_emotion_performance_plan(
                    get_scene_expression(scene), 0.5, infer_scene_pacing(scene)
                ) for scene in timeline
            ],
            "lip_sync_speech_segments": [
                {"start_seconds": round(float(item["start_seconds"]), 2),
                 "end_seconds": round(float(item["end_seconds"]), 2),
                 "scene": item.get("scene")}
                for item in (segments or [])
            ],
            "eye_animation_plans": [
                {"scene": index + 1, **get_character_eye_plan(
                    0.5, infer_scene_pacing(scene), get_scene_expression(scene)
                )}
                for index, scene in enumerate(timeline)
            ],
            "character_assets": {
                "module": "NEXORA CHARACTER ASSET GENERATOR",
                "version": "4.6",
                "sprite_count": character_sprite_set["sprite_count"],
                "integrated_in_video": True,
                "render_mode": "reusable_procedural_rgba_sprites",
            },
            "archetype": character_profile["archetype"],
            "label": character_profile["label"],
            "consistency": character_profile["consistency"],
            "color_name": character_profile["color_name"],
            "accessory": character_profile["accessory"],
            "character_style_module": "NEXORA CHARACTER STYLE ENGINE V4.5",
            "character_style_plan": get_character_style_plan(character_profile, style),
            "expressions": sorted({get_scene_emotion_plan(scene)["emotion"] for scene in timeline}),
            "emotion_plans": [
                {"scene": index + 1, "emotion": plan["emotion"],
                 "pose": plan["pose"], "gesture": plan["gesture"],
                 "gesture_module": "NEXORA CHARACTER GESTURE ENGINE"}
                for index, scene in enumerate(timeline)
                if (plan := get_scene_emotion_plan(scene)) is not None
            ],
            "interactions": [
                {"scene": index + 1, **plan["interaction"]}
                for index, scene in enumerate(timeline)
                if (plan := get_scene_emotion_plan(scene))["interaction"] is not None
            ],
            "scene_interaction_plans": [
                {"scene": index + 1, **get_scene_interaction_plan(scene)}
                for index, scene in enumerate(timeline)
            ],
            "emotion_module": "NEXORA CHARACTER EMOTION ENGINE",
            "motion_module": "NEXORA CHARACTER MOTION ENGINE V5.0",
            "performance_module": "NEXORA CHARACTER PERFORMANCE ENGINE V6.1",
            "performance_plans": [
                {"scene": index + 1, **get_character_performance_plan(
                    scene, 0.5, infer_scene_pacing(scene)
                )}
                for index, scene in enumerate(timeline)
            ],
            "motion_plans": [
                {"scene": index + 1, **get_scene_character_motion_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "physics_module": "NEXORA CHARACTER PHYSICS ENGINE V5.1",
            "physics_plans": [
                {"scene": index + 1, **get_character_physics_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "movement_module": "NEXORA CHARACTER MOVEMENT ENGINE V5.2",
            "movement_plans": [
                {"scene": index + 1, **get_character_movement_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "path_module": "NEXORA CHARACTER PATH ENGINE V5.3",
            "path_plans": [
                {"scene": index + 1, **get_character_path_plan(
                    scene, 0.5, get_character_movement_plan(scene, 0.5)
                )}
                for index, scene in enumerate(timeline)
            ],
            "gesture_module": "NEXORA CHARACTER GESTURE ENGINE",
            "interaction_module": "NEXORA CHARACTER INTERACTION",
            "environment_animation_module": "NEXORA ENVIRONMENT ANIMATION ENGINE V7.9",
            "environment_physics_module": "NEXORA ENVIRONMENT PHYSICS ENGINE V8.0",
            "environment_deformation_module": "NEXORA ENVIRONMENT DEFORMATION ENGINE V8.1",
            "scene_environment_module": "NEXORA SCENE ENVIRONMENT GENERATOR V8.2",
            "scene_environment_plans": [
                plan["environment_plan"] for plan in world_consistency_plans
            ],
            "world_consistency_module": "NEXORA WORLD CONSISTENCY ENGINE V8.3",
            "world_consistency_plans": world_consistency_plans,
            "world_detail_module": "NEXORA WORLD DETAIL ENGINE V8.4",
            "world_detail_plans": [
                create_world_detail_plan(
                    scene,
                    world_consistency_plans[index]["environment_plan"],
                    index + 1,
                    manifest.get("art_direction", {}).get("mode", "cinema_realiste"),
                )
                for index, scene in enumerate(timeline)
            ],
            "action_continuity_module_v138": "NEXORA CHARACTER ACTION CONTINUITY ENGINE V13.8",
            "shot_sequencer_module_v137": "NEXORA CINEMATIC SHOT SEQUENCER V13.7",
            "scene_director_module_v136": "NEXORA CINEMATIC SCENE DIRECTOR V13.6",
            "motion_sync_module_v135": "NEXORA CHARACTER MOTION SYNCHRONIZER V13.5",
            "motion_director_module_v134": "NEXORA CINEMATIC MOTION DIRECTOR V13.4",
            "action_camera_module_v133": "NEXORA CINEMATIC ACTION ENGINE V13.3",
            "visual_balance_module_v132": "NEXORA CINEMATIC VISUAL CONSISTENCY ENGINE V13.2",
            "camera_transition_module_v131": "NEXORA CINEMATIC CAMERA TRANSITION ENGINE V13.1",
            "subject_tracking_module_v130": "NEXORA SUBJECT TRACKING ENGINE V13.0",
            "depth_of_field_module_v129": "NEXORA CINEMATIC DEPTH OF FIELD ENGINE V12.9",
            "cinematic_focus_module_v128": "NEXORA CINEMATIC FOCUS ENGINE V12.8",
            "cinematic_camera_module_v127": "NEXORA CINEMATIC CAMERA ENGINE V12.7",
            "cinematic_atmosphere_module": "NEXORA CINEMATIC ATMOSPHERE ENGINE V12.6",
            "world_lighting_module": "NEXORA WORLD LIGHTING CONTINUITY ENGINE V8.5",
            "depth_parallax_module": "NEXORA SCENE DEPTH & PARALLAX ENGINE V8.6",
            "depth_parallax_plans": [create_depth_parallax_plan(scene, 0.5) for scene in timeline],
            "world_lighting_plans": world_lighting_plans,
            "environment_deformation_plans": [
                create_environment_deformation_plan(scene, 0.5)
                for scene in timeline
            ],
            "environment_physics_plans": [
                create_environment_physics_plan(
                    scene,
                    create_environment_animation_plan(
                        scene, 0.5,
                        manifest.get("art_direction", {}).get("mode", "cinema_realiste")
                    ),
                    0.5,
                )
                for scene in timeline
            ],
            "environment_animation_plans": [
                create_environment_animation_plan(scene, 0.5,
                    manifest.get("art_direction", {}).get("mode", "cinema_realiste"))
                for scene in timeline
            ],
            "lighting_module": "NEXORA LIGHTING ENGINE",
            "depth_module": "NEXORA DEPTH ENGINE",
            "atmosphere_module": "NEXORA ATMOSPHERE ENGINE",
            "texture_module": "NEXORA TEXTURE ENGINE",
            "material_module": "NEXORA MATERIAL ENGINE",
            "visual_quality_module": "NEXORA VISUAL QUALITY ENGINE V4.0",
            "scene_composition_module": "NEXORA SCENE COMPOSITION ENGINE V4.1",
            "cinematic_composition_module": "NEXORA CINEMATIC ENVIRONMENT COMPOSITION V8.7",
            "scene_visual_continuity_module": "NEXORA SCENE VISUAL CONTINUITY ENGINE V8.8",
            "scene_visual_continuity_plans": create_scene_visual_continuity_plans(
                timeline,
                world_consistency_plans,
                [
                    create_cinematic_composition_plan(
                        scene, get_scene_composition_plan(scene, 0.5), 0.5,
                        max(1, min(8, len(scene.get("characters", [])) if isinstance(scene.get("characters"), list) else 1))
                    ) for scene in timeline
                ],
            ),
            "cinematic_composition_plans": [
                create_cinematic_composition_plan(
                    scene, get_scene_composition_plan(scene, 0.5), 0.5,
                    max(1, min(8, len(scene.get("characters", [])) if isinstance(scene.get("characters"), list) else 1))
                ) for scene in timeline
            ],
            "scene_composition_plans": [
                {"scene": index + 1, **get_scene_composition_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "visual_quality_plans": [
                {"scene": index + 1, **get_scene_visual_quality_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "material_plans": [
                {"scene": index + 1, **get_scene_material_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "texture_plans": [
                {"scene": index + 1, **get_scene_texture_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "atmosphere_plans": [
                {"scene": index + 1, **get_scene_atmosphere_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "depth_plans": [
                {"scene": index + 1, **get_scene_depth_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "cinematic_light_atmosphere_module": "NEXORA CINEMATIC LIGHT & ATMOSPHERE DIRECTOR V8.9",
            "cinematic_light_atmosphere_plans": [
                create_cinematic_light_atmosphere_plan(
                    scene,
                    get_scene_lighting_plan(scene, 0.5),
                    get_scene_atmosphere_plan(scene, 0.5),
                    0.5,
                ) for scene in timeline
            ],
            "lighting_plans": [
                {"scene": index + 1, **get_scene_lighting_plan(scene, 0.5)}
                for index, scene in enumerate(timeline)
            ],
            "environment_animation_plans": [
                {"scene": index + 1, **_environment_animation_plan(_scene_theme(scene), 0.5)}
                for index, scene in enumerate(timeline)
            ],
        },
        "director": director_plan,
        "transition": "scene_specific",
        "transition_types": [normalize_transition(scene.get("transition", "crossfade")) for scene in timeline],
        "transition_frames": TRANSITION_FRAMES,
        "audio": audio_info,
        "sound_design": sound_design_plan,
        "sound_effects": sound_effects_plan,
        "cinematic_sound_director": cinematic_sound_director_plan,
        "sound_effects_audio": sound_effects_info,
        "music_module": "NEXORA MUSIC GENERATION ENGINE V9.8",
        "music_plan": music_plan,
        "music_audio": music_info,
        "music_director_module": "NEXORA CINEMATIC MUSIC DIRECTOR V9.9",
        "music_direction": music_direction_plan,
        "cinematic_audio_experience_module": "NEXORA CINEMATIC AUDIO EXPERIENCE V10.0",
        "cinematic_audio_experience": cinematic_audio_experience_plan,
        "audio_quality_module": "NEXORA AUDIO QUALITY ENGINE V10.1",
        "audio_quality": audio_quality_plan,
        "audio_waveform_module": "NEXORA AUDIO WAVEFORM ANALYZER V10.2",
        "audio_waveform_analysis": audio_waveform_report,
        "audio_intelligence_module": "NEXORA AUDIO INTELLIGENCE ENGINE V10.3",
        "audio_intelligence": audio_intelligence_plan,
        "audio_master_module": "NEXORA AUDIO MASTER ENGINE V9.7",
        "audio_master": audio_master_plan,
        "audio_auto_mix": audio_auto_mix_plan,
        "dialogue_music_balance": dialogue_music_balance,
        "spatial_audio": spatial_audio_plan,
        "sound_depth": sound_depth_plan,
        "cinematic_audio_engine": cinematic_audio_engine_plan,
        "audio_transition": audio_transition_plan,
        "audio_continuity": audio_continuity_plan,
        "audio_scene_bridge": audio_scene_bridge,
        "cinematic_audio_mixer": cinematic_mixer,
        "cinematic_sound_polish": sound_polish,
        "audio_spatial_engine": audio_spatial_engine_plan,
        "audio_dynamic_engine": audio_dynamic_plan,
        "audio_atmosphere": atmosphere_audio_plan,
        "audio_atmosphere_result": atmosphere_audio_info,
        "voice_clarity_plans": voice_clarity_plans,
        "speech": speech_info,
        "audio_timeline_sync": audio_timeline_sync_plan,
        "file": destination.name,
        "width": WIDTH,
        "height": HEIGHT,
        "fps": FPS,
        "duration_seconds": total_duration,
        "note": (
            "Vidéo MP4 créée par le moteur graphique original NEXORA. "
            "Ce prototype anime des formes et du texte ; ce n'est pas encore "
            "un modèle IA qui génère des scènes photoréalistes."
        )
    }
