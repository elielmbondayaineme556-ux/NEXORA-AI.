import unittest

from app import app


class TimelineApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_generate_returns_timeline_plan(self):
        response = self.client.post("/api/generate", json={
            "idea": "Une exploratrice découvre une cité lumineuse dans une forêt mystérieuse."
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        timeline = data["timeline_plan"]
        self.assertEqual(timeline["module"], "NEXORA TIMELINE ENGINE")
        self.assertEqual(timeline["version"], "9.3")
        self.assertEqual(timeline["total_duration_seconds"], data["render_manifest"]["duration_seconds"])
        self.assertEqual(len(timeline["scenes"]), data["plan"]["scene_count"])

    def test_generate_rejects_invalid_timeline_edit(self):
        response = self.client.post("/api/generate", json={
            "idea": "Une exploratrice découvre une cité lumineuse dans une forêt mystérieuse.",
            "timeline_edits": [{"index": 0, "duration_seconds": 99}]
        })
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
