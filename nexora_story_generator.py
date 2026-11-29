"""NEXORA STORY GENERATOR: deterministic narrative structure for storyboards."""

from __future__ import annotations

MAX_PROMPT_LENGTH = 4000

_ARCS = {
    1: [
        ("opening", "Scène unique", "Présenter l’idée principale dans une image complète."),
    ],
    2: [
        ("opening", "Mise en place", "Présenter le sujet et le point de départ."),
        ("resolution", "Aboutissement", "Montrer le résultat ou une image de conclusion."),
    ],
    3: [
        ("opening", "Introduction", "Présenter le sujet et installer le décor."),
        ("development", "Développement", "Faire progresser l'action et préparer le moment important."),
        ("resolution", "Conclusion", "Terminer l'action et offrir une conclusion visuelle."),
    ],
    4: [
        ("opening", "Introduction", "Présenter le sujet et installer le décor."),
        ("trigger", "Événement déclencheur", "Faire apparaître l'événement qui lance l'histoire."),
        ("climax", "Moment fort", "Mettre en valeur la découverte ou l'action principale."),
        ("resolution", "Conclusion", "Montrer les conséquences et conclure l'histoire."),
    ],
    5: [
        ("opening", "Introduction", "Présenter le sujet, le lieu et l'atmosphère."),
        ("trigger", "Déclencheur", "Introduire l'événement qui lance l'aventure."),
        ("development", "Progression", "Faire avancer l'action et approfondir la situation."),
        ("climax", "Moment fort", "Mettre en scène la découverte ou l'action principale."),
        ("resolution", "Conclusion", "Terminer sur une image cohérente avec l'histoire."),
    ],
}


def generate_story(prompt: str, prompt_analysis: dict | None = None,
                   scene_count: int = 3) -> dict:
    """Build a coherent story outline without inventing specific characters."""
    if not isinstance(prompt, str):
        raise TypeError("La description doit être un texte.")
    cleaned = " ".join(prompt.strip().split())
    if not cleaned:
        raise ValueError("La description ne peut pas être vide.")
    if len(cleaned) > MAX_PROMPT_LENGTH:
        raise ValueError(f"La description dépasse {MAX_PROMPT_LENGTH} caractères.")
    if isinstance(scene_count, bool) or not isinstance(scene_count, int):
        raise TypeError("Le nombre de scènes doit être un entier.")
    if scene_count not in _ARCS:
        raise ValueError("Le générateur accepte de 1 à 5 scènes.")
    if prompt_analysis is not None and not isinstance(prompt_analysis, dict):
        raise TypeError("L'analyse du prompt doit être un objet.")

    analysis = prompt_analysis or {}
    subjects = analysis.get("subjects") or []
    environments = analysis.get("environments") or []
    actions = analysis.get("actions") or []
    moods = analysis.get("moods") or []
    subject = subjects[0].replace("_", " ") if subjects else "sujet principal"
    environment = environments[0].replace("_", " ") if environments else "lieu décrit dans le prompt"
    action = actions[0] if actions else "avance dans son histoire"
    mood = moods[0] if moods else "cohérente avec la description"

    scenes = []
    for index, (role, title, beat) in enumerate(_ARCS[scene_count]):
        if role == "opening":
            direction = f"Introduire {subject} dans {environment}."
            continuity = "Établir le sujet principal et conserver son identité visuelle."
        elif role == "trigger":
            direction = f"Montrer le début de l'action : {action}."
            continuity = "Reprendre le même sujet et le même environnement."
        elif role == "development":
            direction = f"Faire progresser {subject} dans {environment}."
            continuity = "Conserver le sujet, les couleurs et les repères visuels des scènes précédentes."
        elif role == "climax":
            direction = f"Mettre en valeur l'action principale de {subject} dans {environment}."
            continuity = "Garder le même sujet tout en renforçant l'intensité narrative."
        else:
            direction = f"Conclure le parcours de {subject} dans {environment}."
            continuity = "Préserver les éléments établis et apporter une fin visuelle lisible."

        scenes.append({
            "scene": index + 1,
            "role": role,
            "title": title,
            "story_beat": beat,
            "visual_direction": direction,
            "mood": mood,
            "continuity_note": continuity,
            "duration_seconds": 5,
        })

    return {
        "module": "NEXORA STORY GENERATOR",
        "version": "2.1",
        "status": "story_outline_ready",
        "story_title": "Histoire NEXORA",
        "synopsis": f"{cleaned} Le récit suit {subject} dans {environment}, avec une progression en {scene_count} scènes.",
        "narrative_arc": [scene["role"] for scene in scenes],
        "character_continuity": {
            "main_subject": subject,
            "identity_policy": "same_subject_across_all_scenes",
            "note": "Aucun nom ni détail personnel n'est inventé."
        },
        "scenes": scenes,
        "generation_method": "deterministic_narrative_templates",
        "note": "Structure narrative déterministe fondée sur le prompt ; aucun modèle génératif entraîné n'est utilisé."
    }
