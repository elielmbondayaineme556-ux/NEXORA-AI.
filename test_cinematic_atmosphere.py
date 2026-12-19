import unittest
from PIL import Image
from nexora_cinematic_atmosphere_engine import create_atmosphere_plan, apply_atmosphere_finish


class AtmosphereTests(unittest.TestCase):
    def test_moods(self):
        for title, mood in [("nuit", "night"), ("sunset", "warm"), ("brume", "mist"), ("ville", "neutral")]:
            self.assertEqual(create_atmosphere_plan({"title": title})["mood"], mood)

    def test_frame(self):
        image = Image.new("RGB", (32, 24), (80, 80, 80))
        result = apply_atmosphere_finish(image, create_atmosphere_plan({"title": "nuit"}))
        self.assertEqual(result.size, image.size)
        self.assertNotEqual(result.getpixel((0, 0)), image.getpixel((0, 0)))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            create_atmosphere_plan(None)
        with self.assertRaises(ValueError):
            apply_atmosphere_finish(Image.new("RGB", (2, 2)), {"version": "12.6", "strength": 1, "tint": (0, 0, 0)})


if __name__ == "__main__":
    unittest.main()
