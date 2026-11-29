"""NEXORA ENGINE: provider-neutral interface for future video engines.

The current implementation validates and prepares jobs only. It does not render video
and deliberately has no external provider or API credentials configured.
"""


ENGINE_STATUS = {
    "name": "NEXORA ENGINE",
    "provider": None,
    "state": "unconfigured",
    "accepts_render_manifests": True,
    "can_render_video": False,
    "message": (
        "Aucun moteur vidéo externe n'est connecté. "
        "La tâche peut être préparée, mais aucune vidéo ne sera générée."
    )
}


def get_engine_status() -> dict:
    """Return the current engine configuration without exposing credentials."""
    return dict(ENGINE_STATUS)


def prepare_engine_job(render_manifest: dict) -> dict:
    """Validate a render manifest and convert it into a provider-neutral job."""
    if not isinstance(render_manifest, dict):
        raise TypeError("Le manifeste de rendu doit être un objet.")

    if render_manifest.get("project") != "NEXORA AI":
        raise ValueError("Le manifeste ne provient pas de NEXORA AI.")

    timeline = render_manifest.get("timeline")
    if not isinstance(timeline, list) or not timeline:
        raise ValueError("Le manifeste doit contenir une chronologie non vide.")

    if render_manifest.get("render_status") != "not_rendered":
        raise ValueError("Le manifeste doit être en attente de rendu.")

    output = render_manifest.get("output")
    if not isinstance(output, dict) or output.get("format") not in {"mp4", "webm"}:
        raise ValueError("Le format de sortie du manifeste est invalide.")

    jobs = []
    expected_start = 0

    for item in timeline:
        if not isinstance(item, dict):
            raise TypeError("Chaque élément de la chronologie doit être un objet.")

        start = item.get("start_seconds")
        end = item.get("end_seconds")
        if (
            not isinstance(start, (int, float))
            or isinstance(start, bool)
            or not isinstance(end, (int, float))
            or isinstance(end, bool)
            or start != expected_start
            or end <= start
        ):
            raise ValueError("La chronologie contient des temps invalides ou désordonnés.")

        jobs.append({
            "scene": item.get("scene"),
            "start_seconds": start,
            "duration_seconds": end - start,
            "prompt": item.get("visual_prompt", ""),
            "visual_direction": item.get("visual_direction", ""),
            "camera_motion": item.get("camera_motion", ""),
            "subject_motion": item.get("subject_motion", "")
        })
        expected_start = end

    if render_manifest.get("duration_seconds") != expected_start:
        raise ValueError("La durée totale ne correspond pas à la chronologie.")

    return {
        "project": "NEXORA AI",
        "engine": get_engine_status(),
        "job_status": "prepared_waiting_for_provider",
        "output_format": output["format"],
        "duration_seconds": expected_start,
        "scene_count": len(jobs),
        "scenes": jobs,
        "message": (
            "Tâche préparée. Connectez un fournisseur compatible pour lancer "
            "un véritable rendu vidéo."
        )
    }
