import unittest
from nexora_audio_auto_mix_engine import *
from nexora_audio_master_engine import create_audio_master_plan


class AutoMixTests(unittest.TestCase):
    def setUp(self):
        self.master = create_audio_master_plan(
            {"module":"NEXORA SOUND DESIGN ENGINE","total_duration_seconds":2,
             "tracks":[{"start_seconds":0,"end_seconds":2,"ambient_gain":0.1}]},
            {"module":"NEXORA SOUND EFFECTS ENGINE","duration_seconds":2,"events":[]})

    def test_plan(self):
        p = create_audio_auto_mix_plan(self.master)
        self.assertTrue(validate_audio_auto_mix_plan(p))
        self.assertEqual(p, create_audio_auto_mix_plan(self.master))

    def test_filter(self):
        f = build_audio_auto_mix_filter(create_audio_auto_mix_plan(self.master))
        self.assertIn("volume=0.950", f)
        self.assertIn("level=0:latency=1", f)
        self.assertTrue(f.endswith("[aout]"))

    def test_invalid_master(self):
        with self.assertRaises(ValueError):
            create_audio_auto_mix_plan({})

    def test_invalid_gain(self):
        p = create_audio_auto_mix_plan(self.master)
        for v in (float("nan"), -1, 2, True):
            with self.assertRaises(ValueError):
                validate_audio_auto_mix_plan(dict(p, master_gain=v))

    def test_invalid_limiter(self):
        p = create_audio_auto_mix_plan(self.master)
        with self.assertRaises(ValueError):
            validate_audio_auto_mix_plan(dict(p, limiter=1.0))

    def test_no_loudness_claim(self):
        p = create_audio_auto_mix_plan(self.master)
        with self.assertRaises(ValueError):
            validate_audio_auto_mix_plan(dict(p, automatic_loudness_normalization=True))
