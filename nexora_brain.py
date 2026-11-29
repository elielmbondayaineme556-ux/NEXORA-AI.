"""NEXORA BRAIN: basic idea analysis for prototype V0.1.

This is a rule-based starting point, not a trained AI model.
"""

def analyze_idea(idea: str) -> dict:
    cleaned = " ".join(idea.strip().split())
    word_count = len(cleaned.split())
    scene_count = max(1, min(5, (word_count + 11) // 12))
    return {
        "original_idea": cleaned,
        "word_count": word_count,
        "suggested_scene_count": scene_count
    }
