import math
import os
import struct
import tempfile
import unittest
import wave

from nexora_audio_waveform_analyzer import analyze_wav_file, validate_waveform_report


class AudioWaveformAnalyzerTests(unittest.TestCase):
    def make_wav(self, samples, width=2, channels=1, rate=22050):
        handle = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        handle.close()
        with wave.open(handle.name, "wb") as audio:
            audio.setnchannels(channels)
            audio.setsampwidth(width)
            audio.setframerate(rate)
            if width == 1:
                payload = bytes(max(0, min(255, int(value) + 128)) for value in samples)
            elif width == 2:
                payload = b"".join(struct.pack("<h", int(value)) for value in samples)
            elif width == 3:
                payload = b"".join(
                    int(value).to_bytes(3, "little", signed=True) for value in samples
                )
            else:
                payload = b"".join(struct.pack("<i", int(value)) for value in samples)
            audio.writeframes(payload)
        self.addCleanup(lambda: os.path.exists(handle.name) and os.unlink(handle.name))
        return handle.name

    def test_measures_pcm_peak_rms_and_duration(self):
        path = self.make_wav([0, 16384, -16384, 0] * 100)
        report = analyze_wav_file(path)
        self.assertEqual(report["sample_rate_hz"], 22050)
        self.assertEqual(report["sample_count"], 400)
        self.assertAlmostEqual(report["peak_linear"], 0.5, places=3)
        self.assertAlmostEqual(report["rms_linear"], math.sqrt(0.125), places=3)
        self.assertTrue(validate_waveform_report(report))

    def test_detects_clipped_samples(self):
        path = self.make_wav([32767, -32768, 0, 100])
        report = analyze_wav_file(path)
        self.assertEqual(report["clipped_sample_count"], 2)
        self.assertIn("sample_clipping_detected", report["warnings"])

    def test_detects_very_low_audio_level(self):
        path = self.make_wav([0] * 100)
        report = analyze_wav_file(path)
        self.assertIn("audio_level_very_low", report["warnings"])
        self.assertEqual(report["rms_dbfs"], -240.0)

    def test_supports_stereo_pcm(self):
        path = self.make_wav([1000, -1000, 2000, -2000], channels=2)
        report = analyze_wav_file(path)
        self.assertEqual(report["channels"], 2)
        self.assertEqual(report["sample_count"], 4)

    def test_supports_24_bit_pcm(self):
        path = self.make_wav([0, 4194304, -4194304], width=3)
        report = analyze_wav_file(path)
        self.assertEqual(report["sample_width_bits"], 24)
        self.assertAlmostEqual(report["peak_linear"], 0.5, places=3)

    def test_supports_unsigned_8_bit_pcm(self):
        path = self.make_wav([0, 64, -64], width=1)
        report = analyze_wav_file(path)
        self.assertEqual(report["sample_width_bits"], 8)
        self.assertAlmostEqual(report["peak_linear"], 0.5, places=2)

    def test_rejects_empty_or_invalid_file(self):
        with self.assertRaises(ValueError):
            analyze_wav_file("missing-nexora-audio.wav")

    def test_rejects_report_with_true_peak_claim(self):
        path = self.make_wav([0, 1000, -1000])
        report = analyze_wav_file(path)
        report["true_peak_measured"] = True
        with self.assertRaises(ValueError):
            validate_waveform_report(report)


if __name__ == "__main__":
    unittest.main()
