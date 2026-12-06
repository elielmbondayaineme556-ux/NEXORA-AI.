import unittest
from nexora_timeline_engine import apply_timeline_edits, create_timeline_plan, validate_timeline_plan


class TimelineEngineTests(unittest.TestCase):
    def setUp(self):
        self.scenes = [
            {"scene": 1, "title": "Ouverture", "duration_seconds": 5},
            {"scene": 2, "title": "Découverte", "duration_seconds": 5},
            {"scene": 3, "title": "Conclusion", "duration_seconds": 5},
        ]

    def test_default_timeline_is_contiguous(self):
        plan = create_timeline_plan(self.scenes)
        self.assertEqual(plan["total_duration_seconds"], 15)
        self.assertEqual(plan["scenes"][1]["start_seconds"], 5)
        self.assertTrue(validate_timeline_plan(plan))

    def test_edits_reorder_scenes_and_update_duration(self):
        edited = apply_timeline_edits(self.scenes, [
            {"index": 2, "order": 0, "duration_seconds": 4, "transition_to_next": "wipe_left"},
            {"index": 0, "order": 1, "duration_seconds": 6, "transition_to_next": "cut"},
            {"index": 1, "order": 2, "duration_seconds": 3, "transition_to_next": "fade"},
        ])
        self.assertEqual([scene["title"] for scene in edited], ["Conclusion", "Ouverture", "Découverte"])
        self.assertEqual(edited[0]["transition"], "wipe_left")
        plan = create_timeline_plan(edited)
        self.assertEqual(plan["total_duration_seconds"], 13)
        self.assertTrue(validate_timeline_plan(plan))

    def test_rejects_duplicate_order(self):
        with self.assertRaises(ValueError):
            apply_timeline_edits(self.scenes, [{"index": 0, "order": 0}, {"index": 1, "order": 0}])

    def test_rejects_out_of_range_duration(self):
        with self.assertRaises(ValueError):
            apply_timeline_edits(self.scenes, [{"index": 0, "duration_seconds": 11}])

    def test_rejects_unsupported_transition(self):
        with self.assertRaises(ValueError):
            apply_timeline_edits(self.scenes, [{"index": 0, "transition_to_next": "teleport"}])

    def test_rejects_total_duration_over_renderer_limit(self):
        with self.assertRaises(ValueError):
            apply_timeline_edits(self.scenes, [
                {"index": 0, "duration_seconds": 10},
                {"index": 1, "duration_seconds": 10},
                {"index": 2, "duration_seconds": 10},
            ])

    def test_rejects_invalid_timeline_plan(self):
        plan = create_timeline_plan(self.scenes)
        plan["scenes"][1]["start_seconds"] = 4
        with self.assertRaises(ValueError):
            validate_timeline_plan(plan)


if __name__ == "__main__":
    unittest.main()
