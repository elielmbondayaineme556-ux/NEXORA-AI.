import unittest
from nexora_sound_design_engine import create_sound_design_plan
from nexora_sound_effects_engine import create_sound_effects_plan
from nexora_audio_master_engine import create_audio_master_plan
from nexora_dialogue_music_balance_engine import (
    create_dialogue_music_balance_plan, validate_dialogue_music_balance_plan,
    build_dialogue_music_balance_expression,
)


class DialogueMusicBalanceTests(unittest.TestCase):
    def plan(self, segments=None):
        timeline = [{"title": "Une scène", "start_seconds": 0, "end_seconds": 5}]
        master = create_audio_master_plan(create_sound_design_plan(timeline),
            create_sound_effects_plan(timeline), segments)
        return create_dialogue_music_balance_plan(master)

    def test_no_voice(self):
        self.assertEqual(build_dialogue_music_balance_expression(self.plan()), "1")

    def test_voice_envelope(self):
        plan = self.plan([{"start_seconds": 1, "end_seconds": 2}])
        self.assertTrue(validate_dialogue_music_balance_plan(plan))
        expr = build_dialogue_music_balance_expression(plan)
        self.assertIn("0.8", expr)
        self.assertIn("0.12", expr)
        self.assertIn("0.25", expr)

    def test_invalid_gain(self):
        plan = self.plan()
        plan["speech_gain"] = 2
        with self.assertRaises(ValueError):
            validate_dialogue_music_balance_plan(plan)

    def test_invalid_interval(self):
        plan = self.plan()
        plan["intervals"] = [{"start_seconds": 3, "end_seconds": 2}]
        with self.assertRaises(ValueError):
            build_dialogue_music_balance_expression(plan)

    def test_multiple_intervals(self):
        plan = self.plan([{"start_seconds": 1, "end_seconds": 2},
                          {"start_seconds": 3, "end_seconds": 4}])
        self.assertEqual(len(plan["intervals"]), 2)
        self.assertIn("min(min(", build_dialogue_music_balance_expression(plan))
