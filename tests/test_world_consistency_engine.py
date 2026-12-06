import unittest

from nexora_world_consistency_engine import (
    create_world_consistency_plans,
    validate_world_consistency_plan,
)


class WorldConsistencyEngineTests(unittest.TestCase):
    def test_same_location_reuses_visual_signature(self):
        plans = create_world_consistency_plans([
            {"location_id": "old-city", "environment_setting": "city"},
            {"location_id": "old-city", "visual_prompt": "La rue de la vieille ville"},
        ])
        self.assertEqual(plans[0]["palette"], plans[1]["palette"])
        self.assertEqual(plans[0]["theme"], plans[1]["theme"])
        self.assertEqual(plans[0]["location_id"], plans[1]["location_id"])

    def test_distinct_locations_keep_distinct_identity(self):
        plans = create_world_consistency_plans([
            {"location_id": "north-city", "environment_setting": "city"},
            {"location_id": "south-city", "environment_setting": "city"},
        ])
        self.assertNotEqual(plans[0]["location_id"], plans[1]["location_id"])

    def test_explicit_palette_is_preserved_for_location(self):
        palette = {"sky": [1, 2, 3], "accent": [240, 230, 220]}
        plans = create_world_consistency_plans([
            {"location_id": "crystal-city", "environment_setting": "city",
             "environment_palette": palette},
            {"location_id": "crystal-city", "environment_setting": "forest"},
        ])
        self.assertEqual(plans[0]["palette"]["sky"], (1, 2, 3))
        self.assertEqual(plans[1]["palette"]["accent"], (240, 230, 220))
        self.assertEqual(plans[1]["theme"], "city")

    def test_both_art_modes_are_supported(self):
        for mode in ("cinema_realiste", "manga_animation"):
            plan = create_world_consistency_plans(
                [{"location_id": "place-1", "environment_setting": "forest"}], mode
            )[0]
            self.assertEqual(plan["art_mode"], mode)
            self.assertTrue(validate_world_consistency_plan(plan))

    def test_plan_is_deterministic_and_validated(self):
        scenes = [{"location_name": "Port des brumes", "environment_setting": "ocean"}]
        first = create_world_consistency_plans(scenes)
        second = create_world_consistency_plans(scenes)
        self.assertEqual(first, second)
        self.assertTrue(validate_world_consistency_plan(first[0]))

    def test_invalid_palette_is_rejected(self):
        with self.assertRaises(ValueError):
            create_world_consistency_plans([{
                "location_id": "bad-place", "environment_setting": "city",
                "environment_palette": {"sky": [300, 0, 0]},
            }])

    def test_invalid_plan_is_rejected(self):
        plan = create_world_consistency_plans([
            {"location_id": "place-1", "environment_setting": "forest"}
        ])[0]
        plan["horizon"] = 999
        self.assertFalse(validate_world_consistency_plan(plan))


if __name__ == "__main__":
    unittest.main()
