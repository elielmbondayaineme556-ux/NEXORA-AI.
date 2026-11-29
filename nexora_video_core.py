"""NEXORA VIDEO CORE: evaluates generation routes without starting paid jobs.

This module is a planning layer only. It never calls an external service, downloads
model weights, or spends credits.
"""


VIDEO_ROUTES = [
    {
        "id": "wan22_cloud",
        "name": "Wan 2.2 hébergé sur GPU distant",
        "kind": "open_weights",
        "license": "Apache-2.0 (voir les fichiers officiels du modèle)",
        "local_phone_supported": False,
        "requires_remote_gpu": True,
        "cost_profile": "GPU distant potentiellement payant",
        "status": "research_candidate",
        "note": (
            "Candidat pour une future infrastructure distante. "
            "Les poids sont disponibles, mais le calcul demande un GPU adapté."
        ),
        "source": "https://github.com/Wan-Video/Wan2.2"
    },
    {
        "id": "hosted_video_api",
        "name": "API vidéo hébergée",
        "kind": "managed_api",
        "license": "Conditions du fournisseur à vérifier",
        "local_phone_supported": True,
        "requires_remote_gpu": False,
        "cost_profile": "Paiement généralement lié à la durée ou aux crédits",
        "status": "research_candidate",
        "note": (
            "Le fournisseur effectue le calcul à distance. "
            "Le coût et les conditions doivent être vérifiés avant toute activation."
        ),
        "source": "https://docs.dev.runwayml.com/guides/pricing/"
    },
    {
        "id": "local_generation",
        "name": "Génération directement sur le téléphone",
        "kind": "on_device",
        "license": "Dépend du modèle",
        "local_phone_supported": False,
        "requires_remote_gpu": False,
        "cost_profile": "Pas de facture API, mais matériel insuffisant ici",
        "status": "not_suitable",
        "note": (
            "Non retenu pour le téléphone actuel : 2 Go de RAM ne suffisent pas "
            "pour exécuter les grands modèles vidéo étudiés."
        ),
        "source": None
    }
]


def list_video_routes() -> list[dict]:
    """Return a copy of the route catalog for display."""
    return [dict(route) for route in VIDEO_ROUTES]


def evaluate_video_route(device_ram_gb: float = 2, budget_usd: float = 0) -> dict:
    """Recommend a safe next step without triggering a generation or payment."""
    if (
        not isinstance(device_ram_gb, (int, float))
        or isinstance(device_ram_gb, bool)
        or device_ram_gb <= 0
    ):
        raise ValueError("La mémoire RAM doit être un nombre positif.")
    if (
        not isinstance(budget_usd, (int, float))
        or isinstance(budget_usd, bool)
        or budget_usd < 0
    ):
        raise ValueError("Le budget doit être un nombre positif ou nul.")

    if budget_usd == 0:
        recommendation = "prototype_only"
        explanation = (
            "Conserver le prototype sans génération payante. "
            "Étudier des démonstrations publiques uniquement pour des essais non sensibles, "
            "sans les considérer comme une infrastructure garantie."
        )
    else:
        recommendation = "hosted_or_cloud_gpu_review"
        explanation = (
            "Comparer le coût total, les limites, les conditions d'âge, "
            "la confidentialité et les licences avant toute activation."
        )

    return {
        "device_ram_gb": float(device_ram_gb),
        "budget_usd": float(budget_usd),
        "local_video_generation_feasible": False,
        "recommended_route": recommendation,
        "explanation": explanation,
        "generation_started": False,
        "routes": list_video_routes()
    }
