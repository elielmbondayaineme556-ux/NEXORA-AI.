import unittest

from nexora_audio_timeline_sync_engine import (
    create_audio_timeline_sync_plan,
    validate_audio_timeline_sync_plan,
)


class AudioTimelineSyncTests(unittest.TestCase):
    def setUp(self):
        self.timeline = [
            {"scene": 1, "start_seconds": 0.0, "end_seconds": 4.0},
            {"scene": 2, "start_seconds": 4.0, "end_seconds": 9.0},
        ]
        self.segments = [
            {"scene": 1, "start_seconds": 0.5, "end_seconds": 2.0, "text": "Bonjour."},
            {"scene": 2, "start_seconds": 5.0, "end_seconds": 7.5, "text": "La suite."},
        ]

    def test_builds_global_audio_and_scene_timing(self):
        plan = create_audio_timeline_sync_plan(self.timeline, self.segments)
        self.assertEqual(plan["version"], "9.4")
        self.assertEqual(plan["scene_tracks"][1]["start_frame"], 48)
        self.assertEqual(plan["narration_segments"][1]["start_frame"], 60)
        self.assertEqual(plan["scene_tracks"][0]["performance_cues"]["main_action_seconds"], 2.0)
        self.assertTrue(validate_audio_timeline_sync_plan(plan))

    def test_empty_narration_is_valid(self):
        plan = create_audio_timeline_sync_plan(self.timeline)
        self.assertEqual(plan["narration_segments"], [])
        self.assertTrue(validate_audio_timeline_sync_plan(plan))

    def test_supports_narration_spanning_the_full_video(self):
        plan = create_audio_timeline_sync_plan(self.timeline, [
            {"scene": None, "start_seconds": 0, "end_seconds": 9, "text": "Narration globale."}
        ])
        self.assertIsNone(plan["narration_segments"][0]["scene"])
        self.assertEqual(plan["narration_segments"][0]["scene_progress_end"], 1.0)
        self.assertTrue(validate_audio_timeline_sync_plan(plan))

    def test_rejects_segment_outside_its_scene(self):
        with self.assertRaises(ValueError):
            create_audio_timeline_sync_plan(self.timeline, [
                {"scene": 1, "start_seconds": 3.5, "end_seconds": 4.5, "text": "Cross."}
            ])

    def test_rejects_overlapping_narration(self):
        with self.assertRaises(ValueError):
            create_audio_timeline_sync_plan(self.timeline, [
                {"scene": 1, "start_seconds": 0.5, "end_seconds": 2.5, "text": "A."},
                {"scene": 1, "start_seconds": 2.0, "end_seconds": 3.0, "text": "B."},
            ])

    def test_rejects_non_contiguous_scene_timeline(self):
        with self.assertRaises(ValueError):
            create_audio_timeline_sync_plan([
                {"scene": 1, "start_seconds": 0, "end_seconds": 4},
                {"scene": 2, "start_seconds": 5, "end_seconds": 8},
            ])

    def test_rejects_invalid_fps(self):
        with self.assertRaises(ValueError):
            create_audio_timeline_sync_plan(self.timeline, fps=0)

    def test_rejects_unknown_scene_reference(self):
        with self.assertRaises(ValueError):
            create_audio_timeline_sync_plan(self.timeline, [
                {"scene": 3, "start_seconds": 4.5, "end_seconds": 5.5, "text": "Inconnue."}
            ])


if ( __name__ == "__main__"):
    unittest.main()
