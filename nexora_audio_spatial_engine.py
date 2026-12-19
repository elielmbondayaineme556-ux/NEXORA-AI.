"""V11.3: scene-aware stereo placement for procedural sound effects."""
from nexora_sound_effects_engine import validate_sound_effects_plan
from nexora_spatial_audio_engine import build_spatial_audio_filter
from nexora_sound_depth_engine import build_sound_depth_filter


def create_audio_spatial_engine_plan(effects, timeline):
    validate_sound_effects_plan(effects)
    if not isinstance(timeline, list) or not 1 <= len(timeline) <= 5:
        raise ValueError("Chronologie spatiale invalide.")
    spatial_events, depth_events = [], []
    for event in effects["events"]:
        index = event["scene"] - 1
        if not 0 <= index < len(timeline):
            raise ValueError("Scène sonore inconnue.")
        scene = timeline[index]
        text = " ".join(str(scene.get(k, "")) for k in
                        ("title", "visual_prompt", "visual_direction", "story_beat")).lower()
        left = any(w in text for w in ("à gauche", "a gauche", "left"))
        right = any(w in text for w in ("à droite", "a droite", "right"))
        pan = -0.35 if left and not right else 0.35 if right and not left else 0.0
        far = any(w in text for w in ("au loin", "lointain", "distant", "far away"))
        near = any(w in text for w in ("tout près", "tout pres", "proche", "nearby"))
        distance = 0.85 if far and not near else 0.2 if near and not far else 0.55
        a = event["start_seconds"]
        b = a + event["duration_seconds"]
        spatial_events.append({"start": a, "end": b, "pan": pan})
        depth_events.append({"start": a, "end": b, "distance": distance,
                             "gain": round(1 - 0.5 * distance, 3)})
    duration = effects["duration_seconds"]
    spatial = {"module": "NEXORA SPATIAL AUDIO ENGINE", "version": "10.8",
               "duration": duration, "events": spatial_events}
    depth = {"module": "NEXORA SOUND DEPTH ENGINE", "version": "10.9",
             "duration": duration, "events": depth_events}
    build_spatial_audio_filter(spatial)
    build_sound_depth_filter(depth)
    return {"module": "NEXORA AUDIO SPATIAL ENGINE", "version": "11.3",
            "spatial": spatial, "depth": depth}
