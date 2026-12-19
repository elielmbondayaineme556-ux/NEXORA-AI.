"""Regression tests for V11.2 procedural audio atmosphere."""
import tempfile
import unittest
import wave
from pathlib import Path
from nexora_audio_atmosphere_engine import create_atmosphere_plan, apply_atmosphere, select_profile
from nexora_audio import create_ambient_track


class AtmosphereTests(unittest.TestCase):
    def test_profiles(self):
        self.assertEqual(select_profile({"title": "Orage en ville"}, "city"), "storm")
        self.assertEqual(select_profile({"title": "Pluie"}, "nature"), "rain")
        self.assertEqual(select_profile({}, "nature"), "forest")
        self.assertEqual(select_profile({}, "unknown"), "neutral")

    def test_invalid_timeline(self):
        with self.assertRaises(ValueError):
            create_atmosphere_plan([{"start_seconds": 1, "end_seconds": 2}], ["city"])

    def test_wav_preserves_duration_and_is_deterministic(self):
        timeline = [{"start_seconds": 0, "end_seconds": 0.5},
                    {"start_seconds": 0.5, "end_seconds": 1}]
        plan = create_atmosphere_plan(timeline, ["nature", "city"])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "ambient.wav"
            results = []
            for _ in range(2):
                create_ambient_track(path, 1)
                apply_atmosphere(path, plan)
                with wave.open(str(path), "rb") as f:
                    self.assertEqual(f.getnchannels(), 1)
                    self.assertEqual(f.getnframes(), f.getframerate())
                    results.append(f.readframes(f.getnframes()))
            self.assertEqual(results[0], results[1])

    def test_duration_mismatch(self):
        plan = create_atmosphere_plan([{"start_seconds": 0, "end_seconds": 2}], ["city"])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "ambient.wav"
            create_ambient_track(path, 1)
            with self.assertRaises(ValueError):
                apply_atmosphere(path, plan)


if __name__ == "__main__":
    unittest.main()
