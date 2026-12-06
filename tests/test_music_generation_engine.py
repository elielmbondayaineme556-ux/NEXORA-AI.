import tempfile
import unittest
import wave
from pathlib import Path

from nexora_music_generation_engine import (
    create_music_plan, validate_music_plan, create_music_track,
)


class MusicGenerationEngineTests(unittest.TestCase):
    def setUp(self):
        self.timeline = [
            {"title": "Une découverte merveilleuse", "start_seconds": 0, "end_seconds": 2},
            {"title": "Une marche joyeuse", "start_seconds": 2, "end_seconds": 4},
        ]

    def test_creates_mood_aware_original_score(self):
        plan = create_music_plan(self.timeline)
        self.assertTrue(validate_music_plan(plan))
        self.assertEqual([item["mood"] for item in plan["sections"]], ["wonder", "joy"])
        self.assertEqual(plan["audio_type"], "original_procedural_melodic_score")

    def test_is_deterministic_for_same_seed(self):
        self.assertEqual(create_music_plan(self.timeline, seed=42),
                         create_music_plan(self.timeline, seed=42))

    def test_seed_changes_motif(self):
        first = create_music_plan(self.timeline, seed=1)
        second = create_music_plan(self.timeline, seed=2)
        self.assertNotEqual(first["sections"][0]["motif_semitones"],
                            second["sections"][0]["motif_semitones"])

    def test_recognizes_french_joyful_adjectives(self):
        plan = create_music_plan([
            {"title": "Une scène joyeuse", "start_seconds": 0, "end_seconds": 2}
        ])
        self.assertEqual(plan["sections"][0]["mood"], "joy")

    def test_supports_manga_mode(self):
        plan = create_music_plan(self.timeline, art_mode="manga_animation")
        self.assertEqual(plan["art_mode"], "manga_animation")

    def test_rejects_invalid_timeline(self):
        with self.assertRaises(ValueError):
            create_music_plan([{"start_seconds": 1, "end_seconds": 2}])

    def test_rejects_invalid_art_mode(self):
        with self.assertRaises(ValueError):
            create_music_plan(self.timeline, art_mode="unknown")

    def test_validator_rejects_invalid_note(self):
        plan = create_music_plan(self.timeline)
        plan["sections"][0]["motif_semitones"][0] = 18
        with self.assertRaises(ValueError):
            validate_music_plan(plan)

    def test_writes_valid_wav_track(self):
        plan = create_music_plan(self.timeline)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "score.wav"
            result = create_music_track(path, plan)
            self.assertEqual(result["status"], "completed")
            with wave.open(str(path), "rb") as audio:
                self.assertEqual(audio.getframerate(), 22050)
                self.assertEqual(audio.getnchannels(), 1)
                self.assertAlmostEqual(audio.getnframes() / audio.getframerate(), 4, places=2)


if __name__ == "__main__":
    unittest.main()
