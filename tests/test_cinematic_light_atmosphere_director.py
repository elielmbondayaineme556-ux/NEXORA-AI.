import unittest

from nexora_lighting_engine import get_scene_lighting_plan
from nexora_atmosphere_engine import get_scene_atmosphere_plan
from nexora_cinematic_light_atmosphere_director import (
    create_cinematic_light_atmosphere_plan,
    validate_cinematic_light_atmosphere_plan,
)


class CinematicLightAtmosphereDirectorTests(unittest.TestCase):
    def _plan(self, scene, progress=0.5):
        return create_cinematic_light_atmosphere_plan(
            scene, get_scene_lighting_plan(scene, progress),
            get_scene_atmosphere_plan(scene, progress), progress,
        )

    def test_detects_story_mood(self):
        self.assertEqual(self._plan({"story_beat": "Un secret mystérieux"} )["mood"], "mystery")
        self.assertEqual(self._plan({"story_beat": "A dramatic confrontation"})["mood"], "dramatic")

    def test_warm_and_hopeful_moods(self):
        self.assertEqual(self._plan({"visual_prompt": "sunset over the sea"})["mood"], "warm")
        self.assertEqual(self._plan({"description": "Un moment d'espoir"})["mood"], "hopeful")

    def test_balanced_fallback(self):
        plan = self._plan({"title": "A quiet walk"})
        self.assertEqual(plan["mood"], "balanced")
        self.assertTrue(validate_cinematic_light_atmosphere_plan(plan))

    def test_deterministic(self):
        scene = {"title": "Mystery in the city"}
        self.assertEqual(self._plan(scene), self._plan(scene))

    def test_progress_is_bounded(self):
        self.assertEqual(self._plan({}, -5)["progress"], 0.0)
        self.assertEqual(self._plan({}, 5)["progress"], 1.0)

    def test_invalid_plan_is_rejected(self):
        plan = self._plan({"title": "quiet"})
        plan["light_factor"] = 9
        self.assertFalse(validate_cinematic_light_atmosphere_plan(plan))

    def test_non_object_input_is_rejected(self):
        with self.assertRaises(TypeError):
            create_cinematic_light_atmosphere_plan([], {}, {})


if __name__ == "__main__":
    unittest.main()
