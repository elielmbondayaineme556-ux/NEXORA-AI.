import unittest
from PIL import Image
from nexora_depth_of_field_v129 import apply_depth_of_field

class DepthOfFieldTests(unittest.TestCase):
    def test_size_and_mode(self):
        image = Image.new("RGB", (64, 48))
        result = apply_depth_of_field(image, {})
        self.assertEqual(result.size, image.size)
        self.assertEqual(result.mode, image.mode)

    def test_invalid_input(self):
        with self.assertRaises(TypeError):
            apply_depth_of_field(None, {})

    def test_small_image(self):
        image = Image.new("RGB", (4, 4))
        self.assertIs(apply_depth_of_field(image, {}), image)

if __name__ == "__main__":
    unittest.main()
