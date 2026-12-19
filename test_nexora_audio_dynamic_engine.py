import unittest
from nexora_audio_dynamic_engine import (
    create_audio_dynamic_plan, validate_audio_dynamic_plan,
    build_audio_dynamic_expression,
)


class AudioDynamicTests(unittest.TestCase):
    def setUp(self):
        self.engine = {
            "module": "NEXORA CINEMATIC AUDIO ENGINE", "version": "11.0",
            "art_mode": "cinema_realiste", "duration_seconds": 4,
            "cues": [
                {"scene": 1, "start_seconds": 0, "end_seconds": 2,
                 "fade_seconds": 0.2, "effects_count": 0, "narration_count": 0},
                {"scene": 2, "start_seconds": 2, "end_seconds": 4,
                 "fade_seconds": 0.2, "effects_count": 0, "narration_count": 0},
            ],
        }
        self.scenes = [{"title": "Combat"}, {"title": "Forêt calme"}]

    def test_scene_dynamics(self):
        plan = create_audio_dynamic_plan(self.engine, self.scenes)
        self.assertGreater(plan["cues"][0]["depth"], plan["cues"][1]["depth"])
        self.assertTrue(validate_audio_dynamic_plan(plan))
        self.assertIn("sin(PI", build_audio_dynamic_expression(plan))

    def test_invalid_timeline(self):
        with self.assertRaises(ValueError):
            create_audio_dynamic_plan(self.engine, self.scenes[:1])
        plan = create_audio_dynamic_plan(self.engine, self.scenes)
        plan["cues"][0]["depth"] = float("nan")
        with self.assertRaises(ValueError):
            validate_audio_dynamic_plan(plan)


if __name__ == "__main__":
    unittest.main()
