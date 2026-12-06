import unittest
from nexora_cinematic_composition_engine import create_cinematic_composition_plan, validate_cinematic_composition_plan

class CinematicCompositionTests(unittest.TestCase):
    def setUp(self): self.base={"layout":"balanced","shot_scale":"medium","subject_anchor":[145,160],"safe_text_bounds":[24,205,616,336]}
    def test_single_subject_plan_is_valid(self):
        p=create_cinematic_composition_plan({},self.base)
        self.assertTrue(validate_cinematic_composition_plan(p)); self.assertEqual(p["subject_balance"],"single_subject")
    def test_wide_scene_prioritizes_environment(self):
        p=create_cinematic_composition_plan({"visual_prompt":"plan large panorama"},self.base)
        self.assertEqual(p["framing"],"environment_first"); self.assertEqual(p["subject_anchor"][0],320)
    def test_closeup_prioritizes_face(self):
        p=create_cinematic_composition_plan({"description":"portrait gros plan"},self.base)
        self.assertEqual(p["framing"],"face_first")
    def test_cast_changes_spacing_profile(self):
        self.assertEqual(create_cinematic_composition_plan({},self.base,cast_count=2)["spacing_profile"],"paired")
        self.assertEqual(create_cinematic_composition_plan({},self.base,cast_count=4)["subject_balance"],"group")
    def test_anchor_is_bounded(self):
        base=dict(self.base); base["subject_anchor"]=[999,-50]
        p=create_cinematic_composition_plan({},base)
        self.assertTrue(70<=p["subject_anchor"][0]<=570); self.assertTrue(85<=p["subject_anchor"][1]<=195)
    def test_invalid_cast_count(self):
        with self.assertRaises(ValueError): create_cinematic_composition_plan({},self.base,cast_count=9)
    def test_invalid_plan_rejected(self):
        p=create_cinematic_composition_plan({},self.base); p["subject_anchor"][0]=999
        self.assertFalse(validate_cinematic_composition_plan(p))

if __name__=="__main__": unittest.main()