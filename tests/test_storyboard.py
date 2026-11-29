import unittest

from nexora_brain import analyze_idea
from nexora_scene import create_scene_plan


class NexoraStoryboardTests(unittest.TestCase):
    def test_rejects_empty_or_too_short_idea(self):
        with self.assertRaises(ValueError):
            analyze_idea("   ")

    def test_rejects_non_text_input(self):
        with self.assertRaises(TypeError):
            analyze_idea(None)

    def test_builds_scene_plan_from_two_story_beats(self):
        concept = analyze_idea(
            "Une exploratrice arrive sur une planète inconnue. "
            "Elle découvre une cité lumineuse au loin."
        )
        plan = create_scene_plan(concept)
        self.assertEqual(plan["scene_count"], 2)
        self.assertEqual(len(plan["scenes"]), 2)
        self.assertEqual(plan["status"], "storyboard_only")
        self.assertGreater(plan["total_duration_seconds"], 0)


if __name__ == "__main__":
    unittest.main()
