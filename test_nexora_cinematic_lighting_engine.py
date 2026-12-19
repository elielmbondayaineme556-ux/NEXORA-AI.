import unittest
from PIL import Image
from nexora_cinematic_lighting_engine import create_lighting_finish_plan, apply_lighting_finish


class LightingTests(unittest.TestCase):
    def test_night(self):
        image = Image.new("RGB", (64, 36), (200, 200, 200))
        result = apply_lighting_finish(image, create_lighting_finish_plan({"title": "Nuit"}))
        self.assertEqual(result.size, image.size)
        self.assertLess(result.getpixel((63, 18))[0], result.getpixel((0, 18))[0])

    def test_neutral(self):
        image = Image.new("RGB", (8, 8))
        self.assertIs(apply_lighting_finish(image, create_lighting_finish_plan({})), image)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            apply_lighting_finish(Image.new("RGB", (8, 8)), {"version": "12.4", "strength": 1})


if __name__ == "__main__":
    unittest.main()
