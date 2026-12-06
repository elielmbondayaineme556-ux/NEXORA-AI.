import unittest

from nexora_environment_reaction_engine import (
    create_environment_reaction_plan,
    validate_environment_reaction_plan,
)


class EnvironmentReactionEngineTests(unittest.TestCase):
    def test_explicit_rain_and_wind_changes_are_planned(self):
        plan = create_environment_reaction_plan(
            {"environment_changes": ["pluie", {"type": "wind gust"}]}, 0.5)
        self.assertEqual([item["change"] for item in plan["changes"]], ["rain", "wind"])
        self.assertTrue(plan["active"])
        self.assertTrue(validate_environment_reaction_plan(plan))

    def test_storyboard_lightning_cue_is_detected(self):
        plan = create_environment_reaction_plan(
            {"visual_direction": "Un éclair illumine brièvement le ciel."}, 0.5)
        self.assertEqual(plan["changes"][0]["change"], "light_flash")
        self.assertEqual(plan["source"], "storyboard_environment_cue")

    def test_unknown_or_missing_change_keeps_neutral_plan(self):
        plan = create_environment_reaction_plan(
            {"environment_changes": ["un événement non reconnu"]}, 0.4)
        self.assertFalse(plan["active"])
        self.assertEqual(plan["reaction_intensity"], 0.0)
        self.assertEqual(plan["source"], "none")

    def test_intensity_is_bounded_and_deterministic(self):
        scene = {"environment_changes": ["brouillard"]}
        first = create_environment_reaction_plan(scene, 0.5)
        self.assertEqual(first, create_environment_reaction_plan(scene, 0.5))
        self.assertLessEqual(first["reaction_intensity"], 1.0)

    def test_invalid_plan_is_rejected(self):
        plan = create_environment_reaction_plan({"environment_changes": ["vent"]}, 0.5)
        plan["reaction_intensity"] = 2.0
        self.assertFalse(validate_environment_reaction_plan(plan))


if __name__ == "__main__":
    unittest.main()
