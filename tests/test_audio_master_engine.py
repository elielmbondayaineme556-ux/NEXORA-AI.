import unittest

from nexora_sound_design_engine import create_sound_design_plan
from nexora_sound_effects_engine import create_sound_effects_plan
from nexora_audio_master_engine import (
    create_audio_master_plan, validate_audio_master_plan,
)


class AudioMasterEngineTests(unittest.TestCase):
    def setUp(self):
        self.timeline = [
            {"title": "Une cité lumineuse", "start_seconds": 0, "end_seconds": 3},
            {"title": "Une marche vers la porte", "start_seconds": 3, "end_seconds": 6},
        ]
        self.design = create_sound_design_plan(self.timeline)
        self.effects = create_sound_effects_plan(self.timeline)

    def test_builds_valid_master_plan_without_narration(self):
        plan = create_audio_master_plan(self.design, self.effects)
        self.assertTrue(validate_audio_master_plan(plan))
        self.assertEqual(plan["narration_intervals"], [])
        self.assertEqual(plan["master_limiter"]["limit"], 0.95)

    def test_ducks_ambience_and_effects_during_narration(self):
        segments = [{"start_seconds": 1.0, "end_seconds": 2.0, "text": "Bonjour"}]
        plan = create_audio_master_plan(self.design, self.effects, segments)
        self.assertEqual(plan["narration_intervals"], [
            {"start_seconds": 1.0, "end_seconds": 2.0}
        ])
        self.assertIn("0.420", plan["ambient_volume_expression"])
        self.assertIn("0.720", plan["effects_volume_expression"])

    def test_supports_both_art_modes(self):
        design = create_sound_design_plan(self.timeline, art_mode="manga_animation")
        effects = create_sound_effects_plan(self.timeline, art_mode="manga_animation")
        self.assertEqual(
            create_audio_master_plan(design, effects)["art_mode"], "manga_animation"
        )

    def test_rejects_mismatched_track_durations(self):
        effects = dict(self.effects)
        effects["duration_seconds"] = 5.0
        with self.assertRaises(ValueError):
            create_audio_master_plan(self.design, effects)

    def test_rejects_invalid_narration_interval(self):
        with self.assertRaises(ValueError):
            create_audio_master_plan(
                self.design, self.effects,
                [{"start_seconds": 5.0, "end_seconds": 7.0, "text": "Trop long"}],
            )

    def test_rejects_overlapping_narration(self):
        segments = [
            {"start_seconds": 0.5, "end_seconds": 2.0},
            {"start_seconds": 1.5, "end_seconds": 2.5},
        ]
        with self.assertRaises(ValueError):
            create_audio_master_plan(self.design, self.effects, segments)

    def test_validator_rejects_excessive_master_limit(self):
        plan = create_audio_master_plan(self.design, self.effects)
        plan["master_limiter"]["limit"] = 1.5
        with self.assertRaises(ValueError):
            validate_audio_master_plan(plan)


if __name__ == "__main__":
    unittest.main()
