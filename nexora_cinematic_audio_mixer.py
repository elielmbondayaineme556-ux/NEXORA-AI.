"""V11.8: conservative static bus trims layered over the existing audio mix."""
import math


def create_cinematic_mixer_plan(master):
    from nexora_audio_master_engine import validate_audio_master_plan
    validate_audio_master_plan(master)
    has_voice = bool(master["narration_intervals"])
    return {"module": "NEXORA CINEMATIC AUDIO MIXER", "version": "11.8",
            "bus_gains": {"ambience": 0.90, "music": 0.85 if has_voice else 1.0,
                          "effects": 0.90, "voice": 1.0},
            "has_narration": has_voice}


def validate_cinematic_mixer_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA CINEMATIC AUDIO MIXER" or plan.get("version") != "11.8":
        raise ValueError("Plan de mixage invalide.")
    gains = plan.get("bus_gains")
    if not isinstance(gains, dict) or type(plan.get("has_narration")) is not bool:
        raise ValueError("Bus audio invalides.")
    for bus in ("ambience", "music", "effects", "voice"):
        value = gains.get(bus)
        if type(value) not in (int, float) or not math.isfinite(value) or not 0.5 <= value <= 1:
            raise ValueError("Gain hors limites.")
    return True


def mixer_gain_expression(plan, bus):
    validate_cinematic_mixer_plan(plan)
    if bus not in plan["bus_gains"]:
        raise ValueError("Bus inconnu.")
    return f"{plan['bus_gains'][bus]:.3f}"
