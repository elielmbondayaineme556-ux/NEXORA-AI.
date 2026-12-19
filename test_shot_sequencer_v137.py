import unittest
from nexora_shot_sequencer_v137 import shot_profile, sequence_camera

class ShotSequencerTests(unittest.TestCase):
    def test_profiles(self):
        self.assertEqual([shot_profile(i) for i in range(1, 5)],
                         ["ensemble", "moyen", "rapproche", "ensemble"])

    def test_endpoints(self):
        for p in (0, 1):
            self.assertEqual(sequence_camera({"scale": 1.0}, 3, p)["scale"], 1.0)

    def test_variation(self):
        original = {"scale": 1.0}
        self.assertGreater(sequence_camera(original, 3, 0.5)["scale"], 1.0)
        self.assertLess(sequence_camera(original, 1, 0.5)["scale"], 1.0)
        self.assertEqual(original, {"scale": 1.0})

    def test_invalid(self):
        with self.assertRaises(ValueError):
            shot_profile(0)
        with self.assertRaises(ValueError):
            sequence_camera({}, 1, float("nan"))

if __name__ == "__main__":
    unittest.main()
