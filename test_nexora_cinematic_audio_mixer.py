import unittest
from nexora_cinematic_audio_mixer import validate_cinematic_mixer_plan, mixer_gain_expression


class MixerTests(unittest.TestCase):
    def plan(self):
        return {"module": "NEXORA CINEMATIC AUDIO MIXER", "version": "11.8",
                "has_narration": True,
                "bus_gains": {"ambience": 0.9, "music": 0.85, "effects": 0.9, "voice": 1.0}}

    def test_gains(self):
        self.assertEqual(mixer_gain_expression(self.plan(), "music"), "0.850")

    def test_invalid_gain(self):
        plan = self.plan()
        plan["bus_gains"]["music"] = float("nan")
        with self.assertRaises(ValueError):
            validate_cinematic_mixer_plan(plan)

    def test_unknown_bus(self):
        with self.assertRaises(ValueError):
            mixer_gain_expression(self.plan(), "unknown")


if __name__ == "__main__":
    unittest.main()
