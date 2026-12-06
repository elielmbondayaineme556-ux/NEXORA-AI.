import unittest

from nexora_world_consistency_engine import create_world_consistency_plans
from nexora_world_lighting_continuity_engine import (
    create_world_lighting_plans,
    get_world_lighting_frame_plan,
    validate_world_lighting_plan,
)


class WorldLightingContinuityTests(unittest.TestCase):
    def _plans(self, scenes):
        worlds = create_world_consistency_plans(scenes)
        return create_world_lighting_plans(scenes, worlds)

    def test_same_location_keeps_light_identity(self):
        plans = self._plans([
            {"location_id": "old-town", "visual_prompt": "Rue sous la lune"},
            {"location_id": "old-town", "visual_prompt": "Rue au petit matin"},
        ])
        for key in ("lighting_type", "color", "direction", "shadow_strength",
                    "color_temperature", "intensity"):
            self.assertEqual(plans[0][key], plans[1][key])

    def test_different_locations_can_have_different_light(self):
        scenes = [
            {"location_id": "neon-city", "visual_prompt": "Rue avec néons"},
            {"location_id": "sunset-sea", "environment_setting": "ocean",
             "visual_prompt": "Coucher de soleil sur la mer"},
        ]
        plans = self._plans(scenes)
        self.assertNotEqual(plans[0]["location_id"], plans[1]["location_id"])

    def test_explicit_world_lighting_is_preserved(self):
        plans = self._plans([
            {"location_id": "studio", "world_lighting": {
                "color": [12, 34, 56], "direction": "side",
                "intensity": 0.3, "color_temperature": 6500,
            }},
            {"location_id": "studio", "visual_prompt": "Autre angle du studio"},
        ])
        self.assertEqual(plans[0]["color"], [12, 34, 56])
        self.assertEqual(plans[1]["color"], [12, 34, 56])
        self.assertEqual(plans[1]["direction"], "side")
        self.assertEqual(plans[1]["color_temperature"], 6500)

    def test_plan_is_valid_and_deterministic(self):
        scenes = [{"location_id": "forest", "environment_setting": "forest"}]
        first = self._plans(scenes)
        self.assertEqual(first, self._plans(scenes))
        self.assertTrue(validate_world_lighting_plan(first[0]))

    def test_frame_pulse_is_bounded_and_keeps_color(self):
        plan = self._plans([{"location_id": "room"}])[0]
        frame = get_world_lighting_frame_plan(plan, 0.5)
        self.assertEqual(frame["color"], plan["color"])
        self.assertGreaterEqual(frame["intensity"], 0)
        self.assertLessEqual(frame["intensity"], 0.35)

    def test_invalid_override_is_rejected(self):
        with self.assertRaises(ValueError):
            self._plans([{"location_id": "room",
                          "world_lighting": {"color": [300, 0, 0]}}])

    def test_mismatched_world_plans_are_rejected(self):
        with self.assertRaises(ValueError):
            create_world_lighting_plans([{"location_id": "one"}], [])


if __name__ == "__main__":
    unittest.main()
