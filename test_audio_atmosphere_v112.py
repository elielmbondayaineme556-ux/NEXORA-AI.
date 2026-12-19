import unittest
import tempfile
import wave
from pathlib import Path
from nexora_audio_atmosphere_engine import create_atmosphere_plan, apply_atmosphere

class AtmosphereTests(unittest.TestCase):
    def test_profiles_and_invalid_timeline(self):
        scenes = [{"start_seconds": 0, "end_seconds": 1, "title": "Pluie en ville"},
                  {"start_seconds": 1, "end_seconds": 2, "title": "Forêt"}]
        plan = create_atmosphere_plan(scenes, ["city", "nature"])
        self.assertEqual([c["profile"] for c in plan["cues"]], ["rain", "forest"])
        with self.assertRaises(ValueError):
            create_atmosphere_plan(scenes, ["city"])
        with self.assertRaises(ValueError):
            create_atmosphere_plan([{"start_seconds": 1, "end_seconds": 2}], ["city"])

    def test_wav_output(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ambient.wav"
            with wave.open(str(path), "wb") as f:
                f.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
                f.writeframes(bytes(44100))
            plan = create_atmosphere_plan([{"start_seconds": 0, "end_seconds": 1,
                                            "title": "Orage"}], ["city"])
            result = apply_atmosphere(path, plan)
            self.assertEqual(result["profiles"], ["storm"])
            with wave.open(str(path), "rb") as f:
                self.assertEqual(f.getnframes(), 22050)
                self.assertNotEqual(f.readframes(22050), bytes(44100))

if __name__ == "__main__":
    unittest.main()
