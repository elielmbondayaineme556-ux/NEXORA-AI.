"""NEXORA SPEECH: optional French text-to-speech using a local eSpeak binary."""
from __future__ import annotations
import shutil
import subprocess
from pathlib import Path

ENGINE_CANDIDATES = ("espeak-ng", "espeak")
MAX_NARRATION_CHARACTERS = 1200

def get_speech_engine_status() -> dict:
    """Report whether an optional local speech executable is available."""
    for executable in ENGINE_CANDIDATES:
        path = shutil.which(executable)
        if path:
            return {
                "project": "NEXORA AI", "module": "NEXORA SPEECH",
                "state": "available", "engine": executable,
                "executable_path": path, "can_synthesize_speech": True,
                "note": "Moteur vocal local détecté. La synthèse française est disponible.",
            }
    return {
        "project": "NEXORA AI", "module": "NEXORA SPEECH",
        "state": "unavailable", "engine": None, "executable_path": None,
        "can_synthesize_speech": False,
        "note": "Aucun moteur vocal local compatible détecté. Le script reste disponible, sans fichier vocal.",
    }

def synthesize_narration(text: str, output_path: str | Path) -> dict:
    """Synthesize French narration to WAV when eSpeak NG/eSpeak is installed."""
    if not isinstance(text, str):
        raise TypeError("Le texte de narration doit être une chaîne.")
    narration = " ".join(text.split())
    if not narration:
        raise ValueError("Le texte de narration ne peut pas être vide.")
    if len(narration) > MAX_NARRATION_CHARACTERS:
        raise ValueError("Le texte de narration dépasse la limite autorisée.")
    status = get_speech_engine_status()
    if not status["can_synthesize_speech"]:
        return {"speech_status": "unavailable", "engine": None, "file": None, "note": status["note"]}
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    command = [status["executable_path"], "-v", "fr", "-s", "145", "-w", str(destination), narration]
    try:
        subprocess.run(command, check=True, capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as error:
        destination.unlink(missing_ok=True)
        return {"speech_status": "error", "engine": status["engine"], "file": None,
                "note": "La synthèse vocale a échoué : " + str(error)[:240]}
    if not destination.is_file() or destination.stat().st_size == 0:
        destination.unlink(missing_ok=True)
        return {"speech_status": "error", "engine": status["engine"], "file": None,
                "note": "Le moteur vocal n'a pas produit de fichier audio valide."}
    return {"speech_status": "completed", "engine": status["engine"], "language": "fr",
            "file": destination.name, "note": "Narration française synthétisée localement."}
