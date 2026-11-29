"""NEXORA SPEECH: optional local text-to-speech engine detection.

No speech audio is generated unless a supported local executable is installed.
"""

from __future__ import annotations

import shutil


ENGINE_CANDIDATES = ("espeak-ng", "espeak")


def get_speech_engine_status() -> dict:
    """Report whether an optional local speech executable is available."""
    for executable in ENGINE_CANDIDATES:
        path = shutil.which(executable)
        if path:
            return {
                "project": "NEXORA AI",
                "module": "NEXORA SPEECH",
                "state": "available",
                "engine": executable,
                "executable_path": path,
                "can_synthesize_speech": True,
                "note": "Moteur vocal local détecté. La génération audio doit encore être intégrée et testée.",
            }

    return {
        "project": "NEXORA AI",
        "module": "NEXORA SPEECH",
        "state": "unavailable",
        "engine": None,
        "executable_path": None,
        "can_synthesize_speech": False,
        "note": "Aucun moteur vocal local compatible détecté. NEXORA VOICE prépare le texte, mais aucun fichier vocal n'est généré.",
    }
