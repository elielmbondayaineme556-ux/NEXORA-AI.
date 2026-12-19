import unittest
from nexora_audio_spatial_engine import create_audio_spatial_engine_plan
from nexora_spatial_audio_engine import build_spatial_audio_filter
from nexora_sound_depth_engine import build_sound_depth_filter
from nexora_sound_effects_engine import create_sound_effects_plan


class SpatialTests(unittest.TestCase):
    def test_direction_and_distance(self):
        timeline = [{"start_seconds": 0, "end_seconds": 2,
                     "title": "Combat à gauche, au loin"}]
        effects = create_sound_effects_plan(timeline)
        plan = create_audio_spatial_engine_plan(effects, timeline)
        self.assertTrue(plan["spatial"]["events"])
        self.assertEqual(plan["spatial"]["events"][0]["pan"], -0.35)
        self.assertEqual(plan["depth"]["events"][0]["distance"], 0.85)
        self.assertIn("stereo", build_spatial_audio_filter(plan["spatial"]))
        self.assertIn("volume", build_sound_depth_filter(plan["depth"]))

    def test_ambiguous_direction(self):
        timeline = [{"start_seconds": 0, "end_seconds": 2,
                     "title": "Combat à gauche et à droite"}]
        plan = create_audio_spatial_engine_plan(create_sound_effects_plan(timeline), timeline)
        self.assertEqual(plan["spatial"]["events"][0]["pan"], 0)

    def test_missing_scene(self):
        timeline = [{"start_seconds": 0, "end_seconds": 2, "title": "Combat"}]
        effects = create_sound_effects_plan(timeline)
        effects["events"][0]["scene"] = 2
        with self.assertRaises(ValueError):
            create_audio_spatial_engine_plan(effects, timeline)


if __name__ == "__main__":
    unittest.main()
