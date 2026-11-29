from flask import Flask, jsonify, render_template_string, request
from nexora_brain import analyze_idea
from nexora_scene import create_scene_plan

app = Flask(__name__)

HTML = """
<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>NEXORA AI</title>
  <style>
    body { max-width: 760px; margin: 36px auto; padding: 0 16px; font-family: Arial, sans-serif; background: #101522; color: #f4f6fb; }
    h1 { color: #8bb7ff; } textarea { width: 100%; min-height: 130px; padding: 12px; box-sizing: border-box; border-radius: 8px; }
    button { margin-top: 12px; padding: 12px 18px; border: 0; border-radius: 8px; background: #3978e8; color: white; font-weight: bold; }
    pre { white-space: pre-wrap; overflow-wrap: anywhere; background: #1b2435; padding: 16px; border-radius: 8px; }
    .muted { color: #bac5d8; }
  </style>
</head>
<body>
  <h1>NEXORA AI</h1>
  <p class="muted">Prototype V0.1 — transforme une idée en plan de scènes vidéo.</p>
  <form id="idea-form">
    <label for="idea">Décris la vidéo que tu imagines :</label>
    <textarea id="idea" required placeholder="Exemple : Un explorateur découvre une cité futuriste..."></textarea>
    <button type="submit">Créer le scénario</button>
  </form>
  <h2>Résultat</h2>
  <pre id="output">Le scénario apparaîtra ici.</pre>
  <script>
    document.getElementById("idea-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const output = document.getElementById("output");
      output.textContent = "Création en cours...";
      try {
        const response = await fetch("/api/generate", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({idea: document.getElementById("idea").value})
        });
        const data = await response.json();
        output.textContent = JSON.stringify(data, null, 2);
      } catch (error) {
        output.textContent = "Erreur : " + error.message;
      }
    });
  </script>
</body>
</html>
"""

@app.get("/")
def home():
    return render_template_string(HTML)

@app.post("/api/generate")
def generate():
    data = request.get_json(silent=True) or {}
    idea = str(data.get("idea", "")).strip()
    if not idea:
        return jsonify({"error": "Écris une idée de vidéo."}), 400

    concept = analyze_idea(idea)
    return jsonify({
        "project": "NEXORA AI",
        "version": "0.1",
        "type": "prototype",
        "plan": create_scene_plan(concept)
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
