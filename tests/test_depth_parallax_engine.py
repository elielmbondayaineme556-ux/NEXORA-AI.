import unittest
from PIL import Image, ImageDraw
from nexora_depth_parallax_engine import apply_depth_parallax, create_depth_parallax_plan, validate_depth_parallax_plan
class DepthParallaxTests(unittest.TestCase):
    def test_three_layers_and_validation(self):
        p=create_depth_parallax_plan({},0.5,{"offset_x":20,"scale":1.0})
        self.assertEqual([x["name"] for x in p["layers"]],["background","midground","foreground"])
        self.assertTrue(validate_depth_parallax_plan(p))
    def test_depth_factors_control_offsets(self):
        p=create_depth_parallax_plan({},0.5,{"offset_x":10,"scale":1.0})
        v=[abs(x["offset_x"]) for x in p["layers"]]
        self.assertLess(v[0],v[1]); self.assertLess(v[1],v[2])
    def test_offsets_bounded(self):
        p=create_depth_parallax_plan({},0.5,{"offset_x":80,"scale":1.0})
        self.assertTrue(all(-12 <= x["offset_x"] <= 12 for x in p["layers"]))
    def test_deterministic(self):
        args=({},0.35,{"offset_x":12,"scale":1.02})
        self.assertEqual(create_depth_parallax_plan(*args),create_depth_parallax_plan(*args))
    def test_progress_validation(self):
        with self.assertRaises(ValueError): create_depth_parallax_plan({},1.5)
    def test_render_pass_changes_frame(self):
        image=Image.new("RGB",(160,90),"black"); ImageDraw.Draw(image).rectangle((30,0,60,89),fill="white")
        p=create_depth_parallax_plan({},0.5,{"offset_x":18,"scale":1.0})
        output=apply_depth_parallax(image,p)
        self.assertEqual(output.size,image.size); self.assertNotEqual(list(output.getdata()),list(image.getdata()))
    def test_invalid_plan(self):
        p=create_depth_parallax_plan({},0.5); p["layers"][0]["offset_x"]=99
        self.assertFalse(validate_depth_parallax_plan(p))
        with self.assertRaises(ValueError): apply_depth_parallax(Image.new("RGB",(10,10)),p)
if __name__ == "__main__": unittest.main()