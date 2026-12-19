"""V13.1: eased transitions from a fixed outgoing scene frame."""
import math
from nexora_transition_engine import apply_transition

def transition_progress(frame_index, duration):
    if duration <= 0 or frame_index < 0:
        raise ValueError("Durée de transition invalide.")
    t = min(1.0, (frame_index + 1) / duration)
    return t * t * (3.0 - 2.0 * t)

def apply_camera_transition(outgoing, incoming, kind, frame_index, duration):
    return apply_transition(outgoing, incoming, kind, transition_progress(frame_index, duration))
