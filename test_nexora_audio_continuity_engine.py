import unittest
from nexora_audio_continuity_engine import build_continuity_expression


class ContinuityTests(unittest.TestCase):
    def plan(self):
        return {"module": "NEXORA AUDIO CONTINUITY ENGINE", "version": "11.6",
                "duration": 4, "boundaries": [
                    {"time": 2, "width": 0.2, "ambience_gain": 0.8, "music_gain": 1}]}

    def test_changed_ambience(self):
        self.assertIn("abs(t-", build_continuity_expression(self.plan(), "ambience"))

    def test_unchanged_music(self):
        self.assertEqual(build_continuity_expression(self.plan(), "music"), "1")

    def test_single_scene(self):
        p = self.plan()
        p["boundaries"] = []
        self.assertEqual(build_continuity_expression(p, "music"), "1")

    def test_invalid_boundary(self):
        p = self.plan()
        p["boundaries"][0]["width"] = float("nan")
        with self.assertRaises(ValueError):
            build_continuity_expression(p, "ambience")

    def test_invalid_track(self):
        with self.assertRaises(ValueError):
            build_continuity_expression(self.plan(), "voice")


if __name__ == "__main__":
    unittest.main()
