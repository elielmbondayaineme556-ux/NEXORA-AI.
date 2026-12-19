import unittest
from nexora_audio_scene_bridge import create_audio_scene_bridge_plan, build_scene_bridge_expression


class SceneBridgeTests(unittest.TestCase):
    def engine(self, same=False):
        return {"module": "NEXORA CINEMATIC AUDIO ENGINE", "version": "11.0",
                "art_mode": "cinema_realiste", "duration_seconds": 4,
                "cues": [
                    {"scene": i+1, "start_seconds": i*2, "end_seconds": (i+1)*2,
                     "fade_seconds": 0.2, "mood": "calm", "transition": "cut",
                     "music_cue": "a" if same or i == 0 else "b",
                     "ambience_profile": "room" if same or i == 0 else "outdoor",
                     "effects_count": 0, "narration_count": 0}
                    for i in range(2)]}

    def test_changed_cues(self):
        plan = create_audio_scene_bridge_plan(self.engine())
        self.assertEqual(len(plan["bridges"]), 1)
        self.assertEqual(plan["bridges"][0]["time"], 2)
        for track in ("music", "ambience"):
            self.assertIn("cos", build_scene_bridge_expression(plan, track))

    def test_same_cues(self):
        plan = create_audio_scene_bridge_plan(self.engine(True))
        self.assertEqual(build_scene_bridge_expression(plan, "music"), "1")

    def test_invalid(self):
        plan = create_audio_scene_bridge_plan(self.engine())
        plan["bridges"][0]["width"] = -1
        with self.assertRaises(ValueError):
            build_scene_bridge_expression(plan, "music")


if __name__ == "__main__":
    unittest.main()
