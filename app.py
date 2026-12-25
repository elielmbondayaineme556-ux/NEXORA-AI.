from flask import Flask, jsonify, render_template_string, request, send_from_directory, send_file
from io import BytesIO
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
from nexora_video_renderer import render_manifest_to_mp4
from pathlib import Path
from uuid import uuid4
from nexora_video_core import evaluate_video_route
from nexora_art_direction_engine import create_art_direction_plan
from nexora_voice import create_narration_script
from nexora_speech_engine import get_speech_engine_status
from nexora_character_engine import create_character_profile
from nexora_character_asset_generator import generate_character_sprite_set
from nexora_character_asset_exporter import create_character_sprite_archive
from nexora_character_motion_exporter import create_character_motion_archive
from nexora_mobile_ui import MOBILE_HTML
from nexora_scene_editing import apply_scene_edits
from nexora_timeline_engine import apply_timeline_edits, create_timeline_plan, validate_timeline_plan

app = Flask(__name__)
from nexora_publicite import ads
app.register_blueprint(ads)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
VIDEO_OUTPUT_DIR = Path(__file__).parent / "generated_videos"

HTML = """
<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#101522">
  <title>NEXORA AI — Storyboard</title>
  <style>
    * { box-sizing: border-box; }
    body { max-width: 820px; margin: 0 auto; padding: 28px 16px 48px; font-family: Arial, sans-serif; background: #101522; color: #f4f6fb; }
    header { margin-bottom: 26px; }
    h1 { color: #8bb7ff; margin-bottom: 6px; }
    .muted { color: #bac5d8; line-height: 1.5; }
    textarea { width: 100%; min-height: 145px; padding: 13px; border: 1px solid #46536a; border-radius: 10px; background: #1b2435; color: white; font: inherit; resize: vertical; }
    button { margin-top: 12px; padding: 12px 18px; border: 0; border-radius: 8px; background: #3978e8; color: white; font-weight: bold; cursor: pointer; }
    button:disabled { opacity: .65; cursor: wait; }
    #output { margin-top: 20px; display: grid; gap: 12px; }
    .scene { background: #1b2435; border: 1px solid #34435c; border-radius: 10px; padding: 14px; }
    .scene h3 { margin: 0 0 8px; color: #9fc2ff; }
    .scene p { margin: 6px 0; line-height: 1.45; }
    .error { color: #ffb4ab; }
    .meta { color: #bac5d8; font-size: .9rem; }
    video { display: block; width: 100%; max-width: 640px; margin-top: 12px; border-radius: 12px; background: #050914; }
    .notice { margin-top: 22px; font-size: .88rem; color: #bac5d8; }
  </style>
</head>
<body>
  <header>
    <h1>NEXORA AI</h1>
    <p class="muted">Atelier historique. Pour la nouvelle interface mobile, ouvre <a href="/mobile">NEXORA AI V9.0</a>.</p>
  </header>
  <form id="idea-form">
    <label for="idea">Décris la vidéo que tu imagines :</label>
    <textarea id="idea" maxlength="4000" required minlength="8" placeholder="Exemple : Une exploratrice arrive sur une planète inconnue. Elle découvre une ville lumineuse."></textarea>
    <div class="meta"><span id="counter">0</span>/4000 caractères</div>
    <label for="creation-mode">Mode de création :</label>
    <select id="creation-mode" style="display:block;width:100%;margin-top:8px;padding:12px;border-radius:8px;background:#1b2435;color:white;border:1px solid #46536a;font:inherit;">
      <option value="cinema_realiste">CINEMA RÉALISTE — films et séries</option>
      <option value="manga_animation">MANGA / DESSIN ANIMÉ</option>
    </select>
    <label for="visual-style">Style visuel complémentaire :</label>
    <select id="visual-style" style="display:block;width:100%;margin-top:8px;padding:12px;border-radius:8px;background:#1b2435;color:white;border:1px solid #46536a;font:inherit;">
      <option value="cosmic">Cosmique</option>
      <option value="neon">Néon</option>
      <option value="sunset">Coucher de soleil</option>
      <option value="minimal">Minimaliste</option>
    </select>
    <label style="display:flex;gap:8px;align-items:center;margin-top:12px;"><input id="include-voice" type="checkbox"> Ajouter une narration française si un moteur vocal est disponible</label>
    <button id="submit" type="submit">Créer le storyboard</button>
    <button id="render-video" type="button">Créer une vidéo animée test</button>
    <button id="export-characters" type="button">Exporter les personnages en PNG (ZIP)</button>
    <button id="export-motion" type="button">Exporter les séquences animées (ZIP)</button>
  </form>
  <section aria-live="polite">
    <h2>Résultat</h2>
    <div id="output" class="muted">Ton storyboard apparaîtra ici.</div>
  </section>
  <p class="notice">Le moteur prototype peut créer une courte vidéo MP4 animée avec des formes et du texte. La génération de scènes photoréalistes par IA viendra dans une autre étape.</p>
  <script>
    const form = document.getElementById("idea-form");
    const idea = document.getElementById("idea");
    const output = document.getElementById("output");
    const submit = document.getElementById("submit");
    const renderVideoButton = document.getElementById("render-video");
    const exportCharactersButton = document.getElementById("export-characters");
    const exportMotionButton = document.getElementById("export-motion");
    const visualStyle = document.getElementById("visual-style");
    const creationMode = document.getElementById("creation-mode");
    idea.addEventListener("input", () => {
      document.getElementById("counter").textContent = idea.value.length;
    });

    exportCharactersButton.addEventListener("click", async () => {
      if (idea.value.trim().length < 8) {
        output.textContent = "Écris d'abord une idée d'au moins 8 caractères.";
        output.className = "error";
        return;
      }
      exportCharactersButton.disabled = true;
      output.textContent = "NEXORA CHARACTER ASSET EXPORTER prépare les sprites PNG...";
      output.className = "muted";
      try {
        const response = await fetch("/api/character-assets/export", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({idea: idea.value, style: visualStyle.value})
        });
        if (!response.ok) {
          const data = await response.json();
          throw new Error(data.error || "L'export des personnages a échoué.");
        }
        const archive = await response.blob();
        const url = URL.createObjectURL(archive);
        const link = document.createElement("a");
        link.href = url;
        link.download = "nexora-character-assets.zip";
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        output.textContent = "Archive ZIP des personnages préparée : sprites PNG transparents et manifeste JSON.";
        output.className = "muted";
      } catch (error) {
        output.textContent = error.message;
        output.className = "error";
      } finally {
        exportCharactersButton.disabled = false;
      }
    });


    exportMotionButton.addEventListener("click", async () => {
      if (idea.value.trim().length < 8) {
        output.textContent = "Écris d'abord une idée d'au moins 8 caractères.";
        output.className = "error";
        return;
      }
      exportMotionButton.disabled = true;
      output.textContent = "NEXORA CHARACTER MOTION EXPORTER prépare les séquences PNG...";
      output.className = "muted";
      try {
        const response = await fetch("/api/character-motion/export", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({idea: idea.value, style: visualStyle.value})
        });
        if (!response.ok) {
          const data = await response.json();
          throw new Error(data.error || "L'export des mouvements a échoué.");
        }
        const archive = await response.blob();
        const url = URL.createObjectURL(archive);
        const link = document.createElement("a");
        link.href = url;
        link.download = "nexora-character-motion.zip";
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        output.textContent = "Archive ZIP prête : séquences PNG RGBA ordonnées et manifeste de mouvement.";
        output.className = "muted";
      } catch (error) {
        output.textContent = error.message;
        output.className = "error";
      } finally {
        exportMotionButton.disabled = false;
      }
    });

    renderVideoButton.addEventListener("click", async () => {
      if (idea.value.trim().length < 8) {
        output.textContent = "Écris d'abord une idée d'au moins 8 caractères.";
        output.className = "error";
        return;
      }
      renderVideoButton.disabled = true;
      submit.disabled = true;
      output.textContent = "NEXORA VIDEO CORE prépare et encode ta vidéo MP4...";
      output.className = "muted";
      try {
        const response = await fetch("/api/render", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({idea: idea.value, mode: creationMode.value, style: visualStyle.value, include_voice: document.getElementById("include-voice").checked})
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "La création vidéo a échoué.");
        output.replaceChildren();
        const result = document.createElement("p");
        result.className = "meta";
        result.textContent =
          "Vidéo créée : " + data.video.width + "×" + data.video.height +
          " · " + data.video.fps + " images/s · " + data.video.duration_seconds + " secondes" +
          " · Mode : " + data.video.art_direction.label + " · Style : " + data.video.visual_style_label +
          " · Audio : ambiance " + data.video.audio.style +
          " · Voix : " + data.video.speech.speech_status;
        const player = document.createElement("video");
        player.controls = true;
        player.playsInline = true;
        player.preload = "metadata";
        player.src = data.video_url;
        const link = document.createElement("a");
        link.href = data.video_url;
        link.download = "nexora-video.mp4";
        link.textContent = "Télécharger la vidéo MP4";
        link.style.color = "#9fc2ff";
        link.style.fontWeight = "bold";
        link.style.padding = "12px 0";
        const note = document.createElement("p");
        note.className = "meta";
        note.textContent = data.video.note;
        output.append(result, player, link, note);
      } catch (error) {
        output.textContent = error.message;
        output.className = "error";
      } finally {
        renderVideoButton.disabled = false;
        submit.disabled = false;
      }
    });

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      submit.disabled = true;
      output.textContent = "Création du storyboard...";
      output.className = "muted";
      try {
        const response = await fetch("/api/generate", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({idea: idea.value, mode: creationMode.value})
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Une erreur est survenue.");
        output.replaceChildren();
        const summary = document.createElement("p");
        summary.className = "meta";
        summary.textContent = data.plan.scene_count + " scènes · " + data.plan.total_duration_seconds + " secondes";
        output.appendChild(summary);

        const storyTitle = document.createElement("h3");
        storyTitle.textContent = "NEXORA STORY GENERATOR — histoire";
        output.appendChild(storyTitle);
        const synopsis = document.createElement("p");
        synopsis.className = "meta";
        synopsis.textContent = data.story.synopsis;
        output.appendChild(synopsis);

        const memoryTitle = document.createElement("h3");
        memoryTitle.textContent = "NEXORA MEMORY ENGINE — mémoire de l'histoire";
        output.appendChild(memoryTitle);
        const memoryInfo = document.createElement("p");
        memoryInfo.className = "meta";
        const world = data.story_memory.world_bible;
        memoryInfo.textContent = [
          "Sujet : " + (world.main_subjects.join(", ") || "non précisé"),
          "Décor : " + (world.primary_environment || "non précisé"),
          "Objets suivis : " + (world.persistent_objects.join(", ") || "aucun détecté")
        ].join(" · ");
        output.appendChild(memoryInfo);

        const worldTitle = document.createElement("h3");
        worldTitle.textContent = "NEXORA WORLD ENGINE — plan du décor 2D";
        output.appendChild(worldTitle);
        const worldInfo = document.createElement("p");
        worldInfo.className = "meta";
        const worldBlueprint = data.world;
        worldInfo.textContent = [
          "Monde : " + worldBlueprint.environment_label,
          "Style : " + worldBlueprint.visual_style,
          "Calques : " + worldBlueprint.background_layers.map((layer) => layer.role).join(", "),
          "Accessoires suivis : " + (worldBlueprint.reusable_objects.map((item) => item.name).join(", ") || "aucun")
        ].join(" · ");
        output.appendChild(worldInfo);
        const worldNote = document.createElement("p");
        worldNote.className = "meta";
        worldNote.textContent = worldBlueprint.note;
        output.appendChild(worldNote);

        const assetsTitle = document.createElement("h3");
        assetsTitle.textContent = "NEXORA ASSET ENGINE — catalogue utilisé par le rendu";
        output.appendChild(assetsTitle);
        const assetsInfo = document.createElement("p");
        assetsInfo.className = "meta";
        const assetCatalog = data.assets;
        assetsInfo.textContent = assetCatalog.asset_count + " références réutilisables · " +
          assetCatalog.assets.filter((asset) => asset.category === "background").length + " calques · " +
          assetCatalog.assets.filter((asset) => asset.category === "prop").length + " objets · " +
          assetCatalog.assets.filter((asset) => asset.category === "character").length + " sujets";
        output.appendChild(assetsInfo);
        const assetsNote = document.createElement("p");
        assetsNote.className = "meta";
        assetsNote.textContent = "Les objets référencés sont dessinés par le moteur procédural ; les références ne sont pas des images générées par IA.";
        output.appendChild(assetsNote);

        const intelligenceTitle = document.createElement("h3");
        intelligenceTitle.textContent = "NEXORA PROMPT INTELLIGENCE — analyse";
        output.appendChild(intelligenceTitle);
        const intelligenceInfo = document.createElement("p");
        intelligenceInfo.className = "meta";
        const intelligence = data.prompt_intelligence;
        intelligenceInfo.textContent = [
          "Sujets : " + (intelligence.subjects.join(", ") || "non détectés"),
          "Environnements : " + (intelligence.environments.join(", ") || "non détectés"),
          "Actions : " + (intelligence.actions.join(", ") || "non détectées"),
          "Ambiances : " + (intelligence.moods.join(", ") || "non détectées"),
          "Styles : " + (intelligence.visual_styles.join(", ") || "non détectés")
        ].join(" · ");
        output.appendChild(intelligenceInfo);

        data.plan.scenes.forEach((scene) => {
          const card = document.createElement("article");
          card.className = "scene";
          const title = document.createElement("h3");
          title.textContent = "Scène " + scene.scene + " — " + scene.title;
          const beat = document.createElement("p");
          beat.textContent = scene.story_beat;
          const continuity = document.createElement("p");
          continuity.className = "meta";
          continuity.textContent = "Continuité : " + (scene.continuity_note || "sujet cohérent") + " · Mémoire : " + ((scene.continuity_memory?.persistent_objects || []).join(", ") || "aucun objet");
          const direction = document.createElement("p");
          direction.textContent = "Direction visuelle : " + scene.visual_direction;
          const camera = document.createElement("p");
          camera.textContent = "Caméra : " + scene.camera_suggestion;
          card.append(title, beat, direction, camera, continuity);
          output.appendChild(card);
        });

        const renderTitle = document.createElement("h3");
        renderTitle.textContent = "NEXORA RENDER — préparation du rendu";
        output.appendChild(renderTitle);
        const renderInfo = document.createElement("p");
        renderInfo.className = "meta";
        renderInfo.textContent =
          "Statut : " + data.render_manifest.render_status +
          " · Durée : " + data.render_manifest.duration_seconds + " secondes" +
          " · Format prévu : " + data.render_manifest.output.format.toUpperCase();
        output.appendChild(renderInfo);
        data.render_manifest.timeline.forEach((item) => {
          const line = document.createElement("p");
          line.className = "meta";
          line.textContent =
            "Scène " + item.scene + " : " + item.start_seconds + "s → " +
            item.end_seconds + "s · Caméra : " + item.camera_motion;
          output.appendChild(line);
        });
        const renderNote = document.createElement("p");
        renderNote.className = "meta";
        renderNote.textContent = data.render_manifest.note;
        output.appendChild(renderNote);

        const engineTitle = document.createElement("h3");
        engineTitle.textContent = "NEXORA ENGINE — état du moteur";
        output.appendChild(engineTitle);
        const engineInfo = document.createElement("p");
        engineInfo.className = "meta";
        engineInfo.textContent =
          "État : " + data.engine_job.engine.state +
          " · Fournisseur : non connecté" +
          " · Tâche : " + data.engine_job.job_status;
        output.appendChild(engineInfo);
        const engineNote = document.createElement("p");
        engineNote.className = "meta";
        engineNote.textContent = data.engine_job.message;
        output.appendChild(engineNote);

        const coreTitle = document.createElement("h3");
        coreTitle.textContent = "NEXORA VIDEO CORE — recommandation";
        output.appendChild(coreTitle);
        const coreInfo = document.createElement("p");
        coreInfo.className = "meta";
        coreInfo.textContent =
          "Option recommandée : " + data.video_core.recommended_route +
          " · Génération démarrée : non";
        output.appendChild(coreInfo);
        const coreNote = document.createElement("p");
        coreNote.className = "meta";
        coreNote.textContent = data.video_core.explanation;
        output.appendChild(coreNote);
      } catch (error) {
        output.textContent = error.message;
        output.className = "error";
      } finally {
        submit.disabled = false;
      }
    });
  </script>
</body>
</html>
"""


@app.get("/")
def home():
    return render_template_string(HTML)


@app.get("/mobile")
def mobile_home():
    """Serve the lightweight, responsive NEXORA AI V9.1 mobile workspace."""
    return render_template_string(MOBILE_HTML)


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "project": "NEXORA AI",
        "version": "11.2",
        "engine_version": "8.9",
        "art_direction_modes": ["cinema_realiste", "manga_animation"],
        "engine": get_engine_status(),
        "speech_engine": get_speech_engine_status(),
        "local_renderer": {
            "name": "NEXORA VIDEO CORE",
            "can_render_video": True,
            "type": "procedural_motion_graphics"
        }
    })


@app.get("/api/speech-status")
def speech_status():
    """Return availability of an optional local speech executable."""
    return jsonify(get_speech_engine_status())


@app.get("/api/video-core")
def video_core():
    """Return route evaluation only; never starts a paid generation."""
    return jsonify(evaluate_video_route(device_ram_gb=2, budget_usd=0))


@app.post("/api/generate")
def generate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Envoie une requête JSON valide."}), 400

    try:
        idea = data.get("idea", "")
        concept = analyze_idea(idea)
        prompt_analysis = analyze_prompt(idea)
        story_memory = create_story_memory(idea, prompt_analysis)
        world_blueprint = build_world(idea, prompt_analysis, story_memory)
        plan = create_scene_plan(concept)
        story = generate_story(idea, prompt_analysis, scene_count=plan["scene_count"])
        for scene, story_scene in zip(plan["scenes"], story["scenes"]):
            scene.update({
                "title": story_scene["title"],
                "story_beat": story_scene["story_beat"],
                "visual_direction": story_scene["visual_direction"],
                "narrative_role": story_scene["role"],
                "continuity_note": story_scene["continuity_note"],
                "mood": story_scene["mood"],
            })
        plan["scenes"] = enrich_scenes(plan["scenes"], prompt_analysis)
        plan["scenes"] = apply_story_memory(plan["scenes"], story_memory)
        plan["scenes"] = apply_world_to_scenes(plan["scenes"], world_blueprint)
        asset_catalog = build_asset_catalog(world_blueprint)
        plan["scenes"] = apply_asset_catalog_to_scenes(plan["scenes"], asset_catalog)
        plan["scenes"] = apply_scene_edits(plan["scenes"], data.get("scene_edits"))
        plan["scenes"] = apply_timeline_edits(plan["scenes"], data.get("timeline_edits"))
        timeline_plan = create_timeline_plan(plan["scenes"])
        validate_timeline_plan(timeline_plan)
        motion = create_motion_plan(plan["scenes"])
        render_manifest = create_render_manifest(plan, motion)
        art_direction = create_art_direction_plan(data.get("mode", "cinema_realiste"))
        render_manifest["art_direction"] = art_direction
        engine_job = prepare_engine_job(render_manifest)
        video_core = evaluate_video_route(device_ram_gb=2, budget_usd=0)
        return jsonify({
            "project": "NEXORA AI",
            "version": "9.0",
            "type": "original_procedural_video_renderer",
            "prompt_intelligence": prompt_analysis,
            "story": story,
            "story_memory": story_memory,
            "world": world_blueprint,
            "assets": asset_catalog,
            "plan": plan,
            "timeline_plan": timeline_plan,
            "motion": motion,
            "render_manifest": render_manifest,
            "art_direction": art_direction,
            "engine_job": engine_job,
            "video_core": video_core
        })
    except (TypeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400


@app.post("/api/render")
def render_video():
    """Create a short procedural MP4 using NEXORA's own renderer."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Envoie une requête JSON valide."}), 400

    try:
        idea = data.get("idea", "")
        concept = analyze_idea(idea)
        prompt_analysis = analyze_prompt(idea)
        story_memory = create_story_memory(idea, prompt_analysis)
        world_blueprint = build_world(idea, prompt_analysis, story_memory)
        plan = create_scene_plan(concept)
        plan["scenes"] = apply_story_memory(plan["scenes"], story_memory)
        plan["scenes"] = apply_world_to_scenes(plan["scenes"], world_blueprint)
        asset_catalog = build_asset_catalog(world_blueprint)
        plan["scenes"] = apply_asset_catalog_to_scenes(plan["scenes"], asset_catalog)
        plan["scenes"] = apply_scene_edits(plan["scenes"], data.get("scene_edits"))
        plan["scenes"] = apply_timeline_edits(plan["scenes"], data.get("timeline_edits"))
        timeline_plan = create_timeline_plan(plan["scenes"])
        validate_timeline_plan(timeline_plan)
        motion = create_motion_plan(plan["scenes"])
        manifest = create_render_manifest(plan, motion, output_format="mp4")
        art_direction = create_art_direction_plan(data.get("mode", "cinema_realiste"))
        manifest["art_direction"] = art_direction
        manifest["timeline_engine"] = timeline_plan
        filename = f"nexora_{uuid4().hex}.mp4"
        VIDEO_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = VIDEO_OUTPUT_DIR / filename
        narration_segments = None
        if data.get("include_voice") is True:
            narration = create_narration_script(plan["scenes"])
            narration_segments = narration["narration"]
        video = render_manifest_to_mp4(
            manifest, output_path, style=data.get("style", "cosmic"),
            narration_segments=narration_segments
        )
        return jsonify({
            "project": "NEXORA AI",
            "version": "11.2",
            "art_direction": art_direction,
            "world": world_blueprint,
            "assets": asset_catalog,
            "video": video,
            "timeline_plan": timeline_plan,
            "video_url": f"/videos/{filename}"
        })
    except (TypeError, ValueError, RuntimeError, OSError) as error:
        return jsonify({"error": str(error)}), 400


@app.post("/api/character-assets/export")
def export_character_assets():
    """Build a downloadable ZIP of reusable character PNG sprites."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Envoie une requête JSON valide."}), 400
    try:
        idea = data.get("idea", "")
        concept = analyze_idea(idea)
        plan = create_scene_plan(concept)
        profile = create_character_profile(plan["scenes"])
        sprite_set = generate_character_sprite_set(
            profile, plan["scenes"], visual_style=data.get("style", "cosmic")
        )
        archive = create_character_sprite_archive(sprite_set)
        filename = f"nexora_character_{profile['character_id']}.zip"
        return send_file(
            BytesIO(archive), mimetype="application/zip",
            as_attachment=True, download_name=filename
        )
    except (TypeError, ValueError, OSError) as error:
        return jsonify({"error": str(error)}), 400


@app.post("/api/character-motion/export")
def export_character_motion():
    """Build a downloadable ZIP of reusable character motion frames."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Envoie une requête JSON valide."}), 400
    try:
        idea = data.get("idea", "")
        concept = analyze_idea(idea)
        plan = create_scene_plan(concept)
        profile = create_character_profile(plan["scenes"])
        archive = create_character_motion_archive(
            profile, plan["scenes"], visual_style=data.get("style", "cosmic")
        )
        filename = f"nexora_motion_{profile['character_id']}.zip"
        return send_file(
            BytesIO(archive), mimetype="application/zip",
            as_attachment=True, download_name=filename
        )
    except (TypeError, ValueError, OSError) as error:
        return jsonify({"error": str(error)}), 400


@app.get("/videos/<filename>")
def download_video(filename):
    if not filename.endswith(".mp4") or "/" in filename or "\\" in filename:
        return jsonify({"error": "Nom de fichier invalide."}), 400
    return send_from_directory(
        VIDEO_OUTPUT_DIR, filename, as_attachment=False,
        download_name="nexora-video.mp4", mimetype="video/mp4"
    )


@app.post("/api/voice-script")
def voice_script():
    """Prepare a timed narration script; speech audio is not synthesized yet."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Envoie une requête JSON valide."}), 400

    try:
        concept = analyze_idea(data.get("idea", ""))
        plan = create_scene_plan(concept)
        script = create_narration_script(plan["scenes"])
        return jsonify(script)
    except (TypeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify({"error": "La requête est trop volumineuse."}), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
