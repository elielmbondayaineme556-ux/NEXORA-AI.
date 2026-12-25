"""Tests de la transition audio V11.1 (sans FFmpeg)."""
import unittest
from nexora_audio_transition_engine import build_audio_transition_expression


class AudioTransitionTests(unittest.TestCase):
    def plan(self):
        return {"module": "NEXORA AUDIO TRANSITION ENGINE", "version": "11.1",
                "duration": 4, "cues": [
                    {"scene": 1, "start": 0, "end": 2, "fade": 0.25},
                    {"scene": 2, "start": 2, "end": 4, "fade": 0.25}]}

    def test_internal_boundary(self):
        expression = build_audio_transition_expression(self.plan())
        self.assertIn("1.750000", expression)
        self.assertIn("2.250000", expression)

    def test_single_scene_has_no_internal_fade(self):
        p = self.plan()
        p["cues"] = [{"scene": 1, "start": 0, "end": 4, "fade": 0.25}]
        self.assertEqual(build_audio_transition_expression(p), "1")

    def test_reject_gap(self):
        p = self.plan()
        p["cues"][1]["start"] = 2.5
        with self.assertRaises(ValueError):
            build_audio_transition_expression(p)

    def test_reject_nonfinite(self):
        p = self.plan()
        p["cues"][0]["fade"] = float("nan")
        with self.assertRaises(ValueError):
            build_audio_transition_expression(p)


if __name__ == "__main__":
    unittest.main()
