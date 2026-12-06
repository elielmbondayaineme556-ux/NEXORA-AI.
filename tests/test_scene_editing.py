import unittest

from nexora_scene_editing import apply_scene_edits


class SceneEditingTests(unittest.TestCase):
    def setUp(self):
        self.scenes = [
            {"title": "Ouverture", "visual_direction": "Une ville au loin", "mood": "calm"},
            {"title": "Découverte", "visual_direction": "Un personnage avance", "mood": "curious"},
        ]

    def test_edits_only_selected_scene_fields(self):
        result = apply_scene_edits(self.scenes, [
            {"index": 1, "title": "La découverte", "visual_direction": "Le personnage découvre une porte lumineuse"}
        ])
        self.assertEqual(result[1]["title"], "La découverte")
        self.assertEqual(result[1]["visual_direction"], "Le personnage découvre une porte lumineuse")
        self.assertEqual(result[1]["mood"], "curious")
        self.assertEqual(result[0]["title"], "Ouverture")

    def test_no_edits_preserves_scenes(self):
        self.assertEqual(apply_scene_edits(self.scenes, None), self.scenes)

    def test_rejects_invalid_index(self):
        with self.assertRaises(ValueError):
            apply_scene_edits(self.scenes, [{"index": 8, "title": "Invalide"}])

    def test_rejects_duplicate_scene_edits(self):
        with self.assertRaises(ValueError):
            apply_scene_edits(self.scenes, [{"index": 0}, {"index": 0}])

    def test_rejects_oversized_direction(self):
        with self.assertRaises(ValueError):
            apply_scene_edits(self.scenes, [{"index": 0, "visual_direction": "x" * 1001}])


if __name__ == "__main__":
    unittest.main()
