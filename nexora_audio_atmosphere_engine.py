"""V11.2: procedural environmental texture added to the ambient WAV."""
import math
import random
import struct
import wave
from pathlib import Path

PROFILES = {
    "forest": (0.025, 0.94), "city": (0.035, 0.985),
    "rain": (0.045, 0.65), "storm": (0.055, 0.97),
    "action": (0.035, 0.88), "ocean": (0.04, 0.96),
    "desert": (0.025, 0.97), "space": (0.012, 0.99),
    "neutral": (0.0, 0.9),
}


def select_profile(scene, theme):
    text = " ".join(str(scene.get(k, "")) for k in
                    ("title", "story_beat", "visual_prompt", "visual_direction")).lower()
    for name, words in (
        ("storm", ("orage", "tempête", "tempete", "storm", "tonnerre")),
        ("rain", ("pluie", "rain", "averse")),
        ("action", ("combat", "poursuite", "action", "course")),
    ):
        if any(word in text for word in words):
            return name
    return {"nature": "forest", "city": "city", "ocean": "ocean",
            "desert": "desert", "space": "space", "village": "forest"}.get(theme, "neutral")


def create_atmosphere_plan(timeline, themes):
    if not isinstance(timeline, list) or not 1 <= len(timeline) <= 5 or len(themes) != len(timeline):
        raise ValueError("Chronologie d'ambiance invalide.")
    cues = []
    cursor = 0.0
    for i, (scene, theme) in enumerate(zip(timeline, themes), 1):
        a, b = scene.get("start_seconds"), scene.get("end_seconds")
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in (a, b)):
            raise ValueError("Bornes invalides.")
        if abs(a-cursor) > 0.001 or b <= a or b > 25:
            raise ValueError("Chronologie invalide.")
        cues.append({"scene": i, "start": a, "end": b, "profile": select_profile(scene, theme)})
        cursor = b
    return {"module": "NEXORA AUDIO ATMOSPHERE ENGINE", "version": "11.2",
            "duration": cursor, "cues": cues}


def apply_atmosphere(path, plan):
    """Modify the mono 16-bit PCM ambience file before the existing mix."""
    if plan.get("module") != "NEXORA AUDIO ATMOSPHERE ENGINE" or plan.get("version") != "11.2":
        raise ValueError("Plan d'ambiance invalide.")
    path = Path(path)
    with wave.open(str(path), "rb") as src:
        params = src.getparams()
        if params.nchannels != 1 or params.sampwidth != 2 or params.comptype != "NONE":
            raise ValueError("Format WAV non pris en charge.")
        rate = params.framerate
        count = params.nframes
        if not 0 < count <= rate * 25:
            raise ValueError("Durée WAV invalide.")
        data = src.readframes(count)
    cues = plan["cues"]
    cursor = 0.0
    if not 1 <= len(cues) <= 5:
        raise ValueError("Nombre de scènes invalide.")
    for i, c in enumerate(cues, 1):
        a, b = c["start"], c["end"]
        if (c["scene"] != i or c["profile"] not in PROFILES or not math.isfinite(a)
                or not math.isfinite(b) or abs(a-cursor) > 0.001 or b <= a or b > 25):
            raise ValueError("Scène sonore invalide.")
        cursor = b
    if abs(cursor-count/rate) > 0.01:
        raise ValueError("Durée audio incohérente.")
    rng = random.Random(112)
    low = 0.0
    out = bytearray()
    j = 0
    for n, (sample,) in enumerate(struct.iter_unpack("<h", data)):
        t = n / rate
        while j+1 < len(cues) and t >= cues[j]["end"]:
            j += 1
        c = cues[j]
        gain, smoothing = PROFILES[c["profile"]]
        noise = rng.uniform(-1, 1)
        low = smoothing * low + (1-smoothing) * noise
        texture = noise-low if c["profile"] == "rain" else low
        if c["profile"] in ("storm", "ocean", "action"):
            texture *= 0.65 + 0.35 * math.sin(2*math.pi*0.7*t)
        fade = min(1.0, (t-c["start"])/0.15, (c["end"]-t)/0.15)
        value = round(sample + 32767 * gain * texture * max(0.0, fade))
        out.extend(struct.pack("<h", max(-32768, min(32767, value))))
    with wave.open(str(path), "wb") as dst:
        dst.setparams(params)
        dst.writeframes(out)
    return {"status": "completed", "profiles": [c["profile"] for c in cues]}
