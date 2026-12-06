import unittest

from nexora_music_generation_engine import create_music_plan
from nexora_cinematic_music_director import (
    create_cinematic_music_direction_plan,
    validate_cinematic_music_direction_plan,
)


class CinematicMusicDirectorTests(unittest.TestCase):
    def setUp(self):
        self.timeline = [
            {"title": "Ouverture de la cité", "start_seconds": 0, "end_seconds": 3},
            {"title": "Une découverte merveilleuse", "start_seconds": 3, "end_seconds": 6},
            {"title": "Une poursuite spectaculaire", "start_seconds": 6, "end_seconds": 9},
            {"title": "Un moment calme", "start_seconds": 9, "end_seconds": 12},
        ]
        self.music = create_music_plan(self.timeline)

    def test_creates_scene_aware_direction(self):
        plan = create_cinematic_music_direction_plan(self.timeline, self.music)
        self.assertTrue(validate_cinematic_music_direction_plan(plan))
        self.assertEqual([item["cue"] for item in plan["scenes"]],
                         ["opening", "reveal", "action", "quiet"])
        self.assertGreater(plan["scenes"][2]["peak_gain"],
                           plan["scenes"][3]["peak_gain"])

    def test_is_deterministic(self):
        self.assertEqual(
            create_cinematic_music_direction_plan(self.timeline, self.music),
            create_cinematic_music_direction_plan(self.timeline, self.music),
        )

    def test_supports_both_art_modes(self):
        manga = create_music_plan(self.timeline, art_mode="manga_animation")
        plan = create_cinematic_music_direction_plan(self.timeline, manga)
        self.assertEqual(plan["art_mode"], "manga_animation")

    def test_ducks_music_during_narration(self):
        segments = [{"start_seconds": 1, "end_seconds": 2, "text": "Bonjour"}]
        plan = create_cinematic_music_direction_plan(self.timeline, self.music, segments)
        self.assertIn("0.080", plan["music_volume_expression"])
        self.assertEqual(plan["narration_intervals"],
                         [{"start_seconds": 1.0, "end_seconds": 2.0}])

    def test_preserves_continuous_timeline(self):
        broken = [dict(item) for item in self.timeline]
        broken[2]["start_seconds"] = 7
        with self.assertRaises(ValueError):
            create_cinematic_music_direction_plan(
                broken, create_music_plan(broken)
            )

    def test_rejects_mismatched_music_sections(self):
        with self.assertRaises(ValueError):
            create_cinematic_music_direction_plan(self.timeline, create_music_plan(self.timeline[:2]))

    def test_validator_rejects_excessive_gain(self):
        plan = create_cinematic_music_direction_plan(self.timeline, self.music)
        plan["scenes"][0]["peak_gain"] = 0.8
        with self.assertRaises(ValueError):
            validate_cinematic_music_direction_plan(plan)

    def test_validator_rejects_missing_expression(self):
        plan = create_cinematic_music_direction_plan(self.timeline, self.music)
        plan["music_volume_expression"] = ""
        with self.assertRaises(ValueError):
            validate_cinematic_music_direction_plan(plan)


if __name__ == "__main__":
    unittest.main()
