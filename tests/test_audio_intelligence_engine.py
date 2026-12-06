import unittest

from nexora_audio_intelligence_engine import (
    create_audio_intelligence_plan, validate_audio_intelligence_plan,
)


def report(**overrides):
    data = {
        "module": "NEXORA AUDIO WAVEFORM ANALYZER",
        "version": "10.2",
        "status": "waveform_measured",
        "format": "pcm",
        "sample_rate_hz": 22050,
        "channels": 2,
        "sample_width_bits": 16,
        "duration_seconds": 4.0,
        "sample_count": 176400,
        "peak_linear": 0.5,
        "peak_dbfs": -6.02,
        "rms_linear": 0.15,
        "rms_dbfs": -16.48,
        "dc_offset": 0.0,
        "clipped_sample_count": 0,
        "clipped_sample_ratio": 0.0,
        "clipping_threshold": 0.999,
        "warnings": [],
        "true_peak_measured": False,
        "method": "streaming_pcm_sample_analysis",
    }
    data.update(overrides)
    return data


class AudioIntelligenceEngineTests(unittest.TestCase):
    def test_reports_no_major_issue(self):
        plan = create_audio_intelligence_plan(report())
        self.assertTrue(validate_audio_intelligence_plan(plan))
        self.assertEqual(plan["status"], "analysis_complete")
        self.assertEqual(plan["suggested_master_gain"], 1.0)

    def test_detects_clipping_and_requires_new_export(self):
        plan = create_audio_intelligence_plan(report(
            peak_linear=1.0, peak_dbfs=0.0, clipped_sample_count=12,
            clipped_sample_ratio=12 / 176400, warnings=["sample_clipping_detected"]
        ))
        self.assertIn("sample_clipping_detected", plan["diagnostics"])
        self.assertTrue(plan["requires_rerender"])
        self.assertEqual(plan["suggested_master_gain"], 0.85)

    def test_warns_about_low_level_without_claiming_noise_reduction(self):
        plan = create_audio_intelligence_plan(report(
            peak_linear=0.01, peak_dbfs=-40.0, rms_linear=0.001,
            rms_dbfs=-60.0, warnings=["audio_level_very_low"]
        ))
        self.assertIn("audio_level_very_low", plan["diagnostics"])
        self.assertEqual(plan["suggested_master_gain"], 1.1)

    def test_detects_digital_silence_without_amplifying(self):
        plan = create_audio_intelligence_plan(report(
            peak_linear=0.0, peak_dbfs=-240.0, rms_linear=0.0,
            rms_dbfs=-240.0
        ))
        self.assertIn("digital_silence", plan["diagnostics"])
        self.assertEqual(plan["suggested_master_gain"], 1.0)
        self.assertFalse(plan["requires_rerender"])

    def test_detects_high_rms(self):
        plan = create_audio_intelligence_plan(report(
            peak_linear=0.7, peak_dbfs=-3.1, rms_linear=0.45,
            rms_dbfs=-6.94
        ))
        self.assertIn("audio_level_high", plan["diagnostics"])
        self.assertEqual(plan["suggested_master_gain"], 0.9)

    def test_detects_dc_offset(self):
        plan = create_audio_intelligence_plan(report(dc_offset=0.04))
        self.assertIn("dc_offset_above_recommended_range", plan["diagnostics"])
        self.assertTrue(plan["requires_rerender"])

    def test_unavailable_analysis_has_safe_fallback(self):
        plan = create_audio_intelligence_plan({
            "status": "unavailable", "true_peak_measured": False
        })
        self.assertTrue(validate_audio_intelligence_plan(plan))
        self.assertEqual(plan["status"], "analysis_unavailable")
        self.assertFalse(plan["waveform_measured"])

    def test_rejects_true_peak_claim(self):
        with self.assertRaises(ValueError):
            create_audio_intelligence_plan(report(true_peak_measured=True))

    def test_rejects_unbounded_report_values(self):
        with self.assertRaises(ValueError):
            create_audio_intelligence_plan(report(rms_linear=1.5))

    def test_validator_rejects_unbounded_gain(self):
        plan = create_audio_intelligence_plan(report())
        plan["suggested_master_gain"] = 3.0
        with self.assertRaises(ValueError):
            validate_audio_intelligence_plan(plan)


if __name__ == "__main__":
    unittest.main()
