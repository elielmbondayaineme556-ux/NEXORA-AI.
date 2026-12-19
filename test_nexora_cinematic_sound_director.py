import unittest
from nexora_sound_effects_engine import create_sound_effects_plan, validate_sound_effects_plan
from nexora_cinematic_sound_director import direct_cinematic_sound


class CinematicSoundDirectorTests(unittest.TestCase):
    def test_align_action(self):
        timeline = [{"title": "Combat", "start_seconds": 0, "end_seconds": 4}]
        original = create_sound_effects_plan(timeline)
        result, report = direct_cinematic_sound(original, timeline)
        self.assertTrue(validate_sound_effects_plan(result))
        self.assertEqual(len(report["aligned_accents"]), 1)
        self.assertAlmostEqual(report["aligned_accents"][0]["sound_center_seconds"], 1)
        self.assertNotEqual(original["events"][0]["start_seconds"], result["events"][0]["start_seconds"])

    def test_calm_unchanged(self):
        timeline = [{"title": "Calme", "start_seconds": 0, "end_seconds": 3}]
        original = create_sound_effects_plan(timeline)
        result, report = direct_cinematic_sound(original, timeline)
        self.assertEqual(result, original)
        self.assertEqual(report["aligned_accents"], [])

    def test_invalid_scene(self):
        timeline = [{"title": "Combat", "start_seconds": 0, "end_seconds": 4}]
        original = create_sound_effects_plan(timeline)
        original["events"][0]["scene"] = 2
        with self.assertRaises(ValueError):
            direct_cinematic_sound(original, timeline)


if __name__ == "__main__":
    unittest.main()
