import unittest
from nexora_cinematic_sound_polish import create_sound_polish_plan, build_sound_polish_filter


class SoundPolishTests(unittest.TestCase):
    def test_fades(self):
        plan = create_sound_polish_plan(4)
        self.assertEqual(plan["fade_seconds"], 0.02)
        self.assertIn("[limited]afade=", build_sound_polish_filter(plan))
        self.assertTrue(build_sound_polish_filter(plan).endswith("[aout]"))

    def test_short_duration(self):
        self.assertLessEqual(create_sound_polish_plan(0.01)["fade_seconds"], 0.0025)

    def test_invalid(self):
        for value in (0, -1, 26, float("nan"), True):
            with self.assertRaises(ValueError):
                create_sound_polish_plan(value)
        plan = create_sound_polish_plan(4)
        plan["fade_seconds"] = 1
        with self.assertRaises(ValueError):
            build_sound_polish_filter(plan)


if __name__ == "__main__":
    unittest.main()
