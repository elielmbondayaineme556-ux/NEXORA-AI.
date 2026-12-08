import unittest

from app import app


class MobileFoundationTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_mobile_page_is_available(self):
        response = self.client.get("/mobile")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"NEXORA AI", response.data)
        self.assertIn(b"V10.4", response.data)
        self.assertIn(b"system-status", response.data)
        self.assertIn(b"checkSystem", response.data)
        self.assertIn(b"Description visuelle", response.data)
        self.assertIn(b"scene_edits", response.data)
        self.assertIn(b"timeline_edits", response.data)
        self.assertIn(b"transition_to_next", response.data)
        self.assertIn("Diagnostic audio · V10.4".encode("utf-8"), response.data)
        self.assertIn(b"showAudioDiagnostics", response.data)
        self.assertIn(b"audio_intelligence", response.data)
        self.assertIn(b"audio-diagnostic-recommendations", response.data)
        self.assertIn(b"audio-diagnostics", response.data)
        self.assertIn(b"showAudioDiagnostics", response.data)
        self.assertIn(b"Diagnostic audio", response.data)
        self.assertIn("Durée (secondes".encode("utf-8"), response.data)
        self.assertIn(b"viewport", response.data)

    def test_health_reports_app_and_engine_versions(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["version"], "10.4")
        self.assertEqual(data["engine_version"], "8.9")
        self.assertEqual(data["local_renderer"]["can_render_video"], True)


if __name__ == "__main__":
    unittest.main()
