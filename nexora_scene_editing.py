"""Safe, bounded edits for scenes prepared by NEXORA's storyboard."""

MAX_SCENE_EDITS = 12
MAX_TITLE_LENGTH = 120
MAX_DIRECTION_LENGTH = 1000


def apply_scene_edits(scenes, edits):
    """Apply user-edited titles and visual directions without changing scene structure."""
    if not isinstance(scenes, list):
        raise TypeError("Les scènes doivent être une liste.")
    if edits is None:
        return scenes
    if not isinstance(edits, list):
        raise TypeError("Les modifications de scènes doivent être une liste.")
    if len(edits) > MAX_SCENE_EDITS:
        raise ValueError("Trop de modifications de scènes.")

    updated = [dict(scene) if isinstance(scene, dict) else scene for scene in scenes]
    seen = set()
    for edit in edits:
        if not isinstance(edit, dict):
            raise TypeError("Chaque modification doit être un objet.")
        index = edit.get("index")
        if isinstance(index, bool) or not isinstance(index, int):
            raise ValueError("L'index d'une scène doit être un entier.")
        if index < 0 or index >= len(updated):
            raise ValueError("Une scène indiquée n'existe pas.")
        if index in seen:
            raise ValueError("Une scène ne peut être modifiée qu'une fois.")
        seen.add(index)
        scene = updated[index]
        if not isinstance(scene, dict):
            raise ValueError("La scène sélectionnée est invalide.")

        title = edit.get("title")
        if title is not None:
            if not isinstance(title, str):
                raise TypeError("Le titre doit être du texte.")
            title = title.strip()
            if not title or len(title) > MAX_TITLE_LENGTH:
                raise ValueError("Le titre doit contenir entre 1 et 120 caractères.")
            scene["title"] = title

        direction = edit.get("visual_direction")
        if direction is not None:
            if not isinstance(direction, str):
                raise TypeError("La direction visuelle doit être du texte.")
            direction = direction.strip()
            if not direction or len(direction) > MAX_DIRECTION_LENGTH:
                raise ValueError("La direction visuelle doit contenir entre 1 et 1000 caractères.")
            scene["visual_direction"] = direction

    return updated
