"""NEXORA BRAIN: deterministic text analysis for prototype V0.1.

This module is intentionally rule-based. It does not call a trained model.
"""
import re

MAX_IDEA_LENGTH = 4000
MIN_IDEA_LENGTH = 8


def _split_sentences(text: str) -> list[str]:
    """Split a short idea into readable sentence-like units."""
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [part.strip(" -\t") for part in parts if part.strip(" -\t")]


def analyze_idea(idea: str) -> dict:
    """Normalize and inspect an idea, returning a compact story brief."""
    if not isinstance(idea, str):
        raise TypeError("L'idée doit être un texte.")

    cleaned = " ".join(idea.strip().split())
    if len(cleaned) < MIN_IDEA_LENGTH:
        raise ValueError(f"Décris ton idée en au moins {MIN_IDEA_LENGTH} caractères.")
    if len(cleaned) > MAX_IDEA_LENGTH:
        raise ValueError(f"L'idée est trop longue (maximum {MAX_IDEA_LENGTH} caractères).")

    sentences = _split_sentences(cleaned)
    words = re.findall(r"\b[\w'-]+\b", cleaned, flags=re.UNICODE)
    # One scene for a short idea, then roughly one scene per two story beats.
    suggested_scene_count = max(1, min(5, len(sentences), (len(words) + 11) // 12))

    return {
        "original_idea": cleaned,
        "sentences": sentences,
        "word_count": len(words),
        "character_count": len(cleaned),
        "suggested_scene_count": suggested_scene_count,
        "language": "fr" if re.search(r"[àâçéèêëîïôùûüÿœ]", cleaned.lower()) else "und"
    }
