import unittest
from nexora_subject_tracking_v130 import track_subject

class TrackingTests(unittest.TestCase):
    def test_center(self):
        self.assertEqual(track_subject({}, (320, 180), (640, 360))["offset_x"], 0)
    def test_bounds(self):
        result = track_subject({"offset_x": 80}, (0, 0), (640, 360))
        self.assertEqual(result["offset_x"], 80)
    def test_no_anchor(self):
        self.assertEqual(track_subject({}, None, (640, 360)), {})

if __name__ == "__main__":
    unittest.main()
