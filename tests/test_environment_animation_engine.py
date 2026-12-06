import unittest

from PIL import Image, ImageDraw

from nexora_environment_animation_engine import (
    create_environment_animation_plan,
    draw_environment_animation,
    validate_environment_animation_plan,
)


class EnvironmentAnimationEngineTests(unittest.TestCase):
    def test_rain_plan_is_deterministic_and_bounded(self):
        scene = {"environment_changes": ["pluie"]}
        first = create_environment_animation_plan(scene, 0.4)
        self.assertEqual(first, create_environment_animation_plan(scene, 0.4))
        self.assertTrue(validate_environment_animation_plan(first))
        self.assertEqual(first["effects"][0]["type"], "rain")
        self.assertLessEqual(len(first["effects"][0]["drops"]), 10)

    def test_no_environment_cue_produces_no_effect(self):
        plan = create_environment_animation_plan({"title": "Une promenade"}, 0.5)
        self.assertFalse(plan["active"])
        self.assertEqual(plan["effects"], [])

    def test_wind_fog_and_light_are_supported_in_both_modes(self):
        scene = {"environment_changes": ["vent", "brouillard", "changement de lumière"]}
        for mode in ("cinema_realiste", "manga_animation"):
            plan = create_environment_animation_plan(scene, 0.5, mode)
            self.assertTrue(validate_environment_animation_plan(plan))
            self.assertEqual({item["type"] for item in plan["effects"]},
                             {"wind", "fog", "light_shift"})

    def test_lightning_pulse_is_bounded(self):
        plan = create_environment_animation_plan({"environment_changes": ["éclair"]}, 0.5)
        flash = plan["effects"][0]
        self.assertEqual(flash["type"], "light_flash")
        self.assertLessEqual(flash["opacity"], 55)

    def test_renderer_draws_overlay_without_changing_canvas_size(self):
        plan = create_environment_animation_plan({"environment_changes": ["pluie"]}, 0.5)
        image = Image.new("RGBA", (640, 360), (0, 0, 0, 255))
        draw_environment_animation(ImageDraw.Draw(image, "RGBA"), plan)
        self.assertEqual(image.size, (640, 360))
        self.assertNotEqual(image.getbbox(), None)

    def test_invalid_plan_is_rejected(self):
        plan = create_environment_animation_plan({"environment_changes": ["vent"]}, 0.5)
        plan["effects"][0]["sway"] = 99
        self.assertFalse(validate_environment_animation_plan(plan))


if __name__ == "__main__":
    unittest.main()
