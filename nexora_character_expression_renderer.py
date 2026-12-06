"""NEXORA CHARACTER EXPRESSION RENDERER V6.3.

Adds restrained, mode-aware facial accents to the existing lightweight 2D character.
"""
from __future__ import annotations

from nexora_expression_timing_engine import get_expression_timing_plan

EXPRESSIONS = {"neutral", "happy", "surprised", "concerned", "curious", "determined", "calm"}
ART_MODES = {"cinema_realiste", "manga_animation"}


def get_expression_render_plan(expression: str, art_mode: str = "cinema_realiste") -> dict:
    """Return a validated visual treatment for a supported facial expression."""
    if expression not in EXPRESSIONS:
        raise ValueError("Expression faciale inconnue.")
    if art_mode not in ART_MODES:
        raise ValueError("Mode artistique inconnu.")
    emphasis = {
        "neutral": 0.0, "happy": 0.55, "surprised": 0.9,
        "concerned": 0.65, "curious": 0.6, "determined": 0.7, "calm": 0.25,
    }[expression]
    return {
        "module": "NEXORA CHARACTER EXPRESSION RENDERER",
        "version": "6.3",
        "expression": expression,
        "art_mode": art_mode,
        "emphasis": emphasis,
        "brow_style": "inked" if art_mode == "manga_animation" else "soft",
        "accent_style": (
            "manga_rays" if art_mode == "manga_animation" and expression in {"happy", "surprised"}
            else "manga_focus" if art_mode == "manga_animation" and expression in {"concerned", "determined"}
            else "none"
        ),
    }


def draw_expression_details(draw, x: float, y: float, scale: float,
                            expression: str, art_mode: str = "cinema_realiste",
                            archetype: str = "protagonist",
                            progress: float = 0.5, pacing: str = "normal") -> dict:
    """Draw facial accents whose visual strength evolves through the scene."""
    plan = get_expression_render_plan(expression, art_mode)
    timing = get_expression_timing_plan(expression, progress, pacing)
    if scale <= 0:
        raise ValueError("L'échelle doit être positive.")
    opacity = timing["accent_opacity"]
    if opacity <= 0.01:
        return {**plan, "timing": timing}
    alpha = max(0, min(255, int(210 * opacity)))
    dark = (35, 40, 55, alpha)
    width = max(1, int((2.4 if art_mode == "manga_animation" else 1.5) * scale * max(0.35, timing["expression_strength"]))))
    eye_y = y - (39 if archetype == "robot" else 45) * scale
    if archetype == "robot":
        if expression in {"happy", "surprised"}:
            glow = (255, 220, 120, alpha) if expression == "happy" else (120, 220, 255, alpha)
            draw.ellipse((x - 13*scale, eye_y - 5*scale, x - 3*scale, eye_y + 5*scale),
                         outline=glow, width=width)
            draw.ellipse((x + 3*scale, eye_y - 5*scale, x + 13*scale, eye_y + 5*scale),
                         outline=glow, width=width)
    elif expression in {"concerned", "determined", "curious", "surprised"}:
        if expression == "surprised":
            brow_y = eye_y - 7*scale
            draw.arc((x - 12*scale, brow_y - 4*scale, x - 2*scale, brow_y + 2*scale),
                     190, 350, fill=dark, width=width)
            draw.arc((x + 2*scale, brow_y - 4*scale, x + 12*scale, brow_y + 2*scale),
                     190, 350, fill=dark, width=width)
        else:
            offset = 2*scale if expression == "concerned" else 0
            draw.line((x - 11*scale, eye_y - 6*scale + offset,
                       x - 3*scale, eye_y - 4*scale),
                      fill=dark, width=width)
            draw.line((x + 3*scale, eye_y - 4*scale,
                       x + 11*scale, eye_y - 6*scale + offset),
                      fill=dark, width=width)

    if plan["accent_style"] == "manga_rays":
        ray = (255, 245, 210, alpha)
        draw.line((x - 20*scale, y - 56*scale, x - 25*scale, y - 63*scale),
                  fill=ray, width=width)
        draw.line((x + 20*scale, y - 56*scale, x + 25*scale, y - 63*scale),
                  fill=ray, width=width)
    elif plan["accent_style"] == "manga_focus":
        ray = (245, 225, 175, alpha)
        draw.line((x - 20*scale, y - 42*scale, x - 24*scale, y - 45*scale),
                  fill=ray, width=width)
        draw.line((x + 20*scale, y - 42*scale, x + 24*scale, y - 45*scale),
                  fill=ray, width=width)
    return {**plan, "timing": timing}
