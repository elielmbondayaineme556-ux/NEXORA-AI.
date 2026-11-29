"""NEXORA MOTION: rule-based motion suggestions for storyboard scenes.

This module plans descriptive camera/subject movement. It does not render animation.
"""

MOTION_PRESETS = [
    {"camera": "travelling_lent", "subject": "mouvement_doux", "description": "La caméra avance lentement pendant que le sujet entre dans le cadre."},
    {"camera": "panoramique", "subject": "regard_vers_horizon", "description": "La caméra balaie doucement le décor pour révéler l'environnement."},
    {"camera": "suivi_lateral", "subject": "deplacement_progressif", "description": "La caméra accompagne le déplacement du sujet de manière fluide."},
    {"camera": "rapprochement_lent", "subject": "geste_central", "description": "La caméra se rapproche progressivement pour souligner l'action principale."},
    {"camera": "plan_fixe", "subject": "mouvement_minimal", "description": "La caméra reste stable et laisse le dernier mouvement conclure la scène."}
]


def create_motion_plan(scenes: list[dict]) -> list[dict]:
    """Attach a simple motion direction to each storyboard scene."""
    motion_plan = []
    for index, scene in enumerate(scenes):
        preset = MOTION_PRESETS[min(index, len(MOTION_PRESETS) - 1)]
        motion_plan.append({
            "scene": scene["scene"],
            "camera_motion": preset["camera"],
            "subject_motion": preset["subject"],
            "description": preset["description"],
            "duration_seconds": scene.get("duration_seconds", 5)
        })
    return motion_plan
