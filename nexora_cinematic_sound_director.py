"""V11.5: align procedural action cues with visual accent peaks."""
from nexora_sound_effects_engine import validate_sound_effects_plan
from nexora_cinematic_action_engine import create_cinematic_action_plan


def direct_cinematic_sound(effects, timeline):
    """Return a new effects plan; leave the source plan unchanged."""
    validate_sound_effects_plan(effects)
    if not isinstance(timeline, list) or not 1 <= len(timeline) <= 5:
        raise ValueError("Chronologie sonore invalide.")
    scenes = []
    for i, scene in enumerate(timeline, 1):
        if not isinstance(scene, dict):
            raise ValueError("Scène invalide.")
        a, b = scene.get("start_seconds"), scene.get("end_seconds")
        if type(a) not in (int, float) or type(b) not in (int, float) or not 0 <= a < b <= effects["duration_seconds"] + 0.001:
            raise ValueError("Intervalle de scène invalide.")
        action = create_cinematic_action_plan(scene, 0.25, effects["art_mode"])
        scenes.append((a, b, action["enabled"]))
    events, accents = [], []
    for event in effects["events"]:
        index = event.get("scene")
        if type(index) is not int or not 1 <= index <= len(scenes):
            raise ValueError("Scène sonore inconnue.")
        a, b, enabled = scenes[index - 1]
        updated = dict(event)
        if enabled and event["cue"] == "action":
            length = min(event["duration_seconds"], b - a)
            # The visual action engine has an energy peak at progress 0.25.
            peak = a + (b - a) * 0.25
            start = max(a, min(b - length, peak - length / 2))
            updated["start_seconds"] = start
            updated["duration_seconds"] = length
            accents.append({"scene": index, "visual_peak_seconds": round(peak, 4),
                            "sound_center_seconds": round(start + length / 2, 4)})
        events.append(updated)
    result = {**effects, "events": events}
    validate_sound_effects_plan(result)
    return result, {"module": "NEXORA CINEMATIC SOUND DIRECTOR", "version": "11.5",
                    "aligned_accents": accents}
