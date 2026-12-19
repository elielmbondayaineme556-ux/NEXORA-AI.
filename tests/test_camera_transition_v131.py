import unittest
from PIL import Image
from nexora_camera_transition_v131 import transition_progress, apply_camera_transition

class TransitionTests(unittest.TestCase):
    def test_progress(self):
        self.assertEqual(transition_progress(0, 4), 0.15625)
        self.assertEqual(transition_progress(3, 4), 1.0)
    def test_cut(self):
        a, b = Image.new("RGB", (8, 8)), Image.new("RGB", (8, 8), "white")
        self.assertIs(apply_camera_transition(a, b, "cut", 0, 4), b)
    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            transition_progress(0, 0)

if __name__ == "__main__":
    unittest.main()
