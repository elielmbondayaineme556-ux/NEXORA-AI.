import unittest

from nexora_art_direction_engine import create_art_direction_plan


class ArtDirectionEngineTests(unittest.TestCase):
    def test_cinema_mode(self):
        plan = create_art_direction_plan("cinema_realiste")
        self.assertEqual(plan["pipeline"], "NEXORA CINEMA ENGINE")
        self.assertEqual(plan["linework"], "none")
        self.assertEqual(plan["mode"], "cinema_realiste")

    def test_manga_mode(self):
        plan = create_art_direction_plan("manga_animation")
        self.assertEqual(plan["pipeline"], "NEXORA ARTIST ENGINE")
        self.assertEqual(plan["linework"], "clean_ink_contours")
        self.assertIn("cel_shading", plan["rendering_priorities"])

    def test_default_is_cinema(self):
        self.assertEqual(create_art_direction_plan()["mode"], "cinema_realiste")

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            create_art_direction_plan("unknown")

    def test_non_text_mode(self):
        with self.assertRaises(TypeError):
            create_art_direction_plan(None)


if __name__ == "__main__":
    unittest.main()
