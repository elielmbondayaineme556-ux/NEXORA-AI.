"""NEXORA SCENE: creates a simple scene outline."""

SCENE_TEMPLATES = [
    ("Introduction", "Présenter le lieu, l'époque et l'ambiance."),
    ("Découverte", "Présenter le personnage ou l'élément principal."),
    ("Développement", "Faire progresser l'action."),
    ("Moment fort", "Mettre en scène l'événement le plus important."),
    ("Conclusion", "Terminer avec une image ou une idée mémorable.")
]

def create_scene_plan(concept: dict) -> dict:
    idea = concept["original_idea"]
    count = concept["suggested_scene_count"]
    scenes = []

    for index in range(count):
        title, direction = SCENE_TEMPLATES[index]
        scenes.append({
            "scene": index + 1,
            "title": title,
            "visual_direction": direction,
            "idea_reference": idea,
            "duration_seconds": 5
        })

    return {
        "title": "Projet vidéo NEXORA",
        "total_duration_seconds": count * 5,
        "scenes": scenes,
        "note": "Prototype de scénario : la génération et le rendu vidéo ne sont pas encore intégrés."
    }
