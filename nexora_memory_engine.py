"""NEXORA MEMORY ENGINE: deterministic continuity ledger for story scenes."""

from __future__ import annotations

_OBJECT_KEYWORDS = {
    "carte": ("carte",), "livre": ("livre", "carnet"),
    "cristal": ("cristal",), "clé": ("clé", "clef"),
    "sac": ("sac à dos", "sac"), "véhicule": ("véhicule", "voiture"),
    "bateau": ("bateau",), "fleur": ("fleur",), "lampe": ("lampe",),
}


def _unique_strings(values, field):
    if not isinstance(values, list):
        raise TypeError(f"Le champ {field} doit être une liste.")
    result = []
    for value in values:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Le champ {field} contient une valeur invalide.")
        normalized = value.strip().lower()
        if normalized not in result:
            result.append(normalized)
    return result


def create_story_memory(prompt: str, prompt_analysis: dict | None = None) -> dict:
    """Create a compact, JSON-safe world bible from explicit prompt cues."""
    if not isinstance(prompt, str):
        raise TypeError("Le prompt doit être un texte.")
    cleaned = " ".join(prompt.strip().split())
    if not cleaned:
        raise ValueError("Le prompt ne peut pas être vide.")
    if len(cleaned) > 4000:
        raise ValueError("Le prompt dépasse 4000 caractères.")
    if prompt_analysis is not None and not isinstance(prompt_analysis, dict):
        raise TypeError("L'analyse du prompt doit être un objet.")

    analysis = prompt_analysis or {}
    subjects = _unique_strings(analysis.get("subjects", []), "subjects")
    environments = _unique_strings(analysis.get("environments", []), "environments")
    moods = _unique_strings(analysis.get("moods", []), "moods")
    lower_prompt = cleaned.lower()
    objects = [
        label for label, terms in _OBJECT_KEYWORDS.items()
        if any(term in lower_prompt for term in terms)
    ]
    return {
        "module": "NEXORA MEMORY ENGINE",
        "version": "2.2",
        "status": "memory_ready",
        "world_bible": {
            "main_subjects": subjects,
            "primary_environment": environments[0] if environments else None,
            "known_environments": environments,
            "persistent_objects": objects,
            "base_moods": moods,
        },
        "continuity_rules": [
            "Conserver le même sujet principal dans toutes les scènes.",
            "Ne pas déplacer les objets connus sans indication narrative.",
            "Conserver les repères du décor sauf changement explicite.",
            "Ne pas inventer de détails absents du prompt."
        ],
        "memory_policy": "explicit_prompt_cues_only",
        "note": "Mémoire narrative déterministe ; elle organise les indices fournis sans apprendre ni inventer de faits."
    }


def apply_story_memory(scenes: list[dict], memory: dict) -> list[dict]:
    """Return copied scenes annotated with the same continuity ledger."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Une liste de scènes est nécessaire.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène doit être un objet.")
    if not isinstance(memory, dict) or memory.get("module") != "NEXORA MEMORY ENGINE":
        raise ValueError("La mémoire NEXORA est invalide.")

    world = memory.get("world_bible")
    if not isinstance(world, dict):
        raise ValueError("Le registre du monde est invalide.")
    annotated = []
    for scene in scenes:
        item = dict(scene)
        item["continuity_memory"] = {
            "main_subjects": list(world["main_subjects"]),
            "environment": world["primary_environment"],
            "persistent_objects": list(world["persistent_objects"]),
            "rule": "same_world_state_across_scenes",
        }
        annotated.append(item)
    return annotated
