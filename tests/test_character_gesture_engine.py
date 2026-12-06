import unittest
from nexora_character_gesture_engine import get_character_gesture_plan, validate_character_gesture_plan

class CharacterGestureEngineTests(unittest.TestCase):
    def test_speaker_open_hand_has_bounded_motion(self):
        plan = get_character_gesture_plan("open_hand", 0.5, 0.72)
        self.assertTrue(validate_character_gesture_plan(plan))
        self.assertGreater(plan["arm_lift"], 0)
        self.assertLessEqual(plan["arm_lift"], 10.0)
        self.assertLessEqual(plan["arm_reach"], 5.0)

    def test_listener_nod_is_subtle_and_deterministic(self):
        first = get_character_gesture_plan("small_nod", 0.55, 0.46)
        second = get_character_gesture_plan("small_nod", 0.55, 0.46)
        self.assertEqual(first, second)
        self.assertGreater(first["head_nod"], 0)
        self.assertLessEqual(first["head_nod"], 2.8)

    def test_observer_and_rest_cues(self):
        observer = get_character_gesture_plan("group_attention", 0.5, 0.24)
        rest = get_character_gesture_plan("rest", 0.5, 0.0)
        self.assertTrue(validate_character_gesture_plan(observer))
        self.assertEqual(rest["arm_lift"], 0.0)
        self.assertEqual(rest["head_nod"], 0.0)

    def test_invalid_gesture_is_rejected(self):
        with self.assertRaises(ValueError):
            get_character_gesture_plan("unknown", 0.5, 0.5)

if __name__ == "__main__":
    unittest.main()
