MOBILE_HTML = """<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#101522">
  <meta name="description" content="NEXORA AI — atelier mobile de création vidéo">
  <title>NEXORA AI — Atelier mobile</title>
  <style>
    :root { color-scheme: dark; font-family: system-ui, Arial, sans-serif; background:#0b1020; color:#f4f6fb; }
    * { box-sizing:border-box; }
    body { margin:0; min-height:100vh; background:radial-gradient(ellipse at top,#1a2b4c 0,#0b1020 55%); }
    main { width:min(100%,720px); margin:0 auto; padding:22px 16px 44px; }
    header { padding:10px 2px 20px; }
    .eyebrow { color:#91baff; font-size:.78rem; letter-spacing:.16em; font-weight:800; }
    h1 { margin:7px 0; font-size:clamp(2rem,9vw,3.2rem); letter-spacing:-.05em; }
    .intro,.hint { color:#b9c6dc; line-height:1.55; }
    .panel { background:#151f33; border:1px solid #30415f; border-radius:18px; padding:17px; margin:14px 0; box-shadow:0 12px 30px #0003; }
    label { display:block; font-weight:700; margin:14px 0 7px; }
    textarea,select { width:100%; min-height:48px; border:1px solid #435574; border-radius:12px; background:#0e1728; color:#fff; padding:13px; font:inherit; }
    textarea { min-height:132px; resize:vertical; }
    button { width:100%; min-height:48px; margin-top:12px; border:0; border-radius:12px; padding:12px 16px; background:#3978e8; color:white; font:inherit; font-weight:800; }
    button.secondary { background:#263752; border:1px solid #496080; }
    button:disabled { opacity:.55; }
    .row { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
    .status { min-height:26px; color:#a9c8ff; white-space:pre-wrap; }
    .error { color:#ffb4ab; }
    .scene { border-top:1px solid #34435c; padding:12px 0; }
    .scene h3 { margin:0 0 6px; color:#a9c8ff; font-size:1rem; }
    .scene p { margin:4px 0; color:#d4dced; line-height:1.45; }
    .scene input,.scene textarea { width:100%; margin:7px 0; border:1px solid #435574; border-radius:10px; background:#0e1728; color:#fff; padding:11px; font:inherit; }
    .scene input { min-height:44px; font-weight:700; }
    .scene textarea { min-height:92px; resize:vertical; }
    video { display:block; width:100%; margin-top:12px; border-radius:12px; background:#050914; }
    a { color:#a9c8ff; }
    .tag { display:inline-block; border:1px solid #496080; border-radius:99px; padding:5px 9px; color:#c8d8f2; font-size:.78rem; }
    @media (min-width:560px) { main { padding-top:34px; } .panel { padding:22px; } }
  </style>
</head>
<body>
<main>
  <header>
    <div class="eyebrow">ATELIER DE CRÉATION · V10.4</div>
    <h1>NEXORA AI</h1>
    <p class="intro">Transforme ton idée en storyboard, puis lance une courte vidéo animée de démonstration.</p>
    <span class="tag">Optimisé pour écran mobile</span>
  </header>
  <section class="panel">
    <form id="creator">
      <label for="idea">Ton idée de film, série ou animation</label>
      <textarea id="idea" minlength="8" maxlength="4000" required placeholder="Exemple : Une jeune exploratrice découvre une cité lumineuse au milieu d'une forêt mystérieuse."></textarea>
      <label for="mode">Direction artistique</label>
      <select id="mode">
        <option value="cinema_realiste">CINÉMA RÉALISTE</option>
        <option value="manga_animation">MANGA / DESSIN ANIMÉ</option>
      </select>
      <label for="style">Ambiance visuelle</label>
      <select id="style">
        <option value="cosmic">Cosmique</option>
        <option value="neon">Néon</option>
        <option value="sunset">Coucher de soleil</option>
        <option value="minimal">Minimaliste</option>
      </select>
      <div class="row">
        <button id="storyboard" type="submit" class="secondary">Créer le storyboard</button>
        <button id="render" type="button">Créer la vidéo test</button>
      </div>
    </form>
  </section>
  <section class="panel" aria-live="polite">
    <h2>État de l'atelier</h2>
    <p id="system-status" class="status">Vérification du serveur NEXORA…</p>
    <p id="system-details" class="hint">Le rendu vidéo est effectué par le serveur, pas directement par le téléphone.</p>
  </section>
  <section class="panel" aria-live="polite">
    <h2>Résultat</h2>
    <p id="status" class="status">En attente de ton idée.</p>
    <div id="results"></div>
    <section id="audio-diagnostics" class="scene" aria-live="polite" hidden>
      <h3>Diagnostic audio · V10.4</h3>
      <p id="audio-diagnostic-status" class="status"></p>
      <p id="audio-diagnostic-levels" class="hint"></p>
      <ul id="audio-diagnostic-alerts"></ul>
      <p id="audio-diagnostic-recommendations" class="hint"></p>
      <p class="hint">Ces indications assistent le contrôle audio ; elles ne remplacent pas l'écoute du résultat.</p>
    </section>
  </section>
  <p class="hint">Prototype V10.4 : le rendu actuel est une animation procédurale 2D. Les modèles génératifs avancés et le photoréalisme restent des étapes futures. Le téléphone sert à piloter l'application ; le rendu est effectué par le serveur Codespaces.</p>
</main>
<script>
(() => {
  const form = document.getElementById("creator");
  const idea = document.getElementById("idea");
  const mode = document.getElementById("mode");
  const style = document.getElementById("style");
  const status = document.getElementById("status");
  const results = document.getElementById("results");
  const audioDiagnostics = document.getElementById("audio-diagnostics");
  const audioDiagnosticStatus = document.getElementById("audio-diagnostic-status");
  const audioDiagnosticLevels = document.getElementById("audio-diagnostic-levels");
  const audioDiagnosticAlerts = document.getElementById("audio-diagnostic-alerts");
  const audioDiagnosticRecommendations = document.getElementById("audio-diagnostic-recommendations");
  const systemStatus = document.getElementById("system-status");
  const systemDetails = document.getElementById("system-details");
  const audioStatus = document.getElementById("audio-status");
  const audioDiagnostics = document.getElementById("audio-diagnostics");
  const storyboardButton = document.getElementById("storyboard");
  const renderButton = document.getElementById("render");
  let busy = false;
  let currentScenes = [];
  const setBusy = (value, message) => {
    busy = value;
    storyboardButton.disabled = value;
    renderButton.disabled = value;
    status.textContent = message;
    status.className = value ? "status" : "status";
  };
  const payload = () => ({ idea: idea.value.trim(), mode: mode.value, style: style.value });
  const checkSystem = async () => {
    try {
      const response = await fetch("/health", { headers: { "Accept": "application/json" } });
      if (!response.ok) throw new Error("Serveur indisponible.");
      const data = await response.json();
      systemStatus.textContent = "Serveur connecté · NEXORA AI V" + data.version + " · moteur V" + data.engine_version;
      systemDetails.textContent = "Rendu MP4 : " +
        (data.local_renderer && data.local_renderer.can_render_video ? "disponible sur le serveur" : "non disponible") +
        " · Styles : CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ" +
        " · " + (data.speech_engine && data.speech_engine.available ? "Moteur vocal disponible" : "Narration vocale optionnelle non configurée");
    } catch (error) {
      systemStatus.textContent = "Connexion au serveur impossible.";
      systemStatus.className = "status error";
      systemDetails.textContent = "Vérifie que le serveur NEXORA fonctionne dans GitHub Codespaces et que son port est ouvert.";
    }
  };
  checkSystem();
  const showAudioDiagnostics = (videoResult) => {
    audioDiagnostics.replaceChildren();
    const plan = videoResult && videoResult.audio_intelligence;
    const waveform = videoResult && videoResult.audio_waveform_analysis;
    if (!plan || typeof plan !== "object") {
      audioStatus.textContent = "Aucun rapport de diagnostic audio n'a été retourné.";
      return;
    }
    if (plan.status === "analysis_unavailable") {
      audioStatus.textContent = "Analyse audio indisponible · la vidéo reste créée.";
    } else if (plan.status === "analysis_complete") {
      audioStatus.textContent = "Analyse terminée · aucun problème majeur détecté selon les seuils internes.";
    } else {
      audioStatus.textContent = "Attention · NEXORA a détecté un ou plusieurs points à vérifier.";
    }
    if (waveform && waveform.status === "waveform_measured") {
      const metrics = document.createElement("p");
      metrics.className = "hint";
      metrics.textContent = "Pic échantillon : " + waveform.peak_dbfs + " dBFS · RMS : " +
        waveform.rms_dbfs + " dBFS · Échantillons écrêtés : " +
        waveform.clipped_sample_count;
      audioDiagnostics.appendChild(metrics);
    } else {
      const unavailable = document.createElement("p");
      unavailable.className = "hint";
      unavailable.textContent = "Les mesures de forme d'onde ne sont pas disponibles pour cet export.";
      audioDiagnostics.appendChild(unavailable);
    }
    const diagnostics = Array.isArray(plan.diagnostics) ? plan.diagnostics : [];
    const recommendations = Array.isArray(plan.recommendations) ? plan.recommendations : [];
    if (diagnostics.length) {
      const heading = document.createElement("h3");
      heading.textContent = "Points détectés";
      const list = document.createElement("ul");
      diagnostics.forEach((item) => {
        const entry = document.createElement("li");
        entry.textContent = String(item).replaceAll("_", " ");
        list.appendChild(entry);
      });
      audioDiagnostics.append(heading, list);
    }
    if (recommendations.length) {
      const heading = document.createElement("h3");
      heading.textContent = "Recommandations";
      const list = document.createElement("ul");
      recommendations.forEach((item) => {
        const entry = document.createElement("li");
        entry.textContent = String(item);
        list.appendChild(entry);
      });
      audioDiagnostics.append(heading, list);
    }
    const note = document.createElement("p");
    note.className = "hint";
    note.textContent = plan.requires_rerender
      ? "Un nouvel export sera nécessaire pour appliquer les corrections. Le MP4 actuel n'a pas été modifié."
      : "Diagnostic informatif : une écoute de contrôle reste recommandée.";
    audioDiagnostics.appendChild(note);
  };
  const renderSceneEditor = (scenes) => {
    currentScenes = scenes.map((scene, index) => ({ source_index: index, title: scene.title || "Séquence", visual_direction: scene.visual_direction || scene.description || "", duration_seconds: Number(scene.duration_seconds || 5), transition_to_next: scene.transition_to_next || scene.transition || "crossfade" }));
    drawSceneEditors();
  };
  const drawSceneEditors = () => {
    results.replaceChildren();
    currentScenes.forEach((scene, index) => {
      const article = document.createElement("article"); article.className = "scene";
      const heading = document.createElement("h3"); heading.textContent = "Scène " + (index + 1) + " · Modifier";
      const reorder = document.createElement("div"); reorder.className = "row";
      const up = document.createElement("button"); up.type = "button"; up.className = "secondary"; up.textContent = "↑ Monter"; up.disabled = index === 0; up.addEventListener("click", () => moveScene(index, -1));
      const down = document.createElement("button"); down.type = "button"; down.className = "secondary"; down.textContent = "↓ Descendre"; down.disabled = index === currentScenes.length - 1; down.addEventListener("click", () => moveScene(index, 1));
      reorder.append(up, down);
      const titleLabel = document.createElement("label"); titleLabel.textContent = "Titre de la scène";
      const titleInput = document.createElement("input"); titleInput.type = "text"; titleInput.maxLength = 120; titleInput.value = scene.title; titleInput.addEventListener("input", () => { currentScenes[index].title = titleInput.value; });
      const directionLabel = document.createElement("label"); directionLabel.textContent = "Description visuelle";
      const directionInput = document.createElement("textarea"); directionInput.maxLength = 1000; directionInput.value = scene.visual_direction; directionInput.addEventListener("input", () => { currentScenes[index].visual_direction = directionInput.value; });
      const durationLabel = document.createElement("label"); durationLabel.textContent = "Durée (secondes, 1 à 10)";
      const durationInput = document.createElement("input"); durationInput.type = "number"; durationInput.min = "1"; durationInput.max = "10"; durationInput.step = "0.5"; durationInput.value = String(scene.duration_seconds);
      durationInput.addEventListener("change", () => { const value = Number(durationInput.value); if (Number.isFinite(value) && value >= 1 && value <= 10) currentScenes[index].duration_seconds = value; else durationInput.value = String(currentScenes[index].duration_seconds); });
      const transitionLabel = document.createElement("label"); transitionLabel.textContent = "Transition vers la scène suivante";
      const transitionSelect = document.createElement("select");
      [["crossfade","Fondu enchaîné"],["cut","Coupe directe"],["fade","Fondu au noir"],["wipe_left","Balayage gauche"],["wipe_right","Balayage droite"],["slide_left","Glissement gauche"],["slide_right","Glissement droite"]].forEach(([value,label]) => { const option = document.createElement("option"); option.value = value; option.textContent = label; transitionSelect.appendChild(option); });
      transitionSelect.value = scene.transition_to_next; transitionSelect.addEventListener("change", () => { currentScenes[index].transition_to_next = transitionSelect.value; });
      article.append(heading, reorder, titleLabel, titleInput, directionLabel, directionInput, durationLabel, durationInput, transitionLabel, transitionSelect); results.appendChild(article);
    });
  };
  const showAudioDiagnostics = (plan) => {
    audioDiagnosticAlerts.replaceChildren();
    audioDiagnostics.hidden = false;
    if (!plan || typeof plan !== "object") {
      audioDiagnosticStatus.textContent = "Diagnostic audio non fourni par le serveur.";
      audioDiagnosticLevels.textContent = "";
      audioDiagnosticRecommendations.textContent = "Le fichier vidéo reste disponible ; vérifie les journaux du serveur pour connaître la raison.";
      return;
    }
    const statuses = {
      analysis_complete: "Analyse terminée · aucun problème majeur détecté",
      attention_required: "Attention · vérifications audio recommandées",
      analysis_unavailable: "Analyse audio indisponible pour cet export"
    };
    audioDiagnosticStatus.textContent = statuses[plan.status] || "État du diagnostic inconnu";
    if (plan.waveform_measured) {
      audioDiagnosticLevels.textContent =
        "Pic mesuré : " + plan.sample_peak_dbfs + " dBFS · RMS mesuré : " +
        plan.sample_rms_dbfs + " dBFS · échantillons écrêtés : " +
        plan.clipped_sample_count + " · gain indicatif : " +
        plan.suggested_master_gain;
    } else {
      audioDiagnosticLevels.textContent = "Aucune mesure de forme d'onde disponible.";
    }
    (Array.isArray(plan.diagnostics) ? plan.diagnostics : []).forEach((code) => {
      const item = document.createElement("li");
      item.textContent = String(code).replaceAll("_", " ");
      audioDiagnosticAlerts.appendChild(item);
    });
    audioDiagnosticRecommendations.textContent =
      (Array.isArray(plan.recommendations) ? plan.recommendations : []).join(" ");
    if (plan.requires_rerender) {
      audioDiagnosticRecommendations.textContent += " Un nouvel export est nécessaire pour appliquer les corrections.";
    }
  };
  const moveScene = (index, offset) => { const target = index + offset; if (target < 0 || target >= currentScenes.length) return; [currentScenes[index], currentScenes[target]] = [currentScenes[target], currentScenes[index]]; drawSceneEditors(); };
  const timelineEdits = () => currentScenes.map((scene, order) => ({ index: scene.source_index, order, duration_seconds: scene.duration_seconds, transition_to_next: scene.transition_to_next }));
  const validIdea = () => {
    if (idea.value.trim().length < 8) {
      status.textContent = "Décris une idée d'au moins 8 caractères.";
      status.className = "status error";
      return false;
    }
    return true;
  };
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (busy || !validIdea()) return;
    setBusy(true, "NEXORA prépare le storyboard…");
    results.replaceChildren();
    audioDiagnostics.replaceChildren();
    audioStatus.textContent = "Le diagnostic apparaîtra après un export MP4.";
    try {
      const response = await fetch("/api/generate", {
        method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload())
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Impossible de créer le storyboard.");
      const scenes = data.plan && Array.isArray(data.plan.scenes) ? data.plan.scenes : [];
      renderSceneEditor(scenes);
      setBusy(false, "Storyboard prêt · " + scenes.length + " scène(s).");
    } catch (error) {
      setBusy(false, error.message);
      status.className = "status error";
    }
  });
  renderButton.addEventListener("click", async () => {
    if (busy || !validIdea()) return;
    setBusy(true, "NEXORA prépare et encode la vidéo MP4… Cela peut prendre un moment.");
    results.replaceChildren();
    audioDiagnostics.hidden = true;
    try {
      const response = await fetch("/api/render", {
        method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({ ...payload(), scene_edits: currentScenes.map((scene) => ({ index: scene.source_index, title: scene.title, visual_direction: scene.visual_direction })), timeline_edits: timelineEdits() })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Le rendu vidéo a échoué.");
      if (!data.video_url) throw new Error("Le serveur n'a pas retourné de vidéo.");
      showAudioDiagnostics(data.video);
      const video = document.createElement("video");
      video.controls = true;
      video.playsInline = true;
      video.src = data.video_url;
      const link = document.createElement("a");
      link.href = data.video_url;
      link.download = "nexora-video.mp4";
      link.textContent = "Télécharger la vidéo MP4";
      results.append(video, link);
      showAudioDiagnostics(data.video && data.video.audio_intelligence);
      setBusy(false, "Vidéo de démonstration prête.");
    } catch (error) {
      setBusy(false, error.message);
      status.className = "status error";
    }
  });
})();
</script>
</body>
</html>
"""
