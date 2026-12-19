import unittest
from nexora_action_continuity_v138 import blend_motion_offsets

class ContinuityTests(unittest.TestCase):
    def test_start_and_end(self):
        old = {"horizontal_offset": 2, "vertical_offset": -2}
        new = {"horizontal_offset": -2, "vertical_offset": 2}
        self.assertEqual(blend_motion_offsets(new, old, 0), old)
        self.assertEqual(blend_motion_offsets(new, old, 6), new)
        self.assertEqual(new["horizontal_offset"], -2)

    def test_no_previous(self):
        current = {"horizontal_offset": 1}
        self.assertEqual(blend_motion_offsets(current, None, 0), current)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            blend_motion_offsets({}, {}, -1)

if __name__ == "__main__":
    unittest.main()
