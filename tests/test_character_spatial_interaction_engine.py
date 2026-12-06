import unittest

from nexora_character_spatial_interaction_engine import (
    create_character_spatial_interaction_plan,
    validate_character_spatial_interaction_plan,
)


class CharacterSpatialInteractionEngineTests(unittest.TestCase):
    def setUp(self):
        self.layout = [
            {"character_id": "A", "x": 180, "y": 180, "role": "speaker"},
            {"character_id": "B", "x": 460, "y": 180, "role": "listener"},
        ]
        self.interactions = {"actors": [
            {"character_id": "A", "gaze_direction": "forward"},
            {"character_id": "B", "gaze_direction": "left"},
        ]}

    def test_explicit_focus_object_sets_gaze_toward_object(self):
        scene = {"focus_object": "door", "objects": [{"id": "door", "label": "Porte", "screen_x": 560}]}
        plan = create_character_spatial_interaction_plan(scene, self.layout, self.interactions, 0.5)
        actors = {item["character_id"]: item for item in plan["actors"]}
        self.assertEqual(plan["target_object_id"], "door")
        self.assertEqual(actors["A"]["gaze_direction"], "right")
        self.assertEqual(actors["B"]["gaze_direction"], "right")
        self.assertTrue(validate_character_spatial_interaction_plan(plan))

    def test_object_staging_is_small_and_bounded(self):
        scene = {"focus_object": "table", "objects": [{"id": "table", "x": 400}],
                 "visual_direction": "Le personnage s'approche de la table"}
        plan = create_character_spatial_interaction_plan(scene, self.layout, self.interactions, 1.0)
        actors = {item["character_id"]: item for item in plan["actors"]}
        self.assertGreater(actors["A"]["x"], 180)
        self.assertLessEqual(abs(actors["A"]["offset_x"]), 8)
        self.assertLessEqual(abs(actors["B"]["offset_x"]), 8)

    def test_no_objects_preserves_existing_gaze_and_positions(self):
        plan = create_character_spatial_interaction_plan(
            {"focus_object": "window"}, self.layout, self.interactions, 0.8)
        self.assertIsNone(plan["target_object_id"])
        self.assertEqual([item["x"] for item in plan["actors"]], [180, 460])
        self.assertEqual([item["gaze_direction"] for item in plan["actors"]], ["forward", "left"])

    def test_matching_is_deterministic_and_validation_rejects_bad_gaze(self):
        scene = {"focus_object": "Porte", "objects": [{"id": "door", "label": "Porte", "x": 100}]}
        first = create_character_spatial_interaction_plan(scene, self.layout, self.interactions, 0.3)
        self.assertEqual(first, create_character_spatial_interaction_plan(scene, self.layout, self.interactions, 0.3))
        broken = dict(first)
        broken["actors"] = [dict(first["actors"][0], gaze_direction="up")]
        self.assertFalse(validate_character_spatial_interaction_plan(broken))


if __name__ == "__main__":
    unittest.main()
