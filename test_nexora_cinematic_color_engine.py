import unittest
from PIL import Image
from nexora_cinematic_color_engine import create_color_plan, apply_color_grade


class ColorTests(unittest.TestCase):
    def test_moods(self):
        self.assertEqual(create_color_plan({"title": "Nuit"})["mood"], "night")
        self.assertEqual(create_color_plan({"title": "Coucher de soleil"})["mood"], "warm")

    def test_neutral(self):
        image = Image.new("RGB", (8, 8), (100, 120, 140))
        self.assertIs(apply_color_grade(image, create_color_plan({})), image)

    def test_night(self):
        image = Image.new("RGB", (8, 8), (100, 100, 100))
        result = apply_color_grade(image, create_color_plan({"title": "Nuit"}))
        self.assertEqual(result.size, image.size)
        self.assertGreater(result.getpixel((0, 0))[2], result.getpixel((0, 0))[0])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            apply_color_grade(Image.new("RGB", (8, 8)), {"version": "12.3", "gains": (2, 1, 1), "saturation": 1})


if __name__ == "__main__":
    unittest.main()
