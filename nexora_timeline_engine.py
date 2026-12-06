"""NEXORA TIMELINE ENGINE V9.3.
Creates a bounded, editable scene order, duration and transition plan.
"""
MAX_SCENES = 5
MAX_SCENE_DURATION_SECONDS = 10.0
MAX_TOTAL_DURATION_SECONDS = 25.0
SUPPORTED_TRANSITIONS = {"cut", "crossfade", "fade", "wipe_left", "wipe_right", "slide_left", "slide_right"}


def apply_timeline_edits(scenes, edits=None):
    if not isinstance(scenes, list):
        raise TypeError("Les scènes doivent être une liste.")
    if not scenes or len(scenes) > MAX_SCENES:
        raise ValueError("La timeline doit contenir entre 1 et 5 scènes.")
    if any(not isinstance(scene, dict) for scene in scenes):
        raise TypeError("Chaque scène doit être un objet.")
    if edits is None:
        edits = []
    if not isinstance(edits, list):
        raise TypeError("Les modifications de timeline doivent être une liste.")
    if len(edits) > MAX_SCENES:
        raise ValueError("Trop de modifications de timeline.")

    by_index = {index: {**dict(scene), "_timeline_order": index} for index, scene in enumerate(scenes)}
    seen = set()
    for edit in edits:
        if not isinstance(edit, dict):
            raise TypeError("Chaque modification de timeline doit être un objet.")
        index = edit.get("index")
        if isinstance(index, bool) or not isinstance(index, int) or index not in by_index:
            raise ValueError("L'index d'une scène est invalide.")
        if index in seen:
            raise ValueError("Une scène ne peut être modifiée qu'une fois.")
        seen.add(index)
        scene = by_index[index]
        order = edit.get("order", index)
        if isinstance(order, bool) or not isinstance(order, int) or not 0 <= order < len(scenes):
            raise ValueError("L'ordre d'une scène est invalide.")
        scene["_timeline_order"] = order
        duration = edit.get("duration_seconds", scene.get("duration_seconds", 5))
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not 1 <= duration <= MAX_SCENE_DURATION_SECONDS:
            raise ValueError("La durée d'une scène doit être comprise entre 1 et 10 secondes.")
        scene["duration_seconds"] = round(float(duration), 2)
        transition = edit.get("transition_to_next", scene.get("transition", "crossfade"))
        if not isinstance(transition, str) or transition not in SUPPORTED_TRANSITIONS:
            raise ValueError("Le type de transition n'est pas pris en charge.")
        scene["transition"] = transition
        scene["transition_to_next"] = transition

    ordered = sorted(by_index.values(), key=lambda scene: scene.get("_timeline_order", 0))
    orders = [scene.get("_timeline_order", 0) for scene in ordered]
    if orders != list(range(len(scenes))):
        raise ValueError("Chaque scène doit occuper une position unique dans la timeline.")
    if sum(scene.get("duration_seconds", 5) for scene in ordered) > MAX_TOTAL_DURATION_SECONDS:
        raise ValueError("La durée totale de la vidéo ne peut pas dépasser 25 secondes.")
    for index, scene in enumerate(ordered, start=1):
        scene["scene"] = index
        scene["transition_to_next"] = scene.get("transition_to_next", scene.get("transition", "crossfade"))
        if index > 1:
            scene["transition"] = ordered[index - 2]["transition_to_next"]
        scene.pop("_timeline_order", None)
    return ordered


def create_timeline_plan(scenes):
    if not isinstance(scenes, list) or not scenes or len(scenes) > MAX_SCENES:
        raise ValueError("La timeline doit contenir entre 1 et 5 scènes.")
    cursor = 0.0
    entries = []
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise TypeError("Chaque scène doit être un objet.")
        duration = scene.get("duration_seconds", 5)
        if isinstance(duration, bolp) or not isinstance(duration, (int, float)) or not 1 <= duration <= MAX_SCENE_DURATION_SECONDS:
            raise ValueError("La durée d'une scène est invalide.")
        start = round(cursor, 2)
        end = round(start + float(duration), 2)
        entries.append({
            "scene": index, "title": str(scene.get("title") or "Scène {}".format(index))[:120],
            "start_seconds": start, "end_seconds": end,
            "duration_seconds": round(float(duration), 2),
            "transition_to_next": scene.get("transition_to_next", scene.get("transition", "crossfade")),
        })
        cursor = end
    if cursor > MAX_TOTAL_DURATION_SECONDS:
        raise ValueError("La durée totale de la timeline dépasse 25 secondes.")
    return {
        "module": "NEXORA TIMELINE ENGINE", "version": "9.3",
        "scene_count": len(entries), "total_duration_seconds": round(cursor, 2),
        "scenes": entries, "status": "timeline_ready",
        "planning_type": "deterministic_editable_timeline",
    }


def validate_timeline_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA TIMELINE ENGINE":
        raise ValueError("Le plan de timeline est invalide.")
    entries = plan.get("scenes")
    if not isinstance(entries, list) or not 1 <= len(entries) <= MAX_SCENES:
        raise ValueError("Le nombre de scènes de la timeline est invalide.")
    cursor = 0.0
    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict) or entry.get("scene") != index:
            raise ValueError("L'ordre de la timeline est invalide.")
        if entry.get("start_seconds") != round(cursor, 2):
            raise ValueError("Les scènes de la timeline doivent être continues.")
        duration = entry.get("duration_seconds")
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not 1 <= duration <= MAX_SCENE_DURATION_SECONDS:
            raise ValueError("La durée de la timeline est invalide.")
        if entry.get("transition_to_next") not in SUPPORTED_TRANSITIONS:
            raise ValueError("Une transition de la timeline est invalide.")
        cursor = round(cursor + float(duration), 2)
        if entry.get("end_seconds") != cursor:
            raise ValueError("La fin d'une scène ne correspond pas à sa durée.")
    if cursor > MAX_TOTAL_DURATION_SECONDS or plan.get("total_duration_seconds") != cursor:
        raise ValueError("La durée totale de la timeline est incohérente.")
    return True
