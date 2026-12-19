"""Lanceur du prototype web NEXORA AI dans GitHub Codespaces."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".nexora-venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

def main():
    os.chdir(ROOT)
    if not PYTHON.exists():
        print("Preparation de l'environnement Python...", flush=True)
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    print("Installation des dependances...", flush=True)
    subprocess.run([str(PYTHON), "-m", "pip", "install", "-r", "requirements.txt"], check=True)
    print("Ouvre le port 5000 dans Codespaces, puis ajoute /mobile a l'adresse.", flush=True)
    env = os.environ.copy()
    env["FLASK_APP"] = "app.py"
    subprocess.run([str(PYTHON), "-m", "flask", "run", "--host=0.0.0.0", "--port=5000"], env=env, check=True)

if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print("Le lancement a echoue. Copie le message d'erreur pour le diagnostic.", file=sys.stderr)
        sys.exit(exc.returncode)
