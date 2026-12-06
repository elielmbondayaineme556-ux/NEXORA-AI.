"""Tests for NEXORA CHARACTER ASSET GENERATOR V4.6."""
import unittest

from nexora_character_engine import create_character_profile
from nexora_character_asset_generator import (
    generate_character_sprite,
    generate_character_sprite_set,
)


class CharacterAssetGeneratorTests(unittest.TestCase):
    def setUp(self):
        self.scenes = [
            {"title": "Arrivée", "story_beat": "Une exploratrice arrive."},
            {"title": "Découverte", "story_beat": "L'exploratrice marche et découvre une cité."},
            {"title": "Victoire", "story_beat": "L'exploratrice célèbre sa réussite avec joie."},
        ]
        self.profile = create_character_profile(self.scenes)

    def test_sprite_is_transparent_rgba_and_correct_size(self):
        sprite = generate_character_sprite(self.profile, size=(128, 160))
        self.assertEqual(sprite.mode, "RGBA")
        self.assertEqual(sprite.size, (128, 160))
        self.assertIsNotNone(sprite.getbbox())

    def test_sprite_set_tracks_scene_variants_and_identity(self):
        result = generate_character_sprite_set(self.profile, self.scenes, "neon")
        self.assertEqual(result["version"], "4.6")
        self.assertEqual(result["character_id"], self.profile["character_id"])
        self.assertTrue(result["identity_preserved"])
        self.assertGreaterEqual(result["sprite_count"], 2)

    def test_empty_scene_list_returns_default_sprite(self):
        result = generate_character_sprite_set(self.profile, [])
        self.assertIn("standing_neutral", result["sprites"])

    def test_invalid_pose_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_character_sprite(self.profile, pose="flying")

    def test_invalid_size_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_character_sprite(self.profile, size=(12, 12))


if __name__ == "__main__":
    unittest.main()
