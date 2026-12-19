import unittest
from nexora_cinematic_shot_engine import refine_shot_transform


class ShotTests(unittest.TestCase):
    def test_closeup(self):
        t = {"scale": 1.0, "offset_x": 3}
        shot = {"module": "NEXORA CINEMATIC SHOT DIRECTOR", "shot_type": "emotional_close_up"}
        self.assertEqual(refine_shot_transform(t, shot, 0)["scale"], 1.0)
        result = refine_shot_transform(t, shot, 1)
        self.assertGreater(result["scale"], 1.0)
        self.assertEqual(result["offset_x"], 3)
        self.assertEqual(t["scale"], 1.0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            refine_shot_transform({"scale": 1}, {}, 0.5)


if __name__ == "__main__":
    unittest.main()
