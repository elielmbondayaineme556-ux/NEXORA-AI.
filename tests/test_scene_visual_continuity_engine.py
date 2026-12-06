import unittest

from nexora_world_consistency_engine import create_world_consistency_plans
from nexora_scene_visual_continuity_engine import (
    create_scene_visual_continuity_plans,
    validate_scene_visual_continuity_plan,
)


class SceneVisualContinuityTests(unittest.TestCase):
    def _plans(self, scenes):
        worlds = create_world_consistency_plans(scenes, "cinema_realiste")
        comps = [{"framing": "balanced_storytelling"} for _ in scenes]
        return create_scene_visual_continuity_plans(scenes, worlds, comps)

    def test_first_scene_is_opening(self):
        plans = self._plans([{"location_id": "forest", "environment_setting": "forest"}])
        self.assertEqual(plans[0]["transition"], "opening")
        self.assertTrue(validate_scene_visual_continuity_plan(plans[0]))

    def test_same_location_uses_continuity_cut(self):
        plans = self._plans([
            {"location_id": "forest", "environment_setting": "forest"},
            {"location_id": "forest", "visual_prompt": "close-up of a path"},
        ])
        self.assertEqual(plans[1]["transition"], "continuity_cut")
        self.assertTrue(plans[1]["same_location_as_previous"])
        self.assertTrue(plans[1]["match_signature"])

    def test_new_location_is_marked(self):
        plans = self._plans([
            {"location_id": "forest", "environment_setting": "forest"},
            {"location_id": "city", "environment_setting": "city"},
        ])
        self.assertEqual(plans[1]["transition"], "location_change")
        self.assertFalse(plans[1]["same_location_as_previous"])

    def test_signature_keeps_palette_and_horizon(self):
        plans = self._plans([
            {"location_id": "place", "environment_setting": "forest"},
            {"location_id": "place", "environment_setting": "city"},
        ])
        self.assertEqual(plans[0]["visual_signature"], plans[1]["visual_signature"])

    def test_art_mode_is_preserved(self):
        scenes = [{"location_id": "manga", "environment_setting": "ocean"}]
        worlds = create_world_consistency_plans(scenes, "manga_animation")
        plans = create_scene_visual_continuity_plans(scenes, worlds)
        self.assertEqual(plans[0]["visual_signature"]["art_mode"], "manga_animation")

    def test_bad_input_lengths_are_rejected(self):
        with self.assertRaises(ValueError):
            create_scene_visual_continuity_plans([{}], [])

    def test_invalid_plan_is_rejected(self):
        plan = self._plans([{"location_id": "forest", "environment_setting": "forest"}])[0]
        plan["transition"] = "teleport"
        self.assertFalse(validate_scene_visual_continuity_plan(plan))


if __name__ == "__main__":
    unittest.main()
