import unittest

from PIL import Image, ImageDraw

from nexora_scene_environment_generator import (
    create_scene_environment_plan,
    draw_scene_environment_plan,
    validate_scene_environment_plan,
)


class SceneEnvironmentGeneratorTests(unittest.TestCase):
    def test_scene_description_selects_forest_environment(self):
        plan = create_scene_environment_plan({"visual_prompt": "Une forêt profonde au lever du soleil"})
        self.assertEqual(plan["theme"], "forest")
        self.assertTrue(validate_scene_environment_plan(plan))

    def test_explicit_setting_takes_priority_over_other_story_words(self):
        plan = create_scene_environment_plan({
            "environment_setting": "ocean",
            "visual_prompt": "Un personnage traverse une forêt",
        })
        self.assertEqual(plan["theme"], "ocean")

    def test_both_art_modes_have_distinct_style_profiles(self):
        cinema = create_scene_environment_plan({"environment_setting": "city"}, "cinema_realiste")
        manga = create_scene_environment_plan({"environment_setting": "city"}, "manga_animation")
        self.assertNotEqual(cinema["palette"], manga["palette"])
        self.assertEqual(manga["detail_level"], "stylized")

    def test_generator_is_deterministic_and_validated(self):
        scene = {"title": "Voyage dans le désert"}
        self.assertEqual(
            create_scene_environment_plan(scene),
            create_scene_environment_plan(scene),
        )

    def test_unknown_environment_uses_safe_default(self):
        plan = create_scene_environment_plan({"title": "Une scène sans lieu précis"})
        self.assertEqual(plan["theme"], "mountains")

    def test_renderer_draws_environment_details(self):
        plan = create_scene_environment_plan({"environment_setting": "forest"}, "manga_animation")
        image = Image.new("RGBA", (640, 360), (0, 0, 0, 255))
        draw_scene_environment_plan(ImageDraw.Draw(image, "RGBA"), plan)
        self.assertEqual(image.size, (640, 360))
        self.assertNotEqual(image.getbbox(), None)

    def test_invalid_plan_is_rejected(self):
        plan = create_scene_environment_plan({"environment_setting": "city"})
        plan["horizon"] = 999
        self.assertFalse(validate_scene_environment_plan(plan))


if __name__ == "__main__":
    unittest.main()
