import unittest

from nexora_multi_character_movement_engine import (
    create_multi_character_movement_plan,
    validate_multi_character_movement_plan,
)


class MultiCharacterMovementEngineTests(unittest.TestCase):
    def setUp(self):
        self.layout = [
            {"character_id": "speaker", "x": 420, "y": 180, "role": "speaker"},
            {"character_id": "listener", "x": 220, "y": 180, "role": "listener"},
        ]
        self.performance = {"speaker_id": "speaker"}

    def test_listener_approaches_speaker_smoothly(self):
        plan = create_multi_character_movement_plan(
            {"story_beat": "Le personnage s'approche de son interlocuteur"},
            self.performance, self.layout, 0.5,
        )
        self.assertTrue(validate_multi_character_movement_plan(plan))
        actors = {actor["character_id"]: actor for actor in plan["actors"]}
        self.assertGreater(actors["listener"]["x"], 220)
        self.assertEqual(actors["speaker"]["x"], 420)

    def test_listener_retreats_from_speaker(self):
        plan = create_multi_character_movement_plan(
            {"visual_prompt": "Le personnage recule doucement"},
            self.performance, self.layout, 0.5,
        )
        actors = {actor["character_id"]: actor for actor in plan["actors"]}
        self.assertLess(actors["listener"]["x"], 220)

    def test_speaker_side_step_is_bounded(self):
        plan = create_multi_character_movement_plan(
            {"visual_direction": "Le personnage se décale à gauche"},
            self.performance, self.layout, 1.0,
        )
        actors = {actor["character_id"]: actor for actor in plan["actors"]}
        self.assertEqual(actors["speaker"]["x"], 410)
        self.assertEqual(actors["listener"]["x"], 220)

    def test_no_explicit_cue_preserves_positions(self):
        plan = create_multi_character_movement_plan(
            {"story_beat": "Les personnages discutent calmement"},
            self.performance, self.layout, 0.8,
        )
        self.assertEqual(plan["action"], "hold")
        self.assertEqual([a["x"] for a in plan["actors"]], [420, 220])

    def test_plan_is_deterministic_and_bounded(self):
        scene = {"story_beat": "Le personnage se rapproche"}
        first = create_multi_character_movement_plan(scene, self.performance, self.layout, 0.7)
        second = create_multi_character_movement_plan(scene, self.performance, self.layout, 0.7)
        self.assertEqual(first, second)
        self.assertTrue(validate_multi_character_movement_plan(first))
        self.assertFalse(validate_multi_character_movement_plan({"version": "7.4", "action": "teleport", "actors": []}))


if __name__ == "__main__":
    unittest.main()
