import unittest
from PIL import Image
from nexora_visual_balance_v132 import create_visual_balance, apply_visual_balance, WINDOW

class VisualBalanceTests(unittest.TestCase):
    def test_no_previous(self):
        im = Image.new("RGB", (32, 18), (100, 100, 100))
        self.assertEqual(create_visual_balance(None, im), (0, 0, 0))

    def test_bounded_and_fades(self):
        a = Image.new("RGB", (32, 18), (180, 80, 80))
        b = Image.new("RGB", (32, 18), (80, 80, 180))
        offsets = create_visual_balance(a, b)
        self.assertTrue(all(abs(x) <= 4 for x in offsets))
        self.assertNotEqual(apply_visual_balance(b, offsets, 0).tobytes(), b.tobytes())
        self.assertEqual(apply_visual_balance(b, offsets, WINDOW).tobytes(), b.tobytes())

    def test_invalid(self):
        with self.assertRaises(ValueError):
            create_visual_balance(None, Image.new("L", (2, 2)))

if __name__ == "__main__":
    unittest.main()
