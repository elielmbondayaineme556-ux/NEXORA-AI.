import unittest
from nexora_action_camera_v133 import create_action_plan, refine_action_camera

class ActionCameraTests(unittest.TestCase):
    def test_intensity(self):
        self.assertGreater(create_action_plan({"action": "course"})["intensity"],
                           create_action_plan({"action": "repos"})["intensity"])

    def test_edges(self):
        t = {"offset_y": 0}
        p = create_action_plan({"action": "course"})
        self.assertEqual(refine_action_camera(t, p, 0)["offset_y"], 0)
        self.assertAlmostEqual(refine_action_camera(t, p, 1)["offset_y"], 0)
        self.assertGreater(refine_action_camera(t, p, 0.5)["offset_y"], 0)
        self.assertEqual(t["offset_y"], 0)

if __name__ == "__main__":
    unittest.main()
