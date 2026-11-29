"""NEXORA SCENE: creates a structured, editable storyboard outline."""

SCENE_TEMPLATES = [
    ("Introduction", "Installer le lieu, l'époque et l'atmosphère."),
    ("Déclencheur", "Présenter le sujet et l'événement qui lance l'histoire."),
    ("Progression", "Faire avancer l'action avec un détail visuel concret."),
    ("Moment fort", "Montrer le changement ou la découverte principale."),
    ("Conclusion", "Terminer sur une image qui donne envie de poursuivre.")
]


def _beats_from_concept(concept: dict) -> list[str]:
    sentences = concept.get("sentences") or []
    if sentences:
        return sentences
    return [concept["original_idea"]]


def create_scene_plan(concept: dict) -> dict:
    """Build a storyboard plan using available text beats."""
    idea = concept["original_idea"]
    count = concept["suggested_scene_count"]
    beats = _beats_from_concept(concept)
    scenes = []

    for index in range(count):
        title, direction = SCENE_TEMPLATES[index]
        beat = beats[min(index, len(beats) - 1)]
        scenes.append({
            "scene": index + 1,
            "title": title,
            "duration_seconds": 5,
            "story_beat": beat,
            "visual_direction": direction,
            "camera_suggestion": [
                "Plan large pour situer la scène.",
                "Plan moyen pour présenter le sujet.",
                "Travelling lent pour accompagner l'action.",
                "Gros plan pour souligner le moment fort.",
                "Plan final stable pour conclure."
            ][index]
        })

    return {
        "title": "Projet vidéo NEXORA",
        "source_idea": idea,
        "total_duration_seconds": count * 5,
        "scene_count": count,
        "scenes": scenes,
        "status": "storyboard_only",
        "note": "Plan de scénario généré par des règles simples. Aucun modèle vidéo n'est encore connecté."
    }
