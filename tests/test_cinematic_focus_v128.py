import unittest
from PIL import Image
from nexora_cinematic_focus_v128 import apply_cinematic_focus

class FocusTests(unittest.TestCase):
    def test_size_and_mode(self):
        image = Image.new("RGB", (32, 24))
        result = apply_cinematic_focus(image, {})
        self.assertEqual(result.size, image.size)
        self.assertEqual(result.mode, image.mode)

    def test_invalid_input(self):
        with self.assertRaises(TypeError):
            apply_cinematic_focus(None, {})

if __name__ == "__main__":
    unittest.main()
