import unittest

from nexora_sound_design_engine import create_sound_design_plan
from nexora_sound_effects_engine import create_sound_effects_plan
from nexora_music_generation_engine import create_music_plan
from nexora_cinematic_music_director import create_cinematic_music_direction_plan
from nexora_audio_master_engine import create_audio_master_plan
from nexora_audio_timeline_sync_engine import create_audio_timeline_sync_plan
from nexora_cinematic_audio_experience import (
    create_cinematic_audio_experience_plan, validate_cinematic_audio_experience_plan,
)


class CinematicAudioExperienceTests(unittest.TestCase):
    def setUp(self):
        self.timeline = [
            {"title": "Ouverture paisible", "start_seconds": 0, "end_seconds": 3, "transition": "crossfade"},
            {"title": "Découverte lumineuse", "start_seconds": 3, "end_seconds": 6, "transition": "cut"},
        ]
        self.sound = create_sound_design_plan(self.timeline)
        self.effects = create_sound_effects_plan(self.timeline)
        self.music = create_music_plan(self.timeline)
        self.direction = create_cinematic_music_direction_plan(self.timeline, self.music)
        self.sync = create_audio_timeline_sync_plan(self.timeline, [
            {"scene": 2, "start_seconds": 3.5, "end_seconds": 4.5, "text": "Bonjour"}
        ])
        self.master = create_audio_master_plan(self.sound, self.effects, self.sync["narration_segments"])

    def build(self, mode=None):
        if mode:
            sound = create_sound_design_plan(self.timeline, art_mode=mode)
            effects = create_sound_effects_plan(self.timeline, art_mode=mode)
            music = create_music_plan(self.timeline, art_mode=mode)
            direction = create_cinematic_music_direction_plan(self.timeline, music)
            sync = create_audio_timeline_sync_plan(self.timeline)
            master = create_audio_master_plan(sound, effects, sync["narration_segments"])
        else:
            sound, effects, music = self.sound, self.effects, self.music
            direction, sync, master = self.direction, self.sync, self.master
        return create_cinematic_audio_experience_plan(
            self.timeline, sound, effects, music, direction, master, sync
        )

    def test_builds_scene_aligned_audio_schedule(self):
        plan = self.build()
        self.assertTrue(validate_cinematic_audio_experience_plan(plan))
        self.assertEqual(plan["scene_count"], 2)
        self.assertEqual(plan["scene_schedule"][1]["narration_segments"][0]["start_seconds"], 3.5)
        self.assertIn("music", plan["layers"])

    def test_supports_both_art_modes(self):
        self.assertEqual(self.build("manga_animation")["art_mode"], "manga_animation")
        self.assertEqual(self.build("cinema_realiste")["art_mode"], "cinema_realiste")

    def test_rejects_mismatched_art_modes(self):
        effects = create_sound_effects_plan(self.timeline, art_mode="manga_animation")
        with self.assertRaises(ValueError):
            create_cinematic_audio_experience_plan(
                self.timeline, self.sound, effects, self.music,
                self.direction, self.master, self.sync)

    def test_rejects_duration_mismatch(self):
        bad = dict(self.sync, total_duration_seconds=5.0)
        with self.assertRaises(ValueError):
            create_cinematic_audio_experience_plan(
                self.timeline, self.sound, self.effects, self.music,
                self.direction, self.master, bad)

    def test_rejects_discontinuous_storyboard(self):
        broken = [dict(item) for item in self.timeline]
        broken[1]["start_seconds"] = 4
        with self.assertRaises(ValueError):
            create_cinematic_audio_experience_plan(
                broken, self.sound, self.effects, self.music,
                self.direction, self.master, self.sync)

    def test_validator_rejects_excessive_gain(self):
        plan = self.build()
        plan["scene_schedule"][0]["music_peak_gain"] = 0.9
        with self.assertRaises(ValueError):
            validate_cinematic_audio_experience_plan(plan)

    def test_validator_rejects_missing_mix_layer(self):
        plan = self.build()
        plan["mix"]["music_volume_expression"] = ""
        with self.assertRaises(ValueError):
            validate_cinematic_audio_experience_plan(plan)

    def test_validator_rejects_scene_count_mismatch(self):
        plan = self.build()
        plan["scene_count"] = 9
        with self.assertRaises(ValueError):
            validate_cinematic_audio_experience_plan(plan)


if __name__ == "__main__":
    unittest.main()
