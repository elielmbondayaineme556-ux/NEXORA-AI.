import unittest
from PIL import Image

from nexora_character_engine import create_character_profile
from nexora_character_art_engine import create_character_art_plan, apply_character_art_details
from nexora_character_asset_generator import generate_character_sprite, generate_character_sprite_set


class CharacterArtEngineV56Tests(unittest.TestCase):
    def setUp(self):
        self.profile = create_character_profile([
            {"title": "Exploratrice", "story_beat": "Une exploratrice marche dans une cité."}
        ])

    def test_art_plan_preserves_character_identity(self):
        plan = create_character_art_plan(self.profile, "manga_animation")
        self.assertEqual(plan["version"], "5.6")
        self.assertEqual(plan["character_id"], self.profile["character_id"])
        self.assertTrue(plan["identity_preserved"])

    def test_modes_create_deterministic_but_distinct_sprite_finishes(self):
        cinema = generate_character_sprite(self.profile, art_mode="cinema_realiste")
        manga = generate_character_sprite(self.profile, art_mode="manga_animation")
        manga_again = generate_character_sprite(self.profile, art_mode="manga_animation")
        self.assertEqual(list(manga.getdata()), list(manga_again.getdata()))
        self.assertNotEqual(list(cinema.getdata()), list(manga.getdata()))

    def test_sprite_set_exposes_mode_and_identity(self):
        result = generate_character_sprite_set(self.profile, [], art_mode="manga_animation")
        self.assertEqual(result["art_direction"]["mode"], "manga_animation")
        self.assertEqual(result["character_id"], self.profile["character_id"])

    def test_invalid_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            apply_character_art_details(Image.new("RGBA", (128, 160)), self.profile, "unknown")

    def test_non_rgba_sprite_is_rejected(self):
        with self.assertRaises(TypeError):
            apply_character_art_details(Image.new("RGB", (128, 160)), self.profile)


if __name__ == "__main__":
    unittest.main()
