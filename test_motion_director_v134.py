import unittest
from nexora_motion_director_v134 import refine_motion_v134

class MotionDirectorTests(unittest.TestCase):
    def test_endpoints(self):
        t = {"scale": 1.1, "action_enabled": True}
        for p in (0, 1):
            self.assertAlmostEqual(refine_motion_v134(t, p)["scale"], 1.1)

    def test_peak_and_bound(self):
        t = {"scale": 1.24, "action_enabled": True}
        self.assertLessEqual(refine_motion_v134(t, 0.5)["scale"], 1.25)
        self.assertEqual(t["scale"], 1.24)
        self.assertGreater(refine_motion_v134({"scale": 1.0}, 0.5)["scale"], 1.0)

    def test_invalid(self):
        for p in (-1, 2, float("nan"), True):
            with self.assertRaises(ValueError):
                refine_motion_v134({}, p)

if __name__ == "__main__":
    unittest.main()
