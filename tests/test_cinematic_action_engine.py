import unittest
from PIL import Image, ImageDraw

from nexora_cinematic_action_engine import (
    create_cinematic_action_plan, draw_cinematic_action_effects,
)


class CinematicActionEngineV57Tests(unittest.TestCase):
    def test_detects_fictional_action_scene(self):
        plan = create_cinematic_action_plan(
            {"title": "Duel spectaculaire", "visual_prompt": "Deux héros se font face."},
            0.5, "cinema_realiste",
        )
        self.assertTrue(plan["enabled"])
        self.assertEqual(plan["phase"], "climax")
        self.assertEqual(plan["safety_style"], "fictional_non_graphic_choreography")

    def test_regular_scene_has_no_action_effects(self):
        plan = create_cinematic_action_plan({"title": "Promenade au jardin"}, 0.4)
        self.assertFalse(plan["enabled"])
        self.assertEqual(plan["visual_effects"], [])

    def test_manga_mode_produces_deterministic_plan(self):
        scene = {"title": "Combat imaginaire entre deux héros"}
        first = create_cinematic_action_plan(scene, 0.25, "manga_animation")
        second = create_cinematic_action_plan(scene, 0.25, "manga_animation")
        self.assertEqual(first, second)
        self.assertEqual(first["mode"], "manga_animation")

    def test_effects_change_only_action_frame(self):
        image = Image.new("RGBA", (640, 360), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        plan = create_cinematic_action_plan({"title": "Affrontement"}, 0.5)
        draw_cinematic_action_effects(draw, plan, (100, 180, 255))
        self.assertIsNotNone(image.getbbox())

    def test_invalid_progress_and_mode_are_rejected(self):
        with self.assertRaises(ValueError):
            create_cinematic_action_plan({"title": "Duel"}, 1.5)
        with self.assertRaises(ValueError):
            create_cinematic_action_plan({"title": "Duel"}, 0.5, "unknown")


if __name__ == "__main__":
    unittest.main()
