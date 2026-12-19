"""V10.7: smooth additional music attenuation around scheduled narration."""
from nexora_audio_master_engine import validate_audio_master_plan


def create_dialogue_music_balance_plan(master):
    validate_audio_master_plan(master)
    duration = master["duration_seconds"]
    intervals = [dict(x) for x in master["narration_intervals"]]
    return {"module": "NEXORA DIALOGUE & MUSIC BALANCE ENGINE",
            "version": "10.7", "duration_seconds": duration,
            "speech_gain": 0.8, "attack_seconds": 0.12, "release_seconds": 0.25,
            "intervals": intervals, "status": "ready"}


def validate_dialogue_music_balance_plan(plan):
    if not isinstance(plan, dict) or plan.get("module") != "NEXORA DIALOGUE & MUSIC BALANCE ENGINE" or plan.get("version") != "10.7" or plan.get("status") != "ready":
        raise ValueError("Plan d'équilibre invalide.")
    import math
    d = plan.get("duration_seconds")
    if isinstance(d, bool) or not isinstance(d, (float, int)) or not math.isfinite(d) or not 0 < d <= 25:
        raise ValueError("Durée invalide.")
    if (plan.get("speech_gain"), plan.get("attack_seconds"), plan.get("release_seconds")) != (0.8, 0.12, 0.25):
        raise ValueError("Paramètres invalides.")
    intervals = plan.get("intervals")
    if not isinstance(intervals, list) or len(intervals) > 5:
        raise ValueError("Intervalles invalides.")
    end = 0
    for item in intervals:
        if not isinstance(item, dict):
            raise ValueError("Intervalle invalide.")
        a, b = item.get("start_seconds"), item.get("end_seconds")
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in (a,b)) or not 0 <= a < b <= d + 0.001 or a < end - 0.001:
            raise ValueError("Intervalle hors limites.")
        end = b
    return True


def build_dialogue_music_balance_expression(plan):
    validate_dialogue_music_balance_plan(plan)
    expr = "1"
    for item in plan["intervals"]:
        a, b = item["start_seconds"], item["end_seconds"]
        # Continuous linear ramps, with minimum for overlapping envelopes.
        envelope = (f"if(lt(t,{a:.3f}),max(0.8,1-0.2*max(0,(t-{a:.3f}+0.12)/0.12)),"
                    f"if(lte(t,{b:.3f}),0.8,min(1,0.8+0.2*(t-{b:.3f})/0.25)))")
        expr = f"min({expr},{envelope})"
    return expr
