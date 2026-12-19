import unittest
from nexora_sound_depth_engine import create_sound_depth_plan, build_sound_depth_filter
from nexora_spatial_audio_engine import create_spatial_audio_plan
from nexora_sound_effects_engine import create_sound_effects_plan


class SoundDepthTests(unittest.TestCase):
    def plan(self):
        timeline = [{"title": "Une étoile", "start_seconds": 0, "end_seconds": 3},
                    {"title": "Une marche", "start_seconds": 3, "end_seconds": 6}]
        return create_sound_depth_plan(create_spatial_audio_plan(create_sound_effects_plan(timeline)))

    def test_deterministic(self):
        self.assertEqual(self.plan(), self.plan())

    def test_distance_gains(self):
        plan = self.plan()
        self.assertGreater(len(plan["events"]), 1)
        for event in plan["events"]:
            self.assertAlmostEqual(event["gain"], 1 - 0.5 * event["distance"])

    def test_filter(self):
        self.assertIn("eval=frame", build_sound_depth_filter(self.plan()))

    def test_empty(self):
        plan = self.plan()
        plan["events"] = []
        self.assertEqual(build_sound_depth_filter(plan), "volume='1':eval=frame")

    def test_invalid_gain(self):
        plan = self.plan()
        plan["events"][0]["gain"] = 2
        with self.assertRaises(ValueError):
            build_sound_depth_filter(plan)

    def test_invalid_distance(self):
        plan = self.plan()
        plan["events"][0]["distance"] = float("nan")
        with self.assertRaises(ValueError):
            build_sound_depth_filter(plan)

    def test_invalid_interval(self):
        plan = self.plan()
        plan["events"][0]["end"] = 30
        with self.assertRaises(ValueError):
            build_sound_depth_filter(plan)
