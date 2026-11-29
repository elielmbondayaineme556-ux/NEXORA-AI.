"""NEXORA VIDEO CORE: original, lightweight procedural motion-graphics renderer.

This first renderer creates a real MP4 from storyboard scenes using animated graphic
elements and typography. It is not a learned text-to-video model and does not create
photorealistic AI imagery.
"""

from __future__ import annotations

import hashlib
import math
import subprocess
from pathlib import Path

import imageio_ffmpeg
from nexora_audio import create_ambient_track
from nexora_speech_engine import synthesize_narration
from PIL import Image, ImageDraw, ImageFont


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


def _make_frame(scene: dict, scene_number: int, scene_count: int, frame_index: int,
                frames_in_scene: int, style: str = "cosmic") -> Image.Image:
    progress = frame_index / max(frames_in_scene - 1, 1)
    deep, accent = _scene_palette(scene, style)
    image = Image.new("RGB", (WIDTH, HEIGHT), deep)
    draw = ImageDraw.Draw(image, "RGBA")

    # Subtle layered background.
    for band in range(18):
        y0 = band * 20
        shade = tuple(min(255, channel + band // 2) for channel in deep)
        draw.rectangle((0, y0, WIDTH, y0 + 20), fill=shade + (255,))

    # Abstract moving subject and orbit create a simple camera-motion illusion.
    center_x = int(500 - progress * 210)
    center_y = int(125 + math.sin(progress * math.tau) * 24)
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

    return image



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

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    audio_path = destination.with_suffix(".audio.wav")
    voice_paths = []
    audio_info = create_ambient_track(audio_path, total_duration, style=style)
    speech_info = {
        "speech_status": "not_requested" if narration_text is None and narration_segments is None else "unavailable",
        "engine": None, "segments_completed": 0, "segments": [],
        "note": "Aucune narration vocale demandée."
    }
    segments = narration_segments
    if narration_text is not None and segments is None:
        segments = [{"scene": 1, "start_seconds": 0, "end_seconds": total_duration,
                     "duration_seconds": total_duration, "text": narration_text}]
    if segments is not None:
        if not isinstance(segments, list) or len(segments) > MAX_SCENES:
            raise ValueError("La narration doit contenir au maximum cinq segments.")
        completed = []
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

    command = [
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24",
        "-r", str(FPS), "-i", "-", "-i", str(audio_path),
    ]
    for voice_path in voice_paths:
        command.extend(["-i", str(voice_path)])
    if voice_paths:
        filters = ["[1:a]volume=0.32[bg]"]
        mix_inputs = ["[bg]"]
        for index, (voice_path, start, duration) in enumerate(completed, start=2):
            delay_ms = int(round(start * 1000))
            filters.append(
                f"[{index}:a]atrim=duration={duration:.3f},asetpts=PTS-STARTPTS,"
                f"adelay={delay_ms}|{delay_ms},volume=1.0[v{index}]"
            )
            mix_inputs.append(f"[v{index}]")
        filters.append(
            "".join(mix_inputs) +
            f"amix=inputs={len(mix_inputs)}:duration=first:dropout_transition=2[aout]"
        )
        command.extend([
            "-filter_complex", ";".join(filters),
            "-map", "0:v:0", "-map", "[aout]",
        ])
    else:
        command.extend(["-map", "0:v:0", "-map", "1:a:0"])
    command.extend([
        "-c:v", VIDEO_CODEC, "-preset", "ultrafast",
        "-c:a", "aac", "-b:a", "96k", "-shortest",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(destination)
    ])

    process = subprocess.Popen(command, stdin=subprocess.PIPE,
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for scene_index, scene in enumerate(timeline, start=1):
            duration = scene["end_seconds"] - scene["start_seconds"]
            frame_count = max(1, int(round(duration * FPS)))
            for frame_index in range(frame_count):
                frame = _make_frame(scene, scene_index, len(timeline),
                                    frame_index, frame_count, style=style)
                frame = _apply_scene_fade(frame, frame_index, frame_count)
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
        for voice_path in voice_paths:
            voice_path.unlink(missing_ok=True)
        raise
    finally:
        audio_path.unlink(missing_ok=True)
        for voice_path in voice_paths:
            voice_path.unlink(missing_ok=True)

    if not destination.exists() or destination.stat().st_size == 0:
        raise RuntimeError("Le fichier vidéo n'a pas été créé correctement.")

    return {
        "render_status": "completed",
        "renderer": "NEXORA VIDEO CORE",
        "video_type": "procedural_motion_graphics",
        "visual_style": style,
        "visual_style_label": VISUAL_STYLES[style]["label"],
        "transition": "fade_to_black",
        "transition_frames": TRANSITION_FRAMES,
        "audio": audio_info,
        "speech": speech_info,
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
