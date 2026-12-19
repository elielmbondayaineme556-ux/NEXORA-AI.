import unittest
from PIL import Image
from nexora_cinematic_shadow_engine import create_shadow_plan, apply_shadow_finish


class ShadowTests(unittest.TestCase):
    def test_night(self):
        image = Image.new("RGB", (64, 36), (200, 200, 200))
        result = apply_shadow_finish(image, create_shadow_plan({"title": "Nuit"}))
        self.assertEqual(result.size, image.size)
        self.assertLess(result.getpixel((32, 35))[0], result.getpixel((32, 0))[0])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            apply_shadow_finish(Image.new("RGB", (8, 8)), {"version": "12.5", "strength": 1})


if __name__ == "__main__":
    unittest.main()
