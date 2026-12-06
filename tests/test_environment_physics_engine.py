import unittest

from PIL import Image, ImageDraw

from nexora_environment_physics_engine import (
    create_environment_physics_plan,
    draw_environment_physics,
    validate_environment_physics_plan,
)


class EnvironmentPhysicsEngineTests(unittest.TestCase):
    def test_wind_applies_bounded_damped_response_to_declared_objects(self):
        scene = {"environment_objects": [
            {"id": "tree-branch", "type": "branch", "x": 120, "y": 180},
            {"type": "cloth", "x": 200, "y": 150},
        ]}
        animation = {"effects": [{"type": "wind", "sway": 7}]}
        plan = create_environment_physics_plan(scene, animation, 0.7)
        self.assertTrue(validate_environment_physics_plan(plan))
        self.assertEqual(len(plan["objects"]), 2)
        self.assertGreater(plan["damped_response"], 0)
        self.assertLessEqual(abs(plan["objects"][0]["rotation"]), 18)

    def test_no_declared_object_or_rain_on_water_stays_inactive(self):
        plan = create_environment_physics_plan({}, {"effects": []}, 0.5)
        self.assertFalse(plan["active"])
        self.assertEqual(plan["objects"], [])
        self.assertEqual(plan["water_ripples"], [])

    def test_rain_creates_ripples_only_for_declared_water_surface(self):
        animation = {"effects": [{"type": "rain", "drops": []}]}
        water = create_environment_physics_plan({"environment_surface": "water"}, animation, 0.4)
        land = create_environment_physics_plan({"environment_surface": "land"}, animation, 0.4)
        self.assertEqual(len(water["water_ripples"]), 3)
        self.assertEqual(land["water_ripples"], [])

    def test_object_positions_and_effects_are_deterministic_and_clamped(self):
        scene = {"environment_objects": [
            {"type": "paper", "x": 900, "y": -20}
        ]}
        animation = {"effects": [{"type": "wind", "sway": -8}]}
        first = create_environment_physics_plan(scene, animation, 1.2)
        self.assertEqual(first, create_environment_physics_plan(scene, animation, 1.2))
        self.assertEqual(first["objects"][0]["x"], 639)
        self.assertEqual(first["objects"][0]["y"], 0)
        self.assertTrue(validate_environment_physics_plan(first))

    def test_renderer_draws_environment_response(self):
        plan = create_environment_physics_plan(
            {"environment_surface": "water", "environment_objects": [
                {"type": "leaf", "x": 100, "y": 100}
            ]},
            {"effects": [{"type": "rain", "drops": []}]}, 0.5
        )
        image = Image.new("RGBA", (640, 360), (0, 0, 0, 255))
        draw_environment_physics(ImageDraw.Draw(image, "RGBA"), plan)
        self.assertEqual(image.size, (640, 360))
        self.assertTrue(plan["active"])

    def test_invalid_values_are_rejected(self):
        plan = create_environment_physics_plan(
            {"environment_objects": [{"type": "leaf"}]},
            {"effects": [{"type": "wind", "sway": 2}]}, 0.5
        )
        plan["objects"][0]["displacement"] = 99
        self.assertFalse(validate_environment_physics_plan(plan))


if __name__ == "__main__":
    unittest.main()
