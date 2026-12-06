"""NEXORA CHARACTER ASSET EXPORTER V4.7.

Exports procedural RGBA character sprites as PNG files and a portable ZIP archive.
No image model is trained or called by this module.
"""
from __future__ import annotations

from io import BytesIO
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from PIL import Image


_MAX_SPRITES = 20
_KEY_PATTERN = re.compile(r"^[a-z]+_[a-z]+$")
_SAFE_ID_PATTERN = re.compile(r"[^a-zA-Z0-9_-]+")


def _validated_sprite_set(sprite_set: dict) -> tuple[str, dict, list[dict]]:
    if not isinstance(sprite_set, dict):
        raise TypeError("Le jeu de sprites doit être un objet.")
    if sprite_set.get("module") != "NEXORA CHARACTER ASSET GENERATOR":
        raise ValueError("Le jeu ne provient pas du générateur de personnages NEXORA.")
    sprites = sprite_set.get("sprites")
    if not isinstance(sprites, dict) or not sprites:
        raise ValueError("Le jeu doit contenir au moins un sprite.")
    if len(sprites) > _MAX_SPRITES:
        raise ValueError("Un export accepte au maximum vingt sprites.")
    raw_id = str(sprite_set.get("character_id") or "character")
    safe_id = _SAFE_ID_PATTERN.sub("_", raw_id).strip("_-")[:48] or "character"
    assets = []
    for key, image in sprites.items():
        if not isinstance(key, str) or not _KEY_PATTERN.fullmatch(key):
            raise ValueError("Clé de sprite invalide.")
        if not isinstance(image, Image.Image) or image.mode != "RGBA":
            raise ValueError("Chaque sprite doit être une image Pillow RGBA.")
        if (image.width < 1 or image.height < 1 or
                image.width > 512 or image.height > 512):
            raise ValueError("Les dimensions des sprites doivent être comprises entre 1 et 512 pixels.")
        assets.append({
            "sprite_id": f"{raw_id}:{key}",
            "filename": f"{safe_id}_{key}.png",
            "pose": key.rsplit("_", 1)[0],
            "expression": key.rsplit("_", 1)[1],
            "format": "PNG",
            "mode": "RGBA",
            "width": image.width,
            "height": image.height,
            "transparent_background": True,
        })
    assets.sort(key=lambda item: item["filename"])
    return safe_id, sprites, assets


def create_character_sprite_archive(sprite_set: dict) -> bytes:
    """Return a ZIP archive containing PNG sprites and a JSON manifest."""
    safe_id, sprites, assets = _validated_sprite_set(sprite_set)
    manifest = {
        "project": "NEXORA AI",
        "module": "NEXORA CHARACTER ASSET EXPORTER",
        "version": "4.7",
        "source_module": sprite_set["module"],
        "source_version": str(sprite_set.get("version", "unknown")),
        "character_id": str(sprite_set.get("character_id") or "character"),
        "safe_character_id": safe_id,
        "visual_style": str(sprite_set.get("visual_style", "cosmic")),
        "identity_preserved": bool(sprite_set.get("identity_preserved", False)),
        "sprite_count": len(assets),
        "sprites": assets,
        "capability": "portable_png_sprite_archive",
        "limitation": "procedural_2d_character_assets_not_a_trained_generation_model",
    }
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        for asset in assets:
            image_buffer = BytesIO()
            sprites[asset["pose"] + "_" + asset["expression"]].save(
                image_buffer, format="PNG", optimize=True
            )
            info = __import__("zipfile").ZipInfo(asset["filename"])
            info.date_time = (2020, 1, 1, 0, 0, 0)
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, image_buffer.getvalue())
        manifest_info = __import__("zipfile").ZipInfo("manifest.json")
        manifest_info.date_time = (2020, 1, 1, 0, 0, 0)
        manifest_info.compress_type = ZIP_DEFLATED
        archive.writestr(
            manifest_info,
            json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8")
        )
    return buffer.getvalue()


def export_character_sprite_set(sprite_set: dict, output_dir: str | Path) -> dict:
    """Write individual PNG files and a manifest into a caller-selected folder."""
    safe_id, sprites, assets = _validated_sprite_set(sprite_set)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    written = []
    for asset in assets:
        path = directory / asset["filename"]
        sprites[asset["pose"] + "_" + asset["expression"]].save(path, format="PNG", optimize=True)
        written.append(str(path))
    manifest_path = directory / f"{safe_id}_manifest.json"
    manifest_path.write_text(json.dumps({
        "project": "NEXORA AI",
        "module": "NEXORA CHARACTER ASSET EXPORTER",
        "version": "4.7",
        "character_id": str(sprite_set.get("character_id") or "character"),
        "visual_style": str(sprite_set.get("visual_style", "cosmic")),
        "sprite_count": len(assets),
        "sprites": assets,
    }, ensure_ascii=False, sort_keys=True, indent=2), encoding="utf-8")
    return {
        "module": "NEXORA CHARACTER ASSET EXPORTER",
        "version": "4.7",
        "character_id": str(sprite_set.get("character_id") or "character"),
        "sprite_count": len(assets),
        "files": written,
        "manifest": str(manifest_path),
        "format": "PNG",
    }
