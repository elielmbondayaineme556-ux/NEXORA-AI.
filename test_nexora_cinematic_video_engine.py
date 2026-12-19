import unittest
from PIL import Image
from nexora_cinematic_video_engine import create_cinematic_finish_plan, apply_cinematic_finish


class CinematicVideoTests(unittest.TestCase):
    def test_finish(self):
        image = Image.new("RGB", (64, 36), (200, 200, 200))
        result = apply_cinematic_finish(image, create_cinematic_finish_plan({}))
        self.assertEqual(result.size, image.size)
        self.assertEqual(result.getpixel((32, 18)), image.getpixel((32, 18)))
        self.assertLess(result.getpixel((0, 0))[0], 200)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            apply_cinematic_finish(Image.new("RGB", (8, 8)), {"version": "12.0", "strength": 1})


if __name__ == "__main__":
    unittest.main()
