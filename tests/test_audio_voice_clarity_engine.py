import unittest
from nexora_audio_voice_clarity_engine import (
    create_voice_clarity_plan, validate_voice_clarity_plan, build_voice_clarity_filter)


class VoiceClarityTests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(validate_voice_clarity_plan(create_voice_clarity_plan(2)))

    def test_filter(self):
        f = build_voice_clarity_filter(create_voice_clarity_plan(2))
        self.assertIn("highpass=f=80", f)
        self.assertIn("equalizer=", f)
        self.assertIn("afade=t=out", f)

    def test_invalid_duration(self):
        for value in (0, -1, 26, float("nan"), True, None):
            with self.assertRaises(ValueError):
                create_voice_clarity_plan(value)

    def test_short_fade(self):
        p = create_voice_clarity_plan(0.04)
        self.assertAlmostEqual(p["fade_seconds"], 0.01)

    def test_modified_plan_rejected(self):
        p = create_voice_clarity_plan(2)
        p["presence_db"] = 100
        with self.assertRaises(ValueError):
            validate_voice_clarity_plan(p)

    def test_deterministic(self):
        self.assertEqual(create_voice_clarity_plan(3), create_voice_clarity_plan(3))
