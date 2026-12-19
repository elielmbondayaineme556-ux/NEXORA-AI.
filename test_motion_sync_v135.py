import unittest
from nexora_motion_sync_v135 import smooth_anchor

class MotionSyncTests(unittest.TestCase):
    def test_first_and_reset(self):
        self.assertEqual(smooth_anchor(None, (10, 20)), (10, 20))
        self.assertIsNone(smooth_anchor((10, 20), None))

    def test_smoothing(self):
        self.assertEqual(smooth_anchor((0, 0), (100, 100), 0.5), (50, 50))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            smooth_anchor(None, (float("nan"), 0))
        with self.assertRaises(ValueError):
            smooth_anchor(None, (0, 0), 0)

if __name__ == "__main__":
    unittest.main()
