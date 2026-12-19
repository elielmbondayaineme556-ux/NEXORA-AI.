import unittest
from nexora_cinematic_audio_engine import validate_cinematic_audio_engine_plan


class CinematicAudioEngineTests(unittest.TestCase):
    def plan(self):
        return {"module": "NEXORA CINEMATIC AUDIO ENGINE", "version": "11.0",
                "art_mode": "cinema_realiste", "duration_seconds": 2,
                "cues": [{"scene": 1, "start_seconds": 0, "end_seconds": 2,
                          "fade_seconds": 0.25, "effects_count": 2, "narration_count": 1}]}

    def test_valid(self):
        self.assertTrue(validate_cinematic_audio_engine_plan(self.plan()))

    def test_invalid_duration(self):
        p = self.plan()
        p["duration_seconds"] = float("nan")
        with self.assertRaises(ValueError):
            validate_cinematic_audio_engine_plan(p)

    def test_invalid_fade(self):
        p = self.plan()
        p["cues"][0]["fade_seconds"] = 1
        with self.assertRaises(ValueError):
            validate_cinematic_audio_engine_plan(p)

    def test_invalid_order(self):
        p = self.plan()
        p["cues"][0]["scene"] = 2
        with self.assertRaises(ValueError):
            validate_cinematic_audio_engine_plan(p)

    def test_invalid_count(self):
        p = self.plan()
        p["cues"][0]["effects_count"] = -1
        with self.assertRaises(ValueError):
            validate_cinematic_audio_engine_plan(p)
