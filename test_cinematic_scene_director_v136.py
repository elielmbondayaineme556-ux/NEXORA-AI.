import unittest
from nexora_cinematic_scene_director_v136 import scene_rhythm, coordinate_scene_camera


class SceneDirectorTests(unittest.TestCase):
    def test_endpoints_and_peak(self):
        for pacing, peak in (("slow", 0.60), ("normal", 0.50), ("fast", 0.38)):
            self.assertEqual(scene_rhythm(0, pacing), 0)
            self.assertEqual(scene_rhythm(1, pacing), 0)
            self.assertAlmostEqual(scene_rhythm(peak, pacing), 1)

    def test_camera_bounds_and_immutability(self):
        original = {"scale": 1.25, "offset_x": 2}
        result = coordinate_scene_camera(original, 0.5)
        self.assertEqual(result["scale"], 1.25)
        self.assertEqual(original, {"scale": 1.25, "offset_x": 2})
        self.assertEqual(result["offset_x"], 2)

    def test_invalid_progress(self):
        for value in (-1, 2, float("nan"), True):
            with self.assertRaises(ValueError):
                scene_rhythm(value)


if __name__ == "__main__":
    unittest.main()
