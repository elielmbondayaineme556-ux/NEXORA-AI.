import unittest

from nexora_environment_attention_timing_engine import (
    get_environment_attention_timing_plan,
    validate_environment_attention_timing_plan,
)


class EnvironmentAttentionTimingEngineTests(unittest.TestCase):
    def test_attention_progresses_through_performance_stages(self):
        expected = [
            (0.1, "anticipation"), (0.3, "orientation"),
            (0.6, "observation"), (0.9, "release"),
        ]
        for progress, stage in expected:
            plan = get_environment_attention_timing_plan("fenêtre", progress)
            self.assertEqual(plan["stage"], stage)
            self.assertTrue(validate_environment_attention_timing_plan(plan))

    def test_attention_envelope_is_bounded_and_releases_to_zero(self):
        plan = get_environment_attention_timing_plan("paysage", 1.0, 0.8)
        self.assertEqual(plan["effective_intensity"], 0.0)
        self.assertLessEqual(plan["attention_envelope"], 1.0)

    def test_missing_target_is_inactive(self):
        plan = get_environment_attention_timing_plan(None, 0.5)
        self.assertEqual(plan["stage"], "inactive")
        self.assertEqual(plan["effective_intensity"], 0.0)

    def test_intensity_is_clamped(self):
        plan = get_environment_attention_timing_plan("porte", 0.5, 5.0)
        self.assertEqual(plan["effective_intensity"], 1.0)

    def test_invalid_values_are_rejected(self):
        with self.assertRaises(ValueError):
            get_environment_attention_timing_plan("porte", float("nan"))
        with self.assertRaises(ValueError):
            get_environment_attention_timing_plan("porte", 0.5, float("inf"))
        broken = get_environment_attention_timing_plan("porte", 0.5)
        broken["effective_intensity"] = 1.5
        self.assertFalse(validate_environment_attention_timing_plan(broken))


if __name__ == "__main__":
    unittest.main()
