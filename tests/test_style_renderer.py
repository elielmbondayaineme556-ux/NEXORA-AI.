import unittest

from PIL import Image

from nexora_video_renderer import _apply_art_direction, _make_frame


class NexoraStyleRendererV55Tests(unittest.TestCase):
    def test_manga_treatment_is_deterministic_and_distinct(self):
        source = Image.new("RGB", (96, 64), (110, 150, 190))
        first = _apply_art_direction(source, "manga_animation")
        second = _apply_art_direction(source, "manga_animation")
        cinema = _apply_art_direction(source, "cinema_realiste")
        self.assertEqual(first.size, source.size)
        self.assertEqual(list(first.getdata()), list(second.getdata()))
        self.assertNotEqual(list(first.getdata()), list(cinema.getdata()))

    def test_cinema_treatment_preserves_frame_dimensions(self):
        source = Image.new("RGB", (120, 80), (80, 100, 130))
        result = _apply_art_direction(source, "cinema_realiste")
        self.assertEqual(result.size, (120, 80))
        self.assertEqual(result.mode, "RGB")

    def test_unknown_art_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            _apply_art_direction(Image.new("RGB", (20, 20)), "unknown")

    def test_scene_frame_uses_requested_art_mode(self):
        scene = {
            "title": "Une exploratrice découvre une forêt lumineuse.",
            "visual_prompt": "Une forêt illustrée avec des arbres et des lucioles.",
        }
        cinema = _make_frame(scene, 1, 1, 0, 3, art_mode="cinema_realiste")
        manga = _make_frame(scene, 1, 1, 0, 3, art_mode="manga_animation")
        self.assertEqual(cinema.size, (640, 360))
        self.assertEqual(manga.size, (640, 360))
        self.assertNotEqual(list(cinema.getdata()), list(manga.getdata()))


if __name__ == "__main__":
    unittest.main()
