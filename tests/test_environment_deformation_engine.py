import unittest

from PIL import Image, ImageDraw

from nexora_environment_deformation_engine import (
    create_environment_deformation_plan,
    draw_environment_deformation,
    validate_environment_deformation_plan,
)


class EnvironmentDeformationEngineTests(unittest.TestCase):
    def test_explicit_deformation_event_creates_bounded_visual_cue(self):
        scene = {"environment_events": [
            {"id": "wall-a", "type": "deformation", "material": "stone", "x": 200, "y": 140}
        ]}
        plan = create_environment_deformation_plan(scene, 0.8)
        self.assertTrue(plan["active"])
        self.assertTrue(validate_environment_deformation_plan(plan))
        self.assertEqual(plan["events"][0]["crack_count"], 2)

    def test_break_apart_and_crumble_use_only_small_bounded_fragments(self):
        scene = {"environment_events": [
            {"type": "break_apart", "x": 100, "y": 120},
            {"type": "crumble", "material": "wood", "x": 300, "y": 220},
        ]}
        plan = create_environment_deformation_plan(scene, 0.9)
        self.assertEqual(len(plan["events"]), 2)
        self.assertTrue(all(len(item["fragments"]) <= 4 for item in plan["events"]))
        self.assertTrue(validate_environment_deformation_plan(plan))

    def test_no_explicit_event_keeps_environment_unchanged(self):
        plan = create_environment_deformation_plan({"title": "Scène calme"}, 0.7)
        self.assertFalse(plan["active"])
        self.assertEqual(plan["events"], [])

    def test_plan_is_deterministic_and_clamps_coordinates(self):
        scene = {"environment_events": [
            {"type": "break_apart", "x": 900, "y": -10, "material": "unknown"}
        ]}
        first = create_environment_deformation_plan(scene, 1.0)
        self.assertEqual(first, create_environment_deformation_plan(scene, 1.0))
        self.assertEqual(first["events"][0]["x"], 639)
        self.assertEqual(first["events"][0]["y"], 0)
        self.assertEqual(first["events"][0]["material"], "generic")

    def test_renderer_draws_non_graphic_overlay(self):
        plan = create_environment_deformation_plan(
            {"environment_events": [{"type": "crumble", "x": 150, "y": 150}]}, 0.8
        )
        image = Image.new("RGBA", (640, 360), (0, 0, 0, 255))
        draw_environment_deformation(ImageDraw.Draw(image, "RGBA"), plan)
        self.assertEqual(image.size, (640, 360))
        self.assertTrue(plan["active"])

    def test_invalid_plan_is_rejected(self):
        plan = create_environment_deformation_plan(
            {"environment_events": [{"type": "deformation"}]}, 0.5
        )
        plan["events"][0]["amount"] = 999
        self.assertFalse(validate_environment_deformation_plan(plan))


if __name__ == "__main__":
    unittest.main()
