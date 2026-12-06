"""NEXORA SCENE DEPTH & PARALLAX ENGINE V8.6: lightweight layered 2D depth."""
from __future__ import annotations
import math
from PIL import Image, ImageDraw, ImageFilter
_LAYERS = (("background", 0.22, 0.0, 0.62), ("midground", 0.52, 0.38, 0.86), ("foreground", 0.88, 0.68, 1.0))

def create_depth_parallax_plan(scene: dict, progress: float, camera_transform: dict | None = None) -> dict:
    if not isinstance(scene, dict): raise TypeError("La scène doit être un objet.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)): raise TypeError("Progression invalide.")
    if not math.isfinite(progress) or not 0 <= progress <= 1: raise ValueError("Progression hors limites.")
    if camera_transform is not None and not isinstance(camera_transform, dict): raise TypeError("Caméra invalide.")
    camera_transform = camera_transform or {}
    offset, scale = camera_transform.get("offset_x", 0.0), camera_transform.get("scale", 1.0)
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in (offset, scale)): raise ValueError("Paramètres caméra invalides.")
    if abs(offset) > 80 or not 0.85 <= scale <= 1.25: raise ValueError("Paramètres caméra hors limites.")
    signal = float(offset) + (float(scale) - 1.0) * 320.0
    if abs(signal) < 0.01: signal = math.sin(progress * math.pi * 2.0) * 2.5
    layers = [{"name": name, "offset_x": round(max(-12.0, min(12.0, -signal * factor)), 3), "top": top, "bottom": bottom, "depth_factor": factor} for name, factor, top, bottom in _LAYERS]
    return {"version":"8.6","module":"NEXORA SCENE DEPTH & PARALLAX ENGINE","progress":round(float(progress),4),"layers":layers,"layer_count":3,"deterministic":True,"limitation":"layered_2d_parallax_not_3d_geometry"}

def validate_depth_parallax_plan(plan: dict) -> bool:
    if not isinstance(plan, dict) or plan.get("version") != "8.6" or plan.get("module") != "NEXORA SCENE DEPTH & PARALLAX ENGINE": return False
    layers = plan.get("layers")
    if not isinstance(layers, list) or len(layers) != 3 or plan.get("layer_count") != 3: return False
    for layer, name in zip(layers, ("background", "midground", "foreground")):
        if not isinstance(layer, dict) or layer.get("name") != name: return False
        value, top, bottom = layer.get("offset_x"), layer.get("top"), layer.get("bottom")
        if isinstance(value, bool) or not isinstance(value, (int,float)) or not -12 <= value <= 12: return False
        if not isinstance(top,(int,float)) or not isinstance(bottom,(int,float)) or not 0 <= top < bottom <= 1: return False
    p = plan.get("progress")
    return isinstance(p,(int,float)) and not isinstance(p,bool) and 0 <= p <= 1

def apply_depth_parallax(image: Image.Image, plan: dict) -> Image.Image:
    if not isinstance(image, Image.Image): raise TypeError("Image Pillow attendue.")
    if not validate_depth_parallax_plan(plan): raise ValueError("Plan de parallaxe invalide.")
    if image.width < 2 or image.height < 2: return image.copy()
    result, width, height = image.copy(), image.width, image.height
    for layer in plan["layers"]:
        shift = int(round(layer["offset_x"]))
        if not shift: continue
        shifted = image.transform(image.size, Image.Transform.AFFINE, (1,0,-shift,0,1,0), resample=Image.Resampling.BICUBIC, fillcolor=image.getpixel((0,0)))
        mask = Image.new("L", image.size, 0)
        ImageDraw.Draw(mask).rectangle((0,int(layer["top"]*height),width,int(layer["bottom"]*height)), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(radius=max(2,height//90)))
        result = Image.composite(shifted, result, mask)
    return result
