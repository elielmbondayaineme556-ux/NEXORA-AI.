import tempfile
import unittest
import wave
from pathlib import Path

from nexora_sound_effects_engine import (
    create_sound_effects_plan, create_sound_effects_track,
    validate_sound_effects_plan,
)


class SoundEffectsEngineTests(unittest.TestCase):
    def setUp(self):
        self.timeline = [
            {"title": "Elle découvre une cité lumineuse", "start_seconds": 0, "end_seconds": 3},
            {"title": "Elle court vers la porte", "start_seconds": 3, "end_seconds": 6, "transition": "crossfade"},
        ]

    def test_plans_scene_cues(self):
        plan = create_sound_effects_plan(self.timeline)
        cues = {event["cue"] for event in plan["events"]}
        self.assertIn("wonder", cues)
        self.assertIn("movement", cues)
        self.assertIn("transition", cues)
        self.assertTrue(validate_sound_effects_plan(plan))

    def test_supports_manga_and_cinema(self):
        plan = create_sound_effects_plan(self.timeline, art_mode="manga_animation")
        self.assertEqual(plan["art_mode"], "manga_animation")

    def test_explicit_cues_are_supported(self):
        plan = create_sound_effects_plan([
            {"start_seconds": 0, "end_seconds": 2, "sound_cues": ["calm"]}
        ])
        self.assertEqual(plan["events"][0]["cue"], "calm")

    def test_rejects_unknown_explicit_cue(self):
        with self.assertRaises(ValueError):
            create_sound_effects_plan([
                {"start_seconds": 0, "end_seconds": 2, "sound_cues": ["unknown"]}
            ])

    def test_rejects_non_contiguous_scenes(self):
        with self.assertRaises(ValueError):
            create_sound_effects_plan([
                {"start_seconds": 0, "end_seconds": 2},
                {"start_seconds": 3, "end_seconds": 4},
            ])

    def test_rejects_out_of_bounds_gain(self):
        plan = create_sound_effects_plan(self.timeline)
        plan["events"][0]["gain"] = 2.0
        with self.assertRaises(ValueError):
            validate_sound_effects_plan(plan)

    def test_writes_valid_wav_track(self):
        plan = create_sound_effects_plan(self.timeline)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "effects.wav"
            result = create_sound_effects_track(path, plan)
            self.assertEqual(result["event_count"], len(plan["events"]))
            with wave.open(str(path), "rb") as audio:
                self.assertEqual(audio.getframerate(), 22050)
                self.assertEqual(audio.getnframes(), 6 * 22050)


if __name__ == "__main__":
    unittest.main()
