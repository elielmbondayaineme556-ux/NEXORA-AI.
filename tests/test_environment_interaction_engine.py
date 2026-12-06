import unittest

from nexora_environment_interaction_engine import (
    create_environment_interaction_plan,
    validate_environment_interaction_plan,
)


class EnvironmentInteractionEngineTests(unittest.TestCase):
    def setUp(self):
        self.layout = [
            {"character_id": "A", "x": 160},
            {"character_id": "B", "x": 480},
        ]

    def test_storyboard_cue_detects_landscape_observation(self):
        plan = create_environment_interaction_plan(
            {"visual_direction": "Le personnage observe le vaste paysage."},
            self.layout, 0.5)
        self.assertEqual(plan["attention_target"], "paysage")
        self.assertEqual(plan["target_source"], "storyboard_environment_cue")
        self.assertTrue(validate_environment_interaction_plan(plan))

    def test_explicit_environment_focus_directs_gaze(self):
        plan = create_environment_interaction_plan(
            {"environment_focus": {"label": "fenêtre", "screen_x": 600}},
            self.layout, 0.4)
        self.assertEqual([actor["gaze_direction"] for actor in plan["actors"]],
                         ["right", "right"])

    def test_no_environment_cue_preserves_neutral_attention(self):
        plan = create_environment_interaction_plan({"title": "Conversation"},
                                                   self.layout, 0.5)
        self.assertIsNone(plan["attention_target"])
        self.assertEqual([actor["attention_intensity"] for actor in plan["actors"]],
                         [0.0, 0.0])

    def test_plan_is_deterministic_and_bounded(self):
        scene = {"environment_focus": {"name": "porte", "x": 20}}
        first = create_environment_interaction_plan(scene, self.layout, 0.7)
        self.assertEqual(first, create_environment_interaction_plan(scene, self.layout, 0.7))
        self.assertLessEqual(max(a["attention_intensity"] for a in first["actors"]), 1.0)
        broken = dict(first)
        broken["actors"] = [dict(first["actors"][0], gaze_direction="up")]
        self.assertFalse(validate_environment_interaction_plan(broken))


if __name__ == "__main__":
    unittest.main()
