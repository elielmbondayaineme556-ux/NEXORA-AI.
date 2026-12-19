import unittest
from nexora_sound_effects_engine import create_sound_effects_plan
from nexora_spatial_audio_engine import create_spatial_audio_plan, build_spatial_audio_filter


class SpatialAudioTests(unittest.TestCase):
    def plan(self):
        timeline = [
            {"title": "Une étoile", "start_seconds": 0, "end_seconds": 3},
            {"title": "Une marche", "start_seconds": 3, "end_seconds": 6},
        ]
        return create_spatial_audio_plan(create_sound_effects_plan(timeline))

    def test_positions(self):
        plan = self.plan()
        self.assertEqual(plan["version"], "10.8")
        self.assertTrue(any(e["pan"] < 0 for e in plan["events"]))
        self.assertTrue(any(e["pan"] > 0 for e in plan["events"]))

    def test_filter(self):
        result = build_spatial_audio_filter(self.plan())
        self.assertIn("stereo", result)
        self.assertIn("aeval", result)
        self.assertIn("between(t,", result)

    def test_determinism(self):
        self.assertEqual(self.plan(), self.plan())

    def test_invalid_pan(self):
        plan = self.plan()
        plan["events"][0]["pan"] = 2
        with self.assertRaises(ValueError):
            build_spatial_audio_filter(plan)

    def test_invalid_duration(self):
        plan = self.plan()
        plan["duration"] = float("nan")
        with self.assertRaises(ValueError):
            build_spatial_audio_filter(plan)

    def test_no_events(self):
        plan = self.plan()
        plan["events"] = []
        self.assertIn("aeval", build_spatial_audio_filter(plan))
