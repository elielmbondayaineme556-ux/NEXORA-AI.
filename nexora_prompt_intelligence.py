"""NEXORA PROMPT INTELLIGENCE: transparent, rule-based prompt understanding."""

from __future__ import annotations

import re


MAX_PROMPT_LENGTH = 4000

CATEGORIES = {
    "subjects": {
        "explorateur": ("explorateur", "exploratrice", "aventurier", "aventuriere"),
        "personnage": ("personnage", "heros", "heroine", "enfant", "femme", "homme"),
        "robot": ("robot", "androide", "android"),
        "animal": ("animal", "chien", "chat", "oiseau", "lion", "cheval"),
        "vehicule": ("voiture", "vehicule", "vaisseau", "avion", "bateau", "moto"),
    },
    "environments": {
        "space": ("espace", "planete", "galaxie", "etoile", "cosmos", "lune"),
        "city": ("ville", "cite", "immeuble", "rue", "urbain", "gratte-ciel"),
        "nature": ("foret", "arbre", "montagne", "jungle", "prairie", "cascade"),
        "ocean": ("ocean", "mer", "plage", "vague", "sous-marin", "corail"),
        "desert": ("desert", "sable", "dune", "oasis"),
        "village": ("village", "campagne", "maison", "ferme"),
    },
    "moods": {
        "calm": ("calme", "paisible", "serenite", "doucement", "tranquille"),
        "mysterious": ("mysterieux", "mystere", "secret", "enigme", "etrange"),
        "epic": ("epique", "grandiose", "heroique", "spectaculaire"),
        "joyful": ("joyeux", "heureux", "celebration", "rire", "fete"),
        "tense": ("danger", "urgence", "menace", "tension", "angoisse"),
        "dreamlike": ("reve", "onirique", "magique", "feerique", "fantastique"),
    },
    "visual_styles": {
        "cinematic": ("cinematique", "cinema", "film"),
        "realistic": ("realiste", "realisme", "photorealiste"),
        "animation_2d": ("dessin anime", "animation 2d", "illustration"),
        "anime": ("anime japonais", "style anime", "manga"),
        "pixel_art": ("pixel art", "pixels"),
        "watercolor": ("aquarelle", "peinture"),
        "neon": ("neon", "cyberpunk", "futuriste"),
    },
    "lighting": {
        "sunrise": ("lever du soleil", "aube"),
        "sunset": ("coucher du soleil", "crepuscule"),
        "night": ("nuit", "nocturne", "etoile"),
        "bright": ("lumineux", "ensoleille", "clair"),
        "dark": ("sombre", "obscur", "ombre"),
    },
    "camera": {
        "zoom_in": ("zoom avant", "rapprochement", "gros plan"),
        "zoom_out": ("zoom arriere", "eloignement"),
        "pan_left": ("panoramique gauche", "vers la gauche"),
        "pan_right": ("panoramique droite", "vers la droite"),
        "travel_forward": ("travelling avant", "avance vers"),
        "static": ("camera fixe", "plan fixe", "camera stable"),
    },
}

ACTIONS = (
    "decouvre", "explore", "marche", "court", "vole", "nage", "avance",
    "recule", "observe", "construit", "rencontre", "traverse", "s'envole",
    "apparait", "disparait", "danse", "saute", "cherche", "sauve",
)


def _normalize(text: str) -> str:
    text = text.lower().replace("œ", "oe").replace("æ", "ae")
    text = text.translate(str.maketrans({
        "à": "a", "â": "a", "ä": "a", "ç": "c", "é": "e", "è": "e",
        "ê": "e", "ë": "e", "î": "i", "ï": "i", "ô": "o", "ö": "o",
        "ù": "u", "û": "u", "ü": "u", "ÿ": "y"
    }))
    return re.sub(r"\s+", " ", text).strip()


def _matches(text: str, categories: dict) -> list[str]:
    found = []
    for label, keywords in categories.items():
        if any(re.search(r"(?<!\w)" + re.escape(_normalize(word)) + r"(?!\w)", text)
               for word in keywords):
            found.append(label)
    return found


def analyze_prompt(prompt: str) -> dict:
    """Extract transparent descriptive cues; no neural model is used."""
    if not isinstance(prompt, str):
        raise TypeError("La description doit être un texte.")
    cleaned = " ".join(prompt.strip().split())
    if not cleaned:
        raise ValueError("La description ne peut pas être vide.")
    if len(cleaned) > MAX_PROMPT_LENGTH:
        raise ValueError(f"La description dépasse {MAX_PROMPT_LENGTH} caractères.")

    normalized = _normalize(cleaned)
    actions = [word for word in ACTIONS if re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", normalized)]
    return {
        "module": "NEXORA PROMPT INTELLIGENCE",
        "status": "prompt_analyzed",
        "analysis_type": "deterministic_keyword_rules",
        "source_prompt": cleaned,
        "subjects": _matches(normalized, CATEGORIES["subjects"]),
        "environments": _matches(normalized, CATEGORIES["environments"]),
        "actions": actions,
        "moods": _matches(normalized, CATEGORIES["moods"]),
        "visual_styles": _matches(normalized, CATEGORIES["visual_styles"]),
        "lighting": _matches(normalized, CATEGORIES["lighting"]),
        "camera": _matches(normalized, CATEGORIES["camera"]),
        "language_hint": "fr" if re.search(r"\b(le|la|les|une|un|des|dans|avec|sur)\b", normalized) else "und",
        "note": "Analyse lexicale explicable : les catégories sont détectées par mots-clés, sans modèle entraîné."
    }


def enrich_scenes(scenes: list, prompt_analysis: dict) -> list[dict]:
    """Add concise prompt cues to scenes while preserving their original fields."""
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Il faut au moins une scène à enrichir.")
    if not isinstance(prompt_analysis, dict) or prompt_analysis.get("module") != "NEXORA PROMPT INTELLIGENCE":
        raise ValueError("L'analyse de prompt est invalide.")

    enriched = []
    for scene in scenes:
        if not isinstance(scene, dict):
            raise TypeError("Chaque scène doit être un objet.")
        item = dict(scene)
        local_text = " ".join(str(item.get(key, "")) for key in ("title", "story_beat", "visual_direction"))
        try:
            local = analyze_prompt(local_text) if local_text.strip() else {}
        except ValueError:
            local = {}

        cues = {}
        for field in ("subjects", "environments", "actions", "moods", "visual_styles", "lighting", "camera"):
            cues[field] = local.get(field) or prompt_analysis.get(field, [])

        item["prompt_intelligence"] = cues
        details = []
        if cues["environments"]:
            details.append("Environnement : " + ", ".join(cues["environments"]))
        if cues["moods"]:
            details.append("Ambiance : " + ", ".join(cues["moods"]))
        if cues["visual_styles"]:
            details.append("Style visuel : " + ", ".join(cues["visual_styles"]))
        if cues["lighting"]:
            details.append("Lumière : " + ", ".join(cues["lighting"]))
        if details:
            existing = str(item.get("visual_direction") or "").strip()
            item["visual_direction"] = (existing + " " + " ; ".join(details)).strip()
        if cues["camera"] and not item.get("camera_motion"):
            item["camera_motion"] = cues["camera"][0]
        enriched.append(item)
    return enriched
