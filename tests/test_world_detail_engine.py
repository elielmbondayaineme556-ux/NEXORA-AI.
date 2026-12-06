import unittest

from PIL import Image, ImageDraw

from nexora_scene_environment_generator import create_scene_environment_plan
from nexora_world_detail_engine import (
    create_world_detail_plan,
    draw_world_detail_plan,
    validate_world_detail_plan,
)


class WorldDetailEngineTests(unittest.TestCase):
    def test_theme_selects_relevant_details(self):
        env = create_scene_environment_plan({"environment_setting": "forest"})
        plan = create_world_detail_plan({"location_id": "woods"}, env)
        self.assertTrue(plan["details"])
        self.assertTrue(all(item["kind"] in {"mushroom", "flower", "rock", "fallen_log"}
                            for item in plan["details"]))

    def test_detail_plan_is_deterministic_for_same_place(self):
        env = create_scene_environment_plan({"environment_setting": "city"})
        scene = {"location_id": "old-town"}
        self.assertEqual(create_world_detail_plan(scene, env),
                         create_world_detail_plan(scene, env))

    def test_explicit_details_are_filtered_and_bounded(self):
        env = create_scene_environment_plan({"environment_setting": "city"})
        plan = create_world_detail_plan({
            "location_id": "town", "environment_details": [
                "bench", "sign", "not_a_detail", "bench", "window_glow",
                "street_lamp", "sign", "extra"
            ]
        }, env)
        self.assertEqual([item["kind"] for item in plan["details"]],
                         ["bench", "sign", "window_glow", "street_lamp"])
        self.assertLessEqual(plan["detail_count"], 4)

    def test_both_art_modes_are_supported(self):
        env = create_scene_environment_plan({"environment_setting": "fantasy"})
        for mode in ("cinema_realiste", "manga_animation"):
            plan = create_world_detail_plan({}, env, art_mode=mode)
            self.assertEqual(plan["art_mode"], mode)
            self.assertTrue(validate_world_detail_plan(plan))

    def test_plan_coordinates_are_bounded(self):
        env = create_scene_environment_plan({"environment_setting": "ocean"})
        plan = create_world_detail_plan({"location_id": "sea"}, env)
        self.assertTrue(all(0 <= item["x"] <= 640 and 0 <= item["y"] <= 360
                            for item in plan["details"]))

    def test_renderer_draws_details(self):
        env = create_scene_environment_plan({"environment_setting": "desert"})
        plan = create_world_detail_plan({
            "environment_details": ["cactus", "rock", "dry_shrub"]
        }, env, art_mode="manga_animation")
        image = Image.new("RGBA", (640, 360), (0, 0, 0, 255))
        draw_world_detail_plan(ImageDraw.Draw(image, "RGBA"), plan)
        self.assertEqual(image.size, (640, 360))
        self.assertGreater(len(image.getcolors(640 * 360)), 1)

    def test_invalid_plan_is_rejected(self):
        env = create_scene_environment_plan({"environment_setting": "city"})
        plan = create_world_detail_plan({}, env)
        plan["details"][0]["x"] = 900
        self.assertFalse(validate_world_detail_plan(plan))


if __name__ == "__main__":
    unittest.main()
