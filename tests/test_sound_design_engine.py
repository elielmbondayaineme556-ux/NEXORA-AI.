import unittest

from nexora_sound_design_engine import (
    build_ambient_volume_expression,
    create_sound_design_plan,
    validate_sound_design_plan,
)


class SoundDesignEngineTests(unittest.TestCase):
    def setUp(self):
        self.timeline = [
            {"title": "Une exploratrice découvre une cité merveilleuse", "start_seconds": 0, "end_seconds": 4, "transition": "crossfade"},
            {"title": "Une poursuite commence", "start_seconds": 4, "end_seconds": 9, "transition": "cut"},
        ]

    def test_creates_scene_specific_sound_tracks(self):
        plan = create_sound_design_plan(self.timeline)
        self.assertEqual(plan["version"], "9.5")
        self.assertEqual(plan["tracks"][0]["mood"], "wonder")
        self.assertEqual(plan["tracks"][1]["mood"], "action")
        self.assertTrue(validate_sound_design_plan(plan))

    def test_supports_both_art_modes(self):
        plan = create_sound_design_plan(self.timeline, art_mode="manga_animation")
        self.assertEqual(plan["art_mode"], "manga_animation")

    def test_builds_bounded_ffmpeg_ambient_expression(self):
        plan = create_sound_design_plan(self.timeline)
        expression = build_ambient_volume_expression(plan)
        self.assertIn("between(t,0.000,4.000)", expression)
        self.assertIn("0.170", expression)

    def test_rejects_non_contiguous_timeline(self):
        with self.assertRaises(ValueError):
            create_sound_design_plan([
                {"start_seconds": 0, "end_seconds": 2},
                {"start_seconds": 3, "end_seconds": 4},
            ])

    def test_rejects_unknown_transition(self):
        with self.assertRaises(ValueError):
            create_sound_design_plan([
                {"start_seconds": 0, "end_seconds": 2, "transition": "unknown"}
            ])

    def test_rejects_unknown_art_mode(self):
        with self.assertRaises(ValueError):
            create_sound_design_plan(self.timeline, art_mode="unknown")

    def test_rejects_invalid_plan_gain(self):
        plan = create_sound_design_plan(self.timeline)
        plan["tracks"][0]["ambient_gain"] = 1.5
        with self.assertRaises(ValueError):
            validate_sound_design_plan(plan)


if __name__ == "__main__":
    unittest.main()
