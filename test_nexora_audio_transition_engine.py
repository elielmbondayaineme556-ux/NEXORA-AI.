import unittest
from nexora_audio_transition_engine import build_audio_transition_expression


class AudioTransitionTests(unittest.TestCase):
    def plan(self):
        return {"module": "NEXORA AUDIO TRANSITION ENGINE", "version": "11.1",
                "duration": 4, "cues": [
                    {"scene": 1, "start": 0, "end": 2, "fade": 0.25},
                    {"scene": 2, "start": 2, "end": 4, "fade": 0.25}]}

    def test_two_scenes(self):
        expr = build_audio_transition_expression(self.plan())
        self.assertIn("between(t,", expr)
        self.assertIn("0.65", expr)

    def test_single_scene(self):
        p = self.plan()
        p["cues"] = [{"scene": 1, "start": 0, "end": 4, "fade": 0.25}]
        self.assertEqual(build_audio_transition_expression(p), "1")

    def test_invalid_fade(self):
        p = self.plan()
        p["cues"][0]["fade"] = 1
        with self.assertRaises(ValueError):
            build_audio_transition_expression(p)

    def test_gap(self):
        p = self.plan()
        p["cues"][1]["start"] = 2.1
        with self.assertRaises(ValueError):
            build_audio_transition_expression(p)

    def test_nonfinite(self):
        p = self.plan()
        p["cues"][0]["fade"] = float("nan")
        with self.assertRaises(ValueError):
            build_audio_transition_expression(p)
