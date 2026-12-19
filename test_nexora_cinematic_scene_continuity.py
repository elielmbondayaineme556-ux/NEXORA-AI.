import unittest
from PIL import Image
from nexora_cinematic_scene_continuity import create_scene_continuity, apply_scene_continuity, WINDOW


class ContinuityTests(unittest.TestCase):
    def test_bounded_and_fades(self):
        a = Image.new("RGB", (64, 36), (200, 200, 200))
        b = Image.new("RGB", (64, 36), (50, 50, 50))
        correction = create_scene_continuity(a, b)
        self.assertEqual(correction, 6)
        self.assertEqual(apply_scene_continuity(b, correction, 0).getpixel((0, 0)), (56, 56, 56))
        self.assertIs(apply_scene_continuity(b, correction, WINDOW), b)

    def test_first_scene(self):
        self.assertEqual(create_scene_continuity(None, Image.new("RGB", (8, 8))), 0)

    def test_invalid_size(self):
        with self.assertRaises(ValueError):
            create_scene_continuity(Image.new("RGB", (8, 8)), Image.new("RGB", (9, 8)))


if __name__ == "__main__":
    unittest.main()
