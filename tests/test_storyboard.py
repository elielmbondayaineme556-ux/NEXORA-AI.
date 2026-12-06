import unittest
from PIL import Image, ImageDraw
import tempfile
import wave
from pathlib import Path

from nexora_brain import analyze_idea
from nexora_prompt_intelligence import analyze_prompt, enrich_scenes
from nexora_story_generator import generate_story
from nexora_memory_engine import create_story_memory, apply_story_memory
from nexora_world_engine import build_world, apply_world_to_scenes
from nexora_asset_engine import build_asset_catalog, apply_asset_catalog_to_scenes
from nexora_scene import create_scene_plan
from nexora_motion import create_motion_plan
from nexora_render import create_render_manifest
from nexora_engine import get_engine_status, prepare_engine_job
from nexora_video_core import evaluate_video_route, list_video_routes
from nexora_video_renderer import render_manifest_to_mp4, _make_frame, _apply_scene_fade, _scene_theme, _draw_catalog_assets
from nexora_audio import create_ambient_track
from nexora_voice import create_narration_script
from nexora_speech_engine import get_speech_engine_status, synthesize_narration
from nexora_director_engine import create_director_plan, validate_director_plan
from unittest.mock import patch


class NexoraStoryboardTests(unittest.TestCase):
    def setUp(self):
        concept = analyze_idea(
            "Une exploratrice arrive sur une planète inconnue. "
            "Elle découvre une cité lumineuse au loin."
        )
        self.plan = create_scene_plan(concept)
        self.motion = create_motion_plan(self.plan["scenes"])

    def test_rejects_empty_or_too_short_idea(self):
        with self.assertRaises(ValueError):
            analyze_idea("   ")

    def test_rejects_non_text_input(self):
        with self.assertRaises(TypeError):
            analyze_idea(None)

    def test_builds_scene_plan_from_two_story_beats(self):
        self.assertEqual(self.plan["scene_count"], 2)
        self.assertEqual(len(self.plan["scenes"]), 2)
        self.assertEqual(self.plan["status"], "storyboard_only")
        self.assertGreater(self.plan["total_duration_seconds"], 0)

    def test_builds_motion_plan_for_each_scene(self):
        self.assertEqual(len(self.motion), len(self.plan["scenes"]))
        self.assertEqual(self.motion[0]["scene"], 1)
        self.assertTrue(self.motion[0]["camera_motion"])

    def test_builds_chronological_render_manifest(self):
        manifest = create_render_manifest(self.plan, self.motion)
        self.assertEqual(manifest["render_status"], "not_rendered")
        self.assertEqual(manifest["scene_count"], 2)
        self.assertEqual(manifest["timeline"][0]["start_seconds"], 0)
        self.assertEqual(manifest["timeline"][0]["end_seconds"], 5)
        self.assertEqual(manifest["timeline"][1]["start_seconds"], 5)
        self.assertEqual(manifest["duration_seconds"], 10)
        self.assertIsNone(manifest["output"]["file"])

    def test_rejects_motion_count_mismatch(self):
        with self.assertRaises(ValueError):
            create_render_manifest(self.plan, self.motion[:1])

    def test_rejects_unsupported_output_format(self):
        with self.assertRaises(ValueError):
            create_render_manifest(self.plan, self.motion, output_format="avi")

    def test_engine_prepares_job_without_claiming_to_render(self):
        manifest = create_render_manifest(self.plan, self.motion)
        job = prepare_engine_job(manifest)
        self.assertEqual(job["job_status"], "prepared_waiting_for_provider")
        self.assertEqual(job["scene_count"], 2)
        self.assertEqual(job["scenes"][0]["start_seconds"], 0)
        self.assertFalse(job["engine"]["can_render_video"])

    def test_engine_status_does_not_expose_provider_credentials(self):
        status = get_engine_status()
        self.assertEqual(status["state"], "unconfigured")
        self.assertIsNone(status["provider"])
        self.assertNotIn("api_key", status)

    def test_engine_rejects_invalid_timeline(self):
        manifest = create_render_manifest(self.plan, self.motion)
        manifest["timeline"][1]["start_seconds"] = 99
        with self.assertRaises(ValueError):
            prepare_engine_job(manifest)

    def test_engine_rejects_wrong_project(self):
        manifest = create_render_manifest(self.plan, self.motion)
        manifest["project"] = "OTHER"
        with self.assertRaises(ValueError):
            prepare_engine_job(manifest)

    def test_video_core_recommends_prototype_for_zero_budget(self):
        result = evaluate_video_route(device_ram_gb=2, budget_usd=0)
        self.assertEqual(result["recommended_route"], "prototype_only")
        self.assertFalse(result["local_video_generation_feasible"])
        self.assertFalse(result["generation_started"])

    def test_video_core_lists_research_routes(self):
        routes = list_video_routes()
        self.assertIn("wan22_cloud", [route["id"] for route in routes])
        self.assertIn("hosted_video_api", [route["id"] for route in routes])

    def test_video_core_rejects_invalid_budget(self):
        with self.assertRaises(ValueError):
            evaluate_video_route(device_ram_gb=2, budget_usd=-1)

    def test_video_core_rejects_invalid_ram(self):
        with self.assertRaises(ValueError):
            evaluate_video_route(device_ram_gb=0, budget_usd=0)

    def test_video_renderer_rejects_wrong_project(self):
        manifest = create_render_manifest(self.plan, self.motion)
        manifest["project"] = "OTHER"
        with self.assertRaises(ValueError):
            render_manifest_to_mp4(manifest, "unused.mp4")

    def test_video_renderer_rejects_duration_over_limit(self):
        manifest = create_render_manifest(self.plan, self.motion)
        manifest["duration_seconds"] = 26
        with self.assertRaises(ValueError):
            render_manifest_to_mp4(manifest, "unused.mp4")

    def test_video_renderer_requires_mp4(self):
        manifest = create_render_manifest(self.plan, self.motion, output_format="webm")
        with self.assertRaises(ValueError):
            render_manifest_to_mp4(manifest, "unused.mp4")

    def test_video_renderer_creates_a_real_mp4_file(self):
        manifest = create_render_manifest(self.plan, self.motion)
        manifest["timeline"] = [dict(manifest["timeline"][0])]
        manifest["timeline"][0]["start_seconds"] = 0
        manifest["timeline"][0]["end_seconds"] = 1
        manifest["duration_seconds"] = 1
        manifest["scene_count"] = 1

        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "nexora-test.mp4"
            result = render_manifest_to_mp4(manifest, output_path)
            self.assertTrue(output_path.exists())
            self.assertGreater(output_path.stat().st_size, 0)
            self.assertEqual(result["render_status"], "completed")
            self.assertEqual(result["video_type"], "procedural_motion_graphics")
            self.assertEqual(result["duration_seconds"], 1)
            self.assertEqual(result["director"]["module"], "NEXORA DIRECTOR")
            self.assertTrue(validate_director_plan(result["director"]))
            self.assertEqual(result["audio"]["audio_status"], "completed")
            self.assertEqual(result["audio"]["audio_type"], "original_procedural_ambient_tone")


    def test_audio_module_creates_a_valid_wav_track(self):
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "ambience.wav"
            result = create_ambient_track(output_path, 1, style="cosmic")
            self.assertTrue(output_path.exists())
            self.assertEqual(result["audio_status"], "completed")
            with wave.open(str(output_path), "rb") as wav_file:
                self.assertEqual(wav_file.getframerate(), 22050)
                self.assertEqual(wav_file.getnchannels(), 1)
                self.assertAlmostEqual(wav_file.getnframes() / wav_file.getframerate(), 1, places=2)

    def test_audio_module_rejects_unknown_style(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                create_ambient_track(Path(directory) / "bad.wav", 1, style="unknown")


    def test_voice_module_creates_timed_narration_script(self):
        result = create_narration_script(self.plan["scenes"])
        self.assertEqual(result["module"], "NEXORA VOICE")
        self.assertEqual(result["status"], "script_ready_audio_not_generated")
        self.assertEqual(result["scene_count"], len(self.plan["scenes"]))
        self.assertTrue(result["full_text"])
        self.assertEqual(result["narration"][0]["start_seconds"], 0)

    def test_voice_module_rejects_invalid_scene_list(self):
        with self.assertRaises(ValueError):
            create_narration_script([])

    def test_voice_module_rejects_invalid_speech_rate(self):
        with self.assertRaises(ValueError):
            create_narration_script(self.plan["scenes"], words_per_minute=20)


    def test_speech_engine_reports_unavailable_without_local_binary(self):
        with patch("nexora_speech_engine.shutil.which", return_value=None):
            status = get_speech_engine_status()
        self.assertEqual(status["module"], "NEXORA SPEECH")
        self.assertEqual(status["state"], "unavailable")
        self.assertFalse(status["can_synthesize_speech"])
        self.assertIsNone(status["engine"])

    def test_speech_engine_detects_espeak_ng(self):
        with patch("nexora_speech_engine.shutil.which", side_effect=lambda name: "/usr/bin/espeak-ng" if name == "espeak-ng" else None):
            status = get_speech_engine_status()
        self.assertEqual(status["state"], "available")
        self.assertEqual(status["engine"], "espeak-ng")
        self.assertTrue(status["can_synthesize_speech"])

    def test_speech_synthesis_returns_unavailable_without_engine(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch("nexora_speech_engine.shutil.which", return_value=None):
                result = synthesize_narration("Bonjour, bienvenue.", Path(directory) / "voice.wav")
        self.assertEqual(result["speech_status"], "unavailable")
        self.assertIsNone(result["file"])

    def test_speech_synthesis_validates_text(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                synthesize_narration("   ", Path(directory) / "voice.wav")
            with self.assertRaises(TypeError):
                synthesize_narration(None, Path(directory) / "voice.wav")

    def test_video_renderer_places_narration_on_scene_timeline(self):
        manifest = create_render_manifest(self.plan, self.motion)
        manifest["timeline"] = [dict(manifest["timeline"][0])]
        manifest["timeline"][0]["start_seconds"] = 0
        manifest["timeline"][0]["end_seconds"] = 1
        manifest["duration_seconds"] = 1
        manifest["scene_count"] = 1

        def fake_synthesis(text, output_path):
            with wave.open(str(output_path), "wb") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(22050)
                wav_file.writeframes(b"\\x00\\x00" * 22050)
            return {"speech_status": "completed", "engine": "test-voice",
                    "file": Path(output_path).name, "note": "test"}

        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "timed-voice.mp4"
            with patch("nexora_video_renderer.synthesize_narration", side_effect=fake_synthesis):
                result = render_manifest_to_mp4(
                    manifest, output_path,
                    narration_segments=[{
                        "scene": 1, "start_seconds": 0.25,
                        "end_seconds": 0.75, "text": "Bonjour."
                    }]
                )
            self.assertTrue(output_path.exists())
            self.assertEqual(result["speech"]["speech_status"], "completed")
            self.assertEqual(result["speech"]["segments_completed"], 1)
            self.assertEqual(result["speech"]["segments"][0]["start_seconds"], 0.25)
            sync = result["audio_timeline_sync"]
            self.assertEqual(sync["version"], "9.4")
            self.assertEqual(sync["narration_segments"][0]["start_frame"], 3)
            self.assertTrue(sync["scene_tracks"])
            sound = result["sound_design"]
            self.assertEqual(sound["version"], "9.5")
            self.assertEqual(sound["tracks"][0]["scene"], 1)
            self.assertTrue(sound["tracks"][0]["ambient_gain"] <= 0.25)
            effects = result["sound_effects"]
            self.assertEqual(effects["version"], "9.6")
            self.assertEqual(result["sound_effects_audio"]["status"], "completed")

    def test_video_renderer_rejects_invalid_narration_segment(self):
        manifest = create_render_manifest(self.plan, self.motion)
        manifest["timeline"] = [dict(manifest["timeline"][0])]
        manifest["timeline"][0]["start_seconds"] = 0
        manifest["timeline"][0]["end_seconds"] = 1
        manifest["duration_seconds"] = 1
        manifest["scene_count"] = 1
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                render_manifest_to_mp4(
                    manifest, Path(directory) / "invalid-voice.mp4",
                    narration_segments=[{
                        "scene": 1, "start_seconds": 2,
                        "end_seconds": 3, "text": "Trop tard."
                    }]
                )

    def test_character_engine_keeps_profile_consistent_across_scenes(self):
        from nexora_character_engine import create_character_profile
        scenes = [
            {"title": "Introduction", "story_beat": "Une exploratrice arrive."},
            {"title": "Découverte", "story_beat": "L'exploratrice avance vers la cité."},
        ]
        profile = create_character_profile(scenes)
        self.assertEqual(profile["archetype"], "explorer")
        self.assertEqual(profile["consistency"], "same_profile_all_scenes")
        self.assertEqual(profile, create_character_profile(scenes))

    def test_character_engine_detects_robot_and_draws_character(self):
        from nexora_character_engine import create_character_profile, draw_character
        robot = create_character_profile([{"story_beat": "Un robot accompagne l'équipe."}])
        self.assertEqual(robot["archetype"], "robot")
        image = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        draw_character(ImageDraw.Draw(image, "RGBA"), robot, 60, 65)
        self.assertIsNotNone(image.getbbox())

    def test_character_studio_customizes_color_and_accessory(self):
        from nexora_character_engine import create_character_profile
        profile = create_character_profile([
            {"story_beat": "Une exploratrice en combinaison bleue avec un sac à dos."}
        ])
        self.assertEqual(profile["color_name"], "bleu")
        self.assertEqual(profile["suit_color"], (65, 112, 190))
        self.assertEqual(profile["accessory"], "backpack")

    def test_character_studio_selects_scene_expressions(self):
        from nexora_character_engine import get_scene_expression
        self.assertEqual(get_scene_expression({"story_beat": "Elle sourit avec joie."}), "happy")
        self.assertEqual(get_scene_expression({"story_beat": "Elle découvre une cité."}), "surprised")
        self.assertEqual(get_scene_expression({"story_beat": "Un danger approche."}), "concerned")
        self.assertEqual(get_scene_expression({"story_beat": "Elle marche."}), "neutral")

    def test_character_expression_planner_detects_context(self):
        from nexora_character_engine import get_scene_expression
        cases = [
            ("Une exploratrice est curieuse devant la carte.", "curious"),
            ("Le robot reste déterminé et avance.", "determined"),
            ("La voyageuse profite d'un moment paisible.", "calm"),
            ("La voyageuse sourit de joie.", "happy"),
            ("Le robot découvre une planète incroyable.", "surprised"),
            ("Le personnage est inquiet face au problème.", "concerned"),
            ("Le personnage attend.", "neutral"),
        ]
        for story_beat, expected in cases:
            with self.subTest(story_beat=story_beat):
                scene = {"story_beat": story_beat}
                self.assertEqual(get_scene_expression(scene), expected)
                self.assertEqual(get_scene_expression(scene), expected)

    def test_character_expression_styles_render_distinct_faces(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une exploratrice."}])
        rendered = []
        for expression in ("neutral", "curious", "determined", "calm"):
            frame = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
            draw_character(ImageDraw.Draw(frame, "RGBA"), profile, 80, 90,
                           expression=expression)
            rendered.append(frame.tobytes())
        self.assertEqual(len(set(rendered)), len(rendered))

    def test_character_engine_rejects_unknown_expression(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une exploratrice."}])
        image = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        with self.assertRaises(ValueError):
            draw_character(ImageDraw.Draw(image, "RGBA"), profile, 70, 70,
                           expression="angry")

    def test_character_studio_draws_expression(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une exploratrice sourit."}])
        image = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        draw_character(ImageDraw.Draw(image, "RGBA"), profile, 70, 70,
                       expression="happy")
        self.assertIsNotNone(image.getbbox())

    def test_character_engine_selects_deterministic_scene_poses(self):
        from nexora_character_engine import get_scene_pose
        self.assertEqual(get_scene_pose({"story_beat": "Elle avance vers la cité."}), "walking")
        self.assertEqual(get_scene_pose({"story_beat": "Elle montre une étoile."}), "pointing")
        self.assertEqual(get_scene_pose({"story_beat": "Ils célèbrent leur victoire."}), "celebrating")
        self.assertEqual(get_scene_pose({"story_beat": "Elle attend calmement."}), "standing")
        self.assertEqual(get_scene_pose({"story_beat": "Elle avance."}),
                         get_scene_pose({"story_beat": "Elle avance."}))

    def test_character_emotion_engine_coordinates_emotion_pose_and_gesture(self):
        from nexora_character_engine import get_scene_emotion_plan
        cases = [
            ({"story_beat": "Elle tient une carte et reste curieuse.",
              "asset_refs": [{"asset_id": "map-1", "category": "prop", "name": "carte"}]},
             ("curious", "standing", "hold_prop")),
            ({"story_beat": "Elle montre une fleur avec joie.",
              "asset_refs": [{"asset_id": "flower-1", "category": "prop", "name": "fleur"}]},
             ("happy", "pointing", "present_prop")),
            ({"story_beat": "Elle examine un cristal avec étonnement.",
              "asset_refs": [{"asset_id": "crystal-1", "category": "prop", "name": "cristal"}]},
             ("surprised", "standing", "inspect_prop")),
            ({"story_beat": "Elle touche une clé calmement.",
              "asset_refs": [{"asset_id": "key-1", "category": "prop", "name": "clé"}]},
             ("calm", "standing", "reach_to_prop")),
            ({"story_beat": "Elle avance avec détermination."},
             ("determined", "walking", "walk_cycle")),
        ]
        for scene, expected in cases:
            with self.subTest(scene=scene):
                plan = get_scene_emotion_plan(scene)
                self.assertEqual((plan["emotion"], plan["pose"], plan["gesture"]), expected)
                self.assertEqual(plan, get_scene_emotion_plan(scene))
        self.assertEqual(get_scene_emotion_plan(None)["gesture"], "idle")

    def test_character_emotion_plan_does_not_mutate_scene(self):
        from copy import deepcopy
        from nexora_character_engine import get_scene_emotion_plan
        scene = {"story_beat": "Elle observe une carte.",
                 "asset_refs": [{"asset_id": "map-1", "category": "prop", "name": "carte"}]}
        original = deepcopy(scene)
        get_scene_emotion_plan(scene)
        self.assertEqual(scene, original)

    def test_character_interaction_detects_explicit_prop_actions(self):
        from nexora_character_engine import get_scene_interaction
        scene = {
            "story_beat": "L'exploratrice tient une carte ancienne.",
            "asset_refs": [
                {"asset_id": "asset_map", "category": "prop", "name": "carte"},
                {"asset_id": "asset_key", "category": "prop", "name": "clé"}
            ]
        }
        interaction = get_scene_interaction(scene)
        self.assertEqual(interaction["action"], "hold")
        self.assertEqual(interaction["asset_id"], "asset_map")
        self.assertEqual(interaction["side"], "right")
        self.assertEqual(interaction, get_scene_interaction(scene))
        self.assertIsNone(get_scene_interaction({
            "story_beat": "L'exploratrice marche dans la forêt.",
            "asset_refs": scene["asset_refs"]
        }))

    def test_character_gesture_engine_animates_prop_actions(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une exploratrice."}])
        interaction = {"action": "inspect", "asset_id": "crystal-1", "name": "cristal"}
        first = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
        second = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
        draw_character(ImageDraw.Draw(first, "RGBA"), profile, 80, 90,
                       interaction=interaction, gesture="inspect_prop", progress=0.0)
        draw_character(ImageDraw.Draw(second, "RGBA"), profile, 80, 90,
                       interaction=interaction, gesture="inspect_prop", progress=0.125)
        self.assertNotEqual(first.tobytes(), second.tobytes())

    def test_character_gesture_engine_rejects_mismatched_gesture(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une exploratrice."}])
        image = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        with self.assertRaises(ValueError):
            draw_character(ImageDraw.Draw(image, "RGBA"), profile, 80, 80,
                           interaction={"action": "hold", "name": "carte"},
                           gesture="celebrate")

    def test_character_interaction_renders_object_in_hand(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une exploratrice."}])
        plain = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
        with_object = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
        draw_character(ImageDraw.Draw(plain, "RGBA"), profile, 80, 90)
        draw_character(ImageDraw.Draw(with_object, "RGBA"), profile, 80, 90,
                       interaction={"action": "hold", "asset_id": "asset_map",
                                    "name": "carte"})
        self.assertNotEqual(plain.tobytes(), with_object.tobytes())

    def test_character_interaction_rejects_invalid_descriptor(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une exploratrice."}])
        image = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        with self.assertRaises(ValueError):
            draw_character(ImageDraw.Draw(image, "RGBA"), profile, 80, 80,
                           interaction={"action": "fly", "name": "carte"})

    def test_character_animation_changes_frames_smoothly(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une exploratrice marche."}])
        first = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        middle = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        draw_character(ImageDraw.Draw(first, "RGBA"), profile, 80, 80,
                       progress=0.0, pose="walking")
        draw_character(ImageDraw.Draw(middle, "RGBA"), profile, 80, 80,
                       progress=0.125, pose="walking")
        self.assertNotEqual(first.tobytes(), middle.tobytes())

    def test_character_animation_is_repeatable(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Un robot célèbre."}])
        frames = []
        for _ in range(2):
            frame = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
            draw_character(ImageDraw.Draw(frame, "RGBA"), profile, 80, 80,
                           progress=0.35, pose="celebrating")
            frames.append(frame.tobytes())
        self.assertEqual(frames[0], frames[1])

    def test_character_engine_rejects_unknown_pose(self):
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une exploratrice."}])
        image = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        with self.assertRaises(ValueError):
            draw_character(ImageDraw.Draw(image, "RGBA"), profile, 70, 70, pose="flying")

    def test_character_engine_rejects_empty_scene_list(self):
        from nexora_character_engine import create_character_profile
        with self.assertRaises(ValueError):
            create_character_profile([])

    def test_render_manifest_preserves_world_design_for_video_renderer(self):
        scenes = [{"scene": 1, "title": "Village", "story_beat": "Un village calme.",
                   "world_design": {"world_id": "nexora_world_village",
                                    "environment": "village",
                                    "visual_style": "animation_2d",
                                    "palette_tokens": ["warm_earth"],
                                    "layer_ids": ["village_1"],
                                    "object_ids": ["prop_1_carte"]}}]
        plan = {"scenes": scenes}
        motion = [{"camera_motion": "plan_fixe", "subject_motion": "static",
                   "description": "Plan fixe"}]
        manifest = create_render_manifest(plan, motion)
        self.assertEqual(manifest["timeline"][0]["world_design"]["environment"], "village")
        self.assertEqual(manifest["timeline"][0]["world_design"]["object_ids"], ["prop_1_carte"])

    def test_video_renderer_uses_world_environment_and_draws_reusable_props(self):
        scene = {"title": "Une scène abstraite", "story_beat": "Une histoire.",
                 "world_design": {"environment": "village",
                                  "object_ids": ["prop_1_carte", "prop_2_cristal"]}}
        self.assertEqual(_scene_theme(scene), "village")
        frame = _make_frame(scene, 1, 1, 4, 12, style="cosmic")
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")

    def test_video_renderer_detects_scene_environment_themes(self):
        from nexora_video_renderer import _scene_theme
        self.assertEqual(_scene_theme({"story_beat": "Une planète inconnue apparaît."}), "space")
        self.assertEqual(_scene_theme({"title": "La ville lumineuse"}), "city")
        self.assertEqual(_scene_theme({"visual_direction": "Une forêt tropicale"}), "nature")
        self.assertEqual(_scene_theme({"story_beat": "Les vagues de l'océan"}), "ocean")
        self.assertEqual(_scene_theme({"title": "Traversée du désert"}), "desert")
        self.assertEqual(_scene_theme({"title": "Une idée abstraite"}), "abstract")

    def test_video_renderer_draws_multiple_environment_themes(self):
        scenes = [
            {"title": "Ville", "story_beat": "Une grande ville"},
            {"title": "Océan", "story_beat": "Une vague sur la mer"},
        ]
        city = _make_frame(scenes[0], 1, 2, 3, 12, style="cosmic")
        ocean = _make_frame(scenes[1], 2, 2, 3, 12, style="cosmic")
        self.assertEqual(city.size, (640, 360))
        self.assertNotEqual(city.tobytes(), ocean.tobytes())

    def test_video_renderer_supports_visual_styles(self):
        manifest = create_render_manifest(self.plan, self.motion)
        cosmic = _make_frame(manifest["timeline"][0], 1, 2, 0, 12, style="cosmic")
        neon = _make_frame(manifest["timeline"][0], 1, 2, 0, 12, style="neon")
        self.assertNotEqual(cosmic.getpixel((10, 10)), neon.getpixel((10, 10)))

    def test_video_renderer_applies_fades_at_scene_boundaries(self):
        image = Image.new("RGB", (4, 4), (255, 255, 255))
        first = _apply_scene_fade(image, 0, 12)
        middle = _apply_scene_fade(image, 5, 12)
        last = _apply_scene_fade(image, 11, 12)
        self.assertLess(first.getpixel((0, 0))[0], middle.getpixel((0, 0))[0])
        self.assertLess(last.getpixel((0, 0))[0], middle.getpixel((0, 0))[0])
        self.assertEqual(middle.getpixel((0, 0)), (255, 255, 255))

    def test_video_renderer_rejects_unknown_visual_style(self):
        manifest = create_render_manifest(self.plan, self.motion)
        with self.assertRaises(ValueError):
            render_manifest_to_mp4(manifest, "unused.mp4", style="unknown")

    def test_video_renderer_builds_a_frame_at_target_resolution(self):
        manifest = create_render_manifest(self.plan, self.motion)
        frame = _make_frame(manifest["timeline"][0], 1, 2, 0, 12)
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")


    def test_camera_engine_maps_motion_presets_to_render_moves(self):
        from nexora_camera_engine import normalize_camera_motion
        self.assertEqual(normalize_camera_motion("rapprochement_lent"), "zoom_in")
        self.assertEqual(normalize_camera_motion("panoramique"), "pan_right")
        self.assertEqual(normalize_camera_motion("plan_fixe"), "static")
        self.assertEqual(normalize_camera_motion("unknown"), "static")

    def test_camera_engine_produces_smooth_bounded_transforms(self):
        from nexora_camera_engine import get_camera_transform
        start = get_camera_transform("zoom_in", 0)
        end = get_camera_transform("zoom_in", 1)
        self.assertEqual(start["scale"], 1.0)
        self.assertGreater(end["scale"], start["scale"])
        self.assertEqual(get_camera_transform("pan_left", 1)["offset_x"], 24.0)
        with self.assertRaises(ValueError):
            get_camera_transform("zoom_in", 1.5)

    def test_cinematic_camera_engine_adds_action_climax_framing(self):
        from nexora_camera_engine import get_cinematic_camera_transform
        scene = {"title": "Combat final", "visual_prompt": "Un duel spectaculaire"}
        build = get_cinematic_camera_transform(scene, 0.1, "static", "cinema_realiste")
        climax = get_cinematic_camera_transform(scene, 0.5, "static", "cinema_realiste")
        self.assertTrue(climax["action_enabled"])
        self.assertEqual(climax["action_phase"], "climax")
        self.assertEqual(climax["camera_language"], "dynamic_push_and_reframe")
        self.assertGreater(climax["scale"], build["scale"])
        self.assertLessEqual(climax["scale"], 1.22)

    def test_cinematic_camera_engine_gives_non_action_scenes_subtle_push(self):
        from nexora_camera_engine import get_cinematic_camera_transform
        scene = {"title": "Conversation", "visual_prompt": "Deux amis discutent"}
        start = get_cinematic_camera_transform(scene, 0.0, "static")
        end = get_cinematic_camera_transform(scene, 1.0, "static")
        self.assertFalse(end["action_enabled"])
        self.assertEqual(end["camera_language"], "subtle_dramatic_push")
        self.assertGreater(end["scale"], start["scale"])

    def test_camera_engine_preserves_frame_dimensions(self):
        from nexora_camera_engine import apply_camera_transform, get_camera_transform
        image = Image.new("RGB", (640, 360), (12, 24, 36))
        for motion in ("zoom_in", "zoom_out", "pan_left", "pan_right",
                       "travel_forward", "travel_backward", "static"):
            frame = apply_camera_transform(image, get_camera_transform(motion, 0.7))
            self.assertEqual(frame.size, (640, 360))
            self.assertEqual(frame.mode, "RGB")


    def test_transition_engine_normalizes_transition_names(self):
        from nexora_transition_engine import normalize_transition
        self.assertEqual(normalize_transition("fondu"), "crossfade")
        self.assertEqual(normalize_transition("glissement_gauche"), "slide_left")
        self.assertEqual(normalize_transition("unsupported"), "crossfade")

    def test_transition_engine_blends_and_preserves_dimensions(self):
        from nexora_transition_engine import apply_transition
        previous = Image.new("RGB", (20, 10), (0, 0, 0))
        current = Image.new("RGB", (20, 10), (255, 255, 255))
        for kind in ("crossfade", "fade", "wipe_left", "wipe_right", "slide_left", "slide_right", "cut"):
            result = apply_transition(previous, current, kind, 0.5)
            self.assertEqual(result.size, (20, 10))
            self.assertEqual(result.mode, "RGB")
        self.assertEqual(apply_transition(previous, current, "crossfade", 0).getpixel((0, 0)), (0, 0, 0))
        self.assertEqual(apply_transition(previous, current, "crossfade", 1).getpixel((0, 0)), (255, 255, 255))

    def test_transition_engine_rejects_incompatible_frames(self):
        from nexora_transition_engine import apply_transition
        previous = Image.new("RGB", (20, 10), (0, 0, 0))
        current = Image.new("RGB", (10, 10), (255, 255, 255))
        with self.assertRaises(ValueError):
            apply_transition(previous, current, "crossfade", 0.5)

    def test_transition_engine_fades_final_frame_to_black(self):
        from nexora_transition_engine import apply_fade_out
        image = Image.new("RGB", (4, 4), (255, 255, 255))
        faded = apply_fade_out(image, 11, 12, 3)
        self.assertLess(faded.getpixel((0, 0))[0], 255)


    def test_director_engine_coordinates_each_scene(self):
        scenes = [
            {"title": "Départ", "story_beat": "Une exploratrice avance rapidement.",
             "camera_motion": "rapprochement_lent", "start_seconds": 0, "end_seconds": 3},
            {"title": "Découverte", "story_beat": "Elle contemple calmement la planète.",
             "camera_motion": "panoramique", "start_seconds": 3, "end_seconds": 10},
        ]
        plan = create_director_plan(scenes)
        self.assertEqual(plan["module"], "NEXORA DIRECTOR")
        self.assertEqual(plan["scene_count"], 2)
        self.assertEqual(plan["sequence"][0]["camera_motion"], "zoom_in")
        self.assertEqual(plan["sequence"][0]["pacing"], "fast")
        self.assertEqual(plan["sequence"][1]["pacing"], "slow")
        self.assertEqual(plan["sequence"][1]["transition"], "fade")
        self.assertTrue(validate_director_plan(plan))

    def test_director_engine_is_deterministic(self):
        scenes = [{"title": "Une scène calme", "story_beat": "Une forêt paisible."}]
        self.assertEqual(create_director_plan(scenes), create_director_plan(scenes))

    def test_director_engine_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            create_director_plan([])
        with self.assertRaises(TypeError):
            create_director_plan([None])
        with self.assertRaises(ValueError):
            create_director_plan([{"title": "A"}, {"title": "B"}], [{"camera_motion": "static"}])

    def test_director_engine_rejects_out_of_order_plan(self):
        plan = create_director_plan([{"title": "A"}, {"title": "B"}])
        plan["sequence"][1]["scene"] = 3
        with self.assertRaises(ValueError):
            validate_director_plan(plan)


    def test_story_generator_builds_ordered_narrative_arc(self):
        analysis = analyze_prompt("Une exploratrice explore une planète mystérieuse.")
        story = generate_story("Une exploratrice explore une planète mystérieuse.", analysis, 4)
        self.assertEqual(story["module"], "NEXORA STORY GENERATOR")
        self.assertEqual(story["narrative_arc"], ["opening", "trigger", "climax", "resolution"])
        self.assertEqual(len(story["scenes"]), 4)
        self.assertEqual(story["character_continuity"]["main_subject"], "explorateur")

    def test_story_generator_preserves_subject_continuity(self):
        story = generate_story("Un robot traverse une ville.", analyze_prompt("Un robot traverse une ville."), 3)
        self.assertEqual(story["character_continuity"]["identity_policy"], "same_subject_across_all_scenes")
        self.assertTrue(all(scene["continuity_note"] for scene in story["scenes"]))
        self.assertEqual(story, generate_story("Un robot traverse une ville.", analyze_prompt("Un robot traverse une ville."), 3))

    def test_story_generator_supports_two_to_five_scenes(self):
        for count in range(1, 6):
            self.assertEqual(len(generate_story("Une histoire simple.", scene_count=count)["scenes"]), count)
        with self.assertRaises(ValueError):
            generate_story("Une histoire simple.", scene_count=6)

    def test_story_generator_validates_inputs(self):
        with self.assertRaises(TypeError):
            generate_story(None)
        with self.assertRaises(ValueError):
            generate_story("   ")
        with self.assertRaises(TypeError):
            generate_story("Une histoire.", scene_count="3")
        with self.assertRaises(TypeError):
            generate_story("Une histoire.", prompt_analysis=[])


    def test_memory_engine_tracks_explicit_world_details(self):
        analysis = {"subjects": ["robot"], "environments": ["city", "space"], "moods": ["mysterious"]}
        memory = create_story_memory("Un robot trouve une carte et un cristal dans la ville.", analysis)
        world = memory["world_bible"]
        self.assertEqual(world["main_subjects"], ["robot"])
        self.assertEqual(world["primary_environment"], "city")
        self.assertEqual(world["persistent_objects"], ["carte", "cristal"])
        self.assertEqual(memory["memory_policy"], "explicit_prompt_cues_only")

    def test_memory_engine_applies_same_ledger_to_every_scene(self):
        scenes = [{"title": "Départ"}, {"title": "Découverte"}]
        memory = create_story_memory("Une exploratrice garde un carnet dans la forêt.",
                                     {"subjects": ["explorer"], "environments": ["nature"]})
        result = apply_story_memory(scenes, memory)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["continuity_memory"], result[1]["continuity_memory"])
        self.assertNotIn("continuity_memory", scenes[0])

    def test_world_engine_builds_environment_blueprint_from_prompt(self):
        prompt = "Un robot traverse une ville lumineuse la nuit."
        analysis = analyze_prompt(prompt)
        memory = create_story_memory(prompt, analysis)
        world = build_world(prompt, analysis, memory)
        self.assertEqual(world["module"], "NEXORA WORLD ENGINE")
        self.assertEqual(world["environment"], "city")
        self.assertEqual(world["environment_label"], "Ville")
        self.assertGreaterEqual(len(world["background_layers"]), 3)
        self.assertEqual(world["capability"], "2d_environment_blueprint_only")

    def test_world_engine_reuses_same_world_across_scenes(self):
        prompt = "Une exploratrice découvre une forêt mystérieuse avec une carte."
        analysis = analyze_prompt(prompt)
        memory = create_story_memory(prompt, analysis)
        world = build_world(prompt, analysis, memory)
        scenes = [{"title": "Départ"}, {"title": "Découverte"}]
        result = apply_world_to_scenes(scenes, world)
        self.assertEqual(result[0]["world_design"], result[1]["world_design"])
        self.assertEqual(result[0]["world_design"]["world_id"], world["world_id"])
        self.assertNotIn("world_design", scenes[0])

    def test_world_engine_is_deterministic_and_validates_inputs(self):
        prompt = "Un bateau avance sur l'océan."
        analysis = analyze_prompt(prompt)
        self.assertEqual(build_world(prompt, analysis), build_world(prompt, analysis))
        with self.assertRaises(TypeError):
            build_world(None)
        with self.assertRaises(ValueError):
            build_world("   ")
        with self.assertRaises(TypeError):
            build_world("Une histoire.", [])
        with self.assertRaises(ValueError):
            apply_world_to_scenes([], {})

    def test_memory_engine_validates_inputs(self):
        with self.assertRaises(TypeError):
            create_story_memory(None)
        with self.assertRaises(ValueError):
            create_story_memory("   ")
        with self.assertRaises(TypeError):
            create_story_memory("Une histoire.", [])
        with self.assertRaises(ValueError):
            apply_story_memory([], {})
        with self.assertRaises(TypeError):
            apply_story_memory([None], {})


    def test_asset_engine_builds_deterministic_reusable_catalog(self):
        prompt = "Un robot traverse une ville avec une carte."
        analysis = analyze_prompt(prompt)
        memory = create_story_memory(prompt, analysis)
        world = build_world(prompt, analysis, memory)
        first = build_asset_catalog(world)
        second = build_asset_catalog(world)
        self.assertEqual(first, second)
        self.assertEqual(first["module"], "NEXORA ASSET ENGINE")
        self.assertEqual(first["capability"], "procedural_asset_catalog_only")
        self.assertTrue(any(asset["category"] == "background" for asset in first["assets"]))
        self.assertTrue(any(asset["category"] == "prop" for asset in first["assets"]))
        self.assertTrue(any(asset["category"] == "character" for asset in first["assets"]))

    def test_asset_engine_attaches_stable_ids_to_each_scene_and_manifest(self):
        prompt = "Une exploratrice découvre une forêt avec un carnet."
        analysis = analyze_prompt(prompt)
        memory = create_story_memory(prompt, analysis)
        world = build_world(prompt, analysis, memory)
        scenes = apply_world_to_scenes([{"scene": 1}, {"scene": 2}], world)
        catalog = build_asset_catalog(world)
        annotated = apply_asset_catalog_to_scenes(scenes, catalog)
        self.assertEqual(annotated[0]["asset_ids"], annotated[1]["asset_ids"])
        self.assertEqual(annotated[0]["asset_refs"], annotated[1]["asset_refs"])
        self.assertTrue(annotated[0]["asset_ids"])
        self.assertTrue(all(ref["category"] for ref in annotated[0]["asset_refs"]))
        manifest = create_render_manifest(
            {"scenes": annotated}, create_motion_plan(annotated)
        )
        self.assertEqual(manifest["timeline"][0]["asset_ids"], annotated[0]["asset_ids"])

    def test_asset_engine_rejects_invalid_catalog_and_world(self):
        with self.assertRaises(TypeError):
            build_asset_catalog(None)
        with self.assertRaises(ValueError):
            build_asset_catalog({})
        with self.assertRaises(ValueError):
            apply_asset_catalog_to_scenes([{"scene": 1}], {})
        with self.assertRaises(ValueError):
            apply_asset_catalog_to_scenes([], {"module": "NEXORA ASSET ENGINE", "assets": []})


    def test_asset_renderer_draws_props_from_typed_catalog_references(self):
        image = Image.new("RGB", (640, 360), (0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        scene = {"asset_refs": [
            {"asset_id": "asset_map", "category": "prop", "name": "carte"},
            {"asset_id": "asset_crystal", "category": "prop", "name": "cristal"},
            {"asset_id": "asset_character", "category": "character", "name": "robot"},
            {"asset_id": "asset_layer", "category": "background", "name": "sky"}
        ]}
        drawn = _draw_catalog_assets(draw, scene, (100, 150, 230), 0.5)
        self.assertEqual(drawn, ["asset_map", "asset_crystal"])
        self.assertNotEqual(image.getbbox(), None)

    def test_asset_renderer_skips_prop_attached_to_character_hand(self):
        image = Image.new("RGB", (640, 360), (0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        scene = {"asset_refs": [
            {"asset_id": "asset_map", "category": "prop", "name": "carte"},
            {"asset_id": "asset_crystal", "category": "prop", "name": "cristal"}
        ]}
        drawn = _draw_catalog_assets(draw, scene, (100, 150, 230), 0.5,
                                     skip_asset_ids={"asset_map"})
        self.assertEqual(drawn, ["asset_crystal"])

    def test_render_manifest_preserves_typed_asset_references(self):
        scenes = [{
            "scene": 1, "asset_ids": ["asset_book"],
            "asset_refs": [{"asset_id": "asset_book", "category": "prop", "name": "livre"}]
        }]
        manifest = create_render_manifest({"scenes": scenes}, create_motion_plan(scenes))
        self.assertEqual(manifest["timeline"][0]["asset_refs"][0]["asset_id"], "asset_book")

if __name__ == "__main__":
    unittest.main()


class CharacterSceneInteractionV33Tests(unittest.TestCase):
    def test_prop_interaction_uses_existing_catalog_reference(self):
        from nexora_character_engine import get_scene_interaction_plan
        scene = {"visual_prompt": "Le personnage examine la carte.",
                 "asset_refs": [{"asset_id": "prop-map-01", "category": "prop", "name": "carte"}]}
        plan = get_scene_interaction_plan(scene)
        self.assertEqual(plan["target_type"], "prop")
        self.assertEqual(plan["target_id"], "prop-map-01")
        self.assertEqual(plan["gesture"], "inspect_prop")

    def test_environment_observation_uses_existing_world_identity(self):
        from nexora_character_engine import get_scene_interaction_plan
        scene = {"visual_prompt": "Le personnage observe le paysage.",
                 "world_design": {"world_id": "world-forest-01", "environment": "nature",
                                  "environment_label": "Forêt"}}
        plan = get_scene_interaction_plan(scene)
        self.assertEqual(plan["target_type"], "environment")
        self.assertEqual(plan["action"], "observe")
        self.assertEqual(plan["target_id"], "world-forest-01")
        self.assertEqual(plan["gesture"], "point")

    def test_scene_interaction_falls_back_without_inventing_target(self):
        from nexora_character_engine import get_scene_interaction_plan
        plan = get_scene_interaction_plan({"visual_prompt": "Le personnage avance."})
        self.assertEqual(plan["target_type"], "none")
        self.assertIsNone(plan["target_id"])

    def test_scene_interaction_plan_is_deterministic_and_safe(self):
        from nexora_character_engine import get_scene_interaction_plan
        scene = {"visual_prompt": "Le personnage regarde le ciel.",
                 "world_design": {"world_id": "world-space-01", "environment_label": "Espace"}}
        self.assertEqual(get_scene_interaction_plan(scene), get_scene_interaction_plan(scene))
        self.assertEqual(get_scene_interaction_plan(None)["target_type"], "none")


class EnvironmentAnimationV34Tests(unittest.TestCase):
    def test_environment_animation_plan_is_deterministic_and_bounded(self):
        from nexora_video_renderer import _environment_animation_plan
        plan = _environment_animation_plan("ocean", 0.75)
        self.assertEqual(plan, _environment_animation_plan("ocean", 0.75))
        self.assertEqual(plan["module"], "NEXORA ENVIRONMENT ANIMATION ENGINE")
        self.assertEqual(plan["motion"], "wave_oscillation")
        self.assertEqual(plan["progress"], 0.75)

    def test_environment_animation_plan_clamps_progress(self):
        from nexora_video_renderer import _environment_animation_plan
        self.assertEqual(_environment_animation_plan("nature", 2)["progress"], 1.0)
        self.assertEqual(_environment_animation_plan("nature", -1)["progress"], 0.0)

    def test_environment_animation_renderer_draws_each_supported_theme(self):
        from nexora_video_renderer import _draw_environment_animation
        for theme in ("space", "city", "nature", "ocean", "desert", "village", "abstract"):
            image = Image.new("RGB", (640, 360), (0, 0, 0))
            draw = ImageDraw.Draw(image, "RGBA")
            _draw_environment_animation(draw, theme, (100, 150, 230), 0.5)
            self.assertIsNotNone(image.getbbox())


class LightingEngineV35Tests(unittest.TestCase):
    def test_lighting_plan_is_deterministic_and_has_expected_fields(self):
        from nexora_lighting_engine import get_scene_lighting_plan
        scene = {"world_design": {"environment": "ocean"}}
        first = get_scene_lighting_plan(scene, 0.4)
        self.assertEqual(first, get_scene_lighting_plan(scene, 0.4))
        self.assertEqual(first["module"], "NEXORA LIGHTING ENGINE")
        self.assertEqual(first["lighting_type"], "sunset")
        self.assertEqual(first["environment"], "ocean")
        self.assertEqual(len(first["color"]), 3)

    def test_lighting_plan_clamps_and_handles_malformed_inputs(self):
        from nexora_lighting_engine import get_scene_lighting_plan
        self.assertEqual(get_scene_lighting_plan({}, 4)["progress"], 1.0)
        self.assertEqual(get_scene_lighting_plan(None, -2)["progress"], 0.0)
        self.assertEqual(get_scene_lighting_plan(None, "invalid")["environment"], "abstract")

    def test_lighting_plan_detects_explicit_scene_cues(self):
        from nexora_lighting_engine import get_scene_lighting_plan
        self.assertEqual(get_scene_lighting_plan({"visual_prompt": "Une forêt au matin."})["environment"], "nature")
        self.assertEqual(get_scene_lighting_plan({"title": "La ville néon"})["lighting_type"], "neon")

    def test_lighting_renderer_returns_valid_rgb_frame(self):
        from nexora_lighting_engine import get_scene_lighting_plan
        from nexora_video_renderer import _apply_scene_lighting
        image = Image.new("RGB", (640, 360), (20, 30, 40))
        result = _apply_scene_lighting(image, get_scene_lighting_plan({"world_design": {"environment": "desert"}}))
        self.assertEqual(result.mode, "RGB")
        self.assertEqual(result.size, (640, 360))
        self.assertNotEqual(result.getpixel((10, 10)), image.getpixel((10, 10)))

    def test_frame_renderer_keeps_lighting_integration(self):
        from nexora_video_renderer import _make_frame
        frame = _make_frame({"title": "Lumière du matin", "visual_prompt": "Une forêt"},
                            1, 1, 0, 1, style="cosmic")
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")


class DepthEngineV36Tests(unittest.TestCase):
    def test_depth_plan_has_three_stable_layers(self):
        from nexora_depth_engine import get_scene_depth_plan
        scene = {"world_design": {"environment": "nature"}}
        plan = get_scene_depth_plan(scene, 0.25)
        self.assertEqual(plan, get_scene_depth_plan(scene, 0.25))
        self.assertEqual(plan["module"], "NEXORA DEPTH ENGINE")
        self.assertEqual(plan["theme"], "nature")
        self.assertEqual([layer["id"] for layer in plan["layers"]],
                         ["background", "midground", "foreground"])
        self.assertLess(plan["layers"][0]["parallax"], plan["layers"][2]["parallax"])

    def test_depth_plan_clamps_progress_and_handles_bad_input(self):
        from nexora_depth_engine import get_scene_depth_plan
        self.assertEqual(get_scene_depth_plan(None, 8)["progress"], 1.0)
        self.assertEqual(get_scene_depth_plan({}, -3)["progress"], 0.0)
        self.assertEqual(get_scene_depth_plan({}, "bad")["theme"], "abstract")

    def test_depth_plan_detects_environment_from_prompt(self):
        from nexora_depth_engine import get_scene_depth_plan
        self.assertEqual(get_scene_depth_plan({"visual_prompt": "Un bateau traverse l'océan."})["theme"], "ocean")
        self.assertEqual(get_scene_depth_plan({"title": "Voyage dans l'espace"})["theme"], "space")

    def test_depth_renderer_draws_all_three_layers(self):
        from nexora_depth_engine import get_scene_depth_plan
        from nexora_video_renderer import _draw_depth_layers
        image = Image.new("RGB", (640, 360), (0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        _draw_depth_layers(draw, get_scene_depth_plan({"world_design": {"environment": "city"}}, 0.6))
        self.assertIsNotNone(image.getbbox())
        self.assertNotEqual(image.getpixel((320, 340)), (0, 0, 0))

    def test_frame_renderer_includes_depth_layers(self):
        from nexora_video_renderer import _make_frame
        frame = _make_frame({"title": "Traversée", "visual_prompt": "Un bateau sur l'océan"},
                            1, 1, 1, 3, style="sunset")
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")


class AtmosphereEngineV37Tests(unittest.TestCase):
    def test_atmosphere_plan_is_deterministic_and_theme_aware(self):
        from nexora_atmosphere_engine import get_scene_atmosphere_plan
        scene = {"world_design": {"environment": "ocean"}}
        first = get_scene_atmosphere_plan(scene, 0.4)
        self.assertEqual(first, get_scene_atmosphere_plan(scene, 0.4))
        self.assertEqual(first["module"], "NEXORA ATMOSPHERE ENGINE")
        self.assertEqual(first["effect"], "sea_spray")
        self.assertEqual(len(first["particles"]), 10)

    def test_atmosphere_plan_clamps_progress_and_handles_invalid_input(self):
        from nexora_atmosphere_engine import get_scene_atmosphere_plan
        self.assertEqual(get_scene_atmosphere_plan(None, 9)["progress"], 1.0)
        self.assertEqual(get_scene_atmosphere_plan({}, -2)["progress"], 0.0)
        self.assertEqual(get_scene_atmosphere_plan({}, "bad")["theme"], "abstract")

    def test_atmosphere_plan_detects_prompt_environment(self):
        from nexora_atmosphere_engine import get_scene_atmosphere_plan
        self.assertEqual(get_scene_atmosphere_plan(
            {"visual_prompt": "Une exploratrice traverse une forêt."})["theme"], "nature")

    def test_atmosphere_renderer_draws_bounded_particles(self):
        from nexora_atmosphere_engine import get_scene_atmosphere_plan, draw_scene_atmosphere
        image = Image.new("RGB", (640, 360), (0, 0, 0))
        draw_scene_atmosphere(ImageDraw.Draw(image, "RGBA"),
                              get_scene_atmosphere_plan({"world_design": {"environment": "desert"}}))
        self.assertIsNotNone(image.getbbox())
        self.assertNotEqual(image.getpixel((320, 90)), (0, 0, 0))

    def test_frame_renderer_includes_atmosphere_engine(self):
        from nexora_video_renderer import _make_frame
        frame = _make_frame({"title": "Brume légère", "visual_prompt": "Une forêt au matin"},
                            1, 1, 0, 1, style="cosmic")
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")


class TextureEngineV38Tests(unittest.TestCase):
    def test_texture_plan_is_deterministic_and_environment_aware(self):
        from nexora_texture_engine import get_scene_texture_plan
        scene = {"world_design": {"environment": "ocean"}}
        plan = get_scene_texture_plan(scene, 0.35)
        self.assertEqual(plan, get_scene_texture_plan(scene, 0.35))
        self.assertEqual(plan["module"], "NEXORA TEXTURE ENGINE")
        self.assertEqual(plan["texture"], "water_ripples")
        self.assertEqual(len(plan["marks"]), 18)

    def test_texture_plan_clamps_progress_and_handles_invalid_input(self):
        from nexora_texture_engine import get_scene_texture_plan
        self.assertEqual(get_scene_texture_plan(None, 4)["progress"], 1.0)
        self.assertEqual(get_scene_texture_plan({}, -2)["progress"], 0.0)
        self.assertEqual(get_scene_texture_plan({}, "invalid")["theme"], "abstract")

    def test_texture_plan_detects_prompt_environment(self):
        from nexora_texture_engine import get_scene_texture_plan
        self.assertEqual(get_scene_texture_plan(
            {"visual_prompt": "Une maison dans un village paisible."})["theme"], "village")

    def test_texture_renderer_draws_bounded_marks(self):
        from nexora_texture_engine import get_scene_texture_plan, draw_scene_textures
        image = Image.new("RGB", (640, 360), (0, 0, 0))
        plan = get_scene_texture_plan({"world_design": {"environment": "city"}})
        draw_scene_textures(ImageDraw.Draw(image, "RGBA"), plan)
        self.assertIsNotNone(image.getbbox())
        self.assertNotEqual(image.getpixel((107, 71)), (0, 0, 0))

    def test_frame_renderer_includes_texture_engine(self):
        from nexora_video_renderer import _make_frame
        frame = _make_frame({"title": "Ville détaillée", "visual_prompt": "Une ville lumineuse"},
                            1, 1, 0, 1, style="cosmic")
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")


class MaterialEngineV39Tests(unittest.TestCase):
    def test_material_plan_detects_explicit_materials(self):
        from nexora_material_engine import get_scene_material_plan
        scene = {"visual_prompt": "Une maison en bois avec des fenêtres en verre près de l'eau."}
        plan = get_scene_material_plan(scene, 0.4)
        self.assertEqual(plan, get_scene_material_plan(scene, 0.4))
        self.assertEqual(plan["module"], "NEXORA MATERIAL ENGINE")
        self.assertIn("wood", plan["materials"])
        self.assertIn("glass", plan["materials"])
        self.assertIn("water", plan["materials"])

    def test_material_plan_uses_environment_fallback_and_clamps_progress(self):
        from nexora_material_engine import get_scene_material_plan
        plan = get_scene_material_plan({"world_design": {"environment": "nature"}}, 8)
        self.assertEqual(plan["progress"], 1.0)
        self.assertEqual(plan["materials"], ["wood", "earth", "water"])
        self.assertEqual(get_scene_material_plan(None, "bad")["progress"], 0.5)

    def test_material_plan_limits_surface_count(self):
        from nexora_material_engine import get_scene_material_plan
        plan = get_scene_material_plan({"visual_prompt": "bois métal pierre verre eau tissu terre"})
        self.assertLessEqual(len(plan["surfaces"]), 3)

    def test_material_renderer_draws_surface_details(self):
        from nexora_material_engine import get_scene_material_plan, draw_scene_materials
        image = Image.new("RGB", (640, 360), (0, 0, 0))
        plan = get_scene_material_plan({"visual_prompt": "Une porte en bois et une vitre en verre"})
        draw_scene_materials(ImageDraw.Draw(image, "RGBA"), plan)
        self.assertIsNotNone(image.getbbox())

    def test_frame_renderer_includes_material_engine(self):
        from nexora_video_renderer import _make_frame
        frame = _make_frame({"title": "Atelier", "visual_prompt": "Une table en bois et un outil en métal"},
                            1, 1, 0, 1, style="minimal")
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")



class VisualQualityEngineV40Tests(unittest.TestCase):
    def test_visual_quality_plan_coordinates_all_five_components(self):
        from nexora_visual_quality_engine import get_scene_visual_quality_plan
        scene = {"title": "Exploratrice", "visual_prompt": "Une exploratrice observe une forêt.",
                 "world_design": {"environment": "nature"}}
        plan = get_scene_visual_quality_plan(scene, 0.35)
        self.assertEqual(plan, get_scene_visual_quality_plan(scene, 0.35))
        self.assertEqual(plan["module"], "NEXORA VISUAL QUALITY ENGINE")
        self.assertEqual(plan["version"], "4.0")
        self.assertEqual(plan["profile"], "subject_focused")
        self.assertEqual(plan["theme"], "nature")
        self.assertEqual(set(plan["components"]), {
            "lighting", "depth", "atmosphere", "texture", "material"
        })
        self.assertTrue(all(plan["component_status"].values()))

    def test_visual_quality_plan_clamps_progress_and_handles_bad_input(self):
        from nexora_visual_quality_engine import get_scene_visual_quality_plan
        self.assertEqual(get_scene_visual_quality_plan(None, 8)["progress"], 1.0)
        self.assertEqual(get_scene_visual_quality_plan({}, -4)["progress"], 0.0)
        self.assertEqual(get_scene_visual_quality_plan([], "bad")["progress"], 0.5)

    def test_visual_quality_plan_selects_environment_profile(self):
        from nexora_visual_quality_engine import get_scene_visual_quality_plan
        plan = get_scene_visual_quality_plan({
            "title": "La traversée", "visual_prompt": "Un bateau avance sur l'océan."
        })
        self.assertEqual(plan["profile"], "environment_focused")
        self.assertEqual(plan["theme"], "ocean")
        self.assertEqual(plan["scene_balance"]["protected_text_top"], 205)

    def test_visual_quality_plan_keeps_component_progress_synchronized(self):
        from nexora_visual_quality_engine import get_scene_visual_quality_plan
        plan = get_scene_visual_quality_plan({"visual_prompt": "Une ville illuminée"}, 0.7)
        for component in plan["components"].values():
            self.assertEqual(component["progress"], 0.7)

    def test_frame_renderer_uses_visual_quality_coordinator(self):
        from nexora_video_renderer import _make_frame
        frame = _make_frame({
            "title": "Ville lumineuse",
            "visual_prompt": "Une exploratrice marche dans une ville au coucher du soleil."
        }, 1, 1, 0, 2, style="sunset")
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")



class SceneCompositionEngineV41Tests(unittest.TestCase):
    def test_composition_plan_is_deterministic_and_has_valid_bounds(self):
        from nexora_scene_composition_engine import get_scene_composition_plan
        scene = {"visual_prompt": "Une exploratrice marche à gauche dans une forêt."}
        plan = get_scene_composition_plan(scene, 0.4)
        self.assertEqual(plan, get_scene_composition_plan(scene, 0.4))
        self.assertEqual(plan["module"], "NEXORA SCENE COMPOSITION ENGINE")
        self.assertEqual(plan["version"], "4.1")
        self.assertEqual(plan["layout"], "subject_left")
        self.assertEqual(plan["subject_anchor"], [145, 160])
        self.assertEqual(plan["safe_text_bounds"], [24, 205, 616, 336])

    def test_composition_plan_recognizes_right_and_center_layouts(self):
        from nexora_scene_composition_engine import get_scene_composition_plan
        self.assertEqual(get_scene_composition_plan({"visual_prompt": "Le robot est à droite."})["layout"],
                         "subject_right")
        self.assertEqual(get_scene_composition_plan({"visual_prompt": "Le héros est au centre."})["layout"],
                         "centered")

    def test_composition_plan_detects_shot_scale(self):
        from nexora_scene_composition_engine import get_scene_composition_plan
        self.assertEqual(get_scene_composition_plan({"visual_prompt": "Gros plan sur le visage."})["shot_scale"],
                         "close")
        self.assertEqual(get_scene_composition_plan({"visual_prompt": "Plan large sur le paysage."})["shot_scale"],
                         "wide")

    def test_composition_plan_clamps_progress_and_handles_bad_input(self):
        from nexora_scene_composition_engine import get_scene_composition_plan
        self.assertEqual(get_scene_composition_plan(None, 9)["progress"], 1.0)
        self.assertEqual(get_scene_composition_plan({}, -2)["progress"], 0.0)
        self.assertEqual(get_scene_composition_plan([], "bad")["progress"], 0.5)

    def test_frame_renderer_uses_scene_composition_plan(self):
        from nexora_video_renderer import _make_frame
        frame = _make_frame({
            "title": "Exploration",
            "visual_prompt": "Une exploratrice se tient à droite devant une ville."
        }, 1, 1, 0, 2, style="cosmic")
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")

class NexoraImageAssetGeneratorV42Tests(unittest.TestCase):
    def test_generates_deterministic_transparent_asset_images(self):
        from nexora_image_asset_generator import generate_asset_image
        ref = {"asset_id": "asset_crystal_01", "category": "prop", "name": "cristal"}
        first = generate_asset_image(ref, size=(80, 64))
        second = generate_asset_image(ref, size=(80, 64))
        self.assertEqual(first.mode, "RGBA")
        self.assertEqual(first.size, (80, 64))
        self.assertEqual(first.tobytes(), second.tobytes())
        self.assertEqual(first.getpixel((0, 0))[3], 0)
        self.assertIsNot(first, second)

    def test_generates_background_character_and_prop_categories(self):
        from nexora_image_asset_generator import generate_scene_asset_images
        refs = [
            {"asset_id": "bg_01", "category": "background", "name": "ciel"},
            {"asset_id": "character_01", "category": "character", "name": "exploratrice"},
            {"asset_id": "prop_01", "category": "prop", "name": "livre"},
        ]
        images = generate_scene_asset_images(refs, size=(64, 64))
        self.assertEqual(set(images), {"bg_01", "character_01", "prop_01"})
        self.assertTrue(all(image.size == (64, 64) for image in images.values()))
        self.assertTrue(all(image.mode == "RGBA" for image in images.values()))

    def test_generator_deduplicates_stable_asset_ids(self):
        from nexora_image_asset_generator import generate_scene_asset_images
        refs = [
            {"asset_id": "prop_same", "category": "prop", "name": "carte"},
            {"asset_id": "prop_same", "category": "prop", "name": "livre"},
        ]
        images = generate_scene_asset_images(refs)
        self.assertEqual(list(images), ["prop_same"])

    def test_generator_rejects_invalid_references_and_sizes(self):
        from nexora_image_asset_generator import generate_asset_image, generate_scene_asset_images
        with self.assertRaises(TypeError):
            generate_asset_image(None)
        with self.assertRaises(ValueError):
            generate_asset_image({"asset_id": "x", "category": "unknown"})
        with self.assertRaises(ValueError):
            generate_asset_image({"asset_id": "x", "category": "prop"}, size=(8, 8))
        with self.assertRaises(TypeError):
            generate_scene_asset_images({})

    def test_renderer_composites_generated_asset_sprites(self):
        from nexora_video_renderer import _composite_catalog_asset_images
        image = Image.new("RGB", (640, 360), (0, 0, 0))
        scene = {"asset_refs": [
            {"asset_id": "asset_book", "category": "prop", "name": "livre"},
            {"asset_id": "asset_character", "category": "character", "name": "robot"},
        ]}
        rendered, drawn = _composite_catalog_asset_images(image, scene, 0.5)
        self.assertEqual(rendered.mode, "RGB")
        self.assertEqual(rendered.size, (640, 360))
        self.assertEqual(drawn, ["asset_book"])
        self.assertNotEqual(rendered.tobytes(), image.tobytes())

    def test_renderer_skips_interacting_asset_sprite(self):
        from nexora_video_renderer import _composite_catalog_asset_images
        image = Image.new("RGB", (640, 360), (0, 0, 0))
        scene = {"asset_refs": [
            {"asset_id": "asset_book", "category": "prop", "name": "livre"}
        ]}
        rendered, drawn = _composite_catalog_asset_images(
            image, scene, 0.5, skip_asset_ids={"asset_book"}
        )
        self.assertEqual(drawn, [])
        self.assertEqual(rendered.tobytes(), image.tobytes())

class NexoraImageVariationEngineV43Tests(unittest.TestCase):
    def test_variation_plan_is_deterministic_and_preserves_identity(self):
        from nexora_image_variation_engine import get_asset_variation_plan
        ref = {"asset_id": "asset_crystal_01", "category": "prop", "name": "cristal"}
        first = get_asset_variation_plan(ref, 2)
        second = get_asset_variation_plan(ref, 2)
        self.assertEqual(first, second)
        self.assertEqual(first["identity_key"], get_asset_variation_plan(ref, 4)["identity_key"])
        self.assertNotEqual(first["variation_key"], get_asset_variation_plan(ref, 4)["variation_key"])
        self.assertEqual(first["capability"], "deterministic_procedural_palette_variations")

    def test_scene_variation_plans_deduplicate_stable_asset_ids(self):
        from nexora_image_variation_engine import get_scene_asset_variation_plans
        refs = [
            {"asset_id": "prop_1", "category": "prop", "name": "carte"},
            {"asset_id": "prop_1", "category": "prop", "name": "livre"},
            {"asset_id": "char_1", "category": "character", "name": "robot"},
        ]
        plans = get_scene_asset_variation_plans(refs, 1)
        self.assertEqual(set(plans), {"prop_1", "char_1"})
        self.assertTrue(all(plan["variation_index"] == 1 for plan in plans.values()))

    def test_variation_engine_validates_indices_and_references(self):
        from nexora_image_variation_engine import get_asset_variation_plan
        ref = {"asset_id": "asset_1", "category": "prop", "name": "clé"}
        with self.assertRaises(TypeError):
            get_asset_variation_plan(ref, True)
        with self.assertRaises(ValueError):
            get_asset_variation_plan(ref, 6)
        with self.assertRaises(ValueError):
            get_asset_variation_plan({"asset_id": "x", "category": "unknown"})

    def test_image_generator_creates_distinct_repeatable_variants(self):
        from nexora_image_asset_generator import generate_asset_variations
        ref = {"asset_id": "asset_flower_01", "category": "prop", "name": "fleur"}
        first = generate_asset_variations(ref, count=4, size=(80, 80))
        second = generate_asset_variations(ref, count=4, size=(80, 80))
        self.assertEqual(len(first), 4)
        self.assertEqual([image.tobytes() for image in first],
                         [image.tobytes() for image in second])
        self.assertEqual(len({image.tobytes() for image in first}), 4)
        self.assertTrue(all(image.mode == "RGBA" and image.size == (80, 80)
                            for image in first))

    def test_asset_generator_keeps_default_and_explicit_variations_stable(self):
        from nexora_image_asset_generator import generate_asset_image
        ref = {"asset_id": "asset_robot_01", "category": "character", "name": "robot"}
        default = generate_asset_image(ref)
        explicit_zero = generate_asset_image(ref, variation_index=0)
        variant = generate_asset_image(ref, variation_index=3)
        self.assertEqual(default.tobytes(), explicit_zero.tobytes())
        self.assertNotEqual(default.tobytes(), variant.tobytes())

    def test_generator_rejects_invalid_variation_count(self):
        from nexora_image_asset_generator import generate_asset_variations
        ref = {"asset_id": "asset_1", "category": "prop", "name": "carte"}
        with self.assertRaises(ValueError):
            generate_asset_variations(ref, count=0)
        with self.assertRaises(ValueError):
            generate_asset_variations(ref, count=7)

class NexoraAssetStyleEngineV44Tests(unittest.TestCase):
    def test_scene_asset_style_plan_is_deterministic(self):
        from nexora_asset_style_engine import get_scene_asset_style_plan
        scene = {"title": "Une exploratrice dans une forêt lumineuse",
                 "story_beat": "Elle découvre un jardin joyeux."}
        self.assertEqual(get_scene_asset_style_plan(scene, "cosmic"),
                         get_scene_asset_style_plan(scene, "cosmic"))

    def test_visual_style_selects_distinct_palette_variations(self):
        from nexora_asset_style_engine import get_scene_asset_style_plan
        scene = {"title": "Une idée abstraite"}
        indices = {
            get_scene_asset_style_plan(scene, style)["variation_index"]
            for style in ("cosmic", "neon", "sunset", "minimal")
        }
        self.assertEqual(len(indices), 4)

    def test_environment_context_changes_asset_palette(self):
        from nexora_asset_style_engine import get_scene_asset_style_plan
        style = "cosmic"
        forest = get_scene_asset_style_plan({"title": "Une forêt paisible"}, style)
        ocean = get_scene_asset_style_plan({"title": "Une vague sur l'océan"}, style)
        self.assertNotEqual(forest["environment"], ocean["environment"])
        self.assertNotEqual(forest["variation_index"], ocean["variation_index"])

    def test_style_engine_rejects_invalid_inputs(self):
        from nexora_asset_style_engine import get_scene_asset_style_plan
        with self.assertRaises(TypeError):
            get_scene_asset_style_plan(None)
        with self.assertRaises(ValueError):
            get_scene_asset_style_plan({"title": "Test"}, "unknown")

    def test_renderer_uses_selected_asset_variation(self):
        from nexora_video_renderer import _composite_catalog_asset_images
        image = Image.new("RGB", (640, 360), (0, 0, 0))
        scene = {"asset_refs": [
            {"asset_id": "prop_palette_test", "category": "prop", "name": "cristal"}
        ]}
        first, first_ids = _composite_catalog_asset_images(
            image, scene, 0.5, variation_index=0
        )
        second, second_ids = _composite_catalog_asset_images(
            image, scene, 0.5, variation_index=3
        )
        self.assertEqual(first_ids, second_ids)
        self.assertEqual(first_ids, ["prop_palette_test"])
        self.assertNotEqual(first.tobytes(), second.tobytes())

class NexoraCharacterStyleEngineV45Tests(unittest.TestCase):
    def setUp(self):
        from nexora_character_engine import create_character_profile
        self.scenes = [
            {"title": "Une exploratrice découvre une cité lumineuse",
             "story_beat": "Elle avance avec son sac à dos."},
            {"title": "L'exploratrice observe les étoiles",
             "story_beat": "Elle reste déterminée."},
        ]
        self.profile = create_character_profile(self.scenes)

    def test_character_style_is_deterministic(self):
        from nexora_character_style_engine import get_character_style_profile
        first = get_character_style_profile(self.profile, "cosmic")
        second = get_character_style_profile(self.profile, "cosmic")
        self.assertEqual(first, second)

    def test_all_visual_styles_produce_distinct_character_palettes(self):
        from nexora_character_style_engine import get_character_style_profile
        styles = ("cosmic", "neon", "sunset", "minimal")
        profiles = [get_character_style_profile(self.profile, style) for style in styles]
        self.assertEqual(len({item["suit_color"] for item in profiles}), 4)
        self.assertEqual(len({item["accent_color"] for item in profiles}), 4)

    def test_style_preserves_character_identity_and_accessories(self):
        from nexora_character_style_engine import get_character_style_profile
        styled = get_character_style_profile(self.profile, "neon")
        self.assertEqual(styled["character_id"], self.profile["character_id"])
        self.assertEqual(styled["archetype"], self.profile["archetype"])
        self.assertEqual(styled["accessory"], self.profile["accessory"])
        self.assertEqual(styled["consistency"], self.profile["consistency"])
        self.assertNotEqual(styled["suit_color"], self.profile["suit_color"])
        self.assertTrue(styled["character_style"]["identity_preserved"])

    def test_styling_does_not_mutate_the_original_profile(self):
        from copy import deepcopy
        from nexora_character_style_engine import get_character_style_profile
        original = deepcopy(self.profile)
        get_character_style_profile(self.profile, "sunset")
        self.assertEqual(self.profile, original)

    def test_style_plan_is_serializable_and_identifies_character(self):
        from nexora_character_style_engine import get_character_style_plan
        plan = get_character_style_plan(self.profile, "minimal")
        self.assertEqual(plan["character_id"], self.profile["character_id"])
        self.assertEqual(plan["style"], "minimal")
        self.assertEqual(plan["version"], "4.5")
        self.assertEqual(len(plan["suit_color"]), 3)
        self.assertTrue(plan["identity_preserved"])

    def test_style_engine_rejects_invalid_inputs(self):
        from nexora_character_style_engine import get_character_style_profile
        with self.assertRaises(TypeError):
            get_character_style_profile(None, "cosmic")
        with self.assertRaises(ValueError):
            get_character_style_profile(self.profile, "unknown")
        with self.assertRaises(ValueError):
            get_character_style_profile({"character_id": "x"}, "cosmic")

class NexoraCharacterAssetGeneratorV46Tests(unittest.TestCase):
    def setUp(self):
        from nexora_character_engine import create_character_profile
        self.scenes = [
            {"title": "Une exploratrice avance joyeusement dans la forêt."},
            {"title": "Une exploratrice avance joyeusement dans la forêt."},
            {"title": "L'exploratrice observe au loin, déterminée."},
        ]
        self.profile = create_character_profile(self.scenes)

    def test_generates_transparent_character_sprite_with_visible_bounds(self):
        from nexora_character_asset_generator import generate_character_sprite
        sprite = generate_character_sprite(self.profile)
        self.assertEqual(sprite.mode, "RGBA")
        self.assertEqual(sprite.size, (128, 160))
        bounds = sprite.getchannel("A").getbbox()
        self.assertIsNotNone(bounds)
        self.assertGreaterEqual(bounds[0], 0)
        self.assertGreaterEqual(bounds[1], 0)
        self.assertLessEqual(bounds[2], 128)
        self.assertLessEqual(bounds[3], 160)
        self.assertEqual(sprite.getpixel((0, 0))[3], 0)

    def test_sprite_generation_is_deterministic_and_style_aware(self):
        from nexora_character_asset_generator import generate_character_sprite
        first = generate_character_sprite(self.profile, visual_style="neon")
        second = generate_character_sprite(self.profile, visual_style="neon")
        sunset = generate_character_sprite(self.profile, visual_style="sunset")
        self.assertEqual(first.tobytes(), second.tobytes())
        self.assertNotEqual(first.tobytes(), sunset.tobytes())

    def test_sprite_set_deduplicates_pose_expression_variants(self):
        from nexora_character_asset_generator import generate_character_sprite_set
        result = generate_character_sprite_set(self.profile, self.scenes)
        self.assertEqual(result["module"], "NEXORA CHARACTER ASSET GENERATOR")
        self.assertEqual(result["version"], "4.6")
        self.assertEqual(result["character_id"], self.profile["character_id"])
        self.assertEqual(result["sprite_count"], 2)
        self.assertEqual(set(result["sprites"]), {"walking_happy", "pointing_determined"})
        self.assertEqual(len(result["sprite_assets"]), 2)
        self.assertTrue(all(sprite.mode == "RGBA" for sprite in result["sprites"].values()))
        self.assertTrue(all(item["transparent_background"] for item in result["sprite_assets"]))
        self.assertTrue(result["identity_preserved"])

    def test_sprite_set_uses_default_sprite_when_no_scenes_are_given(self):
        from nexora_character_asset_generator import generate_character_sprite_set
        result = generate_character_sprite_set(self.profile)
        self.assertEqual(result["sprite_count"], 1)
        self.assertEqual(list(result["sprites"]), ["standing_neutral"])

    def test_generator_rejects_invalid_pose_expression_size_and_progress(self):
        from nexora_character_asset_generator import generate_character_sprite
        with self.assertRaises(ValueError):
            generate_character_sprite(self.profile, pose="flying")
        with self.assertRaises(ValueError):
            generate_character_sprite(self.profile, expression="angry")
        with self.assertRaises(ValueError):
            generate_character_sprite(self.profile, size=(32, 32))
        with self.assertRaises(ValueError):
            generate_character_sprite(self.profile, progress=1.5)
        with self.assertRaises(ValueError):
            generate_character_sprite(self.profile, progress=True)

    def test_sprite_set_rejects_invalid_scene_collection(self):
        from nexora_character_asset_generator import generate_character_sprite_set
        with self.assertRaises(TypeError):
            generate_character_sprite_set(self.profile, scenes={})
        with self.assertRaises(ValueError):
            generate_character_sprite_set(self.profile, scenes=[{}] * 6)



class NexoraCharacterAssetExporterV47Tests(unittest.TestCase):
    def setUp(self):
        from nexora_character_engine import create_character_profile
        from nexora_character_asset_generator import generate_character_sprite_set
        self.scenes = [
            {"title": "Une exploratrice avance joyeusement dans la forêt."},
            {"title": "L'exploratrice observe au loin, déterminée."},
        ]
        self.profile = create_character_profile(self.scenes)
        self.sprite_set = generate_character_sprite_set(
            self.profile, self.scenes, visual_style="neon"
        )

    def test_video_renderer_reuses_generated_character_sprite(self):
        from unittest.mock import patch
        from nexora_video_renderer import _make_frame
        scene = dict(self.scenes[0])
        from nexora_character_asset_generator import generate_character_sprite
        with patch("nexora_video_renderer.generate_character_sprite",
                   wraps=generate_character_sprite) as sprite_builder:
            frame = _make_frame(
                scene, 1, 2, 0, 3, style="neon",
                character_profile=self.profile,
                character_sprite_set=self.sprite_set,
            )
        self.assertTrue(sprite_builder.called)
        self.assertEqual(sprite_builder.call_args.kwargs["progress"], 0.0)
        self.assertEqual(frame.size, (640, 360))
        self.assertEqual(frame.mode, "RGB")

    def test_zip_archive_contains_png_sprites_and_json_manifest(self):
        import json
        from io import BytesIO
        from zipfile import ZipFile
        from nexora_character_asset_exporter import create_character_sprite_archive
        archive_bytes = create_character_sprite_archive(self.sprite_set)
        with ZipFile(BytesIO(archive_bytes)) as archive:
            names = archive.namelist()
            self.assertIn("manifest.json", names)
            png_names = [name for name in names if name.endswith(".png")]
            self.assertEqual(len(png_names), self.sprite_set["sprite_count"])
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["version"], "4.7")
            self.assertEqual(manifest["character_id"], self.profile["character_id"])
            self.assertEqual(manifest["sprite_count"], len(png_names))
            for name in png_names:
                with Image.open(BytesIO(archive.read(name))) as image:
                    self.assertEqual(image.mode, "RGBA")
                    self.assertIsNotNone(image.getchannel("A").getbbox())

    def test_zip_archive_is_deterministic(self):
        from nexora_character_asset_exporter import create_character_sprite_archive
        self.assertEqual(
            create_character_sprite_archive(self.sprite_set),
            create_character_sprite_archive(self.sprite_set)
        )

    def test_export_writes_png_files_and_manifest(self):
        import json
        from nexora_character_asset_exporter import export_character_sprite_set
        with tempfile.TemporaryDirectory() as directory:
            result = export_character_sprite_set(self.sprite_set, directory)
            self.assertEqual(result["version"], "4.7")
            self.assertEqual(result["sprite_count"], self.sprite_set["sprite_count"])
            self.assertTrue(Path(result["manifest"]).exists())
            self.assertEqual(len(result["files"]), self.sprite_set["sprite_count"])
            for filename in result["files"]:
                with Image.open(filename) as image:
                    self.assertEqual(image.mode, "RGBA")
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["sprite_count"], result["sprite_count"])

    def test_export_sanitizes_character_identifier(self):
        from nexora_character_asset_exporter import create_character_sprite_archive
        from io import BytesIO
        from zipfile import ZipFile
        unsafe = dict(self.sprite_set)
        unsafe["character_id"] = "../../outside/unsafe"
        archive = create_character_sprite_archive(unsafe)
        with ZipFile(BytesIO(archive)) as zipped:
            self.assertTrue(all("/" not in name and "\\\\" not in name
                                for name in zipped.namelist()))
            manifest = __import__("json").loads(zipped.read("manifest.json"))
            self.assertEqual(manifest["safe_character_id"], "outside_unsafe")

    def test_exporter_rejects_invalid_sprite_sets(self):
        from nexora_character_asset_exporter import create_character_sprite_archive
        with self.assertRaises(TypeError):
            create_character_sprite_archive(None)
        with self.assertRaises(ValueError):
            create_character_sprite_archive({"module": "OTHER", "sprites": {}})
        invalid = dict(self.sprite_set)
        invalid["sprites"] = {"bad-key": Image.new("RGBA", (64, 64))}
        with self.assertRaises(ValueError):
            create_character_sprite_archive(invalid)
        invalid = dict(self.sprite_set)
        invalid["sprites"] = {"standing_neutral": Image.new("RGB", (64, 64))}
        with self.assertRaises(ValueError):
            create_character_sprite_archive(invalid)

    def test_character_asset_export_api_returns_zip_download(self):
        from io import BytesIO
        from zipfile import ZipFile
        from app import app
        client = app.test_client()
        response = client.post("/api/character-assets/export", json={
            "idea": "Une exploratrice découvre une cité lumineuse.",
            "style": "cosmic",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/zip")
        with ZipFile(BytesIO(response.data)) as archive:
            self.assertIn("manifest.json", archive.namelist())



class NexoraCharacterMotionExporterV49Tests(unittest.TestCase):
    def setUp(self):
        from nexora_character_engine import create_character_profile
        self.scenes = [
            {"title": "Une exploratrice marche joyeusement dans la forêt."},
            {"title": "L'exploratrice observe au loin, déterminée."},
        ]
        self.profile = create_character_profile(self.scenes)

    def test_motion_archive_contains_ordered_rgba_frames_and_manifest(self):
        import json
        from io import BytesIO
        from zipfile import ZipFile
        from nexora_character_motion_exporter import create_character_motion_archive
        archive_bytes = create_character_motion_archive(self.profile, self.scenes, "neon")
        with ZipFile(BytesIO(archive_bytes)) as archive:
            names = archive.namelist()
            manifest = json.loads(archive.read("motion_manifest.json"))
            png_names = [name for name in names if name.endswith(".png")]
            self.assertEqual(manifest["version"], "4.9")
            self.assertEqual(manifest["scene_count"], 2)
            self.assertEqual(manifest["frame_count"], 8)
            self.assertEqual(len(png_names), 8)
            for name in png_names:
                with Image.open(BytesIO(archive.read(name))) as sprite:
                    self.assertEqual(sprite.mode, "RGBA")
                    self.assertEqual(sprite.size, (128, 160))
            self.assertEqual(manifest["scenes"][0]["progress"], [0.0, 0.33, 0.66, 1.0])

    def test_motion_archive_is_deterministic_and_sanitizes_identifier(self):
        import json
        from io import BytesIO
        from zipfile import ZipFile
        from nexora_character_motion_exporter import create_character_motion_archive
        profile = dict(self.profile)
        profile["character_id"] = "../../unsafe"
        first = create_character_motion_archive(profile, self.scenes)
        second = create_character_motion_archive(profile, self.scenes)
        self.assertEqual(first, second)
        with ZipFile(BytesIO(first)) as archive:
            self.assertEqual(json.loads(archive.read("motion_manifest.json"))["safe_character_id"],
                             "unsafe")
            self.assertTrue(all("/" not in name and "\\\\" not in name
                                for name in archive.namelist()))

    def test_motion_exporter_rejects_invalid_inputs(self):
        from nexora_character_motion_exporter import create_character_motion_archive
        with self.assertRaises(TypeError):
            create_character_motion_archive(None, self.scenes)
        with self.assertRaises(ValueError):
            create_character_motion_archive(self.profile, [])
        with self.assertRaises(ValueError):
            create_character_motion_archive(self.profile, [{}] * 6)
        with self.assertRaises(TypeError):
            create_character_motion_archive(self.profile, ["not a scene"])


class NexoraCharacterMotionEngineV50Tests(unittest.TestCase):
    def test_motion_plan_is_deterministic_and_bounded(self):
        from nexora_character_motion_engine import get_scene_character_motion_plan
        scene = {"title": "Une exploratrice marche dans la forêt."}
        first = get_scene_character_motion_plan(scene, 0.35)
        second = get_scene_character_motion_plan(scene, 0.35)
        self.assertEqual(first, second)
        self.assertEqual(first["motion"], "walk_cycle")
        self.assertGreaterEqual(first["sprite_progress"], 0.0)
        self.assertLessEqual(first["sprite_progress"], 1.0)
        self.assertGreaterEqual(first["vertical_offset"], -3)
        self.assertLessEqual(first["vertical_offset"], 3)

    def test_motion_plan_selects_point_and_celebration_actions(self):
        from nexora_character_motion_engine import get_scene_character_motion_plan
        pointing = get_scene_character_motion_plan(
            {"title": "Le personnage montre la grande porte."}, 0.5
        )
        celebrating = get_scene_character_motion_plan(
            {"title": "Le personnage célèbre joyeusement sa victoire."}, 0.5
        )
        self.assertEqual(pointing["motion"], "point")
        self.assertEqual(celebrating["motion"], "celebrate")

    def test_motion_plan_clamps_progress_and_handles_invalid_progress(self):
        from nexora_character_motion_engine import get_scene_character_motion_plan
        self.assertEqual(get_scene_character_motion_plan({}, -5)["progress"], 0.0)
        self.assertEqual(get_scene_character_motion_plan({}, 5)["progress"], 1.0)
        self.assertEqual(get_scene_character_motion_plan({}, float("nan"))["progress"], 0.0)

    def test_renderer_uses_frame_synchronized_motion_plan(self):
        from unittest.mock import patch
        from nexora_character_engine import create_character_profile
        from nexora_character_asset_generator import generate_character_sprite_set
        from nexora_video_renderer import _make_frame
        scenes = [{"title": "Une exploratrice marche dans la forêt."}]
        profile = create_character_profile(scenes)
        sprites = generate_character_sprite_set(profile, scenes)
        with patch("nexora_video_renderer.get_scene_character_motion_plan",
                   wraps=__import__("nexora_character_motion_engine").get_scene_character_motion_plan) as planner:
            frame = _make_frame(scenes[0], 1, 1, 2, 5,
                                character_profile=profile,
                                character_sprite_set=sprites)
        self.assertTrue(planner.called)
        self.assertAlmostEqual(planner.call_args.args[1], 0.5)
        self.assertEqual(frame.size, (640, 360))


class NexoraCharacterPhysicsEngineV51Tests(unittest.TestCase):
    def test_physics_plan_is_deterministic_and_bounded(self):
        from nexora_character_physics_engine import get_character_physics_plan
        scene = {"title": "Une exploratrice marche dans la forêt."}
        first = get_character_physics_plan(scene, 0.35)
        self.assertEqual(first, get_character_physics_plan(scene, 0.35))
        self.assertLessEqual(abs(first["lean_degrees"]), 2.0)
        self.assertLessEqual(first["bounce_offset"], 2.0)
        self.assertLessEqual(abs(first["settle_offset"]), 2.0)
        self.assertEqual(first["version"], "5.1")

    def test_physics_plan_responds_to_motion_type(self):
        from nexora_character_physics_engine import get_character_physics_plan
        walking = get_character_physics_plan(
            {"title": "Le personnage marche dans la ville."}, 0.125
        )
        idle = get_character_physics_plan(
            {"title": "Le personnage reste calme."}, 0.125
        )
        self.assertEqual(walking["motion"], "walk_cycle")
        self.assertEqual(idle["motion"], "idle")
        self.assertNotEqual(walking["lean_degrees"], idle["lean_degrees"])

    def test_physics_plan_clamps_and_handles_invalid_progress(self):
        from nexora_character_physics_engine import get_character_physics_plan
        self.assertEqual(get_character_physics_plan({}, -2)["progress"], 0.0)
        self.assertEqual(get_character_physics_plan({}, 3)["progress"], 1.0)
        self.assertEqual(get_character_physics_plan({}, float("nan"))["progress"], 0.0)

    def test_renderer_applies_physics_plan_to_character(self):
        from unittest.mock import patch
        from nexora_character_engine import create_character_profile
        from nexora_character_asset_generator import generate_character_sprite_set
        from nexora_video_renderer import _make_frame
        scenes = [{"title": "Une exploratrice marche dans la forêt."}]
        profile = create_character_profile(scenes)
        sprites = generate_character_sprite_set(profile, scenes)
        with patch("nexora_video_renderer.get_character_physics_plan",
                   wraps=__import__("nexora_character_physics_engine").get_character_physics_plan) as planner:
            frame = _make_frame(scenes[0], 1, 1, 2, 5,
                                character_profile=profile,
                                character_sprite_set=sprites)
        self.assertTrue(planner.called)
        self.assertAlmostEqual(planner.call_args.args[1], 0.5)
        self.assertEqual(frame.size, (640, 360))



class NexoraCharacterMovementEngineV52Tests(unittest.TestCase):
    def test_movement_plan_is_deterministic_and_bounded(self):
        from nexora_character_movement_engine import get_character_movement_plan
        scene = {"title": "L'exploratrice se déplace à droite."}
        first = get_character_movement_plan(scene, 0.5)
        self.assertEqual(first, get_character_movement_plan(scene, 0.5))
        self.assertEqual(first["action"], "lateral")
        self.assertEqual(first["direction"], "right")
        self.assertLessEqual(abs(first["displacement_x"]), 32.0)
        self.assertLessEqual(abs(first["displacement_y"]), 14.0)

    def test_movement_plan_detects_left_walk_approach_and_stop(self):
        from nexora_character_movement_engine import get_character_movement_plan
        left = get_character_movement_plan(
            {"visual_prompt": "Le personnage marche vers la gauche."}, 0.5
        )
        walking = get_character_movement_plan(
            {"visual_prompt": "Une exploratrice marche dans la forêt."}, 0.5
        )
        approach = get_character_movement_plan(
            {"visual_prompt": "Le personnage s'approche du paysage.",
             "world_design": {"world_id": "world-forest-01",
                              "environment": "nature", "environment_label": "Forêt"}}, 0.5
        )
        stopped = get_character_movement_plan(
            {"visual_prompt": "Le personnage s'arrête."}, 0.8
        )
        self.assertEqual((left["action"], left["direction"]), ("lateral", "left"))
        self.assertEqual(walking["action"], "walk")
        self.assertEqual(approach["action"], "approach")
        self.assertEqual(approach["target_id"], "world-forest-01")
        self.assertEqual(stopped["action"], "stop")
        self.assertEqual(stopped["displacement_x"], 0.0)
        self.assertEqual(stopped["displacement_y"], 0.0)

    def test_movement_plan_never_invents_a_target(self):
        from nexora_character_movement_engine import get_character_movement_plan
        plan = get_character_movement_plan(
            {"visual_prompt": "Le personnage avance vers une porte inconnue."}, 0.5
        )
        self.assertEqual(plan["action"], "approach")
        self.assertEqual(plan["target_type"], "none")
        self.assertIsNone(plan["target_id"])
        self.assertIsNone(plan["target_name"])

    def test_movement_plan_clamps_and_handles_invalid_progress(self):
        from nexora_character_movement_engine import get_character_movement_plan
        self.assertEqual(get_character_movement_plan({}, -2)["progress"], 0.0)
        self.assertEqual(get_character_movement_plan({}, 3)["progress"], 1.0)
        self.assertEqual(get_character_movement_plan({}, float("nan"))["progress"], 0.0)
        self.assertEqual(get_character_movement_plan({}, "invalid")["progress"], 0.0)

    def test_renderer_applies_path_to_character_anchor(self):
        from unittest.mock import patch
        from nexora_character_engine import create_character_profile
        from nexora_scene_composition_engine import get_scene_composition_plan
        from nexora_video_renderer import _make_frame
        scene = {"title": "Une exploratrice reste immobile dans la forêt."}
        profile = create_character_profile([scene])
        anchor_x, anchor_y = get_scene_composition_plan(scene, 0.5)["subject_anchor"]
        movement = {
            "displacement_x": 20.0, "displacement_y": -5.0,
            "action": "lateral", "direction": "right"
        }
        with patch("nexora_video_renderer.get_character_movement_plan",
                   return_value=movement) as planner, \
             patch("nexora_video_renderer.get_character_path_plan",
                   return_value={"offset_x": 20.0, "offset_y": -5.0}), \
             patch("nexora_video_renderer.draw_character") as draw_character:
            frame = _make_frame(scene, 1, 1, 2, 5, character_profile=profile)
        self.assertTrue(planner.called)
        self.assertAlmostEqual(planner.call_args.args[1], 0.5)
        self.assertAlmostEqual(draw_character.call_args.args[2], anchor_x + 20.0)
        self.assertAlmostEqual(draw_character.call_args.args[3], anchor_y - 5.0)
        self.assertEqual(frame.size, (640, 360))



class NexoraCharacterPathEngineV53Tests(unittest.TestCase):
    def test_path_plan_is_deterministic_and_bounded(self):
        from nexora_character_path_engine import get_character_path_plan
        scene = {"visual_prompt": "Le personnage marche vers la droite."}
        first = get_character_path_plan(scene, 0.5)
        self.assertEqual(first, get_character_path_plan(scene, 0.5))
        self.assertEqual(first["module"], "NEXORA CHARACTER PATH ENGINE")
        self.assertEqual(first["path_type"], "quadratic_bezier")
        self.assertLessEqual(abs(first["offset_x"]), 32.0)
        self.assertGreaterEqual(first["offset_y"], -14.0)
        self.assertLessEqual(first["offset_y"], 0.0)

    def test_path_ends_at_existing_movement_destination(self):
        from nexora_character_path_engine import get_character_path_plan
        movement = {"action": "lateral", "direction": "right",
                    "displacement_x": 24, "displacement_y": -4,
                    "target_id": None}
        plan = get_character_path_plan({}, 1.0, movement)
        self.assertEqual(plan["end"], [24.0, -4.0])
        self.assertEqual((plan["offset_x"], plan["offset_y"]), (24.0, -4.0))

    def test_path_is_stationary_for_idle_and_stop(self):
        from nexora_character_path_engine import get_character_path_plan
        for action in ("idle", "stop"):
            plan = get_character_path_plan(
                {}, 0.7, {"action": action, "direction": "none",
                          "displacement_x": 0, "displacement_y": 0}
            )
            self.assertEqual(plan["path_type"], "stationary")
            self.assertEqual((plan["offset_x"], plan["offset_y"]), (0.0, 0.0))

    def test_path_clamps_invalid_progress_and_movement(self):
        from nexora_character_path_engine import get_character_path_plan
        self.assertEqual(get_character_path_plan({}, -4)["progress"], 0.0)
        self.assertEqual(get_character_path_plan({}, 4)["progress"], 1.0)
        self.assertEqual(get_character_path_plan({}, float("nan"))["progress"], 0.0)
        plan = get_character_path_plan(
            {}, 1.0, {"action": "lateral", "direction": "right",
                      "displacement_x": 900, "displacement_y": -900}
        )
        self.assertEqual(plan["end"], [32.0, -14.0])

    def test_renderer_uses_path_offsets_for_character_anchor(self):
        from unittest.mock import patch
        from nexora_character_engine import create_character_profile
        from nexora_scene_composition_engine import get_scene_composition_plan
        from nexora_video_renderer import _make_frame
        scene = {"title": "Une exploratrice reste immobile dans la forêt."}
        profile = create_character_profile([scene])
        anchor_x, anchor_y = get_scene_composition_plan(scene, 0.5)["subject_anchor"]
        movement = {"action": "lateral", "direction": "right",
                    "displacement_x": 20.0, "displacement_y": -5.0}
        path = {"offset_x": 12.0, "offset_y": -3.0}
        with patch("nexora_video_renderer.get_character_movement_plan",
                   return_value=movement) as movement_planner, \
             patch("nexora_video_renderer.get_character_path_plan",
                   return_value=path) as path_planner, \
             patch("nexora_video_renderer.draw_character") as draw_character:
            frame = _make_frame(scene, 1, 1, 2, 5, character_profile=profile)
        self.assertTrue(movement_planner.called)
        self.assertTrue(path_planner.called)
        self.assertAlmostEqual(draw_character.call_args.args[2], anchor_x + 12.0)
        self.assertAlmostEqual(draw_character.call_args.args[3], anchor_y - 3.0)
        self.assertEqual(frame.size, (640, 360))


class NexoraCinematicShotDirectorV59Tests(unittest.TestCase):
    def test_shot_director_selects_dynamic_framing_for_action(self):
        from nexora_shot_director import create_cinematic_shot_plan
        plan = create_cinematic_shot_plan({"title": "Combat final", "visual_prompt": "Un duel spectaculaire"}, 2)
        self.assertEqual(plan["shot_type"], "action_dynamic")
        self.assertEqual(plan["framing"], "dynamic_medium_wide")

    def test_shot_director_selects_emotional_close_up(self):
        from nexora_shot_director import create_cinematic_shot_plan
        plan = create_cinematic_shot_plan({"title": "Elle découvre une lumière incroyable"}, 2)
        self.assertEqual(plan["shot_type"], "emotional_close_up")
        self.assertEqual(plan["emotion"], "surprised")

    def test_shot_director_selects_establishing_wide_for_first_scene(self):
        from nexora_shot_director import create_cinematic_shot_plan
        plan = create_cinematic_shot_plan({"title": "Un paysage paisible"}, 1)
        self.assertEqual(plan["shot_type"], "establishing_wide")
        self.assertLess(plan["scale_factor"], 1.0)

    def test_shot_director_is_deterministic_and_supports_manga(self):
        from nexora_shot_director import create_cinematic_shot_plan
        scene = {"title": "Une exploratrice observe la cité", "visual_prompt": "Elle est curieuse"}
        first = create_cinematic_shot_plan(scene, 2, "manga_animation")
        second = create_cinematic_shot_plan(scene, 2, "manga_animation")
        self.assertEqual(first, second)
        self.assertEqual(first["visual_language"], "manga_panel_emphasis")

    def test_shot_director_rejects_invalid_input(self):
        from nexora_shot_director import create_cinematic_shot_plan
        with self.assertRaises(TypeError):
            create_cinematic_shot_plan(None)
        with self.assertRaises(ValueError):
            create_cinematic_shot_plan({}, 0)

    def test_camera_engine_applies_shot_framing_with_bounds(self):
        from nexora_camera_engine import get_cinematic_camera_transform
        from nexora_shot_director import create_cinematic_shot_plan
        scene = {"title": "Elle découvre une lumière incroyable"}
        shot = create_cinematic_shot_plan(scene, 2)
        start = get_cinematic_camera_transform(scene, 0.0, shot_plan=shot)
        end = get_cinematic_camera_transform(scene, 1.0, shot_plan=shot)
        self.assertEqual(end["shot_type"], "emotional_close_up")
        self.assertGreater(end["scale"], start["scale"])
        self.assertLessEqual(end["scale"], 1.24)


class NexoraCinematicSceneDirectorV60Tests(unittest.TestCase):
    def setUp(self):
        self.scenes = [
            {"title": "Ouverture", "story_beat": "Une exploratrice découvre une vaste planète."},
            {"title": "Émotion", "story_beat": "Elle observe calmement la lumière."},
            {"title": "Action", "story_beat": "Soudain, une course spectaculaire commence."},
            {"title": "Conclusion", "story_beat": "Elle contemple paisiblement l'horizon.", "transition": "wipe_left"},
        ]

    def test_scene_director_varies_shots_and_is_deterministic(self):
        from nexora_director_engine import create_director_plan
        first = create_director_plan(self.scenes)
        self.assertEqual(first, create_director_plan(self.scenes))
        shot_types = [item["shot"]["shot_type"] for item in first["sequence"]]
        self.assertTrue(all(left != right for left, right in zip(shot_types, shot_types[1:])))
        self.assertEqual(first["version"], "6.0")
        self.assertTrue(validate_director_plan(first))

    def test_scene_director_preserves_explicit_transition_and_selects_fast_cut(self):
        from nexora_director_engine import create_director_plan
        sequence = create_director_plan(self.scenes)["sequence"]
        self.assertEqual(sequence[2]["transition"], "cut")
        self.assertEqual(sequence[2]["transition_reason"], "fast_pacing")
        self.assertEqual(sequence[3]["transition"], "wipe_left")
        self.assertEqual(sequence[3]["transition_reason"], "explicit_storyboard")

    def test_scene_director_supports_both_art_modes(self):
        from nexora_director_engine import create_director_plan
        for mode, language in (("cinema_realiste", "cinematic_lens_emphasis"), ("manga_animation", "manga_panel_emphasis")):
            plan = create_director_plan(self.scenes, art_mode=mode)
            self.assertEqual(plan["art_mode"], mode)
            self.assertTrue(all(item["shot"]["visual_language"] == language for item in plan["sequence"]))
            self.assertTrue(validate_director_plan(plan))

    def test_scene_director_tracks_emotional_continuity_and_intensity(self):
        from nexora_director_engine import create_director_plan
        scenes = [{"title": "Elle observe avec curiosité."}, {"title": "Elle regarde avec curiosité."}, {"title": "Elle est heureuse et avance rapidement."}]
        sequence = create_director_plan(scenes)["sequence"]
        self.assertEqual(sequence[0]["emotional_continuity"], "opening")
        self.assertEqual(sequence[1]["emotional_continuity"], "maintained")
        self.assertEqual(sequence[2]["emotional_continuity"], "changed")
        self.assertGreater(sequence[2]["pacing_intensity"], sequence[0]["pacing_intensity"])

    def test_scene_director_handles_missing_emotion_and_invalid_mode(self):
        from nexora_director_engine import create_director_plan
        plan = create_director_plan([{}])
        self.assertEqual(plan["sequence"][0]["emotional_continuity"], "opening")
        with self.assertRaises(ValueError):
            create_director_plan([{}], art_mode="unknown")


class NexoraCharacterPerformanceEngineV61Tests(unittest.TestCase):
    def test_performance_plan_has_three_timing_phases(self):
        from nexora_character_performance_engine import get_character_performance_plan
        scene = {"title": "Une exploratrice marche dans la forêt."}
        self.assertEqual(get_character_performance_plan(scene, 0.05)["phase"], "anticipation")
        self.assertEqual(get_character_performance_plan(scene, 0.5)["phase"], "main_action")
        self.assertEqual(get_character_performance_plan(scene, 0.95)["phase"], "recovery")

    def test_performance_plan_is_deterministic_and_bounded(self):
        from nexora_character_performance_engine import get_character_performance_plan
        scene = {"title": "Le personnage célèbre joyeusement sa victoire."}
        first = get_character_performance_plan(scene, 0.63, "fast")
        self.assertEqual(first, get_character_performance_plan(scene, 0.63, "fast"))
        self.assertEqual(first["module"], "NEXORA CHARACTER PERFORMANCE ENGINE")
        self.assertEqual(first["version"], "6.1")
        self.assertGreaterEqual(first["motion_progress"], 0.0)
        self.assertLessEqual(first["motion_progress"], 1.0)
        self.assertGreaterEqual(first["acting_intensity"], 0.0)
        self.assertLessEqual(first["acting_intensity"], 1.0)
        self.assertGreaterEqual(first["performance_weight"], 0.0)
        self.assertLessEqual(first["performance_weight"], 1.0)

    def test_performance_plan_adapts_energy_to_pacing(self):
        from nexora_character_performance_engine import get_character_performance_plan
        scene = {"title": "Le personnage marche."}
        slow = get_character_performance_plan(scene, 0.5, "slow")
        fast = get_character_performance_plan(scene, 0.5, "fast")
        self.assertGreater(fast["acting_intensity"], slow["acting_intensity"])

    def test_performance_plan_preserves_emotion_pose_and_gesture(self):
        from nexora_character_performance_engine import get_character_performance_plan
        scene = {"title": "Une exploratrice célèbre joyeusement sa victoire."}
        plan = get_character_performance_plan(scene, 0.5)
        self.assertEqual(plan["emotion"], "happy")
        self.assertEqual(plan["pose"], "celebrating")
        self.assertEqual(plan["gesture"], "celebrate")

    def test_performance_plan_clamps_progress_and_rejects_unknown_pacing(self):
        from nexora_character_performance_engine import get_character_performance_plan
        self.assertEqual(get_character_performance_plan({}, -2)["progress"], 0.0)
        self.assertEqual(get_character_performance_plan({}, 2)["progress"], 1.0)
        with self.assertRaises(ValueError):
            get_character_performance_plan({}, 0.5, "extreme")
        with self.assertRaises(TypeError):
            get_character_performance_plan("not a scene", 0.5)


class NexoraCharacterContinuityEngineV62Tests(unittest.TestCase):
    def setUp(self):
        self.scenes = [
            {"title": "Une exploratrice observe calmement la planète."},
            {"title": "Elle contemple paisiblement la planète."},
            {"title": "Elle découvre une lumière incroyable."},
            {"title": "Elle célèbre joyeusement sa découverte."},
        ]

    def test_continuity_plan_keeps_one_character_identity(self):
        from nexora_character_continuity_engine import (
            create_character_continuity_plan, validate_character_continuity_plan,
        )
        plan = create_character_continuity_plan(self.scenes)
        self.assertTrue(plan["identity_consistent"])
        self.assertEqual(len({item["character_id"] for item in plan["sequence"]}), 1)
        self.assertTrue(validate_character_continuity_plan(plan))

    def test_continuity_plan_classifies_expression_and_pose_changes(self):
        from nexora_character_continuity_engine import create_character_continuity_plan
        sequence = create_character_continuity_plan(self.scenes)["sequence"]
        self.assertEqual(sequence[0]["transition"], "opening")
        self.assertEqual(sequence[1]["transition"], "held")
        self.assertIn(sequence[2]["transition"], {"soft_expression_change", "clear_expression_change"})
        self.assertEqual(sequence[3]["transition"], "clear_expression_change")

    def test_continuity_plan_is_deterministic_and_scores_are_bounded(self):
        from nexora_character_continuity_engine import create_character_continuity_plan
        first = create_character_continuity_plan(self.scenes)
        self.assertEqual(first, create_character_continuity_plan(self.scenes))
        self.assertTrue(all(0.0 <= item["continuity_score"] <= 1.0 for item in first["sequence"]))

    def test_continuity_plan_rejects_invalid_sequences_and_identity_changes(self):
        from nexora_character_continuity_engine import (
            create_character_continuity_plan, validate_character_continuity_plan,
        )
        with self.assertRaises(ValueError):
            create_character_continuity_plan([])
        with self.assertRaises(TypeError):
            create_character_continuity_plan([{}, None])
        invalid = create_character_continuity_plan(self.scenes)
        invalid["sequence"][1]["character_id"] = "different"
        with self.assertRaises(ValueError):
            validate_character_continuity_plan(invalid)


class NexoraCharacterExpressionRendererV63Tests(unittest.TestCase):
    def test_expression_plan_supports_both_art_modes(self):
        from nexora_character_expression_renderer import get_expression_render_plan
        cinema = get_expression_render_plan("happy", "cinema_realiste")
        manga = get_expression_render_plan("happy", "manga_animation")
        self.assertEqual(cinema["brow_style"], "soft")
        self.assertEqual(manga["brow_style"], "inked")
        self.assertEqual(manga["accent_style"], "manga_rays")
        self.assertEqual(cinema["version"], "6.3")

    def test_expression_plan_covers_all_character_emotions(self):
        from nexora_character_expression_renderer import EXPRESSIONS, get_expression_render_plan
        for expression in EXPRESSIONS:
            plan = get_expression_render_plan(expression)
            self.assertEqual(plan["expression"], expression)
            self.assertGreaterEqual(plan["emphasis"], 0.0)
            self.assertLessEqual(plan["emphasis"], 1.0)

    def test_expression_renderer_draws_details_for_humanoid_and_robot(self):
        from PIL import Image, ImageDraw
        from nexora_character_expression_renderer import draw_expression_details
        image = Image.new("RGBA", (160, 120), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        humanoid = draw_expression_details(draw, 80, 90, 1.0, "surprised", "manga_animation")
        robot = draw_expression_details(draw, 80, 90, 1.0, "happy", "cinema_realiste", "robot")
        self.assertEqual(humanoid["accent_style"], "manga_rays")
        self.assertEqual(robot["expression"], "happy")
        self.assertIsNotNone(image.getbbox())

    def test_expression_renderer_rejects_invalid_style_and_expression(self):
        from nexora_character_expression_renderer import get_expression_render_plan
        with self.assertRaises(ValueError):
            get_expression_render_plan("angry")
        with self.assertRaises(ValueError):
            get_expression_render_plan("happy", "unknown")


class NexoraExpressionTimingEngineV64Tests(unittest.TestCase):
    def test_expression_timing_has_anticipation_rise_hold_and_release(self):
        from nexora_expression_timing_engine import get_expression_timing_plan
        self.assertEqual(get_expression_timing_plan("happy", 0.05)["phase"], "anticipation")
        self.assertEqual(get_expression_timing_plan("happy", 0.35)["phase"], "expression_rise")
        self.assertEqual(get_expression_timing_plan("happy", 0.65)["phase"], "hold")
        self.assertEqual(get_expression_timing_plan("happy", 0.98)["phase"], "release")

    def test_expression_intensity_is_bounded_and_deterministic(self):
        from nexora_expression_timing_engine import get_expression_timing_plan
        first = get_expression_timing_plan("surprised", 0.6, "fast")
        self.assertEqual(first, get_expression_timing_plan("surprised", 0.6, "fast"))
        self.assertGreaterEqual(first["expression_strength"], 0.0)
        self.assertLessEqual(first["expression_strength"], 1.0)
        self.assertGreaterEqual(first["accent_opacity"], 0.0)
        self.assertLessEqual(first["accent_opacity"], 1.0)

    def test_pacing_changes_expression_timing(self):
        from nexora_expression_timing_engine import get_expression_timing_plan
        fast = get_expression_timing_plan("happy", 0.2, "fast")
        slow = get_expression_timing_plan("happy", 0.2, "slow")
        self.assertGreater(fast["expression_strength"], slow["expression_strength"])

    def test_neutral_expression_has_no_accents_and_progress_is_clamped(self):
        from nexora_expression_timing_engine import get_expression_timing_plan
        neutral = get_expression_timing_plan("neutral", 2.0)
        self.assertEqual(neutral["expression_strength"], 0.0)
        self.assertEqual(neutral["progress"], 1.0)
        self.assertEqual(get_expression_timing_plan("happy", -1)["progress"], 0.0)

    def test_expression_renderer_uses_timing_and_rejects_invalid_values(self):
        from PIL import Image, ImageDraw
        from nexora_character_expression_renderer import draw_expression_details
        image = Image.new("RGBA", (160, 120), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        early = draw_expression_details(draw, 80, 90, 1.0, "happy",
                                        "manga_animation", progress=0.05)
        active = draw_expression_details(draw, 80, 90, 1.0, "happy",
                                         "manga_animation", progress=0.6)
        self.assertEqual(early["timing"]["accent_opacity"], 0.0)
        self.assertGreater(active["timing"]["accent_opacity"], 0.0)
        with self.assertRaises(ValueError):
            draw_expression_details(draw, 80, 90, 1.0, "happy", pacing="extreme")


class NexoraCharacterEyeAnimationEngineV65Tests(unittest.TestCase):
    def test_eye_plan_is_deterministic_and_validated(self):
        from nexora_character_eye_engine import get_character_eye_plan, validate_character_eye_plan
        plan = get_character_eye_plan(0.36, "normal", "happy")
        self.assertEqual(plan, get_character_eye_plan(0.36, "normal", "happy"))
        self.assertEqual(plan["version"], "6.5")
        self.assertTrue(validate_character_eye_plan(plan))

    def test_eye_plan_schedules_blinks_for_each_pacing(self):
        from nexora_character_eye_engine import get_character_eye_plan
        self.assertEqual(get_character_eye_plan(0.28, "fast")["blink_strength"], 1.0)
        self.assertEqual(get_character_eye_plan(0.36, "normal")["blink_strength"], 1.0)
        self.assertEqual(get_character_eye_plan(0.46, "slow")["blink_strength"], 1.0)
        self.assertEqual(get_character_eye_plan(0.5, "normal")["eye_opening"], 1.0)

    def test_eye_plan_adapts_gaze_to_expression(self):
        from nexora_character_eye_engine import get_character_eye_plan
        self.assertEqual(get_character_eye_plan(0.5, expression="curious")["gaze_direction"], "upper_right")
        self.assertEqual(get_character_eye_plan(0.5, expression="concerned")["gaze_direction"], "down")
        self.assertEqual(get_character_eye_plan(0.5, expression="happy")["gaze_direction"], "forward")

    def test_eye_plan_clamps_progress_and_rejects_invalid_values(self):
        from nexora_character_eye_engine import get_character_eye_plan
        self.assertEqual(get_character_eye_plan(-1)["progress"], 0.0)
        self.assertEqual(get_character_eye_plan(2)["progress"], 1.0)
        with self.assertRaises(TypeError):
            get_character_eye_plan("0.5")
        with self.assertRaises(ValueError):
            get_character_eye_plan(0.5, "extreme")
        with self.assertRaises(ValueError):
            get_character_eye_plan(0.5, expression="angry")

    def test_character_renderer_accepts_eye_timing_and_art_mode(self):
        from PIL import Image, ImageDraw
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"title": "Une exploratrice curieuse"}])
        image = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        draw_character(draw, profile, 80, 110, progress=0.36,
                       expression="curious", art_mode="manga_animation", pacing="normal")
        self.assertIsNotNone(image.getbbox())


class NexoraCharacterLipSyncEngineV66Tests(unittest.TestCase):
    def test_lipsync_plan_is_deterministic_and_validated(self):
        from nexora_character_lipsync_engine import (
            get_character_lipsync_plan, validate_character_lipsync_plan,
        )
        first = get_character_lipsync_plan(0.35, True, "normal", "neutral")
        self.assertEqual(first, get_character_lipsync_plan(0.35, True, "normal", "neutral"))
        self.assertEqual(first["version"], "6.7")
        self.assertTrue(validate_character_lipsync_plan(first))
        self.assertFalse(first["phoneme_level"])

    def test_silence_keeps_mouth_closed(self):
        from nexora_character_lipsync_engine import get_character_lipsync_plan
        plan = get_character_lipsync_plan(0.7, False)
        self.assertEqual(plan["mouth_shape"], "closed")
        self.assertEqual(plan["mouth_opening"], 0.0)

    def test_active_speech_produces_bounded_mouth_motion(self):
        from nexora_character_lipsync_engine import get_character_lipsync_plan
        plans = [get_character_lipsync_plan(value, True, "fast")
                 for value in (0.1, 0.25, 0.4, 0.6, 0.8)]
        self.assertTrue(any(item["mouth_opening"] > 0 for item in plans))
        self.assertTrue(all(0.0 <= item["mouth_opening"] <= 0.84 for item in plans))
        self.assertTrue(all(item["mouth_shape"] in {"closed", "open", "wide", "rounded"}
                            for item in plans))

    def test_lipsync_clamps_progress_and_rejects_invalid_values(self):
        from nexora_character_lipsync_engine import get_character_lipsync_plan
        self.assertEqual(get_character_lipsync_plan(-2, True)["progress"], 0.0)
        self.assertEqual(get_character_lipsync_plan(3, True)["progress"], 1.0)
        with self.assertRaises(TypeError):
            get_character_lipsync_plan("0.5", True)
        with self.assertRaises(ValueError):
            get_character_lipsync_plan(0.5, True, "extreme")
        with self.assertRaises(TypeError):
            get_character_lipsync_plan(0.5, "yes")

    def test_character_sprite_accepts_lipsync_for_humanoid_and_robot(self):
        from nexora_character_engine import create_character_profile
        from nexora_character_asset_generator import generate_character_sprite
        humanoid = create_character_profile([{"title": "Une exploratrice"}])
        robot = create_character_profile([{"title": "Un robot"}])
        for profile in (humanoid, robot):
            sprite = generate_character_sprite(
                profile, mouth_opening=0.55, mouth_shape="rounded",
                art_mode="manga_animation",
            )
            self.assertEqual(sprite.mode, "RGBA")
            self.assertEqual(sprite.size, (128, 160))

    def test_frame_renderer_integrates_lipsync_in_both_art_modes(self):
        from nexora_character_engine import create_character_profile
        from nexora_video_renderer import _make_frame
        profile = create_character_profile([{"title": "Une exploratrice parle"}])
        for mode in ("cinema_realiste", "manga_animation"):
            frame = _make_frame(
                {"title": "Narration", "visual_prompt": "Le personnage raconte son voyage."},
                1, 1, 3, 12, character_profile=profile,
                art_mode=mode, speech_progress=0.4, speech_active=True,
            )
            self.assertEqual(frame.size, (640, 360))
            self.assertEqual(frame.mode, "RGB")


class NexoraAudioActivityEngineV67Tests(unittest.TestCase):
    def test_audio_activity_track_detects_silence_and_voice_energy(self):
        from nexora_audio_activity_engine import build_audio_activity_track, get_audio_activity
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "voice.wav"
            with wave.open(str(path), "wb") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(120)
                samples = [0] * 60 + [12000] * 60 + [0] * 60
                wav_file.writeframes(b"".join(int(value).to_bytes(2, "little", signed=True)
                                               for value in samples))
            track = build_audio_activity_track(path, fps=12)
            self.assertEqual(len(track), 18)
            self.assertEqual(get_audio_activity(track, 0.0, 12), 0.0)
            self.assertGreater(get_audio_activity(track, 0.5, 12), 0.9)
            self.assertEqual(get_audio_activity(track, 1.0, 12), 0.0)

    def test_audio_activity_handles_empty_track_and_invalid_inputs(self):
        from nexora_audio_activity_engine import build_audio_activity_track, get_audio_activity
        self.assertEqual(get_audio_activity([], 0.5), 0.0)
        with self.assertRaises(ValueError):
            build_audio_activity_track("missing.wav", fps=0)
        with self.assertRaises(TypeError):
            get_audio_activity("bad", 0.0)

    def test_lipsync_plan_uses_real_audio_energy(self):
        from nexora_character_lipsync_engine import get_character_lipsync_plan
        quiet = get_character_lipsync_plan(0.4, True, audio_energy=0.0)
        loud = get_character_lipsync_plan(0.4, True, audio_energy=1.0)
        self.assertEqual(quiet["mouth_shape"], "closed")
        self.assertEqual(quiet["mouth_opening"], 0.0)
        self.assertGreater(loud["mouth_opening"], quiet["mouth_opening"])
        with self.assertRaises(ValueError):
            get_character_lipsync_plan(0.4, True, audio_energy=1.5)


class NexoraCharacterEmotionPerformanceV68Tests(unittest.TestCase):
    def test_emotion_performance_arc_has_four_phases(self):
        from nexora_character_emotion_performance_engine import get_character_emotion_performance_plan
        phases = [get_character_emotion_performance_plan("happy", p)["phase"]
                  for p in (0.05, 0.35, 0.65, 0.9)]
        self.assertEqual(phases, ["anticipation", "build", "hold", "release"])

    def test_emotion_intensity_is_bounded_and_expression_aware(self):
        from nexora_character_emotion_performance_engine import (
            get_character_emotion_performance_plan, validate_character_emotion_performance_plan
        )
        calm = get_character_emotion_performance_plan("calm", 0.65)
        excited = get_character_emotion_performance_plan("happy", 0.65)
        self.assertLess(calm["intensity"], excited["intensity"])
        self.assertTrue(validate_character_emotion_performance_plan(excited))
        self.assertTrue(0.0 <= excited["intensity"] <= 1.0)

    def test_audio_energy_increases_vocal_emphasis_without_unbounded_values(self):
        from nexora_character_emotion_performance_engine import get_character_emotion_performance_plan
        quiet = get_character_emotion_performance_plan("determined", 0.6, audio_energy=0.0)
        voiced = get_character_emotion_performance_plan("determined", 0.6, audio_energy=1.0)
        self.assertGreater(voiced["mouth_emphasis"], quiet["mouth_emphasis"])
        self.assertLessEqual(voiced["mouth_emphasis"], 1.15)

    def test_emotion_performance_rejects_invalid_inputs(self):
        from nexora_character_emotion_performance_engine import get_character_emotion_performance_plan
        with self.assertRaises(ValueError):
            get_character_emotion_performance_plan("angry")
        with self.assertRaises(ValueError):
            get_character_emotion_performance_plan("happy", 0.5, audio_energy=1.5)
        with self.assertRaises(TypeError):
            get_character_emotion_performance_plan("happy", "half")


class NexoraCharacterBodyLanguageEngineV69Tests(unittest.TestCase):
    def test_body_language_plan_is_deterministic_and_validated(self):
        from nexora_character_body_language_engine import (
            get_character_body_language_plan, validate_character_body_language_plan,
        )
        plan = get_character_body_language_plan("happy", 0.5, "normal")
        self.assertEqual(plan, get_character_body_language_plan("happy", 0.5, "normal"))
        self.assertEqual(plan["version"], "6.9")
        self.assertTrue(validate_character_body_language_plan(plan))

    def test_posture_and_gesture_adapt_to_expression(self):
        from nexora_character_body_language_engine import get_character_body_language_plan
        happy = get_character_body_language_plan("happy", 0.55)
        concerned = get_character_body_language_plan("concerned", 0.55)
        calm = get_character_body_language_plan("calm", 0.55)
        self.assertEqual(happy["gesture"], "open_arms")
        self.assertEqual(concerned["gesture"], "protective_close")
        self.assertLess(calm["gesture_intensity"], happy["gesture_intensity"])

    def test_body_language_has_four_timing_phases(self):
        from nexora_character_body_language_engine import get_character_body_language_plan
        phases = [get_character_body_language_plan("determined", p)["phase"]
                  for p in (0.1, 0.35, 0.6, 0.9)]
        self.assertEqual(phases, ["anticipation", "build", "hold", "release"])

    def test_body_language_values_are_bounded_and_audio_reactive(self):
        from nexora_character_body_language_engine import get_character_body_language_plan
        quiet = get_character_body_language_plan("happy", 0.5, audio_energy=0.0)
        voiced = get_character_body_language_plan("happy", 0.5, audio_energy=1.0)
        self.assertLessEqual(abs(voiced["body_lean"]), 0.2)
        self.assertLessEqual(abs(voiced["head_tilt"]), 0.2)
        self.assertLessEqual(voiced["gesture_intensity"], 1.0)
        self.assertTrue(voiced["audio_reactive"])
        self.assertGreaterEqual(voiced["gesture_intensity"], quiet["gesture_intensity"])

    def test_body_language_rejects_invalid_inputs(self):
        from nexora_character_body_language_engine import get_character_body_language_plan
        with self.assertRaises(ValueError):
            get_character_body_language_plan("angry")
        with self.assertRaises(ValueError):
            get_character_body_language_plan("happy", pacing="extreme")
        with self.assertRaises(ValueError):
            get_character_body_language_plan("happy", audio_energy=1.5)
        with self.assertRaises(TypeError):
            get_character_body_language_plan("happy", progress="half")

    def test_character_renderer_and_both_art_modes_accept_body_language(self):
        from PIL import Image, ImageDraw
        from nexora_character_engine import create_character_profile, draw_character
        from nexora_character_body_language_engine import get_character_body_language_plan
        profile = create_character_profile([{"title": "Une exploratrice heureuse"}])
        for mode in ("cinema_realiste", "manga_animation"):
            image = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
            plan = get_character_body_language_plan("happy", 0.5, "normal")
            draw_character(ImageDraw.Draw(image, "RGBA"), profile, 90, 125,
                           expression="happy", art_mode=mode,
                           body_language_plan=plan)
            self.assertIsNotNone(image.getbbox())

    def test_frame_renderer_integrates_body_language_in_both_art_modes(self):
        from nexora_character_engine import create_character_profile
        from nexora_video_renderer import _make_frame
        profile = create_character_profile([{"title": "Une exploratrice curieuse"}])
        for mode in ("cinema_realiste", "manga_animation"):
            frame = _make_frame(
                {"title": "Découverte", "visual_prompt": "Une exploratrice découvre une cité."},
                1, 1, 3, 12, character_profile=profile, art_mode=mode,
            )
            self.assertEqual(frame.size, (640, 360))
            self.assertEqual(frame.mode, "RGB")


class NexoraCharacterScenePerformanceEngineV70Tests(unittest.TestCase):
    def test_scene_performance_coordinates_speaker_and_listener(self):
        from nexora_character_scene_performance_engine import (
            create_scene_performance_plan, validate_scene_performance_plan,
        )
        scene = {"speaker": "Amina", "characters": [
            {"name": "Amina", "emotion": "determined"},
            {"name": "Noah", "emotion": "curious"},
        ]}
        plan = create_scene_performance_plan(scene, 0.5)
        self.assertEqual(plan["version"], "7.0")
        self.assertEqual(plan["speaker_id"], "Amina")
        self.assertEqual([a["role"] for a in plan["actors"]], ["speaker", "listener"])
        self.assertEqual(plan["actors"][1]["gaze_target"], "toward_speaker")
        self.assertTrue(validate_scene_performance_plan(plan))

    def test_scene_performance_phases_change_over_time(self):
        from nexora_character_scene_performance_engine import create_scene_performance_plan
        scene = {"characters": ["Amina", "Noah"]}
        phases = [create_scene_performance_plan(scene, p)["phase"]
                  for p in (0.1, 0.5, 0.9)]
        self.assertEqual(phases, ["opening", "exchange", "response"])

    def test_scene_performance_is_deterministic_and_bounded(self):
        from nexora_character_scene_performance_engine import create_scene_performance_plan
        scene = {"characters": ["Amina", "Noah", "Milo"]}
        plan = create_scene_performance_plan(scene, 0.5)
        self.assertEqual(plan, create_scene_performance_plan(scene, 0.5))
        self.assertLessEqual(plan["cast_size"], 8)
        for actor in plan["actors"]:
            self.assertTrue(0.0 <= actor["gesture_intensity"] <= 1.0)
            self.assertTrue(0.0 <= actor["turn_weight"] <= 1.0)

    def test_scene_performance_handles_missing_or_invalid_cast_entries(self):
        from nexora_character_scene_performance_engine import create_scene_performance_plan
        plan = create_scene_performance_plan(
            {"characters": ["", None, {"name": "Amina", "emotion": "unknown"}]}, 0.4
        )
        self.assertEqual(plan["cast_size"], 2)
        self.assertEqual(plan["actors"][0]["emotion"], "neutral")
        self.assertEqual(plan["actors"][1]["emotion"], "neutral")

    def test_scene_performance_rejects_invalid_inputs(self):
        from nexora_character_scene_performance_engine import create_scene_performance_plan
        with self.assertRaises(TypeError):
            create_scene_performance_plan("not a scene")
        with self.assertRaises(TypeError):
            create_scene_performance_plan({}, "middle")

    def test_renderer_records_scene_performance_for_both_art_modes(self):
        from nexora_character_engine import create_character_profile
        from nexora_video_renderer import _make_frame
        profile = create_character_profile([{"title": "Amina et Noah discutent"}])
        scene = {"title": "Dialogue", "visual_prompt": "Deux amis discutent.",
                 "characters": ["Amina", "Noah"], "speaker": "Amina"}
        for mode in ("cinema_realiste", "manga_animation"):
            frame = _make_frame(scene, 1, 1, 3, 12,
                                character_profile=profile, art_mode=mode)
            self.assertEqual(frame.size, (640, 360))
            self.assertEqual(frame.mode, "RGB")


class NexoraMultiCharacterSceneRendererV71Tests(unittest.TestCase):
    def test_multi_character_layout_separates_two_and_three_actors(self):
        from nexora_character_scene_performance_engine import create_scene_performance_plan
        from nexora_multi_character_renderer import create_multi_character_layout
        for cast, expected in ((["Amina", "Noah"], 2), (["Amina", "Noah", "Milo"], 3)):
            scene = {"characters": cast}
            layout = create_multi_character_layout(scene, create_scene_performance_plan(scene, 0.4))
            self.assertEqual(len(layout), expected)
            self.assertEqual(len({item["x"] for item in layout}), expected)
            self.assertTrue(all(item["scale"] > 0 for item in layout))

    def test_multi_character_layout_is_deterministic_and_keeps_descriptions(self):
        from nexora_character_scene_performance_engine import create_scene_performance_plan
        from nexora_multi_character_renderer import create_multi_character_layout
        scene = {"characters": [{"name": "Amina", "description": "exploratrice rouge"},
                                {"name": "Robo", "description": "robot bleu"}]}
        plan = create_scene_performance_plan(scene, 0.5)
        first = create_multi_character_layout(scene, plan)
        self.assertEqual(first, create_multi_character_layout(scene, plan))
        self.assertLess(first[0]["x"], first[1]["x"])
        self.assertEqual(first[0]["description"], "exploratrice rouge")

    def test_multi_character_renderer_draws_cast_in_both_art_modes(self):
        from nexora_character_engine import create_character_profile
        from nexora_video_renderer import _make_frame
        profile = create_character_profile([{"story_beat": "Une exploratrice arrive."}])
        scene = {"title": "Rencontre", "visual_prompt": "Deux amis se rencontrent.",
                 "characters": [{"name": "Amina", "description": "exploratrice rouge"},
                                {"name": "Robo", "description": "robot bleu"}],
                 "speaker": "Amina"}
        for mode in ("cinema_realiste", "manga_animation"):
            frame = _make_frame(scene, 1, 1, 4, 12, character_profile=profile, art_mode=mode)
            self.assertEqual(frame.size, (640, 360))
            self.assertEqual(frame.mode, "RGB")

    def test_multi_character_layout_returns_empty_for_no_cast(self):
        from nexora_multi_character_renderer import create_multi_character_layout
        self.assertEqual(create_multi_character_layout({}, {"actors": []}), [])


class NexoraCharacterInteractionEngineV72Tests(unittest.TestCase):
    def test_interaction_plan_points_listener_toward_speaker(self):
        from nexora_character_scene_performance_engine import create_scene_performance_plan
        from nexora_multi_character_renderer import create_multi_character_layout
        from nexora_character_interaction_engine import create_character_interaction_plan
        scene = {"characters": ["Amina", "Noah"], "speaker": "Amina"}
        performance = create_scene_performance_plan(scene, 0.4)
        layout = create_multi_character_layout(scene, performance)
        plan = create_character_interaction_plan(scene, performance, layout, 0.4)
        by_id = {actor["character_id"]: actor for actor in plan["actors"]}
        self.assertEqual(by_id["Amina"]["gaze_direction"], "right")
        self.assertEqual(by_id["Noah"]["gaze_direction"], "left")
        self.assertEqual(by_id["Noah"]["reaction"], "attentive")

    def test_interaction_plan_is_deterministic_and_validated(self):
        from nexora_character_scene_performance_engine import create_scene_performance_plan
        from nexora_multi_character_renderer import create_multi_character_layout
        from nexora_character_interaction_engine import create_character_interaction_plan, validate_character_interaction_plan
        scene = {"characters": ["Amina", "Noah", "Milo"], "speaker": "Noah"}
        performance = create_scene_performance_plan(scene, 0.5)
        layout = create_multi_character_layout(scene, performance)
        first = create_character_interaction_plan(scene, performance, layout, 0.5)
        self.assertEqual(first, create_character_interaction_plan(scene, performance, layout, 0.5))
        self.assertTrue(validate_character_interaction_plan(first))
        self.assertFalse(validate_character_interaction_plan({"version": "7.2", "actors": [{}]}))

    def test_interaction_plan_handles_single_character(self):
        from nexora_character_interaction_engine import create_character_interaction_plan
        self.assertEqual(create_character_interaction_plan({}, {}, [], 0.2)["actors"], [])

    def test_draw_character_accepts_coordinated_gaze(self):
        from PIL import Image, ImageDraw
        from nexora_character_engine import create_character_profile, draw_character
        profile = create_character_profile([{"story_beat": "Une personne écoute."}])
        for direction in ("left", "right", "forward"):
            image = Image.new("RGBA", (160, 180), (0, 0, 0, 0))
            draw_character(ImageDraw.Draw(image), profile, 80, 150, gaze_direction=direction)
            self.assertEqual(image.size, (160, 180))
