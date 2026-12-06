import unittest

from nexora_sound_design_engine import create_sound_design_plan
from nexora_sound_effects_engine import create_sound_effects_plan
from nexora_music_generation_engine import create_music_plan
from nexora_cinematic_music_director import create_cinematic_music_direction_plan
from nexora_audio_master_engine import create_audio_master_plan
from nexora_audio_timeline_sync_engine import create_audio_timeline_sync_plan
from nexora_cinematic_audio_experience import create_cinematic_audio_experience_plan
from nexora_audio_quality_engine import create_audio_quality_plan, validate_audio_quality_plan


class AudioQualityEngineTests(unittest.TestCase):
    def setUp(self):
        self.timeline = [
            {"title": "Ouverture calme", "start_seconds": 0, "end_seconds": 3},
            {"title": "Découverte", "start_seconds": 3, "end_seconds": 6},
        ]
        sound = create_sound_design_plan(self.timeline)
        effects = create_sound_effects_plan(self.timeline)
        music = create_music_plan(self.timeline)
        direction = create_cinematic_music_direction_plan(self.timeline, music)
        sync = create_audio_timeline_sync_plan(self.timeline, [
            {"scene": 2, "start_seconds": 3.5, "end_seconds": 4.5, "text": "Bonjour"}
        ])
        master = create_audio_master_plan(sound, effects, sync["narration_segments"])
        self.experience = create_cinematic_audio_experience_plan(
            self.timeline, sound, effects, music, direction, master, sync
        )

    def test_builds_valid_plan_review(self):
        plan = create_audio_quality_plan(self.experience)
        self.assertTrue(validate_audio_quality_plan(plan))
        self.assertEqual(plan["scene_count"], 2)
        self.assertEqual(plan["narration_segment_count"], 1)

    def test_supports_both_art_modes(self):
        self.assertEqual(create_audio_quality_plan(self.experience)["art_mode"], "cinema_realiste")
        from nexora_sound_design_engine import create_sound_design_plan
        from nexora_sound_effects_engine import create_sound_effects_plan
        from nexora_music_generation_engine import create_music_plan
        from nexora_cinematic_music_director import create_cinematic_music_direction_plan
        from nexora_audio_timeline_sync_engine import create_audio_timeline_sync_plan
        from nexora_audio_master_engine import create_audio_master_plan
        from nexora_cinematic_audio_experience import create_cinematic_audio_experience_plan
        mode = "manga_animation"
        sound = create_sound_design_plan(self.timeline, art_mode=mode)
        effects = create_sound_effects_plan(self.timeline, art_mode=mode)
        music = create_music_plan(self.timeline, art_mode=mode)
        direction = create_cinematic_music_direction_plan(self.timeline, music)
        sync = create_audio_timeline_sync_plan(self.timeline)
        master = create_audio_master_plan(sound, effects, sync["narration_segments"])
        experience = create_cinematic_audio_experience_plan(
            self.timeline, sound, effects, music, direction, master, sync
        )
        self.assertEqual(create_audio_quality_plan(experience)["art_mode"], mode)

    def test_does_not_claim_waveform_measurement(self):
        plan = create_audio_quality_plan(self.experience)
        self.assertFalse(plan["waveform_measured"])
        self.assertFalse(plan["loudness_measured"])
        self.assertFalse(plan["true_peak_measured"])

    def test_reports_limiter_configuration(self):
        plan = create_audio_quality_plan(self.experience)
        self.assertTrue(plan["limiter_configured"])
        self.assertEqual(plan["limiter_ceiling"], 0.95)

    def test_rejects_invalid_experience(self):
        with self.assertRaises(ValueError):
            create_audio_quality_plan({"module": "wrong"})

    def test_validator_rejects_excessive_gain(self):
        plan = create_audio_quality_plan(self.experience)
        plan["scene_reports"][0]["music_gain_range"][1] = 0.9
        with self.assertRaises(ValueError):
            validate_audio_quality_plan(plan)

    def test_validator_rejects_measurement_claim(self):
        plan = create_audio_quality_plan(self.experience)
        plan["loudness_measured"] = True
        with self.assertRaises(ValueError):
            validate_audio_quality_plan(plan)

    def test_validator_rejects_scene_count_mismatch(self):
        plan = create_audio_quality_plan(self.experience)
        plan["scene_count"] = 5
        with self.assertRaises(ValueError):
            validate_audio_quality_plan(plan)


if __name__ == "__main__":
    unittest.main()
